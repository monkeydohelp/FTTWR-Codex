# Militia medical support implementation slice — 2026-10-30

## Implemented in FTTW-R Test

- Added the Militia-gated MASH unit, based on the Combat Medic Truck. It requires Combat Medicine, the Militia civic, and the Militia Command Center; it consumes one Advanced Recruit on completion.
- Added a base healing radius of 1 and free First Aid, Doctor, and Life Giver promotions. Healing uses the strongest eligible source without stacking and respects the active civic gate.
- Added Forward Triage I and II, which each increase radius by one; the radius is capped at 3.
- Added the one-per-empire Militia Command Center, gated by Military Out Posts and Militia. It grants two Advanced Recruits while Militia is active and has 10 Cook, 10 Military Trainer, and 10 Protector specialist slots.

## Validation and deployment

- The four changed unit/building XML files passed their receiving Civ4 XDR schemas; the game-text XML parsed and new text references were checked.
- Full VC7.1 NMAKE TARGET=Assert rebuild completed after removing the stale Assert PCH; all source translation units compiled and the DLL linked.
- Civ IV was closed for deployment. Candidate and deployed DLL SHA-256: `
C656F6EBF2B2347069D24C9C9AED1956D4DBC4FAEBFFBD982190C6E67F2A8777
`. Candidate and deployed PDB SHA-256: `
515262E1C78374C7BCE269F3A9D2D0DF5F214D0D918CB2EC2E5156F15473440F
`.
- Previous Test DLL/PDB and the prior build lane manifest are backed up at `
DevKit/Backups/20261030-180309-mash-medical-support-predeploy
`.

No game runtime test has been performed. Fresh launch, MASH healing/radius and no-stacking behavior, civic switching, Command Center resource/specialist effects, and save/reload still need in-game verification. This does not complete the Militia branch or the broader civic revamp.
