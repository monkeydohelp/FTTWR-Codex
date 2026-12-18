"""SUPERSEDED: first pass reversed the CP890/CP990 direction. Do not apply.

The attempted CP990 -> CP890 copy overwrote CP890's correct source glyph.
The user clarified the intended direction is CP890 -> CP990. See the restore
and corrected-copy scripts and the engineering note.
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
	"GameFont.tga": "67557aac9c1d58642112e3312f2954fa1905806b5c6db26ad92d28c5a6bb6086",
	"GameFont_75.tga": "7d6e32c7fcf9e4ce8d9c10d195b98243e52e3546fbfd227817de426370071c61",
}

# (source ID, target ID, large source ordinal/box, large target ordinal/box,
#  small source ordinal/box, small target ordinal/box)
# These are explicit visual traces. Do not substitute font_cell_ordinal for
# these IDs: the generic helper does not describe this high-codepoint region.
MAPPINGS = (
	(887, 987, 920, (256, 345, 276, 364), 1020, (1364, 387, 1384, 406), 918, (198, 277, 213, 292), 1018, (1054, 311, 1069, 326)),
	(990, 890, 1023, (1430, 387, 1450, 406), 923, (322, 345, 342, 364), 1021, (1105, 311, 1120, 326), 921, (249, 277, 264, 292)),
	(898, 998, 931, (498, 345, 518, 364), 1031, (1606, 387, 1626, 406), 929, (385, 277, 400, 292), 1029, (1241, 311, 1256, 326)),
	(899, 999, 932, (520, 345, 540, 364), 1032, (1628, 387, 1648, 406), 930, (402, 277, 417, 292), 1030, (1258, 311, 1273, 326)),
)


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def crop_cell(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
	return image.crop((box[0], box[1], box[2] + 1, box[3] + 1))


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

	for source_id, target_id, large_source_ordinal, large_source_box, large_target_ordinal, large_target_box, small_source_ordinal, small_source_box, small_target_ordinal, small_target_box in MAPPINGS:
		if mode == "large":
			source_ordinal, source_box = large_source_ordinal, large_source_box
			target_ordinal, target_box = large_target_ordinal, large_target_box
		else:
			source_ordinal, source_box = small_source_ordinal, small_source_box
			target_ordinal, target_box = small_target_ordinal, small_target_box
		if cells[source_ordinal] != source_box:
			raise ValueError(f"{filename} CP{source_id} source trace changed")
		if cells[target_ordinal] != target_box:
			raise ValueError(f"{filename} CP{target_id} target trace changed")
		source = crop_cell(image, source_box)
		target_size = (target_box[2] - target_box[0] + 1, target_box[3] - target_box[1] + 1)
		if source.size != target_size:
			raise ValueError(f"{filename} CP{source_id}->{target_id} size mismatch: {source.size} vs {target_size}")
		if source.getbbox() is None:
			raise ValueError(f"{filename} CP{source_id} traced source is empty")
		allowed_bytes |= patch_cell_bytes(candidate, target_box, source, width, height, pixel_offset, descriptor)
		target_boxes.append((target_id, target_box, source.tobytes()))

	if candidate[:pixel_offset] != original[:pixel_offset] or candidate[-26:] != original[-26:]:
		raise ValueError(f"TGA header/footer changed while preparing {filename}")
	differences = {index for index, (before, after) in enumerate(zip(original, candidate)) if before != after}
	if not differences or not differences.issubset(allowed_bytes):
		raise ValueError(f"Unexpected byte changes outside the four target cells in {filename}")

	candidate_image = Image.open(io.BytesIO(candidate)).convert("RGBA")
	if scan_font_cells(candidate_image) != cells:
		raise ValueError(f"Framed-cell sequence changed in {filename}")
	validate_raw_pixel_mapping(candidate, candidate_image, filename)
	for target_id, target_box, expected in target_boxes:
		if crop_cell(candidate_image, target_box).tobytes() != expected:
			raise ValueError(f"CP{target_id} does not match its traced source in {filename}")

	# Explicitly guard the bonus-resource glyph range against accidental edits.
	for codepoint in range(500, 535):
		ordinal = font_cell_ordinal(filename, codepoint)
		box = cells[ordinal]
		if crop_cell(candidate_image, box).tobytes() != crop_cell(image, box).tobytes():
			raise ValueError(f"Bonus glyph CP{codepoint} changed in {filename}")

	return {
		"path": path,
		"original": original,
		"candidate": bytes(candidate),
		"changed_bytes": len(differences),
		"target_boxes": [box for _, box, _ in target_boxes],
	}


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--apply", action="store_true", help="write the four traced glyph remaps")
	parser.parse_args()
	parser.error("Superseded: the CP890/CP990 direction was reversed; do not execute this script")
	candidates = {
		"GameFont.tga": prepare_candidate("GameFont.tga", "large"),
		"GameFont_75.tga": prepare_candidate("GameFont_75.tga", "small"),
	}

	if not args.apply:
		print(json.dumps({
			"mode": "dry-run",
			"mapping": [f"{source}->{target}" for source, target, *_ in MAPPINGS],
			"bonus_cells_500_534": "pixel-identical in both atlases",
			"frame_sequences": "unchanged in both atlases",
			"atlases": {
				name: {
					"changed_bytes": item["changed_bytes"],
					"sha256_before": sha256(item["original"]),
					"sha256_candidate": sha256(item["candidate"]),
				}
				for name, item in candidates.items()
			},
		}, indent=2))
		return

	stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
	backups = {}
	for filename, item in candidates.items():
		backup = BACKUP_DIR / f"GameFont_Before_887_990_898_899_Remap_{stamp}_{filename}"
		if backup.exists():
			raise FileExistsError(f"Refusing to overwrite backup: {backup}")
		shutil.copy2(item["path"], backup)
		if backup.read_bytes() != item["original"]:
			for created in backups.values():
				created.unlink()
			backup.unlink()
			raise IOError(f"Backup verification failed: {backup}")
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
			candidates[filename]["path"].write_bytes(candidates[filename]["original"])
		raise

	print(json.dumps({
		"mode": "applied",
		"mapping": [f"{source}->{target}" for source, target, *_ in MAPPINGS],
		"bonus_cells_500_534": "pixel-identical in both atlases",
		"frame_sequences": "unchanged in both atlases",
		"atlases": {
			name: {
				"changed_bytes": item["changed_bytes"],
				"sha256_before": sha256(item["original"]),
				"sha256_after": sha256(item["path"].read_bytes()),
				"backup": str(backups[name]),
			}
			for name, item in candidates.items()
		},
	}, indent=2))


if __name__ == "__main__":
	main()
