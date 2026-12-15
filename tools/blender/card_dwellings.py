"""The dwellings of the Cardial: the Hamlet, the Pioneer camp, the Oval house and the Platform hut, each with its
foundation, its burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/card_dwellings.py -- --out mod/art

Archaeology (docs/research/cardial.md, section 3; design docs/civs/cardial.md, section 14): the pioneer hut of
Peiro Signado is a single oval building of posts and partly burnt daub among clay-extraction pits reused as
dumps; pioneer Mas d'Is has huts and house pits, scattered \"family units\"; Cabecicos Negros small round or oval
structures of stone and mud. La Draga's huts stood on platforms of Y-forked oak piles about 30 cm off the lake
marl, decked with split triangular boards, the hut (about 3 m inside) on one part and about 3.3 m of open work
space on the other, \"probably\" gable-roofed. Walls and roofs are not preserved: red daub on a stone footing,
roofs of reed and plant stems (by analogy with La Marmotta), the painted band and the Hamlet's pole are
hypotheses.

Footprints (templates): Hamlet 27 x 33 m (obstruction 25 x 31); Pioneer camp 12 x 14 m (10 x 12); Oval house a
circle of 5 m radius (7 x 7); Platform hut 10 x 16 m (8 x 14).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import card_atlas
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.card_parts import (
    canvas,
    coiled_basket,
    dugout,
    fish_rack,
    footing_ring,
    hut_posts,
    oval_hut,
    oval_ruin,
    sandy,
    shell_heap,
    shells,
    tall_pole,
    vessel,
)
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import dome, hearth, log, ruin, stake, storage_pit, woodstack
from neolithic_art.parts import GabledRoof, daub_wall, gable_end, gabled_roof
from neolithic_art.structures import Actor, Ground, Structure, main


def reed_bundles(b, atlas, x, y, count=4, angle=0.0, seed=0):
    """Bundles of cut reed lying ready for a roof."""
    for k in range(count):
        dx, dy = math.cos(angle), math.sin(angle)
        off = (k - count / 2) * 0.75
        b.beam(
            (x - dx * 2.2 - dy * off, y - dy * 2.2 + dx * off, 0.35 + 0.3 * (k % 2)),
            (x + dx * 2.2 - dy * off, y + dy * 2.2 + dx * off, 0.35 + 0.3 * (k % 2)),
            0.36,
            9,
            atlas.uv("butts", 0.0, 0.0, 1.0, 1.0),
            cap=atlas.uv("butts", 0.0, 0.0, 0.1, 1.0),
            seed=seed + k,
        )


def hut_site(b, atlas, place, rx, ry, done=0.5, seed=0):
    """An oval hut begun: the footing partly laid, posts standing in their pits, a cord round the plan."""
    footing_ring(b, atlas, place, rx, ry, 0.6, done=done, seed=seed)
    for k, (px, py) in enumerate(hut_posts(rx - 0.1, ry - 0.1, 10)):
        p = place((px, py, 0.0))
        if k % 2 == 0:
            b.post(
                p, 3.2, 0.16, 7, atlas.uv("post"), top_radius=0.13, cap=atlas.uv("log_ends"), wobble=0.12, seed=seed + k
            )
        else:
            dome(b, atlas, "earth", p[0], p[1], 0.6, 0.6, 0.2, seed=seed + 30 + k, sides=8, stacks=2)
    ring = [
        place((rx * 1.12 * math.cos(a), ry * 1.12 * math.sin(a), 1.3))
        for a in [2 * math.pi * k / 16 for k in range(16)]
    ]
    b.tube(ring, [0.03] * 16, 4, atlas.uv("cord"), closed=True)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4
        stake(
            b, atlas, *place((rx * 1.12 * math.cos(a), ry * 1.12 * math.sin(a), 0.0))[:2], 1.6, 0.1, seed=seed + 50 + k
        )


# ------------------------------------------------------------------ Oval house (7 x 9 m, 8 m high)

HOUSE_RX, HOUSE_RY = 3.5, 4.4


def build_house(atlas):
    b = MeshBuilder()
    oval_hut(b, atlas, Place(0.0, -0.3), HOUSE_RX, HOUSE_RY, wall=3.6, top=8.0, ridge=0.9, seed=1201)
    vessel(b, atlas, 1.6, HOUSE_RY + 0.4, "jar", scale=1.0, seed=1)
    vessel(b, atlas, 2.4, HOUSE_RY - 0.1, "bowl", scale=0.8, seed=2)
    coiled_basket(b, atlas, -1.9, HOUSE_RY + 0.2, seed=3)
    b.prop_point("garrisoned", (2.8, HOUSE_RY + 0.2, 0.0))
    return b


def build_house_foundation(atlas):
    b = MeshBuilder()
    hut_site(b, atlas, Place(0.0, -0.3), HOUSE_RX, HOUSE_RY, done=0.45, seed=1210)
    reed_bundles(b, atlas, 4.6, 0.0, 3, angle=math.pi / 2, seed=1220)
    dome(b, atlas, "earth", -4.2, 2.0, 1.2, 1.0, 0.8, seed=1230)
    return b


def build_house_ruin(atlas):
    b = MeshBuilder()
    oval_ruin(b, atlas, Place(0.0, -0.3), HOUSE_RX, HOUSE_RY, seed=1240)
    vessel(b, atlas, 1.6, HOUSE_RY + 0.4, "jar", scale=0.9, seed=4)
    return b


def paint_house_ground(h, w):
    c = canvas(h, w, 11.0, 12.0, seed=1250, half_x=4.9, half_y=5.6, sharp=2.0, opacity=0.85)
    ground.pits(c, [(3.9, -3.6, 1.3, 1.0), (-4.1, -2.4, 0.9, 1.2)], depth=6.0)  # the house pits of Mas d'Is
    shells(c, [(-1.5, 5.0, 1.5)])
    return c.done()


# ------------------------------------------------------------------ Pioneer camp (one hut and a canoe)

CAMP_RX, CAMP_RY = 3.2, 4.0


def build_camp(atlas):
    b = MeshBuilder()
    oval_hut(b, atlas, Place(-1.4, -1.2), CAMP_RX, CAMP_RY, wall=3.4, top=7.4, ridge=0.6, seed=1301)
    dugout(b, atlas, Place(4.1, -0.4, 0.05), length=10.0, beam=1.5, depth=0.85, ribs=3, seed=1302, paddles=2)
    hearth(b, atlas, 1.2, 4.9, radius=0.75, seed=1303)
    vessel(b, atlas, -0.2, 4.4, "jar", seed=5)
    vessel(b, atlas, -3.6, 3.6, "cylinder", seed=6)
    coiled_basket(b, atlas, 2.6, 5.6, radius=0.5, fill="shell", seed=7)
    b.prop_point("garrisoned", (2.2, 5.8, 0.0))
    b.prop_point("smoke", (1.2, 4.9, 0.4))
    return b


def build_camp_foundation(atlas):
    b = MeshBuilder()
    hut_site(b, atlas, Place(-1.4, -1.2), CAMP_RX, CAMP_RY, done=0.4, seed=1310)
    dugout(b, atlas, Place(4.1, -0.4, 0.05), length=10.0, beam=1.5, depth=0.85, ribs=3, seed=1302)
    reed_bundles(b, atlas, -1.2, 4.8, 2, seed=1320)
    return b


def build_camp_ruin(atlas):
    b = MeshBuilder()
    oval_ruin(b, atlas, Place(-1.4, -1.2), CAMP_RX, CAMP_RY, seed=1330, heap=1.0)
    for k in range(4):  # the canoe burnt where it lay
        log(
            b,
            atlas,
            (4.0 + 0.3 * (k % 2), -4.5 + 2.3 * k, 0.3),
            (4.3 - 0.2 * (k % 2), -2.6 + 2.3 * k, 0.25),
            0.4,
            region="charred",
            seed=1331 + k,
        )
    return b


def paint_camp_ground(h, w):
    c = canvas(h, w, 13.0, 15.0, seed=1340, half_x=5.6, half_y=6.6, sharp=2.0, opacity=0.85)
    ground.pits(c, [(-4.8, 4.8, 1.0, 1.3), (2.6, -5.6, 1.4, 0.9)], depth=6.0)  # clay pits reused as dumps
    ground.ash(c, [(1.2, 4.9, 0.9)])
    sandy(c, [(4.1, -0.4, 3.0)], 0.5)
    shells(c, [(2.6, 5.6, 1.6)])
    return c.done()


# ------------------------------------------------------------------ Hamlet (four huts round a hearth area)

HUTS = [  # (x, y, angle, rx, ry, top, ridge)
    (0.0, -7.6, 0.0, 4.6, 5.7, 11.2, 1.6),
    (-8.0, 3.6, -math.pi / 2 - 0.15, 3.3, 4.2, 8.2, 0.8),
    (8.1, 2.4, math.pi / 2 + 0.1, 3.4, 4.3, 8.4, 0.8),
    (-8.3, -10.4, -math.pi / 4, 2.9, 3.6, 7.2, 0.5),
]
HEARTH = (0.0, 4.0)


def build_hamlet(atlas):
    b = MeshBuilder()
    for k, (x, y, a, rx, ry, top, ridge_half) in enumerate(HUTS):
        oval_hut(
            b, atlas, Place(x, y, a), rx, ry, wall=3.9 if k == 0 else 3.5, top=top, ridge=ridge_half, seed=1401 + 10 * k
        )
    hearth(b, atlas, *HEARTH, radius=1.2, seed=1450)
    tall_pole(b, atlas, 4.6, 12.6, height=14.5, seed=1451)
    for k, (x, y, kind) in enumerate(
        [(-2.6, 6.8, "jar"), (-3.4, 6.0, "bottle"), (2.6, 6.6, "bowl"), (3.2, 5.8, "jar"), (-1.5, -0.6, "cylinder")]
    ):
        vessel(b, atlas, x, y, kind, seed=10 + k)
    coiled_basket(b, atlas, -4.4, 7.8, seed=20)
    coiled_basket(b, atlas, 1.8, -0.8, radius=0.5, fill="shell", seed=21)
    for k, (x, y, state) in enumerate([(8.8, -6.0, "sealed"), (10.6, -8.8, "covered"), (7.8, -10.4, "open")]):
        storage_pit(b, atlas, x, y, radius=1.0, seed=1460 + k, state=state)
    fish_rack(b, atlas, Place(9.6, 12.6, 0.2), width=4.0, height=3.4, seed=1470)
    woodstack(b, atlas, Place(-11.2, -3.6), length=3.2, rows=3, radius=0.28, seed=1480)
    shell_heap(b, atlas, -5.8, 13.6, r=1.5, h=0.7, seed=1490)
    b.prop_point("garrisoned", (7.2, 14.6, 0.0))
    b.prop_point("smoke", (HEARTH[0], HEARTH[1], 0.5))
    return b


def build_hamlet_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y, a, rx, ry, _top, _ridge) in enumerate(HUTS):
        hut_site(b, atlas, Place(x, y, a), rx, ry, done=0.5 - 0.1 * k, seed=1500 + 40 * k)
    reed_bundles(b, atlas, 4.5, 10.5, 4, seed=1660)
    woodstack(b, atlas, Place(-11.2, -3.6), length=3.2, rows=3, radius=0.28, seed=1480)
    hearth(b, atlas, *HEARTH, radius=1.2, seed=1450)
    return b


def build_hamlet_ruin(atlas):
    b = MeshBuilder()
    for k, (x, y, a, rx, ry, _top, _ridge) in enumerate(HUTS):
        oval_ruin(b, atlas, Place(x, y, a), rx, ry, seed=1700 + 30 * k, heap=1.5 if k == 0 else 1.1)
    for k, (x, y) in enumerate([(8.8, -6.0), (10.6, -8.8), (7.8, -10.4)]):
        storage_pit(b, atlas, x, y, radius=1.0, seed=1800 + k, state="open")
    b.post((4.6, 12.6, 0.0), 6.0, 0.22, 7, atlas.uv("charred"), top_radius=0.1, wobble=0.2, seed=1810)
    return b


def paint_hamlet_ground(h, w):
    c = canvas(h, w, 31.0, 37.0, seed=1900, half_x=14.0, half_y=17.0, sharp=2.2, opacity=0.9)
    ground.pits(
        c,
        [
            (-11.8, 9.8, 1.6, 2.2),
            (-10.6, 13.6, 1.0, 1.2),
            (12.0, -1.6, 1.3, 2.4),
            (11.6, 8.0, 1.4, 1.2),
            (6.6, -15.2, 2.2, 1.0),
        ],
        depth=7.0,
    )
    ground.ash(c, [(HEARTH[0], HEARTH[1], 1.8), (5.0, -1.6, 0.7)])
    shells(c, [(-5.8, 13.6, 3.0), (1.8, -0.8, 1.5)])
    sandy(c, [(-5.8, 13.6, 2.5)], 0.35)
    return c.done()


# ------------------------------------------------------------------ Platform hut (La Draga)

DECK = 0.75  # La Draga's platforms stood about 30 cm off the ground
PLAT_HX, PLAT_HY = 3.7, 6.7
HUT_Y0, HUT_Y1 = -PLAT_HY + 0.3, -0.2  # the hut on the back part, the open work space in front
HUT_HX = 3.0
HUT_WALL, HUT_RIDGE = 2.9, 7.6


def pile_plan():
    xs = (-PLAT_HX + 0.3, -1.2, 1.2, PLAT_HX - 0.3)
    ys = [-PLAT_HY + 0.4 + k * (2 * PLAT_HY - 0.8) / 6 for k in range(7)]
    return [(x, y) for x in xs for y in ys]


def platform(b, atlas, seed=0, boards=True, bearers=True):
    """Y-forked oak piles, bearers in the forks, split triangular boards across them."""
    for k, (x, y) in enumerate(pile_plan()):
        b.post((x, y, -0.2), DECK - 0.05, 0.13, 6, atlas.uv("post"), top_radius=0.11, wobble=0.15, seed=seed + k)
        for side in (-1, 1):  # the fork
            b.beam(
                (x, y, DECK - 0.35),
                (x + side * 0.22, y, DECK + 0.05),
                0.06,
                5,
                atlas.uv("post"),
                cap=atlas.uv("log_ends"),
            )
    if bearers:
        for x in (-PLAT_HX + 0.3, -1.2, 1.2, PLAT_HX - 0.3):
            log(b, atlas, (x, -PLAT_HY, DECK - 0.15), (x, PLAT_HY, DECK - 0.15), 0.14, seed=seed + 100 + round(x * 10))
    if boards:
        n = round(2 * PLAT_HY / 0.42)
        for j in range(n):
            y0 = -PLAT_HY + j * 2 * PLAT_HY / n
            y1 = y0 + 2 * PLAT_HY / n - 0.04
            lift = 0.03 * math.sin(j * 1.7 + seed)
            jitter = 0.15 * math.sin(j * 2.3)
            b.prism_xz(
                [
                    (-PLAT_HX - 0.2 + jitter, DECK),
                    (PLAT_HX + 0.2 + jitter, DECK),
                    (PLAT_HX + 0.2 + jitter, DECK + 0.1 + lift),
                    (-PLAT_HX - 0.2 + jitter, DECK + 0.12 + lift),
                ],
                y0,
                y1,
                atlas.uv("split", 0.3, 0.0, 1.0, 1.0),
                atlas.uv("split", 0.0, 0.0, 0.25, 1.0),
            )


def platform_roof():
    hl = (HUT_Y1 - HUT_Y0) / 2
    return GabledRoof(
        ridge_z=HUT_RIDGE - DECK,
        eave_x=HUT_HX + 0.9,
        half_length=hl + 0.7,
        wall_half_length=hl,
        wall_x=HUT_HX,
        pitch_deg=52.0,
        thickness=0.5,
        cells_y=8,
        cells_x=5,
        tiles=1,
        ridge_width=0.55,
        seed=2001,
    )


def build_platform_hut(atlas):
    b = MeshBuilder()
    platform(b, atlas, seed=2010)
    hut = MeshBuilder()
    roof = platform_roof()
    hl = (HUT_Y1 - HUT_Y0) / 2
    gabled_roof(hut, atlas, roof)
    for sx in (-1, 1):
        daub_wall(hut, atlas, sx * HUT_HX, -hl, hl, 0.1, HUT_WALL, sx, tile_length=6.0, seed=2020 + sx)
        daub_wall(hut, atlas, sx * (HUT_HX - 0.25), -hl, hl, 0.1, HUT_WALL, -sx, tile_length=6.0, seed=2030 + sx)
    gable_end(hut, atlas, roof, hl - 0.25, hl, 0.1, HUT_WALL, HUT_HX, region="daub", door=(0.75, 2.5))
    gable_end(hut, atlas, roof, -hl, -hl + 0.25, 0.1, HUT_WALL, HUT_HX, region="daub")
    hut.quad(
        (-0.75, hl - 0.3, 0.12),
        (0.75, hl - 0.3, 0.12),
        (0.75, hl - 0.3, 2.55),
        (-0.75, hl - 0.3, 2.55),
        atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
    )
    for sx in (-1, 1):  # the tilted Y-posts framing the hut
        for y in (-hl, hl):
            hut.post(
                (sx * (HUT_HX + 0.15), y, 0.0),
                HUT_WALL + 0.4,
                0.14,
                7,
                atlas.uv("post"),
                cap=atlas.uv("log_ends"),
                wobble=0.1,
                seed=2040 + round(y),
            )
    hut.translate((0.0, (HUT_Y0 + HUT_Y1) / 2, DECK))
    b.extend(hut)
    # The open work space: baskets, pots, a paddle, a net of lime bast drying on a pole, a hearth on clay.
    z = DECK + 0.12
    for k, (x, y, kind) in enumerate([(-2.4, 1.4, "jar"), (-2.9, 2.4, "bowl"), (2.6, 4.9, "cylinder")]):
        vessel(b, atlas, x, y, kind, z=z, seed=30 + k)
    sub = MeshBuilder()
    coiled_basket(sub, atlas, 2.2, 1.2, radius=0.55, seed=33)
    coiled_basket(sub, atlas, -2.0, 5.2, radius=0.5, fill="shell", seed=34)
    sub.translate((0.0, 0.0, z))
    b.extend(sub)
    hearth_b = MeshBuilder()
    dome(hearth_b, atlas, "earth", 0.6, 3.4, 1.2, 1.2, 0.15, seed=2050, sides=10, stacks=2)  # a hearth on a clay bed
    hearth(hearth_b, atlas, 0.6, 3.4, radius=0.7, seed=2051)
    hearth_b.translate((0.0, 0.0, z))
    b.extend(hearth_b)
    b.beam((-3.3, 5.6, z + 2.4), (3.3, 5.6, z + 2.4), 0.07, 6, atlas.uv("post"), cap=atlas.uv("log_ends"))
    for sx in (-3.3, 3.3):
        b.post((sx, 5.6, z), 2.5, 0.09, 6, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=2060)
    from neolithic_art.lbk_parts import hanging_hide

    hanging_hide(b, atlas, Place(0.0, 5.6), (0.0, 0.0, z + 2.4), width=4.4, drop=1.6, region="cord", seed=2061)
    # A notched log as a ladder down to the ground at the front.
    log(b, atlas, (1.6, PLAT_HY + 1.2, 0.0), (1.6, PLAT_HY - 0.2, DECK + 0.1), 0.18, seed=2062)
    b.prop_point("garrisoned", (-2.8, PLAT_HY - 0.6, DECK + 0.1))
    b.prop_point("smoke", (0.6, 3.4, DECK + 0.6))
    return b


def build_platform_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y) in enumerate(pile_plan()):
        if k % 3 != 1:
            b.post((x, y, -0.2), DECK + 0.2, 0.13, 6, atlas.uv("post"), top_radius=0.11, wobble=0.15, seed=2100 + k)
    for k in range(6):  # forked piles and boards waiting
        log(b, atlas, (PLAT_HX + 1.0, -4.0 + 0.35 * k, 0.15), (PLAT_HX + 1.3, 3.0 + 0.3 * k, 0.15), 0.13, seed=2110 + k)
    for k in range(5):
        b.box(
            (-PLAT_HX - 2.4, -3.0 + 0.0 * k, 0.12 * k),
            (-PLAT_HX - 1.2, 4.0, 0.12 * k + 0.11),
            atlas.uv("split", 0.3, 0.0, 1.0, 1.0),
        )
    reed_bundles(b, atlas, 0.0, -PLAT_HY - 1.0, 2, seed=2120)
    return b


def build_platform_ruin(atlas):
    b = MeshBuilder()
    platform(b, atlas, seed=2010, boards=False, bearers=False)
    ruin(
        b, atlas, [(-HUT_HX, HUT_Y0, HUT_HX, HUT_Y1)], [(x, y) for x, y in pile_plan()[::3]], seed=2130, heap_height=1.6
    )
    for k in range(6):
        y = -PLAT_HY + 0.8 + k * 1.9
        log(
            b,
            atlas,
            (-PLAT_HX, y, DECK * 0.6),
            (PLAT_HX - 0.5 * (k % 2), y + 0.4, DECK * (0.3 + 0.2 * (k % 2))),
            0.16,
            region="charred",
            seed=2140 + k,
        )
    return b


def paint_platform_ground(h, w):
    c = canvas(h, w, 11.0, 17.0, seed=2200, half_x=4.6, half_y=7.6, sharp=2.6, opacity=0.85)
    ground.stain(c, [(0.0, 0.0, 6.0)], "#4E4436", 0.35)  # damp lake marl under the platform
    shells(c, [(0.0, 7.4, 1.8)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "card_house_ground": Ground("card_house_ground", 11.0, 12.0, paint_house_ground),
    "card_pioneer_camp_ground": Ground("card_pioneer_camp_ground", 13.0, 15.0, paint_camp_ground),
    "card_hamlet_ground": Ground("card_hamlet_ground", 31.0, 37.0, paint_hamlet_ground, pixels_per_metre=16.0),
    "card_platform_hut_ground": Ground("card_platform_hut_ground", 11.0, 17.0, paint_platform_ground),
}

SMOKE = [("particle/smoke_light.xml", "smoke")]

ACTORS = []
for name, title, what, size in [
    (
        "hamlet",
        "Hamlet",
        "Hamlet of the Cardial: four oval huts of red daub on stone footings round a hearth, pits, a tall pole.",
        "large",
    ),
    (
        "pioneer_camp",
        "Pioneer camp",
        "Pioneer camp of the Cardial: one oval hut, the dugout that brought its people, a hearth and clay pits.",
        "medium",
    ),
    (
        "house",
        "Oval house",
        "Oval house of the Cardial: red daub on a stone footing under a bleached reed roof, house pits beside it.",
        "small",
    ),
    (
        "platform_hut",
        "Platform hut",
        "Platform hut of the Cardial (La Draga): a gabled hut and a work space on split boards over forked piles.",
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
            props=SMOKE,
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

MESHES = {
    "card_hamlet": build_hamlet,
    "card_fndn_hamlet": build_hamlet_foundation,
    "card_hamlet_rubble": build_hamlet_ruin,
    "card_pioneer_camp": build_camp,
    "card_fndn_pioneer_camp": build_camp_foundation,
    "card_pioneer_camp_rubble": build_camp_ruin,
    "card_house": build_house,
    "card_fndn_house": build_house_foundation,
    "card_house_rubble": build_house_ruin,
    "card_platform_hut": build_platform_hut,
    "card_fndn_platform_hut": build_platform_foundation,
    "card_platform_hut_rubble": build_platform_ruin,
}

STRUCTURE = Structure(
    "card_dwellings", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=card_atlas
)

if __name__ == "__main__":
    main(STRUCTURE)
