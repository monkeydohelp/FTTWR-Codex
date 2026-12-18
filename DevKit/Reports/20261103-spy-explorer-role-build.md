# AI Spy role correction — 2026-11-03

## Goal

Stop the AI from assigning Spies to the unrelated exploration role. The turn-350 unit-composition capture contained 19 AI Spies across 8 factions: 13 were assigned `UNITAI_SPY`, while 6 had `UNITAI_EXPLORE`. The Spy is unlocked by Writing and a population threshold, so this was not a game-start availability issue; its invisibility made it eligible for explorer selection.

## Change

`CvPlayerAI::AI_unitValue` now excludes Spy units when scoring `UNITAI_EXPLORE` candidates. `CvUnitAI::AI_exploreMove` also repairs legacy AI Spies already assigned exploration: it changes them to `UNITAI_SPY` and immediately runs the regular Spy behavior. Human-controlled units are unaffected.

This is a narrow role correction. It does not alter Spy availability, recruitment costs, unit strength, the dedicated AI Spy-demand plan, city defenders, or turn processing elsewhere.

## Build and deployment

The incremental VC7.1 `TARGET=Assert` build compiled `CvPlayerAI.cpp` and `CvUnitAI.cpp` and linked successfully. NMAKE `source_list` and `all` were run as separate steps with `/I.`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`. The first process-spawn attempt failed with NMAKE U1045; the subsequent local-toolchain invocation succeeded. This was not a clean rebuild.

Civ IV was closed before deployment. The prior runtime DLL/PDB pair was backed up to `DevKit/Backups/20261103-spy-explorer-role-predeploy-01`.

- DLL SHA-256: `6D6CD1B59487A11D4F82022BE92DFAADFAD4C173E62198D09656660BADD830CC`
- PDB SHA-256: `9A06816FC630523189254F2AE8E28100ADE02945C4C723297B38FD9844EC6F64`
- Build transcript: `DevKit/Reports/20261103-spy-explorer-role-assert-build.log`

## Validation and next step

The candidate DLL/PDB and deployed DLL/PDB hashes match. The inserted source lines have no trailing whitespace. A full-file whitespace check reports whitespace in other existing edits in `CvUnitAI.cpp`; those unrelated lines were not changed for this work.

In-game validation is pending. In a running AI game, check that newly available Spies use `UNITAI_SPY`, any Spy previously assigned to exploration switches to its espionage role, and its actions are useful. Compare the next unit-composition capture and turn-time log against the baseline. This change has not yet demonstrated an improvement in unit mix or performance.
