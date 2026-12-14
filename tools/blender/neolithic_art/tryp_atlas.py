"""The texture atlas shared by every Cucuteni-Trypillia building.

One 2048 px atlas (`textures/skins/structural/neolithic/tryp_structures.png` and its
normal map), laid out like `lbk_atlas` so that the parts of `lbk_parts` (roofs, walls,
woodstacks, fences, ovens, ruins) work on it unchanged: the regions those parts name
(`thatch`, `ridge`, `butts`, `underside`, `daub`, `gable`, `daub_plain`, `post`,
`planks`, `log_ends`, `dark`, `wattle`, `hide`, `pot`, `earth`, `stones`, `charred`...)
exist here with the civilisation's own paint, plus the materials of its houses:

- `daub`: walls plastered white and painted with red-ochre and black lines and
  triangles that stress beams, doors and windows (docs/research/cucuteni-trypillia.md,
  section 3.2), above a red plinth; the owner's colour on a painted band under the
  frieze;
- `gable`: the gable above the wall plate, painted with chevrons along the roof's
  slopes; the owner's colour on a band at its foot;
- `ridge`: the roof's ridge sealed with red clay (a hypothesis: no roof survives;
  clay cornices are attested, section 3.2);
- `platform`: the clay platform (*ploshchadka*) the house stands on, its fired edge
  (v < 0.5) and its red-painted floor (v > 0.5) (section 3.2);
- `clay_red`: red-ochre clay plaster (cornices, door frames, the horns' paint);
- `burnt_daub`: daub reddened and vitrified by the burning of a house (section 9.1);
- `earth`: the black earth of the forest-steppe grown over with turf (banks, old heaps);
- `pot`: polychrome painted ware, black spirals on white bands over an orange-red
  slip (section 6).

Palette, kept apart in value so that a village of Trypillia reads apart from one of
Linear Pottery and from its ground: walls nearly white with red and black paint,
reed thatch mid golden-brown, the ridge red, the trodden ground of the decals dark
chernozem (`tryp_ground`).
"""

from __future__ import annotations

import math

import numpy as np

from . import lbk_atlas, materials
from .texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


SIZE = 2048
NAME = "tryp_structures"

# name: (x, y, w, h) in pixels, y from the top; at least 12 px between regions.
REGIONS = {
    "thatch": (8, 8, 1024, 560),
    "daub": (1048, 8, 992, 600),
    "gable": (8, 584, 1024, 256),
    "ridge": (1048, 624, 640, 300),
    "hide": (1704, 624, 336, 300),
    "butts": (8, 856, 1024, 96),
    "underside": (8, 968, 1024, 128),
    "log_ends": (1048, 940, 124, 124),
    "dark": (1188, 940, 124, 124),
    "bone": (1328, 940, 124, 124),
    "sack": (1468, 940, 124, 124),
    "amphibolite": (1608, 940, 124, 124),
    "cord": (1748, 940, 124, 124),
    "clay_red": (1888, 940, 152, 124),
    "planks": (8, 1112, 640, 448),
    "post": (664, 1112, 192, 448),
    "wattle": (872, 1112, 640, 320),
    "platform": (1528, 1112, 512, 320),
    "stones": (872, 1448, 256, 256),
    "hide_plain": (1144, 1448, 256, 256),
    "pot": (1416, 1448, 624, 256),
    "flint": (8, 1576, 320, 256),
    "earth": (344, 1576, 304, 256),
    "grain": (664, 1576, 192, 464),
    "burnt_daub": (872, 1720, 384, 320),
    "charred": (1272, 1720, 384, 320),
    "split": (1672, 1720, 368, 152),
    "hay": (1672, 1888, 368, 152),
    "daub_plain": (8, 1848, 640, 192),
}

WHITE = hex_rgb("#ECE5D4")  # lime-white clay plaster
RED = hex_rgb("#9A3B26")  # red ochre paint
BLACK = hex_rgb("#2A221E")  # soot-black paint
SLIP = hex_rgb("#C46A3C")  # the orange-red slip of the pottery


