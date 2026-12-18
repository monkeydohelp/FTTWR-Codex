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
	throw "No AI performance rows found in '$Path'."
}

function Get-PerfNumber([object]$row, [string]$name) {
	$value = [string]$row.$name
	if ([string]::IsNullOrWhiteSpace($value)) {
		return 0.0
	}
	return [double]::Parse($value, $culture)
}

function Get-PerfPercentile([double[]]$values, [double]$percentile) {
	$sorted = @($values | Sort-Object)
	$index = [Math]::Max(0, [Math]::Ceiling($percentile * $sorted.Count) - 1)
	return $sorted[$index]
}

if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
	$inputFile = Get-Item -LiteralPath $Path
	$OutputDirectory = Join-Path $inputFile.DirectoryName (
		'AIPerf_Summary_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
}
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null

$turnSummary = @(
	foreach ($group in ($rows | Group-Object game_turn)) {
		$groupRows = @($group.Group)
		$sum = @{}
		foreach ($column in @(
			'active_window_wall_ms', 'active_window_cpu_ms',
			'turn_total_wall_ms', 'turn_total_cpu_ms', 'found_values_ms',
			'resource_capacity_cache_ms', 'selection_group_ai_update_ms',
			'unit_ai_update_ms', 'power_up_ai_ms',
			'composition_snapshot_ms')) {
			$sum[$column] = 0.0
			foreach ($row in $groupRows) {
				$sum[$column] += Get-PerfNumber $row $column
			}
		}
		$maxTurnMs = 0.0
		$foundCalls = 0
		$cacheCalls = 0
		$groupCalls = 0
		$unitAICalls = 0
		$powerUpCalls = 0
		$compositionSnapshotCalls = 0
		foreach ($row in $groupRows) {
			$maxTurnMs = [Math]::Max($maxTurnMs,
				(Get-PerfNumber $row 'turn_total_wall_ms'))
			$foundCalls += [int](Get-PerfNumber $row 'found_values_calls')
			$cacheCalls += [int](Get-PerfNumber $row 'resource_capacity_cache_calls')
			$groupCalls += [int](Get-PerfNumber $row 'selection_group_ai_update_calls')
			$unitAICalls += [int](Get-PerfNumber $row 'unit_ai_update_calls')
			$powerUpCalls += [int](Get-PerfNumber $row 'power_up_ai_calls')
			$compositionSnapshotCalls += [int](Get-PerfNumber $row 'composition_snapshot_calls')
		}
		[pscustomobject]@{
			GameTurn = [int]$group.Name
			ElapsedTurns = [int]$groupRows[0].elapsed_turns
			AIPlayerTurns = $groupRows.Count
			TotalActiveWallMs = [Math]::Round($sum.active_window_wall_ms, 3)
			TotalActiveCpuMs = [Math]::Round($sum.active_window_cpu_ms, 3)
			TotalPlayerTurnWallMs = [Math]::Round($sum.turn_total_wall_ms, 3)
			TotalPlayerTurnCpuMs = [Math]::Round($sum.turn_total_cpu_ms, 3)
			SlowestPlayerTurnMs = [Math]::Round($maxTurnMs, 3)
			FoundValuesMs = [Math]::Round($sum.found_values_ms, 3)
			FoundValuesCalls = $foundCalls
			ResourceCapacityCacheMs = [Math]::Round($sum.resource_capacity_cache_ms, 3)
			ResourceCapacityCacheCalls = $cacheCalls
			SelectionGroupAIUpdateMs = [Math]::Round($sum.selection_group_ai_update_ms, 3)
			SelectionGroupAIUpdateCalls = $groupCalls
			UnitAIUpdateMs = [Math]::Round($sum.unit_ai_update_ms, 3)
			UnitAIUpdateCalls = $unitAICalls
			PowerUpAIMs = [Math]::Round($sum.power_up_ai_ms, 3)
			PowerUpAICalls = $powerUpCalls
			CompositionSnapshotMs = [Math]::Round($sum.composition_snapshot_ms, 3)
			CompositionSnapshotCalls = $compositionSnapshotCalls
		}
	}
)
$turnSummary | Sort-Object GameTurn |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIPerf_TurnSummary.csv') `
		-NoTypeInformation -Encoding UTF8

