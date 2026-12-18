"""Build the Hubologists corporation button and compact rocket glyph sources.

The button logo is the approved generated concept in ``Concepts``. Glyphs are
drawn as clean silhouettes at GameFont dimensions so their shape survives the
16-pixel display size. Atlas integration is intentionally a separate,
cell-bounded step documented in Corporation_Art_Engineering_Note.md.
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from IguanaBobsBites_Art_Renderer import encode_dxt3


SOURCE_DIR = Path(__file__).resolve().parent
BUTTON_DIR = SOURCE_DIR.parent
ASSETS_DIR = SOURCE_DIR.parents[4]
FONT_DIR = ASSETS_DIR / "Res" / "Fonts"
BACKUP_DIR = SOURCE_DIR / "AtlasBackups"
CONCEPT_DIR = BUTTON_DIR / "Concepts"
BUTTON_CONCEPT = CONCEPT_DIR / "Hubologists_Logo_Generated_20261008.png"
EXECUTIVE_TEMPLATE = SOURCE_DIR / "VinnieAncientWonders_Executive_Button_Source_1305x1206.png"
EXECUTIVE_BADGE_EDIT = SOURCE_DIR / "Hubologists_Executive_Badge_ImageGen_Edit_20261008_v3.png"
EXECUTIVE_BUTTON = ASSETS_DIR / "Art" / "Interface" / "Buttons" / "Units" / "HubologistsExecutive.dds"

ROCKET_GOLD = (224, 168, 48, 255)
HQ_GOLD = (255, 224, 95, 255)
GAME_BACKGROUND = (4, 15, 8, 255)

# Verified from the adjacent 339-358 corporation sequence and the existing
# Iguana glyph integration. These are cell interiors, not frame/baseline pixels.
ATLAS_LAYOUTS = {
    "GameFont.tga": {
        "size": (2048, 540),
        "cells": (
            ("Hubologists_Glyph_Large_Normal_16x20.png", (616, 135), (21, 20), (2, 0)),
            ("Hubologists_Glyph_Large_HQ_16x20.png", (638, 135), (21, 20), (2, 0)),
        ),
    },
    "GameFont_75.tga": {
        "size": (2048, 460),
        "cells": (
            ("Hubologists_Glyph_Small_Normal_16x16.png", (476, 107), (16, 16), (0, 0)),
            ("Hubologists_Glyph_Small_HQ_16x16.png", (493, 107), (16, 16), (0, 0)),
        ),
    },
}


def _scaled_points(points, scale_x, scale_y, supersample):
    return [
        (round(x * scale_x * supersample), round(y * scale_y * supersample))
        for x, y in points
    ]


def _draw_star(draw, center, radius, fill, scale_x, scale_y, supersample):
    center_x, center_y = center
    points = []
    for index in range(10):
        angle = -math.pi / 2.0 + index * math.pi / 5.0
        point_radius = radius if index % 2 == 0 else radius * 0.46
        points.append(
            (
                center_x + math.cos(angle) * point_radius,
                center_y + math.sin(angle) * point_radius,
            )
        )
    draw.polygon(
        _scaled_points(points, scale_x, scale_y, supersample),
        fill=fill,
    )


def render_glyph(width, height, headquarters=False, supersample=8):
    """Draw a compact rocket pointing up-right, with a star for the HQ form."""
    canvas = Image.new(
        "RGBA",
        (width * supersample, height * supersample),
        (0, 0, 0, 0),
    )
    draw = ImageDraw.Draw(canvas)
    scale_x = width / 16.0
    scale_y = height / 20.0

    # Rear fins first, so their joins disappear into the rocket body.
    upper_fin = [(7.25, 10.7), (3.4, 9.9), (5.05, 13.35)]
    lower_fin = [(7.35, 11.8), (8.2, 16.2), (10.55, 13.0)]
    draw.polygon(
        _scaled_points(upper_fin, scale_x, scale_y, supersample),
        fill=ROCKET_GOLD,
    )
    draw.polygon(
        _scaled_points(lower_fin, scale_x, scale_y, supersample),
        fill=ROCKET_GOLD,
    )

    # One solid silhouette: pointed nose, narrow fuselage and broad rear.
    fuselage = [
        (12.25, 3.25),
        (11.55, 6.45),
        (9.65, 8.75),
        (7.25, 11.15),
        (4.8, 13.8),
        (3.1, 15.65),
        (2.05, 15.0),
        (3.8, 12.0),
        (6.2, 9.3),
        (8.65, 6.9),
        (10.65, 4.75),
    ]
    draw.polygon(
        _scaled_points(fuselage, scale_x, scale_y, supersample),
        fill=ROCKET_GOLD,
    )

    # A small negative-space porthole echoes the supplied rocket reference.
    porthole_radius = 0.62
    porthole_center = (9.3, 7.85)
    hole_bounds = [
        (porthole_center[0] - porthole_radius, porthole_center[1] - porthole_radius),
        (porthole_center[0] + porthole_radius, porthole_center[1] + porthole_radius),
    ]
    scaled_bounds = _scaled_points(hole_bounds, scale_x, scale_y, supersample)
    draw.ellipse(scaled_bounds, fill=(0, 0, 0, 0))

    if headquarters:
        _draw_star(
            draw,
            center=(14.05, 2.0),
            radius=1.55 if height == 20 else 1.3,
            fill=HQ_GOLD,
            scale_x=scale_x,
            scale_y=scale_y,
            supersample=supersample,
        )

    # Resize premultiplied RGBA to avoid colored fringes at transparent edges.
    return canvas.convert("RGBa").resize(
        (width, height), Image.Resampling.LANCZOS
    ).convert("RGBA")


def render_glyph_sources():
    large_normal = render_glyph(16, 20)
    large_hq = render_glyph(16, 20, headquarters=True)
    small_normal = render_glyph(16, 16)
    small_hq = render_glyph(16, 16, headquarters=True)

    large_normal.save(SOURCE_DIR / "Hubologists_Glyph_Large_Normal_16x20.png")
    large_hq.save(SOURCE_DIR / "Hubologists_Glyph_Large_HQ_16x20.png")
    small_normal.save(SOURCE_DIR / "Hubologists_Glyph_Small_Normal_16x16.png")
    small_hq.save(SOURCE_DIR / "Hubologists_Glyph_Small_HQ_16x16.png")

    preview = Image.new("RGBA", (192, 128), GAME_BACKGROUND)
    entries = (
        (large_normal, 16, 20, 12, 8),
        (large_hq, 16, 20, 60, 8),
        (small_normal, 16, 16, 108, 12),
        (small_hq, 16, 16, 156, 12),
    )
    for glyph, width, height, left, top in entries:
        enlarged = glyph.resize((width * 3, height * 3), Image.Resampling.NEAREST)
        preview.alpha_composite(enlarged, (left, top))
    preview.convert("RGB").save(SOURCE_DIR / "Hubologists_Glyph_Preview.png")


def render_button_sources():
    if not BUTTON_CONCEPT.is_file():
        raise FileNotFoundError(BUTTON_CONCEPT)

    concept = Image.open(BUTTON_CONCEPT).convert("RGBa")
    button_source = concept.resize((512, 512), Image.Resampling.LANCZOS).convert("RGBA")
    button_source.save(SOURCE_DIR / "Hubologists_Button_Source_512.png")
    button_64 = button_source.convert("RGBa").resize(
        (64, 64), Image.Resampling.LANCZOS
    ).convert("RGBA")
    button_64.save(SOURCE_DIR / "Hubologists_Button_Preview_64.png")

    button_path = BUTTON_DIR / "Hubologists.dds"
    button_path.write_bytes(encode_dxt3(button_64))

    decoded = Image.open(button_path).convert("RGBA")
    if decoded.size != (64, 64):
        raise AssertionError("Hubologists button DDS must be 64x64")
    decoded.save(SOURCE_DIR / "Hubologists_Button_DDS_DecodeQA.png")

    enlarged = decoded.resize((512, 512), Image.Resampling.NEAREST)
    background = Image.new("RGBA", enlarged.size, GAME_BACKGROUND)
    background.alpha_composite(enlarged)
    background.convert("RGB").save(SOURCE_DIR / "Hubologists_Button_GameBackground_QA.png")


def render_executive_button_sources():
    """Replace only the case badge in the established executive button image."""
    for required in (EXECUTIVE_TEMPLATE, EXECUTIVE_BADGE_EDIT):
        if not required.is_file():
            raise FileNotFoundError(required)

    source = Image.open(EXECUTIVE_TEMPLATE).convert("RGBA")
    if source.size != (1305, 1206):
        raise AssertionError(f"Unexpected executive template size: {source.size}")
    edited = Image.open(EXECUTIVE_BADGE_EDIT).convert("RGB")
    if edited.size != (source.width, source.height):
        if any(abs(edited_dimension - source_dimension) > 1
               for edited_dimension, source_dimension in zip(edited.size, source.size)):
            raise AssertionError(f"Unexpected edited executive size: {edited.size}")
        aligned = Image.new("RGB", source.size, (0, 0, 0))
        aligned.paste(edited, (0, 0))
        edited = aligned

    # Keep the image edit bounded to the enlarged briefcase medallion. The
    # soft, antialiased ellipse isolates the logo and preserves the portrait.
    badge_box = (267, 646, 675, 1025)
    supersample = 4
    badge_mask_large = Image.new(
        "L", (source.width * supersample, source.height * supersample), 0
    )
    mask_draw = ImageDraw.Draw(badge_mask_large)
    mask_draw.ellipse(
        tuple(coordinate * supersample for coordinate in badge_box), fill=255
    )
    badge_mask = badge_mask_large.resize(source.size, Image.Resampling.LANCZOS)
    source.paste(edited, (0, 0), badge_mask)

    source_path = SOURCE_DIR / "Hubologists_Executive_Button_Source_1305x1206.png"
    preview_path = SOURCE_DIR / "Hubologists_Executive_Button_Preview_64.png"
    decode_path = SOURCE_DIR / "Hubologists_Executive_Button_DDS_DecodeQA.png"
    game_background_path = SOURCE_DIR / "Hubologists_Executive_Button_GameBackground_QA.png"
    source.save(source_path)
    button_64 = source.convert("RGBa").resize(
        (64, 64), Image.Resampling.LANCZOS
    ).convert("RGBA")
    button_64.save(preview_path)
    EXECUTIVE_BUTTON.write_bytes(encode_dxt3(button_64))

    decoded = Image.open(EXECUTIVE_BUTTON).convert("RGBA")
    if decoded.size != (64, 64):
        raise AssertionError("Hubologists executive button DDS must be 64x64")
    decoded.save(decode_path)
    enlarged = decoded.resize((512, 512), Image.Resampling.NEAREST)
    background = Image.new("RGBA", enlarged.size, GAME_BACKGROUND)
    background.alpha_composite(enlarged)
    background.convert("RGB").save(game_background_path)


def _cell_image(source_name, cell_size, source_offset):
    source = Image.open(SOURCE_DIR / source_name).convert("RGBA")
    expected_size = (16, 20) if cell_size == (21, 20) else cell_size
    if source.size != expected_size:
        raise AssertionError(f"{source_name} must be {expected_size}, got {source.size}")
    cell = Image.new("RGBA", cell_size, (0, 0, 0, 0))
    cell.paste(source, source_offset)
    return cell


def integrate_glyphs():
    """Direct-paste Hubologists into only verified cells 284/285 in both atlases."""
    replacements = {}
    for atlas_name, layout in ATLAS_LAYOUTS.items():
        atlas_path = FONT_DIR / atlas_name
        before = Image.open(atlas_path).convert("RGBA")
        if before.size != layout["size"]:
            raise AssertionError(f"Unexpected {atlas_name} size: {before.size}")
        original = before.copy()
        cells = []
        for source_name, position, cell_size, source_offset in layout["cells"]:
            cell = _cell_image(source_name, cell_size, source_offset)
            box = (position[0], position[1], position[0] + cell_size[0], position[1] + cell_size[1])
            before.paste(cell, position)
            cells.append((box, cell))
        replacements[atlas_name] = (atlas_path, original, before, cells)

    # Snapshot both pre-edit files before writing either atlas. Never replace an
    # earlier backup if this renderer is run again after successful integration.
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for atlas_name in ATLAS_LAYOUTS:
        source = FONT_DIR / atlas_name
        backup = BACKUP_DIR / f"Hubologists_Before_Integration_20261008_{atlas_name}"
        if not backup.exists():
            shutil.copy2(source, backup)

    for atlas_name, (atlas_path, original, after, cells) in replacements.items():
        backup = BACKUP_DIR / f"Hubologists_Before_Integration_20261008_{atlas_name}"
        allowed = bytearray(after.width * after.height)
        for (left, top, right, bottom), cell in cells:
            for y in range(top, bottom):
                start = y * after.width + left
                allowed[start : start + (right - left)] = b"\x01" * (right - left)
        for y in range(after.height):
            for x in range(after.width):
                if not allowed[y * after.width + x] and original.getpixel((x, y)) != after.getpixel((x, y)):
                    raise AssertionError(f"Unexpected change outside target cells in {atlas_name} at {(x, y)}")
        atlas_path.parent.mkdir(parents=True, exist_ok=True)
        after.save(atlas_path)
        readback = Image.open(atlas_path).convert("RGBA")
        for box, cell in cells:
            if readback.crop(box).tobytes() != cell.tobytes():
                raise AssertionError(f"Glyph read-back mismatch in {atlas_name} cell {box}")


def render_codepoint_qa():
    """Show IDs 347-356 so the new glyph can be checked against neighbors."""
    large = Image.open(FONT_DIR / "GameFont.tga").convert("RGBA")
    small = Image.open(FONT_DIR / "GameFont_75.tga").convert("RGBA")
    background = Image.new("RGBA", (992, 250), GAME_BACKGROUND)
    draw = ImageDraw.Draw(background)
    font = ImageFont.load_default()
    draw.text((12, 8), "Large GameFont glyphs", fill=(220, 230, 220, 255), font=font)
    draw.text((12, 132), "Small GameFont_75 glyphs", fill=(220, 230, 220, 255), font=font)

    for displayed_id in range(347, 357):
        cell_index = displayed_id - 69
        large_x = 484 + (cell_index - 278) * 22
        small_x = 374 + (cell_index - 278) * 17
        column_x = 12 + (displayed_id - 347) * 96
        draw.text((column_x, 24), str(displayed_id), fill=(220, 230, 220, 255), font=font)
        large_cell = large.crop((large_x, 135, large_x + 21, 155))
        small_cell = small.crop((small_x, 107, small_x + 16, 123))
        large_scaled = large_cell.resize((63, 60), Image.Resampling.NEAREST)
        small_scaled = small_cell.resize((48, 48), Image.Resampling.NEAREST)
        background.alpha_composite(large_scaled, (column_x + 12, 43))
        background.alpha_composite(small_scaled, (column_x + 19, 174))

    background.convert("RGB").save(SOURCE_DIR / "Hubologists_Codepoints_347_356_QA.png")


if __name__ == "__main__":
    render_glyph_sources()
    render_button_sources()
    render_executive_button_sources()
    integrate_glyphs()
    render_codepoint_qa()
