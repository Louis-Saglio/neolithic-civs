"""The Potters' Kiln, Work Camp, Cattle Pen, River Landing and Field of Cucuteni-Trypillia, with foundations,
ruins and ground decals.

    blender -b --factory-startup --python tools/blender/tryp_yards.py -- --out mod/art

Archaeology (docs/research/cucuteni-trypillia.md; docs/civs/cucuteni-trypillia.md, sections 4 and 14):

- Potters' Kiln: the communal three-channel kiln of Maidanetske (section 3.1): here a long clay dome over
  three flues with their stoke-holes towards a firing pit; kilns stood by dozens through the neighbourhoods
  (section 6). Painted pots stacked to dry, wasters, a heap of clay and the firewood are the yard of the
  craft; the drying shelter is a hypothesis.
- Work Camp: no storehouse is known (a hypothesis the mechanics need): a timber stack and split logs,
  ground stone (sandstone blocks, querns), a knapping floor with grey and black Volhynian flint, long
  blades and cores (sections 5.3, 6), under a lean-to roof.
- Cattle Pen: intensive cattle keeping in restricted pastures inside the settlement (section 5.2): a wattle
  fence among the houses, a byre roof against a daub wall, hay, a trough.
- River Landing: rivers fished, boats not attested (section 8, a hypothesis): mooring posts in the river,
  dugouts pulled up on the bank, a fish rack, a net.
- Field: emmer, einkorn and barley with plots of pea (section 5.1), a strip of flax (Videiko); manured by
  the cattle (section 5.1), so heaps of dung stand at its edge; no fence.

Sizes follow the templates: Kiln 20 x 20 m (the dome 9 x 6 m and 4.6 m high, the drying shelter 8.5 m),
Work Camp 9 x 9 m, Cattle Pen 13 x 13 m, River Landing 22 x 22 m, Field 28 x 28 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import field_looks as fl
from neolithic_art import lbk_crop, tryp_atlas
from neolithic_art import lbk_ground as ground
from neolithic_art import tryp_parts as tp
from neolithic_art.camps import Place, _blob
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    disc,
    dome,
    hay_heap,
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


# ------------------------------------------------------------------ Potters' Kiln (20 x 20 m)

KILN = (0.0, 1.0)  # centre of the dome
KILN_RX, KILN_RY, KILN_H = 3.0, 4.6, 4.6  # the dome runs along Y, its three stoke-holes at +Y


def stoke_hole(b: MeshBuilder, atlas, x: float, front: float) -> None:
    """A stoke-hole: an arched clay mouth standing out of the dome's front (+Y), open at its outer end, its
    vault and back sooted black, embers on its floor; the fire's prop point is set inside it."""
    w, h, rim = 0.6, 1.3, 0.22
    y0, y1 = front - 0.8, front + 0.7
    steps = 10

    def arch(radius_x, radius_z, s, y):
        a = math.pi * s
        return (x + radius_x * math.cos(a), y, radius_z * math.sin(a))

    axis = (x, (y0 + y1) / 2, 0.0)
    for i in range(steps):
        s0, s1 = i / steps, (i + 1) / steps
        a = math.pi * (s0 + s1) / 2
        beyond = (x + 4 * math.cos(a), (y0 + y1) / 2, 4 * math.sin(a))
        # The outer shell of sooted fired clay, the sooted vault inside, the rim between them at the mouth.
        b.quad(
            arch(w + rim, h + rim, s0, y0),
            arch(w + rim, h + rim, s1, y0),
            arch(w + rim, h + rim, s1, y1),
            arch(w + rim, h + rim, s0, y1),
            uv=atlas.uv("burnt_daub", 0.1, 0.1, 0.6, 0.6),
            outward_from=axis,
        )
        b.quad(
            arch(w, h, s0, y0),
            arch(w, h, s1, y0),
            arch(w, h, s1, y1),
            arch(w, h, s0, y1),
            uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
            outward_from=beyond,
        )
        b.quad(
            arch(w, h, s0, y1),
            arch(w + rim, h + rim, s0, y1),
            arch(w + rim, h + rim, s1, y1),
            arch(w, h, s1, y1),
            uv=atlas.uv("clay_red", 0.1, 0.1, 0.9, 0.9),
            outward_from=(x, y0, h / 2),
        )
    # The back of the mouth, inside the dome, and its floor of embers and ash.
    back = [arch(w, h, i / steps, y0) for i in range(steps + 1)]
    u0, v0, u1, v1 = atlas.uv("dark", 0.2, 0.2, 0.8, 0.8)
    b.polygon(back, [((u0 + u1) / 2, (v0 + v1) / 2)] * len(back), outward_from=(x, y1, h / 2))
    b.quad(
        (x - w, y0, 0.03),
        (x + w, y0, 0.03),
        (x + w, y1, 0.03),
        (x - w, y1, 0.03),
        uv=atlas.uv("charred", 0.1, 0.1, 0.9, 0.9),
        outward_from=(x, (y0 + y1) / 2, -1.0),
    )


