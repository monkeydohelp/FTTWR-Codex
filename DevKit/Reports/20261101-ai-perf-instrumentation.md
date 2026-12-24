# FTTW-R Test AI performance dataset

Date: 2026-11-01  
Lane: FTTW-R Test

## Purpose

Collect per-player AI turn timings and workload counts during autoplay so long
turns can be compared across the game and potential hotspots identified. The
instrumentation is diagnostic and does not change AI decisions.

## What is recorded

The DLL creates `AIPerf_YYYYMMDD_HHMMSS_mmm.csv` in the Civilization IV Logs
folder and appends one row after each AI-controlled player's turn. A human
player is included while AI autoplay or autorun is active. Each row records:

- Game turn, elapsed turns, player/civilization/leader IDs, city/unit/group counts.
- Wall-clock and main-thread CPU time for the active window and the full player
  turn, including end-of-turn processing.
- Duration and call count for `AI_doTurnPre`, `AI_doTurnUnitsPre/Post`,
  `AI_doTurnPost`, city-site found-value calculation, resource-capacity cache
  work, selection-group AI updates, per-unit `CvUnitAI::AI_update()` calls
  nested within those updates, and the Professional Military Power Up AI.
- AI autoplay and autorun state.

The phase timers are nested inside broader turn timers and can overlap. The
per-unit AI timer is nested inside the selection-group AI timer; do not add
those together. Use the full player-turn wall/CPU values as the overall cost
and phase values to locate work within that cost. A large wall/CPU gap suggests
the game thread spent time waiting rather than computing.

The Power Up timing includes a call count. Zero calls means the measured run
did not enter the Professional Military Power Up AI routine; this can help
separate it from always-running city-site and unit-AI work.

## Collect a run

1. Launch the **FTTW-R Test** mod with the deployed Test DLL.
2. Use a repeatable save/map and keep difficulty, game speed, map size, and AI
   factions the same when comparing runs.
3. Run autoplay through the slow section. Rows are written as each AI player's
   turn finishes, so a normal game exit should leave the collected rows on disk.
4. Find the newest `AIPerf_*.csv` in the usual `Documents\My Games\Beyond the
   Sword\Logs` folder. The instrumented DLL writes this file directly;
   `MessageLog=1` is not required (the captured run worked with it set to 0).

## Summarize the CSV

Run this from PowerShell, replacing the example path with the collected CSV:

```powershell
powershell.exe -ExecutionPolicy Bypass -File "<FTTW-R Test>\DevKit\Scripts\Summarize-AIPerf.ps1" -Path "<Logs>\AIPerf_YYYYMMDD_HHMMSS_mmm.csv"
```

The script writes three files into a timestamped summary folder beside the
source CSV:

- `AIPerf_TurnSummary.csv`: total AI player-turn wall/CPU time by game turn,
  slowest player turn, plus the workload and hotspot counts.
- `AIPerf_PlayerSummary.csv`: mean, 95th percentile, and maximum turn time by
  player/civilization/leader ID, with average city and unit counts.
- `AIPerf_PhaseSummary.csv`: aggregate times and calls for the measured phases.

The source CSV is the canonical dataset; retain it along with the save and a
note of the game settings. Share the CSV and the exact turns that felt slow for
analysis.

## Build and deployment record

The C: FTTW-R Test Assert build was fully cleaned, then `source_list` and `all`
were run as separate NMAKE steps through the documented VC7.1 toolchain. The
build compiled all 170 translation units and linked successfully. The first
compile caught a VC7.1 signed/unsigned warning in the new timer guard; the guard
was corrected before the successful clean rebuild. Civ IV was closed during
deployment.

- Deployed DLL SHA-256: `06E55614BB0733F84CD3088824EDB87E7578A4D2790AFF77581E7355E4D72B14`
- Deployed PDB SHA-256: `AE224B9C751C94E7FCEA45249E8095320E0BCCC07B3A2F780B2B24DEB344953A`
- Build log: `DevKit/Reports/20261101-ai-perf-instrumentation-clean-assert-build.log`
- Previous DLL/PDB backup: `DevKit/Backups/20261101-ai-perf-instrumentation-prebuild-01`

