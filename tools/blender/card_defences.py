"""The earthworks and hurdles of the Cardial: the Hurdle palisade (long, medium and short pieces, the post and the
gate with its swinging hurdles) and the Gathering Ditches (the wonder), each with its foundation, its burnt ruin
and its ground decal.

    blender -b --factory-startup --python tools/blender/card_defences.py -- --out mod/art

Archaeology (docs/research/cardial.md, section 3; design docs/civs/cardial.md, sections 4, 9 and 14): no
palisade or wall is documented for Cardial villages; at Mas d'Is a succession of monumental ditches (the
concentric Ditch 4, c. 5050 BC) is read as \"an element of social aggregation\", not defence, and structures of
the Epicardial period there are read as palisades. The palisade of hurdles between posts, and the gathering
ground inside the ditches (hearths, pits, pots, two tall poles at the way in) are reconstructions.

Footprints (templates): palisade pieces 15, 10 and 5 x 3 m (0 A.D.'s palisade lengths), the post 5 x 5 m, the
gate 15 x 3 m with a passage of 10 m; Gathering Ditches a circle of 20 m radius.
"""

import math
import os
import sys

import numpy as np


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # tools/, for pyrogenesis_files

import pyrogenesis_files as pf
from neolithic_art import card_atlas, engine_mesh
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.card_parts import canvas, coiled_basket, goods_mat, hurdles, shells, tall_pole
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import dome, hearth, log, ruin, stake, stones
from neolithic_art.structures import Actor, Ground, Structure, main, parse_args
from neolithic_art.texture import mix, smoothstep


HEIGHT = 4.4  # the hurdles; the posts stand higher
POST_H = 5.8
PIECES = {"palisade_long": 14.0, "palisade_medium": 9.0, "palisade_short": 4.0}
DEPTH = 3.0


def palisade(b, atlas, x0, x1, seed=0, gap=None):
    """Hurdles between stout posts along X at y = 0, braced on the inner side (-Y) every other post. `gap`
    (x_lo, x_hi) leaves a passage."""
    spans = [(x0, x1)] if gap is None else [(x0, gap[0]), (gap[1], x1)]
    for k, (a, c) in enumerate(spans):
        if c - a < 0.5:
            continue
        hurdles(b, atlas, [(a, 0.0), (c, 0.0)], height=HEIGHT, panel=2.3, seed=seed + 10 * k)
        n = max(1, round((c - a) / 2.3))
        for j in range(n + 1):
            x = a + (c - a) * j / n
            b.post(
                (x, -0.05, 0.0),
                POST_H + 0.3 * math.sin(j * 2.1 + seed),
                0.22,
                8,
                atlas.uv("post"),
                top_radius=0.17,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 20 * k + j,
            )
            if j % 2 == 1:
                log(b, atlas, (x, -2.0, 0.0), (x, -0.25, POST_H * 0.62), 0.1, seed=seed + 40 + j)


def paint_strip(length, scorch=False):
    def paint(h, w):
        c = canvas(
            h,
            w,
            length + 2.0,
            DEPTH + 1.0,
            seed=3700 + round(length),
            half_x=length / 2 + 0.6,
            half_y=1.4,
            sharp=3.0,
            opacity=0.8,
        )
        if scorch:
            ground.ash(c, [(x, 0.0, 1.6) for x in np.linspace(-length / 2, length / 2, max(2, round(length / 3)))])
        return c.done()

    return paint


def build_piece(length):
    def build(atlas):
        b = MeshBuilder()
        palisade(b, atlas, -length / 2, length / 2, seed=3710 + round(length))
        return b

    return build


def build_piece_foundation(length):
    def build(atlas):
        b = MeshBuilder()
        n = max(1, round(length / 2.3))
        for j in range(n + 1):
            x = -length / 2 + length * j / n
            stake(b, atlas, x, 0.0, POST_H if j % 2 == 0 else 2.0, 0.2, seed=3720 + j)
        b.tube([(-length / 2, 0.0, 1.6), (length / 2, 0.0, 1.6)], [0.04, 0.04], 4, atlas.uv("cord"))
        for k in range(min(3, n)):  # hurdles stacked ready
            b.box(
                (-length / 4 - 1.1, -1.6 + 0.2 * k, 0.0),
                (-length / 4 + 1.1, -1.42 + 0.2 * k, 2.2),
                atlas.uv("wattle", 0.0, 0.1, 0.5, 0.9),
            )
        return b

    return build


