"""Create and integrate the Nuka Cola corporation button assets in FTTW-R Test.

This renderer preserves the user-supplied wordmark, replaces only glyph IDs
359/360 in the two GameFont atlases, and writes separate corporation and
executive UI buttons. It does not modify main FTTW-R or unit model textures.
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from IguanaBobsBites_Art_Renderer import encode_dxt3


SOURCE_DIR = Path(__file__).resolve().parent
BUTTON_DIR = SOURCE_DIR.parent
ASSETS_DIR = SOURCE_DIR.parents[4]
FONT_DIR = ASSETS_DIR / "Res" / "Fonts"
BACKUP_DIR = SOURCE_DIR / "AtlasBackups"
WORDMARK_PATH = SOURCE_DIR / "NukaCola_Reference_Wordmark_20261008.webp"
EXECUTIVE_TEMPLATE = SOURCE_DIR / "VinnieAncientWonders_Executive_Button_Source_1305x1206.png"
CORPORATION_BUTTON = BUTTON_DIR / "NewClassicNukaCola.dds"
EXECUTIVE_BUTTON = ASSETS_DIR / "Art" / "Interface" / "Buttons" / "Units" / "NewClassicNukaColaExecutive.dds"
DATE = "20261008"

NUKA_RED = (231, 12, 17, 255)
DARK_RED = (117, 5, 10, 255)
CREAM = (255, 247, 226, 255)
HQ_GOLD = (255, 218, 66, 255)
GAME_BACKGROUND = (4, 15, 8, 255)

ATLAS_LAYOUTS = {
    "GameFont.tga": {
        "size": (2048, 540),
        "cell_size": (21, 20),
        "cells": (
            ("NukaCola_Glyph_Large_Normal_16x20.png", (748, 135), (2, 0)),
            ("NukaCola_Glyph_Large_HQ_16x20.png", (770, 135), (2, 0)),
        ),
    },
    "GameFont_75.tga": {
        "size": (2048, 460),
        "cell_size": (16, 16),
        "cells": (
            ("NukaCola_Glyph_Small_Normal_16x16.png", (578, 107), (0, 0)),
            ("NukaCola_Glyph_Small_HQ_16x16.png", (595, 107), (0, 0)),
        ),
    },
}

SEQUENCE_CELLS = {
    "GameFont.tga": (
        ((704, 135), (726, 135), (748, 135), (770, 135), (792, 135), (814, 135)),
        (21, 20),
        4,
    ),
    "GameFont_75.tga": (
        ((544, 107), (561, 107), (578, 107), (595, 107), (612, 107), (629, 107)),
        (16, 16),
        5,
    ),
}


def _reference_mask(image: Image.Image) -> Image.Image:
    """Extract white ink from the supplied flat red-background wordmark."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    background = np.asarray((231.0, 12.0, 17.0), dtype=np.float32)
    white = np.asarray((255.0, 255.0, 255.0), dtype=np.float32)
    direction = white - background
    projection = ((rgb - background) * direction).sum(axis=2) / float((direction * direction).sum())
    alpha = np.clip(projection * 255.0, 0, 255).astype(np.uint8)
    alpha[alpha < 7] = 0
    return Image.fromarray(alpha, "L")


def _white_ink(mask: Image.Image) -> Image.Image:
    output = Image.new("RGBA", mask.size, (255, 255, 255, 0))
    output.putalpha(mask)
    return output


def _crop_masked(image: Image.Image, mask: Image.Image, box, padding: int) -> Image.Image:
    cropped = _white_ink(mask.crop(box))
    alpha = cropped.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value >= 12 else 0).getbbox()
    if bbox is None:
        raise ValueError("Reference crop contains no white wordmark pixels")
    left = max(0, bbox[0] - padding)
    top = max(0, bbox[1] - padding)
    right = min(cropped.width, bbox[2] + padding)
    bottom = min(cropped.height, bbox[3] + padding)
    return cropped.crop((left, top, right, bottom))


def _fit(image: Image.Image, bounds: tuple[int, int], allow_upscale: bool = True) -> Image.Image:
    scale = min(bounds[0] / image.width, bounds[1] / image.height)
    if not allow_upscale:
        scale = min(1.0, scale)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return image.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")