def kiln_dome(b: MeshBuilder, atlas, cx: float, cy: float, seed: int = 0) -> None:
    """The kiln: a long clay dome over three flues, plastered and patched, reddened round three stoke-holes
    at its front (+Y), each in a red clay arch; a low clay wall closes the firing pit before them."""
    # Fired clay, buff to orange (the platform's fired edge), not the houses' lime-white plaster.
    dome(
        b,
        atlas,
        "platform",
        cx,
        cy,
        KILN_RX,
        KILN_RY,
        KILN_H,
        seed=seed,
        lump=0.05,
        sides=20,
        stacks=8,
        uv=atlas.uv("platform", 0.05, 0.16, 0.7, 0.46),
    )
    # Three ridges over the flues: the vault's lumps.
    for k, dx in enumerate((-1.6, 0.0, 1.6)):
        dome(
            b,
            atlas,
            "burnt_daub",
            cx + dx,
            cy - 0.4,
            0.9,
            KILN_RY * 0.75,
            KILN_H * 0.98,
            seed=seed + 10 + k,
            lump=0.06,
            sides=10,
            stacks=5,
            uv=atlas.uv("burnt_daub", 0.0, 0.0, 0.5, 0.5),
        )
    front = cy + KILN_RY * 0.97
    for k, dx in enumerate((-1.6, 0.0, 1.6)):
        stoke_hole(b, atlas, cx + dx, front)
        # The fire burns inside the mouth, on its floor, not in the open before it.
        b.prop_point(f"flue{k + 1}", (cx + dx, front + 0.3, 0.1))
    # Vents on top, and the firing pit's low wall before the stoke-holes.
    for dx in (-1.6, 0.0, 1.6):
        disc(b, atlas, "dark", cx + dx, cy - 0.6, 0.35, KILN_H + 0.02, 8)
    for sx in (-1, 1):
        log(
            b,
            atlas,
            (cx + sx * 3.4, front + 0.4, 0.35),
            (cx + sx * 3.4, front + 3.6, 0.35),
            0.4,
            region="daub_plain",
            seed=seed + 30 + sx,
        )
    b.prop_point("smoke", (cx, cy - 0.6, KILN_H + 0.3))


def pot_stack(b: MeshBuilder, atlas, x: float, y: float, rows: int = 3, seed: int = 0) -> None:
    """Painted pots stacked to dry, mouth down on a mat: a pyramid of pots."""
    rng = np.random.RandomState(seed)
    r = 0.24 * 2.2
    z = 0.0
    for row in range(rows):
        n = rows - row
        for k in range(n):
            for j in range(n):
                px = x + (k - (n - 1) / 2) * r * 2.0 + rng.uniform(-0.05, 0.05)
                py = y + (j - (n - 1) / 2) * r * 2.0 + rng.uniform(-0.05, 0.05)
                tp.painted_jar(b, atlas, px, py, scale=0.5, z=z, seed=seed + row * 20 + k * 5 + j)
        z += r * 1.85


def build_kiln(atlas):
    b = MeshBuilder()
    kiln_dome(b, atlas, *KILN, seed=1500)
    # The drying shelter (a hypothesis) with shelves of painted pots, on the west.
    shelter(b, atlas, Place(-6.4, -3.0, 0.0), 4.4, 8.6, eave=5.0, pitch=40.0, seed=1510)
    from tryp_halls import pot_shelf

    pot_shelf(b, atlas, Place(-6.4, -3.0, math.pi / 2), width=6.4, seed=1511)
    pot_stack(b, atlas, 4.8, -4.6, rows=3, seed=1520)
    pot_stack(b, atlas, 6.6, -1.4, rows=2, seed=1530)
    pot_stack(b, atlas, -6.6, 5.6, rows=2, seed=1535)
    # Clay dug for the pots, the firewood, wasters.
    dome(b, atlas, "earth", 5.6, 4.8, 1.6, 1.9, 1.1, seed=1540, uv=atlas.uv("platform", 0, 0.05, 1, 0.45))
    woodstack(b, atlas, Place(-3.4, -7.4, math.pi / 2), length=4.6, rows=4, radius=0.3, seed=1541)
    woodstack(b, atlas, Place(1.6, -7.6, math.pi / 2), length=4.0, rows=3, radius=0.28, seed=1542)
    tp.figure_sherds(b, atlas, 3.0, 8.4, 2.2, 14, seed=1543)
    tp.grinding_trough(b, atlas, -4.0, 7.2, angle=0.5, seed=1544)  # temper ground for the clay
    b.prop_point("garrisoned", (8.4, 8.4, 0.0))
    return b


def build_kiln_foundation(atlas):
    b = MeshBuilder()
    # The flues dug and the first courses of the dome on wattle formers.
    for dx in (-1.6, 0.0, 1.6):
        log(
            b,
            atlas,
            (dx, KILN[1] - KILN_RY + 0.5, 0.2),
            (dx, KILN[1] + KILN_RY, 0.2),
            0.35,
            region="dark",
            seed=1550 + int(dx * 10),
        )
    dome(
        b,
        atlas,
        "platform",
        *KILN,
        KILN_RX,
        KILN_RY,
        1.0,
        seed=1555,
        sides=20,
        stacks=3,
        uv=atlas.uv("platform", 0.05, 0.16, 0.7, 0.46),
    )
    for k in range(9):
        a = math.pi * k / 8
        b.tube(
            [
                (KILN_RX * math.cos(a), KILN[1] - 2.0, 0.6),
                (KILN_RX * 0.5 * math.cos(a), KILN[1] - 2.0, KILN_H * 0.8 * math.sin(a) + 0.6),
            ],
            [0.06, 0.05],
            5,
            atlas.uv("wattle"),
        )
    dome(b, atlas, "earth", 5.6, 4.8, 1.8, 2.0, 1.3, seed=1556, uv=atlas.uv("platform", 0, 0.05, 1, 0.45))
    woodstack(b, atlas, Place(-5.0, -6.0, math.pi / 2), length=4.0, rows=3, radius=0.28, seed=1557)
    return b


