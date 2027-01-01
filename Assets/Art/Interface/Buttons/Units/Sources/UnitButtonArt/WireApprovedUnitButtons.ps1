param([string[]]$UnitTypes = @())
$ErrorActionPreference = 'Stop'

$modRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..\..\..\..\..'))
$buttonRoot = Join-Path $modRoot 'Assets\Art\Interface\Buttons\Units\UnitButtonArt'
$unitPath = Join-Path $modRoot 'Assets\XML\Units\CIV4UnitInfos.xml'
$artPath = Join-Path $modRoot 'Assets\XML\Art\CIV4ArtDefines_Unit.xml'
$stylePath = Join-Path $modRoot 'Assets\XML\Civilizations\CIV4UnitArtStyleTypeInfos.xml'

$approvedUnits = @(
    'UNIT_WORKER','UNIT_AID_WORKER','UNIT_SURVIVALISM_FORAGER','UNIT_SKAVENGER',
    'UNIT_SETTLER','UNIT_SPY','UNIT_ARMED_SURVIVOR','UNIT_CROSSBOW_ARMED_SURVIVOR',
    'UNIT_WORKBOAT','UNIT_ARTIST','UNIT_SCIENTIST','UNIT_SCOUT','UNIT_DEATHCLAW',
    'UNIT_FIELD_COMMANDER','UNIT_TOWN_MILITIA','UNIT_TOWN_MILITIA_REGIMENT',
    'UNIT_TOWN_GUARD_REGIMENT_METAL_ARMOR','UNIT_TOWN_GUARD_REGIMENT_COMBAT_ARMOR',
    'UNIT_CITY_GUARD','UNIT_GIANT_ANT','UNIT_SURVIVOR','UNIT_WANDERER','UNIT_MOLE_RAT',
    'UNIT_RAD_SCORPION','UNIT_APC_GUARD','UNIT_APC_RANGED','UNIT_APC_MELEE','UNIT_SLAVER',
    'UNIT_SLAVE','UNIT_CHAIN_GANG','UNIT_TOWN_GUARD','UNIT_TOWN_GUARD_METAL_ARMOR',
    'UNIT_TOWN_GUARD_COMBAT_ARMOR','UNIT_EXECUTIVE_GUN_RUNNERS','UNIT_TANK',
    'UNIT_TACTICAL_NUKE','UNIT_IMMIGRANT','UNIT_T51B_POWER_ARMOR',
    'UNIT_T51B_POWER_ARMOR_WITH_MINIGUN','UNIT_T51B_POWER_ARMOR_WITH_PLASMA_GUN',
    'UNIT_T51B_POWER_ARMOR_WITH_POWER_WEAPONS','UNIT_ADVANCED_POWER_ARMOR',
    'UNIT_ADVANCED_POWER_ARMOR_WITH_POWER_WEAPON','UNIT_ADVANCED_POWER_ARMOR_WITH_MINIGUN',
    'UNIT_ADVANCED_POWER_ARMOR_WITH_GAUSS_MINIGUN',
    'UNIT_ADVANCED_POWER_ARMOR_WITH_PLASMA_RIFLE','UNIT_STEALTH_POWER_ARMOR',
    'UNIT_HEAVY_MACHINE_GUNNER','UNIT_HEAVY_GATLING_GUNNER'
)
if ($approvedUnits.Count -ne 49) { throw "Expected 49 approved units, found $($approvedUnits.Count)." }
if ($UnitTypes.Count -gt 0) { $approvedUnits = @($approvedUnits | Where-Object {$_ -in $UnitTypes}) }

