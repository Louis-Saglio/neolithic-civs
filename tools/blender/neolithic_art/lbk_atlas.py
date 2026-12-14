"""The texture atlas shared by every Linear Pottery building.

One 2048 px atlas (`textures/skins/structural/neolithic/lbk_structures.png` and
its normal map) holds every material of the civilisation's buildings, their
foundations and their ruins: one palette for the whole village, and a single
texture for the engine to load. Region names follow the convention of
`parts.py` (`thatch`, `ridge`, `butts`, `underside`, `daub`, `planks`, `post`,
`hide`, `dark`, `wattle`) plus the yard materials below.

Player colour (alpha 0 in the colour texture): the painted ochre zigzag of
`daub`, the `hide` curtains and covers, the `pot_player` band. Nothing else.
"""

from __future__ import annotations

import numpy as np

from . import materials
from .texture import Atlas, Painted


SIZE = 2048
NAME = "lbk_structures"

# name: (x, y, w, h) in pixels, y from the top; at least 12 px between regions.
REGIONS = {
    "thatch": (8, 8, 1024, 768),
    "daub": (1048, 8, 992, 600),
    "ridge": (1048, 624, 640, 300),
    "hide": (1704, 624, 336, 300),
    "butts": (8, 792, 1024, 96),
    "underside": (8, 904, 1024, 160),
    "log_ends": (1048, 940, 124, 124),
    "dark": (1188, 940, 124, 124),
    "shell": (1328, 940, 124, 124),
    "sack": (1468, 940, 124, 124),
    "bone": (1608, 940, 124, 124),
    "amphibolite": (1748, 940, 124, 124),
    "cord": (1888, 940, 152, 124),
    "planks": (8, 1080, 640, 480),
    "post": (664, 1080, 192, 512),
    "bark": (872, 1080, 384, 384),
    "wattle": (1272, 1080, 768, 384),
    "stones": (872, 1480, 256, 256),
    "hide_plain": (1144, 1480, 256, 256),
    "pot": (1416, 1480, 624, 256),
    "flint": (8, 1576, 320, 256),
    "earth": (344, 1576, 304, 256),
    "daub_plain": (8, 1848, 640, 192),
    "grain": (664, 1608, 192, 432),
    "hay": (872, 1752, 384, 288),
    "charred": (1272, 1752, 384, 288),
    "split": (1672, 1752, 368, 288),
}


def paint(atlas: Atlas) -> None:
    """Fill every region. Regions the models repeat along a surface wrap horizontally."""
    for name, painter, wrap_x in [
        ("thatch", lambda h, w: materials.thatch(h, w, seed=1, bundle_rows=7), True),
        ("daub", materials.daub, True),
        ("ridge", materials.thatch_ridge, True),
        ("hide", materials.hide, False),
        ("butts", materials.reed_butts, True),
        ("underside", materials.thatch_underside, True),
        ("log_ends", materials.log_ends, False),
        ("dark", materials.dark, False),
        ("shell", materials.spondylus, True),
        ("sack", materials.sack, True),
        ("bone", materials.bone, True),
        ("amphibolite", materials.polished_stone, True),
        ("cord", materials.cord, True),
        ("planks", lambda h, w: materials.planks(h, w, boards=8), True),
        ("post", materials.bark_post, True),
        ("bark", materials.bark_sheet, True),
        ("wattle", lambda h, w: materials.wattle(h, w, stakes=6, rods=9), True),
        ("stones", materials.hearth_stones, True),
        ("hide_plain", materials.tanned_hide, False),
        ("pot", materials.lbk_pot, True),
        ("flint", materials.flint_nodules, True),
        ("earth", materials.loess, True),
        ("daub_plain", lambda h, w: materials.daub(h, w, seed=45, band=False), True),
        ("grain", materials.emmer, True),
        ("hay", materials.hay, True),
        ("charred", materials.charred, True),
        ("split", split, True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x)


def split(h: int, w: int) -> Painted:
    """Fresh split oak (boards, split faces, wedges), its first 27 % weathered: the palisade's stakes after a few
    winters, grey-brown, darker at the foot (u 0-0.27 of the region, `lbk_defences.WEATHERED`)."""
    fresh = materials.split_oak(h, w, stakes=5)
    cut = round(w * 0.27)
    old = materials.split_oak(h, cut, seed=117, stakes=2)
    grey = old.rgb.mean(axis=2, keepdims=True)
    rgb = (0.45 * old.rgb + 0.55 * grey) * np.array([0.62, 0.58, 0.54])
    foot = np.linspace(0, 1, h)[:, None, None]  # 1 at the foot (v = 0 is the image's last row)
    rgb *= 1 - 0.35 * np.clip((foot - 0.7) / 0.3, 0, 1)
    out = fresh.rgb.copy()
    out[:, :cut] = rgb
    height = fresh.height.copy()
    height[:, :cut] = old.height
    return Painted(np.clip(out, 0, 1), height)


def new_atlas() -> Atlas:
    return Atlas(SIZE, REGIONS)