def _load_wordmark_and_n() -> tuple[Image.Image, Image.Image]:
    if not WORDMARK_PATH.is_file():
        raise FileNotFoundError(WORDMARK_PATH)
    reference = Image.open(WORDMARK_PATH).convert("RGB")
    mask = _reference_mask(reference)
    wordmark = _crop_masked(reference, mask, (0, 0, reference.width, reference.height), 14)

    # Isolate the broad central capital N, dropping the entry loop and the
    # attached lowercase u. This keeps the custom script character recognizable
    # at 16 pixels instead of turning the glyph into a cluster of flourishes.
    n_mask = mask.crop((220, 70, 355, 335))
    n_alpha = np.asarray(n_mask, dtype=np.uint8).copy()
    yy, xx = np.indices(n_alpha.shape)
    n_alpha[(xx + 220 >= 328) & (yy + 70 >= 185)] = 0
    n = _white_ink(Image.fromarray(n_alpha, "L"))
    bbox = n.getchannel("A").point(lambda value: 255 if value >= 12 else 0).getbbox()
    if bbox is None:
        raise ValueError("Could not isolate the Nuka Cola capital N")
    n = n.crop((max(0, bbox[0] - 2), max(0, bbox[1] - 2),
                min(n.width, bbox[2] + 2), min(n.height, bbox[3] + 2)))
    return wordmark, n


def _draw_star(draw: ImageDraw.ImageDraw, center, radius, fill, width, height, supersample):
    cx, cy = center
    points = []
    for index in range(10):
        angle = -math.pi / 2 + index * math.pi / 5
        point_radius = radius if index % 2 == 0 else radius * 0.46
        points.append((round((cx + math.cos(angle) * point_radius) * supersample),
                       round((cy + math.sin(angle) * point_radius) * supersample)))
    draw.polygon(points, fill=fill)


