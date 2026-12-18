# Gangster purge unit Civilopedia help

Date: 2026-10-31

## Change

- Civilopedia unit help now describes the existing ability to attempt to remove one hidden Gangster from a city.
- The line appears for Security units with a configured purge chance. It shows the base success chance, the +10 percentage point effect of each Gang Busting promotion, and the 1 XP success reward.
- Sentry Bot is omitted because its purge chance is unset. No gameplay behavior changed.

## Build and deployment

- Incremental VC7.1 Assert build from FTTW-R Test; `CvGameTextMgr.cpp` recompiled and the DLL linked.
- No Civ4 process was present during deployment.
- DLL SHA-256: `CDA38F9D070D91B7AB2A9DF38BEF989BB5A97EE19E37F29F73C41EDAD01A3786`
- PDB SHA-256: `7944B32C2AF0811A08DDD10D192E03616F157062EB5B8B61CE171E782C4E207B`
- Previous DLL/PDB backup: `DevKit/Backups/20261031-gangster-purge-unit-pedia-predeploy`

## Validation

- Game text XML parsed; the new key is unique and has an English string.
- The candidate and deployed DLL/PDB hashes match.
- No in-game check has been performed. Verify the help line on an eligible Security unit in the Civilopedia.