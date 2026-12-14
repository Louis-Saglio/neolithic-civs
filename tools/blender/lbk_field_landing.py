"""Emmer field and River landing of Linear Pottery, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_field_landing.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, 5.1): small, permanent garden plots worked by hoe and
digging stick (no plough), emmer and einkorn with peas, lentils and flax, some manured; fields beside
fallow and woodland (3.1). Each field draws one of five looks (`LOOKS`): emmer with strips of pulses and
flax; einkorn with peas and a fallow corner; peas and lentils on dark manured soil among the stumps of
the cleared wood, an emmer strip; a flax plot beside einkorn behind a wattle fence; emmer half reaped,
the stubble set with stooks. The fences, the stones, the stumps and the brushwood are hypotheses.
The River landing is the design's hypothesis (docs/civs/
linear-pottery.md, section 14): a log jetty on posts and a dugout hollowed by fire and adze on the bank.

The field's crops stand to a person's chest (emmer about 1.1 m, scaled like the people): they are
alpha-tested cards with their own texture and actor (`neolithic_art/lbk_crop.py`), emmer in rows, peas
and lentils in low tufts, flax in a strip with its blue flowers; the decal is the hoed soil.
"""

import math
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_crop import Plot
from neolithic_art.lbk_parts import (
    basket,
    block,
    dome,
    half_log,
    hearth,
    log,
    rack,
    ruin,
    sheaf,
    shelter,
    stake,
    stones,
    wattle_fence,
    woodstack,
)
from neolithic_art.structures import Actor, Alternative, Ground, Structure, main
from neolithic_art.texture import hex_rgb, mix, smoothstep


# ------------------------------------------------------------------ Emmer field (28 x 28 m)

HALF = 12.6  # the worked ground
# Plots (x0, y0, x1, y1): emmer stands in the two large ones; the strips are pulses and flax.
EMMER = [(-12.0, -12.0, -1.0, 12.0), (1.0, -12.0, 12.0, 4.0)]
PULSES = (1.0, 5.4, 12.0, 8.6)
FLAX = (1.0, 9.6, 12.0, 12.0)
CROP = 1.45  # emmer height


def build_field(atlas):
    b = MeshBuilder()
    b.prop_point("crop", (0.0, 0.0, 0.0))  # the standing crops, an actor of their own (lbk_crop.py)
    # A low wattle fence on the two sides towards the woods (+X, -Y), gaps for the paths.
    wattle_fence(b, atlas, [(-13.4, -13.4), (-1.6, -13.4)], height=1.5, seed=1210)
    wattle_fence(b, atlas, [(1.6, -13.4), (13.4, -13.4), (13.4, 4.0)], height=1.5, seed=1211)
    for k, (sx, sy) in enumerate([(-13.4, 13.4), (13.4, 13.4), (-13.4, 0.0)]):
        stake(b, atlas, sx, sy, 2.4, 0.14, seed=1215 + k)
    # Cleared stones heaped at a corner, the hoe and digging stick left at the end of a row.
    stones(b, atlas, -12.6, 13.0, 1.0, 14, 0.34, "stones", seed=1220)
    log(b, atlas, (0.0, -10.0, 0.1), (0.4, -7.6, 0.12), 0.05, seed=1221)
    log(b, atlas, (-0.2, -7.8, 0.12), (0.4, -7.7, 0.3), 0.08, region="bone", seed=1222)  # antler blade
    log(b, atlas, (0.3, 2.0, 0.08), (-0.4, 5.0, 0.12), 0.05, seed=1223)
    basket(b, atlas, 0.0, 4.6, fill=None, seed=1224)
    for k, (sx, sy) in enumerate([(2.2, 4.6), (3.0, 4.7), (3.8, 4.5)]):
        sheaf(b, atlas, sx, sy, height=1.8, radius=0.3, lean=0.2, seed=1225 + k)
    return b