def paint(atlas: Atlas) -> None:
    """Fill every region. Regions the models repeat along a surface wrap horizontally."""
    for name, painter, wrap_x in [
        ("thatch", reed_thatch, True),
        ("daub", lambda h, w: painted_wall(h, w, band=True), True),
        ("gable", painted_gable, False),
        ("ridge", clay_ridge, True),
        ("hide", lbk_atlas.painted_hide, False),
        ("butts", lambda h, w: _warm(materials.reed_butts(h, w), 0.78), True),
        ("underside", materials.thatch_underside, True),
        ("log_ends", materials.log_ends, False),
        ("dark", materials.dark, False),
        ("bone", materials.bone, True),
        ("sack", materials.sack, True),
        ("amphibolite", sandstone, True),
        ("cord", materials.cord, True),
        ("clay_red", red_plaster, True),
        ("planks", lambda h, w: materials.planks(h, w, boards=8), True),
        ("post", lambda h, w: lbk_atlas._graded(materials.bark_post(h, w), 0.8, 0.15), True),
        ("wattle", lambda h, w: materials.wattle(h, w, stakes=6, rods=9), True),
        ("platform", platform, True),
        ("stones", materials.hearth_stones, True),
        ("hide_plain", materials.tanned_hide, False),
        ("pot", painted_pot, True),
        ("flint", volhynian_flint, True),
        ("earth", turfed_bank, True),
        ("grain", materials.emmer, True),
        ("burnt_daub", burnt_daub, True),
        ("charred", materials.charred, True),
        ("split", lbk_atlas.split, True),
        ("hay", materials.hay, True),
        ("daub_plain", lambda h, w: painted_wall(h, w, seed=45, band=False, painted=False), True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x)


def new_atlas() -> Atlas:
    return Atlas(SIZE, REGIONS)


# ------------------------------------------------------------------ painters


def _warm(painted: Painted, value: float) -> Painted:
    """Darken a region and push it towards gold (the reed's butts under the golden thatch)."""
    rgb = painted.rgb * np.array([1.04, 0.97, 0.82]) * value
    return Painted(np.clip(rgb, 0, 1), painted.height, painted.player)


def reed_thatch(h: int, w: int, seed: int = 401, rows: int = 7) -> Painted:
    """Reed thatch (*Phragmites*, as in the experimental houses, section 3.2): straight combed stems in
    neat courses, golden-brown and more saturated than Linear Pottery's grey straw, bleached towards
    the ridge, darker and dirtier at the eaves. v = 1 at the ridge, 0 at the eaves."""
    stems = fbm((h, w), beta=1.3, seed=seed, stretch=(18.0, 1.0))
    fine = fbm((h, w), beta=1.2, seed=seed + 1, stretch=(6.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=seed + 2)
    yy = np.arange(h)[:, None] * np.ones((1, w))
    wander = (fbm((h, w), beta=3.4, seed=seed + 3, stretch=(1.0, 3.0)) - 0.5) * (h / rows) * 0.3
    course_h = h / rows
    yw = yy + wander
    phase = (yw % course_h) / course_h
    lip = smoothstep(0.86, 1.0, phase + (fine - 0.5) * 0.3)
    light, mid, dark = hex_rgb("#D6B57A"), hex_rgb("#A88550"), hex_rgb("#5E4527")
    t = np.clip((stems - 0.5) * 2.4 + 0.5 + (fine - 0.5) * 0.5, 0, 1)
    rgb = mix(dark, mid, np.clip(t * 1.7, 0, 1))
    rgb = mix(rgb, light, np.clip(t * 1.7 - 0.85, 0, 1))
    rgb = mix(rgb, hex_rgb("#8C7A5C"), smoothstep(0.55, 0.8, blotch)[..., None] * 0.35)  # weathered grey
    eaves = np.linspace(0, 1, h)[:, None] * np.ones((1, w))  # 1 at the eaves
    rgb *= (1.0 - 0.45 * lip)[..., None]
    rgb *= (0.82 + 0.24 * phase)[..., None]
    rgb *= (1.08 - 0.22 * smoothstep(0.55, 1.0, eaves))[..., None]
    height = -lip * 5.0 + stems * 2.0 + phase * 1.5
    return Painted(np.clip(rgb, 0, 1), height)


def _plaster(h: int, w: int, seed: int, colour: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Hand-smoothed clay plaster of a colour: soft patches, trowel marks, hairline cracks."""
    big = fbm((h, w), beta=3.2, seed=seed)
    mid = fbm((h, w), beta=2.0, seed=seed + 1)
    grain = fbm((h, w), beta=0.9, seed=seed + 2)
    rgb = colour * (0.9 + 0.14 * big + 0.06 * grain)[..., None]
    rgb = mix(rgb, colour * 0.8, smoothstep(0.6, 0.85, mid)[..., None] * 0.35)
    # Hairline cracks: short and broken (a noise level crossed, kept only where a second noise allows), faint.
    crack_field = fbm((h, w), beta=2.6, seed=seed + 3)
    cracks = smoothstep(0.006, 0.0, np.abs(crack_field - 0.5)) * smoothstep(0.62, 0.75, fbm((h, w), 2.0, seed + 6))
    rgb *= (1 - 0.25 * cracks)[..., None]
    height = big * 4.0 + grain * 1.0 - cracks * 2.0
    return rgb, height


def painted_wall(h: int, w: int, seed: int = 421, band: bool = True, painted: bool = True) -> Painted:
    """The plastered wall of a house, v = 0 at its foot, 1 under the eaves (section 3.2: walls plastered and
    painted white and/or red, with lines and triangles that stress roof beams, doors and windows).

    A red plinth with a black line over it; on the white, double red lines where the beams stand (twice per
    repeat); under the eaves a frieze of red triangles hanging over black ones between two black lines; with
    `band`, a band in the owner's colour under the frieze. `painted=False` gives the plain white plaster."""
    rgb, height = _plaster(h, w, seed, WHITE)
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))  # 1 at the top row
    u = np.arange(w)[None, :] * np.ones((h, 1)) / w
    rough = (fbm((h, w), beta=1.4, seed=seed + 7) - 0.5) * 0.012
    player = np.zeros((h, w))
    if painted:

        def hband(lo: float, hi: float) -> np.ndarray:
            return smoothstep(lo - 0.004, lo + 0.004, v + rough) * smoothstep(hi + 0.004, hi - 0.004, v + rough)

        # The red plinth and its black edge.
        rgb = mix(
            rgb, RED * (0.92 + 0.1 * fbm((h, w), beta=2.0, seed=seed + 8))[..., None], hband(-0.1, 0.15)[..., None]
        )
        rgb = mix(rgb, BLACK, hband(0.15, 0.175)[..., None])
        # Beam marks: a pair of red lines twice per repeat, from the plinth to the band.
        cell = (u * 2) % 1.0
        pair = np.minimum(np.abs(cell - 0.47), np.abs(cell - 0.53))
        beams = smoothstep(0.012, 0.006, pair + rough * 0.5) * hband(0.175, 0.6)
        rgb = mix(rgb, RED, beams[..., None])
        # Frieze: two black lines, red triangles hanging from the upper one over black ones rising from the lower.
        lo_line, hi_line = 0.72, 0.9
        rgb = mix(rgb, BLACK, (hband(lo_line - 0.02, lo_line) + hband(hi_line, hi_line + 0.02))[..., None])
        tri = (u * 8) % 1.0
        tooth = np.abs(tri - 0.5) * 2  # 0 at the middle of a tooth, 1 at its edges
        span = hi_line - lo_line
        red_tri = (v < hi_line) & (v > hi_line - span * (1 - tooth) * 0.95)
        black_tri = (v > lo_line) & (v < lo_line + span * tooth * 0.95) & ~red_tri
        rgb = mix(rgb, RED, red_tri[..., None] * 1.0)
        rgb = mix(rgb, BLACK, black_tri[..., None] * 0.92)
        if band:
            # The owner's band, between the beam marks and the frieze.
            inside = hband(0.6, 0.7)
            rgb = mix(rgb, materials.PALE_PAINT * 0.95, inside[..., None])
            player = inside * 0.92
    # Splashed at the foot, shaded under the eaves.
    splash = smoothstep(0.08, 0.0, v + (fbm((h, w), beta=2.2, seed=seed + 9) - 0.5) * 0.06)
    rgb = mix(rgb, hex_rgb("#4A3A2C"), splash[..., None] * 0.55)
    rgb *= (1 - 0.35 * smoothstep(0.92, 1.0, v))[..., None]
    return Painted(np.clip(rgb, 0, 1), height, player)


def painted_gable(h: int, w: int, seed: int = 431) -> Painted:
    """The gable above the wall plate (v = 0 at the plate, 1 at the ridge; u across the wall): white plaster
    painted with chevrons that follow the roof's slopes, red, black and red, and the owner's colour on a
    band at the foot (the painting of the motifs is a hypothesis drawn from the walls and the pottery)."""
    rgb, height = _plaster(h, w, seed, WHITE)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    v = 1 - yy / (h - 1)
    u = xx / (w - 1)
    rough = (fbm((h, w), beta=1.3, seed=seed + 1) - 0.5) * 0.015
    edge = (1 - 2 * np.abs(u - 0.5)) - v + rough  # distance below the roof's slope, in v units

    def stripe(c: float, half: float) -> np.ndarray:
        return smoothstep(half + 0.006, half - 0.006, np.abs(edge - c))

    rgb = mix(rgb, RED, stripe(0.07, 0.035)[..., None])
    rgb = mix(rgb, BLACK, stripe(0.16, 0.018)[..., None])
    rgb = mix(rgb, RED, stripe(0.24, 0.025)[..., None])
    # Little black triangles hanging under the last chevron.
    tri = (u * 14) % 1.0
    tooth = 1 - np.abs(tri - 0.5) * 2
    teeth = (edge > 0.27) & (edge < 0.27 + 0.1 * tooth)
    rgb = mix(rgb, BLACK, teeth[..., None] * 0.9)
    band = smoothstep(0.004, 0.012, v) * smoothstep(0.2, 0.19, v)
    rgb = mix(rgb, materials.PALE_PAINT * 0.95, band[..., None])
    rgb = mix(rgb, BLACK, (smoothstep(0.21, 0.205, v) * smoothstep(0.195, 0.2, v))[..., None])
    rgb *= (1 - 0.25 * smoothstep(0.75, 1.0, v))[..., None]
    return Painted(np.clip(rgb, 0, 1), height, band * 0.92)


def clay_ridge(h: int, w: int, seed: int = 441) -> Painted:
    """The ridge sealed with red clay over the reed: hand-pressed lumps, cracked, darker where rain runs."""
    rgb, height = _plaster(h, w, seed, hex_rgb("#A4512F"))
    lumps = fbm((h, w), beta=2.6, seed=seed + 5, stretch=(1.0, 2.0))
    rgb *= (0.85 + 0.25 * lumps)[..., None]
    return Painted(np.clip(rgb, 0, 1), height + lumps * 3.0)


def red_plaster(h: int, w: int, seed: int = 451) -> Painted:
    rgb, height = _plaster(h, w, seed, RED * 1.08)
    return Painted(np.clip(rgb, 0, 1), height)


def platform(h: int, w: int, seed: int = 461) -> Painted:
    """The clay platform: v < 0.5 its edge, clay fired in layers over split logs; v > 0.5 its top, the floor
    plaster painted red and worn pale where people walk (section 3.2)."""
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))
    edge_rgb, edge_h = _plaster(h, w, seed, hex_rgb("#B07048"))
    layers = 0.5 + 0.5 * np.sin(v * math.pi * 9 + fbm((h, w), beta=2.0, seed=seed + 1) * 3)
    edge_rgb = edge_rgb * (0.85 + 0.2 * layers)[..., None]
    logs = smoothstep(0.08, 0.0, v - 0.04) * 0.6  # the log ends of the bed under the clay
    edge_rgb = mix(edge_rgb, materials.OAK_DARK, logs[..., None])
    top_rgb, top_h = _plaster(h, w, seed + 2, hex_rgb("#A64A30"))
    worn = smoothstep(0.55, 0.8, fbm((h, w), beta=2.4, seed=seed + 3))
    top_rgb = mix(top_rgb, hex_rgb("#C9A27C"), worn[..., None] * 0.5)
    top = v > 0.5
    rgb = np.where(top[..., None], top_rgb, edge_rgb)
    return Painted(np.clip(rgb, 0, 1), np.where(top, top_h, edge_h + layers * 2))


