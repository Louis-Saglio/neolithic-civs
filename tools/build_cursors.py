#!/usr/bin/env python3
"""Mouse cursors for flint, the resource the mod puts in place of metal.

    tools/build_cursors.py          # writes mod/art/textures/cursors/*.png and .txt

The session GUI asks for `action-gather-<subtype>` whenever a selected gatherer
points at a resource, and for `action-return-<code>` whenever one carrying a
load points at a dropsite. A missing cursor is logged as "Can't load hotspot
for cursor" and then crashes the engine in SDL, so every flint subtype gets
one. Each cursor is derived from a vanilla one read from the installed game
(CC-BY-SA 3.0, as 0 A.D.'s art), recoloured:

    action-gather-ore          action-gather-rock, tinted flint grey (vanilla mines: "Flint")
    action-gather-chert        action-gather-rock, tinted chert brown
    action-gather-obsidian     action-gather-rock, tinted obsidian black
    action-gather-radiolarite  action-gather-rock, tinted radiolarite red
    action-return-metal        action-return-stone, tinted flint grey
"""

import io
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "mod/art/textures/cursors"
GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")
CURSORS = "art/textures/cursors/"

FLINT = np.array([0.42, 0.44, 0.48])
CHERT = np.array([0.62, 0.50, 0.36])
OBSIDIAN = np.array([0.16, 0.16, 0.20])
RADIOLARITE = np.array([0.62, 0.26, 0.20])

# Cursor of the mod: (vanilla cursor it is derived from, tint).
CURSOR_SOURCES = {
    "action-gather-ore": ("action-gather-rock", FLINT),
    "action-gather-chert": ("action-gather-rock", CHERT),
    "action-gather-obsidian": ("action-gather-rock", OBSIDIAN),
    "action-gather-radiolarite": ("action-gather-rock", RADIOLARITE),
    "action-return-metal": ("action-return-stone", FLINT),
}


def tinted(source: bytes, colour: np.ndarray) -> Image.Image:
    """The cursor with its colours replaced by `colour` at each pixel's brightness; outline and alpha kept."""
    rgba = np.asarray(Image.open(io.BytesIO(source)).convert("RGBA"), dtype=np.float64) / 255.0
    luma = rgba[..., :3] @ np.array([0.299, 0.587, 0.114])
    # Brightness 0.5 maps to the colour itself, black stays black, white stays white.
    rgb = np.where(
        luma[..., None] < 0.5,
        colour * luma[..., None] * 2,
        colour + (1 - colour) * (luma[..., None] * 2 - 1),
    )
    out = np.concatenate([rgb, rgba[..., 3:]], axis=-1)
    return Image.fromarray(np.round(out * 255).astype(np.uint8), "RGBA")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(GAME_ZIP) as z:
        for name, (source, colour) in CURSOR_SOURCES.items():
            tinted(z.read(f"{CURSORS}{source}.png"), colour).save(OUT / f"{name}.png")
            # The hotspot (the click point, in pixels from the top left).
            (OUT / f"{name}.txt").write_bytes(z.read(f"{CURSORS}{source}.txt"))
            print(f"wrote {OUT / name}.png")


if __name__ == "__main__":
    main()
