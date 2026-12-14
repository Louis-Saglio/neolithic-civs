"""The stone works of the Yamnaya: the Carved stela and the Walled central place, each with its foundation, its
ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/yamn_monuments.py -- --out mod/art

Archaeology (docs/research/yamnaya.md; design docs/civs/yamnaya.md, sections 4 and 14):

- Carved stela: anthropomorphic stone slabs from 0.77 m to over 2.4 m, set up before the mounds that reused them
  as grave covers; the Kernosovka type has a face, hair falling down the back, a necklace, a belt, weapons (a bow,
  a mace, axes) in relief (section 9). Their attribution to the Yamnaya alone is not secure (design H10). Ochre
  was smeared on stelae of the ditched enclosures (section 9). Here a slab of 5 m (2.4 m at the scale of
  buildings) carved with the face, necklace, arms, belt, an axe and a mace, ochre in the grooves, set in a low
  cairn with an offering pot.
- Walled central place: Mikhailovka III, a hill shelf above the Dnieper enclosed by stone walls preserved to 2.5 m
  high and 45 m long, buildings with stone foundations inside (section 3). The wall here is 4.2 m high (1.7 times
  2.5 m) on an earth platform, with a gate at the front; two houses on dry-stone footings under reed roofs, a hearth
  and a tall pole inside. House plans and roofs are a reconstruction.

Footprints (templates): Carved stela a circle of 2.5 m radius, obstruction 3 x 3 m; Walled central place 30 x 30 m,
obstruction 25 x 25 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art import yamn_atlas
from neolithic_art.camps import Place, _blob
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import hearth, log, ruin, stake
from neolithic_art.parts import GabledRoof, gable_end, gabled_roof
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.yamn_parts import (
    drystone_wall,
    egg_pot,
    heap,
    hide_bundle,
    ox_skull,
    standard_pole,
    steppe_canvas,
)


# ------------------------------------------------------------------ Carved stela (5 m high)

STELA_W, STELA_T = 2.0, 0.55
BODY_TOP, HEAD_TOP = 4.0, 5.6


def stela(b, atlas, place: Place, lean: float = 0.0):
    """The carved slab: a body tapering up to the shoulders, a rounded head; the front (+Y) carries the
    figure (atlas region `stela`), the back and sides plain limestone."""
    sub = MeshBuilder()
    hw = STELA_W / 2
    body = [(-hw, 0.0), (hw, 0.0), (hw * 0.88, BODY_TOP), (-hw * 0.88, BODY_TOP)]
    head = [(-0.66, BODY_TOP), (0.66, BODY_TOP), (0.7, 4.8), (0.5, 5.35), (0.0, HEAD_TOP), (-0.5, 5.35), (-0.7, 4.8)]
    v_neck = BODY_TOP / HEAD_TOP
    side = atlas.uv("limestone")
    for outline, (u0, v0, u1, v1) in (
        (body, atlas.uv("stela", 0.0, 0.0, 1.0, v_neck)),
        (head, atlas.uv("stela", (hw - 0.7) / STELA_W, v_neck, (hw + 0.7) / STELA_W, 1.0)),
    ):
        part = MeshBuilder()
        part.prism_xz(outline, -STELA_T / 2, STELA_T / 2, (u0, v0, u1, v1), side)
        sub.extend(part)
    # The prism's faces are in (x, z) extruded along Y: front at +Y. Lean it a little and place it.
    if lean:
        c, s = math.cos(lean), math.sin(lean)
        for face in sub._faces:
            face.points = [np.array([p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]) for p in face.points]
            n = face.normal
            face.normal = np.array([n[0], n[1] * c - n[2] * s, n[1] * s + n[2] * c])
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


def build_stela(atlas):
    b = MeshBuilder()
    stela(b, atlas, Place(0.0, 0.0, 0.0), lean=0.03)
    rng = np.random.RandomState(6001)
    for k in range(14):  # the cairn wedging its foot
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        r = rng.uniform(1.0, 1.5)
        _blob(
            b,
            (r * math.cos(a) * 1.1, r * math.sin(a) * 0.8, 0.0),
            rng.uniform(0.35, 0.55),
            rng.uniform(0.3, 0.5),
            atlas.uv("stones"),
            6010 + k,
        )
    egg_pot(b, atlas, 0.9, 1.6, scale=0.6)
    _blob(b, (-0.8, 1.5, 0.0), 0.25, 0.18, atlas.uv("ochre"), 6030)
    _blob(b, (-0.4, 1.8, 0.0), 0.18, 0.12, atlas.uv("ochre"), 6031)
    b.prop_point("garrisoned", (1.4, 1.4, 0.0))
    return b


def build_stela_foundation(atlas):
    b = MeshBuilder()
    # The slab brought on rollers, lying beside the pit dug for its foot.
    sub = MeshBuilder()
    stela(sub, atlas, Place(0.0, 0.0, 0.0))
    for face in sub._faces:  # lay it down on its back along -Y... then lift it onto the rollers
        face.points = [np.array([p[0], -p[2] + 0.4, p[1] + STELA_T / 2 + 0.25]) for p in face.points]
        face.normal = np.array([face.normal[0], -face.normal[2], face.normal[1]])
    sub.translate((0.0, 1.2, 0.0))
    b.extend(sub)
    for k, y in enumerate((-1.0, 0.6, 2.2)):
        log(b, atlas, (-1.3, y, 0.22), (1.3, y, 0.22), 0.22, seed=6040 + k)
    heap(b, atlas, 1.6, 1.6, 0.8, 0.6, "earth", 4, 0.3, seed=6050)
    return b


def build_stela_ruin(atlas):
    b = MeshBuilder()
    # Toppled and broken: the body lying on its face, the head beside it, the cairn scattered.
    sub = MeshBuilder()
    stela(sub, atlas, Place(0.0, 0.0, 0.0))
    for face in sub._faces:
        face.points = [np.array([p[0] * 0.98, p[2] * 0.95 - 2.2, STELA_T / 2 - p[1] + 0.05]) for p in face.points]
        face.normal = np.array([face.normal[0], face.normal[2], -face.normal[1]])
    sub.rotate_z(0.4)
    b.extend(sub)
    rng = np.random.RandomState(6060)
    for k in range(9):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.8, 2.0)
        _blob(
            b,
            (r * math.cos(a), r * math.sin(a), 0.0),
            rng.uniform(0.3, 0.5),
            rng.uniform(0.25, 0.4),
            atlas.uv("stones"),
            6070 + k,
        )
    return b


def paint_stela_ground(h, w):
    c = steppe_canvas(h, w, 7.0, 7.0, seed=6100, half_x=2.8, half_y=2.8, sharp=2.0, opacity=0.85)
    ground.stain(c, [(0.0, 0.6, 1.4), (-0.6, 1.6, 0.6)], "#8E3A22", strength=0.55)  # ochre
    return c.done()


# ------------------------------------------------------------------ Walled central place (30 x 30 m)

PLAT_R, PLAT_H = 14.2, 1.6
WALL_RX, WALL_RY, WALL_H, WALL_T = 11.4, 11.0, 4.2, 1.7
GATE = math.radians(17.0)  # half the angle of the gate gap at the front (+Y)
HALL = (-2.6, -4.4, 4.0, 5.2, 0.12)  # x, y, half-width, half-length, rotation
HOUSE = (6.2, 1.6, 2.7, 3.4, -1.35)


def platform(b, atlas, rx, ry, h, seed=0):
    """The hill shelf: a flat top of trodden earth and a turf slope round it."""

    def surf(s, t):
        a = 2 * math.pi * s
        r = t
        lump = 1 + 0.04 * float(smooth_noise(math.cos(a) * 2, math.sin(a) * 2, seed=seed))
        z = h if r < 0.78 else h * max(0.0, math.cos((r - 0.78) / 0.22 * math.pi / 2)) ** 1.3
        return rx * r * lump * math.sin(a), ry * r * lump * math.cos(a), z

    b.grid(
        surf,
        32,
        8,
        lambda i, j: atlas.uv("earth" if j < 6 else "turf", (i % 4) / 4, (j % 2) / 2, (i % 4 + 1) / 4, (j % 2 + 1) / 2),
        smooth=("plat", seed),
        flip=True,
    )


def oval(rx, ry, a0, a1, n):
    return [(rx * math.sin(a), ry * math.cos(a)) for a in np.linspace(a0, a1, n)]


def stone_house(b, atlas, place: Place, hx, hy, wall_h=2.0, ridge=8.4, seed=0, z=0.0):
    """A house on dry-stone footings (Mikhailovka III: buildings with stone foundations) under a reed roof; door
    at the front (+Y) hung with a hide in the owner's colour."""
    sub = MeshBuilder()
    t = 0.9
    door = 1.2
    drystone_wall(
        sub, atlas, [(-door, hy), (-hx, hy), (-hx, -hy), (hx, -hy), (hx, hy), (door, hy)], wall_h, t, seed=seed
    )
    thickness = 0.5
    slope = (ridge - thickness - wall_h) / hx
    roof = GabledRoof(
        ridge_z=ridge,
        eave_x=hx + 0.9,
        half_length=hy + 0.8,
        wall_half_length=hy,
        wall_x=hx,
        pitch_deg=math.degrees(math.atan(slope)),
        thickness=thickness,
        cells_y=max(8, round(hy * 1.6)),
        cells_x=7,
        tiles=2,
        ridge_width=0.7,
        seed=seed + 1,
    )
    gabled_roof(sub, atlas, roof)
    for end in (-1, 1):
        y0 = end * hy - (0.2 if end > 0 else 0.0)
        gable_end(sub, atlas, roof, y0, y0 + 0.2, wall_h - 0.1, wall_h, hx - 0.1, region="boards")
    for sx in (-1, 1):
        sub.post(
            (sx * (door + 0.1), hy + 0.5, 0.0), 3.6, 0.15, 7, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=seed + sx
        )
    sub.beam((-door - 0.4, hy + 0.5, 3.5), (door + 0.4, hy + 0.5, 3.5), 0.13, 7, atlas.uv("post"))
    u0, v0, u1, v1 = atlas.uv("hide_paint", 0.05, 0.05, 0.95, 0.95)

    def curtain(s, tt):
        return -door + 2 * door * s, hy + 0.55 + 0.06 * math.sin(math.pi * s), 3.4 - tt * 3.3

    sub.grid(curtain, 4, 3, (u0, v1, u1, v0), smooth=("cur", seed), flip=True)
    sub.grid(curtain, 4, 3, atlas.uv("hide", 0.1, 0.1, 0.9, 0.9), smooth=("curb", seed))
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, z))
    b.extend(sub)


