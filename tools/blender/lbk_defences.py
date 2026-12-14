"""The Ditch and palisade of Linear Pottery: long, medium and short pieces, the Corner post and the Screened
gate, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_defences.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, 3.5): interrupted V- or U-profile ditches with an inner
palisade line, sometimes with baffled or screened gates (offset, crab-claw); the Vráble outer ditch
2.5-3.5 m wide. Each piece of wall ends its ditch before its ends, so that the joints (under the Corner
posts) are causeways: the ditch is interrupted as the excavated ones are. The palisade is of split oak
stakes bound by withies; the gate is a gap with the palisade turned outwards on both sides (crab-claw)
closed by wattle hurdles (their form is a hypothesis). The spoil of the ditch is heaped behind the
palisade as a low bank the defenders stand on, and a little of it on the outer lip (both hypotheses).

Wall pieces run along X (0 A.D.'s convention), centred; the palisade stands on the line, the ditch is
on the +Y side (in game: the side the entity faces), the bank on the -Y side. The templates' turret
points stand on the bank, `BANK_TOP` metres up, 1.4 and 2.5 m behind the stakes (template Z -1.4 and -2.5).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # tools/, for pyrogenesis_files

import numpy as np
import pyrogenesis_files as pf
from neolithic_art import engine_mesh, lbk_atlas
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import hanging_hide, log, stake, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main, parse_args


HEIGHT = 6.4  # palisade stakes above ground (a man is 3.8)
STAKE_RADIUS, STAKE_STEP = 0.32, 0.56  # stakes touch: no gaps
BANK_TOP = 2.5  # the defenders' bank behind the stakes: height of its top (the turret points' Y)
BANK = (-0.45, -0.8, -2.9, -5.4)  # its profile across Y: foot at the stakes, top from -0.8 to -2.9, foot
DITCH_Y, DITCH_HALF = 3.4, 2.1  # axis and half-width of the ditch
LIP = (5.6, 6.4, 7.6)  # the outer lip's spoil: foot, crest, foot
DEPTH = 12.0  # decal depth (the footprint's)
PIECES = {"ditch_long": 36.0, "ditch_medium": 24.0, "ditch_short": 12.0}
GATE_LENGTH, GATE_GAP = 36.0, 6.0  # the passage runs from -GATE_GAP to +GATE_GAP (the template's Door)
WING_X, WING_Y = 6.7, 7.0  # the crab-claw wings: x of the turned palisade, how far out it runs
WEATHERED = (0.0, 0.0, 0.27, 1.0)  # the weathered stakes of the `split` region (lbk_atlas)


def palisade(b: MeshBuilder, atlas, points: list[tuple[float, float]], height: float = HEIGHT, seed: int = 0) -> None:
    """Weathered split oak stakes touching each other along a polyline, sharpened, bound by two withies."""
    rng = np.random.RandomState(seed)
    side_uv = atlas.uv("split", *WEATHERED)
    tip_uv = atlas.uv("split", 0.02, 0.9, 0.2, 1.0)
    for k in range(len(points) - 1):
        (ax, ay), (bx, by) = points[k], points[k + 1]
        length = math.hypot(bx - ax, by - ay)
        n = max(1, round(length / STAKE_STEP))
        for j in range(n):
            t = (j + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            h = height * rng.uniform(0.92, 1.05)
            r = STAKE_RADIUS * rng.uniform(0.9, 1.1)
            b.post((x, y, 0.0), h - 0.9, r, 5, side_uv, wobble=0.22, seed=seed + 31 * k + j)
            # The sharpened tip.
            b.post((x, y, h - 0.9), 0.9, r * 0.98, 5, tip_uv, top_radius=0.03, wobble=0.22, seed=seed + 31 * k + j)
        nx, ny = -(by - ay) / max(length, 1e-6), (bx - ax) / max(length, 1e-6)
        for z in (1.5, height - 1.6):
            for side in (-1, 1):
                off = side * (STAKE_RADIUS + 0.05)
                log(
                    b,
                    atlas,
                    (ax + nx * off, ay + ny * off, z),
                    (bx + nx * off, by + ny * off, z),
                    0.08,
                    region="cord",
                    seed=seed + k,
                    caps=False,
                )


def bank(
    b: MeshBuilder,
    atlas,
    x0: float,
    x1: float,
    profile: tuple[float, float, float, float],
    height: float,
    seed: int = 0,
    ends: tuple[bool, bool] = (True, True),
) -> None:
    """A bank of dug earth along X: `profile` gives its foot, the two edges of its top and its other foot
    across Y; lumpy, its top a little uneven. `ends` slopes it down at x0 and x1 (else it is cut square,
    to meet the next piece)."""
    x0, x1 = min(x0, x1), max(x0, x1)
    ya, yb, yc, yd = profile
    cells = max(2, round((x1 - x0) / 1.2))
    slope = 2.2

    def surf(s: float, t: float) -> tuple[float, float, float]:
        x = x0 + s * (x1 - x0)
        # t: 0-1/3 the outer slope, 1/3-2/3 the top, 2/3-1 the inner slope.
        if t <= 1 / 3:
            u = t * 3
            y, z = ya + (yb - ya) * u, height * (0.5 - 0.5 * math.cos(u * math.pi)) ** 0.7
        elif t <= 2 / 3:
            u = (t - 1 / 3) * 3
            y, z = yb + (yc - yb) * u, height * (1 - 0.04 * math.sin(u * math.pi))
        else:
            u = (t - 2 / 3) * 3
            y, z = yc + (yd - yc) * u, height * (0.5 + 0.5 * math.cos(u * math.pi))
        f = 1.0
        if ends[0]:
            f = min(f, (x - x0) / slope)
        if ends[1]:
            f = min(f, (x1 - x) / slope)
        f = max(0.0, min(1.0, f))
        lump = 0.12 * float(smooth_noise(x * 0.7, y * 0.7, seed=seed))
        return x, y, max(0.02, (z + lump * min(z, 1.0)) * (0.35 + 0.65 * f) if f > 0 else 0.02)

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        return atlas.uv("earth", (i % 4) / 4, (j % 3) / 3, (i % 4 + 1) / 4, (j % 3 + 1) / 3)

    b.grid(surf, cells, 9, uv, smooth=("bank", seed, x0))


def wall_banks(b: MeshBuilder, atlas, x0: float, x1: float, seed: int, lip: tuple[float, float] | None) -> None:
    """The defenders' bank behind the stakes (square ends: it runs on under the Corner posts) and the
    spoil on the outer lip of the ditch between `lip` (x0, x1), sloping at the causeways."""
    bank(b, atlas, x0, x1, BANK, BANK_TOP, seed=seed, ends=(False, False))
    if lip:
        bank(b, atlas, lip[0], lip[1], (LIP[0], LIP[1], LIP[1] + 0.3, LIP[2]), 1.4, seed=seed + 1)


def build_piece(length: float):
    def build(atlas):
        b = MeshBuilder()
        palisade(b, atlas, [(-length / 2, 0.0), (length / 2, 0.0)], seed=int(length) * 10)
        wall_banks(b, atlas, -length / 2, length / 2, int(length), (-length / 2 + 1.6, length / 2 - 1.6))
        return b

    return build


def paint_ditch(length: float, gap: float = 0.0, scorch: bool = False):
    """Trampled strip along the palisade and the V-ditch, its ends rounded short of the piece's ends
    (and of the gate's causeway when `gap` is given); `scorch` blackens the line of the burnt palisade."""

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
        colour = ground.mix(ground.hex_rgb("#5E4A33"), ground.hex_rgb("#1E1913"), (v**1.2)[..., None])
        c.rgb = ground.mix(c.rgb, colour, ditch[..., None])
        # Water standing in the bottom after rain, here and there.
        wet = ditch * ground.smoothstep(0.75, 0.9, v) * ground.smoothstep(0.55, 0.7, c.noise(2.5, 3))
        c.rgb = ground.mix(c.rgb, ground.hex_rgb("#2C3030"), wet[..., None] * 0.6)
        c.height = c.height - ditch * v * 14.0
        c.alpha = np.maximum(c.alpha, ditch)
        if scorch:
            burn = ground.smoothstep(2.6, 0.6, np.abs(c.y) + (c.noise(2.2, 21) - 0.5) * 2.0)
            burn *= ground.smoothstep(length / 2 + 0.5, length / 2 - 1.5, np.abs(c.x))
            c.rgb = ground.mix(c.rgb, ground.hex_rgb("#231D17"), burn[..., None] * 0.85)
            ashy = burn * ground.smoothstep(0.55, 0.8, c.noise(1.4, 22))
            c.rgb = ground.mix(c.rgb, ground.hex_rgb("#8A847A"), ashy[..., None] * 0.5)
            c.alpha = np.maximum(c.alpha, burn * 0.9)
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
                2.4 if k % 2 else 4.6,
                0.2,
                seed=int(length) + k,
                region="split",
            )
        b.tube([(-length / 2, 0.0, 1.8), (length / 2, 0.0, 1.8)], [0.04, 0.04], 4, atlas.uv("cord"))
        # The bank begun: a low heap of spoil behind the line.
        bank(b, atlas, -length / 2 + 1.0, length / 2 - 1.0, BANK, 0.9, seed=int(length) + 40)
        woodstack(
            b,
            atlas,
            Place(0.0, -5.4, math.pi / 2),
            length=min(5.0, length / 3),
            rows=3,
            radius=0.3,
            seed=int(length) + 50,
        )
        return b

    return build