function Get-DirectChild([System.Xml.XmlNode]$node, [string]$name) {
    foreach ($child in $node.ChildNodes) {
        if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element -and $child.LocalName -eq $name) {
            return $child
        }
    }
    return $null
}
function Set-ArtButton([System.Xml.XmlElement]$artInfo, [string]$unit) {
    $button = Get-DirectChild $artInfo 'Button'
    if ($null -eq $button) { throw "Missing Button in art definition." }
    $button.InnerText = ('Art/Interface/Buttons/Units/UnitButtonArt/{0}_64.dds' -f $unit)
}
function Get-UnitInfo([System.Xml.XmlDocument]$document, [string]$unit) {
    foreach ($node in $document.GetElementsByTagName('UnitInfo')) {
        $type = Get-DirectChild $node 'Type'
        if ($null -ne $type -and $type.InnerText -eq $unit) { return $node }
    }
    return $null
}
function Get-StyleInfo([System.Xml.XmlDocument]$document, [string]$style) {
    foreach ($node in $document.GetElementsByTagName('UnitArtStyleTypeInfo')) {
        $type = Get-DirectChild $node 'Type'
        if ($null -ne $type -and $type.InnerText -eq $style) { return $node }
    }
    return $null
}

$unitDoc = New-Object System.Xml.XmlDocument
$unitDoc.PreserveWhitespace = $true
$unitDoc.Load($unitPath)
$artDoc = New-Object System.Xml.XmlDocument
$artDoc.PreserveWhitespace = $true
$artDoc.Load($artPath)
$styleDoc = New-Object System.Xml.XmlDocument
$styleDoc.PreserveWhitespace = $true
$styleDoc.Load($stylePath)

$artIndex = @{}
foreach ($artInfo in $artDoc.GetElementsByTagName('UnitArtInfo')) {
    $type = Get-DirectChild $artInfo 'Type'
    if ($null -ne $type) { $artIndex[$type.InnerText] = $artInfo }
}
$artParent = $artDoc.GetElementsByTagName('UnitArtInfos')[0]
if ($null -eq $artParent) { throw 'Could not find UnitArtInfos in art definitions.' }

$wiredUnitCount = 0
foreach ($unit in $approvedUnits) {
    $unitInfo = Get-UnitInfo $unitDoc $unit
    if ($null -eq $unitInfo) { throw "No UnitInfo found for $unit." }
    $refs = @($unitInfo.SelectNodes(".//*[local-name()='EarlyArtDefineTag' or local-name()='MiddleArtDefineTag' or local-name()='LateArtDefineTag']"))
    if ($refs.Count -eq 0) { throw "No unit art references found for $unit." }
    $map = @{}
    $index = 1
    $sourceTypes = @($refs | ForEach-Object { $_.InnerText } | Where-Object { $_ -and $_ -ne 'NONE' } | Select-Object -Unique)
    foreach ($sourceType in $sourceTypes) {
        if (-not $artIndex.ContainsKey($sourceType)) { throw "Missing art definition '$sourceType' for $unit." }
        $ownerPrefix = 'ART_DEF_UNIT_BUTTON_{0}_DEFAULT_' -f $unit
        if ($sourceType.StartsWith($ownerPrefix, [System.StringComparison]::Ordinal)) {
            $targetType = $sourceType
            Set-ArtButton $artIndex[$sourceType] $unit
        }
        else {
            $targetType = '{0}{1}' -f $ownerPrefix,$index
            $clone = [System.Xml.XmlElement]$artIndex[$sourceType].CloneNode($true)
            (Get-DirectChild $clone 'Type').InnerText = $targetType
            Set-ArtButton $clone $unit
            $artParent.AppendChild($clone) | Out-Null
            $artIndex[$targetType] = $clone
        }
        $map[$sourceType] = $targetType
        $index++
    }
    foreach ($ref in $refs) {
        if ($ref.InnerText -and $ref.InnerText -ne 'NONE' -and $map.ContainsKey($ref.InnerText)) {
            $ref.InnerText = $map[$ref.InnerText]
        }
    }
    $wiredUnitCount++
}

