"""The texture atlas shared by every Linear Pottery building.

One 2048 px atlas (`textures/skins/structural/neolithic/lbk_structures.png` and
its normal map) holds every material of the civilisation's buildings, their
foundations and their ruins: one palette for the whole village, and a single
texture for the engine to load. Region names follow the convention of
`parts.py` (`thatch`, `ridge`, `butts`, `underside`, `daub`, `planks`, `post`,
`hide`, `dark`, `wattle`) plus the yard materials below.

Player colour (alpha 0 in the colour texture): the broad painted band of
`daub`, the band across the painted `gable`, the paint on the `hide` curtains,
covers and banners. Nothing else.

Palette: the materials are kept apart in value so that a building separates from
its ground and its neighbours, as 0 A.D.'s painted buildings do: aged grey-brown
thatch (mid), pale clay daub (light), dark timber, the trodden ground of the decals
darker than the daub (`lbk_ground`). Walls darken at their foot (splash) and under
the eaves; each building adds its own baked occlusion (`ao.py`).
"""

from __future__ import annotations

import numpy as np

from . import materials
from .texture import Atlas, Painted


SIZE = 2048
NAME = "lbk_structures"

# name: (x, y, w, h) in pixels, y from the top; at least 12 px between regions.
REGIONS = {
    "thatch": (8, 8, 1024, 560),
    "gable": (8, 584, 1024, 192),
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
        ("thatch", lambda h, w: aged_thatch(h, w, seed=1, rows=6), True),
        ("gable", painted_gable, False),
        ("daub", lambda h, w: daub(h, w, band=True), True),
        ("ridge", ridge, True),
        ("hide", painted_hide, False),
        ("butts", lambda h, w: _graded(materials.reed_butts(h, w), 0.72, 0.3), True),
        ("underside", materials.thatch_underside, True),
        ("log_ends", materials.log_ends, False),
        ("dark", materials.dark, False),
        ("shell", materials.spondylus, True),
        ("sack", materials.sack, True),
        ("bone", materials.bone, True),
        ("amphibolite", materials.rough_amphibolite, True),
        ("cord", materials.cord, True),
        ("planks", lambda h, w: materials.planks(h, w, boards=8), True),
        ("post", lambda h, w: _graded(materials.bark_post(h, w), 0.78, 0.15), True),
        ("bark", materials.bark_sheet, True),
        ("wattle", lambda h, w: materials.wattle(h, w, stakes=6, rods=9), True),
        ("stones", materials.hearth_stones, True),
        ("hide_plain", materials.tanned_hide, False),
        ("pot", materials.lbk_pot, True),
        ("flint", materials.flint_nodules, True),
        ("earth", fresh_earth, True),
        ("daub_plain", lambda h, w: daub(h, w, seed=45, band=False), True),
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


# ------------------------------------------------------------------ palette of the village


def _graded(painted: Painted, value: float, desaturate: float) -> Painted:
    """Darken (value < 1) and desaturate a painted region, keeping its relief and player mask."""
    rgb = painted.rgb
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = (rgb * (1 - desaturate) + grey * desaturate) * value
    return Painted(np.clip(rgb, 0, 1), painted.height, painted.player)


def aged_thatch(h: int, w: int, seed: int = 1, rows: int = 6) -> Painted:
    """Thatch after a few years: grey-brown straw, courses laid by hand (wavy, uneven lips), darker
    weathered and mossy patches, the lower courses dirtier. v = 1 at the ridge, 0 at the eaves."""
    from .texture import fbm, hex_rgb, mix, smoothstep

    strands = fbm((h, w), beta=1.6, seed=seed, stretch=(10.0, 1.0))
    fine = fbm((h, w), beta=1.4, seed=seed + 1, stretch=(4.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=seed + 2)
    yy = np.arange(h)[:, None] * np.ones((1, w))
    # Courses wander: the lip of each course is shifted by a slow noise along the roof.
    wander = (fbm((h, w), beta=3.2, seed=seed + 4, stretch=(1.0, 3.0)) - 0.5) * (h / rows) * 0.55
    course_h = h / rows
    yw = yy + wander
    phase = (yw % course_h) / course_h
    course_id = np.floor(yw / course_h).astype(int)
    rng = np.random.RandomState(seed + 7)
    shift = rng.uniform(-0.1, 0.1, rows + 3)[np.clip(course_id + 1, 0, rows + 2)]
    lip = smoothstep(0.8, 1.0, phase + (fine - 0.5) * 0.6)
    light, mid, dark = hex_rgb("#D2BC8A"), hex_rgb("#A99268"), hex_rgb("#64553C")
    t = np.clip((strands - 0.5) * 2.0 + 0.5 + shift + (fine - 0.5) * 0.7, 0, 1)
    rgb = mix(dark, mid, np.clip(t * 1.6, 0, 1))
    rgb = mix(rgb, light, np.clip(t * 1.6 - 0.8, 0, 1))
    rgb = mix(rgb, hex_rgb("#77705A"), smoothstep(0.5, 0.78, blotch) * 0.45)  # grey weathering
    eaves = np.linspace(0, 1, h)[:, None] * np.ones((1, w))  # 1 at the eaves
    moss = smoothstep(0.7, 0.85, fbm((h, w), beta=3.0, seed=seed + 3)) * smoothstep(0.3, 1.0, eaves)
    rgb = mix(rgb, hex_rgb("#4F5532"), moss[..., None] * 0.55)
    rgb *= (1.0 - 0.4 * lip)[..., None]
    rgb *= (0.8 + 0.28 * phase)[..., None]
    rgb *= (0.92 + 0.16 * fine)[..., None]
    rgb *= (1.0 - 0.18 * smoothstep(0.6, 1.0, eaves))[..., None]  # dirtier towards the eaves
    height = -lip * 5.0 + strands * 1.5 + phase * 2.0
    return Painted(np.clip(rgb, 0, 1), height)


def ridge(h: int, w: int) -> Painted:
    """The ridge capping: darker, older straw in uneven bundles bound by cords."""
    from .texture import fbm, smoothstep

    base = aged_thatch(h, w, seed=11, rows=2)
    xs = np.arange(w)[None, :] + (fbm((h, w), beta=2.5, seed=12) - 0.5) * w / 10
    cords = smoothstep(0.88, 1.0, np.abs(np.sin(xs / w * np.pi * 8)))
    uneven = 0.85 + 0.3 * fbm((h, w), beta=3.0, seed=13, stretch=(1.0, 4.0))
    rgb = base.rgb * (1 - 0.35 * cords[..., None]) * 0.78 * uneven[..., None]
    return Painted(np.clip(rgb, 0, 1), base.height - cords * 3.0)


def daub(h: int, w: int, seed: int = 41, band: bool = True) -> Painted:
    """Pale clay daub over wattle (v = 0 at the ground, 1 under the eaves): lighter and cooler than the thatch
    and the ground, splashed dark at its foot, shaded under the eaves; with `band`, a broad band painted in the
    owner's colour high on the wall (0.8 m, from 56 to 72 % of its height, below the shade of the eaves), its edges
    zigzag like the pots'."""
    from .texture import fbm, hex_rgb, mix, smoothstep

    base = materials.daub(h, w, seed=seed, band=False)
    grey = base.rgb.mean(axis=2, keepdims=True)
    rgb = mix(base.rgb, grey * np.array([1.06, 1.0, 0.9]), 0.3) * 1.08
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))  # 1 at the top row
    splash = smoothstep(0.16, 0.0, v + (fbm((h, w), beta=2.2, seed=seed + 9) - 0.5) * 0.1)
    rgb = mix(rgb, hex_rgb("#4D3E2C"), splash[..., None] * 0.65)
    rgb *= (1 - 0.45 * smoothstep(0.86, 1.0, v))[..., None]
    player = np.zeros((h, w))
    if band:
        x = np.arange(w)[None, :] * np.ones((h, 1))
        period = w / 6.0
        zig = np.abs((x % period) / period * 2 - 1) - 0.5  # triangle wave -0.5..0.5
        lo, hi = 0.56 + zig * 0.035, 0.72 - zig * 0.035
        inside = smoothstep(lo - 0.006, lo + 0.006, v) * smoothstep(hi + 0.006, hi - 0.006, v)
        rgb = mix(rgb, materials.PALE_PAINT * 0.95, inside[..., None])
        player = inside * 0.92
    return Painted(np.clip(rgb, 0, 1), base.height, player)


