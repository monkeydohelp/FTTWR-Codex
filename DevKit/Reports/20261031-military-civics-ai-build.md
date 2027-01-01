# Military-option civic Assert build

Date: 2026-10-31  
Lane: FTTW-R Test  
Scope: Finish the five Military-option civic implementation and fix AI target selection for deniable Nomad Bandit improvement pillaging.

## Changes in this build

- Added Nomad Bandit AI selection for foreign improved plots while at peace when the unit has Hidden Nationality and Raider's Instinct. The AI excludes vassal relationships and asks the pathfinder to avoid danger; the existing pillage legality and mission handling still decide whether the action can execute.
- Corrected the XML schema order for the Security category prerequisite on Gang Busting I, II, and III.
- Built the already implemented Gang, Banditry, Militia, Professional Military, and Robotic Armies civic content with the current Assert DLL source.

## Validation

- Ten changed Civ4 XML files passed their receiving XDR schemas.
- Scoped text parse/reference audit: 8,443 unique text tags, 125 relevant references, and zero missing English keys.
- `git diff --check` passed for `CvUnitAI.cpp` and `CIV4PromotionInfos.xml`.
- Full VC7.1 NMAKE `TARGET=Assert` rebuild from the installed C: FTTW-R Test source completed. The PCH and full translation-unit source list were refreshed; the link completed and copied the DLL to the Assert output.
- Build settings included `/I. /Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`. Civ IV was closed during deployment.

## Deployed artifacts

- DLL SHA-256: `71ECAC3044B484D0D0731C3D5CD5062C2B49DED79BD187509BAF94FC85F40706`
- PDB SHA-256: `0818FDFBB048DAB0B7A5916EF11B36C8B95E7ED81A8DB70FC2BE105A13B7B7A6`
- Candidate and `Assets` DLL/PDB hashes match.
- Predeployment DLL/PDB and build-lane JSON are backed up at `DevKit/Backups/20261031-military-civics-build-predeploy-01`.

## Runtime status

No in-game test was performed. The build is installed in FTTW-R Test and awaits a fresh-game check of civic gating, unit/building availability, peaceful Nomad Bandit improvement targeting and pillaging, diplomacy effects, AI behavior, and save/reload. This build has not been promoted to FTTW-R Stable or main.