def burnt_line(b, atlas, x0, x1, seed=0):
    """What a fire leaves of hurdles and posts along X: charred stumps, burnt hurdles fallen flat."""
    rng = np.random.RandomState(seed)
    n = max(1, round((x1 - x0) / 2.3))
    for j in range(n + 1):
        x = x0 + (x1 - x0) * j / n
        b.post(
            (x, 0.0, 0.0),
            rng.uniform(0.6, 2.6),
            0.22,
            7,
            atlas.uv("charred"),
            top_radius=0.1,
            wobble=0.25,
            seed=seed + j,
        )
    for j in range(n):
        xa = x0 + (x1 - x0) * (j + 0.1) / n
        xb = x0 + (x1 - x0) * (j + 0.9) / n
        side = 1 if j % 2 else -1
        b.quad(
            (xa, 0.2 * side, 0.12),
            (xb, 0.2 * side, 0.1),
            (xb, side * 2.6, 0.06),
            (xa, side * 2.4, 0.08),
            atlas.uv("charred"),
            outward_from=(0.0, 0.0, -5.0),
        )
    b.prop_point("smoke", ((x0 + x1) / 2, 0.0, 1.0))
    b.prop_point("embers", ((x0 + x1) / 2 + (x1 - x0) * 0.2, 0.3, 0.4))


def build_piece_ruin(length):
    def build(atlas):
        b = MeshBuilder()
        burnt_line(b, atlas, -length / 2, length / 2, seed=3730 + round(length))
        return b

    return build


# ------------------------------------------------------------------ the post (5 x 5 m)


def build_tower(atlas):
    b = MeshBuilder()
    ring = [(1.8 * math.cos(2 * math.pi * k / 6 + 0.3), 1.8 * math.sin(2 * math.pi * k / 6 + 0.3)) for k in range(6)]
    hurdles(b, atlas, ring, height=HEIGHT, panel=1.9, seed=3740, closed=True)
    for k, (x, y) in enumerate(ring):
        b.post(
            (x, y, 0.0),
            POST_H,
            0.2,
            8,
            atlas.uv("post"),
            top_radius=0.16,
            cap=atlas.uv("log_ends"),
            wobble=0.12,
            seed=3741 + k,
        )
    b.post(
        (0.0, 0.0, 0.0),
        8.4,
        0.28,
        8,
        atlas.uv("post"),
        top_radius=0.2,
        cap=atlas.uv("log_ends"),
        wobble=0.08,
        seed=3750,
    )
    u0, v0, u1, v1 = atlas.uv("hide", 0.05, 0.05, 0.95, 0.95)

    def flag(s, t):
        return 0.1 + 2.2 * s, 0.15 * math.sin(math.pi * s * 2), 8.2 - t * 1.8 * (1 - 0.3 * s)

    b.grid(flag, 4, 2, (u0, v0, u1, v1))
    b.grid(flag, 4, 2, (u0, v0, u1, v1), flip=True)
    return b


def build_tower_foundation(atlas):
    b = MeshBuilder()
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        stake(b, atlas, 1.8 * math.cos(a), 1.8 * math.sin(a), POST_H if k % 2 else 1.8, 0.2, seed=3760 + k)
    return b


def build_tower_ruin(atlas):
    b = MeshBuilder()
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        b.post(
            (1.8 * math.cos(a), 1.8 * math.sin(a), 0.0),
            0.8 + 0.6 * (k % 3),
            0.2,
            7,
            atlas.uv("charred"),
            top_radius=0.1,
            wobble=0.25,
            seed=3770 + k,
        )
    b.post((0.0, 0.0, 0.0), 3.2, 0.28, 7, atlas.uv("charred"), top_radius=0.12, wobble=0.25, seed=3777)
    dome(b, atlas, "charred", 0.0, 0.0, 1.6, 1.6, 0.4, seed=3778)
    b.prop_point("smoke", (0.0, 0.0, 1.0))
    b.prop_point("embers", (0.6, 0.3, 0.4))
    return b


def paint_tower_ground(h, w):
    c = canvas(h, w, 6.0, 6.0, seed=3780, half_x=2.6, half_y=2.6, sharp=2.0, opacity=0.8)
    return c.done()


# ------------------------------------------------------------------ the gate (15 x 3 m, a passage of 10 m)

