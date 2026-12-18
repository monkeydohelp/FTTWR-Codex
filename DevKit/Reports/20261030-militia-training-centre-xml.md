# Militia Training Centre XML implementation — 2026-10-30

## Implemented in FTTW-R Test

- Added one shared Militia Training Centre for Vault and non-Vault cities.
- It requires Protectors technology and Militia, costs 3,000 Production, supplies 5 Recruit resources, and provides 4 Cook, 2 Military Trainer, and 4 Protector slots while Militia is active.
- Added building name, Civilopedia, and Strategy text. Updated Militia Pedia, Strategy, and Help to expose the new content and clarify that building outputs are gated by Militia.
- Added the Militia civic's +2 Food per assigned Cook effect and exposed it in the civic's Pedia, Strategy, and Help text.
- Static inspection caught malformed cloned specialist entries (numeric IDs in place of specialist type/count fields); these were corrected before validation.

## Validation and runtime

- `CIV4BuildingInfos.xml` and `CIV4BuildingClassInfos.xml` pass `DevKit/Validate-Civ4Xdr.ps1` against the receiving `CIV4BuildingsSchema.xml`.
- `CIV4CivicInfos.xml` passes the receiving `CIV4GameInfoSchema.xml` XDR validator; the Militia Cook yield vector is Food +2, Production 0, Commerce 0.
- Fallout text XML parses. The three Training Centre text keys and the Militia civic name/Pedia/Strategy/Help keys are unique and have English entries. Training Centre and class IDs are unique.
- Existing DLL code applies civic `SpecialistYieldChanges` to player specialist yields and gates building construction and active effects through `PrereqAndCivics`; the Cook bonus, slots, and Recruit grants therefore deactivate outside Militia and reactivate when it returns.
- XML/text-only change; the Assert DLL is unchanged. No in-game runtime check has been performed. Verify the Cook food yield, building availability, Recruit output, specialist slots, and civic off/on behavior in a fresh Test game.
- Militia Commander aura/control/save/AI work and the broader five-civic implementation remain outstanding.
