$ErrorActionPreference = 'Stop'
function Get-Sha256Hex([string]$Path) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $stream = [System.IO.File]::OpenRead($Path)
    try {
        $bytes = $sha.ComputeHash($stream)
        return ([System.BitConverter]::ToString($bytes)).Replace('-', '')
    } finally {
        $stream.Dispose()
        $sha.Dispose()
    }
}
$modRoot = 'C:\Program Files (x86)\Steam\steamapps\common\Sid Meier''s Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test'
$sourceRoot = Join-Path $modRoot 'CvGameCoreDLL_Source'
$proj = Join-Path $sourceRoot 'Project'
$out = Join-Path $env:TEMP 'FTTWR-Recruitment-LocalSpecialist-20261215-vc71-local01'
$deps = $env:FTTWR_BUILD_DEPS
if ([string]::IsNullOrWhiteSpace($deps)) {
    throw 'Set FTTWR_BUILD_DEPS to the dependency root containing Boost-1.32.0 and Python24.'
}
$cl = 'C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003\bin\cl.exe'
$link = 'C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003\bin\link.exe'
$rc = 'C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A\bin\rc.exe'
$toolkit = 'C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003'
$psdk = 'C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A'
$log = Join-Path $modRoot 'DevKit\Reports\20261215-recruitment-local-specialist-vc71-local01-build.log'

if (-not (Test-Path -LiteralPath $sourceRoot)) { throw "C source root missing: $sourceRoot" }
if (Test-Path -LiteralPath $out) { throw "Refusing to overwrite build output: $out" }
if (Test-Path -LiteralPath $log) { throw "Refusing to overwrite build log: $log" }
foreach ($required in @($cl, $link, $rc,
    (Join-Path $deps 'Boost-1.32.0\include'),
    (Join-Path $deps 'Python24\include'),
    (Join-Path $deps 'Boost-1.32.0\libs\boost_python-vc71-mt-1_32.lib'),
    (Join-Path $deps 'Python24\libs\python24.lib'))) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Build dependency missing: $required" }
}

New-Item -ItemType Directory -Path $out | Out-Null
$salInclude = 'C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\include'
$env:INCLUDE = "$sourceRoot;$toolkit\include;$psdk\Include;$psdk\Include\mfc;$salInclude"
$env:LIB = "$toolkit\lib;$psdk\Lib"
$env:Path = 'C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin;' + $env:Path
$common = @('/nologo','/O2','/G7','/arch:SSE2','/DWIN32','/D_WINDOWS','/D_USRDLL',
    '/DNDEBUG','/Zd','/DFASSERT_ENABLE','/MD','/GR','/Gy','/EHsc','/Gd','/Gm-','/WX','/W4',
    ('/Fd' + (Join-Path $out 'CvGameCoreDLL.pdb')),
    ('/I' + (Join-Path $deps 'Boost-1.32.0\include')),
    ('/I' + (Join-Path $deps 'Python24\include')),
    ('/I' + (Join-Path $toolkit 'include')),
    ('/I' + (Join-Path $psdk 'Include')),
    ('/I' + (Join-Path $psdk 'Include\mfc')),
    ('/I' + $salInclude),
    ('/I' + $sourceRoot))