def gate(b, atlas, z):
    """The gate: two heavy posts at the wall's ends, a lintel with ox skulls."""
    gx = WALL_RX * math.sin(GATE)
    gy = WALL_RY * math.cos(GATE)
    for sx in (-1, 1):
        b.post(
            (sx * gx, gy + 0.2, z),
            WALL_H + 2.4,
            0.32,
            8,
            atlas.uv("post"),
            top_radius=0.26,
            cap=atlas.uv("log_ends"),
            seed=7001 + sx,
        )
    b.beam(
        (-gx - 0.5, gy + 0.2, z + WALL_H + 2.0),
        (gx + 0.5, gy + 0.2, z + WALL_H + 2.0),
        0.26,
        8,
        atlas.uv("post"),
        cap=atlas.uv("log_ends"),
    )
    for k, x in enumerate((-1.6, 0.0, 1.6)):
        ox_skull(b, atlas, (x, gy + 0.55, z + WALL_H + 1.8), facing=0.0, scale=1.3, seed=7010 + k)


def build_central_place(atlas):
    b = MeshBuilder()
    platform(b, atlas, PLAT_R, PLAT_R * 0.97, PLAT_H, seed=7100)
    wall = MeshBuilder()
    drystone_wall(wall, atlas, oval(WALL_RX, WALL_RY, GATE, 2 * math.pi - GATE, 26), WALL_H, WALL_T, seed=7110)
    wall.translate((0.0, 0.0, PLAT_H - 0.3))
    b.extend(wall)
    gate(b, atlas, PLAT_H - 0.2)
    stone_house(
        b, atlas, Place(HALL[0], HALL[1], HALL[4]), HALL[2], HALL[3], wall_h=2.2, ridge=9.4, seed=7200, z=PLAT_H - 0.05
    )
    stone_house(
        b,
        atlas,
        Place(HOUSE[0], HOUSE[1], HOUSE[4]),
        HOUSE[2],
        HOUSE[3],
        wall_h=1.9,
        ridge=7.6,
        seed=7300,
        z=PLAT_H - 0.05,
    )
    top = MeshBuilder()
    hearth(top, atlas, -1.6, 4.4, radius=1.2, seed=7400)
    standard_pole(top, atlas, -6.6, 3.6, 13.0, seed=7410, skulls=2, facing=0.4)
    for px, py in [(0.6, 5.6), (-3.6, 5.8), (1.8, 3.4)]:
        egg_pot(top, atlas, px, py, scale=0.9)
    hide_bundle(top, atlas, (2.6, -4.6, 0.42), (0.55, 0.8, 0.42), seed=7420)
    top.translate((0.0, 0.0, PLAT_H - 0.05))
    b.extend(top)
    b.prop_point("hearth", (-1.6, 4.4, PLAT_H + 0.3))
    b.prop_point("garrisoned", (5.0, WALL_RY + 1.4, PLAT_H * 0.6))
    return b


