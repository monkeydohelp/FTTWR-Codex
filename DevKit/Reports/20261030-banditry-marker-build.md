# Banditry implementation slice — 2026-10-30

## Implemented in FTTW-R Test

- Added Nomad Bandit and Raider Lord unit and unit-class entries, Bandit Camp and Death Pit building entries, and Raider's Instinct / Raider's Cut promotion entries.
- Added Banditry help, Civilopedia, strategy, unit, building, and promotion text.
- Removed inherited city population thresholds from both units, cleared the Nomad Bandit's Great Person unit type, made the Raider Lord visible, and removed copied building obsolescence.
- Restricted Raider's Instinct to its free unit grant; it cannot be selected as an earned promotion.
- Preserved deniable improvement pillaging for the Nomad Bandit and the existing civic-scoped promotion eligibility and standard improvement pillage-gold modifier.

## Validation and build

- Parsed all seven changed XML and text files.
- Checked uniqueness of the new type IDs and text keys, plus unit/building art and promotion references.
- Incremental VC7.1 NMAKE TARGET=Assert build recompiled CvUnit.cpp and linked successfully. The sandboxed NMAKE attempt returned U1045: spawn failed; the installed local toolchain retry completed.
- Civ IV was closed before deployment. The build output and deployed Assets/CvGameCoreDLL.dll SHA-256 both equal EDB8F28B5AC12BFA3980F61FE1CA23CA735EFF45B8A4EE19727C09E5D87A8AEF. The PDB SHA-256 is F3B0D162A103EB0EECF6D6E3371A6DCDEFDD91CD14F95039ECBC381198A476DC.
- Previous Test DLL/PDB are recoverable at DevKit/Backups/20261030-155530-banditry-marker-predeploy.

No game runtime test has been performed. Unit availability and resource consumption, hidden-nationality movement pillaging, promotion purchase/access, civic switching, and save/reload still need in-game verification. The military-civic revamp remains in progress.