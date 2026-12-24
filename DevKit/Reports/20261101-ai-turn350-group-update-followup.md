# FTTW-R Test turn-350 AI slowdown follow-up

Date: 2026-11-01  
Lane: FTTW-R Test

## Dataset finding

The closed-game CSV `C:\Users\johnn\Documents\My Games\beyond the sword\Logs\AIPerf_20261101_103619_209.csv` contains 1,167 AI-player-turn rows across logged game turns 250-356. On logged game turn 350, all 11 AI players used 213.736 seconds of wall time and 211.703 seconds of CPU time. The close wall/CPU match indicates that this turn was spent computing, not waiting on the game window or another process.

Selection-group AI updates accounted for 150.214 seconds across 3,549 calls. Found-value calculation took 1.044 seconds, the nested resource-capacity cache timer took 0.704 seconds, and Professional Military Power Up AI had zero calls. The previous city-site/cache optimization is therefore no longer the dominant cost on this turn, and the Power Up routine was not active.

The largest contributor was player 9: 35 cities, 744 units, and 543 selection groups. This player used 159.319 seconds wall time and 157.641 seconds CPU time; selection-group AI updates consumed 128.248 seconds over 1,079 calls. XML maps civilization ID 10 to Caesar's Legion and leader ID 9 to Tandi Williams. That is 60% of total wall time for the turn in one AI player's unit/group processing.

This dataset predates per-unit `AI_update()` timing, so it establishes the expensive outer phase but cannot yet distinguish the unit decision routine from selection-group loop and mission handling around it.

## Diagnostic build and deployment

After the game was closed, the installed FTTW-R Test source was fully cleaned and rebuilt with the VC7.1 `TARGET=Assert` toolchain; `source_list` and `all` were separate steps. The successful clean build adds a nested `unit_ai_update_ms` / `unit_ai_update_calls` measurement inside selection-group AI updates. `DevKit/Scripts/Summarize-AIPerf.ps1` now includes that phase in turn and phase summaries. The candidate also includes the nonblocking AI treasury-strike diagnostic from the prior candidate report.

- Candidate and deployed DLL SHA-256: `3E3A3DBAF406B753FEB08854AA7C0BD982BF52835C0C35A2EACC9238F7B60E5E`
- Candidate and deployed PDB SHA-256: `B1895F88E067E4781254839F95AA67B60811A5D812681B0B3843DFE318EB4932`
- Previous installed DLL/PDB backup: `DevKit/Backups/20261101-ai-unit-update-diagnostic-predeploy-01`

The candidate and `Assets/` deployment hashes match. The new per-unit timer adds measurement calls but does not change AI decisions; account for its small timing overhead when comparing runs.

## First post-deployment sample

The new DLL produced `AIPerf_20261101_120506_632.csv` while the game advanced from turn 250 to turn 300. The accessible sample contains 549 player-turn rows for logged game turns 250-299. Aggregate AI-player wall time had a 12.168-second median and a 17.466-second 95th percentile.

The nested unit-AI timer accounted for 90.255 of the 90.973 seconds recorded in selection-group AI updates across the sample (99.2%). On logged game turn 299, total AI-player wall time was 18.272 seconds; selection-group updates took 2.953 seconds, of which unit `AI_update()` calls took 2.911 seconds. The new timer therefore locates the cost inside per-unit AI decisions rather than the surrounding selection-group loop. Power Up AI had zero calls.

This sample confirms the diagnostic is useful, but it ends before the earlier crawl around turn 350. Continue the same run to at least logged game turn 350, then close the game normally so the final rows are flushed. That will show whether the per-unit cost rises with the late-game workload and which AI player drives it.

## Snapshot when the run reached turn 350

The latest accessible complete round is logged `game_turn=349` (11 player rows); the CSV has not yet recorded `game_turn=350`. Across logged turns 340-349, total AI-player wall time rose from 40.53 to 57.00 seconds, with a 46.06-second median and 57.00-second p95. The turn-349 wall/CPU totals were 57.004/56.359 seconds, so this remains CPU-bound.

Selection-group updates took 25.074 seconds on turn 349; per-unit `AI_update()` accounted for 25.063 seconds (99.96%). Found-value work was 1.183 seconds, resource-capacity caching 0.867 seconds, and Power Up AI had zero calls. The main contributors were Caesar's Legion under Tandi Williams (14.86 seconds; 783 units), Raiders and Slavers (13.75 seconds; 617 units), and the Wasteland Tribes under Harold (11.69 seconds; 449 units). Together they used about 40.3 seconds, roughly 71% of the round.

The earlier run's 213.736-second turn-350 spike has not recurred in this capture; the current run is nevertheless slowing steadily and has reached 57 seconds per round. A complete logged turn 350 (and, if tolerable, a few turns beyond it) will show whether the old spike returns and whether the same three players remain dominant.

The WorldBuilder minimap shared at this point shows territory covering most of the map. The CSV corroborates the scale increase: between logged turns 299 and 349, all AI empires grew from 87 to 127 cities (+46%), 1,120 to 2,590 units (+131%), and 892 to 1,979 selection groups (+122%). Total AI round time rose 3.1x (18.27 to 57.00 seconds), while selection-group/unit AI time rose 8.5x (2.95 to 25.07 seconds). At turn 349, the top three empires held 85 cities and 1,849 units and consumed about 40.3 seconds (71%) of the round. This makes late-game empire and army scale a strong explanation for the slowdown; the per-unit timer still cannot identify which individual `UnitAITypes` or decision routine is most expensive.

## Next measurement

Continue the current late-game autoplay session to at least logged game turn 350, then close Civ IV normally so the CSV is flushed. Compare `unit_ai_update_ms` against `selection_group_ai_update_ms` for the slow player and turn. The first sample shows that per-unit AI updates account for nearly all group-update time; if that remains true during the crawl, the next step is timing by `UnitAITypes` or a targeted call-path trace.
