# MASH combat surgery promotions — 2026-10-30

## Implemented in FTTW-R Test

- Added Combat Surgery I, II, and III. Each rank increases healing strength by 5 on the MASH tile and adjacent tiles; the ranks require the preceding rank.
- Restricted Forward Triage I/II and all three Combat Surgery ranks to MASH units through the promotion validity check.
- Added player-facing names, descriptions, and help text for all three ranks.

## Build and deployment

- Promotion XML passed the receiving Unit XDR schema. The game-text XML parsed, and the new text keys were checked.
- Incremental VC7.1 NMAKE `TARGET=Assert` build succeeded. `CvInfo_Unit.cpp` recompiled and the DLL linked.
- Civ IV was closed before deployment. The deployed Test DLL SHA-256 is `E45B88AC0951FF1748897E6EAECEE6956D9502C4529101DDBDE29CDCDA750C53`; the PDB SHA-256 is `7DCC335224E558620A7979447989F2BEB8E903AF8041CADF7ABCC7F9787C9943`. Both match the build outputs.
- The prior Test DLL, PDB, and lane manifest are backed up at `DevKit/Backups/20261030-182117-mash-combat-surgery-predeploy`.

No in-game runtime check has been performed. Confirm that non-MASH units cannot select these promotions and that all three healing ranks work in a fresh game. This is a small Militia support slice; the five-civic military branch remains in progress.