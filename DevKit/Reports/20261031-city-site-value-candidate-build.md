# Settlement AI resource and Vault valuation build

Date: 2026-10-31  
Lane: FTTW-R Test

## Changes

- City-site evaluation values additional usable copies of improvement resources by the output they enable in connected ResourceCapacity buildings and by the unit production capacity those copies can unlock.
- Duplicate-resource value tapers more gradually, and the high-resource-density penalties are weaker. The deadlocked-resource penalty remains.
- Legal Vault sites receive a higher founding-value floor, representing the Vault-only building chain. The current XML has 91 `bPrereqVault` building entries, including upgrade variants; the evaluator does not count each variant as a separate guaranteed payoff.

## Build and deployment

- Clean VC7.1 NMAKE `TARGET=Assert` build from the installed FTTW-R Test source. All DLL translation units compiled, then the DLL linked with `/I.`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`.
- Civ IV was closed before deployment. The candidate DLL and matching PDB were copied into Test Assets.
- Deployed DLL SHA-256: `1BB34A4A3D6D6BB982AC207773B36A6D91667C6317989B32EB29A62996BBB7D3`
- Deployed PDB SHA-256: `829D3347F4D3E2CA876D56403CF16AD280607F0C200D5EC5DA311542BC078D4C`
- Previous runtime DLL, PDB, and build-lane manifest backed up at `DevKit/Backups/20261031-city-site-value-predeploy-01`.
- `FTTWR_BUILD_LANE.json` now records the deployed DLL hash and this build.

## Validation and runtime status

- DLL/PDB hashes in Test Assets match the build outputs. Scoped `git diff --check` passed.
- The game has not been relaunched, so the new city-site priorities have not yet been checked in-game.
