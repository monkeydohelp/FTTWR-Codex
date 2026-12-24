param(
	[string]$SourceBin = 'C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003\bin',
	[string]$Destination = 'C:\Users\johnn\AppData\Local\Temp\FTTWR-VC71-Rebased-20261215-01'
)

$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $Destination) { throw "Destination already exists: $Destination" }
$destBin = Join-Path $Destination 'bin'
New-Item -ItemType Directory -Path $destBin -Force | Out-Null
Get-ChildItem -LiteralPath $SourceBin | Copy-Item -Destination $destBin -Recurse

function Get-PeData {
	param([byte[]]$Bytes)
	$peOffset = [BitConverter]::ToInt32($Bytes, 0x3c)
	if ([BitConverter]::ToUInt32($Bytes, $peOffset) -ne 0x4550) { throw 'Invalid PE signature' }
	$coff = $peOffset + 4
	$sectionCount = [BitConverter]::ToUInt16($Bytes, $coff + 2)
	$optionalSize = [BitConverter]::ToUInt16($Bytes, $coff + 16)
	$optional = $peOffset + 24
	if ([BitConverter]::ToUInt16($Bytes, $optional) -ne 0x10b) { throw 'Expected PE32 image' }
	$sections = @()
	$sectionTable = $optional + $optionalSize
	for ($i = 0; $i -lt $sectionCount; $i++) {
		$offset = $sectionTable + 40 * $i
		$sections += [pscustomobject]@{
			VirtualSize = [BitConverter]::ToUInt32($Bytes, $offset + 8)
			VirtualAddress = [BitConverter]::ToUInt32($Bytes, $offset + 12)
			RawSize = [BitConverter]::ToUInt32($Bytes, $offset + 16)
			RawPointer = [BitConverter]::ToUInt32($Bytes, $offset + 20)
		}
	}
	return [pscustomobject]@{
		Optional = $optional
		ImageBase = [BitConverter]::ToUInt32($Bytes, $optional + 28)
		RelocRva = [BitConverter]::ToUInt32($Bytes, $optional + 96 + 5 * 8)
		RelocSize = [BitConverter]::ToUInt32($Bytes, $optional + 96 + 5 * 8 + 4)
		Sections = $sections
	}
}

function Convert-RvaToFileOffset {
	param($Pe, [uint32]$Rva)
	foreach ($section in $Pe.Sections) {
		$span = [Math]::Max([double]$section.VirtualSize, [double]$section.RawSize)
		if ($Rva -ge $section.VirtualAddress -and $Rva -lt ($section.VirtualAddress + $span)) {
			$offset = [long]$section.RawPointer + ($Rva - $section.VirtualAddress)
			if ($offset -ge 0 -and $offset -lt [long]::MaxValue) { return [int]$offset }
		}
	}
	throw ('RVA not backed by a section: 0x{0:X8}' -f $Rva)
}

$targets = @(
	@{ Name = 'msvcr71.dll'; Base = [uint32]0x60000000 },
	@{ Name = 'msvcp71.dll'; Base = [uint32]0x60200000 },
	@{ Name = 'mspdb71.dll'; Base = [uint32]0x60400000 },
	@{ Name = 'dbghelp.dll'; Base = [uint32]0x60600000 },
	@{ Name = 'c1.dll'; Base = [uint32]0x60800000 },
	@{ Name = 'c1xx.dll'; Base = [uint32]0x60A00000 },
	@{ Name = 'c2.dll'; Base = [uint32]0x60E00000 },
	@{ Name = 'msobj71.dll'; Base = [uint32]0x61200000 }
)

foreach ($target in $targets) {
	$path = Join-Path $destBin $target.Name
	$bytes = [IO.File]::ReadAllBytes($path)
	$pe = Get-PeData -Bytes $bytes
	if ($pe.RelocRva -eq 0 -or $pe.RelocSize -eq 0) { throw "$($target.Name) has no relocation data" }
	$delta = [long]$target.Base - [long]$pe.ImageBase
	$relocOffset = Convert-RvaToFileOffset -Pe $pe -Rva $pe.RelocRva
	$relocEnd = $relocOffset + $pe.RelocSize
	$relocatedHighLow = 0
	$relocatedHigh = 0
	$relocatedLow = 0
	while ($relocOffset -lt $relocEnd) {
		$pageRva = [BitConverter]::ToUInt32($bytes, $relocOffset)
		$blockSize = [BitConverter]::ToUInt32($bytes, $relocOffset + 4)
		if ($blockSize -lt 8 -or ($blockSize % 2) -ne 0) { throw "Invalid relocation block in $($target.Name)" }
		$entries = [int](($blockSize - 8) / 2)
		for ($i = 0; $i -lt $entries; $i++) {
			$entry = [BitConverter]::ToUInt16($bytes, $relocOffset + 8 + 2 * $i)
			$type = $entry -shr 12
			$offset = $entry -band 0x0fff
			$rva = [uint32]($pageRva + $offset)
			if ($type -eq 0) { continue }
			$fileOffset = Convert-RvaToFileOffset -Pe $pe -Rva $rva
			switch ($type) {
				1 {
					$value = [BitConverter]::ToUInt16($bytes, $fileOffset)
					$newValue = ($value + (($delta -shr 16) -band 0xffff)) -band 0xffff
					[Array]::Copy([BitConverter]::GetBytes([uint16]$newValue), 0, $bytes, $fileOffset, 2)
					$relocatedHigh++
				}
				2 {
					$value = [BitConverter]::ToUInt16($bytes, $fileOffset)
					$newValue = ($value + ($delta -band 0xffff)) -band 0xffff
					[Array]::Copy([BitConverter]::GetBytes([uint16]$newValue), 0, $bytes, $fileOffset, 2)
					$relocatedLow++
				}
				3 {
					$value = [BitConverter]::ToUInt32($bytes, $fileOffset)
					$newValue = (($value + $delta) -band [long]4294967295)
					[Array]::Copy([BitConverter]::GetBytes([uint32]$newValue), 0, $bytes, $fileOffset, 4)
					$relocatedHighLow++
				}
				default { throw "Unsupported relocation type $type in $($target.Name)" }
			}
		}
		$relocOffset += $blockSize
	}
	[Array]::Copy([BitConverter]::GetBytes([uint32]$target.Base), 0, $bytes, $pe.Optional + 28, 4)
	[IO.File]::WriteAllBytes($path, $bytes)
	Write-Output ('{0}: 0x{1:X8} -> 0x{2:X8}, reloc HIGH={3}, LOW={4}, HIGHLOW={5}' -f $target.Name, $pe.ImageBase, $target.Base, $relocatedHigh, $relocatedLow, $relocatedHighLow)
}
Write-Output ('Toolkit executable copies ready at {0}' -f $destBin)