def painted_gable(h: int, w: int) -> Painted:
    """The gable of a house above the wall plate (v = 0 at the plate, 1 at the ridge): pale daub painted with
    bands taken from the pots' incised motifs, red ochre and white, and a band in the owner's colour (the
    painting is a hypothesis: daub fragments show no paint, the motifs are the pottery's)."""
    from .texture import fbm, hex_rgb, mix, smoothstep

    base = daub(h, w, seed=47, band=False)
    rgb = base.rgb.copy()
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))
    x = np.arange(w)[None, :] * np.ones((h, 1)) / w
    ochre, white = hex_rgb("#8E3B24"), hex_rgb("#E8DFC8")
    rough = (fbm((h, w), beta=1.2, seed=48) - 0.5) * 0.012

    def stripe(c: float, half: float) -> np.ndarray:
        return smoothstep(half + 0.006, half - 0.006, np.abs(v - c + rough))

    # Lower frieze: an ochre band with a white zigzag running through it.
    rgb = mix(rgb, ochre, stripe(0.12, 0.07)[..., None])
    zig = np.abs((x * 14) % 1.0 * 2 - 1)
    rgb = mix(rgb, white, (smoothstep(0.022, 0.012, np.abs(v - (0.07 + zig * 0.1))) * stripe(0.12, 0.07))[..., None])
    # The owner's band, edged in white.
    rgb = mix(rgb, white, stripe(0.34, 0.11)[..., None])
    player = stripe(0.34, 0.085)
    rgb = mix(rgb, materials.PALE_PAINT, player[..., None])
    # Upper: a running meander (spiral hooks) in ochre.
    phase = (x * 9) % 1.0
    hook = smoothstep(0.03, 0.015, np.abs(np.hypot(phase - 0.5, (v - 0.58) * 4.5) - 0.32)) * (v > 0.48) * (v < 0.7)
    rgb = mix(rgb, ochre, np.clip(hook + stripe(0.5, 0.012) + stripe(0.66, 0.012), 0, 1)[..., None])
    rgb *= (0.9 + 0.2 * fbm((h, w), beta=2.0, seed=49))[..., None]
    return Painted(np.clip(rgb, 0, 1), base.height, player * 0.92)