GATE_LENGTH, GATE_HALF = 14.0, 5.0
HINGE_X = GATE_HALF - 0.15
LEAF_HEIGHT = 4.0
OPEN_ANGLE = 84.0
SWING_FRAMES, FRAME_MS = 46, 1000.0 / 30.0
LEAVES_MESH = "card_palisade_gate_leaves"
LEAVES = "structures/neolithic/card/palisade_gate_leaves.xml"
LEAVES_ANIMATIONS = {"closed": "Idle", "opening": "gate_opening", "closing": "gate_closing"}


def build_gate(atlas):
    b = MeshBuilder()
    palisade(b, atlas, -GATE_LENGTH / 2, GATE_LENGTH / 2, seed=3800, gap=(-GATE_HALF - 0.3, GATE_HALF + 0.3))
    for side in (-1, 1):
        b.post(
            (side * (GATE_HALF + 0.1), 0.0, 0.0),
            7.4,
            0.32,
            9,
            atlas.uv("post"),
            top_radius=0.26,
            cap=atlas.uv("log_ends"),
            wobble=0.08,
            seed=3801 + side,
        )
    log(b, atlas, (-GATE_HALF - 0.6, 0.0, 7.0), (GATE_HALF + 0.6, 0.0, 7.2), 0.16, seed=3804)
    tall = MeshBuilder()  # a painted hide hung from the lintel, over the passage
    u0, v0, u1, v1 = atlas.uv("hide", 0.05, 0.05, 0.95, 0.95)

    def hide(s, t):
        return -1.2 + 2.4 * s, 0.25 + 0.1 * math.sin(math.pi * s), 6.9 - t * 1.4 * (1 - 0.25 * abs(2 * s - 1))

    tall.grid(hide, 4, 2, (u0, v0, u1, v1))
    tall.grid(hide, 4, 2, (u0, v0, u1, v1), flip=True)
    b.extend(tall)
    b.prop_point("leaves", (0.0, 0.0, 0.0))  # not `root`: a variant's prop replaces the others at its point
    return b


def gate_leaf(atlas, side):
    """One hurdle leaf, closed: from the middle of the passage to its hinge at `side` * HINGE_X."""
    from neolithic_art.lbk_parts import wattle_fence

    b = MeshBuilder()
    wattle_fence(
        b, atlas, [(side * 0.05, 0.25), (side * HINGE_X, 0.25)], height=LEAF_HEIGHT, seed=3810 + side, weave=0.08
    )
    return b


def leaf_turn(side, angle):
    """The turn of a leaf about its hinge (authoring frame), `angle` degrees open toward -Y (the inside)."""
    a = math.radians(side * angle)
    return np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])


def write_gate_leaves(out):
    """The skinned hurdles of the gate (meshes/skeletal/neolithic/card_palisade_gate_leaves.pmd), their animations
    and actor, written in the engine's formats as the Linear Pottery Screened gate's (tools/blender/lbk_defences.py)."""
    atlas = card_atlas.new_atlas()  # UVs only
    turn = np.array([[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]])
    sides = (-1, 1)
    arrays = []
    for side in sides:
        b = gate_leaf(atlas, side)
        b.rotate_z(math.pi)
        arrays.append(engine_mesh.bake(b))
    hinges = [engine_mesh.to_engine(turn @ np.array([side * HINGE_X, 0.25, 0.0])) for side in sides]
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

    def ease(t):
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
        path = out / "animation/neolithic/gate" / f"card_palisade_gate_{name}.psa"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pf.write_psa(pf.Animation(f"card_palisade_gate_{name}", FRAME_MS, translations, rotations)))
        print(f"[art] animation {path.name}: {len(frames)} frames")
    animations = "".join(
        f'        <animation file="neolithic/gate/card_palisade_gate_{name}.dae" name="{state}" speed="100"/>\n'
        for name, state in LEAVES_ANIMATIONS.items()
    )
    actor = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!--\n"
        "  Hurdles of the Cardial palisade gate: two woven leaves that swing inwards as the gate opens\n"
        "  (gate_opening) and back across the passage as it closes (gate_closing); closed at rest.\n"
        "  Generated by tools/blender/card_defences.py: edit the script, not this file.\n"
        "-->\n"
        '<actor version="1">\n'
        "  <castshadow/>\n"
        "  <group>\n"
        '    <variant frequency="1" name="base">\n'
        f"      <mesh>skeletal/neolithic/{LEAVES_MESH}.dae</mesh>\n"
        f"      <animations>\n{animations}      </animations>\n"
        "      <textures>\n"
        f'        <texture file="structural/neolithic/{card_atlas.NAME}.png" name="baseTex"/>\n'
        f'        <texture file="structural/neolithic/{card_atlas.NAME}_norm.png" name="normTex"/>\n'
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
        stake(b, atlas, side * (GATE_HALF + 0.1), 0.0, 5.0, 0.3, seed=3820 + side)
        stake(b, atlas, side * GATE_LENGTH / 2, 0.0, 2.0, 0.2, seed=3823 + side)
        b.tube([(side * GATE_HALF, 0.0, 1.6), (side * GATE_LENGTH / 2, 0.0, 1.6)], [0.04, 0.04], 4, atlas.uv("cord"))
    for k in range(3):
        b.box((-2.4, -1.8 + 0.2 * k, 0.0), (2.4, -1.62 + 0.2 * k, 2.2), atlas.uv("wattle", 0.0, 0.1, 0.5, 0.9))
    return b


