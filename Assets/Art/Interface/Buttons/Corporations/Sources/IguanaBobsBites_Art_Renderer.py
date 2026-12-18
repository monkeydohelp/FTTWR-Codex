"""Build Iguana Bob's Bites corporation button and GameFont glyph source art.

Run with the bundled Python runtime from FTTW-R Test. This only creates the
PNG/DDS source and preview assets; GameFont atlas integration is a separate,
cell-bounded operation documented in Corporation_Art_Engineering_Note.md.
"""

from __future__ import annotations

import math
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


SOURCE_DIR = Path(__file__).resolve().parent
CONCEPT_DIR = SOURCE_DIR.parent / "Concepts"
BUTTON_DIR = SOURCE_DIR.parent
BUTTON_CONCEPT = CONCEPT_DIR / "IguanaBobsBites_Logo_Generated_20261008.png"

OLIVE = (101, 114, 43)
RED = (229, 57, 53)
CREAM = (245, 232, 196)
HQ_GOLD = (242, 196, 71)
GAME_BACKGROUND = (4, 15, 8, 255)


def _bezier(p0, p1, p2, p3, samples=28, scale=24):
    points = []
    for index in range(samples + 1):
        t = index / float(samples)
        u = 1.0 - t
        x = u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0]
        y = u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]
        points.append((round(x * scale), round(y * scale)))
    return points


def _stroke(draw, points, width, color, scale=24):
    scaled = [(round(x * scale), round(y * scale)) for x, y in points]
    stroke_width = max(1, round(width * scale))
    draw.line(scaled, fill=color, width=stroke_width, joint="curve")
    radius = stroke_width // 2
    for x, y in (scaled[0], scaled[-1]):
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)


def _draw_star(draw, center_x, center_y, radius=1.25, inner_radius=0.52, scale=24):
    points = []
    for index in range(10):
        angle = -math.pi / 2.0 + index * math.pi / 5.0
        point_radius = radius if index % 2 == 0 else inner_radius
        points.append(
            (
                round((center_x + math.cos(angle) * point_radius) * scale),
                round((center_y + math.sin(angle) * point_radius) * scale),
            )
        )
    draw.polygon(points, fill=(*HQ_GOLD, 255))


