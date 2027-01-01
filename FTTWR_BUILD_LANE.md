# FTTW-R Test lane

This folder is the isolated development lane for Fallout-TTW Reimagined.

The 2026-09-23 baseline was promoted from the runtime-tested `ACBase Blank`
content. The active DLL hash is recorded in `FTTWR_BUILD_LANE.json`. The synchronized C:
source tree was rebuilt for the 2026-09-25 Fallout terrain/resource/improvement/map/
pillage/sea-bridge batch and again on 2026-09-26 for the civic/trait pillage and
race/category production schema extensions. Fallout-specific content integration
remains in progress; the live `Fallout-TTW - R` source remains untouched and is a
read-only reference.

On 2026-09-29, ProcessInfo loading was moved into pre-menu initialization after
yield and commerce definitions so Processes are available in the opening-menu
Civilopedia. The VC7.1 Assert DLL was rebuilt with compact line-number debug info
and deployed; the process page still needs human runtime verification.

On 2026-10-31, the Test Assert DLL was updated with the no-tech Authority
auto-founding correction and a safeguard that stops AI settler groups from
repeating a failed found-site move in the same turn. The deployed DLL SHA-256 is
`24369A40C932DDCC63A2DA6E70BDB83C92A7DC529CDE2E13551109DA84307474`; the PDB
SHA-256 is `F3B0D162A103EB0EECF6D6E3371A6DCDEFDD91CD14F95039ECBC381198A476DC`.
The user reports no mass Authority founding through turn 60; the exact faction
and building mapping still needs confirmation. The settler retry safeguard also
needs an in-game check. Details and the predeployment backup are recorded in
`DevKit/Reports/20261031-settler-ai-loop-build.md`.

On 2026-10-31, the Test Assert DLL was rebuilt so the Professional Military
Power Up AI check is entered only for eligible AI cities with a reached
threshold. The deployed DLL SHA-256 is
`066A3BB340524DC9B277294CC84E9F95B5795EE2D8113A4A7A33623E83E2130E`; the PDB
SHA-256 is `EFC664F5FB2B007979D7C6947B08034DA80E3A1B304DF48D4CC594EB2AE70EBD`.
The build passed, but performance and Power Up civic-switch/save-reload behavior
still need human in-game verification. Details and the predeployment backup are
recorded in `FTTWR_BUILD_LANE.json`.

Experimental Fallout mechanics, content merges, UI work, and destabilising
native changes belong here first. A change may move to `FTTW-R` only after
the applicable static, XML, build-provenance, preflight, runtime, save/load,
and multiplayer gates pass.

The folder, INI, theme path, and Python mod name are intentionally identical:
`FTTW-R Test`.


On 2026-11-01, the turn-10 first-city founding crash was traced to a stale CvPlot.obj built against an older CvCity layout. A clean VC7.1 Assert rebuild regenerated the precompiled header and all 170 translation units, then deployed the verified DLL/PDB pair recorded in FTTWR_BUILD_LANE.json.

Build workflow correction: run NMAKE source_list by itself, then run NMAKE all as a separate step; omit the unavailable optional fastdep target. If NMAKE reports U1045 because the compiler cannot be spawned through the restricted process route, use the recorded local-toolchain execution path. The earlier compiler error 623 occurred through that restricted route and did not mean the installed VC7.1 toolkit was broken. The full build log and crash report are in DevKit/Reports/20261101-first-turn-crash-local-assert-build.log and DevKit/Reports/20261101-first-turn-crash-diagnosis.md. The user reported on 2026-11-01 that the first turn ran successfully after deployment.