The candidate and deployed DLL/PDB hashes match.

## Runtime capture and diagnosis

The instrumented game successfully wrote
`C:\Users\johnn\Documents\My Games\beyond the sword\Logs\AIPerf_20261101_084544_562.csv`.
The autoplay run reached displayed turn 251; the CSV contains 241 game-turn
groups and 2,649 AI-player rows, covering internal game turns 10 through 250.
The game remained open after autoplay, so no replacement DLL was deployed during
this capture.

Across the first 30 groups, aggregate player-turn wall time had a 0.49-second
median. Across the last 30 groups (turns 221-250), the median was 21.52 seconds
and the 95th percentile was 24.12 seconds. Median CPU time for those last 30
groups was 21.26 seconds, indicating the slowdown is predominantly computation
rather than waiting.

Found-value calculation had a 15.88-second median over the last 30 groups; the
nested resource-capacity cache timer had a 15.39-second median and about 3,458
calls per game turn. Do not add those phase times: cache work is included in
found-value time. Professional Military Power Up had zero calls throughout.

Source tracing found the repeated work: `AI_updateCitySites` recalculates
nearby plots after selecting each candidate city site. For each revealed plot,
`AI_recalculateFoundValues` called `AI_foundValue`, which constructed a new
`CitySiteEvaluator` and rebuilt the same player-level resource-capacity cache.
The Test source now reuses one evaluator within each local plot sweep. This
preserves the evaluator parameters and plot scoring while reducing cache
construction to once per sweep. The clean VC7.1 Assert rebuild compiled all 170
translation units and linked successfully. The DLL and fresh linker PDB were
deployed after confirming Civ IV was closed; candidate and deployed hashes
match. The deployed DLL SHA-256 is
`3F9EC50D95A4CC5EF05B0780F98766A0E1C766C39B71ACB4ED49B937D4148DB7`; the PDB
SHA-256 is `A38E1A1C51227C53E046A8CBBBB307477F3D83C6E809D056116453E032E9FBF4`.
The predeployment files are preserved in
`DevKit/Backups/20261101-ai-found-value-cache-reuse-predeploy-01`, and the
build log is `DevKit/Reports/20261101-ai-found-value-cache-reuse-clean-assert-build.log`.

## Post-change comparison

The updated Test build completed a second autoplay run to displayed turn 250.
Its CSV, `AIPerf_20261101_100120_713.csv`, contains 2,639 AI-player rows across
240 internal game turns (10-249). The file populated after normal game closure;
while open it had appeared empty. `init.log` confirms that `FTTW-R Test` was
loaded, and the deployed evaluator-cache-reuse DLL predates this launch.

Comparing the common late-game window, internal turns 220-249, both runs contain
30 game-turn groups and 330 AI-player rows. The pre-change baseline had a 21.39
second median total player-turn time, 24.06 second p95, and 21.12 second median
CPU time. The updated build measured 7.69 seconds median, 9.77 second p95, and
7.55 second median CPU time. That is about a 64% reduction in median wall and
CPU time.

The median found-value time fell from 15.85 to 1.01 seconds; nested
resource-capacity cache time fell from 15.35 to 0.30 seconds, and cache calls
fell from 3,454 to 46 per game turn. The new run was not lighter in this window:
its median AI-player workload was 51 cities, 723.5 units, and 612 selection
groups, compared with 42 cities, 715.5 units, and 598.5 groups in the baseline.
Professional Military Power Up had zero calls in both runs. Since these were
separate games, map and AI decisions may differ; the workload counts do not
explain the large timing reduction. The summary CSVs are in
`DevKit/Reports/AIPerf_Summary_20261101_101815`.

## Early-turn logging check after the evaluator change

A new game launched on the deployed evaluator-cache-reuse build. `init.log`
confirms `Mods\FTTW-R Test\` was loaded. The new performance CSV,
`AIPerf_20261101_095034_198.csv`, contains 20 rows: 10 AI-player records for
internal game turn 10 and 10 for turn 11. The file appeared empty while the game
was open and contained those rows after the game was closed. This confirms
early-turn capture on the new build, but does not measure late-game performance.
For now, close the game normally before checking the CSV; a comparable late-game
autoplay run is still required.
