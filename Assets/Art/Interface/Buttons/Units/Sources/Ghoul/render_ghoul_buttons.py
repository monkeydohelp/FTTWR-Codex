from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SOURCE_DIR = Path(__file__).resolve().parent
BUTTON_DIR = SOURCE_DIR.parents[1]
PROJECT_ROOT = SOURCE_DIR.parents[6]
CORPORATION_SOURCE_DIR = PROJECT_ROOT / "Assets" / "Art" / "Interface" / "Buttons" / "Corporations" / "Sources"
sys.path.insert(0, str(CORPORATION_SOURCE_DIR))
from IguanaBobsBites_Art_Renderer import encode_dxt3

ICON_NAMES = (
    "Ghoul_Axeman",
    "Ghoul_Bowman",
    "Ghoul_Longbowman",
    "Ghoul_Settler",
    "Ghoul_Worker",
    "Ghoul_Feral",
    "Ghoul_Scout",
    "Ghoul_Explorer",
    "Ghoul_Survivor",
    "Ghoul_Militia",
    "Ghoul_Pistol",
    "Ghoul_SAM",
    "Ghoul_Envoy",
)


def prepare_icon(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    alpha = image.getchannel("A").point(lambda value: 0 if value < 32 else value)
    image.putalpha(alpha)
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("Generated icon has no visible pixels")
    image = image.crop(bounds)
    image.thumbnail((60, 60), Image.Resampling.LANCZOS)
    button = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    button.alpha_composite(image, ((64 - image.width) // 2, (64 - image.height) // 2))
    pixels = button.load()
    for y in range(button.height):
        for x in range(button.width):
            red, green, blue, opacity = pixels[x, y]
            if opacity == 0:
                pixels[x, y] = (0, 0, 0, 0)
    return button


def render_wannamingo_button() -> Image.Image:
    glyph_path = CORPORATION_SOURCE_DIR / "Wannamingo_Glyph_Large_Normal_Source609_20261008.png"
    glyph_source = Image.open(glyph_path).convert("RGBA")
    glyph_alpha = glyph_source.getchannel("A").point(lambda value: 0 if value < 24 else value)
    glyph = Image.new("RGBA", glyph_source.size, (220, 190, 123, 0))
    glyph.putalpha(glyph_alpha)
    glyph = glyph.resize((264, 252), Image.Resampling.LANCZOS)

    badge = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    draw.ellipse((12, 12, 500, 500), fill=(18, 29, 22, 255), outline=(190, 144, 67, 255), width=14)
    draw.ellipse((39, 39, 473, 473), fill=(59, 69, 43, 255), outline=(113, 76, 39, 255), width=8)
    draw.arc((67, 67, 445, 445), start=205, end=335, fill=(190, 91, 45, 255), width=9)
    badge.alpha_composite(glyph, ((512 - glyph.width) // 2, (512 - glyph.height) // 2))
    source_path = SOURCE_DIR / "WannamingoMiningConsortium_Source.png"
    badge.save(source_path)

    button = badge.resize((64, 64), Image.Resampling.LANCZOS)
    button_path = PROJECT_ROOT / "Assets" / "Art" / "Interface" / "Buttons" / "Corporations" / "WannamingoMiningConsortium.dds"
    if button_path.exists():
        raise FileExistsError(button_path)
    button_path.write_bytes(encode_dxt3(button))
    Image.open(button_path).convert("RGBA").save(SOURCE_DIR / "WannamingoMiningConsortium_DDS_DecodeQA.png")
    return button


def render() -> None:
    buttons: list[tuple[str, Image.Image]] = []
    for name in ICON_NAMES:
        source_path = SOURCE_DIR / f"{name}_Source.png"
        button_path = BUTTON_DIR / f"{name}.dds"
        if button_path.exists():
            raise FileExistsError(button_path)
        icon = prepare_icon(Image.open(source_path))
        icon.save(SOURCE_DIR / f"{name}_64.png")
        button_path.write_bytes(encode_dxt3(icon))
        decoded = Image.open(button_path).convert("RGBA")
        if decoded.size != (64, 64):
            raise ValueError(f"Unexpected decoded DDS size for {name}: {decoded.size}")
        decoded.save(SOURCE_DIR / f"{name}_DDS_DecodeQA.png")
        buttons.append((name, decoded))

    buttons.append(("Wannamingo Mining", render_wannamingo_button()))
    columns = 4
    cell_width = 144
    cell_height = 156
    rows = (len(buttons) + columns - 1) // columns
    preview = Image.new("RGBA", (columns * cell_width, rows * cell_height), (4, 15, 8, 255))
    draw = ImageDraw.Draw(preview)
    font = ImageFont.load_default()
    for index, (name, icon) in enumerate(buttons):
        x = (index % columns) * cell_width
        y = (index // columns) * cell_height
        enlarged = icon.resize((112, 112), Image.Resampling.NEAREST)
        preview.alpha_composite(enlarged, (x + 16, y + 3))
        draw.text((x + 5, y + 120), name.replace("Ghoul_", ""), font=font, fill=(236, 222, 184, 255))
    preview.convert("RGB").save(SOURCE_DIR / "Ghoul_UnitButtons_Preview.png")
    print(f"Rendered {len(buttons) - 1} Ghoul buttons and one Wannamingo corporate button as 64x64 DXT3 DDS.")


if __name__ == "__main__":
    render()