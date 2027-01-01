"""Extract active FTTW-R bonus button objects without atlas frames or opaque backdrops."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import bpy

SOURCE_DIR = Path(__file__).resolve().parent
MOD_DIR = SOURCE_DIR.parents[5]
BONUS_XML = MOD_DIR / "Assets" / "XML" / "Terrain" / "CIV4BonusInfos.xml"
ART_XML = MOD_DIR / "Assets" / "XML" / "Art" / "CIV4ArtDefines_Bonus.xml"
ATLAS_PATH = MOD_DIR / "Assets" / "Art" / "Interface" / "Buttons" / "Unit_Resource_Atlas.dds"
SOURCE_PNG_DIR = SOURCE_DIR / "BonusButtonSourcePNGs"
MANIFEST_PATH = SOURCE_DIR / "BonusButtonSourceManifest.json"
GENERATED_BUTTON_PREFIX = "Art/Interface/Buttons/BonusResources/BonusButtonArt/"


def local_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def child_text(element: ET.Element, name: str) -> str:
    for child in element:
        if local_name(child) == name and child.text:
            return child.text.strip()
    return ""


def art_info_map(root: ET.Element) -> dict[str, ET.Element]:
    return {
        child_text(info, "Type"): info
        for info in root.iter()
        if local_name(info) == "BonusArtInfo"
    }


def image_pixels(image) -> tuple[int, int, list[float]]:
    return int(image.size[0]), int(image.size[1]), list(image.pixels[:])


def remove_tile_frame(pixels: list[float]) -> list[float]:
    """Keep the 48x48 inner tile on a transparent 64x64 canvas."""
    result = [0.0] * (64 * 64 * 4)
    for y in range(8, 56):
        for x in range(8, 56):
            start = (y * 64 + x) * 4
            result[start:start + 4] = pixels[start:start + 4]
    return result


def remove_liberty_background(pixels: list[float]) -> tuple[list[float], int]:
    """Key out the blue-gray sky and gold scene backdrop behind Liberty Prime."""
    result = list(pixels)
    removed = 0
    for offset in range(0, len(result), 4):
        r = int(round(result[offset] * 255))
        g = int(round(result[offset + 1] * 255))
        b = int(round(result[offset + 2] * 255))
        a = result[offset + 3]
        sky = b - r >= 16 and g - r >= 6 and b >= 140
        gold = r - g >= 7 and g - b >= 22 and 80 <= r <= 180 and g <= 155 and b <= 100
        if a > 0 and (sky or gold):
            result[offset + 3] = 0.0
            removed += 1
    return result, removed


def save_rgba_png(name: str, pixels: list[float], path: Path) -> None:
    image = bpy.data.images.new(name, width=64, height=64, alpha=True)
    image.pixels.foreach_set(pixels)
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def main() -> None:
    bonus_root = ET.parse(BONUS_XML).getroot()
    current_art_infos = art_info_map(ET.parse(ART_XML).getroot())

    active: dict[str, list[str]] = {}
    for info in bonus_root.iter():
        if local_name(info) != "BonusInfo":
            continue
        bonus_type = child_text(info, "Type")
        art_type = child_text(info, "ArtDefineTag")
        if art_type not in current_art_infos:
            raise ValueError(f"Missing bonus art definition: {bonus_type} -> {art_type}")
        active.setdefault(art_type, []).append(bonus_type)

    previous_manifest = {}
    if MANIFEST_PATH.is_file():
        try:
            previous_manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous_manifest = {}
    previous_entries = {
        entry["art_type"]: entry
        for entry in previous_manifest.get("entries", [])
        if "art_type" in entry
    }

    source_art_infos = current_art_infos
    source_art_xml = ART_XML
    backup_dir = MOD_DIR / "_CodexBackups"
    backup_candidates = sorted(
        backup_dir.glob("BonusResourceButtons-*/CIV4ArtDefines_Bonus.xml"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    for candidate in backup_candidates:
        candidate_infos = art_info_map(ET.parse(candidate).getroot())
        if not all(art_type in candidate_infos for art_type in active):
            continue
        candidate_buttons = [child_text(candidate_infos[art_type], "Button") for art_type in active]
        if any(not button.replace("\\", "/").startswith(GENERATED_BUTTON_PREFIX) for button in candidate_buttons):
            source_art_infos = candidate_infos
            source_art_xml = candidate
            break

    SOURCE_PNG_DIR.mkdir(parents=True, exist_ok=True)
    atlas = bpy.data.images.load(str(ATLAS_PATH), check_existing=False)
    atlas_width, atlas_height, atlas_pixels = image_pixels(atlas)
    if (atlas_width, atlas_height) != (512, 1024):
        raise ValueError(f"Unexpected Unit_Resource_Atlas dimensions: {(atlas_width, atlas_height)}")

    manifest = {
        "mod": "FTTW-R Test",
        "source_atlas": "Assets/Art/Interface/Buttons/Unit_Resource_Atlas.dds",
        "source_art_xml": str(source_art_xml.relative_to(MOD_DIR)).replace("\\", "/"),
        "active_bonus_type_count": sum(len(types) for types in active.values()),
        "active_art_type_count": len(active),
        "tile_frame_crop_pixels": [8, 8, 56, 56],
        "background_removal": {
            "ART_DEF_BONUS_LIBERTY_PRIME_CORE": "blue-gray sky and gold backdrop color key",
        },
        "entries": [],
    }

    for art_type in sorted(active):
        info = source_art_infos[art_type]
        button = child_text(info, "Button")
        fields = [field.strip() for field in button.split(",")]
        suffix = art_type.removeprefix("ART_DEF_BONUS_")
        stem = f"BONUS_{suffix}"
        source_png = SOURCE_PNG_DIR / f"{stem}_Source.png"
        direct_path = ""
        cell = None
        source_kind = ""
        removed_background_pixels = 0
        reuse_clean_source = False

        if len(fields) == 1 and fields[0].replace("\\", "/").startswith(GENERATED_BUTTON_PREFIX):
            previous = previous_entries.get(art_type, {})
            prior_cell = previous.get("source_cell_1_based")
            prior_path = previous.get("source_button_path", "")
            if prior_cell:
                cell = [int(prior_cell[0]), int(prior_cell[1])]
                source_kind = "atlas"
            elif prior_path and not prior_path.replace("\\", "/").startswith(GENERATED_BUTTON_PREFIX):
                direct_path = prior_path
                source_kind = "direct"
            elif source_png.is_file():
                source = bpy.data.images.load(str(source_png), check_existing=False)
                width, height, pixels = image_pixels(source)
                bpy.data.images.remove(source)
                if (width, height) != (64, 64):
                    raise ValueError(f"Expected a saved 64x64 clean source for {art_type}; got {(width, height)}")
                source_kind = "saved_clean_source"
                reuse_clean_source = True
            else:
                raise ValueError(f"Cannot recover the original source for already-wired art type {art_type}.")
        elif len(fields) >= 5 and fields[-3].replace("\\", "/") == "Art/Interface/Buttons/Unit_Resource_Atlas.dds":
            cell = [int(fields[-2]), int(fields[-1])]
            source_kind = "atlas"
        else:
            direct_path = fields[0] if len(fields) == 1 else fields[-1]
            if not direct_path.lower().endswith(".dds"):
                raise ValueError(f"Unsupported button source for {art_type}: {button!r}")
            source_kind = "direct"

        if not reuse_clean_source:
            if source_kind == "atlas":
                column, row = cell
                if not (1 <= column <= 8 and 1 <= row <= 16):
                    raise ValueError(f"Out-of-range atlas cell for {art_type}: {column},{row}")
                left = (column - 1) * 64
                bottom = (16 - row) * 64
                tile = [
                    atlas_pixels[((bottom + y) * atlas_width + left + x) * 4 + channel]
                    for y in range(64)
                    for x in range(64)
                    for channel in range(4)
                ]
                direct_path = "Art/Interface/Buttons/Unit_Resource_Atlas.dds"
            elif source_kind == "direct":
                source_file = MOD_DIR / "Assets" / Path(direct_path.replace("\\", "/"))
                if not source_file.is_file():
                    raise FileNotFoundError(f"Missing direct button source for {art_type}: {source_file}")
                direct_image = bpy.data.images.load(str(source_file), check_existing=False)
                width, height, tile = image_pixels(direct_image)
                bpy.data.images.remove(direct_image)
                if (width, height) != (64, 64):
                    raise ValueError(f"Expected a 64x64 direct button source for {art_type}; got {(width, height)}")
            pixels = remove_tile_frame(tile)
            if art_type == "ART_DEF_BONUS_LIBERTY_PRIME_CORE":
                pixels, removed_background_pixels = remove_liberty_background(pixels)
            save_rgba_png(f"{stem}_Source", pixels, source_png)

        manifest["entries"].append({
            "art_type": art_type,
            "bonus_types": active[art_type],
            "source_kind": source_kind,
            "source_cell_1_based": cell,
            "source_button_path": direct_path or "Art/Interface/Buttons/Unit_Resource_Atlas.dds",
            "background_pixels_removed": removed_background_pixels,
            "source_png": str(source_png.relative_to(MOD_DIR)).replace("\\", "/"),
            "stem": stem,
        })

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(
        f"Extracted {manifest['active_art_type_count']} active bonus art sources "
        f"for {manifest['active_bonus_type_count']} bonus types with transparent backgrounds."
    )
    print(f"Source mapping: {manifest['source_art_xml']}")
    print(f"Manifest: {MANIFEST_PATH}")


main()

