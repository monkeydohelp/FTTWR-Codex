# Authority founding and Auto Play assertion fix

Date: 2026-10-31  
Lane: FTTW-R Test

## Changes

- Moved faction political-authority founding from generic building-count processing to successful `ORDER_CONSTRUCT` completion for the building marked `bFoundReligion`.
- Mapped each of the ten faction civilizations to its own Authority identity through `FoundingReligion`. The existing leader `FavoriteReligion` path remains as a compatibility fallback.
- Kept the National Capital's `TECH_CAPITAL_CITY` prerequisite. That technology is Renaissance era and has a cost of 8,000.
- Fixed the Auto Play assert in AI building valuation: negative commerce changes use signed division rather than the unsigned ceiling helper.

The old founding hook ran whenever a building count increased, including free buildings and building transfers. Those count changes no longer found an Authority.

## Validation and build

- Civilization and religion XML parsed. All ten configured faction religion IDs resolve.
- `BUILDING_NATIONAL_CAPITAL` is the only building marked `bFoundReligion`; it retains its Renaissance `TECH_CAPITAL_CITY` prerequisite.
- Scoped `git diff --check` reported no whitespace errors.
- Full VC7.1 Assert rebuild from the installed Test source rebuilt the PCH and all 170 translation units with `/I.`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`.
- Civ IV was closed during deployment.

## Deployed Test artifacts

- DLL SHA-256: `A3E9909E90F606E995D31E034C1B909E0C0590083136C3F0C27002F5C8B7A357`
- PDB SHA-256: `843164037649B719C7CB8561265681A9A5BD167BBA13F01E2396DEC8BBF5B8DB`
- Build outputs and Test `Assets` hashes match.
- Previous DLL, PDB, and build-lane manifest: `DevKit/Backups/20261031-authority-founding-predeploy-01`.

## Runtime status

No game session was launched. Please use a new game to verify each faction's Authority notice appears only after its National Capital is completed; existing saves do not retroactively undo Authorities already founded. Also confirm Auto Play no longer hits the signed-commerce assertion.