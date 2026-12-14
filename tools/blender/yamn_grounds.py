"""The open-air places of the Yamnaya: the Feasting ground, the Smith's hearth and the Exchange ground, each with
its foundation, its burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/yamn_grounds.py -- --out mod/art

Archaeology (docs/research/yamnaya.md; design docs/civs/yamnaya.md, sections 4 and 14):

- Feasting ground: 52,542 animal bones at Mikhailovka II-III, at least 1,627 cattle, which Anthony reads as
  repeated feasting for outside guests (sections 2 and 3); cattle, sheep and horse (section 5). The ground itself
  is a hypothesis (design H3): hearths, spits, a heap of cattle skulls and bones, mats on the ground.
- Smith's hearth: copper smelted and cast in two-piece moulds; at Turganik ore mortars, crushing hammers, casting
  moulds, forging hammers, anvils and sharpening stones; smiths' graves with heavy stone hammers, abraders, a round
  clay crucible and moulds for flat and sleeved axes (Pershin, Lebedi I); malachite and azurite ore (sections 5
  and 6). The shade of mats over the work place is a hypothesis.
- Exchange ground: crossings of the Dnieper and Don at Mikhailovka and Repin, contacts with the Caucasus and
  Usatovo (sections 3 and 5); wagons and bundled hides at a ford (design section 14). Wagon ruts through a wet
  crossing stand for the ford.

Footprints (templates): Feasting ground 22 x 22 m, obstruction 18 x 18; Smith's hearth 16 x 16 m, obstruction
13 x 13; Exchange ground 33 x 29 m, obstruction 30 x 26.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art import yamn_atlas
from neolithic_art.camps import Place, _blob
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import disc, dome, hearth, ruin, site, stake, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.texture import hex_rgb, mix, smoothstep
from neolithic_art.yamn_parts import (
    awning,
    bone_heap,
    egg_pot,
    ground_mat,
    heap,
    hide_bundle,
    hide_rack,
    log_pile,
    mat_screen,
    mat_tent,
    ox_skull,
    ruts,
    slab,
    spit,
    standard_pole,
    steppe_canvas,
    wagon,
)


# ------------------------------------------------------------------ Feasting ground (22 x 22 m)

FG_HEARTHS = [(-3.0, 0.5), (3.6, -1.2)]
FG_AWNING = (0.0, -7.0, 9.0, 4.6)  # x, y, width, depth


def build_feasting(atlas):
    b = MeshBuilder()
    for k, (x, y) in enumerate(FG_HEARTHS):
        hearth(b, atlas, x, y, radius=1.4, seed=3001 + k)
        spit(b, atlas, Place(x, y, 0.4 * k), length=3.8, height=2.4, seed=3010 + k)
    for k, (px, py) in enumerate([(-5.4, -1.8), (-5.8, 1.6), (6.2, 0.6), (1.0, 2.6), (0.2, -3.2)]):
        egg_pot(b, atlas, px, py, scale=1.0 + 0.15 * (k % 2))
    # Mats laid round the fires, to sit at the feast; some painted.
    for x, y, a, painted in [
        (-7.4, 3.6, 0.5, True),
        (7.6, 3.4, -0.4, False),
        (-1.0, 6.8, 0.0, True),
        (5.2, 6.2, -0.2, False),
        (-6.6, -4.0, 1.2, False),
    ]:
        ground_mat(b, atlas, Place(x, y, a), 2.6, 4.2, painted=painted)
    bone_heap(b, atlas, 7.0, -5.2, 2.8, 2.6, seed=3030)
    awning(
        b,
        atlas,
        Place(FG_AWNING[0], FG_AWNING[1]),
        FG_AWNING[2],
        FG_AWNING[3],
        front=5.2,
        back=3.6,
        region="mat",
        seed=3040,
    )
    for k, x in enumerate((-2.8, 0.0, 2.8)):  # hides and fleeces laid under the awning, the guests' seats
        hide_bundle(b, atlas, (x, -7.6, 0.4), (0.7, 0.9, 0.38), seed=3050 + k, region="fleece" if k % 2 else "hide")
    standard_pole(b, atlas, -8.0, -7.4, 12.5, seed=3060, skulls=3, facing=0.6)
    standard_pole(b, atlas, 8.6, 7.6, 10.5, seed=3065, skulls=2, hide=False, facing=-0.8)
    hide_rack(b, atlas, Place(-8.4, 6.8, 0.8), seed=3070)  # strips of meat and hides drying
    log_pile(b, atlas, Place(8.2, 2.0), length=3.4, count=9, seed=3080)
    for k, (sx, sy) in enumerate([(-2.0, 8.6), (2.4, 8.4)]):
        ox_skull(b, atlas, (sx, sy, 0.45), facing=0.2 * k, seed=3090 + k)
    b.prop_point("hearth", (FG_HEARTHS[0][0], FG_HEARTHS[0][1], 0.3))
    b.prop_point("hearth2", (FG_HEARTHS[1][0], FG_HEARTHS[1][1], 0.3))
    b.prop_point("garrisoned", (-4.4, 9.0, 0.0))
    return b


def build_feasting_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y) in enumerate(FG_HEARTHS):
        hearth(b, atlas, x, y, radius=1.4, seed=3001 + k)
    x, y, w, d = FG_AWNING
    site(
        b,
        atlas,
        (x - w / 2, y - d / 2, x + w / 2, y + d / 2),
        [(x - w / 2, y + d / 2), (x + w / 2, y - d / 2)],
        seed=3100,
        height=3.6,
    )
    log_pile(b, atlas, Place(8.2, 2.0), length=3.4, count=9, seed=3080)
    stake(b, atlas, -8.0, -7.4, 3.0, 0.22, seed=3110)
    return b


def build_feasting_ruin(atlas):
    b = MeshBuilder()
    x, y, w, d = FG_AWNING
    posts = [(x + sx * w / 2, y + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)] + [(-8.0, -7.4), (8.6, 7.6)]
    ruin(b, atlas, [(x - w / 2, y - d / 2, x + w / 2, y + d / 2)], posts, seed=3120, heap_height=0.7)
    bone_heap(b, atlas, 7.0, -5.2, 2.6, 1.6, seed=3030)
    for k, (hx, hy) in enumerate(FG_HEARTHS):
        hearth(b, atlas, hx, hy, radius=1.4, seed=3001 + k)
    return b


def paint_feasting_ground(h, w):
    c = steppe_canvas(h, w, 26.0, 26.0, seed=3200, half_x=11.0, half_y=11.0, sharp=2.4, opacity=0.9)
    ground.ash(c, [(x, y, 2.0) for x, y in FG_HEARTHS])
    ground.debris(c, [(7.0, -5.2, 4.5), (0.0, 0.0, 6.0)], colour="#DCD2BC", density=0.88)  # bone splinters
    ground.stain(c, [(7.0, -5.2, 3.6)], "#3A2A1E", strength=0.4)  # grease and blood
    return c.done()


# ------------------------------------------------------------------ Smith's hearth (16 x 16 m)

SH_AWNING = (-1.2, -2.4, 9.6, 6.0)
SH_FURNACE = (1.8, 1.8)


def crucible_furnace(b, atlas, x, y, seed=0):
    """A pit furnace: a low ring of clay round a pit of glowing charcoal, a round clay crucible sitting in it,
    blowpipes of reed leaning on the rim (blowpipes: a hypothesis)."""
    dome(b, atlas, "clay", x, y, 1.9, 1.9, 1.1, seed=seed, sides=14, stacks=3)
    disc(b, atlas, "charred", x, y, 1.35, 0.95, 12)
    dome(b, atlas, "clay", x + 0.1, y - 0.1, 0.7, 0.7, 1.0, seed=seed + 1, z=0.85, sides=10, stacks=4)  # crucible
    disc(b, atlas, "copper", x + 0.1, y - 0.1, 0.4, 1.82, 8)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        b.beam(
            (x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), 0.7),
            (x + 3.2 * math.cos(a), y + 3.2 * math.sin(a), 1.8),
            0.05,
            5,
            atlas.uv("hay"),
        )


def mould_pair(b, atlas, x, y, angle=0.0, seed=0):
    """A two-piece (bivalve) mould for a sleeved axe, open: two stone halves side by side, the axe's hollow dark."""
    for dx in (-0.45, 0.45):
        px, py = x + dx * math.cos(angle), y + dx * math.sin(angle)
        slab(b, atlas, px, py, 0.75, 1.3, 0.32, angle=angle, region="limestone")
        disc(b, atlas, "dark", px, py + 0.15, 0.22, 0.33, 8)
    del seed


