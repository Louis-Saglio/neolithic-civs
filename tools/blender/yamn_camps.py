"""The centres of the Yamnaya: the Valley camp (civic centre) and the Wagon camp, each with its foundation, its
burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/yamn_camps.py -- --out mod/art

Archaeology (docs/research/yamnaya.md; design docs/civs/yamnaya.md, sections 4 and 14):

- Valley camp: Mikhailovka II and Repin, small river-valley settlements of 3 to 5 dwellings at a time, pit-houses
  then houses on the ground, no larger public building (section 3); fauna of cattle, sheep and horse (section 5),
  flint (section 6). The design asks for "a ring of four mat tents and two pit-houses round a hearth, about 32 m
  across", a woodpile, a heap of flint, a drying rack, an unyoked wagon and an ochre-red painted mat hung as a
  screen. The tall pole with ox skulls and a painted hide that marks the camp from afar is a hypothesis.
- Wagon camp: the summer camp on the plateau pastures (sections 3 and 5: herders "spent much of their lives in
  wagons", Anthony): wagons with mat tilts in a ring, tents between them, a hearth (design section 14). The ring
  is a hypothesis.

Footprints (templates): Valley camp a circle of 16 m radius, obstruction 26 x 26 m (vanilla civic centre 30 x 30);
Wagon camp a circle of 20 m radius, obstruction 30 x 30 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import lbk_ground as ground
from neolithic_art import yamn_atlas
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import hearth, ruin, site, stake, wattle_fence
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.yamn_parts import (
    egg_pot,
    heap,
    hide_bundle,
    hide_rack,
    log_pile,
    mat_screen,
    mat_tent,
    pit_house,
    ruts,
    standard_pole,
    steppe_canvas,
    wagon,
)


def towards(x: float, y: float, tx: float = 0.0, ty: float = 0.0) -> float:
    """The door angle (from +Y, as `mat_tent` takes it) of a tent at (x, y) facing (tx, ty)."""
    return math.atan2(tx - x, ty - y)


def facing(x: float, y: float, tx: float = 0.0, ty: float = 0.0) -> float:
    """The rotation of a piece authored with its front at +Y so that its front faces (tx, ty)."""
    return -math.atan2(tx - x, ty - y)


# ------------------------------------------------------------------ Valley camp

VC_TENTS = [  # x, y, radius, height
    (0.0, -10.4, 5.4, 9.2),  # the largest tent, behind the hearth
    (-11.8, 3.0, 3.7, 6.2),
    (12.0, 3.4, 3.7, 6.2),
    (-7.2, 11.0, 3.4, 5.8),
]
VC_PITS = [(-10.8, -6.6), (10.8, -6.4)]  # small pit-houses, their doors towards the hearth
VC_HEARTH = (0.0, 1.0)
VC_WAGON = (8.2, 11.2, -2.4)


def build_valley_camp(atlas):
    b = MeshBuilder()
    for k, (x, y, r, h) in enumerate(VC_TENTS):
        mat_tent(b, atlas, Place(x, y), radius=r, height=h, seed=1001 + 10 * k, door=towards(x, y, *VC_HEARTH))
    for k, (x, y) in enumerate(VC_PITS):
        pit_house(
            b,
            atlas,
            Place(x, y, facing(x, y, *VC_HEARTH)),
            hx=2.9,
            hy=3.6,
            bank_w=1.7,
            bank_h=1.1,
            ridge=6.4,
            seed=1050 + 20 * k,
        )
    hx, hy = VC_HEARTH
    hearth(b, atlas, hx, hy, radius=1.5, seed=1090)
    for k, (px, py) in enumerate([(hx - 2.4, hy - 0.6), (hx + 2.2, hy + 1.0), (hx + 1.6, hy - 2.0)]):
        egg_pot(b, atlas, px, py, scale=0.9 + 0.1 * (k % 2))
    mat_screen(b, atlas, Place(0.0, -5.4, 0.0), width=6.0, height=3.4, painted=True, seed=1100)
    standard_pole(b, atlas, 3.6, 7.4, 14.0, seed=1110, skulls=2, facing=0.3)
    wagon(b, atlas, Place(*VC_WAGON), load="ox", pole="down")
    log_pile(b, atlas, Place(-4.6, 5.8), length=3.6, count=10, seed=1120)
    heap(b, atlas, 5.4, -2.4, 1.3, 1.1, "flint", 14, 0.32, seed=1130)
    hide_rack(b, atlas, Place(-6.0, -1.0, 1.2), seed=1140)
    # A short pen fence beside the wagon, where the oxen stand at night.
    wattle_fence(b, atlas, [(12.4, 9.0), (14.6, 12.0), (13.4, 14.6)], height=1.9, seed=1150)
    for k, (bx, by) in enumerate([(-3.0, -8.0), (4.0, -8.4)]):
        hide_bundle(b, atlas, (bx, by, 0.42), (0.55, 0.8, 0.42), seed=1160 + k)
    b.prop_point("hearth", (hx, hy, 0.3))
    b.prop_point("garrisoned", (2.0, 13.4, 0.0))
    return b


def build_valley_camp_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y, r, _h) in enumerate(VC_TENTS):
        for j in range(8):
            a = 2 * math.pi * j / 8
            stake(b, atlas, x + r * math.sin(a), y + r * math.cos(a), 0.9, 0.09, seed=1200 + 10 * k + j)
    for k, (x, y) in enumerate(VC_PITS):
        site(b, atlas, (x - 2.9, y - 3.6, x + 2.9, y + 3.6), [(x, y - 3.0), (x, y + 3.0)], seed=1250 + k, height=5.0)
    hearth(b, atlas, *VC_HEARTH, radius=1.5, seed=1090)
    wagon(b, atlas, Place(*VC_WAGON), load="ox", pole="down")
    log_pile(b, atlas, Place(-4.6, 5.8), length=3.6, count=10, seed=1120)
    stake(b, atlas, 3.6, 7.4, 3.0, 0.24, seed=1270)
    return b


def build_valley_camp_ruin(atlas):
    b = MeshBuilder()
    rects, posts = [], []
    for x, y, r, _h in VC_TENTS:
        rects.append((x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8))
        posts += [
            (x + r * 0.9 * math.sin(a), y + r * 0.9 * math.cos(a)) for a in [2 * math.pi * k / 6 for k in range(6)]
        ]
    for x, y in VC_PITS:
        rects.append((x - 2.6, y - 3.2, x + 2.6, y + 3.2))
        posts += [(x, y - 3.0), (x, y + 3.0)]
    posts.append((3.6, 7.4))
    ruin(b, atlas, rects, posts, seed=1300, heap_height=0.9)
    hearth(b, atlas, *VC_HEARTH, radius=1.5, seed=1090)
    return b


def paint_valley_camp_ground(h, w):
    c = steppe_canvas(h, w, 36.0, 36.0, seed=1400, half_x=15.6, half_y=15.6, sharp=2.0, opacity=0.88)
    ground.ash(c, [(VC_HEARTH[0], VC_HEARTH[1], 2.2)])
    ground.debris(c, [(5.4, -2.4, 2.6)], colour="#2E2A27", density=0.86)  # flint chips, dark
    ground.stain(c, [(0.0, -5.4, 2.0)], "#8E3A22", strength=0.35)  # ochre under the painted screen
    ruts(c, [(VC_WAGON[0] + 1.5, VC_WAGON[1] + 4.0), (VC_WAGON[0] - 0.6, VC_WAGON[1] - 2.0)], gauge=3.6)
    return c.done()


# ------------------------------------------------------------------ Wagon camp

WC_RING = 12.0
# Five wagons on a ring, each along the ring with its pole towards the next (a laager: a hypothesis), the gap at
# the front (+Y) as the way in; three tents, two in the gaps behind, one inside.
WC_WAGONS = [
    (WC_RING * math.sin(t), WC_RING * math.cos(t), -t - math.pi / 2)
    for t in (math.radians(a) for a in (58.0, 122.0, 180.0, 238.0, 302.0))
]
WC_TENTS = [(15.6 * math.sin(t), 15.6 * math.cos(t), 3.4, 5.8) for t in (math.radians(a) for a in (150.0, 210.0))] + [
    (-4.2, -4.0, 4.0, 7.0)
]
WC_HEARTH = (0.0, 0.5)


def build_wagon_camp(atlas):
    b = MeshBuilder()
    for k, (x, y, a) in enumerate(WC_WAGONS):
        wagon(b, atlas, Place(x, y, a), load="ox" if k == 2 else "tilt", pole="down")
    for k, (x, y, r, h) in enumerate(WC_TENTS):
        mat_tent(b, atlas, Place(x, y), radius=r, height=h, seed=2001 + 10 * k, door=towards(x, y, *WC_HEARTH))
    hx, hy = WC_HEARTH
    hearth(b, atlas, hx, hy, radius=1.4, seed=2050)
    for px, py in [(hx - 2.2, hy + 0.6), (hx + 2.1, hy - 0.8)]:
        egg_pot(b, atlas, px, py, scale=0.9)
    standard_pole(b, atlas, 3.2, 6.4, 13.5, seed=2060, skulls=1, facing=-0.3)
    mat_screen(b, atlas, Place(4.6, -4.6, 0.6), width=5.0, height=3.2, painted=True, seed=2070)
    hide_rack(b, atlas, Place(-4.4, 5.0, -0.4), seed=2080)
    heap(b, atlas, 0.0, -15.6, 1.8, 1.5, "hay", 6, 0.5, seed=2090)  # fodder for the oxen, behind the ring
    for k, (bx, by) in enumerate([(1.6, -6.4), (6.6, 1.4), (-6.8, 1.0)]):
        hide_bundle(b, atlas, (bx, by, 0.42), (0.55, 0.8, 0.42), seed=2100 + k)
    b.prop_point("hearth", (hx, hy, 0.3))
    b.prop_point("garrisoned", (2.0, 14.0, 0.0))
    return b


def build_wagon_camp_foundation(atlas):
    b = MeshBuilder()
    wagon(b, atlas, Place(*WC_WAGONS[0]), load="ox", pole="down")
    wagon(b, atlas, Place(*WC_WAGONS[2]), load="ox", pole="down")
    for k, (x, y, r, _h) in enumerate(WC_TENTS):
        for j in range(8):
            a = 2 * math.pi * j / 8
            stake(b, atlas, x + r * math.sin(a), y + r * math.cos(a), 0.9, 0.09, seed=2200 + 10 * k + j)
    hearth(b, atlas, *WC_HEARTH, radius=1.4, seed=2050)
    return b


def build_wagon_camp_ruin(atlas):
    b = MeshBuilder()
    rects, posts = [], []
    for x, y, a in WC_WAGONS:
        dx, dy = math.sin(-a), math.cos(-a)
        rects.append((x - 1.6, y - 1.6, x + 1.6, y + 1.6))
        posts += [(x + dx * 2.2, y + dy * 2.2), (x - dx * 2.2, y - dy * 2.2)]
    for x, y, r, _h in WC_TENTS:
        rects.append((x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8))
        posts += [
            (x + r * 0.9 * math.sin(t), y + r * 0.9 * math.cos(t)) for t in [2 * math.pi * k / 5 for k in range(5)]
        ]
    ruin(b, atlas, rects, posts, seed=2300, heap_height=1.0)
    hearth(b, atlas, *WC_HEARTH, radius=1.4, seed=2050)
    return b


def paint_wagon_camp_ground(h, w):
    c = steppe_canvas(h, w, 42.0, 42.0, seed=2400, half_x=18.4, half_y=18.4, sharp=1.8, opacity=0.82)
    ground.ash(c, [(WC_HEARTH[0], WC_HEARTH[1], 2.0)])
    ruts(c, [(-2.0, 16.0), (-0.6, 10.0), (0.0, 5.0)], gauge=3.6)
    ground.stain(c, [(0.0, -15.6, 2.6)], "#7E7444", strength=0.4)  # trampled hay
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "yamn_valley_camp_ground": Ground(
        "yamn_valley_camp_ground", 36.0, 36.0, paint_valley_camp_ground, pixels_per_metre=14.0
    ),
    "yamn_wagon_camp_ground": Ground(
        "yamn_wagon_camp_ground", 42.0, 42.0, paint_wagon_camp_ground, pixels_per_metre=12.0
    ),
}

FIRE = [("particle/smoke_light.xml", "hearth")]

ACTORS = []
for name, title, ground_name, what in [
    (
        "valley_camp",
        "Valley camp",
        "yamn_valley_camp_ground",
        "mat tents and pit-houses round a hearth, a wagon, a pole",
    ),
    (
        "wagon_camp",
        "Wagon camp",
        "yamn_wagon_camp_ground",
        "wagons with mat tilts in a ring, tents between them, a hearth",
    ),
]:
    ACTORS += [
        Actor(
            f"yamn/{name}",
            f"yamn_{name}",
            ground=GROUNDS[ground_name],
            props=FIRE,
            destruction="large",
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
    "yamn_valley_camp": build_valley_camp,
    "yamn_fndn_valley_camp": build_valley_camp_foundation,
    "yamn_valley_camp_rubble": build_valley_camp_ruin,
    "yamn_wagon_camp": build_wagon_camp,
    "yamn_fndn_wagon_camp": build_wagon_camp_foundation,
    "yamn_wagon_camp_rubble": build_wagon_camp_ruin,
}

STRUCTURE = Structure("yamn_camps", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=yamn_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
