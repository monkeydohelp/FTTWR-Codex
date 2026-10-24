# Gun Runners Corporation Art Integration

## Scope and result

This work was completed in **FTTW-R Test only**. Promotion to the main FTTW-R mod is a separate, permission-gated action and is not part of this change.

The approved design uses a cyan running-person silhouette as the recognizable glyph, with normal and HQ/starred variants. The corporation button is a yellow-ringed badge combining the runner and a separate pistol; the pistol is oriented away from the runner so it does not read as aimed at him. The approved 64x64 DXT3 button is `Assets/Art/Interface/Buttons/Corporations/GunRunners.dds`.

For the reusable corporation glyph/button/executive-logo workflow and regression checklist, see [Corporation Art Engineering Note](Corporation_Art_Engineering_Note.md).

Glyph source images and previews are kept beside this note. The game atlases updated for the glyphs are `Assets/Res/Fonts/GameFont.tga` and `Assets/Res/Fonts/GameFont_75.tga`.

## Integration procedure

1. Preserve the approved artwork and existing atlas state. Keep the large/small normal and HQ glyph source images, button source, and previews in the corporation `Sources` folder; retain the atlas backups in `Sources/AtlasBackups`.
2. Establish the target glyph slots from the full adjacent in-game sequence, not from a guessed numeric offset. The visible sequence around this corporation is Reno, Legion, New Vegas, Corp 4, Gun Runners, Vinnie, Iguana, Hubologists, Wannamingo, then Talon/next corporation.
3. For the verified 339–358 band only, the packed glyph-cell index is `displayed ID - 69`. Therefore Gun Runners IDs 347 and 348 map to cells 278 and 279, respectively, in both atlas layouts. ID 347 is the normal runner; ID 348 is the HQ/starred runner. Do not assume this offset applies outside this verified band or after any atlas reordering.
4. Write only the glyph artwork inside those two cell interiors in each atlas. Preserve the atlas cell-frame and baseline marker pixels (magenta frame markers and cyan baseline markers); do not move, redraw, or repack the markers.
5. If an earlier attempt touched the wrong cells, restore only those specific cells from the matching pre-edit atlas backup. In this repair, erroneous cells 288/289 and scratch cells 350/351 were restored; the intended glyphs were placed in 278/279. Avoid replacing an entire atlas with an old backup, which could discard other valid atlas edits.
6. Keep the corporation button hookup and related corporation/building/executive button references aligned with the existing `CORPORATION_GUN_RUNNERS` XML entries. The glyph repair does not require shifting or reordering XML entries or neighboring font symbols.
7. Rebuild a codepoint/neighbor preview and check both normal and HQ variants against the whole known sequence. Then verify the glyphs in-game at IDs 347–348 and confirm neighboring icons still appear in their original positions.

## Validation recorded

- Large and small atlas cell counts remained 1324 and 1326, respectively.
- The final atlas comparison against the pre-edit backups showed only intended cells 278/279 changed for this pass; cells 288/289 and 350/351 were restored. Cell-frame geometry was preserved.
- The main FTTW-R atlas files were left unchanged; all edits stayed in FTTW-R Test.
- The user confirmed the in-game result. Their screenshot shows the runner glyphs at 347–348 and the neighboring corporation/religion icons in the correct sequence. This is human visual runtime confirmation, not an automated game test.

## Failure modes to avoid

- **Do not equate a displayed/font-symbol ID with the packed atlas cell ordinal.** Blind guesses such as `ID + 3` or a misread offset such as `ID - 59` put the runner in unrelated slots.
- **Do not insert, delete, sort, or shift glyph cells to make room.** This atlas is densely packed; repacking or nudging nearby entries changes unrelated glyphs and makes the display look as if rows were shuffled.
- **Do not infer the mapping from one icon or a cropped preview.** Match several known neighbors on both sides of the target before editing, then validate the same run in-game.
- **Do not overwrite marker pixels or paste across a cell boundary.** The invisible frame/baseline markers define how the game slices the atlas; moving them can corrupt glyph placement even when the artwork itself looks right.
- **Do not compensate for a slot-mapping mistake by changing the approved artwork.** Keep asset-design changes separate from atlas-addressing corrections.
- **Do not restore whole old atlases after a local mistake.** Restore only the known bad cell interiors from their matching backups and verify the rest of the atlas remains intact.
- **Do not copy these test files into main FTTW-R without the user's separate authorization.**
