# Commerce-rate overflow fix — 2026-12-09

## Diagnosis

The turn-398 assertion was caused by the derived player commerce-rate cache being stored as a signed 16-bit value. The research commerce total had grown past the short range, so the cached rate wrapped to -32,725. The assertion appeared when a later commerce change added 12,075 hundredths.

The captured ledger shows player 2's cached commerce total and the sum of its 21 city rates both equaled 3,281,030 hundredths before the change. This was not negative city output or a stale city/player ledger; it was overflow in the narrowed, derived whole-rate cache.

## Correction and save compatibility

- Widened CvPlayer::m_aiCommerceRate to the normal 32-bit integer map.
- Bumped the player save flag to 25. New saves write/read the full-width cache. Older saves with flags 17–24 still consume the serialized short map so the stream remains aligned.
- Bumped the game save flag to 29. When loading an older game, the full-width player cache is rebuilt after all cities have loaded. This lets the existing turn-398 save load through the compatibility path.

## Build and deployment

- Clean VC7.1 TARGET=Assert build: NMAKE clean, source_list, and all were separate steps. All 170 translation units compiled and the x86 DLL linked successfully.
- The installed DLL/PDB hashes match the candidate build:
  - DLL: 9943B0F11CA86E0959B146CC9AECBF9C3F4B002A414B78D4AB8907AC7E8476FF
  - PDB: 5116D307362E540E14975F61B3A1899DB7E02849F5BBCC5306CCF85C0913DB7A
- The previous installed DLL/PDB pair is preserved at DevKit/Backups/20261209-commerce-rate-overflow-predeploy-01.
- Build transcript: DevKit/Reports/20261209-commerce-rate-32bit-assert-build.log.

## Runtime verification

The game was closed during deployment and the installed files were hash-verified. The user reports gameplay progressed past the prior turn-398 assertion point without recurrence, then saved and reloaded without incident. This confirms the targeted assertion check and the new 32-bit cache save/reload round-trip in the tested run.