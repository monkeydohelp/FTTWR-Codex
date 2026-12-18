# Settler AI repeated-move safeguard

Date: 2026-10-31  
Lane: FTTW-R Test

## Change

- The Auto Play log showed a Raiders settler group with a Town Militia escort repeatedly issuing the same move toward a found site without changing plots.
- When a same-turn `MISSION_MOVE_TO` for a group marked `MISSIONAI_FOUND` fails, the DLL now records the group, current plot, attempted waypoint, found target, movement flags, and unit count in `UnitStuck.log`, then queues `MISSION_SKIP` for the AI group. This ends the repeated retry cycle for that turn.
- The safeguard does not establish why pathfinding failed. The log now contains the coordinates needed to diagnose a recurrence.
- This deployment also includes the pending no-tech Authority auto-founding correction described in `20261031-authority-auto-founding-correction-candidate.md`.

## Build and deployment

- Incremental VC7.1 NMAKE `TARGET=Assert` build from the installed FTTW-R Test source. The source list was refreshed, `CvSelectionGroup.cpp` recompiled, and the DLL linked with `/I.`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`.
- Civ IV was closed before deployment.
- DLL SHA-256: `24369A40C932DDCC63A2DA6E70BDB83C92A7DC529CDE2E13551109DA84307474`
- PDB SHA-256: `F3B0D162A103EB0EECF6D6E3371A6DCDEFDD91CD14F95039ECBC381198A476DC`
- Candidate and Test `Assets` DLL/PDB hashes match.
- Previous runtime DLL, PDB, and build-lane manifest: `DevKit/Backups/20261031-settler-ai-loop-predeploy-01`.

## Validation and runtime status

- `CvSelectionGroup.cpp` compiled successfully; scoped `git diff --check` found no whitespace errors.
- In later human runtime testing, the user reports the game passed turn 60 with no mass Authority founding. The premature mass-founding symptom did not recur through turn 60; this does not yet confirm every faction-to-National-Capital mapping or the completing-civilization identity.
- The Auto Play settler retry safeguard has not been confirmed in-game. Recheck it with a save or scenario that reproduces a settler group failing to reach its found target; the underlying route-selection/pathfinding cause remains unconfirmed.
