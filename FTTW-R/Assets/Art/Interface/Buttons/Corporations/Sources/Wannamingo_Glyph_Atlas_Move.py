"""Move the existing Wannamingo glyph pair into the assigned corporation slots.

This is a bounded TGA pixel edit for FTTW-R Test. It does not change XML,
runtime font assignments, atlas markers, or the main FTTW-R installation.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw


SOURCE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SOURCE_DIR.parents[4]
FONT_DIR = ASSETS_DIR / "Res" / "Fonts"
BACKUP_DIR = SOURCE_DIR / "AtlasBackups"
DATE = "20261008"
TRANSPARENT = (255, 0, 255, 0)
GAME_BACKGROUND = (4, 15, 8, 255)

ATLAS_LAYOUTS = {
    "GameFont.tga": {
        "size": (2048, 540),
        "cell_size": (21, 20),
        "source": ((176, 201), (198, 201)),  # IDs 609/610, normal/HQ
        "target": ((660, 135), (682, 135)),  # IDs 355/356, normal/HQ
    },
    "GameFont_75.tga": {
        "size": (2048, 460),
        "cell_size": (16, 16),
        "source": ((136, 158), (153, 158)),  # IDs 609/610, normal/HQ
        "target": ((510, 107), (527, 107)),  # IDs 355/356, normal/HQ
    },
}


def _backup_path(filename: str) -> Path:
    stem = Path(filename).stem
    return BACKUP_DIR / f"Wannamingo_GlyphMove_Before_Integration_{DATE}_{stem}.tga"


def _raw_pixel(raw: bytes | bytearray, width: int, height: int, x: int, y: int):
    offset = 18 + ((height - 1 - y) * width + x) * 4
    blue, green, red, alpha = raw[offset : offset + 4]
    return (red, green, blue, alpha)


def _pixel_offset(width: int, height: int, x: int, y: int) -> int:
    return 18 + ((height - 1 - y) * width + x) * 4


def _read_cell(image: Image.Image, origin: tuple[int, int], size: tuple[int, int]) -> Image.Image:
    x, y = origin
    width, height = size
    return image.crop((x, y, x + width, y + height))


def _write_cell(
    raw: bytearray,
    width: int,
    height: int,
    origin: tuple[int, int],
    cell: Image.Image,
) -> None:
    x0, y0 = origin
    cell_width, cell_height = cell.size
    pixels = cell.convert("RGBA").tobytes()
    for y in range(cell_height):
        for x in range(cell_width):
            red, green, blue, alpha = pixels[(y * cell_width + x) * 4 : (y * cell_width + x + 1) * 4]
            offset = _pixel_offset(width, height, x0 + x, y0 + y)
            raw[offset : offset + 4] = bytes((blue, green, red, alpha))


def _allowed_byte_offsets(width: int, height: int, layout: dict) -> set[int]:
    cell_width, cell_height = layout["cell_size"]
    allowed = set()
    for x0, y0 in layout["source"] + layout["target"]:
        for y in range(y0, y0 + cell_height):
            for x in range(x0, x0 + cell_width):
                offset = _pixel_offset(width, height, x, y)
                allowed.update(range(offset, offset + 4))
    return allowed


def _validate_tga(path: Path, expected_size: tuple[int, int]) -> tuple[Image.Image, bytearray]:
    raw = bytearray(path.read_bytes())
    if len(raw) < 18:
        raise ValueError(f"Truncated TGA: {path}")
    header = raw[:18]
    width = int.from_bytes(header[12:14], "little")
    height = int.from_bytes(header[14:16], "little")
    if header[0] != 0 or header[1] != 0 or header[2] != 2:
        raise ValueError(f"Expected uncompressed true-color TGA: {path}")
    if (width, height) != expected_size or header[16] != 32 or header[17] != 8:
        raise ValueError(f"Unexpected TGA dimensions/format: {path}")
    pixel_end = 18 + width * height * 4
    if len(raw) != pixel_end + 26 or raw[-18:] != b"TRUEVISION-XFILE.\x00":
        raise ValueError(f"Unexpected TGA payload/footer: {path}")
    image = Image.open(path).convert("RGBA")
    if image.size != expected_size:
        raise ValueError(f"Pillow decoded unexpected dimensions: {path}")
    # TGA descriptor 0x08 is bottom-origin; confirm that our raw pixel address
    # calculation agrees with Pillow before writing any atlas pixels.
    for x, y in ((0, 0), (width - 1, height - 1), (1, 1)):
        if _raw_pixel(raw, width, height, x, y) != image.getpixel((x, y)):
            raise ValueError(f"TGA origin/byte-order check failed: {path}")
    return image, raw


def _check_source_art(name: str, normal: Image.Image, headquarters: Image.Image) -> None:
    def counts(image: Image.Image) -> tuple[int, int, int]:
        green = white = gold = 0
        for red, g, blue, alpha in image.getdata():
            if alpha < 32:
                continue
            if g > 70 and g > red * 1.15 and g > blue * 0.9:
                green += 1
            if min(red, g, blue) > 175 and max(red, g, blue) - min(red, g, blue) < 75:
                white += 1
            if red > 170 and g > 110 and blue < 130:
                gold += 1
        return green, white, gold

    normal_counts = counts(normal)
    hq_counts = counts(headquarters)
    if normal_counts[0] < 8 or normal_counts[1] < 8 or normal_counts[2] > 1:
        raise ValueError(f"Unexpected Wannamingo normal glyph pixels in {name}: {normal_counts}")
    if hq_counts[0] < 8 or hq_counts[1] < 8 or hq_counts[2] < 2:
        raise ValueError(f"Unexpected Wannamingo HQ glyph pixels in {name}: {hq_counts}")


def _save_qa(source_cells: dict[str, tuple[Image.Image, Image.Image]], target_cells: dict[str, tuple[Image.Image, Image.Image]]) -> None:
    path = SOURCE_DIR / f"Wannamingo_GlyphMove_Atlas_QA_{DATE}.png"
    if path.exists():
        raise FileExistsError(path)
    canvas = Image.new("RGBA", (640, 188), GAME_BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.text((8, 5), "Original source cells 609/610", fill=(230, 238, 230, 255))
    draw.text((8, 99), "Moved target cells 355/356", fill=(230, 238, 230, 255))
    for row, collection in enumerate((source_cells, target_cells)):
        top = row * 94 + 25
        for col, name in enumerate(("GameFont.tga", "GameFont_75.tga")):
            normal, hq = collection[name]
            for variant, cell in enumerate((normal, hq)):
                x = 18 + col * 300 + variant * 128
                preview = Image.new("RGBA", cell.size, (0, 0, 0, 0))
                preview.alpha_composite(cell)
                preview = preview.resize((cell.width * 3, cell.height * 3), Image.Resampling.NEAREST)
                canvas.alpha_composite(preview, (x, top))
                label = ("large" if col == 0 else "small") + (" normal" if variant == 0 else " HQ")
                draw.text((x, top + 66), label, fill=(230, 238, 230, 255))
    canvas.convert("RGB").save(path)
    return path


def save_sequence_qa() -> Path:
    """Render both target-size runs with Hubologists and Talon as neighbors."""
    path = SOURCE_DIR / f"Wannamingo_Codepoints_353_358_QA_{DATE}.png"
    if path.exists():
        raise FileExistsError(path)

    positions = {
        "GameFont.tga": (
            ((616, 135), (638, 135), (660, 135), (682, 135), (704, 135), (726, 135)),
            (21, 20),
        ),
        "GameFont_75.tga": (
            ((476, 107), (493, 107), (510, 107), (527, 107), (544, 107), (561, 107)),
            (16, 16),
        ),
    }
    canvas = Image.new("RGBA", (590, 190), GAME_BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    for row, (filename, (cells, cell_size)) in enumerate(positions.items()):
        label_y = 4 if row == 0 else 98
        ids_y = 18 if row == 0 else 112
        glyph_y = 34 if row == 0 else 128
        draw.text((8, label_y), filename, fill=(230, 238, 230, 255))
        atlas = Image.open(FONT_DIR / filename).convert("RGBA")
        for index, (x0, y0) in enumerate(cells):
            displayed_id = 353 + index
            x = 15 + index * 95
            draw.text((x + 22, ids_y), str(displayed_id), fill=(230, 238, 230, 255))
            glyph = _read_cell(atlas, (x0, y0), cell_size)
            glyph = glyph.resize((glyph.width * 3, glyph.height * 3), Image.Resampling.NEAREST)
            canvas.alpha_composite(glyph, (x, glyph_y))
    canvas.convert("RGB").save(path)
    return path


def move_glyphs() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    qa_path = SOURCE_DIR / f"Wannamingo_GlyphMove_Atlas_QA_{DATE}.png"
    source_pngs = (
        SOURCE_DIR / f"Wannamingo_Glyph_Large_Normal_Source609_{DATE}.png",
        SOURCE_DIR / f"Wannamingo_Glyph_Large_HQ_Source610_{DATE}.png",
        SOURCE_DIR / f"Wannamingo_Glyph_Small_Normal_Source609_{DATE}.png",
        SOURCE_DIR / f"Wannamingo_Glyph_Small_HQ_Source610_{DATE}.png",
    )
    if qa_path.exists() or any(path.exists() for path in source_pngs):
        raise FileExistsError("A Wannamingo source/QA output already exists; refusing overwrite")

    states = {}
    for filename, layout in ATLAS_LAYOUTS.items():
        atlas_path = FONT_DIR / filename
        backup_path = _backup_path(filename)
        if backup_path.exists():
            raise FileExistsError(backup_path)
        image, raw = _validate_tga(atlas_path, layout["size"])
        cell_size = layout["cell_size"]
        normal_source = _read_cell(image, layout["source"][0], cell_size)
        hq_source = _read_cell(image, layout["source"][1], cell_size)
        _check_source_art(filename, normal_source, hq_source)
        states[filename] = {
            "path": atlas_path,
            "backup": backup_path,
            "layout": layout,
            "before_image": image,
            "before_raw": raw,
            "source_cells": (normal_source, hq_source),
        }

    # Preserve the current Test atlases byte-for-byte, including any valid
    # neighboring glyph edits already present in the working tree.
    for state in states.values():
        shutil.copy2(state["path"], state["backup"])

    source_qa = {}
    target_qa = {}
    try:
        for filename, state in states.items():
            layout = state["layout"]
            width, height = layout["size"]
            cell_size = layout["cell_size"]
            raw = bytearray(state["before_raw"])
            source_normal, source_hq = state["source_cells"]
            source_qa[filename] = (source_normal.copy(), source_hq.copy())

            _write_cell(raw, width, height, layout["target"][0], source_normal)
            _write_cell(raw, width, height, layout["target"][1], source_hq)
            blank = Image.new("RGBA", cell_size, TRANSPARENT)
            _write_cell(raw, width, height, layout["source"][0], blank)
            _write_cell(raw, width, height, layout["source"][1], blank)

            allowed = _allowed_byte_offsets(width, height, layout)
            changed = {i for i, (old, new) in enumerate(zip(state["before_raw"], raw)) if old != new}
            if not changed or not changed.issubset(allowed):
                raise AssertionError(f"Unexpected pixel-diff area in {filename}")
            state["path"].write_bytes(raw)

            after_image, after_raw = _validate_tga(state["path"], layout["size"])
            if len(after_raw) != len(state["before_raw"]):
                raise AssertionError(f"TGA file size changed: {filename}")
            for idx, (old, new) in enumerate(zip(state["before_raw"], after_raw)):
                if old != new and idx not in allowed:
                    raise AssertionError(f"Unexpected byte change at {idx} in {filename}")
            for target, expected in zip(layout["target"], (source_normal, source_hq)):
                if _read_cell(after_image, target, cell_size).tobytes() != expected.tobytes():
                    raise AssertionError(f"Moved target glyph does not match source in {filename}")
            for source in layout["source"]:
                if any(pixel != TRANSPARENT for pixel in _read_cell(after_image, source, cell_size).getdata()):
                    raise AssertionError(f"Old source glyph was not cleared in {filename}")
            target_qa[filename] = tuple(
                _read_cell(after_image, target, cell_size)
                for target in layout["target"]
            )

        for i, (filename, state) in enumerate(states.items()):
            for suffix, image in zip(("Normal", "HQ"), state["source_cells"]):
                image.save(source_pngs[i * 2 + (0 if suffix == "Normal" else 1)])
        qa_path = _save_qa(source_qa, target_qa)
        sequence_qa_path = save_sequence_qa()
    except Exception:
        # The pre-edit atlas snapshots remain available for a precise recovery.
        raise

    print("Wannamingo glyph pair moved in FTTW-R Test only.")
    for state in states.values():
        print(f"Backup: {state['backup']}")
        print(f"Updated: {state['path']}")
    print(f"Source glyph PNGs: {', '.join(str(path) for path in source_pngs)}")
    print(f"QA preview: {qa_path}")
    print(f"Neighbor sequence preview: {sequence_qa_path}")


if __name__ == "__main__":
    move_glyphs()