def burnt_palisade(b: MeshBuilder, atlas, x0: float, x1: float, y: float = 0.0, seed: int = 0) -> None:
    """What a fire leaves of a stretch of palisade along X: charred stumps of every height, a few stakes
    still standing, short burnt stakes fallen across the line, a low streak of charcoal."""
    rng = np.random.RandomState(seed)
    n = max(2, round((x1 - x0) / 0.9))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rng.uniform(0.2, 0.8)) / n
        h = rng.uniform(3.2, 5.6) if rng.uniform() < 0.12 else rng.uniform(0.3, 2.2)
        b.post(
            (x, y + rng.uniform(-0.15, 0.15), 0.0),
            h,
            STAKE_RADIUS * rng.uniform(0.7, 1.0),
            5,
            atlas.uv("charred"),
            top_radius=0.1,
            cap=atlas.uv("charred", 0.3, 0.3, 0.6, 0.6),
            wobble=0.25,
            seed=seed + k,
        )
    for k in range(max(1, round((x1 - x0) / 2.4))):
        x = x0 + (x1 - x0) * rng.uniform(0.05, 0.95)
        a = rng.uniform(-0.8, 0.8) + (math.pi if rng.uniform() < 0.5 else 0.0)  # fallen out or in
        ln = rng.uniform(2.5, 5.0)
        start = (x, y, 0.3)
        end = (x + ln * math.sin(a), y + ln * math.cos(a), 0.15)
        log(b, atlas, start, end, 0.22, region="charred", seed=seed + 100 + k, caps=False)

    # The charcoal lies in broken streaks with gaps between them (one straight streak read as a fallen rail).
    pieces = max(2, round((x1 - x0) / 6.0))
    edges = np.sort(rng.uniform(x0, x1, pieces - 1))
    bounds = [x0, *edges, x1]
    for k in range(pieces):
        a, z = bounds[k] + rng.uniform(0.6, 1.4), bounds[k + 1] - rng.uniform(0.6, 1.4)
        if z - a < 1.0:
            continue
        dy, width = rng.uniform(-0.5, 0.5), rng.uniform(1.2, 2.2)

        def streak(s: float, t: float, a=a, z=z, dy=dy, width=width, k=k) -> tuple[float, float, float]:
            x = a + s * (z - a)
            yy = y + dy - width / 2 + width * t + 0.3 * math.sin(s * 5 + k)
            noise = 0.6 + 0.4 * float(smooth_noise(x, yy, seed=seed))
            return x, yy, max(0.02, 0.3 * math.sin(math.pi * t) * math.sin(math.pi * s) * noise)

        b.grid(streak, max(2, round((z - a) / 1.5)), 3, atlas.uv("charred", 0, 0, 1, 1), smooth=("streak", seed, a))


