[CmdletBinding()]
param(
	[Parameter(Mandatory = $true, Position = 0)]
	[string]$Path,
	[string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
$culture = [Globalization.CultureInfo]::InvariantCulture
$rows = @(Import-Csv -LiteralPath $Path)
if ($rows.Count -eq 0) {
	throw "No AI unit-mix rows found in '$Path'."
}

$unitRows = @($rows | Where-Object { $_.record_kind -eq 'UNIT' })
$recruitRows = @($rows | Where-Object { $_.record_kind -eq 'RECRUIT' })
if ($unitRows.Count -eq 0 -and $recruitRows.Count -eq 0) {
	throw "The input file has no UNIT or RECRUIT records: '$Path'."
}

if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
	$inputFile = Get-Item -LiteralPath $Path
	$OutputDirectory = Join-Path $inputFile.DirectoryName (
		'AIUnitMix_Summary_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
}
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null

$unitRows | Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIUnitMix_UnitSamples.csv') `
	-NoTypeInformation -Encoding UTF8
$recruitRows | Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIUnitMix_RecruitCitySamples.csv') `
	-NoTypeInformation -Encoding UTF8

$modRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$enumPath = Join-Path $modRoot 'CvGameCoreDLL_Source\CvEnums.h'
$enumText = Get-Content -LiteralPath $enumPath -Raw
$enumMatch = [regex]::Match($enumText,
	'ENUM_START\(UnitAI, UNITAI\)(.*?)ENUM_END\(UnitAI, UNITAI\)',
	[Text.RegularExpressions.RegexOptions]::Singleline)
if (-not $enumMatch.Success) {
	throw "Could not find the UnitAI enum in '$enumPath'."
}
$roleNames = @{}
$roleId = 0
$roleNames['-1'] = 'NO_UNITAI'
foreach ($line in ($enumMatch.Groups[1].Value -split "`r?`n")) {
	$name = ($line -split '//', 2)[0].Trim().TrimEnd(',')
	if ($name -like 'UNITAI_*') {
		$roleNames[[string]$roleId] = $name
		$roleId++
	}
}

# UnitInfo IDs follow the loaded XML order. Keep this mapping as a fallback
# when a raw log has an empty or unavailable unit_type name.
$unitNamesById = @{}
$unitInfoPath = Join-Path $modRoot 'Assets\XML\Units\CIV4UnitInfos.xml'
if (Test-Path -LiteralPath $unitInfoPath) {
	[xml]$unitInfoDocument = Get-Content -LiteralPath $unitInfoPath -Raw
	$unitInfoNodes = $unitInfoDocument.SelectNodes("//*[local-name()='UnitInfo']")
	for ($unitId = 0; $unitId -lt $unitInfoNodes.Count; $unitId++) {
		$typeNode = $unitInfoNodes[$unitId].SelectSingleNode("./*[local-name()='Type']")
		if ($null -ne $typeNode -and -not [string]::IsNullOrWhiteSpace($typeNode.InnerText)) {
			$unitNamesById[[string]$unitId] = $typeNode.InnerText
		}
	}
}

$playerTurnRows = @(
	foreach ($group in ($rows | Group-Object {
		'{0}|{1}|{2}|{3}' -f $_.game_turn, $_.player_id,
			$_.civilization_id, $_.leader_id
	})) {
		$groupRows = @($group.Group)
		$turnUnits = @($groupRows | Where-Object { $_.record_kind -eq 'UNIT' })
		$totalUnits = 0
		$unitTypes = @{}
		foreach ($row in $turnUnits) {
			$count = [int]::Parse([string]$row.unit_count, $culture)
			$totalUnits += $count
			$unitKey = [string]$row.unit_type_id
			if ([string]::IsNullOrWhiteSpace($unitKey)) {
				$unitKey = [string]$row.unit_type
			}
			$unitTypes[$unitKey] = $true
		}
		$first = $groupRows[0]
		[pscustomobject]@{
			GameTurn = [int]$first.game_turn
			PlayerId = [int]$first.player_id
			CivilizationId = [int]$first.civilization_id
			LeaderId = [int]$first.leader_id
			TotalUnits = $totalUnits
			DistinctUnitTypes = $unitTypes.Count
		}
	}
)
$playerTurnRows | Sort-Object GameTurn, PlayerId |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIUnitMix_PlayerTurnSummary.csv') `
		-NoTypeInformation -Encoding UTF8

$unitTypeRows = @(
	foreach ($group in ($unitRows | Group-Object {
		$unitKey = [string]$_.unit_type_id
		if ([string]::IsNullOrWhiteSpace($unitKey)) {
			$unitKey = [string]$_.unit_type
		}
		'{0}|{1}|{2}|{3}|{4}|{5}' -f $_.player_id,
			$_.civilization_id, $_.leader_id, $unitKey,
			$_.category_id, $_.unit_ai_role_id
	})) {
		$groupRows = @($group.Group)
		$counts = @($groupRows | ForEach-Object {
			[int]::Parse([string]$_.unit_count, $culture)
		})
		$first = $groupRows[0]
		$roleKey = [string]$first.unit_ai_role_id
		$unitTypeIdText = [string]$first.unit_type_id
		$unitTypeName = [string]$first.unit_type
		if ([string]::IsNullOrWhiteSpace($unitTypeName) -and
			-not [string]::IsNullOrWhiteSpace($unitTypeIdText)) {
			if ($unitNamesById.ContainsKey($unitTypeIdText)) {
				$unitTypeName = $unitNamesById[$unitTypeIdText]
			} else {
				$unitTypeName = 'UNIT_TYPE_ID_' + $unitTypeIdText
			}
		}
		[pscustomobject]@{
			PlayerId = [int]$first.player_id
			CivilizationId = [int]$first.civilization_id
			LeaderId = [int]$first.leader_id
			UnitTypeId = if ([string]::IsNullOrWhiteSpace($unitTypeIdText)) {
				$null
			} else { [int]::Parse($unitTypeIdText, $culture) }
			UnitType = $unitTypeName
			CategoryId = [int]$first.category_id
			UnitAIRoleId = [int]$first.unit_ai_role_id
			UnitAIRole = if ($roleNames.ContainsKey($roleKey)) {
				$roleNames[$roleKey]
			} else { 'UNMAPPED' }
			SampledTurnsPresent = $groupRows.Count
			MeanCountWhenPresent = [Math]::Round(
				($counts | Measure-Object -Average).Average, 2)
				MaximumCount = ($counts | Measure-Object -Maximum).Maximum
		}
	}
)
$unitTypeRows | Sort-Object PlayerId, UnitType, UnitAIRoleId |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIUnitMix_UnitTypeSummary.csv') `
		-NoTypeInformation -Encoding UTF8

$recruitSummary = @(
	foreach ($group in ($recruitRows | Group-Object {
		'{0}|{1}|{2}|{3}' -f $_.game_turn, $_.player_id,
			$_.civilization_id, $_.recruit_tier
	})) {
		$groupRows = @($group.Group)
		$citySupplied = 0
		$cityAvailable = 0
		foreach ($row in $groupRows) {
			if ([int]$row.recruit_sources -gt 0) { $citySupplied++ }
			if ([int]$row.recruit_available -gt 0) { $cityAvailable++ }
		}
		$connectedRows = @($groupRows | Where-Object {
			[int]$_.plot_group_id -ge 0
		})
		$networkRows = @(
			foreach ($network in ($connectedRows | Group-Object plot_group_id)) {
				$network.Group[0]
			}
		)
		$unconnectedCities = @($groupRows | Where-Object {
			[int]$_.plot_group_id -lt 0
		}).Count
		$networkSourceCopies = 0
		$networksSupplied = 0
		foreach ($row in $networkRows) {
			$sourceCount = [int]$row.recruit_sources
			$networkSourceCopies += $sourceCount
			if ($sourceCount -gt 0) { $networksSupplied++ }
		}
		$first = $groupRows[0]
		$tier = [int]$first.recruit_tier
		$tierName = switch ($tier) {
			0 { 'Basic' }
			1 { 'Advanced' }
			2 { 'Veteran' }
			default { 'Unknown' }
		}
		[pscustomobject]@{
			GameTurn = [int]$first.game_turn
			PlayerId = [int]$first.player_id
			CivilizationId = [int]$first.civilization_id
			RecruitTier = $tierName
			CitiesSampled = $groupRows.Count
			CitiesWithSources = $citySupplied
			CitiesWithAvailableCapacity = $cityAvailable
			CitiesWithoutAvailableCapacity = $groupRows.Count - $cityAvailable
			DistinctPlotGroups = $networkRows.Count
			UnconnectedCities = $unconnectedCities
			PlotGroupsWithSources = $networksSupplied
			SourceCopiesAcrossDistinctPlotGroups = $networkSourceCopies
		}
	}
)
$recruitSummary | Sort-Object GameTurn, PlayerId, RecruitTier |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIUnitMix_RecruitSummary.csv') `
		-NoTypeInformation -Encoding UTF8

Write-Output "Summarized $($unitRows.Count) unit and $($recruitRows.Count) Recruit records into '$OutputDirectory'."