def build_gate_ruin(atlas):
    b = MeshBuilder()
    for side in (-1, 1):
        lo, hi = sorted((side * GATE_HALF, side * GATE_LENGTH / 2))
        burnt_line(b, atlas, lo, hi, seed=3830 + side)
        b.post(
            (side * (GATE_HALF + 0.1), 0.0, 0.0),
            3.0,
            0.3,
            8,
            atlas.uv("charred"),
            top_radius=0.12,
            wobble=0.2,
            seed=3835 + side,
        )
    b.prop_point("smoke", (GATE_HALF + 1.0, 0.0, 1.0))
    b.prop_point("embers", (-GATE_HALF - 1.0, 0.0, 0.5))
    return b


# ------------------------------------------------------------------ Gathering Ditches (radius 20 m)

RINGS = [(16.6, 2.6, 2.0), (9.8, 2.2, 1.7)]  # (radius of the ditch, its width, the height of the bank inside it)
CAUSEWAYS = [
    math.pi / 2,
    math.pi / 2 + 2.2,
    math.pi / 2 - 2.3,
]  # angles (from +X) of the ways in; the first at the front


def _in_gap(angle, half):
    return any(abs(math.atan2(math.sin(angle - c), math.cos(angle - c))) < half for c in CAUSEWAYS)


def bank_ring(b, atlas, radius, width, height, gap_half, seed=0):
    """A bank of the ditch's spoil, turfed over, running round inside the ditch, cut at the causeways, its ends
    rounded."""
    n = 72
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        if _in_gap((a0 + a1) / 2, gap_half):
            continue

        def end_taper(a):
            d = min(abs(math.atan2(math.sin(a - c), math.cos(a - c))) for c in CAUSEWAYS) - gap_half
            return min(1.0, max(0.12, d / 0.12))

        def p(a, t):
            r = radius - width * 0.9 - width * 1.6 * t
            lump = 1 + 0.12 * float(smooth_noise(math.cos(a) * 4, math.sin(a) * 4, seed=seed))
            z = height * math.sin(math.pi * t) ** 0.7 * end_taper(a) * lump
            return r * math.cos(a), r * math.sin(a), z

        for j in range(4):
            t0, t1 = j / 4, (j + 1) / 4
            u0, v0, u1, v1 = atlas.uv("earth", (i % 6) / 6, t0, (i % 6 + 1) / 6, t1)
            b.polygon(
                [p(a0, t0), p(a1, t0), p(a1, t1), p(a0, t1)],
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                outward_from=(0.0, 0.0, -20.0),
                smooth=("bank", radius),
            )


def ditches(b, atlas, done=1.0, seed=0):
    for k, (radius, width, height) in enumerate(RINGS):
        bank_ring(b, atlas, radius, width, height * done, 0.11 if k == 0 else 0.19, seed=seed + k)