[IO.File]::WriteAllText($log, 'FTTW-R Test VC7.1 Recruitment local specialist Assert build ' + (Get-Date).ToString('o') + "`r`n")
Push-Location -LiteralPath $proj
try {
    Add-Content -LiteralPath $log -Value '--- PCH ---'
    $preArgs = $common + @('/YcCvGameCoreDLL.h',
        ('/Fp' + (Join-Path $out 'CvGameCoreDLL.pch')),
        ('/Fo' + (Join-Path $out '_precompile.obj')),
        '/c',(Join-Path $sourceRoot '_precompile.cpp'))
    & $cl @preArgs 2>&1 | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { throw "PCH compile failed: $LASTEXITCODE" }

    $cppFiles = @(Get-ChildItem -LiteralPath $sourceRoot -File -Filter '*.cpp' |
        Where-Object { $_.Name -ne '_precompile.cpp' } | Sort-Object Name)
    Add-Content -LiteralPath $log -Value ('--- source count ' + ($cppFiles.Count + 1) + ' ---')
    $compiled = 1
    foreach ($file in $cppFiles) {
        $obj = Join-Path $out ($file.BaseName + '.obj')
        $args = $common + @('/YuCvGameCoreDLL.h',
            ('/Fp' + (Join-Path $out 'CvGameCoreDLL.pch')),
            ('/Fo' + $obj),'/c',$file.FullName)
        & $cl @args 2>&1 | Tee-Object -FilePath $log -Append
        if ($LASTEXITCODE -ne 0) { throw "Compile failed for $($file.Name): $LASTEXITCODE" }
        if (-not (Test-Path -LiteralPath $obj)) { throw "Object missing for $($file.Name)" }
        $compiled++
    }

    Add-Content -LiteralPath $log -Value '--- resource ---'
    $res = Join-Path $out 'CvGameCoreDLL.res'
    $rcArgs = @('/nologo',('/fo' + $res),
        ('/i' + (Join-Path $toolkit 'include')),
        ('/i' + (Join-Path $psdk 'Include')),
        ('/i' + $sourceRoot),(Join-Path $proj 'CvGameCoreDLL.rc'))
    & $rc @rcArgs 2>&1 | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { throw "Resource compile failed: $LASTEXITCODE" }
    if (-not (Test-Path -LiteralPath $res)) { throw 'Resource output missing' }

    Add-Content -LiteralPath $log -Value '--- link ---'
    $dll = Join-Path $out 'CvGameCoreDLL.dll'
    $pdb = Join-Path $out 'CvGameCoreDLL.pdb'
    $map = Join-Path $out 'CvGameCoreDLL.map'
    $rsp = Join-Path $out 'link.rsp'
    $linkLines = @('/DLL','/NOLOGO','/SUBSYSTEM:WINDOWS','/LARGEADDRESSAWARE',
        '/TLBID:1','/MACHINE:X86','/INCREMENTAL:NO','/OPT:REF','/OPT:ICF','/DEBUG',
        ('/PDB:"' + $pdb + '"'),('/MAP:"' + $map + '"'),
        ('/OUT:"' + $dll + '"'),('/DEF:"' + (Join-Path $proj 'CvGameCoreDLL.def') + '"'),
        ('/LIBPATH:"' + (Join-Path $deps 'Python24\libs') + '"'),
        ('/LIBPATH:"' + (Join-Path $deps 'Boost-1.32.0\libs') + '"'),
        ('/LIBPATH:"' + (Join-Path $toolkit 'lib') + '"'),
        ('/LIBPATH:"' + (Join-Path $psdk 'Lib') + '"'),
        'boost_python-vc71-mt-1_32.lib','winmm.lib','user32.lib')
    $linkLines += @($cppFiles | ForEach-Object { '"' + (Join-Path $out ($_.BaseName + '.obj')) + '"' })
    $linkLines += @('"' + (Join-Path $out '_precompile.obj') + '"','"' + $res + '"')
    [IO.File]::WriteAllLines($rsp, $linkLines)
    & $link ('@' + $rsp) 2>&1 | Tee-Object -FilePath $log -Append
    if ($LASTEXITCODE -ne 0) { throw "Link failed: $LASTEXITCODE" }
} finally { Pop-Location }

$dllFile = Get-Item -LiteralPath (Join-Path $out 'CvGameCoreDLL.dll')
$dllHash = Get-Sha256Hex $dllFile.FullName
$pdbFile = Get-Item -LiteralPath (Join-Path $out 'CvGameCoreDLL.pdb')
$pdbHash = Get-Sha256Hex $pdbFile.FullName
Add-Content -LiteralPath $log -Value ('compiled sources=' + $compiled + ' dll size=' + $dllFile.Length + ' sha256=' + $dllHash)
Add-Content -LiteralPath $log -Value ('pdb size=' + $pdbFile.Length + ' sha256=' + $pdbHash)
Write-Output ('compiled sources=' + $compiled + ' dll size=' + $dllFile.Length + ' sha256=' + $dllHash)
Write-Output ('pdb size=' + $pdbFile.Length + ' sha256=' + $pdbHash)
Write-Output ('build output=' + $out)
Write-Output ('build log=' + $log)
