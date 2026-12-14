"""Kurgan and Great kurgan of the Yamnaya, with their foundations and ground decals.

    blender -b --factory-startup --python tools/blender/yamn_kurgans.py -- --out mod/art

Archaeology (docs/research/yamnaya.md, section 9; docs/civs/yamnaya.md, section 14): a round mound of
turf and earth over a timber-roofed grave pit, 24 m across and 4 to 5 m high, ringed by a ditch and a
circle of stones; the dead strewn with red ochre. A class 1 mound is 50 m across and more, with smaller
mounds at its foot. The mounds use the Yamnaya atlas (`yamn_atlas`: steppe sod, black earth, limestone).
A destroyed kurgan leaves the mound cut open by a trench down to the grave, its roof timbers burnt (the ruin
is a game convention: kurgans were robbed, not razed).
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
from neolithic_art.lbk_parts import disc, dome, log, stake, stones, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.yamn_parts import steppe_canvas


def stone_ring(b: MeshBuilder, atlas, radius: float, count: int, size: float, seed: int) -> None:
    """A circle of upright, roughly shaped stones (the cromlech) round the foot of a mound."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a = 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / count
        s = size * rng.uniform(0.75, 1.25)
        _blob(
            b,
            (radius * math.cos(a), radius * math.sin(a), s * 0.5),
            s * 0.55,
            s,
            atlas.uv("stones"),
            seed + k,
            squash=rng.uniform(1.2, 1.7),
            sides=6,
            stacks=2,
        )


def mound(b: MeshBuilder, atlas, radius: float, height: float, seed: int) -> None:
    """The mound itself: a broad dome of sods with a lower, wider skirt of slumped black earth."""
    dome(b, atlas, "turf", 0.0, 0.0, radius, radius, height, seed=seed, lump=0.05, sides=28, stacks=8)
    dome(b, atlas, "earth", 0.0, 0.0, radius * 1.08, radius * 1.08, height * 0.3, seed=seed + 1, lump=0.06, sides=28)


# ------------------------------------------------------------------ Kurgan (24 m across)

KURGAN_R, KURGAN_H = 10.0, 8.0


def build_kurgan(atlas):
    b = MeshBuilder()
    mound(b, atlas, KURGAN_R, KURGAN_H, seed=2001)
    stone_ring(b, atlas, KURGAN_R + 1.4, 18, 0.9, seed=2010)
    # Offerings at the foot: a hearth for the funeral feast is a prop point.
    b.prop_point("hearth", (0.0, -KURGAN_R - 3.0, 0.2))
    b.prop_point("garrisoned", (2.6, -KURGAN_R - 2.2, 0.0))  # the actor's garrison flag, beside the hearth
    return b


def build_kurgan_foundation(atlas):
    b = MeshBuilder()
    # The grave pit roofed with logs, the first turves heaped round it, the circle staked out.
    for k in range(5):
        y = -1.6 + 0.8 * k
        log(b, atlas, (-2.2, y, 0.25), (2.2, y, 0.25), 0.18, seed=2030 + k)
    dome(b, atlas, "earth", 0.0, 0.0, KURGAN_R * 0.75, KURGAN_R * 0.75, 1.0, seed=2040, sides=20, stacks=3)
    for k in range(10):
        a = 2 * math.pi * k / 10
        stake(b, atlas, (KURGAN_R + 1.4) * math.cos(a), (KURGAN_R + 1.4) * math.sin(a), 1.6, 0.12, seed=2050 + k)
    stones(b, atlas, KURGAN_R + 3.0, 2.0, 1.4, 8, 0.6, "stones", seed=2070)
    return b


def paint_kurgan_ground(h, w):
    size = 30.0
    c = steppe_canvas(h, w, size, size, seed=2100, half_x=13.5, half_y=13.5, sharp=2.0, opacity=0.8)
    ring = [
        (
            (KURGAN_R + 2.6) * math.cos(a),
            (KURGAN_R + 2.6) * math.sin(a),
            1.3,
            1.3,
        )
        for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)
    ]
    ground.pits(c, ring, depth=7.0)
    ground.stain(c, [(0.0, -KURGAN_R - 3.0, 1.6)], "#9C3E22", strength=0.45)  # ochre by the hearth
    ground.ash(c, [(0.0, -KURGAN_R - 3.0, 0.8)])
    return c.done()