On 2026-11-01, the Test Assert DLL gained per-AI-player-turn performance logging
for diagnosing long autoplay turns. It writes timestamped CSV rows with wall and
main-thread CPU time, player workload counts, selected AI phase timings/call
counts, and autoplay/autorun state. A human autoplay run reached displayed turn
251 and captured the slowdown: late turns had a 21.49-second median aggregate
player-turn wall time, predominantly CPU-bound. Source tracing identified
repeated construction of `CitySiteEvaluator` and its player-level
resource-capacity cache for every revealed plot in a local found-value sweep.
The Test source now reuses one evaluator per sweep. The clean VC7.1 Assert
rebuild compiled all 170 translation units and linked successfully; the DLL and
fresh linker PDB were deployed with matching candidate hashes after the game
was closed. The deployed DLL SHA-256 is
`3F9EC50D95A4CC5EF05B0780F98766A0E1C766C39B71ACB4ED49B937D4148DB7`. The
capture, build log, backup path, and full hashes are recorded in
`FTTWR_BUILD_LANE.json` and
`DevKit/Reports/20261101-ai-perf-instrumentation.md`. Use
`DevKit/Scripts/Summarize-AIPerf.ps1` for turn, player, and phase summaries. A
comparable post-change autoplay capture is still needed to measure the impact.

A short new-game check on the cache-reuse build confirmed the Test mod loaded and
logged 20 AI-player rows across internal turns 10 and 11. The file appeared
empty while the game remained open and populated after normal game exit. A full
follow-up run reached displayed turn 250 and logged 2,639 rows across internal
turns 10-249. On the common late-game window, turns 220-249, median total
player-turn wall time fell from 21.39s to 7.69s and median CPU time from 21.12s
to 7.55s; found-value time fell from 15.85s to 1.01s, while median AI workload
was slightly higher. Separate games make this an indicative rather than
perfectly controlled comparison. Full capture and summary details are in
`DevKit/Reports/20261101-ai-perf-instrumentation.md` and
`DevKit/Reports/AIPerf_Summary_20261101_101815`.

## Recruit resource AI valuation — 2026-11-03

The Test Assert DLL now includes Recruit-tier value in AI bonus scoring for otherwise-usable advanced human units, and dynamic building value for active-civic Recruit grants based on capacity shortfall relief. The clean VC7.1 build passed and the DLL/PDB were deployed with matching candidate hashes. The AI's actual building choices and unit mix still need a new-game or autoplay check; this is a valuation change, not a guarantee of production choices. Full details, hashes, and rollback location are in `DevKit/Reports/20261103-recruit-resource-ai-build.md` and `FTTWR_BUILD_LANE.json`.

## AI unit composition diagnostics -- 2026-11-03

The revised Test Assert DLL logs unit type text and numeric ID, category, assigned UnitAI role, and per-city Basic, Advanced, and Veteran Recruit source/available counts every five turns. Recruit rows now align with the CSV header. The earlier capture has 8,139 UNIT rows with blank names and shifted Recruit columns; broad category/role totals remain useful, but named-unit and Recruit-supply conclusions do not. The corrected logger is deployed with matching candidate hashes. Full hashes, backup, capture steps, and evidence limits are recorded in DevKit/Reports/20261103-ai-unit-composition-diagnostics.md and FTTWR_BUILD_LANE.json. A corrected in-game capture is pending.

## Security purger AI first pass — 2026-11-03

The Test Assert DLL now assigns Sheriff and Patrol units to City Defense by default and repairs AI Security purgers already using the Slaver role when they next act. A city with bad specialists can trigger limited Sheriff/Patrol production; the faction target is one per ten cities, rounded up and capped at three, counting existing and queued units. The local trigger avoids an empire-wide scan in every production evaluation. The incremental VC7.1 build compiled CvCityAI.cpp and CvUnitAI.cpp and linked successfully after the restricted route returned NMAKE U1045. The fresh `temp_files/Assert` DLL/PDB were deployed after confirming Civ IV was closed; candidate and deployed hashes match. Runtime behavior and performance are pending in-game validation. Full details and rollback location: `DevKit/Reports/20261103-security-purger-ai-build.md`.
## Veteran and Elite Recruit access — 2026-11-03

The Test Assert DLL now has additional Veteran/Advanced Recruit supply through base and civic-linked building grants, plus a capped civic-value signal for accessible tiered Recruit sources. The roster audit found one Veteran type and three Elite types, all civic-gated; none were fielded by the 10 sampled AI factions in the turn-350 unit-mix snapshot. In-game behavior remains pending. Full findings, hashes, backup, and build log: DevKit/Reports/20261103-recruit-tier-supply-ai-build.md.

## Commerce-rate overflow fix — 2026-12-09

