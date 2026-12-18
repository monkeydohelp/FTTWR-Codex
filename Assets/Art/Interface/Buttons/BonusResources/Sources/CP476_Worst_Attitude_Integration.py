"""Safely transfer the existing small CP901 glyph into large CP476.

CP901 has a small red unhappy-face glyph but no large-atlas counterpart. The
small CP476 glyph already matches CP901 exactly. This script centers that
16x16 source in the 21x20 large CP476 cell, changing no other atlas cell.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
from datetime import datetime
from pathlib import Path

from PIL import Image

from BonusResource_Glyph_Integration import (
	font_cell_ordinal,
	make_cell,
	patch_cell_bytes,
	raw_pixel_offset,
	scan_font_cells,
	tga_layout,
	validate_raw_pixel_mapping,
)


SOURCE_DIR = Path(__file__).resolve().parent
MOD_DIR = SOURCE_DIR.parents[5]
FONT_DIR = MOD_DIR / "Assets" / "Res" / "Fonts"
LARGE_PATH = FONT_DIR / "GameFont.tga"
SMALL_PATH = FONT_DIR / "GameFont_75.tga"
BACKUP_DIR = FONT_DIR / "AtlasBackups"

EXPECTED_LARGE_SHA256 = "5c70de45d18c62ab95d88fcf81ebcd6e50fa1a7ac7a827ee5cfd5e858f215c1b"
EXPECTED_SMALL_SHA256 = "bb02c0a324ce343975c0dd1cd528822a6e73341be8775adaebece594dc1cb1de"

TARGET_LARGE_CELL = 409
TARGET_LARGE_BOX = (1298, 156, 1318, 175)
SOURCE_SMALL_CELL = 932
SOURCE_SMALL_BOX = (17, 294, 32, 309)
TARGET_SMALL_CELL = 407
TARGET_SMALL_BOX = (1003, 124, 1018, 139)
PREVIOUSLY_TRIED_LARGE_SOURCE_CELL = 934
PREVIOUSLY_TRIED_LARGE_SOURCE_BOX = (22, 366, 42, 385)


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def crop_cell(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
	return image.crop((box[0], box[1], box[2] + 1, box[3] + 1))


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--apply", action="store_true", help="write the validated one-cell atlas candidate")
	args = parser.parse_args()

	large_before = LARGE_PATH.read_bytes()
	small_before = SMALL_PATH.read_bytes()
	if sha256(large_before) != EXPECTED_LARGE_SHA256:
		raise ValueError("Large atlas is not the user-confirmed CP475 checkpoint; refusing to patch")
	if sha256(small_before) != EXPECTED_SMALL_SHA256:
		raise ValueError("Small atlas changed from the confirmed checkpoint; refusing to patch")

	large_image = Image.open(io.BytesIO(large_before)).convert("RGBA")
	small_image = Image.open(io.BytesIO(small_before)).convert("RGBA")
	large_cells = scan_font_cells(large_image)
	small_cells = scan_font_cells(small_image)

	# Bracket CP476 with the two user-confirmed large-atlas anchors: CP475 is
	# cell 408 and CP500 is cell 433. CP476 is the one cell between 408 and 410.
	if font_cell_ordinal("GameFont.tga", 475) != 408:
		raise ValueError("CP475 no longer maps to its confirmed large-font cell 408")
	if font_cell_ordinal("GameFont.tga", 500) != 433:
		raise ValueError("CP500 no longer maps to the confirmed bonus cell 433")
	if font_cell_ordinal("GameFont.tga", 476) != TARGET_LARGE_CELL:
		raise ValueError("CP476 destination does not match the independently bracketed cell 409")
	if large_cells[TARGET_LARGE_CELL] != TARGET_LARGE_BOX:
		raise ValueError("Large CP476 cell coordinates changed; refusing to patch")
	if small_cells[TARGET_SMALL_CELL] != TARGET_SMALL_BOX:
		raise ValueError("Small CP476 cell coordinates changed; refusing to patch")
	if small_cells[SOURCE_SMALL_CELL] != SOURCE_SMALL_BOX:
		raise ValueError("Small CP901 source cell coordinates changed; refusing to patch")
	if large_cells[PREVIOUSLY_TRIED_LARGE_SOURCE_CELL] != PREVIOUSLY_TRIED_LARGE_SOURCE_BOX:
		raise ValueError("Previously attempted large source cell coordinates changed")

	source_glyph = crop_cell(small_image, SOURCE_SMALL_BOX)
	current_small_target = crop_cell(small_image, TARGET_SMALL_BOX)
	if source_glyph.size != (16, 16) or current_small_target.size != (16, 16):
		raise ValueError("Expected 16x16 source and small-target glyphs")
	if source_glyph.tobytes() != current_small_target.tobytes():
		raise ValueError("Small CP476 does not exactly match small CP901; refusing to infer a source")
	red_pixels = sum(
		1 for red, green, blue, alpha in source_glyph.get_flattened_data()
		if alpha and red > 120 and red > green * 1.5 and red > blue * 1.25
	)
	if red_pixels < 40:
		raise ValueError("CP901 source does not match the expected red unhappy-face glyph")
	if crop_cell(large_image, PREVIOUSLY_TRIED_LARGE_SOURCE_BOX).getbbox() is not None:
		raise ValueError("The previously assumed large CP901 source cell is not blank as traced")

	large_width, large_height, pixel_offset, descriptor = tga_layout(large_before, "GameFont.tga")
	validate_raw_pixel_mapping(large_before, large_image, "GameFont.tga")
	target_box = large_cells[TARGET_LARGE_CELL]
	target_size = (target_box[2] - target_box[0] + 1, target_box[3] - target_box[1] + 1)
	if target_size != (21, 20):
		raise ValueError(f"Unexpected large CP476 target size: {target_size}")

	# Preserve source pixels exactly; center the 16x16 glyph in the larger cell.
	replacement = make_cell(source_glyph, target_size)
	candidate = bytearray(large_before)
	allowed_bytes = patch_cell_bytes(
		candidate, target_box, replacement,
		large_width, large_height, pixel_offset, descriptor,
	)
	if candidate[:pixel_offset] != large_before[:pixel_offset] or candidate[-26:] != large_before[-26:]:
		raise ValueError("TGA header or footer changed while preparing CP476")
	differences = {
		index for index, (before, after) in enumerate(zip(large_before, candidate))
		if before != after
	}
	if not differences or not differences.issubset(allowed_bytes):
		raise ValueError("Candidate changed no CP476 pixels or changed bytes outside its one target cell")

	candidate_image = Image.open(io.BytesIO(candidate)).convert("RGBA")
	if scan_font_cells(candidate_image) != large_cells:
		raise ValueError("Candidate changed the atlas cell/frame sequence")
	validate_raw_pixel_mapping(candidate, candidate_image, "GameFont.tga")
	if crop_cell(candidate_image, target_box).tobytes() != replacement.tobytes():
		raise ValueError("CP476 target read-back differs from the prepared glyph")

	# Confirm all bonus cells are pixel-identical before any write.
	for codepoint in range(500, 535):
		ordinal = font_cell_ordinal("GameFont.tga", codepoint)
		box = large_cells[ordinal]
		if crop_cell(candidate_image, box).tobytes() != crop_cell(large_image, box).tobytes():
			raise ValueError(f"Bonus glyph CP{codepoint} changed in candidate")

	if not args.apply:
		print(json.dumps({
			"mode": "dry-run",
			"target": "GameFont.tga CP476",
			"target_cell": TARGET_LARGE_CELL,
			"source": "GameFont_75.tga CP901",
			"source_cell": SOURCE_SMALL_CELL,
			"bonus_cells_500_534": "pixel-identical",
			"frame_sequence": "unchanged",
			"small_atlas": "unchanged",
			"changed_bytes": len(differences),
			"sha256_before": sha256(large_before),
			"sha256_candidate": sha256(candidate),
		}, indent=2))
		return

	stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
	backup_path = BACKUP_DIR / f"GameFont_Before_CP476_SourceTrace_{stamp}.tga"
	if backup_path.exists():
		raise FileExistsError(f"Refusing to overwrite backup: {backup_path}")
	shutil.copy2(LARGE_PATH, backup_path)
	if backup_path.read_bytes() != large_before:
		backup_path.unlink()
		raise IOError("Pre-edit backup verification failed")

	try:
		LARGE_PATH.write_bytes(candidate)
		final = LARGE_PATH.read_bytes()
		if final != candidate:
			raise IOError("Final GameFont read-back differs from candidate")
		if SMALL_PATH.read_bytes() != small_before:
			raise IOError("GameFont_75 changed unexpectedly during the large-atlas edit")
	except Exception:
		LARGE_PATH.write_bytes(large_before)
		raise

	print(json.dumps({
		"target": "GameFont.tga CP476",
		"target_cell": TARGET_LARGE_CELL,
		"target_box": TARGET_LARGE_BOX,
		"source": "GameFont_75.tga CP901",
		"source_cell": SOURCE_SMALL_CELL,
		"source_box": SOURCE_SMALL_BOX,
		"derived_size": list(target_size),
		"bonus_cells_500_534": "pixel-identical",
		"frame_sequence": "unchanged",
		"small_atlas": "unchanged",
		"changed_bytes": len(differences),
		"backup": str(backup_path),
		"sha256_before": sha256(large_before),
		"sha256_after": sha256(final),
	}, indent=2))


if __name__ == "__main__":
	main()