def painted_hide(h: int, w: int) -> Painted:
    """A tanned hide, darker at its ragged edge, painted with broad bands in the owner's colour: door curtains,
    covers and banners read as hides with paint on them, not as flat cloth of the colour."""
    from .texture import fbm, hex_rgb, mix, smoothstep

    tan = materials.tanned_hide(h, w)
    rgb = tan.rgb * 0.9
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
    ragged = edge + (fbm((h, w), beta=2.0, seed=72) - 0.5) * 0.05
    rgb = mix(rgb, hex_rgb("#3E2B1C"), smoothstep(0.07, 0.0, ragged)[..., None] * 0.8)
    # Three broad bands with a zigzag between them.
    v = yy / h
    zig = np.abs((xx / w * 5) % 1.0 * 2 - 1)
    bands = np.zeros((h, w))
    for c in (0.2, 0.5, 0.8):
        bands = np.maximum(bands, smoothstep(0.1, 0.085, np.abs(v - c + (zig - 0.5) * 0.06)))
    bands *= smoothstep(0.05, 0.09, ragged)
    folds = 0.88 + 0.24 * fbm((h, w), beta=1.8, seed=73, stretch=(1.0, 6.0))
    rgb = mix(rgb, materials.PALE_PAINT, bands[..., None]) * folds[..., None]
    return Painted(np.clip(rgb, 0, 1), tan.height + folds * 2.0, bands * 0.92)


def fresh_earth(h: int, w: int) -> Painted:
    """Dug loess and topsoil (banks, spoil, pit rims): darker brown clods than the trodden ground."""
    loess = materials.loess(h, w)
    grey = loess.rgb.mean(axis=2, keepdims=True)
    rgb = (loess.rgb * 0.75 + grey * 0.25) * np.array([0.74, 0.66, 0.56])
    return Painted(np.clip(rgb, 0, 1), loess.height)