def copper_axe(b, atlas, x, y, z, angle=0.0):
    """A cast sleeved copper axe laid down: blade and the sleeve for the haft."""
    c, s = math.cos(angle), math.sin(angle)
    b.tube(
        [(x - 0.5 * c, y - 0.5 * s, z + 0.08), (x, y, z + 0.08), (x + 0.6 * c, y + 0.6 * s, z + 0.08)],
        [(0.14, 0.06), (0.2, 0.06), (0.34, 0.04)],
        6,
        atlas.uv("copper"),
        cap=atlas.uv("copper"),
        up=(0.0, 0.0, 1.0),
    )
    b.beam(
        (x - 0.55 * c - 0.15 * s, y - 0.55 * s + 0.15 * c, z + 0.12),
        (x - 0.55 * c + 0.15 * s, y - 0.55 * s - 0.15 * c, z + 0.12),
        0.12,
        8,
        atlas.uv("copper"),
        cap=atlas.uv("dark"),
    )


def build_smith(atlas):
    b = MeshBuilder()
    awning(
        b,
        atlas,
        Place(SH_AWNING[0], SH_AWNING[1]),
        SH_AWNING[2],
        SH_AWNING[3],
        front=6.4,
        back=4.4,
        region="hide",
        seed=4001,
    )
    mat_screen(b, atlas, Place(-1.2, -5.8, 0.0), width=9.0, height=4.0, painted=True, seed=4005)  # the windbreak behind
    mat_tent(b, atlas, Place(-5.4, 4.4), radius=2.6, height=4.6, seed=4008, door=2.0)  # the smith's store
    crucible_furnace(b, atlas, *SH_FURNACE, seed=4010)
    # The anvil stone, the hammerstones on it and beside it.
    slab(b, atlas, -2.0, 1.4, 1.6, 1.1, 1.0, angle=0.3)
    for k, (hx, hy, hz) in enumerate([(-2.1, 1.3, 1.0), (-0.8, 2.4, 0.0), (-3.2, 2.2, 0.0)]):
        _blob(b, (hx, hy, hz), 0.34, 0.3, atlas.uv("stones"), 4020 + k, squash=0.8, sides=7, stacks=3)
    copper_axe(b, atlas, -1.8, 1.2, 1.0, angle=0.5)
    # Moulds, finished axes and a dagger on a hide.
    ground_mat(b, atlas, Place(-3.6, -2.8, 0.2), 2.6, 3.2)
    for k, (mx, my) in enumerate([(-4.0, -3.6), (-3.2, -2.0)]):
        mould_pair(b, atlas, mx, my, angle=0.2 + 0.4 * k, seed=4030 + k)
    for k, (ax, ay) in enumerate([(0.6, -3.0), (1.6, -2.6), (1.0, -4.0)]):
        copper_axe(b, atlas, ax, ay, 0.06, angle=0.3 * k)
    # The ore mortar and the ore: green malachite heap, a stone with a hollow, crushing hammers.
    heap(b, atlas, 5.0, -2.0, 2.1, 2.0, "malachite", 18, 0.42, seed=4040)
    dome(b, atlas, "limestone", 4.2, 1.6, 0.9, 0.9, 0.7, seed=4050, sides=10, stacks=3)
    disc(b, atlas, "malachite", 4.2, 1.6, 0.45, 0.72, 8)
    for k in range(2):
        _blob(b, (4.9 + 0.4 * k, 2.3, 0.0), 0.3, 0.28, atlas.uv("stones"), 4055 + k)
    # Charcoal, wood, water.
    heap(b, atlas, -6.2, 0.2, 1.6, 1.4, "charred", 14, 0.34, seed=4060)
    woodstack(b, atlas, Place(5.6, 4.6, 0.3), length=3.0, rows=3, radius=0.25, seed=4070)
    egg_pot(b, atlas, -0.4, 4.4, scale=1.0)
    egg_pot(b, atlas, 0.8, 4.8, scale=0.8)
    b.prop_point("hearth", (SH_FURNACE[0], SH_FURNACE[1], 1.3))
    b.prop_point("garrisoned", (-5.6, 6.2, 0.0))
    return b


