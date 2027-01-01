$ErrorActionPreference = 'Stop'
$sourceRoot = $PSScriptRoot
$modRoot = [System.IO.Path]::GetFullPath((Join-Path $sourceRoot '..\..\..\..\..\..'))
$bonusXmlPath = Join-Path $modRoot 'Assets\XML\Terrain\CIV4BonusInfos.xml'
$artXmlPath = Join-Path $modRoot 'Assets\XML\Art\CIV4ArtDefines_Bonus.xml'
$manifestPath = Join-Path $sourceRoot 'BonusResourceHighQualityManifest.json'
$csvPath = Join-Path $sourceRoot 'BONUS_RESOURCE_BUTTON_ART_IMPLEMENTATION.csv'

$aliasSources = @{
    'BONUS_BEHAVIOURAL_MODEL' = 'ART_DEF_BONUS_BOOKS'
    'BONUS_BOUNTY_HUNTER' = 'ART_DEF_BONUS_BOOKS'
    'BONUS_CITIZEN_POLICE' = 'ART_DEF_BONUS_BOOKS'
    'BONUS_EDUCATION' = 'ART_DEF_BONUS_BOOKS'
    'BONUS_SAFETY_STANDARDS' = 'ART_DEF_BONUS_BOOKS'
    'BONUS_MUNICIPAL_SUPPLY' = 'ART_DEF_BONUS_CANNED_FOOD'
    'BONUS_BOTTLE_CAPS' = 'ART_DEF_BONUS_GOLD'
    'BONUS_CHAMPION' = 'ART_DEF_BONUS_GOLD'
    'BONUS_CURRENCY_TRUST' = 'ART_DEF_BONUS_GOLD'
    'BONUS_PRINTED_CURRENCY' = 'ART_DEF_BONUS_GOLD'
    'BONUS_SENATOR' = 'ART_DEF_BONUS_GOLD'
    'BONUS_TRIBUTE' = 'ART_DEF_BONUS_GOLD'
    'BONUS_RECRUITS_ADVANCED' = 'ART_DEF_BONUS_MOVIES'
    'BONUS_RECRUITS_VETERAN' = 'ART_DEF_BONUS_MOVIES'
}

function Read-Utf8Xml([string]$path) {
    $bytes = [System.IO.File]::ReadAllBytes($path)
    $hasBom = $bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191
    $offset = if ($hasBom) { 3 } else { 0 }
    $encoding = [System.Text.UTF8Encoding]::new($false)
    [pscustomobject]@{ Text=$encoding.GetString($bytes,$offset,$bytes.Length-$offset); HasBom=$hasBom; Encoding=$encoding }
}

function Write-Utf8Xml([string]$path,[string]$text,[bool]$hasBom,[System.Text.Encoding]$encoding) {
    $body = $encoding.GetBytes($text)
    if ($hasBom) {
        $bytes = [byte[]]::new($body.Length + 3)
        $bytes[0] = 239; $bytes[1] = 187; $bytes[2] = 191
        [Array]::Copy($body,0,$bytes,3,$body.Length)
    } else { $bytes = $body }
    [System.IO.File]::WriteAllBytes($path,$bytes)
}

$bonusState = Read-Utf8Xml $bonusXmlPath
$artState = Read-Utf8Xml $artXmlPath
[xml]$bonusXml = $bonusState.Text
[xml]$artXml = $artState.Text
$bonusInfos = @($bonusXml.SelectNodes("//*[local-name()='BonusInfo']"))
if ($bonusInfos.Count -ne 49) { throw "Expected 49 BonusInfo records; found $($bonusInfos.Count)." }

