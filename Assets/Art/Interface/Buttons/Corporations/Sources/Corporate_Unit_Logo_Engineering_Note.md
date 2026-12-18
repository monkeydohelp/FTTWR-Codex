# Corporate Executive Button and Logo Replacement

## Scope and result

This work was completed in **FTTW-R Test only**. Promotion to the main FTTW-R mod remains a separate, permission-gated action.

For the reusable corporation glyph/button/executive-logo workflow and regression checklist, see [Corporation Art Engineering Note](Corporation_Art_Engineering_Note.md).

The Vinnie executive's **unit button** now uses a button image showing the executive and briefcase with the Vinnie brass-and-violet medallion in place of the red corporate badge. The in-world executive model and its NIF textures were not changed.

## How the corporate executive button is selected

Treat the unit button and the 3D unit model as separate assets:

- `CIV4UnitInfos.xml` supplies default Early/Late art-definition tags for a unit. These are the fallback when the player's unit art style has no matching `<StyleUnit>` entry.
- `CIV4UnitArtStyleTypeInfos.xml` can override those defaults with faction-specific art definitions.
- `CIV4ArtDefines_Unit.xml` supplies the button through `<Button>` and the world model through `<NIF>` / `<SHADERNIF>`.
- Changing `<Button>` changes the UI button only. It does not change the logo rendered on the briefcase of the 3D unit.

For `UNIT_EXECUTIVE_VINNIE_S_ANCIENT_WONDERS`, the Test mod uses a Vinnie-specific fallback `ART_DEF_UNIT_VINNIE_CEO_2`. It keeps the generic CEO 2 NIF, KFM, and shader references but uses the Vinnie button. The Test mod also has two faction-style overrides:

- `ART_DEF_UNIT_GHOULS_CEO_2`
- `ART_DEF_UNIT_SUPER_MUTANTS_CEO_2`

All three definitions use the same Vinnie executive button. The default fallback is necessary for civilizations without one of those two style overrides; otherwise the unit silently uses the shared generic `ART_DEF_UNIT_CEO_2` button. Keep that shared generic definition unchanged so other corporations retain their own buttons.

## Procedure used

1. Trace the exact executive unit's default Early/Late tags in `Assets/XML/Units/CIV4UnitInfos.xml` and every matching `StyleUnit` block in `Assets/XML/Civilizations/CIV4UnitArtStyleTypeInfos.xml`; record all early, middle, and late art tags.
2. Give the Vinnie unit a dedicated fallback art definition cloned from the generic CEO 2 model settings, with only its `<Type>` and `<Button>` made Vinnie-specific. Point the unit's default Early/Late tags to it; do not change the shared generic CEO 2 definition.
3. Inspect each faction override in `Assets/XML/Art/CIV4ArtDefines_Unit.xml`. Change only the intended `<Button>` elements; preserve their NIF and shader references.
4. Use the supplied executive-button image as the edit target and the approved Vinnie medallion as the logo reference. Since the supplied button was only 66x61 pixels, inspect the generated result at actual 64x64 button scale rather than trusting the high-resolution preview alone.
5. Keep a high-resolution source and 64x64 preview under `Assets/Art/Interface/Buttons/Corporations/Sources/`. Create a new unit-button file instead of overwriting the corporation's existing button.
6. Save the game button as a 64x64 DXT3 DDS and set the `<Button>` paths of the fallback and every Vinnie-specific faction override to that file.
7. Parse the unit, style, and art-definition XML files; confirm the default tag and each override resolve to the intended art definitions and existing DDS; verify DDS dimensions/FourCC/alpha and inspect its decoded preview. Then confirm the executive button in FTTW-R Test in-game after reloading the mod.

## Files for this update

- Game button: `Assets/Art/Interface/Buttons/Units/VinnieAncientWondersExecutive.dds`
- High-resolution image source: `Assets/Art/Interface/Buttons/Corporations/Sources/VinnieAncientWonders_Executive_Button_Source_1305x1206.png`
- 64x64 preview: `Assets/Art/Interface/Buttons/Corporations/Sources/VinnieAncientWonders_Executive_Button_Preview_64.png`
- DDS decode QA image: `Assets/Art/Interface/Buttons/Corporations/Sources/VinnieAncientWonders_Executive_Button_DDS_DecodeQA.png`
- XML bindings: `Assets/XML/Art/CIV4ArtDefines_Unit.xml`, for `ART_DEF_UNIT_GHOULS_CEO_2` and `ART_DEF_UNIT_SUPER_MUTANTS_CEO_2`
- Unit fallback binding: `Assets/XML/Units/CIV4UnitInfos.xml`, using `ART_DEF_UNIT_VINNIE_CEO_2`

The DXT3 output was checked as 64x64 RGBA with opaque alpha, FourCC `DXT3`, and a 4224-byte file size. The initial change updated the two faction overrides but missed the unit's generic fallback. The in-game screenshot still showed the old button, and inspection found that the unit's default tags still referenced shared `ART_DEF_UNIT_CEO_2`; the screenshot's exact art-style/cache resolution was not independently established. Test now points the Vinnie unit's default tags to `ART_DEF_UNIT_VINNIE_CEO_2`, whose NIF/KFM/shader settings are preserved from the generic model while its UI button is Vinnie-specific. XML checks pass; in-game confirmation after reloading this updated Test mod is still pending.

## Built-in ImageGen prompt used