def build_smith_foundation(atlas):
    b = MeshBuilder()
    x, y, w, d = SH_AWNING
    site(
        b,
        atlas,
        (x - w / 2, y - d / 2, x + w / 2, y + d / 2),
        [(x - w / 2, y + d / 2), (x + w / 2, y + d / 2)],
        seed=4100,
        height=4.0,
    )
    slab(b, atlas, -2.0, 1.4, 1.6, 1.1, 1.0, angle=0.3)
    heap(b, atlas, 5.0, -2.0, 1.2, 0.9, "malachite", 8, 0.3, seed=4040)
    return b


def build_smith_ruin(atlas):
    b = MeshBuilder()
    x, y, w, d = SH_AWNING
    posts = [(x + sx * w / 2, y + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
    ruin(b, atlas, [(x - w / 2, y - d / 2, x + w / 2, y + d / 2)], posts, seed=4110, heap_height=0.6)
    slab(b, atlas, -2.0, 1.4, 1.6, 1.1, 1.0, angle=0.3)
    dome(b, atlas, "clay", *SH_FURNACE, 1.5, 1.5, 0.5, seed=4010, sides=14, stacks=3)
    heap(b, atlas, 5.0, -2.0, 1.4, 1.0, "malachite", 8, 0.3, seed=4040)
    return b


def paint_smith_ground(h, w):
    c = steppe_canvas(h, w, 18.0, 18.0, seed=4200, half_x=7.6, half_y=7.6, sharp=2.4, opacity=0.9)
    ground.ash(c, [(SH_FURNACE[0], SH_FURNACE[1], 2.4), (-6.2, 0.2, 2.0)])
    ground.stain(c, [(5.0, -2.0, 2.8), (4.2, 1.6, 1.4)], "#3E6E50", strength=0.45)  # malachite dust
    ground.debris(c, [(-2.0, 1.4, 2.0)], colour="#B66A3A", density=0.9)  # copper flakes and slag
    return c.done()


# ------------------------------------------------------------------ Exchange ground (33 x 29 m)

EX_WAGONS = [(-8.4, 3.4, 0.5, "trade"), (8.6, -3.0, -2.5, "trade"), (9.4, 8.2, -1.0, "ox")]
EX_AWNINGS = [(-6.8, -6.8, 8.0, 5.2, 0.15), (3.2, -9.4, 7.0, 4.6, -0.1)]
EX_TENT = (-11.6, 7.4, 3.6, 6.0)
EX_TENT2 = (11.8, -9.6, 3.2, 5.4)


def build_exchange(atlas):
    b = MeshBuilder()
    for x, y, a, load in EX_WAGONS:
        wagon(b, atlas, Place(x, y, a), load=load, pole="down" if load == "trade" else "up")
    for k, (x, y, w, d, a) in enumerate(EX_AWNINGS):
        awning(
            b,
            atlas,
            Place(x, y, a),
            w,
            d,
            front=5.0,
            back=3.6,
            region="mat" if k == 0 else "mat_plain",
            seed=5001 + 10 * k,
        )
    # Goods laid out on mats and hides: bundled hides, pots, copper axes, a heap of flint, fleeces.
    rng = np.random.RandomState(5020)
    for k, (gx, gy, ga) in enumerate([(-7.0, -6.8, 0.1), (3.2, -9.2, -0.1), (-0.8, 2.4, 0.4), (2.8, 6.0, -0.3)]):
        ground_mat(b, atlas, Place(gx, gy, ga), 3.0, 3.8, painted=k % 2 == 0)
    for k in range(6):
        hide_bundle(
            b,
            atlas,
            (-8.4 + 1.2 * (k % 3) + rng.uniform(-0.2, 0.2), -7.6 + 1.6 * (k // 3), 0.45),
            (0.55, 0.75, 0.42),
            seed=5030 + k,
            region="hide" if k % 2 else "fleece",
        )
    for k, (px, py) in enumerate([(2.2, -8.6), (3.2, -8.4), (4.2, -9.0), (2.8, -10.0), (3.8, -10.2)]):
        egg_pot(b, atlas, px, py, scale=0.85 + 0.1 * (k % 2))
    for k, (ax, ay) in enumerate([(-1.6, 1.8), (-0.6, 2.6), (0.2, 1.8)]):
        copper_axe(b, atlas, ax, ay, 0.07, angle=0.6 * k)
    heap(b, atlas, 3.0, 6.0, 1.2, 0.9, "flint", 10, 0.3, seed=5050)
    heap(b, atlas, -0.4, -2.4, 1.0, 0.7, "malachite", 6, 0.26, seed=5055)
    hide_rack(b, atlas, Place(-12.2, -2.0, 1.4), seed=5060)
    hide_rack(b, atlas, Place(12.4, 2.0, 1.6), seed=5065)
    standard_pole(b, atlas, -12.8, 10.0, 12.5, seed=5070, skulls=1, facing=0.5)
    standard_pole(b, atlas, 12.6, -10.0, 11.5, seed=5075, skulls=1, facing=-2.4)
    hearth(b, atlas, -2.6, -1.0, radius=1.1, seed=5080)
    log_pile(b, atlas, Place(-4.6, 9.4), length=3.2, count=8, seed=5085)
    mat_tent(b, atlas, Place(EX_TENT[0], EX_TENT[1]), radius=EX_TENT[2], height=EX_TENT[3], seed=5090, door=2.4)
    mat_tent(b, atlas, Place(EX_TENT2[0], EX_TENT2[1]), radius=EX_TENT2[2], height=EX_TENT2[3], seed=5095, door=-0.8)
    awning(b, atlas, Place(4.6, 9.8, 0.1), 7.0, 4.4, front=5.0, back=3.6, region="hide", seed=5098)
    for k in range(4):
        egg_pot(b, atlas, 2.6 + 1.2 * k, 10.0 - 0.3 * (k % 2), scale=1.0)
    # Loads taken off the wagons: hides and fleeces stacked high.
    for k, (sx, sy) in enumerate([(-4.6, 5.2), (5.6, -6.0), (12.0, 10.6)]):
        for j in range(5):
            hide_bundle(
                b,
                atlas,
                (sx + 0.9 * (j % 2) - 0.45, sy + 0.5 * (j // 2), 0.45 + 0.75 * (j // 2)),
                (0.6, 0.8, 0.42),
                seed=5200 + 10 * k + j,
                region="fleece" if (j + k) % 3 == 0 else "hide",
            )
    b.prop_point("hearth", (-2.6, -1.0, 0.3))
    b.prop_point("garrisoned", (0.0, 12.6, 0.0))
    return b


def build_exchange_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y, w, d, _a) in enumerate(EX_AWNINGS):
        site(
            b,
            atlas,
            (x - w / 2, y - d / 2, x + w / 2, y + d / 2),
            [(x - w / 2, y + d / 2), (x + w / 2, y + d / 2)],
            seed=5100 + k,
            height=3.6,
        )
    wagon(b, atlas, Place(*EX_WAGONS[0][:3]), load="trade", pole="down")
    stake(b, atlas, -12.8, 10.0, 3.0, 0.22, seed=5110)
    return b


def build_exchange_ruin(atlas):
    b = MeshBuilder()
    rects, posts = [], []
    for x, y, w, d, _a in EX_AWNINGS:
        rects.append((x - w / 2, y - d / 2, x + w / 2, y + d / 2))
        posts += [(x + sx * w / 2, y + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y, _a, _l in EX_WAGONS:
        rects.append((x - 1.6, y - 1.6, x + 1.6, y + 1.6))
        posts += [(x - 1.8, y), (x + 1.8, y)]
    ruin(b, atlas, rects, posts, seed=5120, heap_height=0.9)
    for px, py in [(2.6, -8.8), (3.6, -9.6)]:
        egg_pot(b, atlas, px, py, scale=0.8)
    return b


def paint_exchange_ground(h, w):
    c = steppe_canvas(h, w, 36.0, 32.0, seed=5200, half_x=15.6, half_y=13.8, sharp=2.0, opacity=0.88)
    # The ford: a muddy crossing along X, wet and darker, cut by the ruts of the wagons that come down to it.
    wet = smoothstep(3.6, 1.2, np.abs(c.y - 0.8 - 1.2 * np.sin(c.x * 0.18)) + (c.noise(2.0, 61) - 0.5) * 2.0)
    c.rgb = mix(c.rgb, hex_rgb("#2E2A22"), wet[..., None] * 0.55)
    puddle = wet * smoothstep(0.62, 0.75, c.noise(2.4, 62))
    c.rgb = mix(c.rgb, hex_rgb("#4A5254"), puddle[..., None] * 0.6)
    c.alpha = np.maximum(c.alpha, wet * 0.85)
    ruts(c, [(-14.0, 6.2), (-8.4, 3.4), (0.0, 0.8), (8.6, -3.0), (14.0, -4.8)], gauge=3.6)
    ground.ash(c, [(-2.6, -1.0, 1.6)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "yamn_feasting_ground_ground": Ground(
        "yamn_feasting_ground_ground", 26.0, 26.0, paint_feasting_ground, pixels_per_metre=18.0
    ),
    "yamn_smiths_hearth_ground": Ground(
        "yamn_smiths_hearth_ground", 18.0, 18.0, paint_smith_ground, pixels_per_metre=24.0
    ),
    "yamn_exchange_ground_ground": Ground(
        "yamn_exchange_ground_ground", 36.0, 32.0, paint_exchange_ground, pixels_per_metre=14.0
    ),
}

ACTORS = []
for name, title, what, extra in [
    (
        "feasting_ground",
        "Feasting ground",
        "hearths with spits, mats round them, a heap of cattle bones, an awning of painted mats, poles with skulls",
        [("particle/smoke_light.xml", "hearth"), ("particle/smoke_light.xml", "hearth2")],
    ),
    (
        "smiths_hearth",
        "Smith's hearth",
        "a pit furnace and crucible, an anvil stone and hammerstones, moulds, copper axes, malachite, an awning",
        [("particle/smoke_light.xml", "hearth")],
    ),
    (
        "exchange_ground",
        "Exchange ground",
        "wagons at a ford, bundled hides and fleeces, pots, copper axes, flint and ore laid out on mats under awnings",
        [("particle/smoke_light.xml", "hearth")],
    ),
]:
    ground_name = f"yamn_{name}_ground"
    ACTORS += [
        Actor(
            f"yamn/{name}",
            f"yamn_{name}",
            ground=GROUNDS[ground_name],
            props=extra,
            destruction="medium",
            comment=f"{title} of the Yamnaya: {what}.",
        ),
        Actor(
            f"yamn/fndn_{name}",
            f"yamn_fndn_{name}",
            kind="foundation",
            ground=GROUNDS[ground_name],
            comment=f"Foundation of the {title}.",
        ),
        Actor(f"yamn/{name}_rubble", f"yamn_{name}_rubble", kind="rubble", comment=f"Burnt ruin of the {title}."),
    ]

MESHES = {
    "yamn_feasting_ground": build_feasting,
    "yamn_fndn_feasting_ground": build_feasting_foundation,
    "yamn_feasting_ground_rubble": build_feasting_ruin,
    "yamn_smiths_hearth": build_smith,
    "yamn_fndn_smiths_hearth": build_smith_foundation,
    "yamn_smiths_hearth_rubble": build_smith_ruin,
    "yamn_exchange_ground": build_exchange,
    "yamn_fndn_exchange_ground": build_exchange_foundation,
    "yamn_exchange_ground_rubble": build_exchange_ruin,
}

STRUCTURE = Structure("yamn_grounds", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=yamn_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
