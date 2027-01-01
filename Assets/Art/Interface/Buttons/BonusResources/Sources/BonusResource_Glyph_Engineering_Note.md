# GameFont Character Glyph Remapping Engineering Note

## Scope and status

This note records the safe workflow for mapping existing character glyphs into the FTTW-R Test font atlases without disturbing the bonus-resource UI. It is separate from generating bonus-resource artwork: this task reuses glyphs already present in the font sheets.

The reviewed target/source pairs are below. User in-game screenshots confirmed CP457–475 and confirmed bonus alignment after restoring the pre-CP476 checkpoint. CP476 is patched in the large atlas from the matching small-atlas source; the user has now confirmed the correction succeeded in game.

| Target ID | Glyph | Source ID | Large target cell | Source atlas/cell | Runtime status |
|---:|---|---:|---:|---|---|
| 457 | Religion | 882 | 390 | Large 915 | Confirmed |
| 458 | Star | 883 | 391 | Large 916 | Confirmed |
| 459 | Silver Star | 884 | 392 | Large 917 | Confirmed |
| 460 | Trade | 885 | 393 | Large 918 | Confirmed |
| 461 | Defence | 886 | 394 | Large 919 | Confirmed |
| 463 | Bad Gold | 888 | 396 | Large 921 | Confirmed |
| 465 | Eaten Food | 890 | 398 | Large 923 | Confirmed |
| 466 | Golden Age | 891 | 399 | Large 924 | Confirmed |
| 467 | Angry Pop | 892 | 400 | Large 925 | Confirmed |
| 468 | Open Borders | 893 | 401 | Large 926 | Confirmed |
| 469 | Defensive Pact | 894 | 402 | Large 927 | Confirmed |
| 470 | Map | 895 | 403 | Large 928 | Confirmed |
| 471 | Occupation | 896 | 404 | Large 929 | Confirmed |
| 472 | Power | 897 | 405 | Large 930 | Confirmed |
| 475 | Airport | 900 | 408 | Large 933 | Confirmed |
| 476 | Worst Attitude | 901 | 409 | GameFont_75.tga 932 | Confirmed in game |

IDs 462, 464, 473, and 474 were not part of the request and remain untouched. Bonus glyphs CP500–534 were checked unchanged in the atlas after each patch group, and the user confirmed their runtime alignment through the CP475 update.

## Mistakes to avoid

- **Do not equate a displayed glyph ID with a scanner-cell ordinal.** `scan_font_cells()` returns visible framed cells; gaps, extra cells, and separate atlas layouts make a global `ID - offset` assumption unsafe. The mappings in the table are empirical for this specific range only.
- **Do not trust one generic offset across CP887-999.** In this atlas, the helper resolves CP887 to blank cells 820/818, while visual tracing places it at 920/918; CP987 is at 1020/1018. For the Bad Food correction, CP890's verified source is cell 923/921 and CP990's destination is cell 1023/1021. Trace each ID and atlas independently; do not extrapolate a neighboring range's offset.
- **Do not reuse an offset across ranges or files.** The mapped large source cells 882–900 happen to be scanner cells `source ID + 33`; CP901 is an exception because its large cell 934 is blank, while its small red-face glyph is cell 932. For CP476's destination, cell 409 is bracketed by the confirmed CP475 large cell 408 and CP500 bonus cell 433. These are verified anchors, not universal GameFont rules.
- **Do not bulk-edit both atlases from one inferred mapping.** The small and large sheets have different cell dimensions and mappings. Change only the atlas and cells required; here the incremental correction changed only `GameFont.tga`.
- **Do not treat unchanged bonus-cell bytes as sufficient runtime proof.** An earlier bulk attempt was reported to shift bonus glyphs even though a static comparison found CP500–534 interiors unchanged. Engine display, atlas selection, and runtime reload still need an in-game check.
- **Do not move, insert, delete, or repack cells.** Replace pixels only inside the target cell interior. Preserve the magenta frame, cyan baseline markers, TGA header/footer, neighboring glyphs, and unused IDs.
- **Do not skip in-game canaries.** A complete batch can hide the offending mapping. Validate a single target or small group, reload the intended mod, check the changed ID and the bonus rows, and only then continue. User screenshots are the runtime acceptance evidence.
- **CP476 source mistake and runtime canary.** The previous attempt used large cell 934 as the source; that cell is blank, so it cleared the large CP476 target. A byte comparison against the confirmed checkpoint found only cell 409 changed and the frame sequence unchanged, while the user reported that bonus resources shifted in game. The runtime report is not explained by that static diff, so continue to use an in-game canary. The corrected source is small cell 932, which exactly matches the existing small CP476 cell 407; its 16x16 pixels are centered without scaling in the 21x20 large target cell 409.
- **Do not overwrite the last known-good snapshot.** Keep timestamped pre-edit copies and hashes. If a new change regresses alignment, restore from the most recent user-confirmed checkpoint, not from a guessed or unrelated baseline.