def build_central_place_foundation(atlas):
    b = MeshBuilder()
    platform(b, atlas, PLAT_R, PLAT_R * 0.97, PLAT_H * 0.8, seed=7100)
    wall = MeshBuilder()
    drystone_wall(wall, atlas, oval(WALL_RX, WALL_RY, GATE, 2 * math.pi - GATE, 26), 0.9, WALL_T, seed=7110)
    wall.translate((0.0, 0.0, PLAT_H * 0.8 - 0.3))
    b.extend(wall)
    for k, (x, y) in enumerate([(-6.0, -2.0), (4.0, -5.0), (0.0, 5.0)]):
        heap(b, atlas, x, y, 1.6, 1.2, "stones", 10, 0.45, seed=7500 + k)
    for k in range(8):
        a = 2 * math.pi * k / 8
        stake(b, atlas, (PLAT_R - 1.0) * math.sin(a), (PLAT_R - 1.0) * math.cos(a), 1.6, 0.12, seed=7510 + k)
    return b


def build_central_place_ruin(atlas):
    b = MeshBuilder()
    platform(b, atlas, PLAT_R, PLAT_R * 0.97, PLAT_H, seed=7100)
    wall = MeshBuilder()
    drystone_wall(wall, atlas, oval(WALL_RX, WALL_RY, GATE, 2 * math.pi - GATE, 26), WALL_H * 0.45, WALL_T, seed=7111)
    wall.translate((0.0, 0.0, PLAT_H - 0.3))
    b.extend(wall)
    inner = MeshBuilder()
    rects, posts = [], []
    for x, y, hx, hy, _a in (HALL, HOUSE):
        rects.append((x - hx * 0.8, y - hy * 0.8, x + hx * 0.8, y + hy * 0.8))
        posts += [(x, y - hy), (x, y + hy)]
    ruin(inner, atlas, rects, posts, seed=7600, heap_height=1.0)
    for k in range(10):  # stones fallen from the wall
        a = 2 * math.pi * k / 10 + 0.3
        heap(
            inner,
            atlas,
            (WALL_RX + 1.2) * math.sin(a),
            (WALL_RY + 1.2) * math.cos(a),
            1.1,
            0.7,
            "stones",
            5,
            0.4,
            seed=7610 + k,
        )
    inner.translate((0.0, 0.0, PLAT_H - 0.05))
    b.extend(inner)
    return b


