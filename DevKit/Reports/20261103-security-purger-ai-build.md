# Security purger AI first pass — 2026-11-03

## Goal

Give the AI a small, targeted security response to cities suffering from bad specialists, and ensure its existing Sheriff and Patrol units actually perform their security job.

## Implementation

- `Assets/XML/Units/CIV4UnitInfos.xml`: Sheriff and Patrol now default to `UNITAI_CITY_DEFENSE`, while retaining their other permitted roles.
- `CvGameCoreDLL_Source/CvUnitAI.cpp`: when an AI Security unit with a purge ability is still assigned the old Slaver role, it changes to City Defense and runs that behavior immediately. This repairs existing saves as those units take their turns.
- `CvGameCoreDLL_Source/CvCityAI.cpp`: a city with bad specialists can request a Sheriff, falling back to Patrol, when the faction is below its target. The target is one purger per ten cities, rounded up and capped at three. Existing and queued units count toward the limit. The response runs only in a city with a local problem and skips production when the faction is in financial trouble.

This first pass does not change unit costs or stats, add a new recruit resource, or implement the wider Operative and advanced-unit plan. It avoids an empire-wide city scan during each production evaluation.

## Build and deployment

The Test Assert DLL was incrementally rebuilt with the recorded VC7.1 toolchain. NMAKE `source_list` and `all` were separate calls. The restricted compiler-spawn attempt returned U1045; the documented local-toolchain retry compiled `CvCityAI.cpp` and `CvUnitAI.cpp` and linked successfully. The fresh DLL and PDB were taken from `CvGameCoreDLL_Source/Project/temp_files/Assert`. Civ IV was closed before deployment.

- DLL SHA-256: `5A03351E8B96FEACBAA37657927F41424F7109807297F5E9928825ECB988FE63`
- PDB SHA-256: `2C1F3228F3ACC50FEA43642A8963B66CF2002A9070C1D299C02783421130F802`
- Predeployment rollback pair: `DevKit/Backups/20261103-security-purger-ai-predeploy-01`
- Build transcript: `DevKit/Reports/20261103-security-purger-ai-assert-build.log`

## Evidence and next check

The unit XML parsed successfully, the two changed C++ files compiled, and the DLL linked. The installed DLL/PDB hashes match the fresh candidate. No in-game behavior or performance test has been run.

In a save with AI factions and cities affected by bad specialists, check that old Sheriff/Patrol units leave the Slaver role, that a limited number of purgers are produced, and that the units clear the local problem. Compare the AI unit-mix and turn-time logs after a longer run. There is no serialized-data change, so an existing save can be used for this check.