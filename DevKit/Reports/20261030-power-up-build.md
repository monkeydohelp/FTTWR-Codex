# Professional Military Power Up build — 2026-10-30

## Implemented

- Added per-city, per-unit-combat Power Up progress for the Military Base and (V) Military Command Facility, initially configured for Gun units.
- Added cumulative thresholds and a city-screen promotion picker. Promotions are bought with Gold, stored on the building, and granted to future matching units.
- Restricted progress, purchases, and granted-promotion effects to Professional Military. Capture or building loss resets stored tracking; obsolescence pauses earning and purchases while retained promotions continue to apply.
- Added AI selection using XML priorities with a legal-promotion fallback.

## Validation and build

- `CIV4BuildingInfos.xml` passed the Buildings XDR validator; BuildingInfos, BuildingsSchema, and the changed game text file parsed.
- Scoped `git diff --check` passed.
- Full VC7.1 `TARGET=Assert` rebuild compiled all translation units and linked with `/I. /Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`. Civ IV remained closed.
- Sandboxed compiler launch failed, so the authorized local-toolchain run completed the build.
- Deployed DLL SHA-256: `FCBECC64EF9BE6A8F02382FB7671C1E755290F422C5508F98831666ABD7A3948`.
- Deployed PDB SHA-256: `EC94B91B79BC59B467936E51F73D5972BF060C7F46BE077F17C2C308887213E0`.
- Previous Test DLL/PDB backup: `DevKit/Backups/20261030-power-up-predeploy-01`.

No in-game runtime verification has been performed. Please verify Gun-unit progress, promotion purchase, future-unit grants, civic exit/re-entry, capture or rebuild reset, obsolescence, save/reload, and AI behavior in Test.