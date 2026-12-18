# Production overflow preservation fix

Date: 2026-12-10

## Diagnosis

The trace recorded turn 314, city 8192, **Quincy Ruins**, owner 18, at (28,16): 19 previously stored overflow, 173 new raw overflow, production modifier 0, order type `ORDER_TRAIN`. The city commerce trace also recorded this city in disorder during turn 314. This fits the city retaining earned overflow while its production phase was suspended and an order was changed.

## Change

`CvCity::handleOverflow` now adds any existing stored overflow to the newly computed, capped overflow before storing the result. It no longer asserts that prior overflow must be zero or overwrites previously earned overflow. The normal completion path is unchanged: `doProduction` clears overflow after applying it to production, so this merge only matters when pending overflow survives until another order change.

## Build and deployment

- Full local VC7.1 build: 170 source files compiled.
- Candidate is x86 PE32; its 1,277 exported symbols exactly match the prior trace DLL.
- DLL SHA256: `387B4382B2B024175A74F9A00B8B01D0F8641DD8D65D19FED56447D1D9D426F9`.
- PDB SHA256: `2020B2839D4A23E09205049A38A3C5CB2AE0A8733883EC319423988017B5D0B4`.
- The deployed DLL/PDB match the candidate hashes. The trace-build DLL/PDB are backed up at `DevKit/Backups/20261210-production-overflow-merge-predeploy-01`.
- Build log: `DevKit/Reports/20261210-production-overflow-merge-vc71-build.log`.

## Runtime check

The trace build reproduced the assert and provided the values above. The merge fix has not yet been run in-game. Load `AutoSave_AD-2156-July-Week 1.CivBeyondSwordSave` with **FTTW-R Test**, advance past turn 314, week 3, and confirm the game continues without this assert.
