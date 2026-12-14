#!/usr/bin/env python3
"""Make the Yamnaya clothing textures from the Linear Pottery ones.

The Yamnaya wore hide and fur, no woven cloth (docs/civs/yamnaya.md, section
14). Their people use the Linear Pottery bodies and animations; this script
recolours the pale linen of the Linear Pottery tunics and dresses into hide
tones (each output a different hide), keeps skin, belts and dark details, and
adds a mottled grain and an ochre-red band at the hem. The output is
committed; rerun after the Linear Pottery textures change.

    tools/make_hide_skins.py
"""

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image


REPO = Path(__file__).resolve().parent.parent
SKINS = REPO / "mod/art/textures/skins/skeletal/neolithic"

# Source texture -> (output, hide colour (light), hide colour (dark), seed).
JOBS = {
    "lbk_tunic_01": ("yamn_hide_tunic_01", (176, 136, 92), (104, 72, 44), 1),
    "lbk_tunic_02": ("yamn_hide_tunic_02", (150, 112, 74), (86, 60, 38), 2),
    "lbk_tunic_03": ("yamn_hide_tunic_03", (190, 160, 118), (120, 92, 60), 3),
    "lbk_dress_01": ("yamn_hide_dress_01", (170, 128, 86), (98, 68, 42), 4),
    "lbk_dress_02": ("yamn_hide_dress_02", (186, 150, 104), (112, 84, 54), 5),
    "lbk_dress_03": ("yamn_hide_dress_03", (140, 100, 66), (80, 54, 34), 6),
    # Bare chest painted with ochre (Dagger bearer): hide leggings recoloured, the player-coloured hip wrap kept.
    "lbk_raider_01": ("yamn_hide_raider_01", (176, 136, 92), (104, 72, 44), 7),
    "lbk_raider_02": ("yamn_hide_raider_02", (150, 112, 74), (86, 60, 38), 8),
    "lbk_raider_03": ("yamn_hide_raider_03", (190, 160, 118), (120, 92, 60), 9),
}


def mottle(shape, seed):
    """Smooth random blotches in [0, 1], the grain of a tanned hide."""
    rng = np.random.default_rng(seed)
    noise = np.zeros(shape)
    for cells in (4, 9, 23):
        small = rng.random((cells, cells))
        image = Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.Resampling.BICUBIC)
        noise += np.asarray(image, dtype=float) / 255 / cells**0.3
    noise -= noise.min()
    return noise / max(noise.max(), 1e-6)


def recolour(source, light, dark, seed, keep_player=False):
    rgba = np.asarray(source.convert("RGBA"), dtype=float)
    rgb = rgba[..., :3] / 255
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape)
    saturation, value = hsv[..., 1], hsv[..., 2]
    # Linen: pale and nearly grey. Skin is orange and saturated; belts and seams are dark.
    cloth = np.clip((0.42 - saturation) / 0.1, 0, 1) * np.clip((value - 0.35) / 0.1, 0, 1)
    if keep_player:  # leave the owner's colour (alpha 0) as it is
        cloth = cloth * (rgba[..., 3] > 127)
    shade = np.clip((value - 0.45) / 0.5, 0, 1)[..., None]
    grain = mottle(rgb.shape[:2], seed)[..., None]
    hide = np.array(dark) / 255 + (np.array(light) - np.array(dark)) / 255 * np.clip(0.35 * shade + 0.65 * grain, 0, 1)
    out = rgb * (1 - cloth[..., None]) + hide * cloth[..., None]
    # An ochre-red band along the bottom rows of the cloth (the hem).
    rows = np.arange(rgb.shape[0])[:, None] / rgb.shape[0]
    hem = ((rows > 0.86) & (rows < 0.9)) * cloth
    out = out * (1 - 0.6 * hem[..., None]) + np.array([0.62, 0.26, 0.16]) * 0.6 * hem[..., None]
    result = np.concatenate([np.clip(out, 0, 1) * 255, rgba[..., 3:]], axis=-1).astype(np.uint8)
    return Image.fromarray(result, "RGBA")


def main():
    for name, (out, light, dark, seed) in JOBS.items():
        source = Image.open(SKINS / f"{name}.png")
        recolour(source, light, dark, seed, keep_player=name.startswith("lbk_raider")).save(SKINS / f"{out}.png")
        print(f"[skins] {out}.png from {name}.png")


if __name__ == "__main__":
    main()
