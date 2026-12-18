# Civic gated-content Civilopedia formatting

Date: 2026-10-31

## Change

- Gang, Militia, Professional Military, and Robotic Armies now show civic-specific unit/building details after the generated gated unit and building links, matching Banditry.
- Added a shared civic-detail selector in `CvGameTextMgr.cpp` for the five military-option civics with custom gated-content details.
- Replaced explicit yield and commerce names with their in-game icons in the affected civic help and description text, including Human Testing, Refuge, and Military Science.

## Build and deployment

- Incremental VC7.1 Assert build from FTTW-R Test. `CvGameTextMgr.cpp` compiled with `/I.` and `/Zd`; the DLL linked with `/DEBUG`.
- Civ IV was closed before deployment.
- DLL SHA-256: `207DBA5CCCAC08CDF00A5F579CCA5EE69F7769F461EB7C9C50A1CE6E2F547E16`
- PDB SHA-256: `F3B0D162A103EB0EECF6D6E3371A6DCDEFDD91CD14F95039ECBC381198A476DC`
- Previous DLL/PDB backup: `DevKit/Backups/20261031-071425-civic-pedia-formatting-predeploy`

## Validation

- Civic text XML parsed; all text keys are unique.
- Scoped `git diff --check` passed.
- Build output and deployed Test DLL/PDB hashes match.
- No in-game check has been performed. Confirm that gated links precede civic-specific details and that the icons render correctly.