$bonusTypeRows = @()
$desiredArtByBonus = @{}
$sourceArtByBonus = @{}
foreach ($bonus in $bonusInfos) {
    $bonusType = $bonus.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $sourceArt = $bonus.SelectSingleNode("./*[local-name()='ArtDefineTag']").InnerText.Trim()
    $desiredArt = if ($aliasSources.ContainsKey($bonusType)) { "ART_DEF_$bonusType" } else { $sourceArt }
    $desiredArtByBonus[$bonusType] = $desiredArt
    $sourceArtByBonus[$bonusType] = $sourceArt
    $bonusTypeRows += [pscustomobject]@{ BonusType=$bonusType; SourceArtType=$sourceArt; ArtType=$desiredArt }
}
if (@($desiredArtByBonus.Values | Sort-Object -Unique).Count -ne 49) { throw 'The new bonus art tags are not unique.' }

$artBlocks = [regex]::Matches($artState.Text,'(?s)<BonusArtInfo\b[^>]*>.*?</BonusArtInfo>')
$blockByType = @{}
foreach ($match in $artBlocks) {
    $typeMatch = [regex]::Match($match.Value,'<Type>\s*([^<]+?)\s*</Type>')
    if (-not $typeMatch.Success) { throw 'Found a BonusArtInfo without a Type.' }
    $blockByType[$typeMatch.Groups[1].Value.Trim()] = $match.Value
}

$cloneBlocks = @()
foreach ($row in $bonusTypeRows) {
    if ($row.ArtType -notin $blockByType.Keys) {
        $sourceArt = $sourceArtByBonus[$row.BonusType]
        if (-not $blockByType.ContainsKey($sourceArt)) { throw "Cannot clone missing base art definition $sourceArt for $($row.BonusType)." }
        $block = $blockByType[$sourceArt]
        $block = [regex]::Replace($block,'<Type>.*?</Type>',"<Type>$($row.ArtType)</Type>",1)
        $cloneBlocks += $block
        $blockByType[$row.ArtType] = $block
    }
}

$artText = $artState.Text
if ($cloneBlocks.Count -gt 0) {
    $closingIndex = $artText.LastIndexOf('</BonusArtInfos>')
    if ($closingIndex -lt 0) { throw 'Could not find the closing BonusArtInfos tag.' }
    $eol = if ($artText.Contains("`r`n")) { "`r`n" } else { "`n" }
    $insert = ($cloneBlocks -join $eol) + $eol
    $artText = $artText.Insert($closingIndex,$insert)
}

$buttonByArtType = @{}
foreach ($row in $bonusTypeRows) {
    $stem = $row.BonusType
    $buttonByArtType[$row.ArtType] = "Art/Interface/Buttons/BonusResources/BonusButtonArt/${stem}_128.dds"
}

$script:changedArtInfoCount = 0
$buttonEvaluator = [System.Text.RegularExpressions.MatchEvaluator]{
    param($match)
    $block = $match.Value
    $typeMatch = [regex]::Match($block,'<Type>\s*([^<]+?)\s*</Type>')
    if (-not $typeMatch.Success) { throw 'BonusArtInfo block has no Type.' }
    $artType = $typeMatch.Groups[1].Value.Trim()
    if (-not $buttonByArtType.ContainsKey($artType)) { return $block }
    if ([regex]::Matches($block,'<Button>.*?</Button>').Count -ne 1) { throw "Expected one Button in $artType." }
    $script:changedArtInfoCount++
    return [regex]::Replace($block,'<Button>.*?</Button>',"<Button>$($buttonByArtType[$artType])</Button>",1)
}
$artText = [regex]::Replace($artText,'(?s)<BonusArtInfo\b[^>]*>.*?</BonusArtInfo>',$buttonEvaluator)
if ($script:changedArtInfoCount -ne 49) { throw "Expected to wire 49 art definitions; changed $script:changedArtInfoCount." }