def build_piece_ruin(length: float):
    def build(atlas):
        b = MeshBuilder()
        burnt_palisade(b, atlas, -length / 2 + 0.3, length / 2 - 0.3, seed=int(length) + 70)
        # Earth does not burn: the banks stay, but the defenders' bank, no longer held by the stakes, has
        # slumped forward (its steep face, in shade, read as a long fallen rail).
        bank(b, atlas, -length / 2, length / 2, (1.2, -1.2, -2.6, -5.4), 1.5, seed=int(length), ends=(False, False))
        bank(
            b,
            atlas,
            -length / 2 + 1.6,
            length / 2 - 1.6,
            (LIP[0], LIP[1], LIP[1] + 0.3, LIP[2]),
            1.4,
            seed=int(length) + 1,
        )
        b.prop_point("smoke", (0.0, 0.0, 1.0))
        b.prop_point("embers", (length * 0.15, 0.0, 0.5))
        return b

    return build


# ------------------------------------------------------------------ Corner post

CORNER_R = 3.2  # radius of the ring of stakes


def build_corner(atlas):
    """The joint of the wall, a small bastion: a closed ring of stakes as tall as the wall round an earth
    platform, a tall post at its centre with a hide in the owner's colour (the only colour on the wall)."""
    b = MeshBuilder()
    n = round(2 * math.pi * CORNER_R / STAKE_STEP)
    pts = [(CORNER_R * math.cos(2 * math.pi * k / n), CORNER_R * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    palisade(b, atlas, pts, height=HEIGHT + 0.5, seed=900)
    # The platform inside, at the height of the banks it joins.
    from neolithic_art.lbk_parts import dome

    dome(b, atlas, "earth", 0.0, 0.0, CORNER_R - 0.2, CORNER_R - 0.2, BANK_TOP, seed=905, sides=16, stacks=4, lump=0.04)
    top = 10.5
    b.post(
        (0.0, 0.0, 0.0),
        top,
        0.48,
        9,
        atlas.uv("post"),
        top_radius=0.36,
        cap=atlas.uv("log_ends"),
        wobble=0.1,
        seed=901,
    )
    log(b, atlas, (-1.6, 0.0, top - 0.7), (1.6, 0.0, top - 0.7), 0.12, seed=902)
    hanging_hide(b, atlas, Place(0.0, 0.0, 0.0), (0.0, 0.0, top - 0.7), width=2.6, drop=3.0, region="hide", seed=903)
    return b


def build_corner_foundation(atlas):
    b = MeshBuilder()
    for k in range(6):
        a = 2 * math.pi * k / 6
        stake(b, atlas, CORNER_R * math.cos(a), CORNER_R * math.sin(a), 3.0, 0.22, seed=910 + k, region="split")
    b.post((0.0, 0.0, 0.0), 4.0, 0.48, 9, atlas.uv("post"), top_radius=0.4, cap=atlas.uv("log_ends"), seed=915)
    return b


def build_corner_ruin(atlas):
    b = MeshBuilder()
    from neolithic_art.lbk_parts import dome

    dome(b, atlas, "earth", 0.0, 0.0, CORNER_R - 0.2, CORNER_R - 0.2, BANK_TOP, seed=905, sides=16, stacks=4, lump=0.04)
    rng = np.random.RandomState(920)
    n = 18
    for k in range(n):
        a = 2 * math.pi * (k + rng.uniform(0.2, 0.8)) / n
        b.post(
            (CORNER_R * math.cos(a), CORNER_R * math.sin(a), 0.0),
            rng.uniform(0.5, 3.0),
            STAKE_RADIUS * 0.85,
            5,
            atlas.uv("charred"),
            top_radius=0.1,
            wobble=0.25,
            seed=921 + k,
        )
    b.post((0.0, 0.0, 0.0), 5.5, 0.46, 8, atlas.uv("charred"), top_radius=0.15, wobble=0.2, seed=940)
    log(b, atlas, (0.4, 0.3, 2.6), (4.6, 3.2, 0.3), 0.4, region="charred", seed=941, caps=False)
    b.prop_point("smoke", (0.0, 0.0, 3.0))
    b.prop_point("embers", (0.8, 0.5, 2.6))
    return b


def paint_corner(h, w):
    c = ground.canvas(h, w, 12.0, 12.0, seed=930, half_x=5.0, half_y=5.0, sharp=2.0, opacity=0.8)
    return c.done()


# ------------------------------------------------------------------ Screened gate


def build_gate(atlas):
    b = MeshBuilder()
    for side in (-1, 1):
        # The palisade on both sides, its ends turned outwards along the causeway (crab-claw): wings at full
        # height, the tall gate posts at their tips.
        palisade(
            b,
            atlas,
            [(side * GATE_LENGTH / 2, 0.0), (side * WING_X, 0.0), (side * WING_X, WING_Y)],
            seed=1000 + side,
        )
        b.post(
            (side * WING_X, WING_Y + 0.3, 0.0),
            HEIGHT + 3.0,
            0.48,
            9,
            atlas.uv("post"),
            top_radius=0.38,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=1003 + side,
        )
        bank(
            b,
            atlas,
            side * (WING_X + 0.6),
            side * GATE_LENGTH / 2,
            BANK,
            BANK_TOP,
            seed=1010 + side,
            ends=(side > 0, side < 0),
        )
        bank(
            b,
            atlas,
            side * (GATE_GAP + 2.6),
            side * (GATE_LENGTH / 2 - 1.6),
            (LIP[0], LIP[1], LIP[1] + 0.3, LIP[2]),
            1.4,
            seed=1012 + side,
        )
    b.prop_point("leaves", (0.0, 0.0, 0.0))  # not `root`: a variant's prop replaces the others at its point
    b.prop_point("garrisoned", (WING_X + 1.2, WING_Y + 0.5, 0.0))
    return b


# The hurdles of the passage: two leaves of wattle on stakes, each hung from the post at the foot of a wing
# and swinging out against it (crab-claw), skinned to one bone each and animated (no static swap: the
# leaves swing). The engine plays the gate's `gate_opening` and `gate_closing` (Gate.js, SelectAnimation,
# once, then held at the last frame) on the gate's props too, so the leaves are a prop of the gate at
# `leaves` with those animations, closed at rest.
LEAF_HEIGHT = 5.0
HINGE_X, HINGE_Y = WING_X - 0.5, 0.3  # the hinges (authoring frame), the leaves meet at x = 0 when closed
OPEN_ANGLE = 86.0  # degrees: swung out to lie along the wings
SWING_FRAMES, FRAME_MS = 46, 1000.0 / 30.0  # a swing of 1.5 s
LEAVES_MESH = "screened_gate_leaves"
LEAVES_ANIMATIONS = {"closed": "Idle", "opening": "gate_opening", "closing": "gate_closing"}


def gate_leaf(atlas, side: int) -> MeshBuilder:
    """One hurdle, closed: from the middle of the passage to its hinge at `side` * HINGE_X."""
    from neolithic_art.lbk_parts import wattle_fence

    b = MeshBuilder()
    wattle_fence(
        b, atlas, [(side * 0.04, HINGE_Y), (side * HINGE_X, HINGE_Y)], height=LEAF_HEIGHT, seed=1030 + side, weave=0.09
    )
    return b


def leaf_turn(side: int, angle: float) -> np.ndarray:
    """The turn of a leaf about its hinge (authoring frame), `angle` degrees open: its free end moves from the
    middle of the passage (toward -side * X) to the ditch side (+Y)."""
    a = math.radians(-side * angle)
    return np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])