def build_wonder(atlas):
    b = MeshBuilder()
    ditches(b, atlas, seed=3900)
    hearth(b, atlas, 0.0, 0.0, radius=1.6, seed=3910)
    for k, a in enumerate((0.4, 2.4, 4.4)):  # lesser fires round the great one
        hearth(b, atlas, 4.6 * math.cos(a), 4.6 * math.sin(a), radius=0.8, seed=3911 + k)
    for k in range(6):  # mats and pots of the feast
        a = 2 * math.pi * k / 6 + 0.9
        goods_mat(
            b,
            atlas,
            Place(3.0 * math.cos(a), 3.0 * math.sin(a), a),
            2.0,
            1.4,
            "pots" if k % 2 else "shell",
            seed=3920 + 7 * k,
        )
    for k, a in enumerate((1.3, 3.5, 5.6)):
        coiled_basket(b, atlas, 6.2 * math.cos(a), 6.2 * math.sin(a), seed=3970 + k)
    for side in (-1, 1):  # two tall poles at the way in
        a = CAUSEWAYS[0] + side * 0.16
        tall_pole(b, atlas, 18.2 * math.cos(a), 18.2 * math.sin(a), height=13.5, seed=3980 + side)
    stones(b, atlas, -5.4, -4.0, 1.0, 9, 0.3, "stones", seed=3990, height=0.5)
    b.prop_point("smoke", (0.0, 0.0, 0.6))
    b.prop_point("garrisoned", (2.6, 18.6, 0.0))
    return b


def build_wonder_foundation(atlas):
    b = MeshBuilder()
    ditches(b, atlas, done=0.35, seed=3900)
    for k in range(12):  # the rings pegged out
        a = 2 * math.pi * k / 12
        stake(b, atlas, 17.6 * math.cos(a), 17.6 * math.sin(a), 1.8, 0.12, seed=4000 + k)
    for k in range(3):
        coiled_basket(b, atlas, 2.0 * k - 2.0, -2.0, radius=0.5, fill="earth", seed=4020 + k)
    return b


def build_wonder_ruin(atlas):
    b = MeshBuilder()
    ditches(b, atlas, done=0.8, seed=3900)
    ruin(
        b,
        atlas,
        [(-3.0, -3.0, 3.0, 3.0)],
        [(18.2 * math.cos(CAUSEWAYS[0] + s * 0.16), 18.2 * math.sin(CAUSEWAYS[0] + s * 0.16)) for s in (-1, 1)],
        seed=4030,
        heap_height=0.5,
    )
    return b


