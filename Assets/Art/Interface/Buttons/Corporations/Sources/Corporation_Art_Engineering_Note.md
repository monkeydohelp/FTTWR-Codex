# Corporation Glyph, Button, and Executive Logo Engineering Note

## Scope and lane

This is the reusable workflow for corporation glyphs, corporation buttons, and corporation-specific executive unit buttons in **FTTW-R Test**. Keep all design, atlas, and XML changes in Test while the content is being reviewed. Promoting any of it to main FTTW-R remains a separate, permission-gated action.

The related implementation records are [Gun Runners](GunRunners_Engineering_Note.md) and [Vinnie's executive button](Corporate_Unit_Logo_Engineering_Note.md). This guide consolidates their repeatable steps and the mistakes that caused regressions.

## Keep the three kinds of art separate

1. **Corporation glyphs** are small font symbols packed in `Assets/Res/Fonts/GameFont.tga` and `Assets/Res/Fonts/GameFont_75.tga`. They are not DDS buttons and are not inserted by changing the corporation XML order.
2. **Corporation buttons** are standalone interface images, normally 64x64 DDS files under `Assets/Art/Interface/Buttons/Corporations/`. `Assets/XML/GameInfo/CIV4CorporationInfo.xml` binds the button through that corporation's `<Button>` element. Other screens or records may have their own button fields, so trace references instead of assuming this one field updates every consumer.
3. **Executive unit buttons** are separate unit portraits, bound by `<Button>` in `Assets/XML/Art/CIV4ArtDefines_Unit.xml`. A badge painted onto the briefcase in this portrait changes the unit's UI button only. It does not change the briefcase texture on the 3D unit model; that requires tracing the NIF/shader material and using a corporation-specific texture/model variant if the texture is shared.

Do not overwrite a corporation's symbol DDS with an executive portrait, or assume changing a `<Button>` changes a NIF texture.

## Design and source-art workflow

1. Start from the corporation's approved concept and references. Decide separately what must read at a glance in a tiny glyph and what detail belongs in the larger square button. Agree on the silhouette, palette, and any badge/ring before integration.
2. Keep the glyph deliberately simple and high contrast. Prepare the small/large normal glyph and the corresponding HQ/starred variant; for the current GameFont convention, source cells are 16x16 for small and 16x20 for large. Save those as separate source PNGs in this `Sources` directory.
3. Make the corporation button a more complete logo composition when appropriate. Keep a full-resolution source and a 64x64 preview beside the note; inspect the actual 64x64 result for silhouette clarity, ring/border shape, spacing, and alpha. Never assume a high-resolution preview will survive Civ's button scale.
4. For a briefcase-logo update, use the exact executive-button image as the edit target and the approved corporation logo as the badge reference. Replace only the existing briefcase mark; preserve the portrait, pose, case, frame, lighting, crop, and background. Save a new executive-button file rather than replacing the corporation button or a shared CEO asset.
5. Keep original inputs, approved source artwork, previews, and atlas backups. Use names that distinguish the corporation logo/button, glyph variants, and executive-unit button. A generative edit of a tiny source can alter unrelated fine details; inspect the final 64x64 image and prefer a precise bounded edit when pixel preservation matters.

### Existing examples

- Gun Runners: cyan runner glyphs; the corporation logo combines a runner and a separate pistol inside the yellow ring. The pistol points away from the runner. Source, glyph variants, previews, and its task-specific record are beside this note; the in-game corporation button is `Assets/Art/Interface/Buttons/Corporations/GunRunners.dds`.
- Vinnie's Ancient Wonders: the corporation mark is the brass/gold medallion with a violet center. Its corporation button is `Assets/Art/Interface/Buttons/Corporations/VinniesAncientWonders.dds`; the executive portrait is a different file, `Assets/Art/Interface/Buttons/Units/VinnieAncientWondersExecutive.dds`.
- Iguana Bob's Bites: the button combines a simple iguana and bold `IBB` wordmark, with only the middle `B` bright red. The button and glyph share dark olive `#65722B`; the small glyph is an optimized side-profile lizard with splayed feet rather than a direct reduction of the full logo. Its headquarters variant adds the usual gold star. The button is `Assets/Art/Interface/Buttons/Corporations/IguanaBobsBites.dds`.

## GameFont atlas integration

1. Before editing, identify the displayed glyph IDs from the full in-game sequence and compare multiple known neighbors on both sides. Do not calculate a packed cell from a displayed ID by guesswork.
2. In the currently verified 339–358 sequence only, the packed cell index is `displayed ID - 69`. Gun Runners uses displayed IDs 347/348 (cells 278/279); Vinnie's following entries are IDs 349/350 (cells 280/281). Treat this mapping as local to this verified band; do not apply it to another range or after atlas reordering without re-verifying.
3. Back up both font atlases before edits, and retain versioned copies under `Sources/AtlasBackups`. Edit only the intended glyph interiors in both atlas layouts. Preserve the magenta cell-frame and cyan baseline marker pixels that tell Civ how to slice and align glyphs.
4. Do not insert, delete, reorder, shift, or repack cells to make room. Add or repair the art inside assigned cells; leave neighboring religion/corporation glyphs at their existing IDs. If a mistake affected cells, restore only those cell interiors from the matching backup—not the whole atlas.
5. Rebuild previews that show the glyphs at their actual IDs alongside the neighboring sequence. Check the normal and HQ variants in both atlas sizes, and inspect the smallest rendered version for loss of silhouette or colored edge bleed. Vinnie's glyph pass needed a side-bleed repair; inspect cell edges and adjacent pixels rather than judging only the isolated glyph crop.
6. Confirm the corporation-button XML entry remains associated with the same corporation. Glyph work should not require shifting XML records or changing a neighboring glyph's ID.

### Wannamingo glyph relocation record

- The existing vanilla-style mountain/M glyph pair was visually matched to IDs 609/610 in both atlases, then moved into the Wannamingo corporation's IDs 355/356. Do not infer the high source coordinates using the local `ID - 69` rule; that rule is verified only for the neighboring 339–358 destination band.
- The source interiors were `GameFont.tga` at (176,201) and (198,201), 21x20 each, and `GameFont_75.tga` at (136,158) and (153,158), 16x16 each. The destination interiors are `GameFont.tga` at (660,135) and (682,135), 21x20 each, and `GameFont_75.tga` at (510,107) and (527,107), 16x16 each. In each pair, the first glyph is normal and the second is the HQ/starred variant.
- The move changes only those source and destination cell interiors. The old 609/610 source interiors are now transparent; magenta cell borders, cyan baselines, neighboring glyph cells, TGA headers, and TGA footers are preserved. No XML record order, runtime/DLL assignment, or main FTTW-R file was changed.
- `Wannamingo_Glyph_Atlas_Move.py` performs the guarded byte-level TGA edit. Extracted source glyphs, `Wannamingo_GlyphMove_Atlas_QA_20261008.png`, and `Wannamingo_Codepoints_353_358_QA_20261008.png` (with the Hubologists/Wannamingo/Talon run) are beside this note. The pre-edit Test atlases are backed up as `AtlasBackups/Wannamingo_GlyphMove_Before_Integration_20261008_GameFont.tga` and `AtlasBackups/Wannamingo_GlyphMove_Before_Integration_20261008_GameFont_75.tga`.
- Static atlas validation confirms the normal/HQ source pixels match the destination pixels and no bytes outside the eight intended cell interiors changed. A full FTTW-R Test reload and in-game confirmation are still required.

### Verified atlas facts from Gun Runners and Vinnie

- The Gun Runners task record documents the successful ID/cell mapping, marker preservation, local-cell restoration, atlas checks, and user-confirmed in-game sequence.
- The corporation sequence shown in the reviewed UI includes Gun Runners at 347/348 and Vinnie's Ancient Wonders at 349/350, followed by Iguana Bob's Bites, Hubologists, Wannamingo, and Talon. Keep the sequence intact when working on future corporations.
- Iguana Bob's Bites is displayed at IDs 351/352 and uses cells 282/283 in both font atlases. This is verified within the same 339–358 band, where the local mapping remains displayed ID minus 69; it does not authorize changing or repacking any adjacent entry.
- Atlas backups are snapshots, not replacement versions. Compare before/after cell interiors and ensure unrelated icons and the atlas frame geometry are unchanged.

## Corporation button integration and QA

1. Save the intended corporation symbol/button as a standalone 64x64 DDS in `Assets/Art/Interface/Buttons/Corporations/`. Keep its PNG source and decoded preview in `Sources`.
2. Preserve the design's intended alpha. Check the DDS dimensions, compression/FourCC, alpha channel, and a decoded RGBA preview; transparent edges must remain transparent where intended, and opaque backgrounds must not become transparent. Inspect for halos, clipping, color bleed, and detail loss at actual size.
3. Set the matching `<Button>` in `Assets/XML/GameInfo/CIV4CorporationInfo.xml` to the exact DDS path. Trace any building, executive, unit, or other UI consumers separately and update only those that are meant to use this asset.
4. Parse the edited XML, verify the corporation `Type` has exactly the intended button path, and check every referenced file exists. Review the whole adjacent corporation list and its buttons to catch accidental entry or row shifts.
5. Reload FTTW-R Test and inspect the corporation button in the relevant in-game screen (for example the corporation advisor/Pedia and tech screen). Static XML/DDS checks are not runtime confirmation; note which checks were actually completed.

## Executive unit button with a new briefcase logo

1. Trace the corporation executive's unit `Type` in `Assets/XML/Units/CIV4UnitInfos.xml`. Record its default Early/Late tags, then find every matching `<StyleUnit>` entry in `Assets/XML/Civilizations/CIV4UnitArtStyleTypeInfos.xml` and record the Early/Middle/Late tags used there.
2. In `Assets/XML/Art/CIV4ArtDefines_Unit.xml`, resolve every art-definition tag to its `<Button>`, `<NIF>`, `<KFM>`, and `<SHADERNIF>`. The same unit can resolve to different art definitions by civilization style; changing only one faction override is incomplete.
3. Replace the badge in the executive **button image** with the approved corporation logo. Save a dedicated 64x64 DXT3 DDS under `Assets/Art/Interface/Buttons/Units/`, plus source/preview/decode-QA images in `Sources`.
4. Point every intended corporation-specific art-definition variant at that DDS. Also provide a corporation-specific default art definition and point the unit's default Early/Late tags at it when non-overridden styles would otherwise fall back to the shared generic CEO button. Clone only the generic model fields needed to preserve the model; do not change the shared generic CEO definition.
5. Parse the unit, style, and art-definition XML. Confirm each applicable art tag resolves, all intended art definitions use the new button path, the DDS exists and has the expected format/alpha, and the new fallback keeps the intended NIF/KFM/shader model references.
6. Fully reload the mod before checking the executive's button in-game. XML and file changes are not hot-loaded into an already-running session. If the request is for the logo on the 3D briefcase rather than the UI portrait, treat that as a separate texture/material task and verify other executives will not inherit the change.

### Iguana Bob's Bites implementation record

- The user reference is preserved as `IguanaBobsBites_Reference_Iguana_20261008.jpg`; the generated full logo is retained in `Concepts/IguanaBobsBites_Logo_Generated_20261008.png`.
- `IguanaBobsBites_Art_Renderer.py` produces the recolored button source, 64x64 DXT3 button, glyph sources, and previews. It keeps the button background transparent, uses olive `#65722B`, red `#E53935` for the middle B, and a cream keyline. The glyph uses the same olive and adds a small gold star only in the HQ cell.
- The first generated glyph-only silhouette had a soft green halo and collapsed into an S/loop shape when reduced to the GameFont size. Do not use that output directly. The final glyph was redrawn at the target size with splayed limbs and an open tail; inspect the 16x16 version on the dark game background, not only the large logo.
- The first atlas write composited the HQ glyph onto a transparent cell and rounded a few semi-transparent star-edge values. The final write rebuilt only these target cells from the saved pre-edit atlases, then pasted the glyph RGBA pixels directly; read-back now matches all four source glyph images exactly.
- ID 351 is the normal glyph and ID 352 its HQ/starred partner. Their only modified cells are 282 and 283: large atlas interiors at (572,135) and (594,135), each 21x20; small atlas cells at (442,107) and (459,107), each 16x16. The large 16x20 source is centered horizontally in its 21-pixel cell.
- The two pre-edit atlases are saved under `AtlasBackups/IguanaBobsBites_Before_Integration_20261008_*`. Pixel comparison confirmed no changes outside those four cell interiors. `IguanaBobsBites_Codepoints_347_354_QA.png` shows the updated glyphs alongside Gun Runners, Vinnie's, and the next corporation entries.
- `CIV4CorporationInfo.xml` now points only the Iguana Bob's Bites record at `Art/Interface/Buttons/Corporations/IguanaBobsBites.dds`. Static checks cover the XML reference, 64x64 DDS decode, DXT3 format, and alpha. A fresh FTTW-R Test reload and in-game inspection remain the runtime confirmation step.

### Hubologists implementation record

- The user-supplied rocket silhouette is retained as `Hubologists_Reference_Rocket_20261008.jpg`; the generated wheel-and-rocket button concept is retained under `Concepts/Hubologists_Logo_Generated_20261008.png`.
- `Hubologists_Art_Renderer.py` builds a 64x64 DXT3 button with a charcoal rocket laid diagonally over a gold spoked wheel, plus simple gold rocket glyphs. The headquarters glyph adds a small gold star. The 64x64 DDS decode and transparent alpha were inspected on the game's dark background.
- The normal and HQ glyphs are displayed at IDs 353 and 354, in packed cells 284 and 285. Only those cells were edited: large atlas interiors at (616,135) and (638,135), each 21x20 with the 16x20 glyph centered horizontally; small atlas cells at (476,107) and (493,107), each 16x16. Exact RGBA read-back and pixel comparison confirm the write touched no pixels outside those four cell interiors.
- Pre-edit font snapshots are `AtlasBackups/Hubologists_Before_Integration_20261008_GameFont.tga` and `AtlasBackups/Hubologists_Before_Integration_20261008_GameFont_75.tga`. `Hubologists_Codepoints_347_356_QA.png` checks both atlas sizes against neighboring corporations.
- The `CORPORATION_HUBOLOGISTS` `<Button>` alone now points to `Art/Interface/Buttons/Corporations/Hubologists.dds`; the XML record order and neighboring glyph IDs are unchanged. Static XML/DDS/atlas checks pass. A full FTTW-R Test reload and in-game confirmation remain pending.
- The corporation building's separate icon consumer is `ART_DEF_BUILDING_HUBOLOGISTS` in `CIV4ArtDefines_Building.xml`; its `<Button>` now also points to `Art/Interface/Buttons/Corporations/Hubologists.dds`. The HQ's NIF/model fields are unchanged.
- The executive UI button is `Art/Interface/Buttons/Units/HubologistsExecutive.dds`. `UNIT_EXECUTIVE_HUBOLOGISTS` now uses the dedicated default art fallback `ART_DEF_UNIT_HUBOLOGISTS_CEO_4`, and the Ghoul and Super Mutant `_CEO_4` style definitions use the same button. Their NIF/KFM/shader/model fields and shared `ART_DEF_UNIT_CEO_4` remain unchanged. The high-resolution edit, 64x64 preview, and decoded DDS QA image are retained with the sources; the badge was checked at actual button scale. Static binding and DXT3 checks pass; a fresh game reload is still required for runtime confirmation.

### Vinnie implementation record

`UNIT_EXECUTIVE_VINNIE_S_ANCIENT_WONDERS` uses `ART_DEF_UNIT_VINNIE_CEO_2` as its default art fallback. Its Ghoul and Super Mutant overrides use `ART_DEF_UNIT_GHOULS_CEO_2` and `ART_DEF_UNIT_SUPER_MUTANTS_CEO_2`. All three definitions use `VinnieAncientWondersExecutive.dds`; the Vinnie fallback preserves the generic CEO 2 NIF, KFM, and shader references, while shared `ART_DEF_UNIT_CEO_2` remains unchanged. The unit-button XML and DDS checks pass in Test; in-game confirmation requires a fresh reload.

### Talon Company Mercenaries implementation record

- The supplied logo is retained as `TalonCompany_Reference_Logo_20261008.png`; the selected generated skull-and-raptor-talon concept is `Concepts/TalonCompanyMercenaries_Logo_Generated_20261008_v3.png`. The rendered source is flattened to the requested ivory, light-brown, and dark-brown palette in `TalonCompanyMercenaries_Logo_3Tone_Source.png`.
- `TalonCompany_Art_Renderer.py` produces the 64x64 DXT3 corporation button `TalonCompanyMercenaries.dds`, its decode/game-background QA images, the executive portrait button `TalonCompanyMercenariesExecutive.dds`, and the normal/HQ glyph source pair. The executive artwork replaces only the briefcase medallion; its portrait and model art remain otherwise unchanged.
- Corporation ID 357 is the normal glyph and ID 358 its HQ/starred variant. In the verified 339-358 band these are cells 288/289. Only the cell interiors were written: `GameFont.tga` at (704,135) and (726,135), 21x20 each with the 16x20 source centered at x+2; `GameFont_75.tga` at (544,107) and (561,107), 16x16 each. The saved pre-integration atlases are `AtlasBackups/TalonCompany_Before_Integration_20261008_GameFont.tga` and `AtlasBackups/TalonCompany_Before_Integration_20261008_GameFont_75.tga`. The 353-358 QA strip confirms the preceding Hubologists and Wannamingo glyphs stay in place; pixel comparison confirms no bytes outside the two Talon cells in each atlas changed.
- `CORPORATION_TALON_COMPANY_MERCENARIES` and `ART_DEF_BUILDING_TALON_COMPANY_MERCENARIES` both use `Art/Interface/Buttons/Corporations/TalonCompanyMercenaries.dds`. `UNIT_EXECUTIVE_TALON_COMPANY_MERCENARIES` uses the dedicated default `ART_DEF_UNIT_TALON_COMPANY_CEO_6`; the existing Ghoul and Super Mutant CEO-6 style art definitions use the same executive-button DDS. The generic shared `ART_DEF_UNIT_CEO_6` button and all NIF/KFM/shader/model fields are preserved.
- XML reference checks, 64x64 DXT3 header/decode/alpha checks, and exact atlas read-back passed in Test. The transparent source carried hidden cyan RGB in fully transparent pixels; the renderer now resizes in premultiplied-alpha mode and clears hidden edge RGB before DXT3 encoding. In-game confirmation still requires a fresh FTTW-R Test reload. No changes were made to main FTTW-R.

### New Classic Nuka Cola Company implementation record

- The user-supplied wordmark and glyph-sequence screenshot are retained as NukaCola_Reference_Wordmark_20261008.webp and NukaCola_Codepoint_Sequence_Reference_20261008.png. NukaCola_Art_Renderer.py preserves the supplied white script on its red field for the corporation logo and derives a simplified capital N from that lettering for the glyph and executive briefcase badge.
- The corporation and building button consumers both use the standalone 64x64 DXT3 Art/Interface/Buttons/Corporations/NewClassicNukaCola.dds. The executive portrait uses Art/Interface/Buttons/Units/NewClassicNukaColaExecutive.dds, with the white N on a red circular briefcase badge; this changes the UI portrait only, not the 3D case texture.
- IDs 359/360 were matched against the old bottle glyphs in the pre-edit atlas strip and the user-supplied adjacent-ID screenshot before writing. ID 359 is normal and 360 is HQ/starred. The only edited interiors are GameFont.tga at (748,135) and (770,135), 21x20 each with the 16x20 glyph centered at x+2, and GameFont_75.tga at (578,107) and (595,107), 16x16 each. The neighboring Talon IDs 357/358 and SE Mutant Hunters IDs 361/362 remain in place; byte comparison found no changes outside the four target cells.
- Pre-edit snapshots are AtlasBackups/NukaCola_Before_Integration_20261008_GameFont.tga and AtlasBackups/NukaCola_Before_Integration_20261008_GameFont_75.tga; NukaCola_Codepoints_357_362_QA_20261008.png shows the adjacent run after integration. Both button DDS files decode as 64x64 DXT3 with the intended opaque artwork.
- UNIT_EXECUTIVE_NEW_CLASSIC_NUKA_COLA_COMPANY uses dedicated fallback art ART_DEF_UNIT_NUKA_COLA_CEO_7, cloned from the shared CEO 7 model definition so only the button is corporation-specific. Existing Ghoul and Super Mutant CEO-7 style definitions use the same Nuka Cola button. The shared ART_DEF_UNIT_CEO_7 button and all NIF/KFM/shader/model references remain unchanged. Static XML/DDS and atlas checks pass; a fresh FTTW-R Test reload and in-game confirmation remain pending. No changes were made to main FTTW-R.

## Regression traps to avoid

- Guessing a glyph's packed cell from its displayed ID; the result can land in unrelated symbols and make existing Legion/religion/corporation glyphs appear shifted.
- Moving/repacking the atlas or changing XML ordering to compensate for an atlas-addressing mistake.
- Pasting over frame/baseline markers or across a cell boundary; this causes misalignment, glyph corruption, or bleed.
- Compositing a pre-antialiased glyph into a cleared atlas cell can round edge alpha values. Use an exact RGBA paste for the final cell interior and compare the read-back against the source PNG.
- Reviewing only an isolated large glyph. Always check the smallest glyph, both normal/HQ forms, both atlases, and neighboring cells.
- Updating only civilization-style overrides for an executive and leaving its default unit art tag on the generic CEO definition.
- Changing the shared generic CEO art definition or a different corporation's button to fix one corporation.
- Treating the corporation symbol, executive portrait, and 3D case texture as the same asset.
- Trusting the source image's alpha/compression or the game to refresh already-loaded XML/button art; decode-check the DDS and perform a full mod reload.
- Clear hidden RGB beneath transparent pixels before DXT3 compression and resize with premultiplied alpha; otherwise cyan stored under alpha 0 can become visible at opaque pixels in the encoded 4x4 block. Inspect the decoded DDS on the game's dark background.
- Inspect a glyph at its actual 16x16 size before atlas integration. The initial three-loop Talon sketch read as loops; the final single hooked claw silhouette is simpler and more legible.
- Promoting any of the Test changes to main FTTW-R without the user's separate authorization.
