"""Build Talon Company corporation, glyph, and executive-button assets.

All outputs are scoped to FTTW-R Test. The atlas writer changes only the
assigned Talon glyph-cell interiors (IDs 357/358) and verifies the rest of
each TGA remains byte-for-byte unchanged.
"""

from __future__ import annotations

import math
import shutil
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from IguanaBobsBites_Art_Renderer import encode_dxt3


SOURCE_DIR = Path(__file__).resolve().parent
BUTTON_DIR = SOURCE_DIR.parent
ASSETS_DIR = SOURCE_DIR.parents[4]
FONT_DIR = ASSETS_DIR / "Res" / "Fonts"
BACKUP_DIR = SOURCE_DIR / "AtlasBackups"
CONCEPT = BUTTON_DIR / "Concepts" / "TalonCompanyMercenaries_Logo_Generated_20261008_v3.png"
EXECUTIVE_TEMPLATE = SOURCE_DIR / "VinnieAncientWonders_Executive_Button_Source_1305x1206.png"
CORPORATION_BUTTON = BUTTON_DIR / "TalonCompanyMercenaries.dds"
EXECUTIVE_BUTTON = ASSETS_DIR / "Art" / "Interface" / "Buttons" / "Units" / "TalonCompanyMercenariesExecutive.dds"
DATE = "20261008"

GAME_BACKGROUND = (4, 15, 8, 255)
TALON_FILL = (191, 145, 83, 255)
TALON_OUTLINE = (73, 49, 29, 255)
TALON_HIGHLIGHT = (241, 231, 208, 255)
HQ_STAR = (255, 220, 86, 255)

ATLAS_LAYOUTS = {
    "GameFont.tga": {
        "size": (2048, 540),
        "cell_size": (21, 20),
        "cells": (
            ("TalonCompany_Glyph_Large_Normal_16x20.png", (704, 135), (2, 0)),
            ("TalonCompany_Glyph_Large_HQ_16x20.png", (726, 135), (2, 0)),
        ),
    },
    "GameFont_75.tga": {
        "size": (2048, 460),
        "cell_size": (16, 16),
        "cells": (
            ("TalonCompany_Glyph_Small_Normal_16x16.png", (544, 107), (0, 0)),
            ("TalonCompany_Glyph_Small_HQ_16x16.png", (561, 107), (0, 0)),
        ),
    },
}

CODEPOINT_CELLS = {
    "GameFont.tga": (
        ((616, 135), (638, 135), (660, 135), (682, 135), (704, 135), (726, 135)),
        (21, 20),
    ),
    "GameFont_75.tga": (
        ((476, 107), (493, 107), (510, 107), (527, 107), (544, 107), (561, 107)),
        (16, 16),
    ),
}


def _scaled(point: tuple[float, float], width: int, height: int, supersample: int):
    x, y = point
    return (round(x * width / 16.0 * supersample), round(y * height / 20.0 * supersample))


def _draw_star(draw: ImageDraw.ImageDraw, center, radius, fill, width, height, supersample):
    cx, cy = center
    points = []
    for index in range(10):
        angle = -math.pi / 2 + index * math.pi / 5
        point_radius = radius if index % 2 == 0 else radius * 0.46
        points.append(_scaled((cx + math.cos(angle) * point_radius,
                               cy + math.sin(angle) * point_radius),
                              width, height, supersample))
    draw.polygon(points, fill=fill)