def build_kiln_ruin(atlas):
    b = MeshBuilder()
    # The dome broken open, its flues showing; the shelter burnt.
    dome(
        b,
        atlas,
        "burnt_daub",
        *KILN,
        KILN_RX * 1.05,
        KILN_RY * 1.05,
        1.6,
        seed=1560,
        lump=0.15,
        sides=16,
        stacks=4,
        uv=atlas.uv("burnt_daub"),
    )
    ruin(
        b,
        atlas,
        [(-8.6, -7.3, -4.2, 1.3)],
        [(-8.6, -7.3), (-4.2, -7.3), (-8.6, 1.3), (-4.2, 1.3)],
        seed=1561,
        heap_height=0.7,
    )
    tp.figure_sherds(b, atlas, 3.0, -3.0, 4.0, 30, seed=1562)
    b.prop_point("smoke", (0.0, 1.0, 1.6))
    b.prop_point("embers", (1.0, 3.0, 1.0))
    return b


def paint_kiln_ground(h, w):
    c = tp.canvas(h, w, 21.0, 21.0, seed=1570, half_x=9.6, half_y=9.6, sharp=3.0)
    tp.red_wash(c, [(0.0, 1.0, 5.4), (0.0, 7.4, 2.6)], 0.5)
    ground.pits(c, [(0.0, KILN[1] + KILN_RY + 2.0, 2.6, 1.5)], depth=7.0)  # the firing pit
    ground.ash(c, [(0.0, KILN[1] + KILN_RY + 2.0, 2.0)])
    tp.daub_spill(c, [(5.6, 4.8, 2.6), (-4.0, 7.2, 1.6)])
    ground.debris(c, [(-2.0, -7.5, 2.4)], colour="#B89A6A", density=0.86)
    return c.done()


# ------------------------------------------------------------------ Work Camp (9 x 9 m)


def build_work_camp(atlas):
    b = MeshBuilder()
    shelter(b, atlas, Place(-1.8, -1.6, 0.0), 3.2, 4.8, eave=4.6, pitch=40.0, seed=1600, walls=("x-",))
    woodstack(b, atlas, Place(2.6, -1.8, 0.0), length=4.2, rows=4, radius=0.3, seed=1601)
    for k in range(3):
        log(
            b,
            atlas,
            (1.2 + k * 0.7, 2.6, 0.32),
            (2.4 + k * 0.7, 3.6 + k * 0.2, 0.32),
            0.3,
            region="split",
            seed=1602 + k,
        )
    # The knapping floor: grey and black nodules, a seat, cores and long blades on a hide.
    stones(b, atlas, -1.8, 2.6, 1.4, 22, 0.38, "flint", seed=1610)
    tp.grinding_trough(b, atlas, -2.6, -1.2, angle=0.0, seed=1611)
    for k in range(4):
        _blob(
            b,
            (2.8 + (k % 2) * 1.0, 0.4 + (k // 2) * 0.9, 0.0),
            0.55,
            0.45,
            atlas.uv("amphibolite"),
            1612 + k,
            squash=0.8,
            sides=6,
            stacks=2,
        )
    from neolithic_art.lbk_parts import block

    block(b, atlas, 0.2, 3.4, radius=0.35, height=0.6, seed=1620)
    b.prop_point("garrisoned", (3.6, 3.6, 0.0))
    return b


def build_work_camp_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-3.4, -4.0), (-0.2, -4.0), (-3.4, 0.8), (-0.2, 0.8)]):
        stake(b, atlas, sx, sy, 3.6, 0.16, seed=1630 + k)
    woodstack(b, atlas, Place(2.4, -1.0, 0.0), length=3.6, rows=2, radius=0.28, seed=1635)
    stones(b, atlas, -1.6, 2.6, 1.0, 8, 0.36, "flint", seed=1636)
    return b


def build_work_camp_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-3.4, -4.0, -0.2, 0.8)],
        [(-3.4, -4.0), (-0.2, -4.0), (-3.4, 0.8), (-0.2, 0.8)],
        seed=1640,
        heap_height=0.6,
    )
    stones(b, atlas, -1.8, 2.6, 1.4, 14, 0.38, "flint", seed=1610)
    return b


def paint_work_camp_ground(h, w):
    c = tp.canvas(h, w, 10.0, 10.0, seed=1650, half_x=4.6, half_y=4.6, sharp=2.6)
    ground.debris(c, [(-1.8, 2.6, 2.2)], colour="#C9C4BA", density=0.82)  # knapping waste
    ground.debris(c, [(2.2, 1.6, 1.8)], colour="#B89A6A", density=0.84)  # wood chips
    return c.done()


# ------------------------------------------------------------------ Cattle Pen (13 x 13 m)

PEN_HALF = 5.6


def build_pen(atlas):
    b = MeshBuilder()
    h = PEN_HALF
    # The byre: a daub wall at the back, plastered white and painted, a thatched roof on posts over it.
    shelter(b, atlas, Place(0.0, -h + 1.8, math.pi / 2), 3.2, 9.6, eave=4.2, pitch=38.0, seed=1700)
    from neolithic_art.lbk_parts import wall_grid

    sub = MeshBuilder()
    wall_grid(sub, atlas, "daub", -1.6, -4.8, 4.8, 0.0, 3.9, -1, tile_length=4.8, seed=1702)
    wall_grid(sub, atlas, "daub", -1.3, -4.8, 4.8, 0.0, 3.9, 1, tile_length=4.8, seed=1703)
    sub.rotate_z(math.pi / 2)
    sub.translate((0.0, -h + 1.8, 0.0))
    b.extend(sub)
    # The wattle fence round the yard, a gate gap at the front.
    gate = 1.8
    wattle_fence(b, atlas, [(-gate, h), (-h, h), (-h, -h + 0.2)], height=2.2, seed=1710)
    wattle_fence(b, atlas, [(h, -h + 0.2), (h, h), (gate, h)], height=2.2, seed=1711)
    hay_heap(b, atlas, -3.4, -1.4, r=1.3, h=1.3, seed=1712)
    log(b, atlas, (1.6, 1.4, 0.4), (4.2, 1.6, 0.4), 0.34, region="split", seed=1713)  # trough
    rack(b, atlas, Place(-4.2, 1.6, math.pi / 2), width=2.4, height=2.6, levels=1, seed=1714)
    b.prop_point("garrisoned", (h + 0.6, h + 0.4, 0.0))
    return b