# ------------------------------------------------------------------ Great kurgan (about 46 m across)

GREAT_R, GREAT_H = 19.0, 14.0
SATELLITES = [(-17.0, -14.0, 3.2, 1.4), (16.0, -15.5, 2.8, 1.2), (-19.5, 9.0, 2.6, 1.1)]


def build_great_kurgan(atlas):
    b = MeshBuilder()
    mound(b, atlas, GREAT_R, GREAT_H, seed=2201)
    stone_ring(b, atlas, GREAT_R + 1.8, 34, 1.2, seed=2210)
    for k, (x, y, r, hh) in enumerate(SATELLITES):
        dome(b, atlas, "earth", x, y, r, r, hh, seed=2250 + k, lump=0.06, sides=14, stacks=4)
    b.prop_point("hearth", (0.0, -GREAT_R - 4.0, 0.2))
    b.prop_point("garrisoned", (3.0, -GREAT_R - 3.0, 0.0))
    return b


def build_great_kurgan_foundation(atlas):
    b = MeshBuilder()
    for k in range(7):
        y = -2.4 + 0.8 * k
        log(b, atlas, (-3.0, y, 0.3), (3.0, y, 0.3), 0.2, seed=2300 + k)
    dome(b, atlas, "earth", 0.0, 0.0, GREAT_R * 0.7, GREAT_R * 0.7, 1.8, seed=2310, sides=24, stacks=3)
    for k in range(16):
        a = 2 * math.pi * k / 16
        stake(b, atlas, (GREAT_R + 1.8) * math.cos(a), (GREAT_R + 1.8) * math.sin(a), 1.8, 0.14, seed=2320 + k)
    woodstack(b, atlas, Place(GREAT_R + 4.0, 0.0, math.pi / 2), length=4.0, rows=4, radius=0.3, seed=2340)
    stones(b, atlas, -GREAT_R - 4.0, 3.0, 2.0, 12, 0.8, "stones", seed=2350)
    return b


def paint_great_ground(h, w):
    size = 54.0
    c = steppe_canvas(h, w, size, size, seed=2400, half_x=24.5, half_y=24.5, sharp=2.0, opacity=0.8)
    ring = [
        ((GREAT_R + 3.4) * math.cos(a), (GREAT_R + 3.4) * math.sin(a), 1.8, 1.8)
        for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)
    ]
    ground.pits(c, ring, depth=8.0)
    ground.stain(c, [(0.0, -GREAT_R - 4.0, 2.2)], "#9C3E22", strength=0.45)
    ground.ash(c, [(0.0, -GREAT_R - 4.0, 1.0)])
    return c.done()


# ------------------------------------------------------------------ ruins: the mound cut open


def opened_mound(b, atlas, radius, height, seed):
    """The mound lowered and cut by a trench from the front to its centre, spoil heaped either side, the grave's
    roof timbers burnt in the open pit."""
    dome(
        b,
        atlas,
        "turf",
        0.0,
        -radius * 0.25,
        radius * 0.95,
        radius * 0.75,
        height * 0.7,
        seed=seed,
        lump=0.08,
        sides=24,
        stacks=6,
    )
    for sx in (-1, 1):
        dome(
            b,
            atlas,
            "earth",
            sx * radius * 0.42,
            radius * 0.62,
            radius * 0.24,
            radius * 0.36,
            height * 0.28,
            seed=seed + 1 + sx,
            lump=0.15,
            sides=14,
            stacks=4,
        )
    # The trench: a dark cut from the front of the mound to the grave at its centre.
    for k in range(5):
        y = radius * (0.42 - 0.08 * k)
        surface = height * 0.7 * math.sqrt(max(0.0, 1 - ((y + radius * 0.25) / (radius * 0.75)) ** 2))
        disc(b, atlas, "dark", 0.0, y, radius * 0.12, surface + 0.12, 10)
    disc(b, atlas, "dark", 0.0, radius * 0.0, radius * 0.2, height * 0.67, 12)
    rng = np.random.RandomState(seed)
    for k in range(6):
        y = rng.uniform(-0.15, 0.15) * radius
        log(
            b,
            atlas,
            (-radius * 0.2, y, height * 0.68),
            (radius * 0.2, y + rng.uniform(-1, 1), height * 0.7),
            0.22,
            region="charred",
            seed=seed + 10 + k,
        )
    b.prop_point("smoke", (0.0, 0.0, height * 0.75))
    b.prop_point("embers", (0.5, 0.0, height * 0.7))