The turn-398 assertion came from the derived player commerce-rate cache overflowing its signed 16-bit storage. Player 2's research commerce cache and 21-city sum agreed at 3,281,030 hundredths; the whole-rate cache wrapped to -32,725. The Test DLL now stores this cache as 32-bit integers. Player save flag 25 preserves the old serialized short layout when reading older saves, and game save flag 29 rebuilds the full-width cache after all cities load. A clean VC7.1 Assert build compiled all 170 translation units and linked successfully. The deployed DLL/PDB match the candidate hashes recorded in FTTWR_BUILD_LANE.json; the prior pair is backed up at DevKit/Backups/20261209-commerce-rate-overflow-predeploy-01. The user reports gameplay passed the prior turn-398 assertion point, then saved and reloaded without incident. This confirms the assertion fix and the new 32-bit commerce-cache save/reload round-trip in the tested run. Full diagnosis/build details: DevKit/Reports/20261209-commerce-rate-32bit-fix-build.md.
## ScaledNum rounding diagnostic — 2026-12-09

The turn-409 Assert dialog reached ScaledNum_T::uround, whose guard rejects negative input and values too large to round safely. The Test Assert build now adds the raw scaled value, scale, and safe upper limit to that dialog. This identifies the next diagnostic values; the origin and caller are still unknown.

A clean VC7.1 Assert rebuild compiled all 170 translation units and linked an x86 DLL. The diagnostic DLL/PDB are installed in FTTW-R Test with matching candidate hashes in FTTWR_BUILD_LANE.json. The previous known-good commerce-rate DLL/PDB are backed up at DevKit/Backups/20261209-scalednum-uround-diagnostic-predeploy-01. The next runtime reproduction is pending. Full details: DevKit/Reports/20261209-scalednum-uround-diagnostic-assert-build.md.

## ScaledNum caller diagnostic — 2026-12-09

The observed input was raw `-849787841` at scale `2048` (about `-414935.47`), which is inside the signed fixed-point range. The failing condition is the nonnegative-input requirement of `uround`; this value does not show representation overflow. The apparent barbarian-research call is clamped to at least 1 before rounding.

The Test Assert DLL now keeps `uround` out of line and adds its caller return address to the assert message. A matching linker map is saved at `DevKit/Reports/20261209-scalednum-uround-callsite.map`. A clean VC7.1 Assert build compiled all 170 translation units and linked an x86 DLL; the deployed hashes and rollback pair are recorded in FTTWR_BUILD_LANE.json. Runtime reproduction with the caller address is pending. The existing late-game save is suitable; a new game is not needed. Full details: `DevKit/Reports/20261209-scalednum-uround-callsite-build.md`.
## Recruitment civic branch implementation and final build -- 2026-12-16

The approved first-pass Recruitment branch package is implemented in FTTW-R Test. Final static validation passed all 12 affected owning XDR collections, parsed all 93 Text XML files, and found no duplicate Type IDs in the 12 affected collections. The clean isolated VC7.1 Assert build compiled 170 translation units and produced a PE32 x86 DLL with 1,277 named exports. The deployed DLL/PDB match candidate SHA-256 values recorded in `FTTWR_BUILD_LANE.json`; the prior pair and lane metadata are backed up at `DevKit/Backups/20261216-recruitment-final-predeploy-01`.

The user confirmed the Test game launched. `init.log` records the Test mod and `Begin MenuManager`; the fresh XML load logged no failure/error/assert/exception match and `PythonErr.log` remained empty. This verifies startup/menu loading, not civic gameplay. Unit behavior, AI, civic switching, save/reload, and balance still require the full gameplay pass. Stable FTTW-R was not changed during this implementation pass. Full details: `DevKit/Reports/20261216-recruitment-civics-final-build.md` and `C:\Users\johnn\Documents\ChatGPT\FTTW\FTTWR_RECRUITMENT_CIVICS_DESIGN_UPDATE_2026-12-15.md`.
## Eight-step seasonal calendar — 2026-12-19

