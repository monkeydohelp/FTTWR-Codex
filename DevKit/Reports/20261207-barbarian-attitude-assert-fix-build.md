# Barbarian attitude assertion correction — 2026-12-07

## Reported error

The screenshot showed an Assert stop in `CvPlayerAI::AI_getAttitudeVal`, with the message `Barbarian attitude shouldn't matter`.

## Correction

The guard already returned `-100` when either side was the Barbarian player, but `FErrorMsg` stopped Assert builds before that fallback could run. The diagnostic stop has been removed; the `-100` fallback remains. This keeps the existing non-Assert behavior while allowing broad AI/UI queries to continue without a modal assertion. The screenshot did not include a call stack, so the exact caller is not identifiable from the evidence provided.

Source: `CvGameCoreDLL_Source/CvPlayerAI.cpp`.

## Build and deployment

- Clean VC7.1 `TARGET=Assert` build completed successfully after separate `clean` and `source_list` steps.
- The game process was closed before deployment.
- Installed DLL SHA-256: `04DF9BD8720F04E9D562BB8378B31E284CF45AD7EA96E1F62673A6325029888E`
- Installed PDB SHA-256: `199F3B4066449A7A0ED5D2A28038C85C7E597C57097D34587FF09C3DAA6A1EE0`
- Previous DLL/PDB backup: `DevKit/Backups/20261207-barbarian-attitude-predeploy-01`
- Build transcript: `DevKit/Reports/20261206-barbarian-attitude-assert-build.log`

No gameplay simulation or tests were run. Runtime confirmation is pending in the next game run.
