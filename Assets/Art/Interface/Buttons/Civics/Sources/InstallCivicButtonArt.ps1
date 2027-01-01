param(
    [string]$ProjectRoot = 'C:\Users\johnn\Documents\ChatGPT\FTTW',
    [string]$ModRoot = 'C:\Program Files (x86)\Steam\steamapps\common\Sid Meier''s Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test'
)
$ErrorActionPreference = 'Stop'
$artRoot = Join-Path $ProjectRoot 'CivicButtonArt'
$manifestPath = Join-Path $artRoot 'CIVIC_BUTTON_ART_PROGRESS.csv'
$xmlPath = Join-Path $ModRoot 'Assets\XML\GameInfo\CIV4CivicInfos.xml'
$buttonRoot = Join-Path $ModRoot 'Assets\Art\Interface\Buttons\Civics'
$sourceRoot = Join-Path $buttonRoot 'Sources'
$previewRoot = Join-Path $sourceRoot 'Previews'
$rows = @(Import-Csv -LiteralPath $manifestPath)
if ($rows.Count -ne 25) { throw "Expected 25 civic concepts; found $($rows.Count)." }
$types = @($rows | ForEach-Object { $_.CivicType })
if (@($types | Sort-Object -Unique).Count -ne 25) { throw 'Civic manifest contains duplicate types.' }
$xml = [System.IO.File]::ReadAllText($xmlPath)
$xmlTypes = @([regex]::Matches($xml, '<Type>(CIVIC_[A-Z0-9_]+)</Type>') | ForEach-Object { $_.Groups[1].Value })
if ($xmlTypes.Count -ne 25 -or @($xmlTypes | Sort-Object -Unique).Count -ne 25) { throw "Expected 25 unique active civic XML entries; found $($xmlTypes.Count)." }
$missingXml = @($types | Where-Object { $_ -notin $xmlTypes })
$missingManifest = @($xmlTypes | Where-Object { $_ -notin $types })
if ($missingXml.Count -or $missingManifest.Count) { throw "Manifest/XML civic mismatch. XML missing: $($missingXml -join ', '); manifest missing: $($missingManifest -join ', ')" }
$concepts = @()
foreach ($row in $rows) {
    $source = Join-Path $ProjectRoot ($row.ConceptPNG -replace '/', '\')
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing concept for $($row.CivicType): $source" }
    $concepts += [pscustomobject]@{ Type = $row.CivicType; Option = $row.CivicOption; Source = $source; Concept = $row.ConceptPNG }
}
$unitScript = Join-Path $ModRoot 'Assets\Art\Interface\Buttons\Units\Sources\UnitButtonArt\RenderApprovedUnitButtons.ps1'
$unitText = [System.IO.File]::ReadAllText($unitScript)
$csMatch = [regex]::Match($unitText, '(?s)\$cs = @"\r?\n(.*?)\r?\n"@')
if (-not $csMatch.Success) { throw 'Could not locate the shared Civ4 DDS encoder in the unit button renderer.' }
$drawingAssembly = [System.Drawing.Bitmap].Assembly.Location
$gdiAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.GdiPlus.dll'
$coreAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.Core.dll'
$drawingPrimitives = [System.Drawing.Color].Assembly.Location
Add-Type -TypeDefinition $csMatch.Groups[1].Value -ReferencedAssemblies @($drawingAssembly, $gdiAssembly, $coreAssembly, $drawingPrimitives)
New-Item -ItemType Directory -Path $buttonRoot, $sourceRoot, $previewRoot -Force | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $ModRoot (Join-Path '_CodexBackups' ("CivicButtonArt-Install-{0}" -f $stamp))
New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
Copy-Item -LiteralPath $xmlPath -Destination (Join-Path $backupRoot 'CIV4CivicInfos.xml')
Copy-Item -LiteralPath $manifestPath -Destination (Join-Path $backupRoot 'CIVIC_BUTTON_ART_PROGRESS.csv')
$preexisting = @(Get-ChildItem -LiteralPath $buttonRoot -File -Filter 'CIVIC_*.dds' -ErrorAction SilentlyContinue)
if ($preexisting.Count) {
    $oldRoot = Join-Path $backupRoot 'ExistingCivicDDS'
    New-Item -ItemType Directory -Path $oldRoot -Force | Out-Null
    foreach ($old in $preexisting) { Copy-Item -LiteralPath $old.FullName -Destination (Join-Path $oldRoot $old.Name) }
}
$implementationRows = @()
foreach ($entry in $concepts) {
    foreach ($size in @(64, 128)) {
        $name = '{0}_{1}' -f $entry.Type, $size
        $ddsPath = Join-Path $buttonRoot ($name + '.dds')
        $previewPath = Join-Path $previewRoot ($name + '_preview.png')
        $button = [UnitButtonDds]::MakeButton($entry.Source, $size)
        try {
            $button.Save($previewPath, [System.Drawing.Imaging.ImageFormat]::Png)
            [System.IO.File]::WriteAllBytes($ddsPath, [UnitButtonDds]::Encode($button))
        }
        finally { $button.Dispose() }
        $expectedBytes = if ($size -eq 64) { 4224 } else { 16512 }
        $bytes = [System.IO.File]::ReadAllBytes($ddsPath)
        if ($bytes.Length -ne $expectedBytes -or [System.Text.Encoding]::ASCII.GetString($bytes, 84, 4) -ne 'DXT3') { throw "Invalid $size-pixel DDS for $($entry.Type)." }
    }
    $implementationRows += [pscustomobject]@{
        CivicType = $entry.Type
        CivicOption = $entry.Option
        ConceptPNG = $entry.Concept
        Installed64DDS = "Assets/Art/Interface/Buttons/Civics/$($entry.Type)_64.dds"
        Installed128DDS = "Assets/Art/Interface/Buttons/Civics/$($entry.Type)_128.dds"
        ButtonReference = "Art/Interface/Buttons/Civics/$($entry.Type)_128.dds"
        IntegrationState = 'Installed in FTTW-R Test'
    }
}
$newXml = [regex]::Replace($xml, '(?s)<CivicInfo>.*?</CivicInfo>', [System.Text.RegularExpressions.MatchEvaluator]{
    param($match)
    $block = $match.Value
    $typeMatch = [regex]::Match($block, '<Type>(CIVIC_[A-Z0-9_]+)</Type>')
    if (-not $typeMatch.Success) { return $block }
    $type = $typeMatch.Groups[1].Value
    $buttonMatches = [regex]::Matches($block, '<Button>.*?</Button>')
    if ($buttonMatches.Count -ne 1) { throw "Expected one Button node in $type; found $($buttonMatches.Count)." }
    return [regex]::Replace($block, '<Button>.*?</Button>', "<Button>Art/Interface/Buttons/Civics/$($type)_128.dds</Button>", 1)
})
$newXmlTypes = @([regex]::Matches($newXml, '<Type>(CIVIC_[A-Z0-9_]+)</Type>') | ForEach-Object { $_.Groups[1].Value })
$buttonReferences = @([regex]::Matches($newXml, '<Button>Art/Interface/Buttons/Civics/(CIVIC_[A-Z0-9_]+)_128\.dds</Button>') | ForEach-Object { $_.Groups[1].Value })
if ($newXmlTypes.Count -ne 25 -or $buttonReferences.Count -ne 25 -or @($buttonReferences | Sort-Object -Unique).Count -ne 25) { throw 'Civic XML button wiring did not produce 25 unique custom references.' }
[xml]$xmlCheck = $newXml
[System.IO.File]::WriteAllText($xmlPath, $newXml, [System.Text.UTF8Encoding]::new($false))
Copy-Item -LiteralPath $PSCommandPath -Destination (Join-Path $sourceRoot 'InstallCivicButtonArt.ps1') -Force
$implementationRows | Export-Csv -LiteralPath (Join-Path $artRoot 'Implementation\FTTWR_Test_Civic_Button_Implementation.csv') -NoTypeInformation -Encoding UTF8
$progressRows = @($rows)
foreach ($row in $progressRows) {
    $row | Add-Member -NotePropertyName Installed64DDS -NotePropertyValue "Assets/Art/Interface/Buttons/Civics/$($row.CivicType)_64.dds" -Force
    $row | Add-Member -NotePropertyName Installed128DDS -NotePropertyValue "Assets/Art/Interface/Buttons/Civics/$($row.CivicType)_128.dds" -Force
    $row | Add-Member -NotePropertyName IntegrationState -NotePropertyValue 'Installed in FTTW-R Test' -Force
    if ($row.SkinToneReview -like '*pending review*') { $row.SkinToneReview = 'Included in user-approved full civic set' }
}
$progressRows | Export-Csv -LiteralPath $manifestPath -NoTypeInformation -Encoding UTF8
Write-Output "Installed $($concepts.Count) civic icons as 64px and 128px DXT3 DDS pairs; updated all civic Button references."
Write-Output "Backup: $backupRoot"
