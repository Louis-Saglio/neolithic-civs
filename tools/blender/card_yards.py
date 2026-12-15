"""The work places of the Cardial: Work camp, Clay pits, Bowyer's shelter, Knapping workshop, Storage pits and
Exchange ground, each with its foundation, its burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/card_yards.py -- --out mod/art

Archaeology (docs/research/cardial.md; design docs/civs/cardial.md, sections 4 and 14):
- Work camp: boards with triangular sections split from oak logs with stone wedges (section 3, La Draga);
  small beach pebbles of brown and blond flint (section 5, Peiro Signado). The camp itself is a hypothesis.
- Clay pits: clay-extraction pits round the Peiro Signado house, reused as dumps (section 3); hand-built pots of
  coils and patches, impressed with cockle shells, shells used to smooth and decorate (section 6, Cabecicos
  Negros); open firing (no kiln is reported; the firing heap is a reconstruction).
- Bowyer's shelter: the yew bows of La Draga (1.08 m), arrows of boxwood and dogwood, geometric flint tips
  (section 7). The shelter is a hypothesis (design H5).
- Knapping workshop: pressure-flaked bladelets, cores, antler punches (section 6), island obsidian and jasper
  (section 5), polished axes and adzes, elbow-shaped adze hafts (section 6).
- Storage pits: house pits at pioneer Mas d'Is, a pit full of cereal at Mas Neuf, coiled baskets of food at La
  Marmotta (sections 3, 5 and 6); lids and the lean-to are a reconstruction.
- Exchange ground: obsidian from Palmarola, Lipari and Sardinia, shells (Columbella, Cardium, Spondylus),
  jasper (sections 4 and 5); the open ground by the shore is a hypothesis.

Footprints (templates): Work camp 9 x 9 m; Clay pits 18 x 18 m; Bowyer's shelter 15 x 15 m; Knapping workshop
16 x 16 m; Storage pits 12 x 12 m; Exchange ground 24 x 24 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import card_atlas
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place, _blob
from neolithic_art.card_parts import (
    awning,
    canvas,
    coiled_basket,
    dugout,
    goods_mat,
    ground_mat,
    ochre_stain,
    sandy,
    shed,
    shell_heap,
    shells,
    tall_pole,
    vessel,
)
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    block,
    dome,
    grinding_slab,
    haft_rack,
    half_log,
    hearth,
    hide_frame,
    log,
    maul,
    plank_rack,
    ruin,
    sheaf,
    site,
    stake,
    stones,
    storage_pit,
    wedge,
    woodstack,
)
from neolithic_art.structures import Actor, Ground, Structure, main


def staves(b, atlas, place, count=9, height=7.2, seed=0):
    """Yew staves stood on end to season against a pole on two forked posts (the tall feature of the bowyer)."""
    for sx in (-1, 1):
        b.post(
            place((sx * 2.2, 0.0, 0.0)),
            height * 0.78,
            0.13,
            7,
            atlas.uv("post"),
            top_radius=0.1,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + sx,
        )
    log(b, atlas, place((-2.6, 0.0, height * 0.76)), place((2.6, 0.0, height * 0.76)), 0.08, seed=seed + 3)
    for k in range(count):
        x = -2.0 + 4.0 * k / (count - 1)
        lean = 0.9 + 0.2 * math.sin(k * 1.7 + seed)
        h = height * (0.9 + 0.1 * math.sin(k * 2.3))
        b.tube(
            [place((x, lean, 0.0)), place((x + 0.05, 0.0, h * 0.78)), place((x + 0.08, -0.25, h))],
            [0.07, 0.06, 0.035],
            5,
            atlas.uv("yew", 0.0, 0.0, 1.0, 1.0),
            cap=atlas.uv("yew", 0.4, 0.4, 0.5, 0.5),
        )


def shaft_bundle(b, atlas, x, y, angle=0.0):
    """A bundle of arrow shafts tied for straightening, leaning on a block."""
    dx, dy = math.cos(angle), math.sin(angle)
    for k in range(7):
        off = (k - 3) * 0.06
        b.beam(
            (x - dx * 1.6 - dy * off, y - dy * 1.6 + dx * off, 0.12),
            (x + dx * 1.6 - dy * off, y + dy * 1.6 + dx * off, 0.9 + 0.02 * k),
            0.03,
            4,
            atlas.uv("planks", 0.0, 0.0, 0.1, 1.0),
        )


def generic_site(b, atlas, rect, posts, seed):
    site(b, atlas, rect, posts, seed=seed, height=2.6)


# ------------------------------------------------------------------ Work camp (9 x 9 m)


def build_work_camp(atlas):
    b = MeshBuilder()
    shed(b, atlas, Place(-2.4, -1.4), 4.6, 2.8, front=4.4, back=3.0, seed=2301)
    plank_rack(b, atlas, Place(1.6, -3.2, 0.0), width=4.2, height=6.6, boards=7, seed=2302)  # split boards drying
    half_log(b, atlas, (0.6, 0.4, 0.42), (3.6, 2.6, 0.42), 0.42, seed=2303)
    for k, t in enumerate((0.3, 0.6)):
        wedge(b, atlas, 0.6 + 3.0 * t, 0.4 + 2.2 * t, 0.85, seed=2304 + k)
    maul(b, atlas, 3.4, 0.0, 0.1, angle=0.6, seed=2306)
    stones(b, atlas, -2.0, 2.6, 1.3, 20, 0.3, "flint", seed=2307, height=0.6)  # beach pebbles of flint
    for k in range(3):
        _blob(b, (2.8 - 1.0 * k, 3.6, 0.0), 0.6, 0.5, atlas.uv("stones"), 2310 + k, squash=0.8)
    block(b, atlas, -0.4, 3.0, radius=0.32, height=0.6, seed=2313)
    b.prop_point("garrisoned", (3.5, 3.5, 0.0))
    return b


def build_work_camp_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-3.8, -3.3), (-1.0, -3.3), (-3.8, 1.3), (-1.0, 1.3)]):
        stake(b, atlas, sx, sy, 3.0, 0.14, seed=2320 + k)
    woodstack(b, atlas, Place(2.2, -1.0, 0.0), length=3.4, rows=2, radius=0.3, seed=2325)
    stones(b, atlas, -1.8, 2.6, 0.9, 8, 0.3, "flint", seed=2326)
    return b


def build_work_camp_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-3.8, -3.3, -1.0, 1.3)],
        [(-3.8, -3.3), (-1.0, -3.3), (-3.8, 1.3), (-1.0, 1.3), (1.6, -3.2)],
        seed=2330,
        heap_height=0.6,
    )
    stones(b, atlas, -2.0, 2.6, 1.3, 14, 0.3, "flint", seed=2307, height=0.5)
    return b


def paint_work_camp_ground(h, w):
    c = canvas(h, w, 10.0, 10.0, seed=2340, half_x=4.6, half_y=4.6, sharp=2.6)
    ground.debris(c, [(-2.0, 2.6, 2.0)], colour="#B89668", density=0.84)  # flint chips
    ground.debris(c, [(2.2, 1.4, 2.0)], colour="#C4A27A", density=0.83)  # wood chips
    return c.done()


# ------------------------------------------------------------------ Clay pits (18 x 18 m)

PITS = [(-4.6, 4.2, 2.4, 1.6), (-5.6, 0.2, 1.4, 1.8), (-2.4, 6.6, 1.2, 0.9)]
FIRE = (3.6, 3.8)


def firing_heap(b, atlas, x, y, r=1.9, seed=0, burnt=False):
    """An open firing: pots stacked mouth down under a heap of brushwood and dung, smouldering (no kiln is
    reported for the Cardial)."""
    dome(b, atlas, "charred", x, y, r, r, r * 0.55, seed=seed, lump=0.2)
    for k in range(9 if not burnt else 5):
        a = 2 * math.pi * k / 9 + seed
        log(
            b,
            atlas,
            (x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a), 0.0),
            (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), r * 0.75),
            0.08,
            region="charred" if burnt or k % 3 else "post",
            seed=seed + k,
        )
    if not burnt:
        for k in range(4):
            a = 2 * math.pi * k / 4 + 0.4
            _blob(
                b,
                (x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), r * 0.35),
                0.5,
                0.45,
                atlas.uv("pot", 0.0, 0.0, 1.0, 0.5),
                seed + 20 + k,
            )


def drying_board(b, atlas, x, y, angle=0.0, seed=0):
    """A board on two stones with green pots drying in the shade."""
    from neolithic_art.lbk_parts import board

    top = board(b, atlas, x, y, 3.2, 0.8, height=0.7, angle=angle, seed=seed)
    dx, dy = math.cos(angle), math.sin(angle)
    for k, kind in enumerate(("jar", "bowl", "bottle", "cylinder")):
        t = -1.1 + 0.73 * k
        sub = MeshBuilder()
        vessel(sub, atlas, x + dx * t, y + dy * t, kind, scale=0.8, seed=seed + k)
        sub.translate((0.0, 0.0, top))
        b.extend(sub)


def build_clay_pits(atlas):
    b = MeshBuilder()
    awning(b, atlas, Place(2.4, -3.8, 0.0), 6.4, 4.0, front=4.6, back=3.6, seed=2401)
    drying_board(b, atlas, 2.4, -3.2, seed=2402)
    drying_board(b, atlas, 2.4, -5.0, seed=2403)
    for k, (px, py, rx, ry) in enumerate(PITS):  # the spoil of the pits, clay heaped beside them
        dome(b, atlas, "earth", px + rx * 1.1, py - ry * 0.5, 1.0, 0.8, 0.6, seed=2410 + k)
    dome(b, atlas, "daub_plain", -1.6, 2.0, 1.3, 1.1, 0.9, seed=2414)  # worked clay, wetted
    firing_heap(b, atlas, *FIRE, seed=2420)
    woodstack(b, atlas, Place(6.6, 1.0, 0.0), length=3.0, rows=3, radius=0.22, seed=2421)
    shell_heap(b, atlas, -1.2, -0.6, r=0.9, h=0.4, seed=2422)  # cockles: tools to smooth and impress the pots
    for k, (x, y, kind) in enumerate(
        [(-3.0, -4.4, "jar"), (-2.2, -5.2, "bowl"), (-3.8, -5.6, "cylinder"), (6.4, -6.4, "jar")]
    ):
        vessel(b, atlas, x, y, kind, seed=40 + k)
    ground_mat(b, atlas, Place(-2.8, -5.0, 0.3), 2.4, 2.0, seed=2423)
    block(b, atlas, -0.6, -3.6, radius=0.3, height=0.55, seed=2424)
    b.prop_point("garrisoned", (6.8, 6.8, 0.0))
    b.prop_point("smoke", (FIRE[0], FIRE[1], 1.2))
    return b


def build_clay_pits_foundation(atlas):
    b = MeshBuilder()
    generic_site(b, atlas, (-0.8, -5.8, 5.6, -1.8), [(-0.8, -5.8), (5.6, -5.8), (-0.8, -1.8), (5.6, -1.8)], 2430)
    for k, (px, py, rx, ry) in enumerate(PITS[:2]):
        dome(b, atlas, "earth", px + rx * 1.1, py - ry * 0.5, 0.8, 0.7, 0.45, seed=2440 + k)
    woodstack(b, atlas, Place(6.6, 1.0, 0.0), length=3.0, rows=2, radius=0.22, seed=2421)
    return b


def build_clay_pits_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-0.8, -5.8, 5.6, -1.8)],
        [(-0.8, -5.8), (5.6, -5.8), (-0.8, -1.8), (5.6, -1.8)],
        seed=2450,
        heap_height=0.7,
    )
    firing_heap(b, atlas, *FIRE, seed=2420, burnt=True)
    for k in range(6):
        a = k * 1.1
        _blob(
            b,
            (FIRE[0] + 2.6 * math.cos(a), FIRE[1] + 2.6 * math.sin(a), 0.0),
            0.35,
            0.25,
            atlas.uv("pot", 0.0, 0.0, 1.0, 0.4),
            2460 + k,
        )
    return b


def paint_clay_pits_ground(h, w):
    c = canvas(h, w, 18.0, 18.0, seed=2470, half_x=8.2, half_y=8.2, sharp=2.4)
    ground.pits(c, PITS, depth=7.0)
    ground.stain(c, [(px, py, max(rx, ry) * 0.9) for px, py, rx, ry in PITS], "#6E6252", 0.55)  # grey wet clay
    ground.ash(c, [(FIRE[0], FIRE[1], 2.6)])
    shells(c, [(-1.2, -0.6, 1.6)])
    ochre_stain(c, [(FIRE[0] + 1.6, FIRE[1] - 1.4, 1.4)], 0.35)  # fired sherds
    return c.done()


# ------------------------------------------------------------------ Bowyer's shelter (15 x 15 m)


def build_bowyer(atlas):
    b = MeshBuilder()
    shed(b, atlas, Place(-3.0, -3.2), 6.4, 3.6, front=4.8, back=3.4, seed=2501, sides=True)
    staves(b, atlas, Place(2.6, -4.6, 0.0), count=10, height=8.2, seed=2502)
    for k in range(3):
        shaft_bundle(b, atlas, 0.8 + k * 0.9, 1.8 + 0.3 * k, angle=0.3)
    hide_frame(b, atlas, Place(4.6, 2.2, -0.5), width=2.6, height=3.6, seed=2506)
    hearth(b, atlas, 1.4, 4.4, radius=0.8, seed=2507)  # heat to straighten shafts
    for k in range(3):
        block(b, atlas, -0.4 + 1.6 * k, 5.6, radius=0.3, height=0.55, seed=2510 + k)
    coiled_basket(b, atlas, -1.6, 4.6, radius=0.45, fill="flint", seed=2513)  # trapezes and blades
    woodstack(b, atlas, Place(5.8, -1.2, 0.0), length=2.6, rows=3, radius=0.18, seed=2514)
    b.prop_point("garrisoned", (5.6, 5.6, 0.0))
    b.prop_point("smoke", (1.4, 4.4, 0.4))
    return b


def build_bowyer_foundation(atlas):
    b = MeshBuilder()
    generic_site(
        b,
        atlas,
        (-4.8, -5.4, -1.2, 3.0),
        [(-4.8, -5.4), (-1.2, -5.4), (-4.8, 3.0), (-1.2, 3.0), (-4.8, -1.2), (-1.2, -1.2)],
        2520,
    )
    for k in range(5):
        log(b, atlas, (1.0 + 0.3 * k, -4.0, 0.12), (1.2 + 0.3 * k, 2.0, 0.12), 0.08, region="yew", seed=2530 + k)
    return b


def build_bowyer_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-4.8, -5.4, -1.2, 3.0)],
        [(-4.8, -5.4), (-1.2, -5.4), (-4.8, 3.0), (-1.2, 3.0), (0.4, -4.6), (4.8, -4.6)],
        seed=2540,
        heap_height=0.8,
    )
    for k in range(5):
        log(
            b,
            atlas,
            (1.0 + 0.6 * k, -4.0 + 0.3 * k, 0.2),
            (2.0 + 0.5 * k, -1.0, 0.1),
            0.07,
            region="charred",
            seed=2550 + k,
        )
    return b


def paint_bowyer_ground(h, w):
    c = canvas(h, w, 15.0, 15.0, seed=2560, half_x=6.8, half_y=6.8, sharp=2.4)
    ground.ash(c, [(1.4, 4.4, 1.2)])
    ground.debris(c, [(1.4, 2.4, 2.6)], colour="#C9A57A", density=0.84)  # shavings
    return c.done()


# ------------------------------------------------------------------ Knapping workshop (16 x 16 m)


def build_knapping(atlas):
    b = MeshBuilder()
    shed(b, atlas, Place(-3.0, -4.0), 6.0, 3.2, front=4.6, back=3.2, seed=2601)
    haft_rack(b, atlas, Place(3.2, -4.6, 0.0), width=4.2, height=6.4, seed=2602)  # elbow hafts of oak and boxwood
    stones(b, atlas, 3.6, 1.4, 1.6, 26, 0.34, "flint", seed=2603, height=0.8)  # beach flint
    stones(b, atlas, 0.6, 4.4, 1.0, 12, 0.32, "obsidian", seed=2604, height=0.5)  # island obsidian
    stones(b, atlas, -3.8, 3.2, 0.9, 9, 0.3, "ochre", seed=2605, height=0.4)  # jasper
    for k, (x, y) in enumerate([(-0.8, 1.6), (1.6, 2.6), (-2.2, 5.2)]):
        block(b, atlas, x, y, radius=0.32, height=0.55, seed=2610 + k)
    grinding_slab(b, atlas, -4.4, -0.2, angle=0.4, seed=2614)  # polishing axes and adzes
    ground_mat(b, atlas, Place(0.4, 0.8, 0.2), 2.2, 1.6, seed=2615)
    for k in range(4):  # antler punches on the mat
        b.beam(
            (-0.2 + 0.35 * k, 0.4, 0.12),
            (0.1 + 0.35 * k, 1.2, 0.14),
            0.05,
            5,
            atlas.uv("bone", 0.0, 0.0, 1.0, 1.0),
            cap=atlas.uv("bone"),
        )
    coiled_basket(b, atlas, -2.6, 1.4, radius=0.45, fill="flint", seed=2616)
    b.prop_point("garrisoned", (6.0, 6.0, 0.0))
    return b


def build_knapping_foundation(atlas):
    b = MeshBuilder()
    generic_site(b, atlas, (-5.0, -5.6, -1.8, 0.4), [(-5.0, -5.6), (-1.8, -5.6), (-5.0, 0.4), (-1.8, 0.4)], 2620)
    stones(b, atlas, 3.6, 1.4, 1.0, 10, 0.34, "flint", seed=2621)
    return b


def build_knapping_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-5.0, -5.6, -1.8, 0.4)],
        [(-5.0, -5.6), (-1.8, -5.6), (-5.0, 0.4), (-1.8, 0.4), (1.2, -4.6), (5.2, -4.6)],
        seed=2630,
        heap_height=0.7,
    )
    stones(b, atlas, 3.6, 1.4, 1.6, 20, 0.34, "flint", seed=2603, height=0.6)
    stones(b, atlas, 0.6, 4.4, 1.0, 8, 0.32, "obsidian", seed=2604, height=0.4)
    return b


def paint_knapping_ground(h, w):
    c = canvas(h, w, 16.0, 16.0, seed=2640, half_x=7.2, half_y=7.2, sharp=2.4)
    ground.debris(c, [(0.6, 2.0, 4.0), (3.6, 1.4, 2.6)], colour="#D6C3A0", density=0.8)  # knapping waste
    ground.debris(c, [(0.6, 4.4, 1.8)], colour="#1C1A1E", density=0.82)  # obsidian chips
    return c.done()


# ------------------------------------------------------------------ Storage pits (12 x 12 m)

STORE_PITS = [(-2.4, 2.0, "sealed"), (1.0, 3.4, "covered"), (3.2, 0.6, "open"), (-3.4, -1.4, "covered")]


def build_storage_pits(atlas):
    b = MeshBuilder()
    shed(b, atlas, Place(1.6, -3.4), 6.0, 2.6, front=4.0, back=2.8, seed=2701)
    for k, (x, y, state) in enumerate(STORE_PITS):
        storage_pit(b, atlas, x, y, radius=1.05, seed=2710 + k, state=state)
    for k, (x, y, kind) in enumerate(
        [(0.0, -3.4, "jar"), (1.0, -3.8, "jar"), (2.2, -3.4, "bottle"), (3.0, -3.8, "cylinder")]
    ):
        vessel(b, atlas, x, y, kind, scale=1.1, seed=50 + k)
    coiled_basket(b, atlas, -0.4, -2.2, seed=2720)
    coiled_basket(b, atlas, 4.0, -2.4, radius=0.5, seed=2721)
    for k in range(3):
        sheaf(b, atlas, -4.4 + 0.5 * k, -3.6 + 0.3 * k, height=2.2, lean=0.3, seed=2722 + k)
    b.prop_point("garrisoned", (4.4, 4.4, 0.0))
    return b


def build_storage_pits_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y, _state) in enumerate(STORE_PITS):
        storage_pit(b, atlas, x, y, radius=1.05, seed=2730 + k, state="open")
    for k, (sx, sy) in enumerate([(-1.4, -4.4), (4.6, -4.4)]):
        stake(b, atlas, sx, sy, 3.4, 0.12, seed=2740 + k)
    return b


def build_storage_pits_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-1.4, -4.4, 4.6, -1.8)],
        [(-1.4, -4.4), (4.6, -4.4), (-1.4, -1.8), (4.6, -1.8)],
        seed=2750,
        heap_height=0.6,
    )
    for k, (x, y, _state) in enumerate(STORE_PITS):
        storage_pit(b, atlas, x, y, radius=1.05, seed=2760 + k, state="open")
    return b


def paint_storage_pits_ground(h, w):
    c = canvas(h, w, 12.0, 12.0, seed=2770, half_x=5.4, half_y=5.4, sharp=2.4)
    ground.debris(c, [(0.0, 0.0, 4.0)], colour="#C8B47A", density=0.86)  # spilt grain and chaff
    return c.done()


# ------------------------------------------------------------------ Exchange ground (24 x 24 m)


def build_exchange(atlas):
    b = MeshBuilder()
    awning(b, atlas, Place(-4.2, -4.8, 0.0), 7.2, 4.6, front=4.8, back=3.8, seed=2801)
    awning(b, atlas, Place(5.6, -2.6, -0.5), 5.6, 4.0, front=4.6, back=3.6, seed=2802)
    for k, (x, y, a, goods) in enumerate(
        [
            (-6.4, -4.4, 0.0, "shell"),
            (-2.0, -4.6, 0.2, "obsidian"),
            (5.6, -2.4, -0.5, "pots"),
            (-4.6, 2.6, 0.3, "jasper"),
            (1.2, 2.2, -0.2, "flint"),
            (-0.6, 6.2, 0.1, "shell"),
        ]
    ):
        goods_mat(b, atlas, Place(x, y, a), 2.6, 2.0, goods, seed=2810 + 7 * k)
    for k, (x, y, fill) in enumerate(
        [(-7.6, -1.4, "shell"), (-6.8, -0.6, "grain"), (3.6, 4.8, "shell"), (7.8, 3.2, "flint")]
    ):
        coiled_basket(b, atlas, x, y, radius=0.55, fill=fill, seed=2860 + k)
    dugout(
        b, atlas, Place(8.4, -7.4, 0.35), length=9.0, beam=1.5, depth=0.85, ribs=3, seed=2870
    )  # a trade canoe pulled up
    for k in range(3):
        coiled_basket(b, atlas, 8.4 + 0.1 * k, -9.8 + 2.4 * k, radius=0.42, fill="shell", seed=2871 + k)
    tall_pole(b, atlas, 1.8, 9.6, height=12.0, seed=2880)
    shell_heap(b, atlas, -8.2, 7.4, r=1.4, h=0.6, seed=2881)
    hearth(b, atlas, 4.6, 8.2, radius=0.8, seed=2882)
    b.prop_point("garrisoned", (9.6, 9.6, 0.0))
    b.prop_point("smoke", (4.6, 8.2, 0.4))
    return b


def build_exchange_foundation(atlas):
    b = MeshBuilder()
    generic_site(b, atlas, (-7.8, -7.1, -0.6, -2.5), [(-7.8, -7.1), (-0.6, -7.1), (-7.8, -2.5), (-0.6, -2.5)], 2890)
    for k in range(3):
        ground_mat(b, atlas, Place(-3.0 + 2.8 * k, 2.4, 0.1 * k), 2.4, 1.8, seed=2895 + k)
    return b


def build_exchange_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-7.8, -7.1, -0.6, -2.5), (3.0, -4.6, 8.2, -0.6)],
        [(-7.8, -7.1), (-0.6, -7.1), (-7.8, -2.5), (-0.6, -2.5), (1.8, 9.6)],
        seed=2900,
        heap_height=0.6,
    )
    stones(b, atlas, -2.0, -4.6, 1.0, 8, 0.3, "obsidian", seed=2905)
    shell_heap(b, atlas, -8.2, 7.4, r=1.4, h=0.5, seed=2881)
    return b


def paint_exchange_ground(h, w):
    c = canvas(h, w, 24.0, 24.0, seed=2910, half_x=11.0, half_y=11.0, sharp=2.2)
    sandy(c, [(8.4, -7.4, 4.5), (-8.2, 7.4, 2.4)], 0.55)
    shells(c, [(-6.4, -4.4, 2.6), (-0.6, 6.2, 2.4), (-8.2, 7.4, 2.8)])
    ground.ash(c, [(4.6, 8.2, 1.2)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "card_work_camp_ground": Ground("card_work_camp_ground", 10.0, 10.0, paint_work_camp_ground),
    "card_clay_pits_ground": Ground("card_clay_pits_ground", 18.0, 18.0, paint_clay_pits_ground),
    "card_bowyer_ground": Ground("card_bowyer_ground", 15.0, 15.0, paint_bowyer_ground),
    "card_knapping_workshop_ground": Ground("card_knapping_workshop_ground", 16.0, 16.0, paint_knapping_ground),
    "card_storage_pits_ground": Ground("card_storage_pits_ground", 12.0, 12.0, paint_storage_pits_ground),
    "card_exchange_ground_ground": Ground(
        "card_exchange_ground_ground", 24.0, 24.0, paint_exchange_ground, pixels_per_metre=20.0
    ),
}

SMOKE = [("particle/smoke_light.xml", "smoke")]
SMOKY = {"clay_pits", "exchange_ground", "bowyer"}

ACTORS = []
for name, title, what, size in [
    (
        "work_camp",
        "Work camp",
        "Work camp of the Cardial: an oak log split with wedges, boards drying on a rack, beach flint, a lean-to.",
        "small",
    ),
    (
        "clay_pits",
        "Clay pits",
        "Clay pits of the Cardial: pits of grey clay, pots drying under a reed shade, an open firing heap, shells.",
        "medium",
    ),
    (
        "bowyer",
        "Bowyer's shelter",
        "Bowyer's shelter of the Cardial: a lean-to, yew staves seasoning on a rack, arrow shafts, a hearth.",
        "medium",
    ),
    (
        "knapping_workshop",
        "Knapping workshop",
        "Knapping workshop of the Cardial: flint pebbles, obsidian, jasper, antler punches, a polishing slab, hafts.",
        "medium",
    ),
    (
        "storage_pits",
        "Storage pits",
        "Storage pits of the Cardial: pits sealed with clay or covered with hides, jars and baskets under a lean-to.",
        "small",
    ),
    (
        "exchange_ground",
        "Exchange ground",
        "Exchange ground of the Cardial: mats of shells, obsidian, jasper, flint and pots under reed shades, a canoe.",
        "medium",
    ),
]:
    ACTORS += [
        Actor(
            f"card/{name}",
            f"card_{name}",
            ground=GROUNDS[f"card_{name}_ground"],
            destruction=size,
            comment=what,
            props=SMOKE if name in SMOKY else [],
        ),
        Actor(
            f"card/fndn_{name}",
            f"card_fndn_{name}",
            kind="foundation",
            ground=GROUNDS[f"card_{name}_ground"],
            comment=f"Foundation of the {title}.",
        ),
        Actor(f"card/{name}_rubble", f"card_{name}_rubble", kind="rubble", comment=f"Burnt ruin of the {title}."),
    ]

MESHES = {}
for name, (build, fndn, rubble) in {
    "work_camp": (build_work_camp, build_work_camp_foundation, build_work_camp_ruin),
    "clay_pits": (build_clay_pits, build_clay_pits_foundation, build_clay_pits_ruin),
    "bowyer": (build_bowyer, build_bowyer_foundation, build_bowyer_ruin),
    "knapping_workshop": (build_knapping, build_knapping_foundation, build_knapping_ruin),
    "storage_pits": (build_storage_pits, build_storage_pits_foundation, build_storage_pits_ruin),
    "exchange_ground": (build_exchange, build_exchange_foundation, build_exchange_ruin),
}.items():
    MESHES[f"card_{name}"] = build
    MESHES[f"card_fndn_{name}"] = fndn
    MESHES[f"card_{name}_rubble"] = rubble

STRUCTURE = Structure("card_yards", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=card_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