def burnt_daub(h: int, w: int, seed: int = 471) -> Painted:
    """Daub after the burning (section 9.1): fired orange-red lumps, black where the fire smothered, grey and
    glassy where it vitrified, with the imprints of the split timber."""
    cells = fbm((h, w), beta=2.2, seed=seed)
    fine = fbm((h, w), beta=1.0, seed=seed + 1)
    rgb = mix(hex_rgb("#7E3320"), hex_rgb("#D07A44"), np.clip(cells * 1.4 - 0.2, 0, 1))
    rgb *= (0.85 + 0.25 * fine)[..., None]
    soot = smoothstep(0.62, 0.78, fbm((h, w), beta=2.8, seed=seed + 2))
    rgb = mix(rgb, hex_rgb("#2A201C"), soot[..., None] * 0.8)
    glass = smoothstep(0.7, 0.82, fbm((h, w), beta=2.4, seed=seed + 3))
    rgb = mix(rgb, hex_rgb("#6E7064"), glass[..., None] * 0.7)
    yy = np.arange(h)[:, None] * np.ones((1, w))
    imprints = smoothstep(0.85, 1.0, np.abs(np.sin(yy / h * math.pi * 7 + fine * 2)))
    rgb *= (1 - 0.3 * imprints)[..., None]
    gaps = smoothstep(0.02, 0.0, np.abs(fbm((h, w), beta=3.0, seed=seed + 4) - 0.5))
    rgb *= (1 - 0.6 * gaps)[..., None]
    return Painted(np.clip(rgb, 0, 1), cells * 5 - gaps * 4 - imprints * 1.5)


