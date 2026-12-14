"""The dwellings of the Yamnaya: the Mat tent and the Pit-house, each with its foundation, its burnt ruin and its
ground decal.

    blender -b --factory-startup --python tools/blender/yamn_dwellings.py -- --out mod/art

Archaeology (docs/research/yamnaya.md; design docs/civs/yamnaya.md, sections 4 and 14): no tent has been
excavated; people "lived in portable houses, making them warmer with the help of braided mats made of reed mace,
reed and wormwood" (section 3, Shishlina), and reed mats painted in red, white and black stripes lined graves and
covered wagons (sections 6 and 9). The round tent of bent poles under mats and hides is a hypothesis (design H2).
Mikhailovka II had pit-houses, later houses on the ground (section 3); their plans are not known to the dossier:
the sunken floor behind a bank of turf, the reed roof coming down to the bank and the sods on its lower courses
are a reconstruction.

Footprints (templates): Mat tent a circle of 5 m radius, obstruction 7 x 7 m; Pit-house 12 x 14 m, obstruction
10 x 12 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import lbk_ground as ground
from neolithic_art import yamn_atlas
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import dome, log, ruin, stake
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.yamn_parts import bank_ring, egg_pot, hide_bundle, mat_tent, pit_house, steppe_canvas


# ------------------------------------------------------------------ Mat tent (8.4 m across, 6.4 m high)

TENT_R, TENT_H = 4.2, 6.4


def build_tent(atlas):
    b = MeshBuilder()
    mat_tent(b, atlas, Place(0.0, 0.0, 0.0), radius=TENT_R, height=TENT_H, seed=801)
    egg_pot(b, atlas, 2.6, TENT_R + 0.9, scale=0.9)
    hide_bundle(b, atlas, (-2.4, TENT_R + 1.0, 0.45), (0.5, 0.75, 0.4), seed=802)
    b.prop_point("garrisoned", (3.2, TENT_R - 0.4, 0.0))
    return b


def build_tent_foundation(atlas):
    b = MeshBuilder()
    for k in range(10):  # the ring of pegs and the first poles bent in
        a = 2 * math.pi * k / 10
        stake(b, atlas, TENT_R * math.sin(a), TENT_R * math.cos(a), 0.9, 0.09, seed=810 + k)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        log(
            b,
            atlas,
            (TENT_R * math.sin(a), TENT_R * math.cos(a), 0.0),
            (0.0, 0.0, TENT_H * 0.95),
            0.09,
            seed=820 + k,
        )
    for k in range(4):  # rolled mats and poles ready
        y = -1.0 + 0.9 * k
        b.beam(
            (TENT_R + 0.8, y, 0.4),
            (TENT_R + 4.0, y + 0.3, 0.4),
            0.38,
            10,
            atlas.uv("mat_plain", 0, 0.3, 1, 0.6),
            cap=atlas.uv("mat", 0, 0, 0.2, 0.1),
        )
    for k in range(5):
        log(b, atlas, (-TENT_R - 0.6, -2.0 + 0.25 * k, 0.12), (-TENT_R - 0.9, 3.5 + 0.2 * k, 0.12), 0.08, seed=830 + k)
    return b


def build_tent_ruin(atlas):
    b = MeshBuilder()
    posts = [(TENT_R * 0.9 * math.sin(a), TENT_R * 0.9 * math.cos(a)) for a in [2 * math.pi * k / 7 for k in range(7)]]
    ruin(b, atlas, [(-TENT_R * 0.8, -TENT_R * 0.8, TENT_R * 0.8, TENT_R * 0.8)], posts, seed=840, heap_height=0.7)
    egg_pot(b, atlas, 2.4, TENT_R + 0.6, scale=0.8)
    return b


def paint_tent_ground(h, w):
    c = steppe_canvas(h, w, 12.0, 12.0, seed=850, half_x=5.4, half_y=5.4, sharp=2.0, opacity=0.85)
    ground.ash(c, [(0.0, 0.0, 0.9)])
    return c.done()


# ------------------------------------------------------------------ Pit-house (10 x 12 m bank, ridge 7.6 m)

PIT_HX, PIT_HY = 4.3, 5.2  # inner half-sizes of the bank (the sunken floor)
BANK_W, BANK_H = 2.2, 1.35
RIDGE = 7.6


def build_pit_house(atlas):
    b = MeshBuilder()
    pit_house(b, atlas, Place(), PIT_HX, PIT_HY, BANK_W, BANK_H, RIDGE)
    egg_pot(b, atlas, 2.6, PIT_HY + 2.6, scale=0.85)
    hide_bundle(b, atlas, (-2.7, PIT_HY + 2.4, 0.45), (0.5, 0.8, 0.4), seed=871)
    b.prop_point("garrisoned", (3.6, PIT_HY + 2.2, 0.0))
    return b


def build_pit_house_foundation(atlas):
    b = MeshBuilder()
    # The pit dug, its spoil thrown up as the first bank, the ridge posts standing.
    bank_ring(
        b,
        atlas,
        0.0,
        0.0,
        PIT_HX + BANK_W / 2,
        PIT_HY + BANK_W / 2,
        BANK_W,
        BANK_H * 0.6,
        region="earth",
        gap=0.45,
        seed=880,
    )
    for y in (-PIT_HY + 0.5, PIT_HY - 0.5):
        b.post((0.0, y, 0.0), RIDGE - 0.4, 0.22, 8, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=881)
    b.beam((0.0, -PIT_HY, RIDGE - 0.5), (0.0, PIT_HY, RIDGE - 0.5), 0.18, 7, atlas.uv("post"), cap=atlas.uv("log_ends"))
    for k in range(6):
        log(
            b,
            atlas,
            (PIT_HX + 2.6, -3.0 + 0.4 * k, 0.15 + 0.3 * (k % 2)),
            (PIT_HX + 2.8, 4.0 + 0.3 * k, 0.15 + 0.3 * (k % 2)),
            0.14,
            seed=884 + k,
        )
    for k in range(3):
        b.beam(
            (-PIT_HX - 2.4, -2 + 1.2 * k, 0.45),
            (-PIT_HX - 2.6, 1.5 + 1.2 * k, 0.45),
            0.42,
            10,
            atlas.uv("hay"),
            cap=atlas.uv("hay"),
        )
    return b


def build_pit_house_ruin(atlas):
    b = MeshBuilder()
    bank_ring(b, atlas, 0.0, 0.0, PIT_HX + BANK_W / 2, PIT_HY + BANK_W / 2, BANK_W, BANK_H * 0.85, gap=0.45, seed=890)
    posts = [
        (0.0, -PIT_HY + 0.5),
        (0.0, PIT_HY - 0.5),
        (-PIT_HX + 0.4, 0.0),
        (PIT_HX - 0.4, 0.0),
        (1.4, PIT_HY + 0.2),
        (-1.4, PIT_HY + 0.2),
    ]
    ruin(b, atlas, [(-PIT_HX + 0.3, -PIT_HY + 0.3, PIT_HX - 0.3, PIT_HY - 0.3)], posts, seed=891, heap_height=1.0)
    dome(b, atlas, "turf", 2.0, -1.5, 1.6, 1.2, 0.5, seed=892)
    return b


def paint_pit_house_ground(h, w):
    c = steppe_canvas(h, w, 16.0, 18.0, seed=900, half_x=6.6, half_y=7.8, sharp=2.4, opacity=0.85)
    ground.pits(c, [(0.0, 0.0, PIT_HX * 0.95, PIT_HY * 0.95)], depth=6.0)
    ground.ash(c, [(0.0, -1.0, 0.8)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "yamn_mat_tent_ground": Ground("yamn_mat_tent_ground", 12.0, 12.0, paint_tent_ground, pixels_per_metre=24.0),
    "yamn_pit_house_ground": Ground("yamn_pit_house_ground", 16.0, 18.0, paint_pit_house_ground, pixels_per_metre=24.0),
}

ACTORS = []
for name, title, ground_name, what, size in [
    (
        "mat_tent",
        "Mat tent",
        "yamn_mat_tent_ground",
        "Mat tent of the Yamnaya: a round tent of bent poles under painted reed mats and hides.",
        "small",
    ),
    (
        "pit_house",
        "Pit-house",
        "yamn_pit_house_ground",
        "Pit-house of the Yamnaya: a sunken floor behind a turf bank under a reed roof weighed with sods.",
        "medium",
    ),
]:
    ACTORS += [
        Actor(f"yamn/{name}", f"yamn_{name}", ground=GROUNDS[ground_name], destruction=size, comment=what),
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
    "yamn_mat_tent": build_tent,
    "yamn_fndn_mat_tent": build_tent_foundation,
    "yamn_mat_tent_rubble": build_tent_ruin,
    "yamn_pit_house": build_pit_house,
    "yamn_fndn_pit_house": build_pit_house_foundation,
    "yamn_pit_house_rubble": build_pit_house_ruin,
}

STRUCTURE = Structure(
    "yamn_dwellings", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=yamn_atlas
)

if __name__ == "__main__":
    main(STRUCTURE)