$playerSummary = @(
	foreach ($group in ($rows | Group-Object {
		'{0}|{1}|{2}' -f $_.player_id, $_.civilization_id, $_.leader_id
	})) {
		$groupRows = @($group.Group)
		$wall = @($groupRows | ForEach-Object {
			Get-PerfNumber $_ 'turn_total_wall_ms'
		})
		$cpu = @($groupRows | ForEach-Object {
			Get-PerfNumber $_ 'turn_total_cpu_ms'
		})
		$units = @($groupRows | ForEach-Object {
			Get-PerfNumber $_ 'units'
		})
		$cities = @($groupRows | ForEach-Object {
			Get-PerfNumber $_ 'cities'
		})
		$first = $groupRows[0]
		[pscustomobject]@{
			PlayerId = [int]$first.player_id
			CivilizationId = [int]$first.civilization_id
			LeaderId = [int]$first.leader_id
			TurnsRecorded = $groupRows.Count
			MeanPlayerTurnWallMs = [Math]::Round(($wall | Measure-Object -Average).Average, 3)
			P95PlayerTurnWallMs = [Math]::Round((Get-PerfPercentile $wall 0.95), 3)
			MaxPlayerTurnWallMs = [Math]::Round(($wall | Measure-Object -Maximum).Maximum, 3)
			MeanPlayerTurnCpuMs = [Math]::Round(($cpu | Measure-Object -Average).Average, 3)
			P95PlayerTurnCpuMs = [Math]::Round((Get-PerfPercentile $cpu 0.95), 3)
			MeanCities = [Math]::Round(($cities | Measure-Object -Average).Average, 2)
			MeanUnits = [Math]::Round(($units | Measure-Object -Average).Average, 2)
		}
	}
)
$playerSummary | Sort-Object PlayerId |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIPerf_PlayerSummary.csv') `
		-NoTypeInformation -Encoding UTF8

$phaseColumns = @(
	@{ Name = 'Player doTurn'; Time = 'do_turn_ms'; Calls = $null },
	@{ Name = 'Player doTurnUnits'; Time = 'do_turn_units_ms'; Calls = $null },
	@{ Name = 'AI doTurnPre'; Time = 'ai_turn_pre_ms'; Calls = 'ai_turn_pre_calls' },
	@{ Name = 'AI doTurnUnitsPre'; Time = 'ai_units_pre_ms'; Calls = 'ai_units_pre_calls' },
	@{ Name = 'AI doTurnUnitsPost'; Time = 'ai_units_post_ms'; Calls = 'ai_units_post_calls' },
	@{ Name = 'AI doTurnPost'; Time = 'ai_turn_post_ms'; Calls = 'ai_turn_post_calls' },
	@{ Name = 'Found values'; Time = 'found_values_ms'; Calls = 'found_values_calls' },
	@{ Name = 'Resource capacity cache'; Time = 'resource_capacity_cache_ms'; Calls = 'resource_capacity_cache_calls' },
	@{ Name = 'Selection group AI update'; Time = 'selection_group_ai_update_ms'; Calls = 'selection_group_ai_update_calls' },
	@{ Name = 'Unit AI_update'; Time = 'unit_ai_update_ms'; Calls = 'unit_ai_update_calls' },
	@{ Name = 'Professional Military Power Up'; Time = 'power_up_ai_ms'; Calls = 'power_up_ai_calls' },
	@{ Name = 'AI unit mix snapshot'; Time = 'composition_snapshot_ms'; Calls = 'composition_snapshot_calls' }
)
$phaseRows = @(
	foreach ($phase in $phaseColumns) {
		$totalMs = 0.0
		$totalCalls = 0
		foreach ($row in $rows) {
			$totalMs += Get-PerfNumber $row $phase.Time
			if ($phase.Calls) {
				$totalCalls += [int](Get-PerfNumber $row $phase.Calls)
			}
		}
		[pscustomobject]@{
			Phase = $phase.Name
			Calls = $totalCalls
			TotalMs = [Math]::Round($totalMs, 3)
			MeanMsPerCall = if ($totalCalls -gt 0) {
				[Math]::Round($totalMs / $totalCalls, 3)
			} else { 0 }
		}
	}
)
$phaseRows | Sort-Object TotalMs -Descending |
	Export-Csv -LiteralPath (Join-Path $OutputDirectory 'AIPerf_PhaseSummary.csv') `
		-NoTypeInformation -Encoding UTF8

Write-Output "Summarized $($rows.Count) player-turn rows into '$OutputDirectory'."
Write-Output 'Slowest game turns:'
$turnSummary | Sort-Object TotalPlayerTurnWallMs -Descending |
	Select-Object -First 10 GameTurn, AIPlayerTurns, TotalPlayerTurnWallMs,
		TotalPlayerTurnCpuMs, SlowestPlayerTurnMs |
	Format-Table -AutoSize
