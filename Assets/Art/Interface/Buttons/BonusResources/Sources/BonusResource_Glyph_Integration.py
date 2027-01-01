"""Derive one-to-one Fallout bonus-resource GameFont glyphs from the current 64px button art.

This is intentionally scoped to FTTW-R Test. It reads the bonus-to-art and
FontButtonIndex mappings from XML, crops the referenced Unit_Resource_Atlas
cells, and replaces only the corresponding GameFont cell interiors.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont


SOURCE_DIR = Path(__file__).resolve().parent
MOD_DIR = SOURCE_DIR.parents[5]
FONT_DIR = MOD_DIR / "Assets" / "Res" / "Fonts"
BONUS_XML = MOD_DIR / "Assets" / "XML" / "Terrain" / "CIV4BonusInfos.xml"
ART_XML = MOD_DIR / "Assets" / "XML" / "Art" / "CIV4ArtDefines_Bonus.xml"
BUTTON_ATLAS_PATH = MOD_DIR / "Assets" / "Art" / "Interface" / "Buttons" / "Unit_Resource_Atlas.dds"
BUTTON_ATLAS_XML_PATH = "Art/Interface/Buttons/Unit_Resource_Atlas.dds"

GAMEFONT_FILES = ("GameFont.tga", "GameFont_75.tga")
BONUS_CHAR_BASE = 500
# IDs 357/358 are known anchors in both atlases. The large atlas has two extra
# framed cells for IDs 413/414; after that, its cells are two positions later
# than the small atlas. Keep each file's codepoint mapping explicit.
CODEPOINT_TO_CELL_OFFSETS = {
    "GameFont.tga": ((0, 69), (415, 67)),
    "GameFont_75.tga": ((0, 69),),
}
LARGE_ATLAS_EXTRA_CODEPOINTS = (413, 414)
# Earlier passes used offset 69 in both files, then temporarily moved the small
# glyphs. Restore only the non-bonus IDs affected by those placements.
PREVIOUS_MAPPING_RESTORE_CODEPOINTS = (498, 499, 510, 515, 531)
PREVIOUS_MAPPING_BASELINES = {
    "GameFont.tga": (
        "BonusResources_Before_Integration_20261008_194219_GameFont.tga",
        "f384531bad50e4e25fa5f6b8939ce9b75e0b67f4dcd03616b9d23ea0c9afdc40",
    ),
    "GameFont_75.tga": (
        "BonusResources_Before_Integration_20261008_194219_GameFont_75.tga",
        "28018dfadb3307ab9bcf81dc2e67ad1505a21342e2e184c498b652fc3e35817e",
    ),
}
KNOWN_CELL_ANCHORS = {
    "GameFont.tga": (704, 135),
    "GameFont_75.tga": (544, 107),
}
FRAME_COLORS = {(255, 0, 255, 0), (0, 255, 255, 0)}
GAME_BACKGROUND = (8, 18, 11, 255)


def local_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def child_text(element: ET.Element, name: str) -> str:
    for child in element:
        if local_name(child) == name and child.text:
            return child.text.strip()
    return ""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def font_cell_ordinal(filename: str, codepoint: int) -> int:
    """Map a GameFont codepoint to its framed-cell ordinal for this atlas."""
    offsets = CODEPOINT_TO_CELL_OFFSETS[filename]
    applicable = [offset for start_codepoint, offset in offsets if codepoint >= start_codepoint]
    if not applicable:
        raise ValueError(f"No GameFont cell mapping for {filename} codepoint {codepoint}")
    return codepoint - applicable[-1]


def parse_bonus_mapping() -> tuple[dict[int, dict], list[dict]]:
    bonus_root = ET.parse(BONUS_XML).getroot()
    art_root = ET.parse(ART_XML).getroot()
    art_infos = {
        child_text(info, "Type"): info
        for info in art_root.iter()
        if local_name(info) == "BonusArtInfo"
    }

    glyphs: dict[int, dict] = {}
    bonus_types: list[dict] = []
    supported_font_indices = set(range(49))
    for info in bonus_root.iter():
        if local_name(info) != "BonusInfo":
            continue
        bonus_type = child_text(info, "Type")
        art_type = child_text(info, "ArtDefineTag")
        art_info = art_infos.get(art_type)
        if not bonus_type or art_info is None:
            raise ValueError(f"Missing BonusInfo or art definition: {bonus_type} -> {art_type}")

        font_index = int(child_text(art_info, "FontButtonIndex"))
        button = child_text(art_info, "Button")
        button_fields = [field.strip() for field in button.split(",")]
        button_cell = None
        button_path = ""
        if len(button_fields) >= 5 and button_fields[-3].replace("\\", "/") == BUTTON_ATLAS_XML_PATH:
            column, row = int(button_fields[-2]), int(button_fields[-1])
            if not (1 <= column <= 8 and 1 <= row <= 16):
                raise ValueError(f"Out-of-range resource atlas cell for {bonus_type}: {column},{row}")
            button_cell = (column, row)
        else:
            button_path = button_fields[0] if len(button_fields) == 1 else button_fields[-1]
            if button_path.lower().endswith("_128.dds"):
                direct_64 = button_path[:-8] + "_64.dds"
                direct_64_path = MOD_DIR / "Assets" / Path(direct_64.replace("\\", "/"))
                if direct_64_path.is_file():
                    button_path = direct_64
            if not button_path.lower().endswith(".dds"):
                raise ValueError(f"Unexpected bonus button source for {bonus_type}: {button!r}")

        entry = {
            "font_index": font_index,
            "codepoint": BONUS_CHAR_BASE + font_index,
            "bonus_type": bonus_type,
            "art_type": art_type,
            "button_cell": button_cell,
            "button_path": button_path,
        }
        bonus_types.append(entry)
        if font_index not in supported_font_indices:
            continue

        existing = glyphs.get(font_index)
        if existing is not None:
            if existing["button_cell"] != entry["button_cell"] and not (
                existing["button_path"] and entry["button_path"]
            ):
                raise ValueError(
                    f"FontButtonIndex {font_index} points to conflicting button cells: "
                    f"{existing['button_cell']} and {entry['button_cell']}"
                )
            existing["bonus_types"].append(bonus_type)
            if art_type not in existing["art_types"]:
                existing["art_types"].append(art_type)
            if entry["button_path"] and entry["button_path"] not in existing["button_paths"]:
                existing["button_paths"].append(entry["button_path"])
        else:
            glyphs[font_index] = {
                "font_index": font_index,
                "codepoint": BONUS_CHAR_BASE + font_index,
                "bonus_types": [bonus_type],
                "art_types": [art_type],
                "button_cell": button_cell,
                "button_path": button_path,
                "button_paths": [button_path] if button_path else [],
            }

    if set(glyphs) != set(range(49)):
        raise ValueError(f"Unexpected bonus FontButtonIndex set: {sorted(glyphs)}")
    return glyphs, bonus_types


def scan_font_cells(image: Image.Image) -> list[tuple[int, int, int, int]]:
    """Return visible glyph interiors in the GameFont atlas's framed-cell order."""
    pixels = image.load()
    width, height = image.size

    def frameish(x: int, y: int) -> bool:
        return pixels[x, y] in FRAME_COLORS

    def find_cell(x: int, y: int) -> tuple[int, int, int, int] | None:
        frame_bottom = next((yy for yy in range(y, height) if frameish(x, yy)), None)
        if frame_bottom is None or frame_bottom == y:
            return None
        for prev_x, prev_y in ((x - 1, y), (x, y - 1)):
            if prev_x >= 0 and prev_y >= 0 and not frameish(prev_x, prev_y):
                return None
        frame_right = next((xx for xx in range(x + 1, width) if frameish(xx, y)), None)
        if frame_right is None:
            return None
        return (x, y, frame_right - 1, frame_bottom - 1)

    cells: list[tuple[int, int, int, int]] = []
    for y in range(height):
        x = 0
        while x < width:
            cell = find_cell(x, y)
            if cell is None:
                x += 1
            else:
                cells.append(cell)
                x = cell[2] + 2
    return cells


