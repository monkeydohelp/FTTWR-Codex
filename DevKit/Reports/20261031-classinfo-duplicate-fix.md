# FTTW-R Test repeated class-info startup assert

Date: 2026-10-31  
Lane: FTTW-R Test  
Symptom: Assert in `CvXMLLoadUtilitySet.cpp`, `SetGlobalClassInfo`, message `CvInfo element loaded repeatedly`.

## Diagnosis and repair

The Civ4 startup log confirmed the active mod was `Mods\\FTTW-R Test` and showed XML loading in `CIV4BuildingInfos.xml` at the relevant stage. The Test INI has modular loading disabled. An XML scan found two repeated `BuildingInfo` Type identifiers in that file: `BUILDING_GREAT_PALACE` and `BUILDING_MILITARY_ACADEMY`.

Consolidated each later Militia override into the original building record and removed the duplicate record. The Great Palace retains its courthouse prerequisite and Politician specialist, alongside the newer Militia Recruit grant and Cook, Military Trainer, and Protector slots. The Military Academy retains its latest Recruit grant and specialist slots. The pre-fix XML is backed up at `DevKit/Backups/20261031-classinfo-duplicate-prechange/CIV4BuildingInfos.xml`.

## Validation and status

- `CIV4BuildingInfos.xml` parses and passes `CIV4BuildingsSchema.xml` XDR validation.
- Scanned all 227 active XML files; no repeated Civ4 class-info Type identifiers remain. Each affected building now appears once.
- Scoped `git diff --check` found no whitespace errors; Git emitted only its existing LF/CRLF normalization warning.
- XML-only repair: the deployed Assert DLL remains unchanged. SHA-256: `71ECAC3044B484D0D0731C3D5CD5062C2B49DED79BD187509BAF94FC85F40706`.
- Fresh game startup has not yet been verified. Relaunch FTTW-R Test to confirm the assert is gone.