def build_kurgan_ruin(atlas):
    b = MeshBuilder()
    opened_mound(b, atlas, KURGAN_R, KURGAN_H, seed=2500)
    stone_ring(b, atlas, KURGAN_R + 1.4, 12, 0.8, seed=2010)
    return b


def build_great_kurgan_ruin(atlas):
    b = MeshBuilder()
    opened_mound(b, atlas, GREAT_R, GREAT_H, seed=2510)
    stone_ring(b, atlas, GREAT_R + 1.8, 24, 1.1, seed=2210)
    for k, (x, y, r, hh) in enumerate(SATELLITES):
        dome(b, atlas, "turf", x, y, r, r, hh, seed=2250 + k, lump=0.06, sides=14, stacks=4)
    return b


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "yamn_kurgan_ground": Ground("yamn_kurgan_ground", 30.0, 30.0, paint_kurgan_ground, pixels_per_metre=16.0),
    "yamn_great_kurgan_ground": Ground(
        "yamn_great_kurgan_ground", 54.0, 54.0, paint_great_ground, pixels_per_metre=12.0
    ),
}

FIRE = [("particle/smoke_light.xml", "hearth")]

ACTORS = [
    Actor(
        "yamn/kurgan",
        "yamn_kurgan",
        ground=GROUNDS["yamn_kurgan_ground"],
        props=FIRE,
        destruction="medium",
        comment="Kurgan of the Yamnaya: a mound of sods 24 m across ringed by stones and a ditch.",
    ),
    Actor(
        "yamn/fndn_kurgan",
        "yamn_fndn_kurgan",
        kind="foundation",
        ground=GROUNDS["yamn_kurgan_ground"],
        comment="Foundation of the Kurgan: the log-roofed grave pit, the first turves, the circle staked out.",
    ),
    Actor("yamn/kurgan_rubble", "yamn_kurgan_rubble", kind="rubble", comment="Ruin of the Kurgan: the mound cut open."),
    Actor(
        "yamn/great_kurgan",
        "yamn_great_kurgan",
        ground=GROUNDS["yamn_great_kurgan_ground"],
        props=FIRE,
        destruction="large",
        comment="Great kurgan of the Yamnaya: a class 1 mound with a stone circle, a ditch and smaller mounds.",
    ),
    Actor(
        "yamn/fndn_great_kurgan",
        "yamn_fndn_great_kurgan",
        kind="foundation",
        ground=GROUNDS["yamn_great_kurgan_ground"],
        comment="Foundation of the Great kurgan.",
    ),
    Actor(
        "yamn/great_kurgan_rubble",
        "yamn_great_kurgan_rubble",
        kind="rubble",
        comment="Ruin of the Great kurgan: the mound cut open.",
    ),
]

MESHES = {
    "yamn_kurgan": build_kurgan,
    "yamn_fndn_kurgan": build_kurgan_foundation,
    "yamn_kurgan_rubble": build_kurgan_ruin,
    "yamn_great_kurgan": build_great_kurgan,
    "yamn_fndn_great_kurgan": build_great_kurgan_foundation,
    "yamn_great_kurgan_rubble": build_great_kurgan_ruin,
}

STRUCTURE = Structure("yamn_kurgans", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=yamn_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
