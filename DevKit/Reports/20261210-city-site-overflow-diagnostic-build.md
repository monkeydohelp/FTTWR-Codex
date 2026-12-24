# City-site overflow diagnostic build

Date: 2026-12-10

## Finding under investigation

The new assert is an integer range check (`int_cast<short,int,1,1,0>::safeUpper`, “integer limit exceeded”). The strongest source match is the found-city score narrowing in `CvGameCoreDLL_Source/CitySiteEvaluator.cpp:1057`: the score is cast to `short`, whose upper bound is 32767. This is a likely callsite, not a proven root cause.

## Diagnostic behavior

When a found-city score exceeds `MAX_SHORT`, the DLL writes one line to `CitySiteOverflow.log` containing the turn, player and civilization IDs, score, plot coordinates, resource value, and resource-capacity value. The existing narrowing conversion and assert remain in place, so the diagnostic does not hide the failure or change the scoring result. No runtime test has been run with this build yet.

## Build and deployment

- Built with the local VC7.1 toolchain; all 170 translation units compiled.
- Verified as x86 PE32 and compared the exported symbols with the pre-deploy DLL: 1,277 exports, no differences.
- Candidate and deployed DLL SHA256: `3FCB72204373DCAC90219A830659A2D381E3CFA8374B3339B644E3D6D1B1F6D8`.
- Candidate and deployed PDB SHA256: `87C528866E832C2864A017087A0E37CE22D69460FA722E6D4A7418E1448A85D5`.
- Pre-deploy DLL/PDB backup: `DevKit/Backups/20261210-city-site-overflow-diagnostic-predeploy-01`.
- Link map: `DevKit/Reports/20261210-city-site-overflow-diagnostic-vc71.map`.

The game process was absent during the final deployment check. The deployed binaries match the candidate hashes, and the pre-deploy backup remains intact.

## Reproduction

Run the **FTTW-R Test** mod and load `AutoSave_AD-2157-November-Week 1.CivBeyondSwordSave` from the single-player autosaves. Advance through the next two weekly turns toward the same late-game point. If the assert recurs, the diagnostic line should already have been written to:

`C:\Users\johnn\Documents\My Games\beyond the sword\Logs\CitySiteOverflow.log`

After closing the game, send that log. Its resource and capacity fields will tell us whether those scoring terms account for the overflow; the assert remains available to catch other contributors too.
