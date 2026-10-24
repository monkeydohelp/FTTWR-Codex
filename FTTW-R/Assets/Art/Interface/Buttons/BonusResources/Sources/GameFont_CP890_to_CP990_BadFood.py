"""Copy the restored CP890 Bad Food glyph into CP990 in both atlases.

The explicit source/target cells were traced from the current font sheets.
Only the CP990 destination interior is changed. Dry-run is the default.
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
	"GameFont.tga": "ee719eefc9804bb6b9fd7a8f3238b7198127ee1ad8bd7116c27205644d737c49",
	"GameFont_75.tga": "436cc32d40bab15808e671e18e842f19180aead42b66037c4a848ab9bc3e26a8",
}
EXPECTED_CHECKPOINT = {
	"GameFont.tga": "67557aac9c1d58642112e3312f2954fa1905806b5c6db26ad92d28c5a6bb6086",
	"GameFont_75.tga": "7d6e32c7fcf9e4ce8d9c10d195b98243e52e3546fbfd227817de426370071c61",
}
CELLS = {
	"GameFont.tga": {
		"source": (923, (322, 345, 342, 364)),
		"target": (1023, (1430, 387, 1450, 406)),
	},
	"GameFont_75.tga": {
		"source": (921, (249, 277, 264, 292)),
		"target": (1021, (1105, 311, 1120, 326)),
	},
}


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def crop_cell(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
	return image.crop((box[0], box[1], box[2] + 1, box[3] + 1))


def prepare_candidate(filename: str) -> dict:
	path = FONT_DIR / filename
	original = path.read_bytes()
	if sha256(original) != EXPECTED_CURRENT[filename]:
		raise ValueError(f"Unexpected current {filename}; refusing to edit")
	checkpoint_path = BACKUP_DIR / f"{CHECKPOINT_PREFIX}{filename}"
	checkpoint_bytes = checkpoint_path.read_bytes()
	if sha256(checkpoint_bytes) != EXPECTED_CHECKPOINT[filename]:
		raise ValueError(f"Checkpoint hash mismatch: {checkpoint_path}")

	image = Image.open(io.BytesIO(original)).convert("RGBA")
	checkpoint = Image.open(io.BytesIO(checkpoint_bytes)).convert("RGBA")
	cells = scan_font_cells(image)
	if scan_font_cells(checkpoint) != cells:
		raise ValueError(f"Framed-cell sequence changed in {filename}")
	source_ordinal, source_box = CELLS[filename]["source"]
	target_ordinal, target_box = CELLS[filename]["target"]
	if cells[source_ordinal] != source_box or cells[target_ordinal] != target_box:
		raise ValueError(f"Explicit CP890/CP990 cell trace changed in {filename}")
	if crop_cell(image, source_box).tobytes() != crop_cell(checkpoint, source_box).tobytes():
		raise ValueError(f"CP890 source glyph no longer matches the restored checkpoint in {filename}")

	width, height, pixel_offset, descriptor = tga_layout(original, filename)
	validate_raw_pixel_mapping(original, image, filename)
	candidate = bytearray(original)
	source = crop_cell(image, source_box)
	target_size = (target_box[2] - target_box[0] + 1, target_box[3] - target_box[1] + 1)
	if source.size != target_size or source.getbbox() is None:
		raise ValueError(f"CP890/CP990 cell-size or glyph check failed in {filename}")
	allowed = patch_cell_bytes(candidate, target_box, source, width, height, pixel_offset, descriptor)
	if candidate[:pixel_offset] != original[:pixel_offset] or candidate[-26:] != original[-26:]:
		raise ValueError(f"TGA header/footer changed in {filename}")
	differences = {i for i, (a, b) in enumerate(zip(original, candidate)) if a != b}
	if not differences or not differences.issubset(allowed):
		raise ValueError(f"Unexpected changes outside CP990 target cell in {filename}")

	result = Image.open(io.BytesIO(candidate)).convert("RGBA")
	if scan_font_cells(result) != cells:
		raise ValueError(f"Framed-cell sequence changed in {filename}")
	validate_raw_pixel_mapping(candidate, result, filename)
	if crop_cell(result, target_box).tobytes() != source.tobytes():
		raise ValueError(f"CP990 does not match CP890 after patch in {filename}")
	if crop_cell(result, source_box).tobytes() != source.tobytes():
		raise ValueError(f"CP890 source changed in {filename}")
	for codepoint in range(500, 535):
		bonus_box = cells[font_cell_ordinal(filename, codepoint)]
		if crop_cell(image, bonus_box).tobytes() != crop_cell(result, bonus_box).tobytes():
			raise ValueError(f"Bonus CP{codepoint} changed in {filename}")

	return {"path": path, "original": original, "candidate": bytes(candidate), "changed_bytes": len(differences)}


def main() -> None:
	parser = argparse.ArgumentParser()
	parser.add_argument("--apply", action="store_true", help="copy CP890 into CP990")
	args = parser.parse_args()
	candidates = {name: prepare_candidate(name) for name in EXPECTED_CURRENT}
	if not args.apply:
		print(json.dumps({
			"mode": "dry-run",
			"mapping": "CP890 -> CP990",
			"other_three_symbols": "unchanged",
			"bonus_cells_500_534": "pixel-identical",
			"atlases": {name: {"changed_bytes": item["changed_bytes"], "sha256_candidate": sha256(item["candidate"])} for name, item in candidates.items()},
		}, indent=2))
		return

	stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
	backups = {}
	for filename, item in candidates.items():
		backup = BACKUP_DIR / f"GameFont_Before_CP890_to_CP990_BadFood_{stamp}_{filename}"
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
		"mapping": "CP890 -> CP990",
		"other_three_symbols": "unchanged",
		"bonus_cells_500_534": "pixel-identical",
		"atlases": {name: {"sha256_after": sha256(item["path"].read_bytes()), "backup": str(backups[name])} for name, item in candidates.items()},
	}, indent=2))


if __name__ == "__main__":
	main()
