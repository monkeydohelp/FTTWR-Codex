param(
    [string]$ModRoot = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = 'Stop'

function Get-ElementChild {
    param([System.Xml.XmlNode]$Node, [string]$Name)
    foreach ($child in $Node.ChildNodes) {
        if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element -and $child.LocalName -eq $Name) {
            return $child
        }
    }
    return $null
}

function Get-ElementText {
    param([System.Xml.XmlNode]$Node, [string]$Name)
    $child = Get-ElementChild -Node $Node -Name $Name
    if ($null -eq $child) { return '' }
    return $child.InnerText.Trim()
}

$buildingPath = Join-Path $ModRoot 'Assets\XML\Buildings\CIV4BuildingInfos.xml'
$civicPath = Join-Path $ModRoot 'Assets\XML\GameInfo\CIV4CivicInfos.xml'
$techPath = Join-Path $ModRoot 'Assets\XML\Technologies\CIV4TechInfos.xml'

foreach ($path in @($buildingPath, $civicPath, $techPath)) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Required XML file not found: $path"
    }
}

$buildingDoc = [System.Xml.XmlDocument]::new()
$civicDoc = [System.Xml.XmlDocument]::new()
$techDoc = [System.Xml.XmlDocument]::new()
$buildingDoc.Load($buildingPath)
$civicDoc.Load($civicPath)
$techDoc.Load($techPath)

$civicTech = @{}
foreach ($civicInfo in $civicDoc.SelectNodes("//*[local-name()='CivicInfo']")) {
    $civicType = Get-ElementText -Node $civicInfo -Name 'Type'
    if (-not $civicType) { continue }
    $civicTech[$civicType] = Get-ElementText -Node $civicInfo -Name 'TechPrereq'
}

$knownTech = @{}
foreach ($techInfo in $techDoc.SelectNodes("//*[local-name()='TechInfo']")) {
    $techType = Get-ElementText -Node $techInfo -Name 'Type'
    if ($techType) { $knownTech[$techType] = $true }
}

$findings = [System.Collections.Generic.List[object]]::new()
$unknownTechs = [System.Collections.Generic.List[object]]::new()
foreach ($buildingInfo in $buildingDoc.SelectNodes("//*[local-name()='BuildingInfo']")) {
    $buildingType = Get-ElementText -Node $buildingInfo -Name 'Type'
    if (-not $buildingType) { continue }

    # This check is deliberately limited to buildings with no direct tech gate.
    $buildingTech = Get-ElementText -Node $buildingInfo -Name 'PrereqTech'
    if ($buildingTech -and $buildingTech -ne 'NONE') { continue }

    foreach ($groupName in @('PrereqAndCivics', 'PrereqOrCivics')) {
        $group = Get-ElementChild -Node $buildingInfo -Name $groupName
        if ($null -eq $group) { continue }
        foreach ($civicNode in $group.ChildNodes) {
            if ($civicNode.NodeType -ne [System.Xml.XmlNodeType]::Element -or $civicNode.LocalName -ne 'Civic') { continue }
            $civicType = $civicNode.InnerText.Trim()
            if (-not $civicType -or -not $civicTech.ContainsKey($civicType)) { continue }
            $techType = $civicTech[$civicType]
            if (-not $techType -or $techType -eq 'NONE') { continue }
            if (-not $knownTech.ContainsKey($techType)) {
                $unknownTechs.Add([pscustomobject]@{ Building = $buildingType; Civic = $civicType; Tech = $techType })
                continue
            }
            $findings.Add([pscustomobject]@{ Building = $buildingType; Civic = $civicType; CivicTech = $techType; CivicGroup = $groupName })
        }
    }
}

if ($unknownTechs.Count -gt 0) {
    $unknownTechs | Sort-Object Building, Civic | Format-Table -AutoSize
    Write-Error 'Civic prerequisite references a technology ID that is absent from CIV4TechInfos.xml.'
    exit 2
}

if ($findings.Count -gt 0) {
    $findings | Sort-Object Building, Civic | Format-Table -AutoSize
    Write-Host "FAIL: $($findings.Count) building/civic prerequisite pair(s) have no direct building tech prerequisite."
    exit 1
}

Write-Host 'PASS: no building with PrereqTech NONE/empty is missing the technology prerequisite of its civic.'
exit 0
