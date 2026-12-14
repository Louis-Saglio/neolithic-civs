"""Stock pen, Timber-lined well and Deep box well of Linear Pottery, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_pen_wells.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md): animal pens are listed among the features of the yard
round each house, their form not described (3.3); woven wattle fences on stakes are the usual
reconstruction. Wells (3.4): a chest-like lining of oak planks with cogged or notched corners, inner
width 1-1.6 m, rising above the clay of its construction pit (Altscherbitz, Kückhoven, Morschenich);
bark bags and cords were found in the fill. What stood above ground (the lifting frame, a roof over the
deep well) is not known: the frame of forked posts and the small roof are hypotheses.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    basket,
    block,
    disc,
    dome,
    half_log,
    hay_heap,
    jar,
    log,
    rack,
    ruin,
    shelter,
    stake,
    wattle_fence,
    woodstack,
)
from neolithic_art.structures import Actor, Ground, Structure, main


# ------------------------------------------------------------------ Stock pen (18 x 18 m)

PEN_HALF = 7.4  # the fence runs round a square of 14.8 m with rounded corners
GATE_HALF = 2.2
PEN_SHELTER = (0.0, -5.0, 9.0, 3.6, math.pi / 2)


def pen_outline() -> list[tuple[float, float]]:
    """The fence line, counter-clockwise from the east side of the gate (front, +Y)."""
    h, r = PEN_HALF, 2.4
    pts = [(GATE_HALF, h)]
    corners = [(h - r, h - r, 0.5), (-(h - r), h - r, 1.0), (-(h - r), -(h - r), 1.5), (h - r, -(h - r), 0.0)]
    order = [corners[1], corners[2], corners[3], corners[0]]
    pts.append((-GATE_HALF, h))
    for cx, cy, a0 in order:
        for k in range(4):
            a = math.pi * (a0 + 0.5 * k / 3)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append((GATE_HALF, h))
    return pts[1:]


def build_pen(atlas):
    b = MeshBuilder()
    wattle_fence(b, atlas, pen_outline(), height=2.5, seed=601)
    for sx in (-1, 1):  # gate posts
        stake(b, atlas, sx * (GATE_HALF + 0.1), PEN_HALF, 3.4, 0.22, seed=602 + sx)
    # The hurdle that closes the gap, standing open against the fence.
    wattle_fence(b, atlas, [(GATE_HALF + 0.3, PEN_HALF + 0.4), (GATE_HALF + 3.6, PEN_HALF + 0.9)], height=2.3, seed=605)
    x, y, w, ln, a = PEN_SHELTER
    shelter(b, atlas, Place(x, y, a), ln, w, eave=5.0, pitch=42.0, seed=606, walls=("x-",))
    hay_heap(b, atlas, -2.6, -5.2, r=1.4, h=1.1, seed=607)
    # A rack for hay and a trough of a split trunk.
    rack(b, atlas, Place(-4.6, 1.0, math.pi / 2), width=3.0, height=2.4, levels=2, seed=608)
    dome(b, atlas, "hay", -4.6, 1.0, 0.5, 1.6, 0.9, z=1.4, seed=609)
    half_log(b, atlas, (3.0, 1.6, 0.55), (3.4, -1.6, 0.55), 0.55, seed=610)
    disc(b, atlas, "dark", 3.2, 0.0, 0.35, 0.57, 8)
    for k, (tx, ty) in enumerate([(4.8, 4.4), (-1.2, 3.6)]):
        stake(b, atlas, tx, ty, 2.0, 0.14, seed=611 + k)
    basket(b, atlas, 5.8, -3.6, fill="hay", seed=613)
    return b


def pen_posts() -> list[tuple[float, float]]:
    x, y, w, ln, a = PEN_SHELTER
    del a
    return [(x + sx * w / 2, y + sy * ln / 2) for sx in (-1, 0, 1) for sy in (-1, 1)]


def build_pen_foundation(atlas):
    b = MeshBuilder()
    outline = pen_outline()
    for k, (px, py) in enumerate(outline[::2]):
        stake(b, atlas, px, py, 2.2, 0.12, seed=620 + k)
    woodstack(b, atlas, Place(0.0, 0.0, 0.0), length=3.0, rows=3, radius=0.22, seed=640)
    return b


def build_pen_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, _ = PEN_SHELTER
    ruin(
        b,
        atlas,
        [(x - w / 2 - 0.5, y - ln / 2 - 0.5, x + w / 2 + 0.5, y + ln / 2 + 0.5)],
        pen_posts(),
        seed=641,
        heap_height=0.8,
    )
    for k, (px, py) in enumerate(pen_outline()[::3]):
        b.post(
            (px, py, 0.0),
            0.6 + 0.4 * (k % 3),
            0.12,
            6,
            atlas.uv("charred"),
            cap=atlas.uv("charred"),
            wobble=0.2,
            seed=650 + k,
        )
    return b


def paint_pen_ground(h, w):
    c = ground.canvas(h, w, 21.0, 21.0, seed=600, half_x=9.0, half_y=9.0, sharp=3.5)
    ground.stain(c, [(0.0, 0.0, 6.5), (-2.0, -4.0, 3.5), (3.0, 0.0, 2.5)], "#4C412E", 0.55)  # dung and mud
    ground.stain(c, [(0.0, 8.6, 2.5)], "#5A4A34", 0.5)  # the trodden gateway
    ground.debris(c, [(-3.0, -4.5, 3.0)], colour="#C9B27A", density=0.84)  # spilt hay
    return c.done()


# ------------------------------------------------------------------ the wells (8 x 8 m)


def crib(
    b: MeshBuilder, atlas, inner: float, height: float, course: float = 0.42, thick: float = 0.26, seed: int = 0
) -> None:
    """The box lining of a well above ground: courses of adzed oak planks laid crosswise, their ends
    projecting past the notched corners; the water far down is a dark square."""
    rng = np.random.RandomState(seed)
    half = inner / 2
    over = 0.45  # ends projecting beyond the corners
    n = max(2, round(height / course))
    for k in range(n):
        z0 = k * course
        z1 = z0 + course * rng.uniform(0.92, 1.0)
        along_x = k % 2 == 0
        for side in (-1, 1):
            jitter = rng.uniform(-0.03, 0.03)
            u = (k * 2 + side) % 8 / 8
            uv = {
                "x+": atlas.uv("planks", u, 0.2, u + 0.12, 0.8),
                "x-": atlas.uv("planks", u, 0.2, u + 0.12, 0.8),
                "y+": atlas.uv("planks", u, 0.2, u + 0.12, 0.8),
                "y-": atlas.uv("planks", u, 0.2, u + 0.12, 0.8),
                "z+": atlas.uv("split", 0.0, 0.0, 1.0, 0.2),
            }
            if along_x:
                y0 = side * half if side > 0 else -half - thick
                b.box((-half - thick - over, y0 + jitter, z0), (half + thick + over, y0 + thick + jitter, z1), uv)
            else:
                x0 = side * half if side > 0 else -half - thick
                b.box((x0 + jitter, -half - thick - over, z0), (x0 + thick + jitter, half + thick + over, z1), uv)
    top = n * course
    for z, region in ((top - 1.6, "dark"),):
        b.quad(
            (-half, -half, z),
            (half, -half, z),
            (half, half, z),
            (-half, half, z),
            uv=atlas.uv(region, 0.1, 0.1, 0.9, 0.9),
            outward_from=(0, 0, z - 1),
        )
    # Dark inner faces down into the shaft.
    for k in range(4):
        a = k * math.pi / 2
        c, s = math.cos(a), math.sin(a)

        def p(x, y, z, c=c, s=s):
            return (x * c - y * s, x * s + y * c, z)

        b.quad(
            p(-half, half, top - 1.6),
            p(half, half, top - 1.6),
            p(half, half, top),
            p(-half, half, top),
            uv=atlas.uv("planks", 0.0, 0.0, 0.5, 0.5),
            outward_from=(0, 0, top - 0.8),
        )


def lifting_frame(b: MeshBuilder, atlas, span: float, height: float, seed: int = 0) -> tuple[float, float, float]:
    """Two forked posts and a cross-pole over the well; returns the point the cord hangs from."""
    for sx in (-1, 1):
        b.post(
            (sx * span / 2, 0.0, 0.0),
            height,
            0.2,
            8,
            atlas.uv("post"),
            top_radius=0.17,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + sx,
        )
        for k in (-1, 1):  # the fork
            log(
                b,
                atlas,
                (sx * span / 2, 0.0, height - 0.1),
                (sx * span / 2 + 0.25 * k * sx * 0.0, 0.22 * k, height + 0.5),
                0.08,
                seed=seed + 5 + k,
            )
    log(b, atlas, (-span / 2 - 0.5, 0.0, height + 0.12), (span / 2 + 0.5, 0.0, height + 0.12), 0.13, seed=seed + 9)
    return (0.4, 0.0, height + 0.05)


def bucket(b: MeshBuilder, atlas, x: float, y: float, z: float, seed: int = 0) -> None:
    """A bark bucket (bark bags were found in the Altscherbitz well)."""
    b.post(
        (x, y, z),
        0.8,
        0.36,
        9,
        atlas.uv("bark", 0, 0, 1, 0.5),
        top_radius=0.42,
        cap=atlas.uv("bark", 0.2, 0.2, 0.4, 0.4),
        wobble=0.06,
        seed=seed,
    )
    b.tube([(x - 0.42, y, z + 0.8), (x, y, z + 1.3), (x + 0.42, y, z + 0.8)], [0.03] * 3, 4, atlas.uv("cord"))


def build_well(deep: bool):
    def build(atlas):
        b = MeshBuilder()
        inner, height = (3.4, 2.8) if deep else (2.6, 2.1)
        dome(
            b,
            atlas,
            "earth",
            0.0,
            0.0,
            inner * 0.9 + 1.6,
            inner * 0.9 + 1.6,
            0.45 if deep else 0.3,
            seed=701,
            sides=16,
            stacks=3,
        )
        crib(b, atlas, inner, height, course=0.46 if deep else 0.4, thick=0.3 if deep else 0.24, seed=702)
        top = round(height / (0.46 if deep else 0.4)) * (0.46 if deep else 0.4)
        hang = lifting_frame(b, atlas, inner + 1.6, top + (1.6 if deep else 2.8), seed=703)
        b.tube([hang, (hang[0], hang[1], top - 0.4)], [0.035, 0.035], 4, atlas.uv("cord"))
        bucket(b, atlas, hang[0], hang[1], top - 1.2, seed=704)
        bucket(b, atlas, inner / 2 + 1.7, -1.2, 0.2, seed=705)
        jar(b, atlas, -inner / 2 - 1.7, 1.0, seed=706)
        jar(b, atlas, -inner / 2 - 1.3, 1.8, scale=0.8, seed=707)
        if deep:
            # The deep well, inside the enclosure: a small thatched roof over the shaft and a ladder.
            # Its roof stands on tall posts, high above the box and the lifting frame, which show under it.
            shelter(b, atlas, Place(0.0, 0.0, 0.0), inner + 2.6, inner + 1.4, eave=top + 3.6, seed=708)
            log(b, atlas, (inner / 2 + 0.6, 1.4, 0.0), (inner / 2 + 0.1, 1.0, top + 0.6), 0.12, seed=709)
            block(b, atlas, -inner / 2 - 1.4, -1.6, radius=0.4, height=0.8, seed=710)
        return b

    return build


def build_well_foundation(atlas):
    b = MeshBuilder()
    dome(b, atlas, "earth", 0.0, 0.0, 3.6, 3.6, 0.6, seed=720, sides=14, stacks=3)
    disc(b, atlas, "dark", 0.0, 0.0, 1.5, 0.62, 12)
    for k, (sx, sy) in enumerate([(-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2)]):
        stake(b, atlas, sx, sy, 1.6, 0.12, seed=721 + k)
    woodstack(b, atlas, Place(2.9, 0.0, 0.0), length=2.6, rows=3, radius=0.2, seed=725)
    return b


def build_well_ruin(atlas):
    b = MeshBuilder()
    dome(b, atlas, "earth", 0.0, 0.0, 3.4, 3.4, 0.3, seed=730, sides=14, stacks=3)
    ruin(b, atlas, [(-1.8, -1.8, 1.8, 1.8)], [(-2.4, 0.0), (2.4, 0.0)], seed=731, heap_height=0.7)
    return b


def paint_well_ground(h, w):
    c = ground.canvas(h, w, 10.0, 10.0, seed=700, half_x=4.6, half_y=4.6, sharp=2.0)
    ground.stain(c, [(0.0, 0.0, 4.2)], "#5B4A37", 0.5)  # wet, trodden clay
    ground.stain(c, [(2.6, -1.2, 1.2), (-1.0, 2.6, 0.9)], "#3F3A33", 0.5)  # spilt water
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "cattle_pen_ground": Ground("cattle_pen_ground", 21.0, 21.0, paint_pen_ground, pixels_per_metre=24.0),
    "well_ground": Ground("well_ground", 10.0, 10.0, paint_well_ground, pixels_per_metre=40.0),
}

ACTORS = [
    Actor(
        "cattle_pen",
        "cattle_pen",
        ground=GROUNDS["cattle_pen_ground"],
        destruction="medium",
        comment="Stock pen: a wattle-fenced yard with a thatched shelter, hay rack, trough and an open hurdle.",
    ),
    Actor(
        "fndn_cattle_pen",
        "fndn_cattle_pen",
        kind="foundation",
        ground=GROUNDS["cattle_pen_ground"],
        comment="Foundation of the Stock pen.",
    ),
    Actor("cattle_pen_rubble", "cattle_pen_rubble", kind="rubble", comment="Burnt ruin of the Stock pen."),
    Actor(
        "well",
        "well",
        ground=GROUNDS["well_ground"],
        destruction="small",
        garrison=False,
        comment="Timber-lined well: a box of oak planks with notched corners, a lifting frame, a bark bucket.",
    ),
    Actor(
        "well_deep",
        "well_deep",
        ground=GROUNDS["well_ground"],
        destruction="small",
        garrison=False,
        comment="Deep box well: a heavier box, a small thatched roof over the shaft, a ladder.",
    ),
    Actor(
        "fndn_well",
        "fndn_well",
        kind="foundation",
        ground=GROUNDS["well_ground"],
        comment="Foundation of the well: the construction pit dug, oak planks waiting.",
    ),
    Actor("well_rubble", "well_rubble", kind="rubble", comment="Burnt ruin of a well."),
]

MESHES = {
    "cattle_pen": build_pen,
    "fndn_cattle_pen": build_pen_foundation,
    "cattle_pen_rubble": build_pen_ruin,
    "well": build_well(False),
    "well_deep": build_well(True),
    "fndn_well": build_well_foundation,
    "well_rubble": build_well_ruin,
}

STRUCTURE = Structure("pen_wells", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)

if __name__ == "__main__":
    main(STRUCTURE)