def paint_field_ground(h, w):
    c = ground.canvas(h, w, 30.0, 30.0, seed=1200, half_x=HALF + 0.6, half_y=HALF + 0.6, sharp=6.0, opacity=0.95)
    # Hoed soil everywhere, then the crops on their plots.
    ground.furrows(c, (-HALF, -HALF, HALF, HALF), spacing=0.9, colour="#5A452E")
    rows = c.noise(1.2, 11)
    # Under the crops: straw-strewn soil under the emmer, green under the pulses and the flax.
    for rects, colour in ((EMMER, "#6E5E3A"), ([PULSES], "#4C5A2C"), ([FLAX], "#4E5A3E")):
        for x0, y0, x1, y1 in rects:
            inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
            c.rgb = mix(c.rgb, hex_rgb(colour), (inside * (0.5 + 0.3 * rows))[..., None])
    # A path between the plots.
    path = ((np.abs(c.x) < 1.0) | ((c.x > 0) & (np.abs(c.y - 4.7) < 0.6))) & (np.abs(c.y) < HALF)
    c.rgb = mix(c.rgb, hex_rgb("#7A6448"), path[..., None] * 0.8)
    return c.done()


# ------------------------------------------------------------------ the other looks of the field

PATH = "#7A6448"
UNDER = {  # the soil under each crop
    "emmer": "#6E5E3A",
    "einkorn": "#7A6A42",
    "stubble": "#8C7A52",
    "pulses": "#4C5A2C",
    "flax": "#4E5A3E",
    "weeds": "#55602E",
}
STUMPS = ((4.0, -6.0, 0.62), (8.6, 3.6, 0.5), (1.4, 7.8, 0.56))
STOOKS = ((-8.4, -8.2), (-2.2, -9.6), (4.2, -7.6), (9.4, -9.8), (-5.6, -3.6), (0.8, -4.4), (6.6, -3.2))


@dataclass
class Look:
    """A look of the field: its crops (lbk_crop.Plot), its soil and paths, what lies about (`dress`)."""

    name: str
    plots: list[Plot]
    soil: str
    paths: list[tuple[float, float, float, float]]
    dress: Callable
    comment: str
    seed: int


def paint_look(look: Look):
    def paint(h, w):
        c = ground.canvas(
            h, w, 30.0, 30.0, seed=look.seed, half_x=HALF + 0.6, half_y=HALF + 0.6, sharp=6.0, opacity=0.95
        )
        worked = ((np.abs(c.x) < HALF) & (np.abs(c.y) < HALF)).astype(float)
        c.rgb = mix(c.rgb, hex_rgb(look.soil), (worked * 0.45)[..., None])
        rows = c.noise(1.2, 11)
        for plot in look.plots:
            x0, y0, x1, y1 = plot.rect
            if plot.kind == "stooks":
                continue
            if plot.kind != "weeds":
                ground.furrows(c, plot.rect, spacing=plot.spacing, colour=look.soil, along=plot.along or "y")
            inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
            share = 0.75 if plot.kind == "weeds" else 0.5
            c.rgb = mix(c.rgb, hex_rgb(UNDER[plot.kind]), (inside * (share + 0.3 * rows))[..., None])
        for x0, y0, x1, y1 in look.paths:
            path = (c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)
            c.rgb = mix(c.rgb, hex_rgb(PATH), path[..., None] * 0.8)
        return c.done()

    return paint


def stump(b: MeshBuilder, atlas, x: float, y: float, r: float, seed: int) -> None:
    """The stump of a felled tree left in the plot, cut at knee height, its roots spreading into the soil."""
    b.post(
        (x, y, 0.0), 1.1, r, 9, atlas.uv("post"), top_radius=r * 0.9, cap=atlas.uv("log_ends"), wobble=0.15, seed=seed
    )
    for k in range(5):
        a = 2 * math.pi * k / 5 + seed
        log(
            b,
            atlas,
            (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), 0.45),
            (x + r * 2.6 * math.cos(a), y + r * 2.6 * math.sin(a), -0.1),
            r * 0.32,
            seed=seed + k,
            end_radius=r * 0.12,
        )


def brushwood(b: MeshBuilder, atlas, x: float, y: float, seed: int) -> None:
    """Branches of the cleared wood heaped at the edge of the field."""
    rng = np.random.RandomState(seed)
    for k in range(16):
        a = rng.uniform(0, math.pi)
        ln = rng.uniform(2.0, 4.2)
        z = rng.uniform(0.1, 1.2)
        dx, dy = ln / 2 * math.cos(a), ln / 2 * math.sin(a)
        ox, oy = rng.uniform(-1.0, 1.0), rng.uniform(-0.8, 0.8)
        log(
            b,
            atlas,
            (x + ox - dx, y + oy - dy, z),
            (x + ox + dx, y + oy + dy, z + rng.uniform(-0.4, 0.4)),
            rng.uniform(0.05, 0.12),
            seed=seed + k,
            caps=False,
        )


