# AI treasury-strike assert diagnostic candidate

Date: 2026-11-01  
Lane: FTTW-R Test

## Reported runtime issue

The game repeatedly displayed an Assert DLL dialog around turns 270-273:

- `CvPlayer.cpp`, `CvPlayer::doGold`
- Expression: `isHuman() || isAnarchy()`

The affected AI had entered a negative-treasury strike. `doGold()` already
zeroes the treasury, marks the player as striking, and, after sustained strike,
disbands units until the gold rate recovers. The assertion interrupted autoplay
even though this recovery path allows an AI strike to occur.

## Candidate change

The assertion was replaced with nonblocking diagnostics for non-human,
non-anarchy players. The existing treasury and unit-disband recovery behavior is
retained. Each sustained AI strike writes turn, player/civilization/leader,
treasury change, strike duration, city count, units before and after recovery,
and the resulting gold rate to `AIGoldStrike.log` in the game's Logs folder.

## Build evidence

Built from the installed C: FTTW-R Test source with the configured VC7.1
`TARGET=Assert` toolchain. `NMAKE source_list` and `NMAKE all` were run as
separate steps through the recorded Fallout-TTW - R tool package. The
incremental build recompiled `CvPlayer.cpp` and linked the DLL.

- Candidate DLL SHA-256: `5B5C27FF552FEB9FB769C81AE49E286B9B3DDBF390940380C7A2DE49911B6CEE`
- Candidate PDB SHA-256: `F46CC3FCB6994519AD37BCC74837097D6ACE9F3F03A593F8C709A250E1C73D59`
- Candidate output: `CvGameCoreDLL_Source/Project/temp_files/Assert/`

## Deployment state

Deployment was attempted after the game process query returned no matching
process. Windows refused to replace `Assets/CvGameCoreDLL.dll` because another
process still holds it open. The prior DLL and PDB are preserved at
`DevKit/Backups/20261101-ai-gold-strike-nonblocking-predeploy-01`. The PDB was
restored after the DLL copy was blocked, so the installed pair remains matched:

- Installed DLL SHA-256: `3F9EC50D95A4CC5EF05B0780F98766A0E1C766C39B71ACB4ED49B937D4148DB7`
- Installed PDB SHA-256: `A38E1A1C51227C53E046A8CBBBB307477F3D83C6E809D056116453E032E9FBF4`

The candidate is not deployed and has not received in-game runtime validation.
Close the process holding the installed DLL, then copy the candidate DLL/PDB to
`Assets/` and verify their hashes before testing the next autoplay segment.

## Superseding combined build

The candidate above was superseded on 2026-11-01 by the clean combined
performance-diagnostic build recorded in
`DevKit/Reports/20261101-ai-turn350-group-update-followup.md`. That build
contains the same nonblocking treasury-strike change plus per-unit AI timing.
The superseding DLL/PDB are deployed to Test Assets at SHA-256
`3E3A3DBAF406B753FEB08854AA7C0BD982BF52835C0C35A2EACC9238F7B60E5E` and
`B1895F88E067E4781254839F95AA67B60811A5D812681B0B3843DFE318EB4932`.