$script:changedBonusCount = 0
$bonusEvaluator = [System.Text.RegularExpressions.MatchEvaluator]{
    param($match)
    $block = $match.Value
    $typeMatch = [regex]::Match($block,'<Type>\s*([^<]+?)\s*</Type>')
    if (-not $typeMatch.Success) { throw 'BonusInfo block has no Type.' }
    $bonusType = $typeMatch.Groups[1].Value.Trim()
    if (-not $aliasSources.ContainsKey($bonusType)) { return $block }
    if ([regex]::Matches($block,'<ArtDefineTag>.*?</ArtDefineTag>').Count -ne 1) { throw "Expected one ArtDefineTag in $bonusType." }
    $script:changedBonusCount++
    return [regex]::Replace($block,'<ArtDefineTag>.*?</ArtDefineTag>',"<ArtDefineTag>$($desiredArtByBonus[$bonusType])</ArtDefineTag>",1)
}
$bonusText = [regex]::Replace($bonusState.Text,'(?s)<BonusInfo\b[^>]*>.*?</BonusInfo>',$bonusEvaluator)
if ($script:changedBonusCount -ne $aliasSources.Count) { throw "Expected to split $($aliasSources.Count) shared bonus art tags; changed $script:changedBonusCount." }

$backupRoot = Join-Path $modRoot ("_CodexBackups\BonusResourceArtHighQuality-{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
Copy-Item -LiteralPath $bonusXmlPath -Destination (Join-Path $backupRoot 'CIV4BonusInfos.xml')
Copy-Item -LiteralPath $artXmlPath -Destination (Join-Path $backupRoot 'CIV4ArtDefines_Bonus.xml')
Write-Utf8Xml $artXmlPath $artText $artState.HasBom $artState.Encoding
Write-Utf8Xml $bonusXmlPath $bonusText $bonusState.HasBom $bonusState.Encoding

[xml]$writtenBonus = Get-Content -LiteralPath $bonusXmlPath -Raw
[xml]$writtenArt = Get-Content -LiteralPath $artXmlPath -Raw
$writtenBonusInfos = @($writtenBonus.SelectNodes("//*[local-name()='BonusInfo']"))
$writtenArtInfos = @($writtenArt.SelectNodes("//*[local-name()='BonusArtInfo']"))
$resolvedTypes = @{}
foreach ($bonus in $writtenBonusInfos) {
    $bonusType = $bonus.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $artType = $bonus.SelectSingleNode("./*[local-name()='ArtDefineTag']").InnerText.Trim()
    if ($resolvedTypes.ContainsKey($artType)) { throw "Duplicate active art tag remains: $artType" }
    $resolvedTypes[$artType] = $bonusType
    $art = $writtenArtInfos | Where-Object { $_.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim() -eq $artType } | Select-Object -First 1
    if (-not $art) { throw "Missing new BonusArtInfo $artType for $bonusType." }
    $button = $art.SelectSingleNode("./*[local-name()='Button']").InnerText.Trim()
    $buttonFile = Join-Path $modRoot ('Assets\' + $button.Replace('/','\'))
    if (-not (Test-Path -LiteralPath $buttonFile -PathType Leaf)) { throw "Missing 128px button for ${bonusType}: $buttonFile" }
}
if ($resolvedTypes.Count -ne 49) { throw "Expected 49 unique active art tags; found $($resolvedTypes.Count)." }

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
foreach ($entry in $manifest.entries) {
    $entry.art_type = $desiredArtByBonus[$entry.bonus_type]
    $entry.button_64 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($entry.stem)_64.dds"
    $entry.button_128 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($entry.stem)_128.dds"
}
$manifest | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $manifestPath -Encoding UTF8
$csvRows = foreach ($entry in $manifest.entries) {
    [pscustomobject]@{ BonusType=$entry.bonus_type; SourceArtType=$entry.source_art_type; ArtType=$entry.art_type; SourcePNG=$entry.source_png; Button64=$entry.button_64; Button128=$entry.button_128 }
}
$csvRows | Export-Csv -LiteralPath $csvPath -NoTypeInformation -Encoding UTF8
Write-Output "Wired 49 unique bonus resource buttons at 128px and split $script:changedBonusCount shared art tags. Backup: $backupRoot"