def paint_central_place_ground(h, w):
    c = steppe_canvas(h, w, 34.0, 34.0, seed=7700, half_x=15.2, half_y=15.2, sharp=2.0, opacity=0.85)
    ground.ash(c, [(-1.6, 4.4, 1.6)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "yamn_stela_ground": Ground("yamn_stela_ground", 7.0, 7.0, paint_stela_ground, pixels_per_metre=32.0),
    "yamn_central_place_ground": Ground(
        "yamn_central_place_ground", 34.0, 34.0, paint_central_place_ground, pixels_per_metre=14.0
    ),
}

ACTORS = [
    Actor(
        "yamn/stela",
        "yamn_stela",
        ground=GROUNDS["yamn_stela_ground"],
        destruction="small",
        comment="Carved stela of the Yamnaya: a stone slab carved as a man with a necklace, a belt, an axe and a mace.",
    ),
    Actor(
        "yamn/fndn_stela",
        "yamn_fndn_stela",
        kind="foundation",
        ground=GROUNDS["yamn_stela_ground"],
        comment="Foundation of the Carved stela.",
    ),
    Actor(
        "yamn/stela_rubble",
        "yamn_stela_rubble",
        kind="plain",
        ground=GROUNDS["yamn_stela_ground"],
        comment="Ruin of the Carved stela: toppled.",
    ),
    Actor(
        "yamn/central_place",
        "yamn_central_place",
        ground=GROUNDS["yamn_central_place_ground"],
        props=[("particle/smoke_light.xml", "hearth")],
        destruction="large",
        comment="Walled central place of the Yamnaya: a dry-stone wall on a hill shelf, stone-founded houses inside.",
    ),
    Actor(
        "yamn/fndn_central_place",
        "yamn_fndn_central_place",
        kind="foundation",
        ground=GROUNDS["yamn_central_place_ground"],
        comment="Foundation of the Walled central place.",
    ),
    Actor(
        "yamn/central_place_rubble",
        "yamn_central_place_rubble",
        kind="rubble",
        comment="Ruin of the Walled central place.",
    ),
]

MESHES = {
    "yamn_stela": build_stela,
    "yamn_fndn_stela": build_stela_foundation,
    "yamn_stela_rubble": build_stela_ruin,
    "yamn_central_place": build_central_place,
    "yamn_fndn_central_place": build_central_place_foundation,
    "yamn_central_place_rubble": build_central_place_ruin,
}

STRUCTURE = Structure(
    "yamn_monuments", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=yamn_atlas
)

if __name__ == "__main__":
    main(STRUCTURE)