def build_pen_foundation(atlas):
    b = MeshBuilder()
    h = PEN_HALF
    for k, (sx, sy) in enumerate([(-h, -h), (h, -h), (h, h), (-h, h)]):
        stake(b, atlas, sx, sy, 2.6, 0.13, seed=1720 + k)
    b.tube([(-h, -h, 2.0), (h, -h, 2.0), (h, h, 2.0), (-h, h, 2.0), (-h, -h, 2.0)], [0.035] * 5, 4, atlas.uv("cord"))
    wattle_fence(b, atlas, [(-h, h), (-h, 0.0)], height=2.2, seed=1725)
    woodstack(b, atlas, Place(2.0, -2.0, 0.0), length=3.6, rows=2, radius=0.2, seed=1726)
    return b


def build_pen_ruin(atlas):
    b = MeshBuilder()
    h = PEN_HALF
    posts = [(x, y) for x in (-h, h) for y in np.linspace(-h, h, 6)] + [(x, -h) for x in np.linspace(-h, h, 6)]
    ruin(b, atlas, [(-4.8, -h + 0.2, 4.8, -h + 3.4)], posts, seed=1730, heap_height=0.7)
    return b


def paint_pen_ground(h, w):
    c = tp.canvas(h, w, 14.0, 14.0, seed=1740, half_x=6.4, half_y=6.4, sharp=4.0)
    ground.stain(c, [(0.0, 0.0, 5.0), (2.0, 3.0, 2.5)], "#34291D", 0.6)  # dung trodden into mud
    ground.debris(c, [(-3.0, -1.4, 2.0)], colour="#B9A46A", density=0.8)  # hay
    return c.done()


# ------------------------------------------------------------------ River Landing (22 x 22 m)
# The front (+Y) is the water side: the engine checks that a dock's obstruction front is in water.


def build_landing(atlas):
    from lbk_field_landing import dugout, fish_rack, net_frame

    b = MeshBuilder()
    # Mooring posts driven into the river bed, in a line out from the bank, with a rail to tie to.
    for k in range(6):
        y = 1.0 + k * 2.2
        for sx in (-2.0, 2.0):
            b.post(
                (sx, y, -4.0),
                6.2 + (0.6 if k % 2 else 0.0),
                0.26,
                7,
                atlas.uv("post"),
                top_radius=0.22,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=1800 + k * 2 + int(sx > 0),
            )
    for sx in (-2.0, 2.0):
        log(b, atlas, (sx, 0.6, 1.6), (sx, 12.4, 1.6), 0.14, seed=1815 + int(sx > 0))
    dugout(b, atlas, 3.8, 7.6, 8.6, 0.62, math.pi / 2, -0.8, worked=1.0, seed=1820)
    dugout(b, atlas, -3.8, 8.4, 7.8, 0.58, math.pi / 2 + 0.06, -0.8, worked=1.0, seed=1821)
    # Dugouts pulled up on the bank, one upturned on logs.
    dugout(b, atlas, -5.6, -3.0, 8.4, 0.66, math.pi / 2 - 0.2, 0.0, worked=1.0, seed=1825)
    dugout(b, atlas, 6.0, -4.0, 7.6, 0.6, math.pi / 2 + 0.15, 0.0, worked=1.0, seed=1826)
    fish_rack(b, atlas, Place(-2.4, -8.0, 0.0), width=4.4, seed=1830)
    net_frame(b, atlas, Place(4.6, -8.4, 0.2), seed=1835)
    from tryp_halls import banner_pole

    banner_pole(b, atlas, 0.0, -2.4, 9.0, seed=1840)
    shelter(b, atlas, Place(-7.4, -7.6, 0.0), 4.0, 4.0, eave=4.6, pitch=40.0, seed=1845, walls=("y-",))
    hearth(b, atlas, 1.8, -5.0, radius=0.8, seed=1850)
    tp.painted_jar(b, atlas, -6.2, -7.2, seed=1851)
    b.prop_point("hearth", (1.8, -5.0, 0.2))
    b.prop_point("garrisoned", (6.6, -8.6, 0.0))
    return b


def build_landing_foundation(atlas):
    b = MeshBuilder()
    for k in range(3):
        for sx in (-2.0, 2.0):
            b.post(
                (sx, 1.0 + k * 4.4, -4.0),
                5.0,
                0.24,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                seed=1860 + 2 * k + int(sx > 0),
            )
    from neolithic_art.lbk_parts import half_log

    half_log(b, atlas, (-5.0, -8.0, 0.75), (-5.0, 1.0, 0.75), 0.75, seed=1866)
    woodstack(b, atlas, Place(4.0, -5.0, 0.0), length=3.0, rows=3, radius=0.24, seed=1867)
    return b


def build_landing_ruin(atlas):
    b = MeshBuilder()
    posts = [(sx, 1.0 + k * 2.2) for k in range(6) for sx in (-2.0, 2.0)]
    ruin(b, atlas, [(-9.4, -9.6, -5.4, -5.6)], posts, seed=1870, heap_height=0.6)
    return b