$genericStyles = @('UNIT_ARTSTYLE_ASIAN','UNIT_ARTSTYLE_EUROPEAN','UNIT_ARTSTYLE_GRECO_ROMAN','UNIT_ARTSTYLE_SOUTH_AMERICA')
$wiredStyleEntryCount = 0
foreach ($styleName in $genericStyles) {
    $styleInfo = Get-StyleInfo $styleDoc $styleName
    if ($null -eq $styleInfo) { continue }
    foreach ($styleUnit in $styleInfo.SelectNodes(".//*[local-name()='StyleUnit']")) {
        $unitTypeNode = Get-DirectChild $styleUnit 'UnitType'
        if ($null -eq $unitTypeNode -or $unitTypeNode.InnerText -notin $approvedUnits) { continue }
        $unit = $unitTypeNode.InnerText
        $refs = @($styleUnit.SelectNodes(".//*[local-name()='EarlyArtDefineTag' or local-name()='MiddleArtDefineTag' or local-name()='LateArtDefineTag']"))
        if ($refs.Count -eq 0) { continue }
        $styleSuffix = $styleName.Replace('UNIT_ARTSTYLE_', '')
        $map = @{}
        $index = 1
        $sourceTypes = @($refs | ForEach-Object { $_.InnerText } | Where-Object { $_ -and $_ -ne 'NONE' } | Select-Object -Unique)
        foreach ($sourceType in $sourceTypes) {
            if (-not $artIndex.ContainsKey($sourceType)) { throw "Missing style art definition '$sourceType' for $unit in $styleName." }
            $ownerPrefix = 'ART_DEF_UNIT_BUTTON_{0}_{1}_' -f $unit,$styleSuffix
            if ($sourceType.StartsWith($ownerPrefix, [System.StringComparison]::Ordinal)) {
                $targetType = $sourceType
                Set-ArtButton $artIndex[$sourceType] $unit
            }
            else {
                $targetType = '{0}{1}' -f $ownerPrefix,$index
                $clone = [System.Xml.XmlElement]$artIndex[$sourceType].CloneNode($true)
                (Get-DirectChild $clone 'Type').InnerText = $targetType
                Set-ArtButton $clone $unit
                $artParent.AppendChild($clone) | Out-Null
                $artIndex[$targetType] = $clone
            }
            $map[$sourceType] = $targetType
            $index++
        }
        foreach ($ref in $refs) {
            if ($ref.InnerText -and $ref.InnerText -ne 'NONE' -and $map.ContainsKey($ref.InnerText)) {
                $ref.InnerText = $map[$ref.InnerText]
            }
        }
        $wiredStyleEntryCount++
    }
}

foreach ($artInfo in $artDoc.GetElementsByTagName('UnitArtInfo')) {
    $button = Get-DirectChild $artInfo 'Button'
    $type = Get-DirectChild $artInfo 'Type'
    if ($null -eq $type -or $null -eq $button -or $button.InnerText -notmatch '^Art/Interface/Buttons/Units/UnitButtonArt/(UNIT_[A-Z0-9_]+)_64\.dds$') { continue }
    $relative = $button.InnerText.Replace('/', [System.IO.Path]::DirectorySeparatorChar)
$file = Join-Path $modRoot (Join-Path 'Assets' $relative)
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Button output is missing for $($type.InnerText): $file" }
}

$staged = @()
$documents = @(
    [pscustomobject]@{ Document = $unitDoc; Path = $unitPath },
    [pscustomobject]@{ Document = $artDoc; Path = $artPath },
    [pscustomobject]@{ Document = $styleDoc; Path = $stylePath }
)
foreach ($item in $documents) {
    $temp = '{0}.unitbutton-stage' -f $item.Path
    $item.Document.Save($temp)
    $check = New-Object System.Xml.XmlDocument
    $check.Load($temp)
    $staged += [pscustomobject]@{ Temp = $temp; Path = $item.Path }
}
foreach ($item in $staged) {
    Move-Item -LiteralPath $item.Temp -Destination $item.Path -Force
}

Write-Output ("Wired {0} approved unit types and {1} generic art-style entries." -f $wiredUnitCount, $wiredStyleEntryCount)
Write-Output 'Faction-specific style entries remain untouched.'