def load_slots() -> dict[str, tuple[Image.Image, list[tuple[int, int, int, int]]]]:
    result = {}
    for filename in GAMEFONT_FILES:
        image = Image.open(FONT_DIR / filename).convert("RGBA")
        cells = scan_font_cells(image)
        anchor = cells[font_cell_ordinal(filename, 357)]
        if anchor[:2] != KNOWN_CELL_ANCHORS[filename]:
            raise ValueError(f"Unexpected {filename} atlas mapping: codepoint 357 starts at {anchor[:2]}")
        result[filename] = (image, cells)
    return result


def build_glyph(
    button_atlas: Image.Image,
    column: int | None = None,
    row: int | None = None,
    button_path: str = "",
) -> Image.Image:
    if button_path:
        source_path = MOD_DIR / "Assets" / Path(button_path.replace("\\", "/"))
        tile = Image.open(source_path).convert("RGBA")
        if tile.size != (64, 64):
            raise ValueError(f"Unexpected direct bonus button size for {button_path}: {tile.size}")
    else:
        if column is None or row is None:
            raise ValueError("A bonus glyph needs either an atlas cell or a direct button path.")
        left = (column - 1) * 64
        top = (row - 1) * 64
        tile = button_atlas.crop((left + 8, top + 8, left + 56, top + 56))
    # Resizing premultiplied RGBA avoids dark fringes around transparent pixels.
    return tile.convert("RGBa").resize((16, 16), Image.Resampling.LANCZOS).convert("RGBA")


