"""The texture atlas shared by every Yamnaya building (`textures/skins/structural/neolithic/yamn_structures.png`).

The steppe palette, kept apart from the Linear Pottery village (pale daub, grey-brown straw) and from the
painted clay of Cucuteni-Trypillia: golden reed mats painted in red, white and black bands (the grave mats
and wagon tilts of docs/research/yamnaya.md, sections 6 and 9), dark brown hides and fleeces, grey-olive reed
thatch over turf, black steppe earth, pale grey limestone for the walls and stelae of the west (section 3),
red ochre, copper and green malachite (sections 5 and 6). Felt and woven cloth are left out (section 11: not
found for the period).

The wagon regions (`wheel`, `mat`, `oak`, `boards`, `end_grain`, `cord`, `sack`, `yamn_pot`) are painted by
tools/build_vehicles.py's painters, so that the wagons standing in the camps are the wagons that drive.

Player colour (alpha 0 in the colour texture): the plain band of the painted `mat`, the bands of `hide_paint`.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

from . import materials
from .texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


SIZE = 2048
NAME = "yamn_structures"

# name: (x, y, w, h) in pixels, y from the top; at least 12 px between regions.
REGIONS = {
    "thatch": (8, 8, 1024, 512),
    "post": (1046, 8, 160, 512),
    "oak": (1220, 8, 160, 512),
    "stela": (1394, 8, 240, 480),
    "hide_paint": (1648, 8, 336, 300),
    "mat": (8, 534, 768, 384),
    "turf": (790, 534, 640, 384),
    "charred": (1444, 534, 384, 288),
    "stones": (1842, 534, 192, 192),
    "drystone": (8, 932, 640, 320),
    "mat_plain": (662, 932, 512, 256),
    "wattle": (1188, 932, 512, 256),
    "limestone": (1714, 932, 240, 240),
    "earth": (8, 1266, 368, 256),
    "hide": (390, 1266, 224, 224),
    "fleece": (628, 1266, 224, 224),
    "wheel": (866, 1266, 208, 208),
    "ridge": (1088, 1266, 512, 192),
    "boards": (1614, 1266, 384, 192),
    "underside": (8, 1536, 496, 192),
    "hay": (518, 1536, 384, 160),
    "clay": (916, 1536, 240, 160),
    "daub_plain": (1170, 1536, 240, 160),
    "flint": (1424, 1536, 240, 160),
    "yamn_pot": (1678, 1536, 192, 160),
    "bone": (1884, 1536, 140, 140),
    "pot": (8, 1742, 192, 160),
    "sack": (214, 1742, 216, 124),
    "cord": (444, 1742, 152, 124),
    "dark": (610, 1742, 124, 124),
    "log_ends": (748, 1742, 124, 124),
    "ochre": (886, 1742, 124, 124),
    "copper": (1024, 1742, 124, 124),
    "malachite": (1162, 1742, 124, 124),
    "meat": (1300, 1742, 124, 124),
    "end_grain": (1438, 1742, 192, 96),
    "butts": (8, 1916, 1024, 96),
}


def _vehicles():
    """tools/build_vehicles.py, whose painters give the wagon regions (imported from the repository's tools/)."""
    tools = str(Path(__file__).resolve().parents[2])
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import build_vehicles

    return build_vehicles


def new_atlas() -> Atlas:
    return Atlas(SIZE, REGIONS)


def paint(atlas: Atlas) -> None:
    """Fill every region. Regions the models repeat along a surface wrap horizontally."""
    v = _vehicles()
    for name, painter, wrap_x in [
        ("thatch", reed_thatch, True),
        ("ridge", turf_ridge, True),
        ("butts", lambda h, w: _graded(materials.reed_butts(h, w, seed=521), 0.62, 0.45), True),
        ("underside", lambda h, w: _graded(materials.thatch_underside(h, w, seed=531), 0.9, 0.4), True),
        ("mat", v.paint_mat, True),
        ("mat_plain", plain_mat, True),
        ("wheel", v.paint_wheel, False),
        ("hide", lambda h, w: _graded(materials.tanned_hide(h, w, seed=541), 0.62, 0.0), False),
        ("hide_paint", painted_hide, False),
        ("fleece", fleece, True),
        ("turf", turf, True),
        ("earth", black_earth, True),
        ("drystone", drystone, True),
        ("post", lambda h, w: _graded(materials.bark_post(h, w, seed=561), 0.82, 0.35), True),
        ("oak", lambda h, w: materials.grain_wood(h, w, seed=451, light="#9E7B50", dark="#5E4128"), True),
        ("wattle", lambda h, w: _graded(materials.wattle(h, w, seed=571, stakes=4, rods=8), 0.85, 0.2), True),
        ("limestone", limestone, True),
        ("stela", stela_face, False),
        ("boards", lambda h, w: materials.planks(h, w, seed=461, boards=4), True),
        ("stones", fieldstone, True),
        ("charred", materials.charred, True),
        ("clay", fired_clay, True),
        ("daub_plain", burnt_earth, True),
        ("end_grain", v.paint_end_grain, True),
        ("dark", materials.dark, False),
        ("log_ends", materials.log_ends, False),
        ("ochre", ochre, True),
        ("bone", lambda h, w: materials.bone(h, w, seed=591), True),
        ("cord", lambda h, w: materials.cord(h, w, seed=481), True),
        ("sack", lambda h, w: materials.sack(h, w, seed=491), True),
        ("yamn_pot", lambda h, w: v.paint_pot(h, w, yamnaya=True), True),
        ("pot", lambda h, w: v.paint_pot(h, w, yamnaya=True), True),
        ("copper", copper, True),
        ("malachite", malachite, True),
        ("meat", meat, True),
        ("flint", lambda h, w: materials.flint_nodules(h, w, seed=601), True),
        ("hay", lambda h, w: _graded(materials.hay(h, w, seed=611), 0.95, 0.1), True),
    ]:
        atlas.paint(name, painter(*atlas.size_of(name)), wrap_x=wrap_x)


def _graded(painted: Painted, value: float, desaturate: float) -> Painted:
    rgb = painted.rgb
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = (rgb * (1 - desaturate) + grey * desaturate) * value
    return Painted(np.clip(rgb, 0, 1), painted.height, painted.player)


# ------------------------------------------------------------------ roofs and mats


def reed_thatch(h: int, w: int) -> Painted:
    """Common reed laid in courses (v = 1 at the ridge, 0 at the eaves): long stems of grey-olive and buff,
    darker and greener than the Linear Pottery straw, weathered grey in patches; the lowest courses dirty
    from the turf they meet."""
    stems = fbm((h, w), beta=1.5, seed=501, stretch=(14.0, 1.0))
    fine = fbm((h, w), beta=1.3, seed=502, stretch=(5.0, 1.0))
    blotch = fbm((h, w), beta=3.0, seed=503)
    rows = 5
    yy = np.arange(h)[:, None] * np.ones((1, w))
    wander = (fbm((h, w), beta=3.2, seed=504, stretch=(1.0, 3.0)) - 0.5) * (h / rows) * 0.5
    phase = ((yy + wander) % (h / rows)) / (h / rows)
    lip = smoothstep(0.82, 1.0, phase + (fine - 0.5) * 0.5)
    t = np.clip((stems - 0.5) * 2.2 + 0.5 + (fine - 0.5) * 0.6, 0, 1)
    rgb = mix(hex_rgb("#4E4A36"), hex_rgb("#8C8461"), np.clip(t * 1.5, 0, 1))
    rgb = mix(rgb, hex_rgb("#B9A877"), np.clip(t * 1.5 - 0.85, 0, 1))
    rgb = mix(rgb, hex_rgb("#7A7A6C"), smoothstep(0.5, 0.8, blotch) * 0.4)  # grey weathering
    eaves = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    rgb = mix(rgb, hex_rgb("#3F3A2A"), (smoothstep(0.75, 1.0, eaves) * 0.35)[..., None])
    rgb *= (1.0 - 0.38 * lip)[..., None]
    rgb *= (0.82 + 0.25 * phase)[..., None]
    return Painted(np.clip(rgb, 0, 1), -lip * 5.0 + stems * 1.6 + phase * 2.0)


def turf_ridge(h: int, w: int) -> Painted:
    """Sods laid over the ridge of a reed roof, grass on top: holds the reed down in the steppe wind."""
    base = turf(h, w, seed=621)
    xs = np.arange(w)[None, :] * np.ones((h, 1))
    joints = smoothstep(0.9, 1.0, np.abs(np.sin(xs / w * np.pi * 6 + fbm((h, w), 2.5, 622) * 2)))
    return Painted(np.clip(base.rgb * (1 - 0.4 * joints[..., None]), 0, 1), base.height - joints * 3.0)


def plain_mat(h: int, w: int) -> Painted:
    """Plaited reed and reed mace, unpainted: a twill of golden and buff strips, the edges bound."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    a = np.sin((xx + yy) * 0.5)
    b = np.sin((xx - yy) * 0.5)
    weave = np.where(np.sin(xx * 0.25) * np.sin(yy * 0.25) > 0, a, b) * 0.5 + 0.5
    tone = fbm((h, w), beta=2.2, seed=631)
    rgb = mix(hex_rgb("#8E6E36"), hex_rgb("#D6B06A"), np.clip(weave * 0.6 + tone * 0.5, 0, 1))
    rgb = mix(rgb, hex_rgb("#6E6A50"), smoothstep(0.62, 0.85, fbm((h, w), beta=2.8, seed=632)) * 0.35)
    rgb *= (0.82 + 0.3 * weave)[..., None]
    return Painted(np.clip(rgb, 0, 1), weave * 1.6)


def painted_hide(h: int, w: int) -> Painted:
    """A dark tanned hide with its ragged edge, painted with red-ochre zigzags and two broad bands in the owner's
    colour (door hides, screens, standards)."""
    tan = materials.tanned_hide(h, w, seed=641)
    rgb = tan.rgb * 0.78
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    edge = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
    ragged = edge + (fbm((h, w), beta=2.0, seed=642) - 0.5) * 0.05
    rgb = mix(rgb, hex_rgb("#33241A"), smoothstep(0.07, 0.0, ragged)[..., None] * 0.8)
    v = yy / h
    zig = np.abs((xx / w * 6) % 1.0 * 2 - 1)
    bands = np.zeros((h, w))
    for c in (0.3, 0.7):
        bands = np.maximum(bands, smoothstep(0.1, 0.085, np.abs(v - c)))
    bands *= smoothstep(0.05, 0.09, ragged)
    red = smoothstep(0.03, 0.015, np.abs(v - 0.5 - (zig - 0.5) * 0.1)) * smoothstep(0.05, 0.09, ragged)
    rgb = mix(rgb, hex_rgb("#9A3A22"), red[..., None])
    rgb = mix(rgb, materials.PALE_PAINT, bands[..., None])
    folds = 0.88 + 0.24 * fbm((h, w), beta=1.8, seed=643, stretch=(1.0, 6.0))
    return Painted(np.clip(rgb * folds[..., None], 0, 1), tan.height + folds * 2.0, bands * 0.92)


def fleece(h: int, w: int) -> Painted:
    """Sheep and goat skins with the hair on: curly cream and grey-brown locks, a few dark goat skins."""
    curls = fbm((h, w), beta=0.9, seed=651)
    patch = fbm((h, w), beta=2.6, seed=652)
    rgb = mix(hex_rgb("#6B5B48"), hex_rgb("#D8CDB4"), np.clip(patch * 1.4 - 0.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#2F2822"), smoothstep(0.72, 0.85, fbm((h, w), beta=3.0, seed=653)) * 0.7)
    rgb *= (0.75 + 0.4 * curls)[..., None]
    return Painted(np.clip(rgb, 0, 1), curls * 3.0)


# ------------------------------------------------------------------ ground and stone


def turf(h: int, w: int, seed: int = 661) -> Painted:
    """Steppe sod: tufts of feather grass and wormwood, yellow-green to straw, over black earth showing between."""
    tufts = fbm((h, w), beta=0.9, seed=seed)
    big = fbm((h, w), beta=2.8, seed=seed + 1)
    grass = mix(hex_rgb("#5E6234"), hex_rgb("#B0A463"), np.clip(big * 1.4 - 0.2, 0, 1))
    grass = mix(
        grass, hex_rgb("#8E8B77"), smoothstep(0.6, 0.85, fbm((h, w), beta=2.0, seed=seed + 2)) * 0.5
    )  # wormwood
    soil = hex_rgb("#33291F")
    gaps = smoothstep(0.42, 0.3, tufts)
    rgb = mix(grass * (0.8 + 0.35 * tufts)[..., None], soil, gaps[..., None] * 0.8)
    return Painted(np.clip(rgb, 0, 1), tufts * 3.0 - gaps * 2.0)


def black_earth(h: int, w: int) -> Painted:
    """Dug steppe soil: black-brown chernozem in crumbs with pale clods of the loess beneath."""
    loess = materials.loess(h, w, seed=671)
    grey = loess.rgb.mean(axis=2, keepdims=True)
    dark = (loess.rgb * 0.35 + grey * 0.65) * np.array([0.5, 0.44, 0.38])
    pale = smoothstep(0.7, 0.85, fbm((h, w), beta=2.4, seed=672))
    rgb = mix(dark, loess.rgb * 0.95, pale[..., None] * 0.7)
    return Painted(np.clip(rgb, 0, 1), loess.height)


def drystone(h: int, w: int) -> Painted:
    """A dry-stone wall of pale grey limestone slabs laid flat in rough courses of uneven height, each slab its own
    length and tone, dark gaps and chinking between them, lichen and soil at the foot (v = 0 at the foot)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rng = np.random.RandomState(681)
    rows = 6
    heights = rng.uniform(0.6, 1.4, rows)
    edges = np.concatenate([[0.0], np.cumsum(heights / heights.sum())]) * h
    warp_y = (fbm((h, w), beta=2.4, seed=682) - 0.5) * h / rows * 0.5
    yw = np.clip(yy + warp_y, 0, h - 1)
    row = np.clip(np.searchsorted(edges, yw, side="right") - 1, 0, rows - 1)
    fv = (yw - edges[row]) / (edges[row + 1] - edges[row])
    # Slabs: per row a random sequence of lengths, tiled across the width (so the region wraps).
    cuts = []
    for _ in range(rows):
        lengths = rng.uniform(0.1, 0.3, 12)
        pos = np.cumsum(lengths)
        cuts.append(pos[pos < 1.0])
    warp_x = (fbm((h, w), beta=2.2, seed=683) - 0.5) * 0.04
    u = (xx / w + warp_x) % 1.0
    fu = np.zeros((h, w))
    cell = np.zeros((h, w))
    for r in range(rows):
        sel = row == r
        c = np.concatenate([[0.0], cuts[r], [1.0]])
        k = np.clip(np.searchsorted(c, u[sel], side="right") - 1, 0, len(c) - 2)
        fu[sel] = (u[sel] - c[k]) / (c[k + 1] - c[k])
        cell[sel] = k + 31 * r
    gap = smoothstep(0.0, 0.05, fu) * smoothstep(1.0, 0.95, fu)
    gap = gap * smoothstep(0.0, 0.14, fv) * smoothstep(1.0, 0.86, fv)
    rough = fbm((h, w), beta=1.1, seed=687)
    gap = np.clip(gap + (rough - 0.5) * 0.5, 0, 1)
    gap = smoothstep(0.25, 0.55, gap)
    tone = (np.sin(cell * 12.9898) * 43758.5453) % 1.0
    base = mix(hex_rgb("#6E6A60"), hex_rgb("#C4BDA8"), np.clip(tone * 0.9 + fbm((h, w), 2.0, 684) * 0.35, 0, 1))
    base = mix(base, hex_rgb("#A08F6C"), smoothstep(0.6, 0.85, fbm((h, w), beta=2.6, seed=685)) * 0.45)  # iron stain
    lichen = smoothstep(0.78, 0.9, fbm((h, w), beta=1.6, seed=686))
    base = mix(base, hex_rgb("#7E8256"), lichen * 0.5)
    rgb = mix(hex_rgb("#1E1A16"), base, gap[..., None])
    foot = np.linspace(1, 0, h)[:, None] * np.ones((1, w))
    rgb *= (1 - 0.35 * smoothstep(0.75, 1.0, foot))[..., None]
    rgb *= (0.85 + 0.2 * fv)[..., None]  # each slab lit on its top edge
    return Painted(np.clip(rgb, 0, 1), gap * 4.0 + rough)


def fieldstone(h: int, w: int) -> Painted:
    """Field and river stones picked up on the steppe (hearth rings, cairns, weights): one stone's surface, mottled
    grey-brown with darker pits and pale lichen, so that a small lump mapped with the whole region reads as one
    stone."""
    n = fbm((h, w), beta=2.2, seed=581)
    fine = fbm((h, w), beta=0.9, seed=582)
    rgb = mix(hex_rgb("#5E5850"), hex_rgb("#A59C8A"), np.clip(n * 1.3 - 0.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#7A6A52"), smoothstep(0.6, 0.8, fbm((h, w), beta=2.8, seed=583)) * 0.4)
    rgb = mix(rgb, hex_rgb("#C9C6AE"), smoothstep(0.82, 0.92, fbm((h, w), beta=1.4, seed=584)) * 0.5)
    rgb *= (0.85 + 0.25 * fine)[..., None]
    return Painted(np.clip(rgb, 0, 1), n * 2 + fine)


def limestone(h: int, w: int) -> Painted:
    """Dressed grey-buff limestone (stelae, anvils, slabs): smooth, pitted, faintly banded."""
    n = fbm((h, w), beta=2.4, seed=691)
    pits = smoothstep(0.78, 0.9, fbm((h, w), beta=0.8, seed=692))
    bands = 0.5 + 0.5 * np.sin(np.mgrid[0:h, 0:w][0] / h * math.pi * 5 + n * 3)
    rgb = mix(hex_rgb("#8F8878"), hex_rgb("#C7BFA9"), np.clip(n * 0.9 + bands * 0.2, 0, 1))
    rgb *= (1 - 0.3 * pits)[..., None]
    return Painted(np.clip(rgb, 0, 1), n - pits)


def stela_face(h: int, w: int) -> Painted:
    """The front of a stela (v = 1 at the top), the Kernosovka type carved in low relief (research section 9):
    a face under a rounded head, a necklace, arms bent over the belly, a belt, below it an axe and a mace;
    the grooves dark, the carving smeared with red ochre."""
    base = limestone(h, w)
    rgb = base.rgb.copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx / w, 1 - yy / h
    lines = np.zeros((h, w))

    def stroke(d: np.ndarray, width: float = 0.012) -> np.ndarray:
        return smoothstep(width, width * 0.4, d)

    # Brows and nose (a T), eyes, mouth.
    lines = np.maximum(lines, stroke(np.abs(v - 0.86) + 10 * (np.abs(u - 0.5) > 0.2)))
    lines = np.maximum(lines, stroke(np.abs(u - 0.5) + 10 * (np.abs(v - 0.8) > 0.06)))
    for ex in (0.38, 0.62):
        lines = np.maximum(lines, stroke(np.abs(np.hypot((u - ex) * 1.0, (v - 0.82) * 2.0) - 0.035)))
    lines = np.maximum(lines, stroke(np.abs(v - 0.725) + 10 * (np.abs(u - 0.5) > 0.07)))
    # Necklace: a curve with pendants.
    neck = 0.66 - 0.6 * (u - 0.5) ** 2
    lines = np.maximum(lines, stroke(np.abs(v - neck) + 10 * (np.abs(u - 0.5) > 0.3)))
    for px in (0.36, 0.43, 0.5, 0.57, 0.64):
        lines = np.maximum(
            lines, stroke(np.abs(np.hypot(u - px, (v - (0.66 - 0.6 * (px - 0.5) ** 2) + 0.03) * 1.5) - 0.012))
        )
    # Arms: from the shoulders down, bent across the belly towards the middle.
    for side in (-1, 1):
        x0 = 0.5 + side * 0.36
        arm = np.abs(u - x0) + 10 * ((v < 0.44) | (v > 0.62))
        lines = np.maximum(lines, stroke(arm))
        fore = np.abs(v - (0.44 + (np.abs(u - 0.5) - 0.08) * 0.3)) + 10 * (
            (np.abs(u - 0.5) > 0.36) | (np.abs(u - 0.5) < 0.08)
        )
        lines = np.maximum(lines, stroke(fore))
    # Belt: a double line.
    for bv in (0.37, 0.34):
        lines = np.maximum(lines, stroke(np.abs(v - bv)))
    # Below the belt: a shafted axe (left) and a mace (right).
    lines = np.maximum(lines, stroke(np.abs(u - 0.33) + 10 * ((v < 0.06) | (v > 0.3))))
    lines = np.maximum(lines, stroke(np.abs(np.hypot((u - 0.38) * 1.6, v - 0.28) - 0.04) + 10 * (u < 0.33)))
    lines = np.maximum(lines, stroke(np.abs(u - 0.66) + 10 * ((v < 0.08) | (v > 0.24))))
    lines = np.maximum(lines, stroke(np.abs(np.hypot(u - 0.66, (v - 0.27) * 1.2) - 0.04)))
    ochre_tone = mix(hex_rgb("#8A3420"), hex_rgb("#B0502E"), fbm((h, w), beta=2.0, seed=695))
    smear = smoothstep(0.45, 0.75, fbm((h, w), beta=2.8, seed=696)) * 0.55
    rgb = mix(rgb, ochre_tone, smear[..., None])
    rgb = mix(rgb, hex_rgb("#3A2A22"), lines[..., None] * 0.85)
    return Painted(np.clip(rgb, 0, 1), base.height - lines * 4.0)


def fired_clay(h: int, w: int) -> Painted:
    """Fired clay of crucibles and moulds: ruddy buff, blackened in patches by the fire."""
    n = fbm((h, w), beta=2.2, seed=701)
    rgb = mix(hex_rgb("#8C5A3A"), hex_rgb("#C48F63"), np.clip(n * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#2A201A"), smoothstep(0.62, 0.85, fbm((h, w), beta=2.8, seed=702)) * 0.7)
    return Painted(np.clip(rgb, 0, 1), n)


def burnt_earth(h: int, w: int) -> Painted:
    """Clods of earth and clay reddened and blackened by a fire (the lumps of a burnt ruin)."""
    n = fbm((h, w), beta=2.0, seed=711)
    rgb = mix(hex_rgb("#5A3826"), hex_rgb("#9A5A36"), np.clip(n * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#1E1712"), smoothstep(0.55, 0.8, fbm((h, w), beta=2.6, seed=712)) * 0.7)
    return Painted(np.clip(rgb, 0, 1), n * 2)


def ochre(h: int, w: int) -> Painted:
    """Red ochre: lumps and powder of a deep brick red."""
    n = fbm((h, w), beta=1.6, seed=721)
    rgb = mix(hex_rgb("#6E2416"), hex_rgb("#B4472A"), np.clip(n * 1.3 - 0.1, 0, 1))
    return Painted(np.clip(rgb, 0, 1), n * 1.5)


def copper(h: int, w: int) -> Painted:
    """Cast copper, hammered: bright orange-brown with darker tarnish and a few green spots."""
    n = fbm((h, w), beta=1.8, seed=731)
    rgb = mix(hex_rgb("#7A3E1E"), hex_rgb("#D9894A"), np.clip(n * 1.3, 0, 1))
    rgb = mix(rgb, hex_rgb("#4F8A6A"), smoothstep(0.8, 0.92, fbm((h, w), beta=2.4, seed=732)) * 0.6)
    return Painted(np.clip(rgb, 0, 1), n)


def malachite(h: int, w: int) -> Painted:
    """Copper ore (malachite and azurite, research section 5): banded greens with blue spots, earthy crust."""
    yy = np.mgrid[0:h, 0:w][0].astype(float)
    n = fbm((h, w), beta=2.0, seed=741)
    bands = 0.5 + 0.5 * np.sin(yy / h * math.pi * 9 + n * 6)
    rgb = mix(hex_rgb("#1F5A3A"), hex_rgb("#5FAE7A"), bands)
    rgb = mix(rgb, hex_rgb("#2E4F8E"), smoothstep(0.78, 0.9, fbm((h, w), beta=2.2, seed=742)) * 0.7)
    rgb = mix(rgb, hex_rgb("#6A5A44"), smoothstep(0.65, 0.8, fbm((h, w), beta=3.0, seed=743)) * 0.6)
    return Painted(np.clip(rgb, 0, 1), bands + n)


def meat(h: int, w: int) -> Painted:
    """Joints and strips of beef: dark red with pale fat, browned where roasted."""
    n = fbm((h, w), beta=1.6, seed=751, stretch=(1.0, 3.0))
    rgb = mix(hex_rgb("#5E1A14"), hex_rgb("#A2392C"), np.clip(n * 1.3, 0, 1))
    rgb = mix(rgb, hex_rgb("#E2D0B0"), smoothstep(0.75, 0.88, fbm((h, w), beta=1.2, seed=752)) * 0.7)
    rgb = mix(rgb, hex_rgb("#4A2A16"), smoothstep(0.55, 0.8, fbm((h, w), beta=2.6, seed=753)) * 0.5)
    return Painted(np.clip(rgb, 0, 1), n)