def painted_pot(h: int, w: int, seed: int = 481) -> Painted:
    """Cucuteni-Trypillia painted ware (section 6): an orange-red slip, a white band on the shoulder carrying
    black running spirals, black lines framing it, the foot plain and darker. u wraps round the pot, v runs
    from the foot (0) to the mouth (1)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    v = 1 - yy / (h - 1)
    u = xx / w
    clay = fbm((h, w), beta=2.0, seed=seed)
    rgb = SLIP * (0.88 + 0.2 * clay)[..., None]
    rgb = mix(rgb, SLIP * 0.7, smoothstep(0.3, 0.1, v)[..., None])
    lo, hi = 0.4, 0.86
    band = smoothstep(lo - 0.01, lo + 0.01, v) * smoothstep(hi + 0.01, hi - 0.01, v)
    rgb = mix(rgb, hex_rgb("#EDE2C8") * (0.9 + 0.1 * clay)[..., None], band[..., None])
    # Running spirals: four per turn, two coils each, joined by S-curves.
    cell_u = (u * 4) % 1.0
    for cx, cy, turn in ((0.27, 0.68, 1), (0.73, 0.58, -1)):
        dx = (cell_u - cx) * w / 4
        dy = (v - cy) * h
        r = np.hypot(dx, dy) / (h * 0.2)
        a = np.arctan2(dy, dx) * turn
        coil = np.abs(((r * 2.2 - a / (2 * math.pi)) % 1.0) - 0.5)
        line = smoothstep(0.16, 0.08, coil) * (r < 1.0) * band
        rgb = mix(rgb, BLACK, line[..., None])
    for c in (lo, hi, 0.93):
        rgb = mix(rgb, BLACK, smoothstep(0.012, 0.005, np.abs(v - c))[..., None])
    return Painted(np.clip(rgb, 0, 1), clay * 0.8)


def sandstone(h: int, w: int, seed: int = 491) -> Painted:
    """Grey-brown sandstone (querns, shaft-hole axe blanks, grinding troughs; section 5.3)."""
    base = fbm((h, w), beta=1.6, seed=seed)
    big = fbm((h, w), beta=3.0, seed=seed + 1)
    rgb = mix(hex_rgb("#7C6E5C"), hex_rgb("#B4A68C"), np.clip(base * 0.6 + big * 0.6 - 0.1, 0, 1))
    return Painted(np.clip(rgb, 0, 1), base * 2 + big * 3)


def volhynian_flint(h: int, w: int, seed: int = 501) -> Painted:
    """Volhynian flint (section 5.3): grey and black nodules, a pale cortex on some."""
    nod = materials.flint_nodules(h, w, seed=seed)
    grey = nod.rgb.mean(axis=2, keepdims=True)
    rgb = (nod.rgb * 0.3 + grey * 0.7) * np.array([0.95, 0.97, 1.02])
    return Painted(np.clip(rgb, 0, 1), nod.height)


def turfed_bank(h: int, w: int, seed: int = 521) -> Painted:
    """Dug black earth grown over with turf (the ditch's bank, old heaps): olive-brown grass in tufts over
    dark clods showing through, light enough under the bank's ambient occlusion not to read as a black wall on grass."""
    soil = chernozem(h, w, seed=seed)
    tufts = fbm((h, w), beta=1.2, seed=seed + 1)
    patches = smoothstep(0.35, 0.65, fbm((h, w), beta=2.6, seed=seed + 2))
    grass = mix(hex_rgb("#7C7A44"), hex_rgb("#ACA466"), tufts)
    cover = np.clip(patches * 0.6 + 0.45, 0, 1) * smoothstep(0.2, 0.4, tufts)
    rgb = mix(soil.rgb * 1.7, grass, cover[..., None])
    return Painted(np.clip(rgb, 0, 1), soil.height * (1 - cover) + tufts * 2.0)


def chernozem(h: int, w: int, seed: int = 511) -> Painted:
    """Dug black earth of the forest-steppe (banks, spoil, pit rims): dark brown-black clods."""
    loess = materials.loess(h, w, seed=seed)
    grey = loess.rgb.mean(axis=2, keepdims=True)
    rgb = (loess.rgb * 0.5 + grey * 0.5) * np.array([0.52, 0.45, 0.4])
    return Painted(np.clip(rgb, 0, 1), loess.height)
