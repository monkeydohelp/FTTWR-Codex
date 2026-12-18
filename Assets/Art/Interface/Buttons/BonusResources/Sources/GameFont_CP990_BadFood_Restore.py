"""Restore the Bad Food glyph from the verified pre-remap atlas checkpoint.

The prior CP990 -> CP890 attempt used the wrong source cell. This script
restores only the Bad Food cell in each atlas from that operation's verified
pre-edit backup. It dry-runs by default and requires --apply to write.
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
CHECKPOINT_PREFIX = "GameFont_Before_887_990_898_899_Remap_20261009_031604_"

EXPECTED_CURRENT = {
	"GameFont.tga": "332ba29e6fc49d2e5ee977e1fe1c8855aff9e87a6355fe78085b9606b24d48a4",
	"GameFont_75.tga": "2484947f14f642545350174918b733fa2169e16d677959ffa17ca1e288153039",
}
EXPECTED_CHECKPOINT = {
	"GameFont.tga": "67557aac9c1d58642112e3312f2954fa1905806b5c6db26ad92d28c5a6bb6086",
	"GameFont_75.tga": "7d6e32c7fcf9e4ce8d9c10d195b98243e52e3546fbfd227817de426370071c61",
}
BAD_FOOD_CELL = {
	"GameFont.tga": (923, (322, 345, 342, 364)),
	"GameFont_75.tga": (921, (249, 277, 264, 292)),
}


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def crop_cell(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
	return image.crop((box[0], box[1], box[2] + 1, box[3] + 1))


def prepare_candidate(filename: str) -> dict:
	path = FONT_DIR / filename
	current = path.read_bytes()
	if sha256(current) != EXPECTED_CURRENT[filename]:
		raise ValueError(f"Unexpected current {filename}; refusing to edit")
	checkpoint_path = BACKUP_DIR / f"{CHECKPOINT_PREFIX}{filename}"
	checkpoint_bytes = checkpoint_path.read_bytes()
	if sha256(checkpoint_bytes) != EXPECTED_CHECKPOINT[filename]:
		raise ValueError(f"Bad Food checkpoint hash mismatch: {checkpoint_path}")

	current_image = Image.open(io.BytesIO(current)).convert("RGBA")
	checkpoint_image = Image.open(io.BytesIO(checkpoint_bytes)).convert("RGBA")
	cells = scan_font_cells(current_image)
	if scan_font_cells(checkpoint_image) != cells:
		raise ValueError(f"Framed-cell sequence differs in {filename}")
	ordinal, box = BAD_FOOD_CELL[filename]
	if cells[ordinal] != box:
		raise ValueError(f"Bad Food cell trace changed in {filename}")
	width, height, pixel_offset, descriptor = tga_layout(current, filename)
	validate_raw_pixel_mapping(current, current_image, filename)
	candidate = bytearray(current)
	replacement = crop_cell(checkpoint_image, box)
	if replacement.getbbox() is None:
		raise ValueError(f"Checkpoint Bad Food glyph is empty in {filename}")
	allowed = patch_cell_bytes(candidate, box, replacement, width, height, pixel_offset, descriptor)
	if candidate[:pixel_offset] != current[:pixel_offset] or candidate[-26:] != current[-26:]:
		raise ValueError(f"TGA header/footer changed in {filename}")
	differences = {i for i, (a, b) in enumerate(zip(current, candidate)) if a != b}
	if not differences or not differences.issubset(allowed):
		raise ValueError(f"Unexpected byte changes outside Bad Food cell in {filename}")

	candidate_image = Image.open(io.BytesIO(candidate)).convert("RGBA")
	if scan_font_cells(candidate_image) != cells:
		raise ValueError(f"Framed-cell sequence changed in {filename}")
	validate_raw_pixel_mapping(candidate, candidate_image, filename)
	if crop_cell(candidate_image, box).tobytes() != replacement.tobytes():
		raise ValueError(f"Bad Food read-back mismatch in {filename}")
	for codepoint in range(500, 535):
		bonus_box = cells[font_cell_ordinal(filename, codepoint)]
		if crop_cell(current_image, bonus_box).tobytes() != crop_cell(candidate_image, bonus_box).tobytes():
			raise ValueError(f"Bonus glyph CP{codepoint} would change in {filename}")
	return {"path": path, "current": current, "candidate": bytes(candidate), "changed_bytes": len(differences), "checkpoint": checkpoint_path}


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--apply", action="store_true", help="restore only the Bad Food cell from the verified checkpoint")
	args = parser.parse_args()
	candidates = {name: prepare_candidate(name) for name in EXPECTED_CURRENT}
	if not args.apply:
		print(json.dumps({
			"mode": "dry-run",
			"restore": "Bad Food cell 923 large / 921 small from pre-remap checkpoint",
			"other_three_remaps": "untouched",
			"bonus_cells_500_534": "pixel-identical",
			"atlases": {name: {"changed_bytes": item["changed_bytes"], "sha256_candidate": sha256(item["candidate"])} for name, item in candidates.items()},
		}, indent=2))
		return

	stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
	backups = {}
	for filename, item in candidates.items():
		backup = BACKUP_DIR / f"GameFont_Before_CP990_BadFood_Restore_{stamp}_{filename}"
		if backup.exists():
			raise FileExistsError(f"Refusing to overwrite backup: {backup}")
		shutil.copy2(item["path"], backup)
		if backup.read_bytes() != item["current"]:
			for created in backups.values():
				created.unlink()
			backup.unlink()
			raise IOError(f"Current-state backup verification failed: {backup}")
		backups[filename] = backup

	applied = []
	try:
		for filename, item in candidates.items():
			applied.append(filename)
			item["path"].write_bytes(item["candidate"])
		for filename, item in candidates.items():
			if item["path"].read_bytes() != item["candidate"]:
				raise IOError(f"Final read-back failed for {filename}")
	except Exception:
		for filename in applied:
			candidates[filename]["path"].write_bytes(candidates[filename]["current"])
		raise

	print(json.dumps({
		"mode": "applied",
		"restore": "Bad Food cell 923 large / 921 small from pre-remap checkpoint",
		"other_three_remaps": "untouched",
		"bonus_cells_500_534": "pixel-identical",
		"atlases": {name: {"sha256_after": sha256(item["path"].read_bytes()), "backup_current_state": str(backups[name])} for name, item in candidates.items()},
	}, indent=2))


if __name__ == "__main__":
	main()