def build_item_glyph(button_atlas: Image.Image, item: dict) -> Image.Image:
    if item["button_path"]:
        return build_glyph(button_atlas, button_path=item["button_path"])
    return build_glyph(button_atlas, *item["button_cell"])


def make_cell(glyph: Image.Image, size: tuple[int, int]) -> Image.Image:
    width, height = size
    if width < 16 or height < 16:
        raise ValueError(f"Font cell too small for 16x16 resource glyph: {size}")
    # Keep empty pixels transparent black; magenta is reserved for the atlas frame.
    cell = Image.new("RGBA", size, (0, 0, 0, 0))
    cell.alpha_composite(glyph, ((width - 16) // 2, (height - 16) // 2))
    return cell


def tga_layout(raw: bytes, filename: str) -> tuple[int, int, int, int]:
    if len(raw) < 18 or raw[2] != 2 or raw[1] != 0 or raw[16] != 32:
        raise ValueError(f"Expected uncompressed 32-bit true-color TGA: {filename}")
    width, height = struct.unpack_from("<HH", raw, 12)
    pixel_offset = 18 + raw[0]
    if pixel_offset + width * height * 4 > len(raw):
        raise ValueError(f"Truncated TGA pixel data: {filename}")
    return width, height, pixel_offset, raw[17]


def raw_pixel_offset(
    x: int, y: int, width: int, height: int, pixel_offset: int, descriptor: int
) -> int:
    stored_x = width - 1 - x if descriptor & 0x10 else x
    stored_y = y if descriptor & 0x20 else height - 1 - y
    return pixel_offset + (stored_y * width + stored_x) * 4


def patch_cell_bytes(
    raw: bytearray,
    cell_box: tuple[int, int, int, int],
    cell_image: Image.Image,
    width: int,
    height: int,
    pixel_offset: int,
    descriptor: int,
) -> set[int]:
    x0, y0, x1, y1 = cell_box
    if cell_image.size != (x1 - x0 + 1, y1 - y0 + 1):
        raise ValueError(f"Cell replacement size mismatch: {cell_image.size} vs {cell_box}")
    allowed: set[int] = set()
    source = cell_image.load()
    for y in range(cell_image.height):
        for x in range(cell_image.width):
            offset = raw_pixel_offset(x0 + x, y0 + y, width, height, pixel_offset, descriptor)
            red, green, blue, alpha = source[x, y]
            raw[offset:offset + 4] = bytes((blue, green, red, alpha))
            allowed.update(range(offset, offset + 4))
    return allowed


def validate_raw_pixel_mapping(raw: bytes, image: Image.Image, filename: str) -> None:
    width, height, pixel_offset, descriptor = tga_layout(raw, filename)
    for x, y in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1), (704, 135)):
        offset = raw_pixel_offset(x, y, width, height, pixel_offset, descriptor)
        blue, green, red, alpha = raw[offset:offset + 4]
        if image.getpixel((x, y)) != (red, green, blue, alpha):
            raise ValueError(f"TGA byte orientation/channel validation failed for {filename} at {x},{y}")


