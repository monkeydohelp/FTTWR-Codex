# Found-city score overflow fix

Date: 2026-12-10

## Diagnostic result

The instrumented run reproduced the assert at the found-city score conversion. The log recorded turn 379, player 4 / civilization 10, plot (51,17), final score 33,662, resource value 42,445, and resource-capacity value 19,912. The resource value includes the capacity contribution. This confirms an oversized site score at the `short` return boundary; it does not identify an erroneous individual resource weight.

## Source change

`CvGameCoreDLL_Source/CitySiteEvaluator.cpp` now caps the completed found-city score at `MAX_SHORT` before casting it to `short`. Resource weights and the score calculation are unchanged. This keeps the best site candidates valid and prevents the assert in debug builds or wraparound in release builds. Scores above 32,767 will tie at the maximum, consistent with the existing `short` score interface.

## Build and deployment

- Rebuilt the full DLL with the local Civ4 VC7.1 toolchain: 170 source files compiled.
- Candidate is x86 PE32; its 1,277 exported symbols exactly match the installed diagnostic DLL.
- DLL SHA256: `33DD46EFD6F66A355D0EB62A1EC98D21F229177FAA4C78C48450A375D25C038C`.
- PDB SHA256: `E71DA6AB47FD0C731B2EB3DE67807D92EE64E9CA3C67BE18A039B302DD3436B2`.
- Candidate output: `C:\Users\johnn\AppData\Local\Temp\FTTWR-CitySiteOverflowClamp-20261210-vc71-retry02`.
- The deployed DLL/PDB hashes match the candidate. The previous diagnostic DLL/PDB are backed up at `DevKit/Backups/20261210-city-site-overflow-clamp-predeploy-01`.
- Build log: `DevKit/Reports/20261210-city-site-overflow-clamp-vc71-retry02-build.log`.

## Runtime check

The diagnostic build was tested by the user and wrote `CitySiteOverflow.log` before the assert. The clamp build has not yet been run in-game. Load the recent autosave near turn 378 with **FTTW-R Test**, advance beyond turn 379, and confirm the turn proceeds without this assert. If a different assert appears, capture its full text and close the game before collecting logs.