def write_gate_leaves(out) -> None:
    """The skinned hurdles (meshes/skeletal/neolithic/screened_gate_leaves.pmd), their animations
    (animation/neolithic/gate/*.psa) and actor, written to the engine's formats (tools/pyrogenesis_files.py);
    the authoring frame is the gate's, turned by half a turn as structures.main turns every mesh."""
    atlas = lbk_atlas.new_atlas()  # UVs only: the atlas is painted by structures.main
    turn = np.array([[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])  # half a turn about the vertical
    sides = (-1, 1)
    arrays = []
    for side in sides:
        b = gate_leaf(atlas, side)
        b.rotate_z(math.pi)
        arrays.append(engine_mesh.bake(b))
    hinges = [engine_mesh.to_engine(turn @ np.array([side * HINGE_X, HINGE_Y, 0.0])) for side in sides]
    positions = np.concatenate([a[0] for a in arrays])
    faces, offset, bones = [], 0, []
    for bone, (p, _, _, t) in enumerate(arrays):
        faces.append(t + offset)
        offset += len(p)
        bones += [bone] * len(p)
    bones_of_vertex = np.full((offset, 4), 255, dtype=np.uint8)
    bones_of_vertex[:, 0] = bones
    weights = np.zeros((offset, 4))
    weights[:, 0] = 1.0
    identity = np.array([0.0, 0.0, 0.0, 1.0])
    model = pf.Model(
        4,
        positions,
        np.concatenate([a[1] for a in arrays]),
        np.concatenate([a[2] for a in arrays])[:, None, :],
        bones_of_vertex,
        weights,
        np.concatenate(faces),
        np.array(hinges),
        np.array([identity, identity]),
        [pf.PropPoint("root", 255, np.zeros(3), identity)],
    )
    mesh_path = out / "meshes/skeletal/neolithic" / f"{LEAVES_MESH}.pmd"
    mesh_path.parent.mkdir(parents=True, exist_ok=True)
    mesh_path.write_bytes(pf.write_pmd(model))
    print(f"[art] {LEAVES_MESH}: {len(positions)} vertices, 2 bones")

    def ease(t: float) -> float:
        return t * t * (3 - 2 * t)

    angles = {
        "closed": [0.0, 0.0],
        "opening": [OPEN_ANGLE * ease(f / (SWING_FRAMES - 1)) for f in range(SWING_FRAMES)],
        "closing": [OPEN_ANGLE * ease(1 - f / (SWING_FRAMES - 1)) for f in range(SWING_FRAMES)],
    }
    for name, frames in angles.items():
        translations = np.array([hinges for _ in frames])
        rotations = np.array(
            [[pf.quaternion(engine_mesh.rotation_to_engine(leaf_turn(side, a))) for side in sides] for a in frames]
        )
        path = out / "animation/neolithic/gate" / f"screened_gate_{name}.psa"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pf.write_psa(pf.Animation(f"screened_gate_{name}", FRAME_MS, translations, rotations)))
        print(f"[art] animation {path.name}: {len(frames)} frames")
    animations = "".join(
        f'        <animation file="neolithic/gate/screened_gate_{name}.dae" name="{state}" speed="100"/>\n'
        for name, state in LEAVES_ANIMATIONS.items()
    )
    actor = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!--\n"
        "  Hurdles of the Screened gate: two wattle leaves that swing out against the wings as the gate opens\n"
        "  (gate_opening) and back across the passage as it closes (gate_closing); closed at rest.\n"
        "  Generated by tools/blender/lbk_defences.py: edit the script, not this file.\n"
        "-->\n"
        '<actor version="1">\n'
        "  <castshadow/>\n"
        "  <group>\n"
        '    <variant frequency="1" name="base">\n'
        f"      <mesh>skeletal/neolithic/{LEAVES_MESH}.dae</mesh>\n"
        f"      <animations>\n{animations}      </animations>\n"
        "      <textures>\n"
        f'        <texture file="structural/neolithic/{lbk_atlas.NAME}.png" name="baseTex"/>\n'
        f'        <texture file="structural/neolithic/{lbk_atlas.NAME}_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        "  </group>\n"
        "  <material>player_trans_norm_spec.xml</material>\n"
        "</actor>\n"
    )
    path = out / "actors" / LEAVES
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(actor)
    print(f"[art] actor {LEAVES}")


