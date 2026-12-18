"""Copy GameFont glyphs 875-881 into 975-981 in both atlas sizes.

The source/destination cells and coordinates below were visually traced in the
current FTTW-R Test atlases against the user's GameFontDisplay screenshots.
This operation replaces only the seven destination cell interiors per atlas.
Run without --apply for a guarded dry run.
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
	patch_cell_bytes,
	scan_font_cells,
	tga_layout,
	validate_raw_pixel_mapping,
)


SOURCE_DIR = Path(__file__).resolve().parent
MOD_DIR = SOURCE_DIR.parents[5]
FONT_DIR = MOD_DIR / "Assets" / "Res" / "Fonts"
BACKUP_DIR = FONT_DIR / "AtlasBackups"

EXPECTED_HASHES = {
	"GameFont.tga": "4e741d0e02468dcc480bf1770020eb55db74f79b955035eb10d865742c9f63df",
	"GameFont_75.tga": "bb02c0a324ce343975c0dd1cd528822a6e73341be8775adaebece594dc1cb1de",
}

# Exact scanner ordinals and boxes verified from the current atlas images.
# Cell 879 is naturally narrower in each atlas; it is centered, not stretched.
MAPPINGS = (
	{
		"source": 875, "target": 975,
		"small": (906, (0, 277, 15, 292), 1006, (850, 311, 865, 326)),
		"large": (908, (0, 345, 20, 364), 1008, (1100, 387, 1120, 406)),
	},
	{
		"source": 876, "target": 976,
		"small": (907, (17, 277, 32, 292), 1007, (867, 311, 882, 326)),
		"large": (909, (22, 345, 42, 364), 1009, (1122, 387, 1142, 406)),
	},
	{
		"source": 877, "target": 977,
		"small": (908, (34, 277, 49, 292), 1008, (884, 311, 899, 326)),
		"large": (910, (44, 345, 64, 364), 1010, (1144, 387, 1164, 406)),
	},
	{
		"source": 878, "target": 978,
		"small": (909, (51, 277, 66, 292), 1009, (901, 311, 916, 326)),
		"large": (911, (66, 345, 86, 364), 1011, (1166, 387, 1186, 406)),
	},
	{
		"source": 879, "target": 979,
		"small": (910, (68, 277, 77, 292), 1010, (918, 311, 933, 326)),
		"large": (912, (88, 345, 100, 364), 1012, (1188, 387, 1208, 406)),
	},
	{
		"source": 880, "target": 980,
		"small": (911, (79, 277, 94, 292), 1011, (935, 311, 950, 326)),
		"large": (913, (102, 345, 122, 364), 1013, (1210, 387, 1230, 406)),
	},
	{
		"source": 881, "target": 981,
		"small": (912, (96, 277, 111, 292), 1012, (952, 311, 967, 326)),
		"large": (914, (124, 345, 144, 364), 1014, (1232, 387, 1252, 406)),
	},
)


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def crop_cell(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
	return image.crop((box[0], box[1], box[2] + 1, box[3] + 1))


def centered_cell(glyph: Image.Image, size: tuple[int, int]) -> Image.Image:
	if glyph.height != size[1] or glyph.width > size[0]:
		raise ValueError(f"Cannot center source size {glyph.size} in target cell {size}")
	cell = Image.new("RGBA", size, (0, 0, 0, 0))
	cell.paste(glyph, ((size[0] - glyph.width) // 2, 0))
	return cell


def prepare_candidate(filename: str, mode: str) -> dict:
	path = FONT_DIR / filename
	original = path.read_bytes()
	if sha256(original) != EXPECTED_HASHES[filename]:
		raise ValueError(f"Unexpected {filename} baseline; refusing to edit")
	image = Image.open(io.BytesIO(original)).convert("RGBA")
	cells = scan_font_cells(image)
	width, height, pixel_offset, descriptor = tga_layout(original, filename)
	validate_raw_pixel_mapping(original, image, filename)
	candidate = bytearray(original)
	allowed_bytes: set[int] = set()
	target_boxes = []

	for entry in MAPPINGS:
		source_ordinal, expected_source_box, target_ordinal, expected_target_box = entry[mode]
		if cells[source_ordinal] != expected_source_box:
			raise ValueError(f"{filename} CP{entry['source']} source cell changed")
		if cells[target_ordinal] != expected_target_box:
			raise ValueError(f"{filename} CP{entry['target']} target cell changed")
		source = crop_cell(image, expected_source_box)
		target_box = expected_target_box
		target_size = (target_box[2] - target_box[0] + 1, target_box[3] - target_box[1] + 1)
		replacement = centered_cell(source, target_size)
		allowed_bytes |= patch_cell_bytes(
			candidate, target_box, replacement, width, height, pixel_offset, descriptor
		)
		target_boxes.append(target_box)

	if candidate[:pixel_offset] != original[:pixel_offset] or candidate[-26:] != original[-26:]:
		raise ValueError(f"TGA header/footer changed while preparing {filename}")
	differences = {
		index for index, (before, after) in enumerate(zip(original, candidate))
		if before != after
	}
	if not differences or not differences.issubset(allowed_bytes):
		raise ValueError(f"Unexpected byte changes outside the seven target cells in {filename}")

	candidate_image = Image.open(io.BytesIO(candidate)).convert("RGBA")
	if scan_font_cells(candidate_image) != cells:
		raise ValueError(f"Framed-cell sequence changed in {filename}")
	validate_raw_pixel_mapping(candidate, candidate_image, filename)
	for box in target_boxes:
		if crop_cell(candidate_image, box).getbbox() is None:
			raise ValueError(f"Empty target glyph after copy in {filename}: {box}")

	# Confirm all bonus-resource glyph cells stay byte-for-byte pixel-identical.
	for codepoint in range(500, 535):
		ordinal = font_cell_ordinal(filename, codepoint)
		box = cells[ordinal]
		if crop_cell(candidate_image, box).tobytes() != crop_cell(image, box).tobytes():
			raise ValueError(f"Bonus glyph CP{codepoint} changed in {filename}")

	return {
		"path": path,
		"original": original,
		"candidate": bytes(candidate),
		"cells": cells,
		"changed_bytes": len(differences),
		"changed_pixel_bounds": target_boxes,
	}


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--apply", action="store_true", help="write the validated 14-cell remap")
	args = parser.parse_args()
	candidates = {
		"GameFont.tga": prepare_candidate("GameFont.tga", "large"),
		"GameFont_75.tga": prepare_candidate("GameFont_75.tga", "small"),
	}

	if not args.apply:
		print(json.dumps({
			"mode": "dry-run",
			"mapping": "875-881 -> 975-981",
			"bonus_cells_500_534": "pixel-identical in both atlases",
			"frame_sequences": "unchanged in both atlases",
			"atlases": {
				name: {
					"changed_bytes": entry["changed_bytes"],
					"sha256_before": sha256(entry["original"]),
					"sha256_candidate": sha256(entry["candidate"]),
				}
				for name, entry in candidates.items()
			},
		}, indent=2))
		return

	stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
	backups = {}
	for filename, entry in candidates.items():
		backup = BACKUP_DIR / f"GameFont_Before_875_981_Remap_{stamp}_{filename}"
		if backup.exists():
			raise FileExistsError(f"Refusing to overwrite backup: {backup}")
		shutil.copy2(entry["path"], backup)
		if backup.read_bytes() != entry["original"]:
			for created in backups.values():
				created.unlink()
			backup.unlink()
			raise IOError(f"Backup verification failed: {backup}")
		backups[filename] = backup

	applied = []
	try:
		for filename, entry in candidates.items():
			applied.append(filename)
			entry["path"].write_bytes(entry["candidate"])
		for filename, entry in candidates.items():
			if entry["path"].read_bytes() != entry["candidate"]:
				raise IOError(f"Final read-back failed for {filename}")
	except Exception:
		for filename in applied:
			candidates[filename]["path"].write_bytes(candidates[filename]["original"])
		raise

	print(json.dumps({
		"mode": "applied",
		"mapping": "875-881 -> 975-981",
		"bonus_cells_500_534": "pixel-identical in both atlases",
		"frame_sequences": "unchanged in both atlases",
		"atlases": {
			name: {
				"changed_bytes": entry["changed_bytes"],
				"sha256_before": sha256(entry["original"]),
				"sha256_after": sha256(entry["path"].read_bytes()),
				"backup": str(backups[name]),
			}
			for name, entry in candidates.items()
		},
	}, indent=2))


if __name__ == "__main__":
	main()