def render_glyph(width: int, height: int, headquarters: bool = False, supersample: int = 8) -> Image.Image:
    """Draw a compact, solid three-claw hawk-talon silhouette."""
    canvas = Image.new("RGBA", (width * supersample, height * supersample), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    def outlined_polygon(points):
        scaled = [_scaled(point, width, height, supersample) for point in points]
        draw.polygon(scaled, fill=TALON_FILL)
        draw.line(scaled + [scaled[0]], fill=TALON_OUTLINE,
                  width=max(1, round(0.75 * supersample)), joint="curve")

    # One bold hooked crescent reads as a single raptor talon at 16 pixels;
    # the inward-pointing tip avoids the looped/rabbit-ear look of a claw cluster.
    outlined_polygon([
        (5.4, 0.8), (9.7, 0.8), (9.8, 3.3), (11.7, 5.0),
        (13.2, 7.0), (14.0, 9.4), (13.8, 11.7), (12.5, 13.8),
        (10.6, 15.4), (8.1, 16.9), (5.5, 18.2), (3.2, 17.2),
        (2.0, 15.7), (2.2, 14.0), (4.0, 12.6), (6.0, 11.2),
        (7.8, 9.8), (9.2, 8.2), (9.2, 6.7), (8.1, 5.6),
        (6.5, 5.4), (5.0, 6.2), (3.9, 7.8), (2.6, 8.0),
        (1.8, 6.4), (2.2, 4.5), (3.8, 2.6),
    ])

    if headquarters:
        _draw_star(draw, (13.5, 2.7), 2.0, HQ_STAR, width, height, supersample)

    return canvas.resize((width, height), Image.Resampling.LANCZOS)


def render_glyph_sources() -> None:
    sources = {
        "TalonCompany_Glyph_Large_Normal_16x20.png": render_glyph(16, 20),
        "TalonCompany_Glyph_Large_HQ_16x20.png": render_glyph(16, 20, True),
        "TalonCompany_Glyph_Small_Normal_16x16.png": render_glyph(16, 16),
        "TalonCompany_Glyph_Small_HQ_16x16.png": render_glyph(16, 16, True),
    }
    for filename, image in sources.items():
        image.save(SOURCE_DIR / filename)

    preview = Image.new("RGBA", (512, 160), GAME_BACKGROUND)
    labels = ImageDraw.Draw(preview)
    font = ImageFont.load_default()
    for index, filename in enumerate(sources):
        image = sources[filename]
        scaled = image.resize((image.width * 6, image.height * 6), Image.Resampling.NEAREST)
        x = 16 + index * 122
        preview.alpha_composite(scaled, (x, 30))
        labels.text((x, 8), filename.replace("TalonCompany_Glyph_", ""), fill=(205, 215, 203, 255), font=font)
    preview.save(SOURCE_DIR / "TalonCompany_Glyph_Preview.png")


def _load_clean_logo() -> Image.Image:
    if not CONCEPT.is_file():
        raise FileNotFoundError(CONCEPT)
    image = Image.open(CONCEPT).convert("RGBA")
    alpha = image.getchannel("A")
    if alpha.getextrema()[0] != 0 or image.getpixel((0, 0))[3] != 0:
        raise AssertionError("Talon concept must retain a genuinely transparent background")
    threshold_mask = alpha.point(lambda value: 255 if value >= 128 else 0)
    bbox = threshold_mask.getbbox()
    if bbox is None:
        raise AssertionError("Talon concept contains no opaque artwork")
    padding = 7
    left = max(0, bbox[0] - padding)
    top = max(0, bbox[1] - padding)
    right = min(image.width, bbox[2] + padding)
    bottom = min(image.height, bbox[3] + padding)
    cropped = image.crop((left, top, right, bottom))
    alpha = cropped.getchannel("A")
    colors = np.asarray(cropped.convert("RGB"), dtype=np.int16)
    palette = np.asarray(((57, 39, 25), (180, 130, 66), (242, 234, 216)), dtype=np.int16)
    distance = np.stack(
        [((colors - color) ** 2).sum(axis=2) for color in palette], axis=2
    )
    flattened = palette[np.argmin(distance, axis=2)].astype(np.uint8)
    rgb_flat = Image.fromarray(flattened, "RGB")
    # The generated transparent pixels can retain arbitrary hidden RGB (the
    # edit pass left cyan in some of them). DXT3 still quantizes RGB there, so
    # clear sub-8 alpha colors before resizing/encoding to prevent edge bleed.
    visible = alpha.point(lambda value: 255 if value >= 8 else 0)
    rgb = Image.composite(rgb_flat, Image.new("RGB", cropped.size, (0, 0, 0)), visible)
    rgb.putalpha(alpha)
    return rgb


def _fit_logo(logo: Image.Image, bounds: tuple[int, int]) -> Image.Image:
    scale = min(bounds[0] / logo.width, bounds[1] / logo.height, 1.0)
    size = (max(1, round(logo.width * scale)), max(1, round(logo.height * scale)))
    # Resize in premultiplied-alpha mode; straight RGBA resampling can pull
    # hidden checkerboard colors into transparent edge pixels before DXT3.
    fitted = logo.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")
    alpha = fitted.getchannel("A")
    visible = alpha.point(lambda value: 255 if value >= 8 else 0)
    rgb = Image.composite(fitted.convert("RGB"), Image.new("RGB", fitted.size, (0, 0, 0)), visible)
    rgb.putalpha(alpha)
    return rgb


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


def render_corporation_button(logo: Image.Image) -> None:
    fitted = _fit_logo(logo, (60, 60))
    button = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    x = (64 - fitted.width) // 2
    y = (64 - fitted.height) // 2
    button.alpha_composite(fitted, (x, y))

    source = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    source.alpha_composite(button.resize((512, 512), Image.Resampling.LANCZOS))
    source.save(SOURCE_DIR / "TalonCompanyMercenaries_Button_Source_512.png")
    _save_button(
        button,
        CORPORATION_BUTTON,
        SOURCE_DIR / "TalonCompanyMercenaries_Button_Preview_64.png",
        SOURCE_DIR / "TalonCompanyMercenaries_Button_DDS_DecodeQA.png",
        SOURCE_DIR / "TalonCompanyMercenaries_Button_GameBackground_QA.png",
    )


def _render_briefcase_medallion(logo: Image.Image, size: tuple[int, int]) -> Image.Image:
    width, height = size
    supersample = 4
    large = Image.new("RGBA", (width * supersample, height * supersample), (0, 0, 0, 0))
    draw = ImageDraw.Draw(large)

    def box(inset):
        return (inset * supersample, inset * supersample,
                (width - inset) * supersample, (height - inset) * supersample)

    draw.ellipse(box(3), fill=(70, 47, 28, 255), outline=(212, 173, 103, 255), width=10 * supersample)
    draw.ellipse(box(17), fill=(184, 137, 74, 255), outline=(79, 53, 30, 255), width=5 * supersample)
    badge = large.resize(size, Image.Resampling.LANCZOS)

    artwork = _fit_logo(logo, (width - 72, height - 54))
    badge.alpha_composite(artwork, ((width - artwork.width) // 2, (height - artwork.height) // 2))
    return badge


def render_executive_button(logo: Image.Image) -> None:
    if not EXECUTIVE_TEMPLATE.is_file():
        raise FileNotFoundError(EXECUTIVE_TEMPLATE)
    source = Image.open(EXECUTIVE_TEMPLATE).convert("RGBA")
    if source.size != (1305, 1206):
        raise AssertionError(f"Unexpected executive template dimensions: {source.size}")

    badge_box = (267, 646, 675, 1025)
    width = badge_box[2] - badge_box[0]
    height = badge_box[3] - badge_box[1]
    badge = _render_briefcase_medallion(logo, (width, height))
    mask_large = Image.new("L", (width * 4, height * 4), 0)
    ImageDraw.Draw(mask_large).ellipse((12, 12, width * 4 - 12, height * 4 - 12), fill=255)
    mask = mask_large.resize((width, height), Image.Resampling.LANCZOS)
    source.paste(badge, badge_box[:2], mask)

    source_path = SOURCE_DIR / "TalonCompanyMercenaries_Executive_Button_Source_1305x1206.png"
    preview_path = SOURCE_DIR / "TalonCompanyMercenaries_Executive_Button_Preview_64.png"
    source.save(source_path)
    button = source.convert("RGBa").resize((64, 64), Image.Resampling.LANCZOS).convert("RGBA")
    _save_button(
        button,
        EXECUTIVE_BUTTON,
        preview_path,
        SOURCE_DIR / "TalonCompanyMercenaries_Executive_Button_DDS_DecodeQA.png",
        SOURCE_DIR / "TalonCompanyMercenaries_Executive_Button_GameBackground_QA.png",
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
    if glyph.size != (16, 20) and glyph.size != cell_size:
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

        backup = BACKUP_DIR / f"TalonCompany_Before_Integration_{DATE}_{Path(filename).stem}.tga"
        if not backup.exists():
            shutil.copy2(path, backup)

        after = bytearray(before)
        for glyph_filename, origin, source_offset in layout["cells"]:
            cell = _cell_image(glyph_filename, layout["cell_size"], source_offset)
            _write_cell(after, width, height, origin, cell)

        allowed = _allowed_byte_offsets(width, height, layout["cells"], layout["cell_size"])
        if any(before[index] != after[index] for index in range(len(before)) if index not in allowed):
            raise AssertionError(f"Unexpected bytes changed outside Talon cells in {filename}")
        if after[:18] != before[:18] or after[-26:] != before[-26:]:
            raise AssertionError(f"TGA header/footer changed in {filename}")

        path.write_bytes(after)
        atlas = Image.open(path).convert("RGBA")
        for glyph_filename, origin, source_offset in layout["cells"]:
            cell = _cell_image(glyph_filename, layout["cell_size"], source_offset)
            x, y = origin
            if atlas.crop((x, y, x + cell.width, y + cell.height)).tobytes() != cell.tobytes():
                raise AssertionError(f"Glyph read-back mismatch for {glyph_filename}")

    render_codepoint_qa()


def render_codepoint_qa() -> None:
    font = ImageFont.load_default()
    output = Image.new("RGBA", (720, 400), GAME_BACKGROUND)
    draw = ImageDraw.Draw(output)
    draw.text((12, 10), "Corporation glyph sequence: IDs 353-358", fill=(208, 218, 205, 255), font=font)

    for row, (filename, (origins, cell_size)) in enumerate(CODEPOINT_CELLS.items()):
        atlas = Image.open(FONT_DIR / filename).convert("RGBA")
        label = "GameFont large" if row == 0 else "GameFont_75 small"
        y = 55 + row * 170
        draw.text((12, y - 20), label, fill=(208, 218, 205, 255), font=font)
        scale = 4 if row == 0 else 5
        cell_width, cell_height = cell_size
        for index, (x, cell_y) in enumerate(origins):
            crop = atlas.crop((x, cell_y, x + cell_width, cell_y + cell_height))
            scaled = crop.resize((cell_width * scale, cell_height * scale), Image.Resampling.NEAREST)
            output.alpha_composite(scaled, (12 + index * 116, y))
            draw.text((14 + index * 116, y + cell_height * scale + 6), str(353 + index),
                      fill=(175, 195, 176, 255), font=font)

    output.save(SOURCE_DIR / "TalonCompany_Codepoints_353_358_QA_20261008.png")


def main() -> None:
    render_glyph_sources()
    logo = _load_clean_logo()
    logo.save(SOURCE_DIR / "TalonCompanyMercenaries_Logo_3Tone_Source.png")
    render_corporation_button(logo)
    render_executive_button(logo)
    write_glyph_atlases()
    print("Talon Company corporation, executive, glyph, and atlas QA assets generated for FTTW-R Test.")


if __name__ == "__main__":
    main()