def build_gate_foundation(atlas):
    b = MeshBuilder()
    for side in (-1, 1):
        for k in range(5):
            x = side * (WING_X + (GATE_LENGTH / 2 - WING_X) * k / 4)
            stake(b, atlas, x, 0.0, 4.6 if k % 2 == 0 else 2.4, 0.2, seed=1040 + 10 * side + k, region="split")
        stake(b, atlas, side * WING_X, WING_Y, 4.6, 0.2, seed=1048 + side, region="split")
        b.tube([(side * WING_X, 0.0, 1.8), (side * GATE_LENGTH / 2, 0.0, 1.8)], [0.04, 0.04], 4, atlas.uv("cord"))
        b.tube([(side * WING_X, 0.0, 1.8), (side * WING_X, WING_Y, 1.8)], [0.04, 0.04], 4, atlas.uv("cord"))
    woodstack(b, atlas, Place(0.0, -4.0, 0.0), length=4.4, rows=3, radius=0.3, seed=1050)
    return b


def build_gate_ruin(atlas):
    b = MeshBuilder()
    for side in (-1, 1):
        lo, hi = sorted((side * (WING_X + 0.3), side * (GATE_LENGTH / 2 - 0.3)))
        burnt_palisade(b, atlas, lo, hi, seed=1060 + side)
        bank(
            b,
            atlas,
            side * (WING_X + 0.6),
            side * GATE_LENGTH / 2,
            BANK,
            BANK_TOP,
            seed=1010 + side,
            ends=(side > 0, side < 0),
        )
        b.post(
            (side * WING_X, WING_Y + 0.3, 0.0),
            3.4,
            0.46,
            8,
            atlas.uv("charred"),
            top_radius=0.15,
            wobble=0.2,
            seed=1070 + side,
        )
    b.prop_point("smoke", (WING_X + 4.0, 0.0, 1.0))
    b.prop_point("embers", (-WING_X - 6.0, 0.0, 0.5))
    return b