FTTW-R Test now uses eight displayed seasonal stages, from Early Spring through Late Winter, with a 2100 start and a 200-year span ending in 2300. A shared DLL progression maps the active game-speed turn range onto 1,600 seasonal ticks so the year and season remain aligned. Configured turn counts: Marathon 1,250; Epic 750; Normal 500; Quick 335. Some seasonal labels are skipped between turns at these speeds because the game has fewer turns than seasonal ticks. The clean VC7.1 Assert build compiled 170 translation units and deployed PE32 x86 DLL/PDB hashes recorded in `FTTWR_BUILD_LANE.json`. XML parsing and static endpoint checks passed; in-game loading and date display remain to be checked. The previous pair is backed up at `DevKit/Backups/20261219-seasonal-calendar-predeploy-01`; Stable FTTW-R was not changed. Full details: `DevKit/Reports/20261219-seasonal-calendar-build.md`.
## Economy civic group — 2026-12-20

FTTW-R Test now contains the approved Barter, Bottle Caps, Stocks and Shares, Military Control, and Printed Currency content: 12 civic building types/classes, three synthetic network resources, and six Logistics Corp Office healing promotions. Military Control alone has the economy-to-military resource conversion. The Office's per-combat category thresholds, curated promotion pool, civic pause, and AI priority order are configured in XML and use the existing generic Power Up implementation. Brahmin Barons Combine and Strategic Reserve grant their buildings to cities that lack them; the shared FreeBuilding path skips cities that already own the target. The Printed Currency civic prerequisite was removed only from the two existing Cash Printer variants; their technology, Bank/Vault Bank, and city-type restrictions remain.

Five owning XDR checks and the changed Text XML parse passed. The reference audit passed and the XML generator is idempotent. A clean VC7.1 Assert build compiled 170 translation units and linked PE32 x86. The deployed DLL SHA-256 is 1B92326B4FB1CBC1B7079E971B79D14785C0DC76420028CD9C3D63F43452FD2B; PDB SHA-256 is 8749584452FEF464C000B1EAB8408B1DF0A52AD40D98969AD7848DBE27C602D2. Build report: DevKit/Reports/20261220-economy-civics-build.md; predeployment backup: DevKit/Backups/20261220-economy-civics-predeploy-01.

The restricted compiler launch initially hit Windows Illegal System DLL Relocation before compiling. The documented local-toolchain route succeeded. The user reports a successful game launch after deployment, confirming startup smoke only. AI behavior, resource flow, grants, Power Up, civic switching, save/reload, UI, and balance remain pending in-game checks. Stable FTTW-R was not changed.

## Captive processing one at a time — 2026-12-21

Slave Market and Prison Work Camp actions now process one carried captive per click. Each successful action creates the matching output unit and consumes exactly one captive count. Sale payout is per captive; carried Chain Gangs pay no Gold. The full current-source build also includes the separately changed city-assignment fix from `CvCityAI.cpp`. It compiled all 170 translation units and linked successfully. The installed Test DLL/PDB SHA-256 values are `CD4F3706F3E4ACCD2BA904DEAAE9706CD7BF60D805E68632E08E835DB92E5328` and `72A43976063DA3CD4FEED8D329A90B2B6641DBE234455F552A36AA92BD88E3B3`. The previous Test pair is backed up at `DevKit/Backups/20261221-captive-batch-predeploy-01`. Text XML parsing and diff whitespace checks passed; no game startup or gameplay test was run. Stable FTTW-R was not changed. Full details: `DevKit/Reports/20261221-captive-batch-processing-build.md`.

## Worker mission assertion and button-art candidate — 2026-12-24

The latest Test DLL is the 2026-12-22 worker-mission assertion fix. Its VC7.1 Assert build compiled all 170 translation units; DLL SHA-256 is `0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D`. The user reports the game reached the end without recurrence of that assertion.

The current Test XML adds the new unit button art and repairs missing `EarlyArtDefineTag`, `MiddleArtDefineTag`, and `LateArtDefineTag` nodes. Static validation confirms 120 unit-art mesh groups have all three fields and that each art tag resolves. The launch assertion screenshot preceded this repair; startup after the repair is still pending.

The Test candidate includes the five Research civics, existing Economy and Recruitment work, seasonal calendar, current unit-button art, and associated DLL/XML/Python changes. Research-civic gameplay and the newly repaired unit-art startup still need the documented human-runtime checks. Stable has not been replaced in this preparation step.