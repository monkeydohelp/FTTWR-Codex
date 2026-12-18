# Survivalism Hunter and Forager build

Date: 2026-12-15

## Implemented in FTTW-R Test

- Added the repeatable Forage action and turn-based payout for eligible owned, unimproved land resource tiles. Approved food resources yield +8 Food and Scrap Metal, Junk, and Building Materials yield +5 Production. Crab cannot be foraged. A resource tile supports one Forager at a time.
- Added AI Forager site selection. It seeks reachable safe eligible tiles and moves on if the current resource becomes improved.
- Added Hunter Food rewards of 5 Food for a qualifying nonhuman, nonmechanical creature kill and 20 Food for clearing a creature den. The existing 300 Food Deathclaw-den pillage reward is also scaled by Hunter promotion ranks.
- Added the free Hunter-specific gate promotion and three sequential XP ranks that each increase these Food rewards by 25%.
- Added `UNITCOMBAT_ARCHER` eligibility to Entamologist without removing its existing combat classes. Connected the Hunter's Civilopedia and Strategy fields to their player-facing text keys.
- Corrected the Forager AI plot iterator to dereference the map's plot pointer before pathfinding.

## Build and deployment

The clean VC7.1 Assert build used the documented Visual Studio 2010 x86 environment, Toolkit 2003 compiler 13.10.3077, Windows SDK 7.0A, separate NMAKE `clean`, `source_list`, and `all` steps, `/I.`, `/Zd`, `/D__out_z=`, `/WX`, `/W4`, `/DEBUG`, and `FASSERT_ENABLE`. All 170 translation units compiled and the DLL linked.

Candidate and installed Test DLL SHA-256: `D28558DFA04E956A87A5B4034B23FCBA956FAA7FEE6A6B7784688D17D64D1EF7`.

Candidate and installed Test PDB SHA-256: `F3B0D162A103EB0EECF6D6E3371A6DCDEFDD91CD14F95039ECBC381198A476DC`.

The candidate is PE32 x86 and has 1,277 named exports. The previous installed Test DLL/PDB pair is backed up at `DevKit/Backups/20261215-recruitment-hunter-forager-predeploy-01`.

Build script: `DevKit/Scripts/Build-Recruitment-Hunter-VC71-Assert.cmd`.

Build transcript: `DevKit/Reports/20261215-recruitment-hunter-vc71-assert-build.log`.

## Static validation and limitations

UnitInfo, PromotionInfo, MissionInfo, AutomateInfo, and BuildingInfo XML pass their receiving XDR schemas. Unit and promotion IDs were checked for duplicates. Updated Fallout text XML parses.

The game was not launched. Forager and Hunter runtime behavior, Hunter auto-Hunt, Deathclaw-den safety decisions, civic switching, save/reload, and gameplay balance remain untested. The DLL is installed in FTTW-R Test only. Stable FTTW-R was not changed.
