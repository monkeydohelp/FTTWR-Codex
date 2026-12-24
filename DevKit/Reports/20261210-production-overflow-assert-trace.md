# Production overflow assert trace

Date: 2026-12-10

## What the assert means

The screenshot points to `CvCity::handleOverflow` at `FAssert(getOverflowProduction() == 0)`. This is separate from the found-city score overflow. The production code normally consumes and clears the pending overflow before it removes a completed order. The assert means `handleOverflow` was entered while overflow was still stored; the screenshot alone does not show which city or order transition caused it.

## Diagnostic build

The assert remains enabled. Immediately before it, the DLL now logs a line only when the stored overflow is nonzero. The line includes game turn, city ID and name, owner, coordinates, previous overflow, incoming raw overflow, production modifier, and order type. This is diagnostic instrumentation; it does not clear or alter the overflow.

- Full VC7.1 build: 170 source files compiled.
- Candidate is x86 PE32; all 1,277 exported symbols match the previous DLL.
- DLL SHA256: `D4418ACAF0358297F4EAB03B45495A924E484C9DED9B0437EA83FF598A09820F`.
- PDB SHA256: `4CD5EAFB7BD605E4C286BC7ED73F98AD883230A710B643E8651BEE278FFA6449`.
- Previous clamp DLL/PDB backup: `DevKit/Backups/20261210-production-overflow-trace-predeploy-01`.
- Build log: `DevKit/Reports/20261210-production-overflow-trace-vc71-build.log`.

## Test

Run **FTTW-R Test** and load `AutoSave_AD-2156-July-Week 1.CivBeyondSwordSave`. Advance toward turn 314, week 3. If the assert recurs, close the game and send:

`C:\Users\johnn\Documents\My Games\beyond the sword\Logs\ProductionOverflowAssert.log`

The game has not yet been tested with this trace build. The earlier found-city clamp remains included.
