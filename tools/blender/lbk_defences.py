"""The Ditch and palisade of Linear Pottery: long, medium and short pieces, the Corner post and the Screened
gate, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_defences.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, 3.5): interrupted V- or U-profile ditches with an inner
palisade line, sometimes with baffled or screened gates (offset, crab-claw); the Vráble outer ditch
2.5-3.5 m wide. Each piece of wall ends its ditch before its ends, so that the joints (under the Corner
posts) are causeways: the ditch is interrupted as the excavated ones are. The palisade is of split oak
stakes bound by withies; the gate is a gap with the palisade turned outwards on both sides (crab-claw)
closed by wattle hurdles (their form is a hypothesis).

Wall pieces run along X (0 A.D.'s convention), centred; the palisade stands on the line, the ditch is
on the +Y side (in game: the side the entity faces).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import log, ruin, stake, wattle_fence, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main


HEIGHT = 4.6  # palisade stakes above ground
DITCH_Y, DITCH_HALF = 3.4, 2.1  # axis and half-width of the ditch
DEPTH = 12.0  # decal depth (the footprint's)
PIECES = {"ditch_long": 36.0, "ditch_medium": 24.0, "ditch_short": 12.0}
GATE_LENGTH, GATE_GAP = 36.0, 6.0  # the passage runs from -GATE_GAP to +GATE_GAP (the template's Door)


def palisade(b: MeshBuilder, atlas, points: list[tuple[float, float]], height: float = HEIGHT, seed: int = 0) -> None:
    """Split oak stakes side by side along a polyline, sharpened, bound by two withies."""
    rng = np.random.RandomState(seed)
    for k in range(len(points) - 1):
        (ax, ay), (bx, by) = points[k], points[k + 1]
        length = math.hypot(bx - ax, by - ay)
        n = max(1, round(length / 0.5))
        for j in range(n):
            t = (j + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            h = height * rng.uniform(0.9, 1.06)
            b.post(
                (x, y, 0.0),
                h,
                0.27,
                5,
                atlas.uv("split", 0, 0, 0.2, 1),
                top_radius=0.04,
                cap=atlas.uv("split", 0.1, 0.9, 0.2, 1.0),
                wobble=0.25,
                seed=seed + 31 * k + j,
            )
        for z in (1.3, height - 1.4):
            nx, ny = -(by - ay) / max(length, 1e-6), (bx - ax) / max(length, 1e-6)
            for side in (-1, 1):
                log(
                    b,
                    atlas,
                    (ax + side * nx * 0.3, ay + side * ny * 0.3, z),
                    (bx + side * nx * 0.3, by + side * ny * 0.3, z),
                    0.07,
                    region="cord",
                    seed=seed + k,
                    caps=False,
                )


def spoil(b: MeshBuilder, atlas, x0: float, x1: float, seed: int = 0) -> None:
    """Spoil of the ditch thrown up on its outer lip: a low bank, lumpy, sloping down at its ends."""
    x0, x1 = min(x0, x1), max(x0, x1)
    width, height, y0 = 1.8, 1.1, DITCH_Y + DITCH_HALF + 0.1
    cells = max(2, round((x1 - x0) / 1.5))

    def surf(s: float, t: float) -> tuple[float, float, float]:
        x = x0 + s * (x1 - x0)
        ends = min(1.0, min(x - x0, x1 - x) / 1.5)
        lump = 0.6 + 0.6 * float(smooth_noise(x * 0.9, t * 2, seed=seed))
        return x, y0 + t * width, max(0.02, height * math.sin(math.pi * t) * ends * lump)

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        return atlas.uv("earth", (i % 4) / 4, j / 4, (i % 4 + 1) / 4, (j + 1) / 4)

    b.grid(surf, cells, 4, uv, smooth=("spoil", seed))


def build_piece(length: float):
    def build(atlas):
        b = MeshBuilder()
        palisade(b, atlas, [(-length / 2, 0.0), (length / 2, 0.0)], seed=int(length) * 10)
        spoil(b, atlas, -length / 2 + 1.6, length / 2 - 1.6, seed=int(length))
        return b

    return build


def paint_ditch(length: float, gap: float = 0.0):
    """Trampled strip along the palisade and the V-ditch, its ends rounded short of the piece's ends
    (and of the gate's causeway when `gap` is given)."""

    def paint(h, w):
        c = ground.canvas(
            h,
            w,
            length + 2.0,
            DEPTH,
            seed=int(length * 7 + gap),
            half_x=length / 2 + 0.6,
            half_y=5.6,
            sharp=6.0,
            opacity=0.75,
        )
        end = length / 2 - 1.6
        # Distance to the open interval of the ditch along X (rounded ends): 0 inside, growing past an end.
        ends = end - np.abs(c.x)
        if gap:
            ends = np.minimum(ends, np.abs(c.x) - gap - 1.2)
        past = np.clip((DITCH_HALF - ends) / DITCH_HALF, 0, None) * (ends < DITCH_HALF)
        d = np.sqrt(((c.y - DITCH_Y) / DITCH_HALF) ** 2 + past**2)
        ditch = ground.smoothstep(1.0, 0.85, d + (c.noise(2.0, 1) - 0.5) * 0.15)
        v = np.clip(1 - d, 0, 1)  # 1 on the bottom line
        colour = ground.mix(ground.hex_rgb("#7A6243"), ground.hex_rgb("#2E271F"), (v**1.5)[..., None])
        c.rgb = ground.mix(c.rgb, colour, ditch[..., None])
        c.height = c.height - ditch * v * 14.0
        c.alpha = np.maximum(c.alpha, ditch)
        return c.done()

    return paint


def build_piece_foundation(length: float):
    def build(atlas):
        b = MeshBuilder()
        n = max(2, round(length / 3.0))
        for k in range(n + 1):
            stake(
                b,
                atlas,
                -length / 2 + length * k / n,
                0.0,
                1.8 if k % 2 else 3.4,
                0.16,
                seed=int(length) + k,
                region="split",
            )
        b.tube([(-length / 2, 0.0, 1.5), (length / 2, 0.0, 1.5)], [0.035, 0.035], 4, atlas.uv("cord"))
        woodstack(
            b,
            atlas,
            Place(0.0, -2.2, math.pi / 2),
            length=min(4.0, length / 3),
            rows=3,
            radius=0.24,
            seed=int(length) + 50,
        )
        return b

    return build


def build_piece_ruin(length: float):
    def build(atlas):
        b = MeshBuilder()
        posts = [(-length / 2 + length * (k + 0.5) / round(length / 1.4), 0.0) for k in range(round(length / 1.4))]
        ruin(
            b, atlas, [(-length / 2 + 0.5, -1.0, length / 2 - 0.5, 1.0)], posts, seed=int(length) + 70, heap_height=0.5
        )
        return b

    return build


# ------------------------------------------------------------------ Corner post


def build_corner(atlas):
    """The joint of the wall: a ring of heavy split stakes round a tall post, on a causeway."""
    b = MeshBuilder()
    pts = [(2.6 * math.cos(2 * math.pi * k / 10), 2.6 * math.sin(2 * math.pi * k / 10)) for k in range(11)]
    palisade(b, atlas, pts, height=HEIGHT + 0.4, seed=900)
    b.post(
        (0.0, 0.0, 0.0),
        HEIGHT + 2.2,
        0.42,
        9,
        atlas.uv("post"),
        top_radius=0.34,
        cap=atlas.uv("log_ends"),
        wobble=0.1,
        seed=901,
    )
    return b


def build_corner_foundation(atlas):
    b = MeshBuilder()
    for k in range(5):
        a = 2 * math.pi * k / 5
        stake(b, atlas, 2.6 * math.cos(a), 2.6 * math.sin(a), 2.2, 0.18, seed=910 + k, region="split")
    b.post((0.0, 0.0, 0.0), 3.0, 0.42, 9, atlas.uv("post"), top_radius=0.36, cap=atlas.uv("log_ends"), seed=915)
    return b


def build_corner_ruin(atlas):
    b = MeshBuilder()
    pts = [(2.6 * math.cos(2 * math.pi * k / 8), 2.6 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    ruin(b, atlas, [(-1.6, -1.6, 1.6, 1.6)], [*pts, (0.0, 0.0)], seed=920, heap_height=0.6)
    return b


def paint_corner(h, w):
    c = ground.canvas(h, w, 10.0, 10.0, seed=930, half_x=4.4, half_y=4.4, sharp=2.0, opacity=0.8)
    return c.done()


# ------------------------------------------------------------------ Screened gate


def build_gate(atlas):
    b = MeshBuilder()
    g = GATE_GAP
    # The palisade on both sides, its ends turned outwards (crab-claw) towards the causeway.
    for side in (-1, 1):
        palisade(
            b,
            atlas,
            [(side * GATE_LENGTH / 2, 0.0), (side * (g + 0.6), 0.0), (side * (g + 0.2), 3.6)],
            height=HEIGHT + 0.3,
            seed=1000 + side,
        )
        b.post(
            (side * (g + 0.3), 0.0, 0.0),
            HEIGHT + 1.8,
            0.4,
            9,
            atlas.uv("post"),
            top_radius=0.32,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=1003 + side,
        )
        spoil(b, atlas, side * (g + 2.6), side * (GATE_LENGTH / 2 - 1.6), seed=1010 + side)
    b.prop_point("leaves", (0.0, 0.0, 0.0))  # not `root`: a variant's prop replaces the others at its point
    return b


def build_gate_leaves(closed: bool):
    """The two wattle hurdles of the passage: across it (closed) or swung back along the claws (open)."""

    def build(atlas):
        b = MeshBuilder()
        g = GATE_GAP
        if closed:
            wattle_fence(b, atlas, [(-g, 0.3), (0.0, 0.3)], height=3.6, seed=1030)
            wattle_fence(b, atlas, [(0.0, 0.3), (g, 0.3)], height=3.6, seed=1031)
        else:
            for side in (-1, 1):
                wattle_fence(b, atlas, [(side * (g - 0.5), 0.6), (side * (g - 0.7), 6.4)], height=3.6, seed=1032 + side)
        return b

    return build


def build_gate_foundation(atlas):
    b = MeshBuilder()
    for side in (-1, 1):
        for k in range(5):
            x = side * (GATE_GAP + (GATE_LENGTH / 2 - GATE_GAP) * k / 4)
            stake(b, atlas, x, 0.0, 3.4 if k % 2 == 0 else 1.8, 0.16, seed=1040 + 10 * side + k, region="split")
        b.tube([(side * GATE_GAP, 0.0, 1.5), (side * GATE_LENGTH / 2, 0.0, 1.5)], [0.035, 0.035], 4, atlas.uv("cord"))
    woodstack(b, atlas, Place(0.0, -3.0, 0.0), length=3.6, rows=3, radius=0.26, seed=1050)
    return b


def build_gate_ruin(atlas):
    b = MeshBuilder()
    posts = [(side * (GATE_GAP + 1.4 * k), 0.0) for side in (-1, 1) for k in range(10)]
    rects = [
        (
            side * GATE_GAP if side > 0 else -GATE_LENGTH / 2 + 0.5,
            -1.0,
            GATE_LENGTH / 2 - 0.5 if side > 0 else -GATE_GAP,
            1.0,
        )
        for side in (-1, 1)
    ]
    ruin(b, atlas, rects, posts, seed=1060, heap_height=0.5)
    return b


# ------------------------------------------------------------------ the structure

GROUNDS = {
    name: Ground(f"{name}_ground", length + 2.0, DEPTH, paint_ditch(length), pixels_per_metre=18.0)
    for name, length in PIECES.items()
}
GROUNDS["corner_post"] = Ground("corner_post_ground", 10.0, 10.0, paint_corner, pixels_per_metre=24.0)
GROUNDS["screened_gate"] = Ground(
    "screened_gate_ground", GATE_LENGTH + 2.0, DEPTH, paint_ditch(GATE_LENGTH, GATE_GAP), pixels_per_metre=18.0
)

ACTORS = []
MESHES = {}
for name, length in PIECES.items():
    ACTORS += [
        Actor(
            name,
            name,
            ground=GROUNDS[name],
            destruction="medium",
            garrison=False,
            comment=f"Ditch and palisade, a piece of {length:.0f} m: oak stakes and the V-ditch, cut at the joints.",
        ),
        Actor(
            f"fndn_{name}",
            f"fndn_{name}",
            kind="foundation",
            ground=GROUNDS[name],
            comment="Foundation of a piece of Ditch and palisade.",
        ),
        Actor(
            f"{name}_rubble", f"{name}_rubble", kind="rubble", comment="Burnt ruin of a piece of Ditch and palisade."
        ),
    ]
    MESHES |= {
        name: build_piece(length),
        f"fndn_{name}": build_piece_foundation(length),
        f"{name}_rubble": build_piece_ruin(length),
    }

LEAVES_CLOSED = "structures/neolithic/screened_gate_closed.xml"
LEAVES_OPEN = "structures/neolithic/screened_gate_open.xml"
ACTORS += [
    Actor(
        "ditch_post",
        "ditch_post",
        ground=GROUNDS["corner_post"],
        destruction="small",
        garrison=False,
        comment="Corner post of the Ditch and palisade: a ring of stakes round a tall post, on a causeway.",
    ),
    Actor(
        "fndn_ditch_post",
        "fndn_ditch_post",
        kind="foundation",
        ground=GROUNDS["corner_post"],
        comment="Foundation of a Corner post.",
    ),
    Actor("ditch_post_rubble", "ditch_post_rubble", kind="rubble", comment="Burnt ruin of a Corner post."),
    Actor(
        "screened_gate",
        "screened_gate",
        ground=GROUNDS["screened_gate"],
        destruction="medium",
        comment=(
            "Screened gate: the palisade turned outwards on both sides of the passage (crab-claw), wattle hurdles"
            " that close it."
        ),
        groups=[[("gate_closing", 1, [(LEAVES_CLOSED, "leaves")]), ("gate_opening", 0, [(LEAVES_OPEN, "leaves")])]],
    ),
    Actor(
        "screened_gate_closed", "screened_gate_closed", kind="plain", comment="Hurdles of the Screened gate, closed."
    ),
    Actor("screened_gate_open", "screened_gate_open", kind="plain", comment="Hurdles of the Screened gate, open."),
    Actor(
        "fndn_screened_gate",
        "fndn_screened_gate",
        kind="foundation",
        ground=GROUNDS["screened_gate"],
        comment="Foundation of the Screened gate.",
    ),
    Actor("screened_gate_rubble", "screened_gate_rubble", kind="rubble", comment="Burnt ruin of the Screened gate."),
]
MESHES |= {
    "ditch_post": build_corner,
    "fndn_ditch_post": build_corner_foundation,
    "ditch_post_rubble": build_corner_ruin,
    "screened_gate": build_gate,
    "screened_gate_closed": build_gate_leaves(True),
    "screened_gate_open": build_gate_leaves(False),
    "fndn_screened_gate": build_gate_foundation,
    "screened_gate_rubble": build_gate_ruin,
}

STRUCTURE = Structure("defences", MESHES, ACTORS, list(GROUNDS.values()))

if __name__ == "__main__":
    main(STRUCTURE)