def paint_landing_ground(h, w):
    c = tp.canvas(h, w, 24.0, 24.0, seed=1880, half_x=10.4, half_y=10.4, sharp=2.6)
    shore = c.y + (c.noise(2.0, 41) - 0.5) * 4.0
    c.alpha = c.alpha * smoothstep(2.0, -1.0, shore)
    ground.ash(c, [(1.8, -5.0, 1.0)])
    ground.stain(c, [(0.0, 0.0, 4.0), (-4.0, -2.0, 4.5)], "#3A3124", 0.5)
    return c.done()


# ------------------------------------------------------------------ Field (28 x 28 m)

HALF = 12.6
CEREALS = [(-12.0, -12.0, -1.0, 12.0), (1.0, -12.0, 12.0, 2.6)]
PEAS = (1.0, 4.0, 12.0, 8.4)
FLAX = (1.0, 9.6, 12.0, 12.0)
CROP = 1.45


def build_field(atlas):
    b = MeshBuilder()
    b.prop_point("crop", (0.0, 0.0, 0.0))
    # Dung carted from the pens heaped at the field's edge (manuring, section 5.1), sheaves, a basket.
    for k, (x, y) in enumerate([(-13.2, 6.0), (-13.4, -4.0), (13.2, -8.0)]):
        dome(b, atlas, "dark", x, y, 1.2, 1.6, 0.8, seed=1900 + k, lump=0.2, sides=10, stacks=3)
    for k, (sx, sy) in enumerate([(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (-13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.6, 0.14, seed=1910 + k)
    for k, (sx, sy) in enumerate([(2.2, 3.3), (3.0, 3.4), (3.8, 3.2), (4.6, 3.4)]):
        sheaf(b, atlas, sx, sy, height=1.8, radius=0.3, lean=0.2, seed=1915 + k)
    tp.painted_jar(b, atlas, -0.2, 3.2, scale=0.6, seed=1920)
    return b


def paint_field_ground(h, w):
    c = tp.canvas(h, w, 30.0, 30.0, seed=1930, half_x=HALF + 0.6, half_y=HALF + 0.6, sharp=6.0, opacity=0.95)
    ground.furrows(c, (-HALF, -HALF, HALF, HALF), spacing=0.9, colour="#3E2F22")
    rows = c.noise(1.2, 11)
    straw = np.zeros_like(c.x)
    for x0, y0, x1, y1 in CEREALS:
        straw = np.maximum(straw, ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float))
    c.rgb = mix(c.rgb, hex_rgb("#6E5A36") * (0.8 + 0.3 * rows)[..., None], (straw * 0.5)[..., None])
    green = np.zeros_like(c.x)
    for x0, y0, x1, y1 in (PEAS, FLAX):
        green = np.maximum(green, ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float))
    c.rgb = mix(c.rgb, hex_rgb("#4F5A2C") * (0.8 + 0.3 * rows)[..., None], (green * 0.55)[..., None])
    ground.stain(c, [(-13.2, 6.0, 2.2), (-13.4, -4.0, 2.2), (13.2, -8.0, 2.2)], "#2C231A", 0.6)
    path = ((np.abs(c.x) < 1.0) | ((c.x > 0) & (np.abs(c.y - 3.3) < 0.6))) & (np.abs(c.y) < HALF)
    c.rgb = mix(c.rgb, hex_rgb("#4A3A2A"), path[..., None] * 0.8)
    return c.done()


# The other looks of the Field, one drawn at random for each (field_looks): barley with bitter vetch, pulses
# on manured soil, emmer half reaped, stubble burnt after the harvest (dossier 4: chief crops emmer, einkorn,
# barley, pea, bitter vetch, flax; manuring; stubble-burning implied by charred straw and chaff).
def dress_barley(b, atlas):
    for k, (x, y) in enumerate([(-13.2, -8.0), (13.2, 5.0)]):
        dome(b, atlas, "dark", x, y, 1.2, 1.6, 0.8, seed=1970 + k, lump=0.2, sides=10, stacks=3)
    for k, (sx, sy) in enumerate([(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (-13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.6, 0.14, seed=1975 + k)
    tp.painted_jar(b, atlas, 1.2, 4.2, scale=0.6, seed=1979)


def dress_pulses(b, atlas):
    # Dung spread from the pens: low heaps along the plot, a basket and a hoe on the path.
    for k, (x, y) in enumerate([(-6.0, -13.2), (0.0, -13.3), (6.0, -13.2), (-13.3, 2.0)]):
        dome(b, atlas, "dark", x, y, 1.0, 1.3, 0.55, seed=1980 + k, lump=0.25, sides=9, stacks=3)
    wattle_fence(b, atlas, [(-13.4, 13.4), (13.4, 13.4), (13.4, -4.0)], height=1.5, seed=1985)
    log(b, atlas, (-4.0, 0.5, 0.08), (-1.6, 0.8, 0.12), 0.05, seed=1986)
    log(b, atlas, (-1.8, 0.7, 0.12), (-1.3, 0.8, 0.32), 0.08, region="bone", seed=1987)  # antler hoe


def dress_reaped(b, atlas):
    for k, (sx, sy) in enumerate([(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (-13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.6, 0.14, seed=1990 + k)
    tp.painted_jar(b, atlas, 2.0, 0.8, scale=0.6, seed=1994)
    log(b, atlas, (-1.4, 0.9, 0.08), (0.8, 1.1, 0.1), 0.05, seed=1995)  # a sickle's haft left on the edge


def dress_burnt(b, atlas):
    for k, (sx, sy) in enumerate([(-13.4, -13.4), (13.4, -13.4), (13.4, 13.4), (-13.4, 13.4)]):
        stake(b, atlas, sx, sy, 2.6, 0.14, seed=2000 + k)
    for k, (x, y) in enumerate([(-13.0, -9.6), (-13.2, -3.0)]):  # straw raked off the plot before the fire
        hay_heap(b, atlas, x, y, 1.2, seed=2005 + k)
    dome(b, atlas, "dark", -13.2, 8.0, 1.2, 1.6, 0.8, seed=2008, lump=0.2, sides=10, stacks=3)


REAPED_STOOKS = ((-8.4, -8.2), (-2.2, -9.6), (4.2, -7.6), (9.4, -9.8), (-5.6, -3.6), (0.8, -4.4), (6.6, -3.2))
FIELD_LOOKS = [
    fl.Look(
        "barley",
        [
            lbk_crop.Plot("einkorn", (-12.0, -12.0, 12.0, 3.0), 1.25, 0.75, "x"),  # barley: einkorn's texture
            lbk_crop.Plot("pulses", (-12.0, 5.0, 12.0, 12.0), 0.75, 0.95, "y", jitter=0.15),  # bitter vetch
        ],
        "#3E3024",
        [(-12.6, 3.0, 12.6, 5.0)],
        dress_barley,
        "barley in rows across, a strip of bitter vetch, dung at the edge",
        2010,
    ),
    fl.Look(
        "pulses",
        [
            lbk_crop.Plot("pulses", (-12.0, -12.0, 12.0, -0.4), 0.85, 1.0, "y"),
            lbk_crop.Plot("emmer", (-12.0, 1.6, 12.0, 12.0), CROP, 0.8, "x"),
        ],
        "#2E241B",
        [(-12.6, -0.4, 12.6, 1.6)],
        dress_pulses,
        "peas on dark manured soil, a plot of emmer behind a wattle fence",
        2020,
    ),
    fl.Look(
        "reaped",
        [
            lbk_crop.Plot("emmer", (-12.0, 1.4, 12.0, 12.0), CROP, 0.8, "x"),
            lbk_crop.Plot("stubble", (-12.0, -12.0, 12.0, -0.4), 0.4, 0.55, "x"),
            lbk_crop.Plot("stooks", (-12.0, -12.0, 12.0, -0.4), 2.3, spots=REAPED_STOOKS),
        ],
        "#3A2E22",
        [],
        dress_reaped,
        "emmer half reaped: stubble set with stooks of sheaves, the rest standing",
        2030,
    ),
    fl.Look(
        "burnt",
        [
            lbk_crop.Plot("einkorn", (-12.0, 2.0, 12.0, 12.0), 1.2, 0.75, "y"),
            lbk_crop.Plot("stubble", (-12.0, -12.0, -1.0, 0.4), 0.35, 0.6, "x"),
        ],
        "#3A2E22",
        [(-12.6, 0.4, 12.6, 2.0)],
        dress_burnt,
        "stubble burnt after the harvest, einkorn still standing",
        2040,
        burnt=[(-1.0, -12.0, 12.0, 0.4)],
    ),
]


def build_field_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.2, 0.14, seed=1940 + k)
    pts = [(-HALF, -HALF, 1.8), (HALF, -HALF, 1.8), (HALF, HALF, 1.8), (-HALF, HALF, 1.8), (-HALF, -HALF, 1.8)]
    b.tube(pts, [0.035] * 5, 4, atlas.uv("cord"))
    dome(b, atlas, "dark", -10.0, 10.0, 1.2, 1.4, 0.7, seed=1945, lump=0.2)
    return b


def build_field_ruin(atlas):
    b = MeshBuilder()
    rng = np.random.RandomState(1950)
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
            seed=1951 + k,
            sides=7,
            stacks=2,
        )
    return b


# ------------------------------------------------------------------ Ploughed field (56 x 28 m)

# The field of the Ox-drawn Ard (a hypothesis: the plough is disputed, dossier 5.1): long strips turned by
# an ard along the field's length, a bare headland at each end where the oxen turn, the ard and its yoke
# left on one headland, dung heaped along the edge.
LARGE_HALF_X = 26.6
LARGE_HALF_Y = 12.6
LARGE_CROPS = 24.4  # the strips stop short of the headlands
LARGE_PLOTS = [
    lbk_crop.Plot("emmer", (-LARGE_CROPS, -12.0, LARGE_CROPS, -4.6), CROP, 0.8, "x"),
    lbk_crop.Plot("einkorn", (-LARGE_CROPS, -3.0, LARGE_CROPS, 5.0), 1.25, 0.75, "x"),  # barley: einkorn's texture
    lbk_crop.Plot("pulses", (-LARGE_CROPS, 6.6, LARGE_CROPS, 12.0), 0.8, 0.95, "x"),
]


def ard(b, atlas, x, y, seed):
    """A wooden ard lying on the headland: the beam, the share and the stilt, and the yoke beside it."""
    log(b, atlas, (x - 2.6, y, 0.25), (x + 2.2, y + 0.3, 0.75), 0.11, seed=seed)  # the beam
    log(b, atlas, (x - 2.9, y - 0.1, 0.05), (x - 1.6, y + 0.05, 0.5), 0.09, seed=seed + 1)  # share and sole
    log(b, atlas, (x - 2.0, y, 0.4), (x - 2.6, y + 0.1, 1.5), 0.06, seed=seed + 2)  # the stilt
    log(b, atlas, (x + 2.6, y - 1.4, 0.12), (x + 2.8, y + 2.0, 0.12), 0.09, seed=seed + 3)  # the yoke


def build_field_large(atlas):
    b = MeshBuilder()
    b.prop_point("crop", (0.0, 0.0, 0.0))
    for k, (x, y) in enumerate([(-14.0, -13.3), (6.0, -13.3), (20.0, 13.3)]):
        dome(b, atlas, "dark", x, y, 1.2, 1.6, 0.8, seed=2100 + k, lump=0.2, sides=10, stacks=3)
    for k, (sx, sy) in enumerate([(-27.4, -13.4), (27.4, -13.4), (27.4, 13.4), (-27.4, 13.4), (0.0, 13.4)]):
        stake(b, atlas, sx, sy, 2.6, 0.14, seed=2110 + k)
    ard(b, atlas, 25.4, -6.0, seed=2120)
    for k, (sx, sy) in enumerate([(-25.8, 2.0), (-25.6, 2.8), (-25.9, 3.6)]):
        sheaf(b, atlas, sx, sy, height=1.8, radius=0.3, lean=0.2, seed=2130 + k)
    tp.painted_jar(b, atlas, -25.4, -1.0, scale=0.6, seed=2135)
    return b


def paint_field_large_ground(h, w):
    c = tp.canvas(
        h, w, 58.0, 30.0, seed=2140, half_x=LARGE_HALF_X + 0.6, half_y=LARGE_HALF_Y + 0.6, sharp=6.0, opacity=0.95
    )
    # Ard furrows along the whole length, headlands included.
    ground.furrows(
        c, (-LARGE_HALF_X, -LARGE_HALF_Y, LARGE_HALF_X, LARGE_HALF_Y), spacing=0.8, colour="#3E2F22", along="x"
    )
    rows = c.noise(1.2, 11)
    for plot, colour, share in zip(LARGE_PLOTS, ("#6E5A36", "#6A5A38", "#4F5A2C"), (0.5, 0.5, 0.55), strict=True):
        x0, y0, x1, y1 = plot.rect
        inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
        c.rgb = mix(c.rgb, hex_rgb(colour) * (0.8 + 0.3 * rows)[..., None], (inside * share)[..., None])
    ground.stain(c, [(-14.0, -13.3, 2.2), (6.0, -13.3, 2.2), (20.0, 13.3, 2.2)], "#2C231A", 0.6)
    # The headlands, trodden by the oxen as they turn.
    headland = (np.abs(c.x) > LARGE_CROPS + 0.4) & (np.abs(c.x) < LARGE_HALF_X) & (np.abs(c.y) < LARGE_HALF_Y)
    c.rgb = mix(c.rgb, hex_rgb("#4A3A2A"), headland[..., None] * 0.5)
    return c.done()


def build_field_large_foundation(atlas):
    b = MeshBuilder()
    corners = [
        (-LARGE_HALF_X, -LARGE_HALF_Y),
        (LARGE_HALF_X, -LARGE_HALF_Y),
        (LARGE_HALF_X, LARGE_HALF_Y),
        (-LARGE_HALF_X, LARGE_HALF_Y),
    ]
    for k, (sx, sy) in enumerate(corners):
        stake(b, atlas, sx, sy, 2.2, 0.14, seed=2150 + k)
    pts = [(x, y, 1.8) for x, y in corners + corners[:1]]
    b.tube(pts, [0.035] * 5, 4, atlas.uv("cord"))
    ard(b, atlas, 22.0, -6.0, seed=2155)
    return b


def build_field_large_ruin(atlas):
    b = MeshBuilder()
    rng = np.random.RandomState(2160)
    for k in range(70):
        x, y = rng.uniform(-25, 25), rng.uniform(-11, 11)
        dome(
            b,
            atlas,
            "charred",
            x,
            y,
            rng.uniform(0.8, 1.6),
            rng.uniform(0.8, 1.6),
            0.25,
            seed=2161 + k,
            sides=7,
            stacks=2,
        )
    return b


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "tryp_kiln_ground": Ground("tryp_kiln_ground", 21.0, 21.0, paint_kiln_ground, pixels_per_metre=20.0),
    "tryp_work_camp_ground": Ground("tryp_work_camp_ground", 10.0, 10.0, paint_work_camp_ground, pixels_per_metre=32.0),
    "tryp_cattle_pen_ground": Ground("tryp_cattle_pen_ground", 14.0, 14.0, paint_pen_ground, pixels_per_metre=24.0),
    "tryp_river_landing_ground": Ground(
        "tryp_river_landing_ground", 24.0, 24.0, paint_landing_ground, pixels_per_metre=20.0
    ),
    "tryp_field_ground": Ground(
        "tryp_field_ground", 30.0, 30.0, paint_field_ground, pixels_per_metre=34.0, normal_strength=3.0
    ),
    "tryp_field_large_ground": Ground(
        "tryp_field_large_ground", 58.0, 30.0, paint_field_large_ground, pixels_per_metre=17.0, normal_strength=3.0
    ),
    **{
        f"tryp_field_{look.name}_ground": Ground(
            f"tryp_field_{look.name}_ground",
            30.0,
            30.0,
            fl.painter(look, tp.canvas, 30.0, HALF, tint=(0.8, 0.74, 0.7)),
            pixels_per_metre=17.0,
            normal_strength=3.0,
        )
        for look in FIELD_LOOKS
    },
}


def building(name, comment, props=(), destruction="medium", garrison=True, rubble=True, alternatives=(), look="base"):
    stem = f"tryp_{name}"
    actors = [
        Actor(
            f"tryp/{name}",
            stem,
            ground=GROUNDS[f"{stem}_ground"],
            props=list(props),
            destruction=destruction,
            garrison=garrison,
            comment=comment,
            look=look,
            alternatives=list(alternatives),
        ),
        Actor(
            f"tryp/fndn_{name}",
            f"fndn_{stem}",
            kind="foundation",
            ground=GROUNDS[f"{stem}_ground"],
            comment=f"Foundation of the {name.replace('_', ' ').title()}.",
        ),
    ]
    if rubble:
        actors.append(
            Actor(
                f"tryp/{name}_rubble",
                f"{stem}_rubble",
                kind="rubble",
                comment=f"Burnt ruin of the {name.replace('_', ' ').title()}.",
            )
        )
    return actors


FLUES = [("particle/flame_firepit_2.xml", f"flue{k}") for k in (1, 2, 3)]

ACTORS = [
    *building(
        "kiln",
        "Potters' Kiln: a clay dome over three flues (Maidanetske), painted pots drying, clay and firewood.",
        props=[("particle/smoke_light.xml", "smoke"), *FLUES],
        destruction="large",
    ),
    *building(
        "work_camp", "Work Camp: a lean-to, a timber stack, sandstone blocks and a knapping floor of Volhynian flint."
    ),
    *building(
        "cattle_pen", "Cattle Pen: a wattle fence round a yard, a thatched byre against a painted wall, hay, a trough."
    ),
    *building(
        "river_landing",
        "River Landing: mooring posts in the river, dugouts afloat and pulled up, a fish rack, a net.",
        props=[("particle/smoke_light.xml", "hearth")],
    ),
    *building(
        "field",
        "Field, one of five looks drawn at random for each field: emmer, einkorn and barley, peas and a strip of "
        "flax, dung heaped at the edge; " + "; ".join(look.comment for look in FIELD_LOOKS) + ".",
        props=[("structures/neolithic/tryp/field_crop.xml", "crop")],
        garrison=False,
        look="mixed",
        alternatives=[
            Alternative(
                look.name,
                f"tryp_field_{look.name}",
                GROUNDS[f"tryp_field_{look.name}_ground"],
                [(f"structures/neolithic/tryp/field_crop_{look.name}.xml", "crop")],
            )
            for look in FIELD_LOOKS
        ],
    ),
    *building(
        "field_large",
        "Ploughed field: long strips of emmer, barley and peas turned by an ard along its length, bare headlands "
        "where the oxen turn, the ard and its yoke left on one of them, dung heaped at the edge.",
        props=[("structures/neolithic/tryp/field_large_crop.xml", "crop")],
        garrison=False,
    ),
]

MESHES = {
    "tryp_kiln": build_kiln,
    "fndn_tryp_kiln": build_kiln_foundation,
    "tryp_kiln_rubble": build_kiln_ruin,
    "tryp_work_camp": build_work_camp,
    "fndn_tryp_work_camp": build_work_camp_foundation,
    "tryp_work_camp_rubble": build_work_camp_ruin,
    "tryp_cattle_pen": build_pen,
    "fndn_tryp_cattle_pen": build_pen_foundation,
    "tryp_cattle_pen_rubble": build_pen_ruin,
    "tryp_river_landing": build_landing,
    "fndn_tryp_river_landing": build_landing_foundation,
    "tryp_river_landing_rubble": build_landing_ruin,
    "tryp_field": build_field,
    **{f"tryp_field_{look.name}": fl.builder(look) for look in FIELD_LOOKS},
    "fndn_tryp_field": build_field_foundation,
    "tryp_field_rubble": build_field_ruin,
    "tryp_field_large": build_field_large,
    "fndn_tryp_field_large": build_field_large_foundation,
    "tryp_field_large_rubble": build_field_large_ruin,
}

STRUCTURE = Structure("tryp_yards", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=tryp_atlas)


def build_crop() -> None:
    """The field's standing crops: cards of Linear Pottery's crop texture (`lbk_crop`) in this field's plots."""
    from neolithic_art import lbk_crop
    from neolithic_art.collada import write_dae
    from neolithic_art.structures import ACTOR_DIR, MESH_DIR, parse_args

    out = parse_args().out
    plots = [
        lbk_crop.Plot("emmer", CEREALS[0], CROP, 0.8, "y"),
        lbk_crop.Plot("einkorn", CEREALS[1], 1.25, 0.75, "x"),  # barley has no texture of its own: einkorn's
        lbk_crop.Plot("pulses", PEAS, 0.8, 0.9, None),
        lbk_crop.Plot("flax", FLAX, 1.2, 0.8, "x"),
    ]
    b = lbk_crop.crop(plots, seed=1960)
    b.rotate_z(math.pi)
    stats = write_dae(b.to_blender("tryp_field_crop"), out / MESH_DIR / "tryp_field_crop.dae")
    print(f"[art] tryp_field_crop: {stats['vertices']} vertices, {stats['triangles']} triangles")
    (out / ACTOR_DIR / "tryp" / "field_crop.xml").write_text(
        lbk_crop.actor_xml("tryp_field_crop", "the Cucuteni-Trypillia Field")
    )
    fl.crop_actors(out, "tryp", "tryp_field_crop", FIELD_LOOKS, "a Cucuteni-Trypillia Field")
    b = lbk_crop.crop(LARGE_PLOTS, seed=2170)
    b.rotate_z(math.pi)
    stats = write_dae(b.to_blender("tryp_field_large_crop"), out / MESH_DIR / "tryp_field_large_crop.dae")
    print(f"[art] tryp_field_large_crop: {stats['vertices']} vertices, {stats['triangles']} triangles")
    (out / ACTOR_DIR / "tryp" / "field_large_crop.xml").write_text(
        lbk_crop.actor_xml("tryp_field_large_crop", "the Cucuteni-Trypillia Ploughed field")
    )


if __name__ == "__main__":
    main(STRUCTURE)
    build_crop()