def render_glyph(width: int, height: int, n: Image.Image, headquarters: bool = False, supersample: int = 8):
    canvas = Image.new("RGBA", (width * supersample, height * supersample), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    diameter = min(width - 1.5, height - 1.5)
    left = (width - diameter) / 2
    top = (height - diameter) / 2
    box = tuple(round(value * supersample) for value in
                (left, top, left + diameter, top + diameter))
    draw.ellipse(box, fill=DARK_RED)
    inset = 0.9
    inner = tuple(round(value * supersample) for value in
                  (left + inset, top + inset, left + diameter - inset, top + diameter - inset))
    draw.ellipse(inner, fill=NUKA_RED)

    mark_size = (round(width * 0.62), round(height * (0.70 if height == 20 else 0.72)))
    mark = n.convert("RGBa").resize(mark_size, Image.Resampling.LANCZOS).convert("RGBA")
    x = (width * supersample - mark.width * supersample) // 2
    y = round((height - mark.height) * supersample / 2)
    canvas.alpha_composite(mark.resize((mark.width * supersample, mark.height * supersample),
                                       Image.Resampling.LANCZOS), (x, y))

    if headquarters:
        star = [(13.4, 1.6), (13.9, 2.6), (15.0, 2.75), (14.2, 3.55), (14.4, 4.7),
                (13.4, 4.15), (12.4, 4.7), (12.6, 3.55), (11.8, 2.75), (12.9, 2.6)]
        draw.polygon([(round(px * supersample), round(py * supersample)) for px, py in star],
                     fill=HQ_GOLD)
    return canvas.resize((width, height), Image.Resampling.LANCZOS)


def render_glyph_sources(n: Image.Image) -> None:
    sources = {
        "NukaCola_Glyph_Large_Normal_16x20.png": render_glyph(16, 20, n),
        "NukaCola_Glyph_Large_HQ_16x20.png": render_glyph(16, 20, n, True),
        "NukaCola_Glyph_Small_Normal_16x16.png": render_glyph(16, 16, n),
        "NukaCola_Glyph_Small_HQ_16x16.png": render_glyph(16, 16, n, True),
    }
    for filename, image in sources.items():
        image.save(SOURCE_DIR / filename)

    preview = Image.new("RGBA", (500, 172), GAME_BACKGROUND)
    draw = ImageDraw.Draw(preview)
    font = ImageFont.load_default()
    for index, (filename, image) in enumerate(sources.items()):
        scaled = image.resize((image.width * 6, image.height * 6), Image.Resampling.NEAREST)
        x = 12 + index * 122
        preview.alpha_composite(scaled, (x, 38))
        draw.text((x, 10), filename.replace("NukaCola_Glyph_", ""), fill=(213, 224, 214, 255), font=font)
    preview.save(SOURCE_DIR / "NukaCola_Glyph_Preview.png")


def _save_button(button: Image.Image, dds_path: Path, preview_path: Path, decode_path: Path, bg_path: Path) -> None:
    if button.size != (64, 64):
        raise ValueError(f"Expected a 64x64 UI button, got {button.size}")
    button.save(preview_path)
    dds_path.write_bytes(encode_dxt3(button))
    decoded = Image.open(dds_path).convert("RGBA")
    if decoded.size != (64, 64):
        raise AssertionError(f"Unexpected decoded DDS dimensions for {dds_path.name}: {decoded.size}")
    decoded.save(decode_path)
    enlarged = decoded.resize((512, 512), Image.Resampling.NEAREST)
    background = Image.new("RGBA", enlarged.size, GAME_BACKGROUND)
    background.alpha_composite(enlarged)
    background.convert("RGB").save(bg_path)


def render_corporation_button(wordmark: Image.Image) -> None:
    button = Image.new("RGBA", (64, 64), NUKA_RED)
    fitted = _fit(wordmark, (60, 53))
    button.alpha_composite(fitted, ((64 - fitted.width) // 2, (64 - fitted.height) // 2))
    button.resize((512, 512), Image.Resampling.NEAREST).save(
        SOURCE_DIR / "NewClassicNukaCola_Button_Source_512.png"
    )
    _save_button(
        button, CORPORATION_BUTTON,
        SOURCE_DIR / "NewClassicNukaCola_Button_Preview_64.png",
        SOURCE_DIR / "NewClassicNukaCola_Button_DDS_DecodeQA.png",
        SOURCE_DIR / "NewClassicNukaCola_Button_GameBackground_QA.png",
    )


def _render_briefcase_badge(n: Image.Image, size: tuple[int, int]) -> Image.Image:
    width, height = size
    supersample = 4
    canvas = Image.new("RGBA", (width * supersample, height * supersample), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    outer = (2 * supersample, 2 * supersample,
             (width - 2) * supersample, (height - 2) * supersample)
    draw.ellipse(outer, fill=CREAM)
    ring = (9 * supersample, 9 * supersample,
            (width - 9) * supersample, (height - 9) * supersample)
    draw.ellipse(ring, fill=DARK_RED)
    inner = (15 * supersample, 15 * supersample,
             (width - 15) * supersample, (height - 15) * supersample)
    draw.ellipse(inner, fill=NUKA_RED)
    badge = canvas.resize(size, Image.Resampling.LANCZOS)
    mark_size = (round(width * 0.47), round(height * 0.65))
    mark = n.convert("RGBa").resize(mark_size, Image.Resampling.LANCZOS).convert("RGBA")
    badge.alpha_composite(mark, ((width - mark.width) // 2, (height - mark.height) // 2))
    return badge


def render_executive_button(n: Image.Image) -> None:
    if not EXECUTIVE_TEMPLATE.is_file():
        raise FileNotFoundError(EXECUTIVE_TEMPLATE)
    source = Image.open(EXECUTIVE_TEMPLATE).convert("RGBA")
    if source.size != (1305, 1206):
        raise AssertionError(f"Unexpected executive template dimensions: {source.size}")

    # Replace only the briefcase badge; keep the portrait, frame, case, and
    # existing alpha untouched. The image button is distinct from the 3D NIF.
    badge_box = (267, 646, 675, 1025)
    width = badge_box[2] - badge_box[0]
    height = badge_box[3] - badge_box[1]
    badge = _render_briefcase_badge(n, (width, height))
    mask_large = Image.new("L", (width * 4, height * 4), 0)
    ImageDraw.Draw(mask_large).ellipse((12, 12, width * 4 - 12, height * 4 - 12), fill=255)
    mask = mask_large.resize((width, height), Image.Resampling.LANCZOS)
    source.paste(badge, badge_box[:2], mask)

    source.save(SOURCE_DIR / "NewClassicNukaCola_Executive_Button_Source_1305x1206.png")
    button = source.convert("RGBa").resize((64, 64), Image.Resampling.LANCZOS).convert("RGBA")
    _save_button(
        button, EXECUTIVE_BUTTON,
        SOURCE_DIR / "NewClassicNukaColaExecutive_Button_Preview_64.png",
        SOURCE_DIR / "NewClassicNukaColaExecutive_Button_DDS_DecodeQA.png",
        SOURCE_DIR / "NewClassicNukaColaExecutive_Button_GameBackground_QA.png",
    )


def _pixel_offset(width: int, height: int, x: int, y: int) -> int:
    return 18 + ((height - 1 - y) * width + x) * 4


def _allowed_byte_offsets(width: int, height: int, cells, cell_size) -> set[int]:
    cell_width, cell_height = cell_size
    allowed = set()
    for _, (x0, y0), _ in cells:
        for y in range(y0, y0 + cell_height):
            for x in range(x0, x0 + cell_width):
                offset = _pixel_offset(width, height, x, y)
                allowed.update(range(offset, offset + 4))
    return allowed


def _cell_image(filename: str, cell_size: tuple[int, int], source_offset: tuple[int, int]) -> Image.Image:
    glyph = Image.open(SOURCE_DIR / filename).convert("RGBA")
    expected = (16, 20) if cell_size == (21, 20) else cell_size
    if glyph.size != expected:
        raise AssertionError(f"Unexpected source glyph size for {filename}: {glyph.size}")
    cell = Image.new("RGBA", cell_size, (0, 0, 0, 0))
    cell.paste(glyph, source_offset)
    return cell


def _write_cell(raw: bytearray, width: int, height: int, origin: tuple[int, int], cell: Image.Image) -> None:
    x0, y0 = origin
    pixels = cell.convert("RGBA").tobytes()
    for y in range(cell.height):
        for x in range(cell.width):
            red, green, blue, alpha = pixels[(y * cell.width + x) * 4:(y * cell.width + x + 1) * 4]
            offset = _pixel_offset(width, height, x0 + x, y0 + y)
            raw[offset:offset + 4] = bytes((blue, green, red, alpha))


def write_glyph_atlases() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for filename, layout in ATLAS_LAYOUTS.items():
        path = FONT_DIR / filename
        before = path.read_bytes()
        if len(before) < 18:
            raise ValueError(f"Truncated TGA: {path}")
        width = int.from_bytes(before[12:14], "little")
        height = int.from_bytes(before[14:16], "little")
        if (before[0], before[1], before[2], width, height, before[16], before[17]) != (
            0, 0, 2, *layout["size"], 32, 8
        ):
            raise ValueError(f"Unexpected TGA format or dimensions: {path}")
        pixel_end = 18 + width * height * 4
        if len(before) != pixel_end + 26 or before[-18:] != b"TRUEVISION-XFILE.\x00":
            raise ValueError(f"Unexpected TGA footer/layout: {path}")

        backup = BACKUP_DIR / f"NukaCola_Before_Integration_{DATE}_{Path(filename).stem}.tga"
        if backup.exists():
            raise FileExistsError(f"Refusing to replace existing atlas backup: {backup}")
        shutil.copy2(path, backup)

        after = bytearray(before)
        for glyph_filename, origin, source_offset in layout["cells"]:
            cell = _cell_image(glyph_filename, layout["cell_size"], source_offset)
            _write_cell(after, width, height, origin, cell)

        allowed = _allowed_byte_offsets(width, height, layout["cells"], layout["cell_size"])
        if any(before[index] != after[index] for index in range(len(before)) if index not in allowed):
            raise AssertionError(f"Unexpected bytes changed outside Nuka Cola glyph cells in {filename}")
        if after[:18] != before[:18] or after[-26:] != before[-26:]:
            raise AssertionError(f"TGA header/footer changed in {filename}")

        path.write_bytes(after)
        atlas = Image.open(path).convert("RGBA")
        for glyph_filename, origin, source_offset in layout["cells"]:
            expected = _cell_image(glyph_filename, layout["cell_size"], source_offset)
            x, y = origin
            actual = atlas.crop((x, y, x + expected.width, y + expected.height))
            if actual.tobytes() != expected.tobytes():
                raise AssertionError(f"Atlas read-back does not match {glyph_filename}")


def save_sequence_qa() -> None:
    canvas = Image.new("RGBA", (750, 218), GAME_BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for row, (filename, (cells, cell_size, scale)) in enumerate(SEQUENCE_CELLS.items()):
        atlas = Image.open(FONT_DIR / filename).convert("RGBA")
        y = 22 + row * 104
        draw.text((8, y - 17), filename, fill=(215, 225, 215, 255), font=font)
        for index, (x0, y0) in enumerate(cells):
            glyph = atlas.crop((x0, y0, x0 + cell_size[0], y0 + cell_size[1]))
            glyph = glyph.resize((glyph.width * scale, glyph.height * scale), Image.Resampling.NEAREST)
            x = 12 + index * 122
            canvas.alpha_composite(glyph, (x, y))
            draw.text((x + 20, y + cell_size[1] * scale + 2), str(357 + index),
                      fill=(215, 225, 215, 255), font=font)
    canvas.save(SOURCE_DIR / "NukaCola_Codepoints_357_362_QA_20261008.png")


def main() -> None:
    wordmark, n = _load_wordmark_and_n()
    render_glyph_sources(n)
    render_corporation_button(wordmark)
    render_executive_button(n)
    write_glyph_atlases()
    save_sequence_qa()
    print("Nuka Cola assets rendered and IDs 359/360 integrated into FTTW-R Test.")


if __name__ == "__main__":
    main()