def paint_wonder_ground(h, w):
    size = 41.0
    c = canvas(h, w, size, size, seed=4040, half_x=19.6, half_y=19.6, sharp=2.0, opacity=0.9)
    r = np.hypot(c.x, c.y)
    angle = np.arctan2(c.y, c.x)
    for k, (radius, width, _height) in enumerate(RINGS):
        gap_half = 0.11 if k == 0 else 0.19
        cut = np.zeros_like(r)
        for cw in CAUSEWAYS:
            cut = np.maximum(cut, (np.abs(np.arctan2(np.sin(angle - cw), np.cos(angle - cw))) < gap_half).astype(float))
        ditch = smoothstep(width / 2, width / 2 - 0.5, np.abs(r - radius + (c.noise(2.2, 30 + k) - 0.5) * 0.8)) * (
            1 - cut
        )
        floor = smoothstep(width / 2 - 0.4, 0.0, np.abs(r - radius))
        c.rgb = mix(
            c.rgb, mix(np.array([0.36, 0.24, 0.17]), np.array([0.2, 0.15, 0.12]), floor[..., None]), ditch[..., None]
        )
        c.height = c.height - ditch * 8.0
        c.alpha = np.maximum(c.alpha, ditch)
    ground.ash(c, [(0.0, 0.0, 2.6)] + [(4.6 * math.cos(a), 4.6 * math.sin(a), 1.1) for a in (0.4, 2.4, 4.4)])
    ground.pits(c, [(6.6, -3.0, 0.9, 1.1), (-6.4, 2.8, 1.0, 0.8), (-2.0, 6.8, 0.8, 0.8)], depth=5.0)
    shells(c, [(0.0, 0.0, 6.0)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    name: Ground(f"card_{name}_ground", length + 2.0, DEPTH + 1.0, paint_strip(length), pixels_per_metre=16.0)
    for name, length in PIECES.items()
}
GROUNDS |= {
    f"{name}_rubble": Ground(f"card_{name}_rubble_ground", length + 2.0, DEPTH + 1.0, paint_strip(length, True), 12.0)
    for name, length in PIECES.items()
}
GROUNDS["palisade_tower"] = Ground("card_palisade_tower_ground", 6.0, 6.0, paint_tower_ground)
GROUNDS["palisade_gate"] = Ground(
    "card_palisade_gate_ground", GATE_LENGTH + 2.0, DEPTH + 1.0, paint_strip(GATE_LENGTH), pixels_per_metre=16.0
)
GROUNDS["palisade_gate_rubble"] = Ground(
    "card_palisade_gate_rubble_ground", GATE_LENGTH + 2.0, DEPTH + 1.0, paint_strip(GATE_LENGTH, True), 12.0
)
GROUNDS["wonder"] = Ground("card_wonder_ground", 41.0, 41.0, paint_wonder_ground, pixels_per_metre=16.0)

ACTORS = []
MESHES = {}
for name, length in PIECES.items():
    ACTORS += [
        Actor(
            f"card/{name}",
            f"card_{name}",
            ground=GROUNDS[name],
            destruction="medium",
            garrison=False,
            comment=f"Hurdle palisade, a piece of {length:.0f} m: woven hurdles between stout posts, braced inside.",
        ),
        Actor(
            f"card/fndn_{name}",
            f"card_fndn_{name}",
            kind="foundation",
            ground=GROUNDS[name],
            comment="Foundation of a piece of Hurdle palisade.",
        ),
        Actor(
            f"card/{name}_rubble",
            f"card_{name}_rubble",
            kind="rubble",
            ground=GROUNDS[f"{name}_rubble"],
            comment="Burnt ruin of a piece of Hurdle palisade.",
        ),
    ]
    MESHES |= {
        f"card_{name}": build_piece(length),
        f"card_fndn_{name}": build_piece_foundation(length),
        f"card_{name}_rubble": build_piece_ruin(length),
    }
ACTORS += [
    Actor(
        "card/palisade_tower",
        "card_palisade_tower",
        ground=GROUNDS["palisade_tower"],
        destruction="small",
        garrison=False,
        comment="Palisade post: a ring of hurdles round a tall post with a painted hide.",
    ),
    Actor(
        "card/fndn_palisade_tower",
        "card_fndn_palisade_tower",
        kind="foundation",
        ground=GROUNDS["palisade_tower"],
        comment="Foundation of a Palisade post.",
    ),
    Actor(
        "card/palisade_tower_rubble",
        "card_palisade_tower_rubble",
        kind="rubble",
        comment="Burnt ruin of a Palisade post.",
    ),
    Actor(
        "card/palisade_gate",
        "card_palisade_gate",
        ground=GROUNDS["palisade_gate"],
        destruction="medium",
        garrison=False,
        comment="Palisade gate: two tall posts and a lintel with a painted hide, woven hurdles that swing open.",
        props=[(LEAVES, "leaves")],
    ),
    Actor(
        "card/fndn_palisade_gate",
        "card_fndn_palisade_gate",
        kind="foundation",
        ground=GROUNDS["palisade_gate"],
        comment="Foundation of the Palisade gate.",
    ),
    Actor(
        "card/palisade_gate_rubble",
        "card_palisade_gate_rubble",
        kind="rubble",
        ground=GROUNDS["palisade_gate_rubble"],
        comment="Burnt ruin of the Palisade gate.",
    ),
    Actor(
        "card/wonder",
        "card_wonder",
        ground=GROUNDS["wonder"],
        destruction="large",
        comment=(
            "Gathering Ditches (Mas d'Is): two concentric ditches with their banks round a gathering ground of hearths"
            " and feasts."
        ),
        props=[("particle/smoke_light.xml", "smoke")],
    ),
    Actor(
        "card/fndn_wonder",
        "card_fndn_wonder",
        kind="foundation",
        ground=GROUNDS["wonder"],
        comment="Foundation of the Gathering Ditches.",
    ),
    Actor("card/wonder_rubble", "card_wonder_rubble", kind="rubble", comment="Burnt ruin of the Gathering Ditches."),
]
MESHES |= {
    "card_palisade_tower": build_tower,
    "card_fndn_palisade_tower": build_tower_foundation,
    "card_palisade_tower_rubble": build_tower_ruin,
    "card_palisade_gate": build_gate,
    "card_fndn_palisade_gate": build_gate_foundation,
    "card_palisade_gate_rubble": build_gate_ruin,
    "card_wonder": build_wonder,
    "card_fndn_wonder": build_wonder_foundation,
    "card_wonder_rubble": build_wonder_ruin,
}

STRUCTURE = Structure("card_defences", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=card_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
    write_gate_leaves(parse_args().out)