## Repeatable procedure

1. Confirm the exact mod lane is `FTTW-R Test`; do not promote these changes to main FTTW-R without separate authorization. Record hashes of both font files and make a new, verified backup before editing.
2. Build an explicit target-ID/source-ID manifest from the user's request. Inspect the source glyph in both font atlases and check the neighboring in-game IDs. Do not derive the source cell from a destination formula. If a source variant is absent at the required size, record that and derive the target from a verified alternate-size source only when its match is exact.
3. Start with a one-cell canary. For each patch, verify the target and source cell boxes and dimensions, copy the source cell interior exactly, and preserve all frame and baseline pixels.
4. Read the written TGA back. Verify the framed-cell sequence is unchanged, the changed-cell list is exactly the intended target, and all non-target cells—including CP500–534—match the pre-edit image.
5. Reload FTTW-R Test and inspect the glyph in the actual screen. Confirm its symbol, neighboring IDs, and the bonus-resource rows. Static image or hash checks are not a substitute for this runtime check.
6. After acceptance, record the mapping, backup name/hash, final hash, and which checks were static versus user-confirmed. Keep unverified IDs explicitly marked pending.

## Current checkpoint and evidence boundary

- The last user-confirmed checkpoint before CP476 was `Assets/Res/Fonts/AtlasBackups/GameFont_Before_CP476_Canary_20261009_020856.tga` (SHA-256 `5c70de45d18c62ab95d88fcf81ebcd6e50fa1a7ac7a827ee5cfd5e858f215c1b`). The new pre-edit backup is `Assets/Res/Fonts/AtlasBackups/GameFont_Before_CP476_SourceTrace_20261009_023237.tga` and matches that checkpoint exactly.
- The previous blank-source attempt had SHA-256 `d64f2f8fdd71cb16cf1a6037ab20fd8b1339bffb93b878854b493ea57c49eb5e`; static comparison against the confirmed checkpoint found only the CP476 target cell changed. The user reported a bonus-resource shift during that runtime, so the new one-cell patch still needs an in-game canary.
- Current `GameFont.tga` SHA-256 is `4e741d0e02468dcc480bf1770020eb55db74f79b955035eb10d865742c9f63df`. Read-back confirms only large cell 409 changed; the frame sequence and all CP500–534 large cells are unchanged.
- The current small atlas hash is `bb02c0a324ce343975c0dd1cd528822a6e73341be8775adaebece594dc1cb1de`; it was not modified during the incremental large-font pass.
- `Assets/Art/Interface/Buttons/BonusResources/Sources/CP476_Worst_Attitude_Integration.py` records the guarded mapping. It dry-runs by default; `--apply` requires the exact confirmed pre-edit atlas hashes and verifies the bonus cells and frame sequence before writing.
- The user confirmed the CP476 correction succeeded in game. The bonus resources remained aligned after this one-cell correction.

## CP975-981 remap from CP875-881 (runtime confirmed)

The user requested that the glyphs at CP975-981 be replaced by the corresponding glyphs from CP875-881. Both `GameFont.tga` and `GameFont_75.tga` were updated. The source cells were traced and checked separately for each atlas; no character-cell insertion, deletion, movement, or repacking was performed.

| Source ID | Target ID | Large atlas source → target cell | Small atlas source → target cell |
|---:|---:|---:|---:|
| 875 | 975 | 908 → 1008 | 906 → 1006 |
| 876 | 976 | 909 → 1009 | 907 → 1007 |
| 877 | 977 | 910 → 1010 | 908 → 1008 |
| 878 | 978 | 911 → 1011 | 909 → 1009 |
| 879 | 979 | 912 → 1012 | 910 → 1010 |
| 880 | 980 | 913 → 1013 | 911 → 1011 |
| 881 | 981 | 914 → 1014 | 912 → 1012 |

The operation replaces only the seven target-cell interiors in each atlas. Source glyph pixels are copied without scaling; narrower glyphs are centered in the target interior. The TGA framing, cell sequence, header/footer, source cells, neighboring cells, and bonus-resource CP500-534 were preserved.

