# Bonus Resource Button Art Implementation

## Scope

FTTW-R Test has 49 active bonus types. Each now has distinct, original high-resolution resource button art, with square 128px and 64px variants and transparent backgrounds. The 128px DDS files are wired to the active bonus art definitions.

## Art treatment

- Created 49 individual high-quality source illustrations for the bonus types, including replacements for placeholder and shared art.
- The Big Horner source was corrected from a bison-like placeholder to the shaggy, spiral-horned ram shown in the supplied reference.
- Gecko, Golden Gecko, and Fire Gecko now share the Fallout crouched body form; the standard Gecko has a smooth back without dorsal spines.
- Removed tile borders and opaque backgrounds. Each source is centered with a clear transparent margin.
- Rebuilt Fusion Cells around a single worn olive and brass energy cartridge in a classic Fallout-style silhouette; its 64px and 128px buttons and GameFont glyph use the revised art.
- Advanced Munitions now uses the earlier Fusion Cells source: three worn metal energy cells with luminous cyan cores. Its former conventional-round source is preserved in `_CodexBackups/BonusResourceAdvancedMunitions-Source-20261231-155358`.
- Exported 49 128px and 49 64px DXT3 DDS buttons. The 64px versions are companion assets.
- Split 14 bonus records from shared art definitions so each active bonus has a unique button.
- Kept existing map model references and scale values. Assigned unique FontButtonIndex values to all 49 active bonuses and synchronized both GameFont atlases from their matching 64px button art.

## Files

- `Assets/Art/Interface/Buttons/BonusResources/BonusButtonArt/BONUS_<TYPE>_128.dds` and `_64.dds`: game button art.
- `Sources/BonusResourceHighQualityPNGs/`: 49 original transparent source PNGs.
- `Sources/BonusResourceHighQualityPreviews/`: 64px and 128px PNG previews.
- `Sources/BonusResource_HQ_Review_128.png`: labeled 128px contact sheet.
- `Sources/BonusResourceHighQualityManifest.json` and `BONUS_RESOURCE_BUTTON_ART_IMPLEMENTATION.csv`: source and output mappings.
- `Sources/BuildBonusResourceButtonArt_HQ.ps1` and `WireBonusResourceButtonArt_HQ.ps1`: repeatable build and XML wiring scripts.
- `Sources/SyncBonusResourceGameFontGlyphs_HQ.ps1`: assigns unique glyph slots to all 49 active bonuses and synchronizes both GameFont atlases.
- `Assets/XML/Art/CIV4ArtDefines_Bonus.xml` and `Assets/XML/Terrain/CIV4BonusInfos.xml`: button paths and unique active art tags.

## Static verification

- 49 BonusInfo records resolve to 49 unique active BonusArtInfo definitions.
- All 49 active Button fields point to their matching 128px DDS; all 98 64px and 128px DDS outputs exist.
- DDS headers and payload lengths match DXT3 at 64x64 (4,224 bytes) and 128x128 (16,512 bytes).
- All 98 preview PNGs have the requested dimensions and sampled fully transparent pixels.
- Four unreferenced legacy files for the old Movies and Incense button names were removed from the active art folder and preserved in `_CodexBackups/BonusResourceButtons-UnreferencedLegacy-20261231`.
- Existing art outputs and the pre-wiring XML are preserved in timestamped `_CodexBackups` folders.
- No in-game render was performed.