def render_glyph(width, height, headquarters=False, scale=24):
    """Draw a compact, high-contrast side-profile iguana with four splayed feet."""
    olive_rgba = (*OLIVE, 255)
    canvas = Image.new("RGBA", (16 * scale, 20 * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    legs = [
        ((4.5, 9.0), (3.5, 5.9), ((2.4, 4.15), (3.45, 3.65), (4.4, 4.1))),
        ((4.5, 11.0), (3.55, 14.15), ((2.45, 15.9), (3.45, 16.45), (4.4, 15.95))),
        ((7.6, 8.85), (8.35, 5.65), ((7.35, 3.85), (8.4, 3.35), (9.4, 3.9))),
        ((7.7, 11.0), (8.55, 14.2), ((7.55, 16.0), (8.6, 16.55), (9.55, 15.95))),
    ]
    for root, wrist, toes in legs:
        _stroke(draw, (root, wrist), 1.95, olive_rgba, scale)
        for toe in toes:
            _stroke(draw, (wrist, toe), 1.05, olive_rgba, scale)

    # The tail sweeps up and away from the rump rather than closing into a ring.
    tail = _bezier((9.5, 9.0), (11.3, 7.3), (13.2, 4.2), (15.2, 2.6), scale=scale)
    tail += _bezier((15.2, 2.6), (15.0, 5.7), (13.0, 9.9), (10.2, 12.6), scale=scale)[1:]
    draw.polygon(tail, fill=olive_rgba)

    # Broad horizontal body and blunt profile head facing left.
    body = _bezier((9.9, 8.25), (8.2, 7.95), (6.1, 7.95), (4.55, 8.2), scale=scale)
    body += _bezier((4.55, 8.2), (3.45, 7.55), (1.65, 7.65), (0.75, 8.55), scale=scale)[1:]
    body += _bezier((0.75, 8.55), (0.23, 9.05), (0.43, 9.45), (1.05, 9.82), scale=scale)[1:]
    body += _bezier((1.05, 9.82), (0.5, 10.22), (0.4, 10.62), (0.85, 11.18), scale=scale)[1:]
    body += _bezier((0.85, 11.18), (1.7, 12.15), (3.3, 12.0), (4.55, 11.35), scale=scale)[1:]
    body += _bezier((4.55, 11.35), (6.3, 11.52), (8.2, 11.45), (9.95, 11.0), scale=scale)[1:]
    body += _bezier((9.95, 11.0), (10.4, 10.1), (10.35, 9.05), (9.9, 8.25), scale=scale)[1:]
    draw.polygon(body, fill=olive_rgba)

    if headquarters:
        _draw_star(draw, 1.45, 1.45, scale=scale)

    return canvas.resize((width, height), Image.Resampling.LANCZOS)


def render_glyph_sources():
    large_normal = render_glyph(16, 20)
    large_hq = render_glyph(16, 20, headquarters=True)
    small_normal = render_glyph(16, 16)
    small_hq = render_glyph(16, 16, headquarters=True)

    large_normal.save(SOURCE_DIR / "IguanaBobsBites_Glyph_Large_Normal_16x20.png")
    large_hq.save(SOURCE_DIR / "IguanaBobsBites_Glyph_Large_HQ_16x20.png")
    small_normal.save(SOURCE_DIR / "IguanaBobsBites_Glyph_Small_Normal_16x16.png")
    small_hq.save(SOURCE_DIR / "IguanaBobsBites_Glyph_Small_HQ_16x16.png")
    render_glyph(512, 640, scale=32).save(SOURCE_DIR / "IguanaBobsBites_Glyph_Source_512x640.png")

    entries = (large_normal, large_hq, small_normal, small_hq)
    preview = Image.new("RGBA", (512, 160), GAME_BACKGROUND)
    for index, entry in enumerate(entries):
        height = 160 if entry.height == 20 else 128
        enlarged = entry.resize((128, height), Image.Resampling.NEAREST)
        preview_cell = Image.new("RGBA", enlarged.size, GAME_BACKGROUND)
        preview_cell.alpha_composite(enlarged)
        preview.alpha_composite(preview_cell, (index * 128, (160 - height) // 2))
    preview.convert("RGB").save(SOURCE_DIR / "IguanaBobsBites_Glyph_Preview.png")


def _colorize_button():
    image = Image.open(BUTTON_CONCEPT).convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            if alpha < 18:
                pixels[x, y] = (0, 0, 0, 0)
                continue
            if red > 150 and red > green * 1.4 and red > blue * 1.2:
                color = RED
            elif red > 175 and green > 150 and blue > 110:
                color = CREAM
            else:
                color = OLIVE
            pixels[x, y] = (*color, alpha)

    box = image.getchannel("A").getbbox()
    if box is None:
        raise ValueError("Generated logo has no visible pixels")
    image = image.crop(box)
    image.thumbnail((488, 488), Image.Resampling.LANCZOS)
    image = image.filter(ImageFilter.MedianFilter(3))
    canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    canvas.alpha_composite(image, ((512 - image.width) // 2, (512 - image.height) // 2))
    return canvas


def _rgb565(color):
    red, green, blue = color
    return ((red >> 3) << 11) | ((green >> 2) << 5) | (blue >> 3)


def _expand565(value):
    red = (value >> 11) & 31
    green = (value >> 5) & 63
    blue = value & 31
    return ((red << 3) | (red >> 2), (green << 2) | (green >> 4), (blue << 3) | (blue >> 2))


def _encode_color_block(pixels):
    colors = sorted(set(pixels))
    if len(colors) == 1:
        high = low = colors[0]
    else:
        best_distance = -1
        high = low = colors[0]
        for first in colors:
            for second in colors:
                distance = sum((first[channel] - second[channel]) ** 2 for channel in range(3))
                if distance > best_distance:
                    best_distance = distance
                    high, low = first, second
    if sum(high) < sum(low):
        high, low = low, high

    color0 = _rgb565(high)
    color1 = _rgb565(low)
    if color0 <= color1 and color0 != color1:
        color0, color1 = color1, color0
        high, low = low, high
    palette0 = _expand565(color0)
    palette1 = _expand565(color1)
    palette = (
        palette0,
        palette1,
        tuple((2 * palette0[i] + palette1[i]) // 3 for i in range(3)),
        tuple((palette0[i] + 2 * palette1[i]) // 3 for i in range(3)),
    )

    selectors = 0
    for index, pixel in enumerate(pixels):
        chosen = min(
            range(4),
            key=lambda item: sum((pixel[channel] - palette[item][channel]) ** 2 for channel in range(3)),
        )
        selectors |= chosen << (2 * index)
    return struct.pack("<HHI", color0, color1, selectors)


def encode_dxt3(image):
    image = image.convert("RGBA")
    if image.size != (64, 64):
        raise ValueError("Corporation buttons must be exactly 64x64 before DDS encoding")
    pixels = image.load()
    blocks = bytearray()
    for block_y in range(0, 64, 4):
        for block_x in range(0, 64, 4):
            rgba = [
                pixels[block_x + x, block_y + y]
                for y in range(4)
                for x in range(4)
            ]
            alpha_bits = 0
            rgb = []
            for index, pixel in enumerate(rgba):
                alpha = max(0, min(15, round(pixel[3] * 15 / 255.0)))
                alpha_bits |= alpha << (4 * index)
                rgb.append(pixel[:3])
            blocks.extend(struct.pack("<Q", alpha_bits))
            blocks.extend(_encode_color_block(rgb))

    linear_size = len(blocks)
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x80000
    pixel_format = struct.pack("<8I", 32, 0x4, 0x33545844, 0, 0, 0, 0, 0)
    header = (
        struct.pack("<7I", 124, flags, 64, 64, linear_size, 0, 0)
        + bytes(44)
        + pixel_format
        + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
    )
    if len(header) != 124:
        raise AssertionError("DDS header must be 124 bytes")
    return b"DDS " + header + bytes(blocks)


def render_button_sources():
    button_source = _colorize_button()
    button_source.save(SOURCE_DIR / "IguanaBobsBites_Button_Source_512.png")
    button64 = button_source.resize((64, 64), Image.Resampling.LANCZOS)
    button64.save(SOURCE_DIR / "IguanaBobsBites_Button_Preview_64.png")

    dds_bytes = encode_dxt3(button64)
    dds_path = BUTTON_DIR / "IguanaBobsBites.dds"
    dds_path.write_bytes(dds_bytes)

    decoded = Image.open(dds_path).convert("RGBA")
    if decoded.size != (64, 64):
        raise AssertionError("DDS decode returned unexpected dimensions")
    decoded.save(SOURCE_DIR / "IguanaBobsBites_Button_DDS_DecodeQA.png")
    enlarged = decoded.resize((512, 512), Image.Resampling.NEAREST)
    background = Image.new("RGBA", enlarged.size, GAME_BACKGROUND)
    background.alpha_composite(enlarged)
    background.convert("RGB").save(SOURCE_DIR / "IguanaBobsBites_Button_GameBackground_QA.png")


if __name__ == "__main__":
    render_glyph_sources()
    render_button_sources()
