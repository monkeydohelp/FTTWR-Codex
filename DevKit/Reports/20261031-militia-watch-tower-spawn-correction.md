# Militia Watch Tower spawn correction

Date: 2026-10-31

## Change

- The Militia-gated Watch Tower now spawns the generic Survivor instead of Scout, which is a Wasteland Tribes unique unit.
- The civic help text now identifies Survivor as the spawn.
- The one-time-on-build trigger and Militia civic gate are unchanged.

## Validation

- Improvement and text XML parsed; the Watch Tower references the existing `UNIT_SURVIVOR` record.
- XML/text-only change; no DLL rebuild was needed because the existing spawn code reads `SpawnUnitType` from XML.
- No in-game check has been performed. Confirm the spawn in a fresh Test game.