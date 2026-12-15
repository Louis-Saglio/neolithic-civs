#!/usr/bin/env python3
"""Mouse cursors for stone, flint and shellfish, drawn from the mod's own resource icons.

    tools/build_cursors.py                     # writes mod/art/textures/cursors/*.png and .txt
    tools/build_cursors.py --sheet sheet.png   # also a contact sheet beside 0 A.D.'s cursors

The session GUI asks for `action-gather-<subtype>` whenever a selected gatherer
points at a resource, and for `action-return-<code>` whenever one carrying a
load points at a dropsite. A missing cursor is logged as "Can't load hotspot
for cursor" and then crashes the engine in SDL, so every stone and flint
subtype gets one (`simulation/data/resources/`: stone `rock`, `ruins`; flint
`ore`, `chert`, `obsidian`, `radiolarite`, `ruins`).

Each cursor is drawn in 0 A.D.'s style: the small arrow of its cursors in the
top left corner (taken from the installed game's `action-gather-rock`,
CC-BY-SA 3.0 as 0 A.D.'s art), the resource's picture filling the rest of the
32 x 32 square with a dark rim, and the hotspot file of that cursor (the
arrow's tip). The pictures are the mod's resource icons
(`art/textures/ui/session/icons/resources/stone.png` and `metal.png`, rendered
by `tools/make_portraits.py`), so a cursor shows what the top bar shows.
Files named as 0 A.D.'s (`action-gather-rock`, `-ore`, `-ruins`,
`action-return-stone`, `-metal`) replace them by path.

    action-gather-rock, action-return-stone          the Stone icon
    action-gather-ore, action-return-metal           the Flint icon
    action-gather-chert, -obsidian, -radiolarite     the Flint icon in the colour of that stone
    action-gather-ruins                              Stone and Flint together (one subtype name for both resources)
    action-gather-shellfish                          0 A.D.'s fish cursor (the food subtype of the Cardial cockle beds)
"""

import argparse
import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/textures/cursors"
ICONS = REPO / "mod/art/textures/ui/session/icons/resources"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")
CURSORS = "art/textures/cursors/"
SIZE = 32
# The vanilla cursor whose arrow and hotspot every cursor of the mod takes.
ARROW_SOURCE = "action-gather-rock"

CHERT = np.array([0.62, 0.50, 0.36])
OBSIDIAN = np.array([0.20, 0.20, 0.26])
RADIOLARITE = np.array([0.66, 0.28, 0.22])

# Cursor of the mod: (picture, recolouring or None).
CURSOR_SOURCES = {
    "action-gather-rock": ("stone", None),
    "action-return-stone": ("stone", None),
    "action-gather-ore": ("metal", None),
    "action-return-metal": ("metal", None),
    "action-gather-chert": ("metal", CHERT),
    "action-gather-obsidian": ("metal", OBSIDIAN),
    "action-gather-radiolarite": ("metal", RADIOLARITE),
    "action-gather-ruins": ("stone+metal", None),
    # Shellfish (the Cardial cockle beds), a food subtype of the mod: 0 A.D.'s fish cursor.
    "action-gather-shellfish": ("vanilla:action-gather-fish", None),
}

# Vanilla cursors shown above the mod's on the contact sheet.
VANILLA_SHEET = [
    "action-gather-rock",
    "action-gather-ore",
    "action-gather-ruins",
    "action-gather-tree",
    "action-gather-meat",
]


def vanilla_cursor(z: zipfile.ZipFile, name: str) -> Image.Image:
    return Image.open(io.BytesIO(z.read(f"{CURSORS}{name}.png"))).convert("RGBA")


def arrow(z: zipfile.ZipFile) -> Image.Image:
    """0 A.D.'s cursor arrow alone: the triangle x + y <= 7 of its stone cursor."""
    rgba = np.array(vanilla_cursor(z, ARROW_SOURCE))
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    rgba[x + y > 7] = 0
    return Image.fromarray(rgba, "RGBA")


def recoloured(icon: Image.Image, colour: np.ndarray) -> Image.Image:
    """The icon with its colours replaced by `colour` at each pixel's brightness, alpha kept:
    the icon's mean brightness becomes the colour, darker texels go toward black, lighter toward white."""
    rgba = np.asarray(icon, dtype=np.float64) / 255.0
    luma = rgba[..., :3] @ np.array([0.299, 0.587, 0.114])
    mid = min(max(float(np.average(luma, weights=rgba[..., 3] + 1e-6)), 0.05), 0.95)
    t = luma[..., None] / mid
    rgb = np.where(t < 1, colour * t, colour + (1 - colour) * np.clip((t - 1) / (1 / mid - 1), 0, 1))
    out = np.concatenate([np.clip(rgb, 0, 1), rgba[..., 3:]], axis=-1)
    return Image.fromarray(np.round(out * 255).astype(np.uint8), "RGBA")