def dress_einkorn(b: MeshBuilder, atlas) -> None:
    wattle_fence(b, atlas, [(-13.4, -13.4), (-13.4, 2.4)], height=1.5, seed=1510)
    wattle_fence(b, atlas, [(-13.4, 13.4), (-0.8, 13.4)], height=1.5, seed=1511)
    for k, (sx, sy) in enumerate([(13.4, -13.4), (13.4, 13.4), (-13.4, 6.0)]):
        stake(b, atlas, sx, sy, 2.4, 0.14, seed=1515 + k)
    stones(b, atlas, 11.2, 10.8, 1.2, 16, 0.34, "stones", seed=1520)  # in the fallow corner
    log(b, atlas, (-3.0, 4.0, 0.08), (-0.4, 4.4, 0.12), 0.05, seed=1521)  # a digging stick on the path
    basket(b, atlas, 1.6, 4.2, fill=None, seed=1522)


def dress_pulses(b: MeshBuilder, atlas) -> None:
    for k, (sx, sy, r) in enumerate(STUMPS):
        stump(b, atlas, sx, sy, r, seed=1610 + 10 * k)
    brushwood(b, atlas, 11.0, -11.2, seed=1640)
    for k, (sx, sy) in enumerate([(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (-13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.4, 0.14, seed=1650 + k)
    log(b, atlas, (-6.2, -3.0, 0.08), (-5.8, -0.4, 0.12), 0.05, seed=1655)
    log(b, atlas, (-5.8, -0.6, 0.12), (-5.3, -0.5, 0.3), 0.08, region="bone", seed=1656)  # antler hoe
    basket(b, atlas, -6.0, 6.0, fill="grain", seed=1657)


def dress_flax(b: MeshBuilder, atlas) -> None:
    wattle_fence(b, atlas, [(-13.4, -13.4), (-13.4, 13.4), (-1.0, 13.4)], height=1.7, seed=1710)
    for k, (sx, sy) in enumerate([(13.4, -13.4), (13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.4, 0.14, seed=1715 + k)
    stones(b, atlas, 12.4, -12.4, 1.0, 12, 0.32, "stones", seed=1720)
    basket(b, atlas, 4.0, -2.0, fill=None, seed=1722)


def dress_reaped(b: MeshBuilder, atlas) -> None:
    wattle_fence(b, atlas, [(-13.4, -13.4), (-1.6, -13.4)], height=1.5, seed=1810)
    wattle_fence(b, atlas, [(1.6, -13.4), (13.4, -13.4), (13.4, -2.0)], height=1.5, seed=1811)
    # The stooks are crop cards (lbk_crop, `stooks`): straw of the same texture as the standing emmer.
    basket(b, atlas, 2.2, 0.2, fill="grain", seed=1835)
    log(b, atlas, (-1.6, 0.3, 0.08), (0.6, 0.6, 0.1), 0.05, seed=1837)  # a sickle's haft left on the edge
    stones(b, atlas, -12.6, 12.6, 1.0, 12, 0.32, "stones", seed=1836)


LOOKS = [
    Look(
        "einkorn",
        [
            Plot("einkorn", (-12.0, -12.0, 12.0, 3.2), 1.25, 0.7, "x"),
            Plot("pulses", (-12.0, 5.2, 0.6, 12.0), 0.8, 0.95, "y"),
            Plot("weeds", (2.4, 5.2, 12.0, 12.0), 1.1, 0.9, None, jitter=0.45, gaps=0.3),
        ],
        "#6A5539",
        [(-12.6, 3.4, 12.6, 5.0), (0.6, 5.0, 2.4, 12.6)],
        dress_einkorn,
        "einkorn in rows across, a strip of peas, a fallow corner gone to weeds",
        1500,
    ),
    Look(
        "pulses",
        [
            Plot("emmer", (-12.0, -12.0, -6.8, 12.0), CROP, 0.8, "y"),
            Plot("pulses", (-5.2, -12.0, 12.0, 12.0), 0.85, 1.0, "y", avoid=tuple((x, y, 1.5) for x, y, _ in STUMPS)),
        ],
        "#4A3A28",
        [(-6.8, -12.6, -5.2, 12.6)],
        dress_pulses,
        "peas and lentils on dark manured soil among the stumps of the cleared wood, a strip of emmer",
        1600,
    ),
    Look(
        "flax",
        [
            Plot("flax", (-12.0, -12.0, 3.2, 12.0), 1.2, 0.8, "x"),
            Plot("einkorn", (4.8, -12.0, 12.0, 12.0), 1.25, 0.75, "y"),
        ],
        "#5C4832",
        [(3.2, -12.6, 4.8, 12.6)],
        dress_flax,
        "a plot of flax in blue flower beside einkorn, behind a wattle fence",
        1700,
    ),
    Look(
        "reaped",
        [
            Plot("emmer", (-12.0, 1.4, 12.0, 12.0), CROP, 0.8, "x"),
            Plot("stubble", (-12.0, -12.0, 12.0, -0.4), 0.4, 0.55, "x"),
            Plot("stooks", (-12.0, -12.0, 12.0, -0.4), 2.3, spots=STOOKS),
        ],
        "#6E5C40",
        [],
        dress_reaped,
        "emmer half reaped: stubble set with stooks of sheaves, the rest standing",
        1800,
    ),
]
EMMER_PLOTS = [Plot("emmer", r, CROP, 0.8, "y") for r in EMMER] + [
    Plot("pulses", PULSES, 0.8, 0.9, None),
    Plot("flax", FLAX, 1.2, 0.8, None),
]


def build_look(look: Look):
    def build(atlas):
        b = MeshBuilder()
        b.prop_point("crop", (0.0, 0.0, 0.0))
        look.dress(b, atlas)
        return b

    return build


def build_field_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.2, 0.14, seed=1240 + k, region="split")
    pts = [(-HALF, -HALF, 1.8), (HALF, -HALF, 1.8), (HALF, HALF, 1.8), (-HALF, HALF, 1.8), (-HALF, -HALF, 1.8)]
    b.tube(pts, [0.035] * 5, 4, atlas.uv("cord"))
    stones(b, atlas, -10.0, 10.0, 1.0, 10, 0.3, "stones", seed=1245)
    basket(b, atlas, 2.0, 2.0, fill="grain", seed=1246)
    return b


def build_field_ruin(atlas):
    """A trampled, burnt field: charred stubble in patches, the fence down."""
    b = MeshBuilder()
    rng = np.random.RandomState(1250)
    for k in range(40):
        x, y = rng.uniform(-11, 11), rng.uniform(-11, 11)
        dome(
            b,
            atlas,
            "charred",
            x,
            y,
            rng.uniform(0.8, 1.6),
            rng.uniform(0.8, 1.6),
            0.25,
            seed=1251 + k,
            sides=7,
            stacks=2,
        )
    for k in range(6):
        x = -12 + k * 4.4
        log(b, atlas, (x, -13.6, 0.2), (x + 3.2, -13.0, 0.25), 0.12, region="charred", seed=1300 + k)
    return b


# ------------------------------------------------------------------ River landing (22 x 22 m)
# The front (+Y) is the water side: the engine checks that the front of a dock's obstruction is in water.

JETTY = (-3.0, 3.0, -0.5, 13.5)  # x0, x1, y0, y1 of the deck: 6 x 14 m, as far out as the Gaul dock
DECK = 0.9


def jetty(b: MeshBuilder, atlas, seed: int = 0) -> None:
    """A deck of logs laid across stringers, on pairs of posts driven into the river bed."""
    x0, x1, y0, y1 = JETTY
    for k, y in enumerate(np.arange(y0 + 1.0, y1 + 0.01, 2.25)):
        for sx in (x0 + 0.1, 0.0, x1 - 0.1):
            b.post(
                (sx, y, -4.0),
                4.0 + DECK + 0.9,
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 10 * k + int(sx > 0),
            )
    for sx in (x0 + 0.1, 0.0, x1 - 0.1):
        log(b, atlas, (sx, y0 - 0.5, DECK - 0.25), (sx, y1 + 0.3, DECK - 0.25), 0.2, seed=seed + 90 + int(sx * 10))
    n = round((y1 - y0) / 0.46)
    rng = np.random.RandomState(seed)
    for k in range(n):
        y = y0 + (k + 0.5) * (y1 - y0) / n
        over = rng.uniform(0.2, 0.5)
        log(
            b,
            atlas,
            (x0 - over, y, DECK),
            (x1 + rng.uniform(0.2, 0.5), y + rng.uniform(-0.05, 0.05), DECK),
            0.22,
            seed=seed + 100 + k,
        )


def dugout(
    b: MeshBuilder,
    atlas,
    x: float,
    y: float,
    length: float,
    radius: float,
    angle: float,
    z: float,
    worked: float,
    seed: int = 0,
) -> None:
    """A dugout canoe of one oak trunk on its side of bark: hollowed by fire (charred inside) and
    adze over `worked` of its length; the rest of the top is still the split face."""
    c, s = math.cos(angle), math.sin(angle)

    def p(u: float, v: float, h: float = 0.0) -> tuple[float, float, float]:
        return (x + u * c - v * s, y + u * s + v * c, z + h)

    half_log(b, atlas, p(-length / 2, 0.0, radius), p(length / 2, 0.0, radius), radius, seed=seed)
    # The hollow: a charred floor sunk into the top, its rims standing.
    h0, h1 = -length / 2 + 0.6, -length / 2 + 0.6 + (length - 1.2) * worked
    w = radius * 0.72
    floor = [p(h0, -w, radius * 0.55), p(h1, -w, radius * 0.55), p(h1, w, radius * 0.55), p(h0, w, radius * 0.55)]
    b.quad(*floor, uv=atlas.uv("charred", 0.1, 0.1, 0.9, 0.9), outward_from=p((h0 + h1) / 2, 0.0, -1.0))
    for side in (-1, 1):
        wall = [
            p(h0, side * w, radius * 0.55),
            p(h1, side * w, radius * 0.55),
            p(h1, side * w, radius + 0.01),
            p(h0, side * w, radius + 0.01),
        ]
        b.quad(*wall, uv=atlas.uv("charred", 0.2, 0.2, 0.8, 0.6), outward_from=p((h0 + h1) / 2, -side * 2.0, radius))
    for u in (h0, h1):
        end = [p(u, -w, radius * 0.55), p(u, w, radius * 0.55), p(u, w, radius + 0.01), p(u, -w, radius + 0.01)]
        b.quad(*end, uv=atlas.uv("charred", 0.2, 0.2, 0.8, 0.6), outward_from=p(0.0, 0.0, radius))


def fish_rack(b: MeshBuilder, atlas, place: Place, width: float = 4.0, seed: int = 0) -> None:
    """A rack of fish split and hung to dry over the smoke (fish shown as dark, slender bundles)."""
    spots = rack(b, atlas, place, width=width, height=3.4, levels=2, seed=seed)
    rng = np.random.RandomState(seed)
    for k, (sx, sy, sz) in enumerate(spots):
        for d in (-0.22, 0.22):
            dx, dy = d * math.cos(place.angle), d * math.sin(place.angle)
            ln = rng.uniform(0.9, 1.2)
            b.tube(
                [(sx + dx, sy + dy, sz), (sx + dx, sy + dy, sz - ln * 0.5), (sx + dx, sy + dy, sz - ln)],
                [(0.05, 0.04), (0.2, 0.06), (0.05, 0.03)],
                5,
                atlas.uv("amphibolite", 0.2, 0.2, 0.8, 0.8),
                seed=seed + 10 * k + (d > 0),
            )


def net_frame(b: MeshBuilder, atlas, place: Place, seed: int = 0) -> None:
    """A net hung between two poles to dry: a sagging mesh of cords."""
    width, top = 4.4, 3.6
    for sx in (-1, 1):
        log(b, atlas, place((sx * width / 2, 0.0, 0.0)), place((sx * width / 2, 0.0, top + 0.4)), 0.1, seed=seed + sx)
    for k in range(7):
        z = top - k * 0.42
        pts = [place((-width / 2 + width * t / 6, 0.0, z - 0.25 * math.sin(math.pi * t / 6))) for t in range(7)]
        b.tube(pts, [0.03] * 7, 4, atlas.uv("cord"), seed=seed + 10 + k)
    for k in range(9):
        x = -width / 2 + width * k / 8
        sag = 0.25 * math.sin(math.pi * k / 8)
        b.tube([place((x, 0.0, top - sag)), place((x, 0.0, top - sag - 2.6))], [0.03, 0.03], 4, atlas.uv("cord"))


def build_landing(atlas):
    b = MeshBuilder()
    jetty(b, atlas, seed=1400)
    # A dugout moored at the jetty, afloat; a painted hide on a pole at the jetty's root: the owner's mark.
    dugout(b, atlas, 4.6, 9.0, 8.5, 0.62, math.pi / 2, -0.7, worked=1.0, seed=1455)
    log(b, atlas, (3.4, 9.0, DECK), (4.2, 9.2, 0.0), 0.04, region="cord", seed=1456, caps=False)
    from neolithic_art.lbk_parts import goods_pole

    goods_pole(b, atlas, -3.6, -0.4, height=8.0, angle=0.0, seed=1457)
    fish_rack(b, atlas, Place(7.6, -4.0, math.pi / 2), width=4.4, seed=1460)
    net_frame(b, atlas, Place(7.0, 3.0, math.pi / 2 + 0.2), seed=1465)
    # The bank: a dugout on blocks being hollowed, a fire to char it, its adze chips.
    for u in (-3.0, 0.0, 3.0):
        block(b, atlas, -5.2 + u * 0.1, -3.6 + u, radius=0.35, height=0.5, seed=1410 + int(u))
    dugout(b, atlas, -5.0, -3.6, 9.0, 0.75, math.pi / 2, 0.5, worked=0.6, seed=1420)
    hearth(b, atlas, -2.4, -6.8, radius=0.7, seed=1425)
    woodstack(b, atlas, Place(-8.6, -6.0, math.pi / 2), length=2.6, rows=3, radius=0.22, seed=1426)
    # A finished dugout drawn up on the bank beside the jetty, paddles on a rack.
    place = Place(2.4, -8.6, 0.3)
    spots = rack(b, atlas, place, width=3.0, height=2.6, levels=1, seed=1435)
    for k, (sx, sy, sz) in enumerate(spots[:3]):
        b.tube([(sx - 0.3, sy + 0.5, 0.0), (sx, sy, sz)], [0.06, 0.06], 5, atlas.uv("split"), seed=1436 + k)
        b.tube(
            [(sx - 0.45, sy + 0.75, -0.2), (sx - 0.3, sy + 0.5, 0.0), (sx - 0.15, sy + 0.25, 0.7)],
            [0.02, 0.22, 0.06],
            6,
            atlas.uv("split"),
            seed=1440 + k,
        )
    shelter(b, atlas, Place(-7.0, -8.0, 0.0), 4.4, 3.8, eave=4.8, pitch=42.0, seed=1445, walls=("y-",))
    basket(b, atlas, -6.2, -8.6, fill="flint", seed=1450)
    basket(b, atlas, 2.2, -0.6, fill="grain", seed=1451)
    b.prop_point("hearth", (-2.4, -6.8, 0.2))
    return b


def build_landing_foundation(atlas):
    b = MeshBuilder()
    x0, x1, y0, y1 = JETTY
    for k, y in enumerate(np.arange(y0 + 1.0, y1 + 0.01, 4.5)):
        for sx in (x0 + 0.1, x1 - 0.1):
            b.post(
                (sx, y, -4.0),
                4.0 + DECK + 0.3,
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                seed=1460 + 2 * k + int(sx > 0),
            )
    half_log(b, atlas, (-5.0, -8.0, 0.75), (-5.0, 1.0, 0.75), 0.75, seed=1470)  # the trunk for the dugout
    woodstack(b, atlas, Place(4.0, -5.0, 0.0), length=3.0, rows=3, radius=0.24, seed=1471)
    return b


def build_landing_ruin(atlas):
    b = MeshBuilder()
    x0, x1, y0, y1 = JETTY
    posts = [(sx, y) for y in np.arange(y0 + 1.0, y1 + 0.01, 2.25) for sx in (x0 + 0.1, x1 - 0.1)]
    ruin(b, atlas, [(-9.0, -10.0, -5.0, -6.0), (-6.0, -8.0, -4.0, 1.0)], posts, seed=1480, heap_height=0.6)
    return b


def paint_landing_ground(h, w):
    c = ground.canvas(h, w, 24.0, 24.0, seed=1400, half_x=10.4, half_y=10.4, sharp=2.6)
    shore = c.y + (c.noise(2.0, 41) - 0.5) * 4.0  # a ragged waterline, not a straight cut
    land = smoothstep(2.0, -1.0, shore)  # the bank fades out into the water
    c.alpha = c.alpha * land
    ground.debris(c, [(-5.0, -3.6, 4.0)], colour="#C9A86E", density=0.78)  # adze chips
    ground.ash(c, [(-2.4, -6.8, 1.0)])
    ground.stain(c, [(0.0, 0.0, 4.0), (3.0, -2.0, 4.5)], "#4E4232", 0.5)  # wet, trodden mud
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "field_ground": Ground("field_ground", 30.0, 30.0, paint_field_ground, pixels_per_metre=34.0, normal_strength=3.0),
    **{
        f"field_{look.name}_ground": Ground(
            f"field_{look.name}_ground", 30.0, 30.0, paint_look(look), pixels_per_metre=17.0, normal_strength=3.0
        )
        for look in LOOKS
    },
    "river_landing_ground": Ground("river_landing_ground", 24.0, 24.0, paint_landing_ground, pixels_per_metre=20.0),
}

ACTORS = [
    Actor(
        "field",
        "field",
        ground=GROUNDS["field_ground"],
        destruction="medium",
        garrison=False,
        comment=(
            "Emmer field, one of five looks drawn at random for each field: plots of emmer to the chest, strips of "
            "peas, lentils and flax, a low fence; " + "; ".join(look.comment for look in LOOKS) + "."
        ),
        props=[("structures/neolithic/field_crop.xml", "crop")],
        look="emmer",
        alternatives=[
            Alternative(
                look.name,
                f"field_{look.name}",
                GROUNDS[f"field_{look.name}_ground"],
                [(f"structures/neolithic/field_crop_{look.name}.xml", "crop")],
            )
            for look in LOOKS
        ],
    ),
    Actor(
        "fndn_field",
        "fndn_field",
        kind="foundation",
        ground=GROUNDS["field_ground"],
        comment="Foundation of the Emmer field: the plot staked out and hoed.",
    ),
    Actor("field_rubble", "field_rubble", kind="rubble", comment="Burnt ruin of an Emmer field."),
    Actor(
        "river_landing",
        "river_landing",
        ground=GROUNDS["river_landing_ground"],
        props=[("particle/smoke_light.xml", "hearth")],
        destruction="medium",
        comment="River landing: a log jetty on posts, a dugout hollowed by fire on the bank, another drawn up.",
    ),
    Actor(
        "fndn_river_landing",
        "fndn_river_landing",
        kind="foundation",
        ground=GROUNDS["river_landing_ground"],
        comment="Foundation of the River landing.",
    ),
    Actor("river_landing_rubble", "river_landing_rubble", kind="rubble", comment="Burnt ruin of the River landing."),
]

MESHES = {
    "field": build_field,
    **{f"field_{look.name}": build_look(look) for look in LOOKS},
    "fndn_field": build_field_foundation,
    "field_rubble": build_field_ruin,
    "river_landing": build_landing,
    "fndn_river_landing": build_landing_foundation,
    "river_landing_rubble": build_landing_ruin,
}

STRUCTURE = Structure("field_landing", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)


def build_crop() -> None:
    """The field's standing crops: their cards, texture and actor (lbk_crop.py)."""
    from neolithic_art import lbk_crop
    from neolithic_art.collada import write_dae
    from neolithic_art.structures import ACTOR_DIR, MESH_DIR, TEXTURE_DIR, parse_args

    out = parse_args().out
    crops = [("field_crop", EMMER_PLOTS, 1260, "the Emmer field")]
    crops += [(f"field_crop_{look.name}", look.plots, look.seed + 60, f"a field ({look.comment})") for look in LOOKS]
    for name, plots, seed, what in crops:
        b = lbk_crop.crop(plots, seed=seed)
        b.rotate_z(math.pi)  # like every mesh (structures.main): the prop point is in the field's turned frame
        stats = write_dae(b.to_blender(name), out / MESH_DIR / f"{name}.dae")
        print(f"[art] {name}: {stats['vertices']} vertices, {stats['triangles']} triangles")
        (out / ACTOR_DIR / f"{name}.xml").write_text(lbk_crop.actor_xml(name, what))
    lbk_crop.save(out / TEXTURE_DIR)


if __name__ == "__main__":
    main(STRUCTURE)
    build_crop()
