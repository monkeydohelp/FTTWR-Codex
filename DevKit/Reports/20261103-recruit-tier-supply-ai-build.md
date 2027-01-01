# Veteran and Elite recruit access — 2026-11-03

## Roster audit

The unit roster contains four Veteran/Elite-capacity unit types. All four require a civic; there are no ungated Veteran or Elite types.

| Tier | Unit | Civic gate |
|---|---|---|
| Veteran | Drill Sergeant | Professional Military |
| Elite | Special Forces | Professional Military |
| Elite | Raider Lord | Banditry |
| Elite | Militia Commander | Militia |

This is separate from explicit Advanced Recruit consumption. Four units consume BONUS_RECRUITS_ADVANCED: Prize Fighter (Strength), Raider Lord (Banditry), MASH (Militia), and Militia Commander (Militia). The Drill Sergeant and Special Forces have Veteran/Elite capacity requirements but do not consume Advanced Recruits.

The turn-350 unit-mix CSV contains 408 rows for 10 sampled AI players (IDs 1–9 and 18; human player 0 is not included). None of the four Veteran/Elite unit types appears in that AI snapshot. This is an AI-only sampled snapshot, not a total count of every faction and human unit in the saved game.

## Supply and AI valuation changes

The recruit grant setup now provides Veteran and Advanced capacity from base and civic-linked sources. Current sources include Barracks and (V) Military Billet grants, Veteran capacity from Watchfire Muster Camp and Vault Emergency Muster Station, and civic sources through Quartermaster Depot, Militia Training Centre, Bandit Camp, Death Pit, and Stash House.

CvPlayerAI::AI_civicValue now considers reachable Veteran and Advanced Recruit grant buildings when scoring a candidate civic. It evaluates the strongest source at each tier using the existing bonus valuation, accounts for available/owned sources and civic/technology access, and caps the forward-looking civic addition at 40. This is an incentive signal; it does not force civic adoption, building production, or advanced-unit production.

## Build and deployment

- Incremental VC7.1 TARGET=Assert build compiled CvPlayerAI.cpp.
- NMAKE source_list and all were separate calls. The restricted compiler-spawn attempt returned U1045; the documented local-toolchain retry succeeded.
- The first link did not refresh the PDB, so the generated Assert DLL/PDB were relinked with explicit /DEBUG and both fresh outputs were deployed.
- Civ IV was closed during deployment. Candidate and deployed hashes match:
  - DLL SHA-256: C47E643711E998F773827FC0E3F7061FFB69C02C1B9B3E845EC9FC662094FC76
  - PDB SHA-256: 250EDDBC0193DC3A1B796D1BBC0473D34C21E5004B12F97A3F2AEB9968EDFAF2
- Previous deployed DLL, PDB, and build-lane manifest are backed up at DevKit/Backups/20261103-recruit-tier-supply-ai-predeploy-01.
- Build transcript: DevKit/Reports/20261103-recruit-tier-supply-ai-assert-build.log.

## Validation status

The building XML parsed and the grant entries were enumerated. The changed AI source compiled and the Assert DLL linked. No in-game behavior test was run in this pass. In the next AI run, compare civic adoption, recruit-grant buildings, Veteran/Advanced supply, and fielded Drill Sergeants, Special Forces, Raider Lords, and Militia Commanders against the turn-350 baseline.
