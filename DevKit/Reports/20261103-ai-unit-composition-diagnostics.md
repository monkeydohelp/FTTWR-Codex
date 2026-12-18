# AI unit composition and Recruit supply diagnostics

Date: 2026-11-03
Lane: FTTW-R Test

## Purpose

Measure AI unit composition and Recruit supply before changing unit costs, caps, or balance. This begins the effort to reduce cheap-unit spam while retaining adequate city garrisons. The DLL still includes the previously deployed Recruit resource valuation change. This logger correction does not change gameplay.

## Capture format

Every fifth game turn, after each AI-controlled player's turn, the DLL writes a timestamped `AIUnitMix_YYYYMMDD_HHMMSS_mmm.csv` in the Civilization IV Logs folder. The corrected 18-column file records unit type text and numeric ID, category, assigned UnitAI role, and per-city source/available counts for Basic, Advanced, and Veteran Recruit tiers with coordinates and plot-group ID. Recruit rows now align with the header. `DevKit/Scripts/Summarize-AIUnitMix.ps1` summarizes the raw file; keep that raw CSV as the canonical data.

## Existing baseline and limits

The existing `AIUnitMix_20261103_131937_815.csv` predates the correction: it has a 17-column header, 8,139 UNIT rows with blank names, and shifted Recruit columns. Do not use its Recruit counts or claim named high-end unit counts.

Its broad category and UnitAI-role totals remain useful. At turn 310 it recorded 567 AI units across 51 cities (about 11 per city): 380 Military, 113 Civilian, 17 Operative, and 57 Security. Roles included 186 City Defense, 134 Attack, 69 Worker, 31 Counter, 27 City Counter, 23 Attack City, 23 Reserve, 18 Explore, 18 Settle, 12 Spy, and 11 Pillage. The legacy file cannot identify which named units are cheap or advanced; a corrected capture is needed to compare unit mix with Recruit supply.

## Build and deployment

An incremental VC7.1 `TARGET=Assert` build compiled `CvDLLLogger.cpp` and linked successfully through the recorded local-toolchain route after restricted NMAKE returned U1045. The fresh DLL and PDB came from `Project/temp_files/Assert`; the PDB under `Project/Assert` was stale and was not deployed.

Candidate and deployed SHA-256 hashes match:
- DLL: `A3611867E32E1406DD2624A318F08A183115FA61A0F534C25788017506B8B373`
- PDB: `767383BBBAF24CDAD8C8DE7BCB1E3C9C76C5EAE4FA85392EB949C2F1C70890F1`

Civ IV was closed before deployment. Previous deployed DLL/PDB, lane notes, and this report are backed up at `DevKit/Backups/20261103-ai-unit-mix-predeploy-02`. Build output: `DevKit/Reports/20261103-ai-unit-mix-ids-local-assert-build.log`. In-game capture from the corrected logger is pending.

## Collect the next sample

Launch FTTW-R Test, advance at least five turns, close normally, then summarize the newest `AIUnitMix_*.csv` in the Civilization IV Logs folder with `DevKit/Scripts/Summarize-AIUnitMix.ps1`. An existing save is sufficient for current composition; use a new game only for a fresh-game comparison of Recruit valuation. Keep the raw CSV and summary together. Then we can identify high-volume cheap units, compare advanced-unit gaps with Recruit shortages, and inspect Security/Operative coverage before choosing a narrow gameplay change.

## Evidence boundary

The diagnostic build is installed and hash-verified. No gameplay change to unit availability, strength, caps, or AI role selection was made.