# ------------------------------------------------------------------ the structure

GROUNDS = {
    name: Ground(f"{name}_ground", length + 2.0, DEPTH, paint_ditch(length), pixels_per_metre=18.0)
    for name, length in PIECES.items()
}
GROUNDS |= {
    f"{name}_rubble": Ground(f"{name}_rubble_ground", length + 2.0, DEPTH, paint_ditch(length, scorch=True), 12.0)
    for name, length in PIECES.items()
}
GROUNDS["corner_post"] = Ground("corner_post_ground", 12.0, 12.0, paint_corner, pixels_per_metre=24.0)
GROUNDS["screened_gate"] = Ground(
    "screened_gate_ground", GATE_LENGTH + 2.0, DEPTH, paint_ditch(GATE_LENGTH, GATE_GAP), pixels_per_metre=18.0
)
GROUNDS["screened_gate_rubble"] = Ground(
    "screened_gate_rubble_ground", GATE_LENGTH + 2.0, DEPTH, paint_ditch(GATE_LENGTH, GATE_GAP, scorch=True), 12.0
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
            comment=f"Ditch and palisade, a piece of {length:.0f} m: oak stakes, the defenders' bank, the V-ditch.",
        ),
        Actor(
            f"fndn_{name}",
            f"fndn_{name}",
            kind="foundation",
            ground=GROUNDS[name],
            comment="Foundation of a piece of Ditch and palisade.",
        ),
        Actor(
            f"{name}_rubble",
            f"{name}_rubble",
            kind="rubble",
            ground=GROUNDS[f"{name}_rubble"],
            comment="Burnt ruin of a piece of Ditch and palisade: charred stakes, the banks and the ditch left.",
        ),
    ]
    MESHES |= {
        name: build_piece(length),
        f"fndn_{name}": build_piece_foundation(length),
        f"{name}_rubble": build_piece_ruin(length),
    }

