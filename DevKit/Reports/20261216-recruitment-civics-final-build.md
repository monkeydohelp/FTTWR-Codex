# Recruitment Civic Branch Implementation and Build

Date: 2026-12-16  
Target: FTTW-R Test only

## Scope

Completed the approved first-pass Recruitment branch package for Refuge, Citizenship, Survivalism, Penal System, and Slavery. Stable FTTW-R was not modified.

## Implementation and correction notes

The Test branch now reflects the approved civic, building, unit, specialist, bonus-resource, improvement, promotion, captive-processing, and AI designs recorded in the Recruitment design update. This pass also corrected city-trained Immigrant civic gating, enabled unlimited Citizen specialist assignments, allowed Foragers to work Crab from an adjacent owned land tile, applied the approved Crab/Fishing Boats Food behavior, removed an invalid empty Slave build entry, repaired three Chain Gang promotion text references, and converted the legacy Autoplay text file to declared UTF-8 while preserving its 19 text values.

The first final-build attempt exposed a `const CvPlayer::initUnit` compile error in the Refugee Camp spawn path. The owner reference was made mutable, then the full clean build passed.

## Static validation

- All 12 affected receiving XDR collections passed.
- All 93 `Assets/XML/Text` files parsed.
- The 12 affected Type-ID collections had no duplicate IDs.
- Runtime startup logs showed no XML failure/error/assert/exception matches; `PythonErr.log` was empty.

## Build and deployment

A clean isolated VC7.1 Assert build compiled 170 translation units and linked a PE32 x86 DLL with 1,277 named exports. Candidate and deployed hashes match:

- DLL SHA-256: `22BEA634304B5A6A6F3CC53E81475149F59BBEABF03F2BC2B224631C3E9C71A2`
- PDB SHA-256: `336A44E5820B739AE52E57CB43D6135F3E421D2ECDE62D827AB5A90021D7E709`

The prior Test DLL, PDB, and lane metadata are preserved in `DevKit/Backups/20261216-recruitment-final-predeploy-01`. The build script is `DevKit/Scripts/Build-Recruitment-Final-VC71-Assert02-20261216.ps1`; its log is `DevKit/Reports/20261216-recruitment-final-vc71-assert02-build.log`.

## Runtime evidence and limits

The user confirmed the game launched. `init.log` records `Mod Loaded: Mods\\FTTW-R Test\\` and `Begin MenuManager`; the fresh startup completed XML initialization and Python reported no errors. This confirms startup/menu loading. It does not verify the civic mechanics in play.

The full gameplay pass still needs to exercise specialist yields and resource scaling, Refugee Camp/Immigrant flow, Hunter and Forager actions, garrison Happiness, captive processing and Chain Gang build rules, AI behavior, civic deactivation/reactivation, save/reload, and cross-civic balance at representative empire sizes.