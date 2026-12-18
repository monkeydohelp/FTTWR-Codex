# Militia Commander and Drill Sergeant implementation slice — 2026-10-30

## Implemented in FTTW-R Test

- Added the Militia Commander. It has 0 base combat, 2 moves, 10,000 Production, requires the Militia civic and a local Militia Command Center, consumes one Elite Recruit on completion, and has no population cost or empire cap.
- Its base command aura reaches 1 tile and provides +10% combat to eligible friendly land combat units. It has six control points per turn; each supported target can receive support once per turn. Added Radio Relay I/II, Expanded Command Staff I–IV, and Coordinated Fire I–III.
- Added the Drill Sergeant. It has 0 base combat, 2 moves, 8,000 Production, requires Professional Military and either a local Military Base or Vault Military Base, reserves a Veteran Recruit without consuming it, and consumes one population.
- Its base aura reaches 1 tile and increases eligible friendly land unit combat XP by 25%. Added Field Exercises I–III for +25% each and Forward Instruction for +1 aura radius.
- Implemented civic-gated aura effects, closest-source selection, per-turn control-point refresh and use, combat support retention for the turn, victory XP for the supporting instructor, save serialization, and AI movement to the largest friendly land group.
- Replaced protected CvPlot::getUnitByIndex calls with the public unit-list iterator after the Assert compile identified the access error.

## Validation and deployment

- Unit, unit-class, unit-combat, and promotion XML passed the receiving XDR schemas.
- Verified 13 promotion prerequisites and their unit-combat restrictions; all referenced combat types, text keys, and the shared promotion button resolve. New unit and promotion Type IDs are unique.
- Scoped git diff --check passed; Git reported existing mixed line endings.
- VC7.1 NMAKE TARGET=Assert compiled the source and linked successfully.
- Build candidate and deployed Test DLL SHA-256: 13D0DA7C05994C54B096B7CC104DB0AA7A456ED634883585A82B20597D8268B9.
- Build PDB SHA-256: 7DCC335224E558620A7979447989F2BEB8E903AF8041CADF7ABCC7F9787C9943.
- Previous DLL/PDB and build-lane manifest are backed up at DevKit/Backups/20261030-command-aura-predeploy.

No in-game runtime verification was performed. Test aura allocation, promotion choices, AI behavior, civic changes, and save/reload in a fresh game. The five-civic military implementation remains in progress.