def fitted(icon: Image.Image, box: int) -> Image.Image:
    """The icon cropped to what it shows and scaled to fit a square of `box` pixels."""
    icon = icon.crop(icon.getbbox())
    scale = box / max(icon.size)
    size = (max(1, round(icon.size[0] * scale)), max(1, round(icon.size[1] * scale)))
    return icon.resize(size, Image.Resampling.LANCZOS)


def picture(name: str, colour: np.ndarray | None) -> Image.Image:
    """The resource picture on a transparent 32 x 32 square where 0 A.D.'s cursors put theirs
    (right of and below the arrow), with a dark rim as theirs have."""
    canvas = Image.new("RGBA", (SIZE, SIZE))
    if name == "stone+metal":
        stone = fitted(Image.open(ICONS / "stone.png").convert("RGBA"), 23)
        flint = fitted(Image.open(ICONS / "metal.png").convert("RGBA"), 20)
        canvas.alpha_composite(stone, (3, 5))
        canvas.alpha_composite(flint, (SIZE - flint.size[0], SIZE - flint.size[1]))
    else:
        icon = Image.open(ICONS / f"{name}.png").convert("RGBA")
        if colour is not None:
            icon = recoloured(icon, colour)
        icon = fitted(icon, 30)
        # As large as 0 A.D.'s pictures: centred in the square x 2 to 31, y 3 to 31, under the arrow's tip.
        canvas.alpha_composite(icon, (2 + (30 - icon.size[0]) // 2, 3 + (29 - icon.size[1]) // 2))
    # Rim: the picture's alpha grown by one pixel, dark under the picture.
    solid = canvas.getchannel("A").point(lambda a: 255 if a > 60 else 0).filter(ImageFilter.MaxFilter(3))
    rim = Image.new("RGBA", (SIZE, SIZE), (20, 18, 16, 0))
    rim.putalpha(solid.point(lambda a: a * 160 // 255))
    rim.alpha_composite(canvas)
    return rim


def sheet(path: Path, z: zipfile.ZipFile) -> None:
    """0 A.D.'s cursors (first row) and the mod's (second row), each at 4x and 1x, on grass then on sand."""
    rows = [[vanilla_cursor(z, n) for n in VANILLA_SHEET], [Image.open(OUT / f"{n}.png") for n in CURSOR_SOURCES]]
    cols = max(len(r) for r in rows)
    cell = SIZE * 5 + 12
    height = SIZE * 4 + 8
    out = Image.new("RGBA", (cols * cell, len(rows) * 2 * height), (0, 0, 0, 255))
    for g, ground in enumerate([(84, 108, 58, 255), (196, 176, 130, 255)]):
        for r, row in enumerate(rows):
            top = (g * len(rows) + r) * height
            out.paste(ground, (0, top, cols * cell, top + height))
            for c, image in enumerate(row):
                out.alpha_composite(image.resize((SIZE * 4, SIZE * 4), Image.Resampling.NEAREST), (c * cell, top + 4))
                out.alpha_composite(image, (c * cell + SIZE * 4 + 6, top + 4))
    out.save(path)
    print(f"wrote {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sheet", type=Path, help="also write a contact sheet beside 0 A.D.'s cursors")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(GAME_ZIP) as z:
        tip = arrow(z)
        hotspot = z.read(f"{CURSORS}{ARROW_SOURCE}.txt")
        for name, (source, colour) in CURSOR_SOURCES.items():
            if source.startswith("vanilla:"):
                vanilla = source.removeprefix("vanilla:")
                vanilla_cursor(z, vanilla).save(OUT / f"{name}.png")
                (OUT / f"{name}.txt").write_bytes(z.read(f"{CURSORS}{vanilla}.txt"))
                print(f"wrote {OUT / name}.png")
                continue
            image = picture(source, colour)
            image.alpha_composite(tip)
            image.save(OUT / f"{name}.png")
            # The hotspot: the click point in pixels from the top left, the arrow's tip.
            (OUT / f"{name}.txt").write_bytes(hotspot)
            print(f"wrote {OUT / name}.png")
        if args.sheet:
            sheet(args.sheet, z)


if __name__ == "__main__":
    main()
