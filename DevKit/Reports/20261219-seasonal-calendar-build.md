# Eight-step seasonal calendar — 2026-12-19

## Scope

Implemented the eight-stage seasonal date display in FTTW-R Test for all four configured game speeds. The adopted timeline starts in 2100 and spans 200 years, ending in 2300 on the final playable turn.

## Changes

- Set `STANDARD_CALENDAR` to `CALENDAR_SEASONS` and `START_YEAR` to `2100` in `Assets/XML/GlobalDefines.xml`.
- Replaced the four season entries in `Assets/XML/BasicInfos/CIV4SeasonInfos.xml` with Early/Late Spring, Summer, Fall, and Winter. Added their English labels in `Assets/XML/Text/FTTWR_SeasonCalendar_CIV4GameText.xml`.
- Added `getTurnSeasonProgressForGame` to calculate 1,600 eighth-year season ticks across the current game's playable turn range. It uses the selected game's actual start/max turns, falls back to the selected speed's configured turn count when needed, rounds with integer arithmetic, and clamps post-game dates to the endpoint.
- Routed both the displayed season label and displayed year through that shared progression so the season and year stay aligned.

## Static validation and build

- Parsed the changed XML. All eight season entries have a matching text key; `GlobalDefines.xml` reads `CALENDAR_SEASONS` and start year `2100`.
- The configured speeds and turn counts are Marathon 1,250; Epic 750; Normal 500; Quick 335. Static endpoint calculation reaches 2100 at turn 0 and 2300 at the final playable turn for each speed.
- Clean VC++ Toolkit 2003 / VC7.1 Assert build compiled all 170 translation units and linked a PE32 x86 DLL. Candidate DLL SHA-256: `BF34E4DBC1B2D97221F36CC96101E150D664CCD28274CF17F0CC79EC4026C268`. Candidate PDB SHA-256: `1637802AE016AF967A5DCBCB19EA2156C79F3E02ED53A69D78BF40F496FFF124`.
- NMAKE first hit `U1045: spawn failed`; the sandboxed direct compiler launch then hit Windows error 623. The completed build used the recorded direct VC7.1 compiler/linker route. Attempt logs are retained in `DevKit/Reports/20261219-seasonal-calendar-vc71-assert-build.log` and `DevKit/Reports/20261219-seasonal-calendar-vc71-assert-direct-build.log`; successful build log: `DevKit/Reports/20261219-seasonal-calendar-vc71-assert-direct-retry01-build.log`.

## Deployment and remaining check

The built DLL and PDB are installed in FTTW-R Test `Assets`. Their deployed hashes match the candidate hashes above. The previous runtime pair is backed up in `DevKit/Backups/20261219-seasonal-calendar-predeploy-01` (DLL `22BEA634304B5A6A6F3CC53E81475149F59BBEABF03F2BC2B224631C3E9C71A2`; PDB `336A44E5820B739AE52E57CB43D6135F3E421D2ECDE62D827AB5A90021D7E709`).

No game was launched. In-game XML loading, displayed season/date readability, endpoint behavior, and save/reload remain for the user to check. The seasonal progression is even over the available turns, but speeds with fewer than 1,600 turns necessarily skip some seasonal labels between turns. Stable `FTTW-R` was not changed.