> Use case: precise-object-edit. Asset type: Civilization IV executive unit button. Input images: Image 1 is the exact executive-button edit target; Image 2 is a close-up showing the existing red briefcase badge that must be replaced; Image 3 is the exact Vinnie Ancient Wonders corporate medallion to place on the briefcase. Replace only the small red corporate badge on the briefcase in Image 1 with a tiny, cleanly readable adaptation of Image 3: a brass/gold circular badge with a vivid purple central jewel, simplified to survive the very small scale. Keep the badge in precisely the existing badge location and at approximately the same footprint, integrated naturally with the briefcase surface. Preserve the original executive's face, hair, pose, blue suit, briefcase shape, all lighting, dark background, border/frame, crop, and overall composition exactly. No other edits, no extra marks or lettering, no enlargement of the briefcase, no changes to the person, and no red corporate symbol remaining on the case. Return one finished button image.

The built-in ImageGen edit re-rendered some fine details from the small screenshot rather than preserving every source pixel. For future strict pixel-preserving swaps, locate the actual high-resolution button source or use a precisely bounded edit; review the final icon at 64x64 before integration.

## Hubologists executive and building button update

`UNIT_EXECUTIVE_HUBOLOGISTS` now has a dedicated default art fallback, `ART_DEF_UNIT_HUBOLOGISTS_CEO_4`, cloned from the generic CEO 4 model settings. Its button points to `Art/Interface/Buttons/Units/HubologistsExecutive.dds`; the Ghoul and Super Mutant overrides (`ART_DEF_UNIT_GHOULS_CEO_4` and `ART_DEF_UNIT_SUPER_MUTANTS_CEO_4`) point to the same DDS. Only the UI button fields changed in those faction variants. Their Ghoul/Super Mutant NIFs, shared KFM, empty shader fields, and the shared generic `ART_DEF_UNIT_CEO_4` remain untouched.

The executive button keeps the existing portrait and briefcase and replaces only the briefcase badge with a larger gold spoked wheel carrying a high-contrast charcoal rocket. The approved source and final generated edit are `Hubologists_Button_Source_512.png` and `Hubologists_Executive_Badge_ImageGen_Edit_20261008_v3.png`. `Hubologists_Art_Renderer.py` aligns the generated image by at most one pixel, applies it through a bounded antialiased ellipse over the badge, creates a 64x64 preview and DXT3 DDS, and writes a decoded-DDS QA image. The composite changes only the badge region; it does not alter the 3D case texture.

For the HQ/building UI icon, `ART_DEF_BUILDING_HUBOLOGISTS` in `Assets/XML/Art/CIV4ArtDefines_Building.xml` now points to the existing `Art/Interface/Buttons/Corporations/Hubologists.dds`. The building NIF and scale fields are unchanged. This is distinct from `CIV4CorporationInfo.xml`, which supplies the corporation's own button.

Static checks confirm the unit default resolves to the dedicated fallback, both faction overrides resolve to their Hubologists-specific definitions, each intended art definition uses `HubologistsExecutive.dds`, and the building art definition uses `Hubologists.dds`. The DDS is 64x64 DXT3. A full FTTW-R Test reload and in-game inspection remain necessary to confirm the updated buttons are visible in the active session.

### Built-in ImageGen prompt used for the final Hubologists badge edit

> Use case: precise-object-edit. Asset type: Civilization IV 64x64 corporate executive unit button. Image 1 is the current executive source; Image 2 is the approved Hubologists rocket-and-wheel logo. Only revise the circular briefcase badge. At the final 64x64 reduction, the rocket must remain unmistakably visible rather than blending into the dark case or wheel spokes. Preserve the gold spoked wheel, but make the rocket a simple bold charcoal silhouette with a very thick continuous warm-ivory outline (visibly heavy, not a hairline), a large round ivory porthole, broad separated side fins, and a broad flame. Let the rocket fill most of the wheel's inner diameter and angle lower-left to upper-right. Keep the larger badge fully within the briefcase's left panel. Preserve every other part of the executive, pose, face, suit, tie, case, panel edges, lighting, frame, crop, and background. Do not add text or alter anything outside the badge.

## 3D briefcase-logo work is separate

If the request is to change the logo on the executive as seen on the map or in a 3D preview, first trace the actual textures used by the relevant `<NIF>` and `<SHADERNIF>` in each faction variant. Do not assume the UI button controls that mark, and do not replace a potentially shared CEO case texture without checking its material usage and other corporate units. A corporation-specific texture/material (and, if needed, NIF variant) should be isolated and assigned only to the target corporation before testing.

## Failure modes to avoid

- Updating only the Ghoul or Super Mutant art definition; the other faction style would keep the old button.
- Updating only faction-style overrides and missing the default unit art tag; other civilizations then fall back to the old shared CEO button. Add a Vinnie-specific fallback and leave the shared generic art definition unchanged.
- Changing generic CEO art or another corporation's definition instead of both Vinnie-specific variants.
- Overwriting `VinniesAncientWonders.dds`, which is the corporation logo/button, with the executive composition.
- Assuming a `<Button>` change also changes the 3D model's case logo; it does not.
- Editing a shared model texture before tracing the NIF material links; this can unintentionally change several corporate executives.
- Treating a model-generated edit as pixel-exact. The supplied button was tiny, so check the actual-size result for badge placement, portrait, frame, contrast, and edge quality.
- Copying any of these Test assets into main FTTW-R without the user's separate authorization.