- Verified pre-edit backups: `Assets/Res/Fonts/AtlasBackups/GameFont_Before_875_981_Remap_20261009_024317_GameFont.tga` (SHA-256 `4e741d0e02468dcc480bf1770020eb55db74f79b955035eb10d865742c9f63df`) and `Assets/Res/Fonts/AtlasBackups/GameFont_Before_875_981_Remap_20261009_024317_GameFont_75.tga` (SHA-256 `bb02c0a324ce343975c0dd1cd528822a6e73341be8775adaebece594dc1cb1de`).
- Current atlas hashes: `GameFont.tga` `67557aac9c1d58642112e3312f2954fa1905806b5c6db26ad92d28c5a6bb6086`; `GameFont_75.tga` `7d6e32c7fcf9e4ce8d9c10d195b98243e52e3546fbfd227817de426370071c61`.
- Independent read-back validation confirmed each CP975-981 target interior equals its source glyph copied from the backup, the framed-cell sequences and TGA header/footer are unchanged, pixel differences are contained in the fourteen target interiors, and bonus cells CP500-534 are identical to the backups in both atlases.
- Runtime status: the user confirmed success in FTTW-R Test. CP975-981 display correctly, and the bonus-resource rows remain aligned.

## CP987, CP998, CP999 and Bad Food remaps (runtime check pending)

The three mappings CP887 → CP987, CP898 → CP998, and CP899 → CP999 were confirmed correct and remain in place. The Bad Food instruction was clarified as CP890 → CP990. The first pass reversed that direction, overwriting CP890's correct source glyph with the wrong icon. CP890 was restored from the verified pre-edit checkpoint, then its glyph was copied into CP990 using the traced cells below.

| Source ID | Target ID | Large atlas source → target cell | Small atlas source → target cell |
|---:|---:|---:|---:|
| 887 | 987 | 920 → 1020 | 918 → 1018 |
| 890 | 990 | 923 → 1023 | 921 → 1021 |
| 898 | 998 | 931 → 1031 | 929 → 1029 |
| 899 | 999 | 932 → 1032 | 930 → 1030 |

The three confirmed glyphs were kept. The wrong-direction intermediate files are preserved in `GameFont_Before_CP990_BadFood_Restore_20261009_032636_*`; the recovered CP890 source state was backed up before the corrected copy in `GameFont_Before_CP890_to_CP990_BadFood_20261009_033755_*`. The original pre-edit checkpoints remain `Assets/Res/Fonts/AtlasBackups/GameFont_Before_887_990_898_899_Remap_20261009_031604_GameFont.tga` (SHA-256 `67557aac9c1d58642112e3312f2954fa1905806b5c6db26ad92d28c5a6bb6086`) and `Assets/Res/Fonts/AtlasBackups/GameFont_Before_887_990_898_899_Remap_20261009_031604_GameFont_75.tga` (SHA-256 `7d6e32c7fcf9e4ce8d9c10d195b98243e52e3546fbfd227817de426370071c61`).

The reversed first-pass script `GameFont_Glyph_887_990_898_899_Remap.py` is marked superseded and refuses execution. `GameFont_CP990_BadFood_Restore.py` records recovery of CP890; `GameFont_CP890_to_CP990_BadFood.py` records the corrected guarded copy.

- Current atlas hashes: `GameFont.tga` `029e5c4c7e39f826c13928c3412d38584e4117619a9b031ba7c84fcb19d3e553`; `GameFont_75.tga` `b32ac86f3c8063cb05fd380110d6138b2c337e09bf3e5d0190a2b9db56ff6fe9`.
- Independent read-back validation confirmed CP990 exactly matches the restored CP890 source, only CP990's target cell changed during this correction, and bonus CP500-534 plus the TGA framing/header/footer remain unchanged. The three previously accepted glyphs were untouched by the correction.
- Runtime status: the user confirmed CP990 now displays CP890's correct Bad Food symbol in FTTW-R Test. Bonus CP500-534 were statically verified unchanged by this cell-only edit; their runtime alignment was not explicitly re-confirmed after this final change.

## Full 49-resource high-quality GameFont sync

- Active bonus FontButtonIndex values are unique across 0-48, mapping one-to-one to CP500-548.
- Faith uses CP510 and Fusion Cells uses CP524; all other active resources use their own unique glyph slots.
- Both GameFont atlases were rebuilt from the matching 64px resource button previews.
- Static checks confirm the TGA header/footer and framed-cell sequence are unchanged, and pixel differences are confined to the 49 target cell interiors in each atlas.
- Pre-edit XML and atlas copies are preserved in \_CodexBackups/BonusResourceGameFont-HQ-20261231-131713\.
- Runtime status: pending the user's in-game review.