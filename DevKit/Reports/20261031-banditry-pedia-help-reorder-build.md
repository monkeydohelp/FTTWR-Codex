# Banditry Civilopedia help order and icons

Date: 2026-10-31

## Change

- Moved the Bandit Camp and Death Pit details out of the base Banditry help string. The DLL now appends them after the generated gated unit and building links.
- Replaced yield and commerce names in Banditry help text with the in-game icons.
- Corrected the standard improvement pillage percentage format string.

## Build and deployment

- Full VC7.1 Assert build from FTTW-R Test using the explicit `source_list` then `all` targets. The build remains optimized (`/O2`, `/arch:SSE2`) and includes `FASSERT_ENABLE`.
- Recompiled `CvGameTextMgr.cpp` with `/Zd` and relinked with `/DEBUG` to produce an updated PDB.
- Deployed to `Assets` while Civ IV was closed.
- DLL SHA-256: `D5FDBFF094A4AD8273759240C87BA81A61FA0F367207F0A4DFDB11F25E1B5BCC`
- PDB SHA-256: `93DCC08DD7A3B54EB11823F6A1AF0690642F210C25F1CF0F52412DCC56EE0641`
- Previous DLL and PDB are backed up under `DevKit/Backups/20261031-064147-banditry-pedia-predeploy`.

## Validation

The civic text XML parsed, targeted text keys were unique, `git diff --check` passed for the edited source files, and the DLL/PDB output hashes match the deployed Test copies. In-game Civilopedia confirmation remains pending.