LEAVES = "structures/neolithic/screened_gate_leaves.xml"
ACTORS += [
    Actor(
        "ditch_post",
        "ditch_post",
        ground=GROUNDS["corner_post"],
        destruction="small",
        garrison=False,
        comment="Corner post of the Ditch and palisade: a ring of stakes round an earth platform and a tall post.",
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
        garrison=False,  # no garrison: Bowmen stand on its bank (turret points), seen
        comment=(
            "Screened gate: the palisade turned outwards on both sides of the passage (crab-claw), wattle hurdles"
            " that swing open."
        ),
        props=[(LEAVES, "leaves")],
    ),
    Actor(
        "fndn_screened_gate",
        "fndn_screened_gate",
        kind="foundation",
        ground=GROUNDS["screened_gate"],
        comment="Foundation of the Screened gate.",
    ),
    Actor(
        "screened_gate_rubble",
        "screened_gate_rubble",
        kind="rubble",
        ground=GROUNDS["screened_gate_rubble"],
        comment="Burnt ruin of the Screened gate.",
    ),
]
MESHES |= {
    "ditch_post": build_corner,
    "fndn_ditch_post": build_corner_foundation,
    "ditch_post_rubble": build_corner_ruin,
    "screened_gate": build_gate,
    "fndn_screened_gate": build_gate_foundation,
    "screened_gate_rubble": build_gate_ruin,
}

STRUCTURE = Structure("defences", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)

if __name__ == "__main__":
    main(STRUCTURE)
    write_gate_leaves(parse_args().out)
