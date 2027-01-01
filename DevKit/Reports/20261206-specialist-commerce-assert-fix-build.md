# Signed specialist-commerce assertion — 2026-12-06

## Incident and cause

At displayed turn 123, the Assert DLL stopped in `CvPlayer::changeSpecialistExtraCommerce` because its player-wide specialist-commerce modifier became negative. The data explains the value: `CIVIC_WEALTH` applies -3 gold commerce per specialist and separately grants merchants +8. Negative contributions are intentional for non-merchant specialists, so the nonnegative assertion was invalid.

## Correction

- Permit signed player-wide and city specialist-commerce source values; remove the nonnegative assertions on those component caches.
- Keep the effective city commerce ledger nonnegative by flooring the aggregate output to zero in `setCommerceRateTimes100`. Negative specialist contributions still offset other commerce sources before this floor.
- The previously deployed negative-yield correction is also included in this full clean build.
- No save-format fields changed.

## Build and deployment

- Clean VC7.1 `TARGET=Assert` build. `clean`, `source_list`, and full `all` were separate invocations; full build used `/I. /Zd /D__out_z=` and linked with `/DEBUG`.
- Full compilation and DLL link succeeded through the local-toolchain route.
- Civ IV was closed before deployment. The installed DLL and PDB match the fresh Assert candidates.
- DLL SHA-256: `672054E1B593633F2A2329F3BE8E8DE1246722A4B3D68FD6121FEFC1D7EB7F95`
- PDB SHA-256: `18BD2A4FDB36EBF30C18A263A80BFFDD3CC0E0CDE7EE11741D4EA436972DF078`
- Previous deployed DLL/PDB backup: `DevKit/Backups/20261206-specialist-commerce-predeploy-01`
- Build transcript: `20261206-specialist-commerce-assert-build.log`

## Verification status

The clean Assert build succeeded. No tests or gameplay simulation were run. Runtime verification is pending: load a save or start a new game, activate Wealth, and verify specialist assignments continue without an assertion.