def make_preview(glyphs: dict[int, dict], sprites: dict[int, Image.Image]) -> Path:
    output = SOURCE_DIR / "Bonus_Resource_Glyphs_500-548_QA.png"
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    label_font = ImageFont.truetype(str(font_path), 14) if font_path.exists() else ImageFont.load_default()
    canvas = Image.new("RGB", (7 * 174, 7 * 174), (8, 18, 11))
    draw = ImageDraw.Draw(canvas)
    for number, codepoint in enumerate(range(BONUS_CHAR_BASE, BONUS_CHAR_BASE + 49)):
        x, y = (number % 7) * 174, (number // 7) * 174
        draw.text((x + 2, y + 2), str(codepoint), font=label_font, fill=(255, 255, 255))
        if codepoint not in sprites:
            draw.text((x + 3, y + 55), "UNUSED", font=label_font, fill=(150, 240, 160))
            continue
        item = next(value for value in glyphs.values() if value["codepoint"] == codepoint)
        icon = sprites[codepoint]
        for position, scale in (((x + 3, y + 24), 5), ((x + 94, y + 28), 4)):
            preview = icon.resize((16 * scale, 16 * scale), Image.Resampling.NEAREST)
            background = Image.new("RGBA", preview.size, GAME_BACKGROUND)
            background.alpha_composite(preview)
            canvas.paste(background.convert("RGB"), position)
        title = ", ".join(name.replace("BONUS_", "") for name in item["bonus_types"])
        draw.text((x + 2, y + 112), title[:22], font=label_font, fill=(150, 240, 160))
        source_label = f"button {item['button_cell'][0]},{item['button_cell'][1]}" if item["button_cell"] else Path(item["button_path"]).name
        draw.text((x + 2, y + 132), source_label[:24], font=label_font, fill=(230, 210, 120))
    canvas.save(output)
    return output


def make_atlas_preview(glyphs: dict[int, dict]) -> Path:
    """Render actual small/large atlas cells beside the source glyph for QA."""
    output = SOURCE_DIR / "Bonus_Resource_Glyphs_500-548_Atlas_Actual_QA.png"
    label_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    title_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
    button_atlas = Image.open(BUTTON_ATLAS_PATH).convert("RGBA")
    font_images = {
        filename: Image.open(FONT_DIR / filename).convert("RGBA")
        for filename in GAMEFONT_FILES
    }
    font_cells = {
        filename: scan_font_cells(image)
        for filename, image in font_images.items()
    }
    sprites = {
        item["codepoint"]: build_item_glyph(button_atlas, item)
        for item in glyphs.values()
    }
    by_codepoint = {item["codepoint"]: item for item in glyphs.values()}
    tile_width, tile_height = 184, 116
    canvas = Image.new("RGB", (7 * tile_width, 7 * tile_height), GAME_BACKGROUND[:3])
    draw = ImageDraw.Draw(canvas)
    for i, codepoint in enumerate(range(BONUS_CHAR_BASE, BONUS_CHAR_BASE + 49)):
        x, y = (i % 7) * tile_width, (i // 7) * tile_height
        item = by_codepoint.get(codepoint)
        title = item["bonus_types"][0].removeprefix("BONUS_") if item else "UNUSED"
        if item is not None and len(item["bonus_types"]) > 1:
            title += f" +{len(item['bonus_types']) - 1}"
        draw.text((x + 3, y + 2), f"{codepoint}  {title}", font=title_font, fill=(235, 245, 235))
        for col, filename, label in (
            (0, "GameFont_75.tga", "Small"),
            (1, "GameFont.tga", "Large"),
        ):
            ordinal = font_cell_ordinal(filename, codepoint)
            box = font_cells[filename][ordinal]
            crop = font_images[filename].crop((box[0], box[1], box[2] + 1, box[3] + 1))
            crop.thumbnail((48, 48), Image.Resampling.NEAREST)
            preview = Image.new("RGBA", (48, 48), GAME_BACKGROUND)
            preview.alpha_composite(crop, ((48 - crop.width) // 2, (48 - crop.height) // 2))
            canvas.paste(preview.convert("RGB"), (x + 7 + col * 54, y + 23))
            draw.text((x + 13 + col * 54, y + 75), label, font=label_font, fill=(170, 210, 180))
        if item is not None:
            preview = Image.new("RGBA", (48, 48), GAME_BACKGROUND)
            preview.alpha_composite(sprites[codepoint].resize((48, 48), Image.Resampling.NEAREST))
            canvas.paste(preview.convert("RGB"), (x + 115, y + 23))
            draw.text((x + 120, y + 75), "Source", font=label_font, fill=(230, 210, 120))
            source_label = f"button atlas {item['button_cell'][0]},{item['button_cell'][1]}" if item["button_cell"] else Path(item["button_path"]).name
            draw.text((x + 3, y + 96), source_label[:28], font=label_font, fill=(230, 210, 120))
        else:
            draw.text((x + 115, y + 75), "No bonus", font=label_font, fill=(160, 180, 160))
    canvas.save(output)
    return output


def create_artifacts(
    glyphs: dict[int, dict],
    bonus_types: list[dict],
    sprites: dict[int, Image.Image],
    cells_by_file: dict[str, tuple[Image.Image, list[tuple[int, int, int, int]]]],
) -> None:
    generated_dir = SOURCE_DIR / "GeneratedGlyphs"
    generated_dir.mkdir(parents=True, exist_ok=True)
    for font_index, item in sorted(glyphs.items()):
        codepoint = item["codepoint"]
        name = item["bonus_types"][0].replace("BONUS_", "")
        sprites[codepoint].save(generated_dir / f"Glyph_{codepoint}_{name}.png")

    manifest = {
        "mod": "FTTW-R Test",
        "source_atlas": "Assets/Art/Interface/Buttons/BonusResources/BonusButtonArt/*_64.dds",
        "font_codepoint_base": BONUS_CHAR_BASE,
        "cell_sequence_offsets_by_file": {
            filename: [
                {"from_codepoint": start, "offset": offset}
                for start, offset in offsets
            ]
            for filename, offsets in CODEPOINT_TO_CELL_OFFSETS.items()
        },
        "large_atlas_extra_codepoints": list(LARGE_ATLAS_EXTRA_CODEPOINTS),
        "unique_glyph_count": len(glyphs),
        "bonus_type_count": len(bonus_types),
        "unused_font_indices_preserved": [],
        "glyphs": [],
    }
    for font_index, item in sorted(glyphs.items()):
        codepoint = item["codepoint"]
        large_ordinal = font_cell_ordinal("GameFont.tga", codepoint)
        small_ordinal = font_cell_ordinal("GameFont_75.tga", codepoint)
        large_box = cells_by_file["GameFont.tga"][1][large_ordinal]
        small_box = cells_by_file["GameFont_75.tga"][1][small_ordinal]
        manifest["glyphs"].append({
            "codepoint": codepoint,
            "font_button_index": font_index,
            "bonus_types": item["bonus_types"],
            "art_types": item["art_types"],
            "button_atlas_cell_1_based": list(item["button_cell"]) if item["button_cell"] else None,
            "button_source_path": item["button_path"] or None,
            "gamefont_cell_interior": [large_box[0], large_box[1], large_box[2] - large_box[0] + 1, large_box[3] - large_box[1] + 1],
            "gamefont_75_cell_interior": [small_box[0], small_box[1], small_box[2] - small_box[0] + 1, small_box[3] - small_box[1] + 1],
        })
    (SOURCE_DIR / "Bonus_Resource_Glyph_Mapping.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    preview_path = make_preview(glyphs, sprites)
    print(f"Preview: {preview_path}")


def integrate(glyphs: dict[int, dict], sprites: dict[int, Image.Image], slots) -> dict[str, dict]:
    candidates: dict[str, dict] = {}
    for filename in GAMEFONT_FILES:
        path = FONT_DIR / filename
        original = path.read_bytes()
        image, cells = slots[filename]
        width, height, pixel_offset, descriptor = tga_layout(original, filename)
        validate_raw_pixel_mapping(original, image, filename)
        candidate = bytearray(original)
        allowed_bytes: set[int] = set()
        target_boxes = []

        if filename in PREVIOUS_MAPPING_BASELINES:
            baseline_name, expected_sha256 = PREVIOUS_MAPPING_BASELINES[filename]
            baseline_path = SOURCE_DIR / "AtlasBackups" / baseline_name
            baseline_raw = baseline_path.read_bytes()
            if sha256(baseline_raw) != expected_sha256:
                raise ValueError(f"Unexpected pre-edit atlas baseline: {baseline_path}")
            baseline_image = Image.open(baseline_path).convert("RGBA")
            baseline_cells = scan_font_cells(baseline_image)
            if baseline_cells != cells:
                raise ValueError(f"{filename} framed-cell sequence differs from its pre-edit baseline")
            for codepoint in PREVIOUS_MAPPING_RESTORE_CODEPOINTS:
                ordinal = font_cell_ordinal(filename, codepoint)
                box = cells[ordinal]
                old_cell = baseline_image.crop((box[0], box[1], box[2] + 1, box[3] + 1))
                allowed_bytes |= patch_cell_bytes(
                    candidate, box, old_cell, width, height, pixel_offset, descriptor
                )

        for font_index, item in sorted(glyphs.items()):
            codepoint = item["codepoint"]
            ordinal = font_cell_ordinal(filename, codepoint)
            box = cells[ordinal]
            cell_size = (box[2] - box[0] + 1, box[3] - box[1] + 1)
            expected_size = (21, 20) if filename == "GameFont.tga" else (16, 16)
            if cell_size != expected_size:
                raise ValueError(f"Unexpected cell size for {filename} codepoint {codepoint}: {cell_size}")
            cell_image = make_cell(sprites[codepoint], cell_size)
            allowed_bytes |= patch_cell_bytes(
                candidate, box, cell_image, width, height, pixel_offset, descriptor
            )
            target_boxes.append(box)

        if candidate[:pixel_offset] != original[:pixel_offset] or candidate[-26:] != original[-26:]:
            raise ValueError(f"TGA header/footer changed while preparing {filename}")
        differences = {i for i, (before, after) in enumerate(zip(original, candidate)) if before != after}
        if not differences.issubset(allowed_bytes):
            raise ValueError(f"Unexpected bytes changed outside assigned glyph interiors in {filename}")

        candidate_path = SOURCE_DIR / f"{filename[:-4]}_BonusResources_Candidate.tga"
        candidate_path.write_bytes(candidate)
        candidate_image = Image.open(candidate_path).convert("RGBA")
        candidate_cells = scan_font_cells(candidate_image)
        if candidate_cells != cells:
            raise ValueError(f"The framed glyph sequence shifted while preparing {filename}")
        for box in target_boxes:
            crop = candidate_image.crop((box[0], box[1], box[2] + 1, box[3] + 1))
            if crop.getbbox() is None:
                raise ValueError(f"Empty glyph cell after integration in {filename}: {box}")
        validate_raw_pixel_mapping(candidate, candidate_image, filename)
        candidates[filename] = {
            "path": path,
            "original": original,
            "candidate": bytes(candidate),
            "candidate_path": candidate_path,
            "changed_bytes": len(differences),
            "allowed_boxes": target_boxes,
        }

    backup_dir = SOURCE_DIR / "AtlasBackups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backups = {}
    for filename, data in candidates.items():
        backup = backup_dir / f"BonusResources_Before_Integration_{stamp}_{filename}"
        if backup.exists():
            raise FileExistsError(f"Refusing to overwrite atlas backup: {backup}")
        shutil.copy2(data["path"], backup)
        if backup.read_bytes() != data["original"]:
            raise IOError(f"Backup verification failed: {backup}")
        backups[filename] = backup

    applied = []
    try:
        for filename, data in candidates.items():
            applied.append(filename)
            data["path"].write_bytes(data["candidate"])
    except Exception:
        for filename in applied:
            candidates[filename]["path"].write_bytes(candidates[filename]["original"])
        raise

    result = {}
    for filename, data in candidates.items():
        final_bytes = data["path"].read_bytes()
        if final_bytes != data["candidate"]:
            raise IOError(f"Final atlas verification failed: {filename}")
        result[filename] = {
            "sha256_before": sha256(data["original"]),
            "sha256_after": sha256(final_bytes),
            "backup": str(backups[filename]),
            "changed_bytes": data["changed_bytes"],
        }
        data["candidate_path"].unlink()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-only", action="store_true", help="Build source glyphs and QA preview without modifying GameFont files")
    args = parser.parse_args()

    glyphs, bonus_types = parse_bonus_mapping()
    slots = load_slots()
    button_atlas = Image.open(BUTTON_ATLAS_PATH).convert("RGBA")
    if button_atlas.size != (512, 1024):
        raise ValueError(f"Unexpected button atlas dimensions: {button_atlas.size}")

    sprites: dict[int, Image.Image] = {}
    for font_index, item in sorted(glyphs.items()):
        codepoint = item["codepoint"]
        sprite = build_item_glyph(button_atlas, item)
        if sprite.getbbox() is None:
            raise ValueError(f"Button cell produced an empty glyph: codepoint {codepoint}")
        sprites[codepoint] = sprite

    create_artifacts(glyphs, bonus_types, sprites, slots)
    if args.preview_only:
        print(f"Preview-only: mapped {len(bonus_types)} bonus types to {len(glyphs)} unique glyphs; atlases unchanged.")
        return

    results = integrate(glyphs, sprites, slots)
    print(f"Actual atlas QA: {make_atlas_preview(glyphs)}")
    print(json.dumps(results, indent=2))
    print("Integrated only the 49 assigned bonus glyph interiors across CP500-548.")


if __name__ == "__main__":
    main()
