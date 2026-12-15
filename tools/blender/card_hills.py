"""The flocks and the hills of the Cardial: the Hurdle fold, the Rock shelter, the Cave sanctuary and the Lookout
post, each with its foundation, its burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/card_hills.py -- --out mod/art

Archaeology (docs/research/cardial.md; design docs/civs/cardial.md, sections 4, 13 and 14):
- Caves and rock shelters served as dwellings, collective tombs, sheepfolds and seasonal herding or hunting
  places (section 3); the building is a shelter closed by hurdles (design H9), the hurdles a hypothesis.
- Cova de l'Or and Cova de la Sarsa: caves with burials, cereal stores and figured pots read as ritual places,
  tied to the Macroschematic rock art of large human figures with raised arms (section 9). The sanctuary as a
  building is a hypothesis (design H10); its paintings follow the double-Y figures of that art.
- Sheep and goats first (section 5); folds of hurdles are a hypothesis, as is the Lookout post (no tower is
  attested, section 3; design H15).

Footprints (templates): Hurdle fold 18 x 18 m; Rock shelter 13 x 13 m; Cave sanctuary 24 x 22 m; Lookout post
12 x 12 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import card_atlas
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place, _blob
from neolithic_art.card_parts import (
    _tiled,
    awning,
    boulder,
    canvas,
    coiled_basket,
    hurdles,
    ochre_stain,
    rock_mass,
    scrub,
    vessel,
)
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import dome, hay_heap, hearth, log, ruin, site, stake, stones
from neolithic_art.structures import Actor, Ground, Structure, main


def dung(c, spots, strength=0.6):
    ground.stain(c, spots, "#3E3326", strength)


def trough(b, atlas, x, y, length=2.6, angle=0.0, seed=0):
    """A hollowed log for water."""
    dx, dy = math.cos(angle), math.sin(angle)
    log(
        b,
        atlas,
        (x - dx * length / 2, y - dy * length / 2, 0.32),
        (x + dx * length / 2, y + dy * length / 2, 0.32),
        0.34,
        seed=seed,
    )
    b.quad(
        (x - dx * (length / 2 - 0.2) - dy * 0.2, y - dy * (length / 2 - 0.2) + dx * 0.2, 0.67),
        (x + dx * (length / 2 - 0.2) - dy * 0.2, y + dy * (length / 2 - 0.2) + dx * 0.2, 0.67),
        (x + dx * (length / 2 - 0.2) + dy * 0.2, y + dy * (length / 2 - 0.2) - dx * 0.2, 0.67),
        (x - dx * (length / 2 - 0.2) + dy * 0.2, y - dy * (length / 2 - 0.2) - dx * 0.2, 0.67),
        atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
    )


# ------------------------------------------------------------------ Hurdle fold (18 x 18 m)

FOLD_R = 7.4


def fold_ring(n=12):
    """The fold's plan: a rounded ring of hurdles, open at the front (+Y)."""
    pts = []
    for k in range(n + 1):
        a = math.pi / 2 + 0.34 + (2 * math.pi - 0.68) * k / n
        pts.append((FOLD_R * math.cos(a), FOLD_R * math.sin(a)))
    return pts


def build_fold(atlas):
    b = MeshBuilder()
    hurdles(b, atlas, fold_ring(), height=2.4, panel=2.4, seed=3001)
    # The gate: a hurdle swung open against the ring.
    gx, gy = FOLD_R * math.cos(math.pi / 2 + 0.34), FOLD_R * math.sin(math.pi / 2 + 0.34)
    hurdles(b, atlas, [(gx, gy), (gx - 0.6, gy + 2.3)], height=2.3, panel=2.4, seed=3002)
    awning(b, atlas, Place(0.0, -4.4, 0.0), 6.4, 3.4, front=4.0, back=3.0, seed=3003)
    hay_heap(b, atlas, -2.0, -4.6, r=1.3, h=1.1, seed=3004)
    hay_heap(b, atlas, 1.4, -4.8, r=1.0, h=0.9, seed=3005)
    trough(b, atlas, 3.6, 0.6, angle=1.2, seed=3006)
    coiled_basket(b, atlas, -4.4, 0.4, radius=0.5, fill="hay", seed=3007)
    vessel(b, atlas, 4.6, -3.0, "jar", seed=60)  # the milk jar (goat-milk residues, section 5)
    b.prop_point("garrisoned", (5.8, 5.8, 0.0))
    return b


def build_fold_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y) in enumerate(fold_ring(18)):
        if k % 2 == 0:
            stake(b, atlas, x, y, 2.6, 0.1, seed=3010 + k)
    for k in range(4):  # hurdles stacked ready
        b.box((-3.2 + 0.0, -1.0 + 0.18 * k, 0.0), (0.0, -0.9 + 0.18 * k, 2.2), atlas.uv("wattle", 0.0, 0.1, 0.5, 0.9))
    return b


def build_fold_ruin(atlas):
    b = MeshBuilder()
    pts = fold_ring(10)
    ruin(
        b,
        atlas,
        [(-3.2, -6.1, 3.2, -2.7)],
        [(x, y) for k, (x, y) in enumerate(pts) if k % 2 == 0],
        seed=3020,
        heap_height=0.6,
    )
    for k in range(5):
        a = k * 1.3
        log(
            b,
            atlas,
            (5.0 * math.cos(a), 5.0 * math.sin(a), 0.15),
            (6.2 * math.cos(a + 0.3), 6.2 * math.sin(a + 0.3), 0.25),
            0.2,
            region="charred",
            seed=3030 + k,
        )
    return b


def paint_fold_ground(h, w):
    c = canvas(h, w, 18.0, 18.0, seed=3040, half_x=8.2, half_y=8.2, sharp=2.0)
    dung(c, [(0.0, -1.0, 6.4)], 0.55)
    ground.debris(c, [(-0.4, -4.6, 3.0)], colour="#B8A66C", density=0.84)  # trampled hay
    return c.done()


# ------------------------------------------------------------------ Rock shelter (13 x 13 m)


def shelter_rock(b, atlas, seed=0):
    rock_mass(b, atlas, 0.0, -3.6, 6.4, 3.0, 8.4, seed=seed, beds=5, taper=0.3)  # the back of the overhang
    # The brow, overhanging the floor.
    rock_mass(b, atlas, 0.2, -1.4, 6.0, 3.6, 1.8, seed=seed + 1, z=6.0, beds=1, taper=0.08, underside=True)
    rock_mass(b, atlas, -5.4, 0.4, 2.0, 2.2, 3.4, seed=seed + 2, beds=2, sides=11)
    boulder(b, atlas, 5.2, 1.0, 1.4, seed=seed + 3)
    for k, (x, y, r, zz) in enumerate(
        (
            (-2.6, -3.8, 1.3, 8.4),
            (2.2, -4.4, 1.0, 8.4),
            (3.2, -0.6, 0.8, 7.8),
            (-5.2, 0.2, 0.9, 3.4),
            (-1.0, 0.4, 0.7, 7.8),
        )
    ):
        scrub(b, atlas, x, y, r, z=zz, seed=seed + 40 + k)


def build_rock_shelter(atlas):
    b = MeshBuilder()
    shelter_rock(b, atlas, seed=3101)
    hurdles(b, atlas, [(-4.4, 2.6), (-0.6, 3.0)], height=2.6, panel=1.9, seed=3102)
    hurdles(b, atlas, [(1.4, 3.0), (4.2, 2.4)], height=2.6, panel=1.9, seed=3103)
    hearth(b, atlas, 0.4, 0.4, radius=0.8, seed=3104)
    hay_heap(b, atlas, -2.6, -0.6, r=1.1, h=0.8, seed=3105)
    for k, (x, y, kind) in enumerate([(2.6, -0.4, "jar"), (3.2, 0.4, "bowl")]):
        vessel(b, atlas, x, y, kind, seed=70 + k)
    b.prop_point("garrisoned", (4.6, 4.4, 0.0))
    b.prop_point("smoke", (0.4, 0.4, 0.5))
    return b


def build_rock_shelter_foundation(atlas):
    b = MeshBuilder()
    shelter_rock(b, atlas, seed=3101)  # the rock is there before anyone builds
    for k, x in enumerate((-4.2, -2.4, -0.6, 1.4, 3.2)):
        stake(b, atlas, x, 2.8, 2.8, 0.1, seed=3110 + k)
    return b


def build_rock_shelter_ruin(atlas):
    b = MeshBuilder()
    shelter_rock(b, atlas, seed=3101)
    ruin(
        b,
        atlas,
        [(-3.6, -0.8, 3.6, 2.8)],
        [(-4.2, 2.8), (-0.6, 3.0), (1.4, 3.0), (4.0, 2.4)],
        seed=3120,
        heap_height=0.6,
    )
    return b


def paint_rock_shelter_ground(h, w):
    c = canvas(h, w, 13.0, 13.0, seed=3130, half_x=5.8, half_y=5.8, sharp=2.0)
    dung(c, [(0.0, 0.6, 4.0)], 0.65)
    ground.ash(c, [(0.4, 0.4, 1.1)])
    return c.done()


# ------------------------------------------------------------------ Cave sanctuary (24 x 22 m)

CLIFF_Y0, CLIFF_TOP = 4.2, 10.4
MOUTH = (0.5, 0.17, 0.52)  # centre s, half-width in s, height in t


def cliff(s, t, ahead=0.0):
    """The cave's face: a wall of rock receding as it rises into the hill (s across, t up)."""
    w = 8.6 * (1 - 0.3 * t)
    x = (s - 0.5) * 2 * w
    bulge = 0.35 * float(smooth_noise(x * 0.4, t * 3.0, seed=3201)) + 0.5 * math.sin(math.pi * s)
    return x, CLIFF_Y0 - 3.4 * t * t + bulge + ahead, CLIFF_TOP * t


def cave_face(b, atlas, seed=0):
    rock_mass(b, atlas, 0.0, -3.4, 11.0, 7.0, 12.8, seed=seed, beds=6, taper=0.5, sides=22, tile=8.0)  # the hill
    nu, nv = 16, 6
    ms, mw, mh = MOUTH
    # The face, its painted parts left and right of the mouth (large figures, Macroschematic style).
    for i in range(nu):
        for j in range(nv):
            s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
            pts = [cliff(s0, t0), cliff(s1, t0), cliff(s1, t1), cliff(s0, t1)]
            painted = ((s0 > 0.08 and s1 < 0.34) or (s0 > 0.66 and s1 < 0.92)) and t0 >= 0.15 and t1 <= 0.85
            if painted:
                left = s1 < 0.5
                lo, hi = (0.08, 0.34) if left else (0.66, 0.92)
                u0, u1 = (s0 - lo) / (hi - lo), (s1 - lo) / (hi - lo)
                if not left:
                    u0, u1 = 0.35 + u0 * 0.65, 0.35 + u1 * 0.65
                else:
                    u0, u1 = u0 * 0.65, u1 * 0.65
                uv = atlas.uv("cave_art", u0, (t0 - 0.15) / 0.7, u1, (t1 - 0.15) / 0.7)
            else:
                uv = _tiled(atlas, "limestone", i, 4, t0, t1)
            ua, va, ub, vb = uv
            b.polygon(
                pts, [(ua, va), (ub, va), (ub, vb), (ua, vb)], outward_from=(0.0, -10.0, 4.0), smooth=("cliff", seed)
            )

    # The mouth: a dark arch on the face, a brow of rock over it, blocks fallen at its foot.
    def arch(u, v):
        s = ms + (u - 0.5) * 2 * mw
        top = mh * math.sqrt(max(0.0, 1 - ((s - ms) / mw) ** 2)) ** 0.8
        return cliff(s, v * top, ahead=0.08)

    b.grid(arch, 8, 4, atlas.uv("dark", 0.1, 0.1, 0.9, 0.9), flip=True)
    x, y, z = cliff(ms, mh + 0.04)
    rock_mass(
        b, atlas, x, y + 0.2, 3.6, 1.4, 1.2, seed=seed + 5, z=z - 0.2, beds=1, taper=0.1, sides=12, underside=True
    )
    for k, (bx, br) in enumerate(((-3.6, 0.9), (3.2, 1.1), (-6.6, 1.4), (7.0, 1.6))):
        bx_, by_, _ = cliff(0.5 + bx / 17.2, 0.0)
        boulder(b, atlas, bx_, by_ + br * 0.4, br, seed=seed + 10 + k)
    for side in (-1, 1):  # rock at the ends of the face
        rock_mass(b, atlas, side * 8.6, 2.4, 3.0, 3.0, 7.4, seed=seed + 20 + side, beds=4, sides=12)
    for k, (x, y, r, zz) in enumerate(
        (
            (-4.0, -4.0, 1.8, 12.8),
            (3.2, -2.0, 1.4, 12.8),
            (0.6, -7.0, 1.6, 12.8),
            (-1.4, -1.0, 1.2, 12.8),
            (4.6, -6.0, 1.3, 12.8),
            (-8.8, 1.6, 0.9, 7.4),
            (8.9, 1.0, 1.0, 7.4),
        )
    ):
        scrub(b, atlas, x, y, r, z=zz, seed=seed + 30 + k)
    rock_mass(b, atlas, -2.0, -5.0, 2.6, 2.0, 1.4, seed=seed + 60, z=12.6, beds=1, sides=10)  # blocks on the top
    rock_mass(b, atlas, 3.6, -4.0, 1.8, 1.6, 1.0, seed=seed + 61, z=12.6, beds=1, sides=9)


def build_cave_sanctuary(atlas):
    b = MeshBuilder()
    cave_face(b, atlas, seed=3210)
    hearth(b, atlas, 0.0, 7.4, radius=1.0, seed=3220)
    for k, (x, y, kind) in enumerate(
        [(-2.0, 6.6, "jar"), (2.2, 6.8, "bottle"), (-2.8, 7.8, "bowl"), (2.9, 8.0, "jar"), (-1.0, 5.4, "cylinder")]
    ):
        vessel(b, atlas, x, y, kind, scale=1.1, seed=80 + k)
    stones(b, atlas, 4.6, 7.0, 0.7, 7, 0.26, "ochre", seed=3221, height=0.35)  # red ochre
    for k, x in enumerate((-5.6, 5.8)):  # stones set up before the cave
        b.post(
            (x, 8.6, 0.0),
            2.6,
            0.45,
            7,
            atlas.uv("stones"),
            top_radius=0.3,
            cap=atlas.uv("stones"),
            wobble=0.25,
            seed=3230 + k,
        )
    b.prop_point("garrisoned", (8.8, 9.2, 0.0))
    b.prop_point("smoke", (0.0, 7.4, 0.5))
    return b


def build_cave_sanctuary_foundation(atlas):
    b = MeshBuilder()
    cave_face(b, atlas, seed=3210)
    site(b, atlas, (-3.0, 5.4, 3.0, 9.0), [(-3.0, 5.4), (3.0, 5.4), (-3.0, 9.0), (3.0, 9.0)], seed=3240, height=1.8)
    return b


def build_cave_sanctuary_ruin(atlas):
    b = MeshBuilder()
    cave_face(b, atlas, seed=3210)
    for k in range(7):
        a = k * 0.9
        _blob(
            b,
            (2.6 * math.cos(a), 7.0 + 1.6 * math.sin(a), 0.0),
            0.35,
            0.22,
            atlas.uv("pot", 0.0, 0.0, 1.0, 0.4),
            3250 + k,
        )
    ruin(b, atlas, [(-2.4, 5.6, 2.4, 8.8)], [(-5.6, 8.6), (5.8, 8.6)], seed=3260, heap_height=0.5)
    return b


def paint_cave_ground(h, w):
    c = canvas(h, w, 24.0, 22.0, seed=3270, half_x=11.0, half_y=10.0, sharp=2.0)
    ground.ash(c, [(0.0, 7.4, 1.6), (0.0, 4.6, 1.4)])
    ochre_stain(c, [(4.6, 7.0, 1.4), (0.0, 6.2, 2.0)], 0.4)
    ground.debris(c, [(0.0, 7.0, 4.0)], colour="#C9A27A", density=0.85)  # sherds
    return c.done()


# ------------------------------------------------------------------ Lookout post (12 x 12 m)

DECK_Z = 7.8


def lookout(b, atlas, seed=0, done=1.0):
    dome(b, atlas, "earth", 0.0, 0.0, 4.2, 4.0, 1.3, seed=seed, lump=0.12)
    stones(b, atlas, 0.0, 0.0, 4.2, 16, 0.42, "stones", seed=seed + 1, height=1.2)
    corners = [(sx * 1.7, sy * 1.7) for sx in (-1, 1) for sy in (-1, 1)]
    for k, (x, y) in enumerate(corners):
        log(b, atlas, (x * 1.1, y * 1.1, 0.6), (x * 0.82, y * 0.82, (DECK_Z + 1.4) * done), 0.17, seed=seed + 10 + k)
    if done < 1.0:
        return
    for k in range(9):  # the deck of split boards
        y = -1.6 + 3.2 * k / 8
        b.box((-1.7, y - 0.17, DECK_Z), (1.7, y + 0.17, DECK_Z + 0.16), atlas.uv("split", 0.3, 0.0, 1.0, 1.0))
    for zz in (DECK_Z * 0.45,):  # cross-braces
        for (ax, ay), (bx, by) in ((corners[0], corners[3]), (corners[1], corners[2])):
            log(b, atlas, (ax * 0.95, ay * 0.95, zz - 1.0), (bx * 0.95, by * 0.95, zz + 1.0), 0.08, seed=seed + 20)
    rail = MeshBuilder()  # a breastwork of hurdles round the deck
    hurdles(
        rail,
        atlas,
        [(-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6)],
        height=1.1,
        panel=3.2,
        seed=seed + 30,
        closed=True,
    )
    rail.translate((0.0, 0.0, DECK_Z + 0.1))
    b.extend(rail)
    for k in range(10):  # a ladder up the front
        t = k / 9
        y, z = 3.6 - 1.8 * t, 1.0 + (DECK_Z - 1.0) * t
        b.beam((-0.5, y, z), (0.5, y, z), 0.05, 5, atlas.uv("post"))
    for sx in (-0.55, 0.55):
        log(b, atlas, (sx, 3.8, 0.9), (sx, 1.6, DECK_Z + 0.9), 0.08, seed=seed + 40)
    b.post((1.5, 1.5, DECK_Z), 4.6, 0.09, 6, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=seed + 50)
    u0, v0, u1, v1 = atlas.uv("hide", 0.05, 0.05, 0.95, 0.95)

    def flag(s, t):
        return 1.5 + 2.0 * s, 1.5 + 0.2 * math.sin(math.pi * s * 2), DECK_Z + 4.4 - t * 1.6 * (1 - 0.3 * s)

    b.grid(flag, 4, 2, (u0, v0, u1, v1))
    b.grid(flag, 4, 2, (u0, v0, u1, v1), flip=True)


def build_lookout(atlas):
    b = MeshBuilder()
    lookout(b, atlas, seed=3301)
    b.prop_point("garrisoned", (0.0, 0.0, DECK_Z + 0.2))
    return b


def build_lookout_foundation(atlas):
    b = MeshBuilder()
    lookout(b, atlas, seed=3301, done=0.45)
    for k in range(4):
        log(b, atlas, (3.0, -2.0 + 0.4 * k, 1.0), (3.4, 2.4 + 0.3 * k, 1.0), 0.14, seed=3310 + k)
    return b


def build_lookout_ruin(atlas):
    b = MeshBuilder()
    dome(b, atlas, "earth", 0.0, 0.0, 4.2, 4.0, 1.2, seed=3301, lump=0.12)
    stones(b, atlas, 0.0, 0.0, 4.2, 14, 0.42, "stones", seed=3302, height=1.1)
    for k in range(5):
        a = k * 1.25
        log(
            b,
            atlas,
            (0.4 * math.cos(a), 0.4 * math.sin(a), 1.4),
            (4.8 * math.cos(a + 0.2), 4.8 * math.sin(a + 0.2), 0.2),
            0.16,
            region="charred",
            seed=3320 + k,
        )
    b.prop_point("smoke", (0.0, 0.0, 1.6))
    b.prop_point("embers", (1.0, 0.6, 1.2))
    return b


def paint_lookout_ground(h, w):
    c = canvas(h, w, 12.0, 12.0, seed=3340, half_x=5.4, half_y=5.4, sharp=2.0)
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "card_fold_ground": Ground("card_fold_ground", 18.0, 18.0, paint_fold_ground),
    "card_rock_shelter_ground": Ground("card_rock_shelter_ground", 13.0, 13.0, paint_rock_shelter_ground),
    "card_cave_sanctuary_ground": Ground(
        "card_cave_sanctuary_ground", 24.0, 22.0, paint_cave_ground, pixels_per_metre=20.0
    ),
    "card_lookout_ground": Ground("card_lookout_ground", 12.0, 12.0, paint_lookout_ground),
}

SMOKE = [("particle/smoke_light.xml", "smoke")]
SMOKY = {"cave_sanctuary", "rock_shelter"}

ACTORS = []
for name, title, what, size in [
    (
        "fold",
        "Hurdle fold",
        "Hurdle fold of the Cardial: a ring of woven hurdles round a trodden yard, a reed shade, hay and a trough.",
        "small",
    ),
    (
        "rock_shelter",
        "Rock shelter",
        "Rock shelter of the Cardial: a limestone overhang closed by hurdles, a hearth and a dung floor.",
        "medium",
    ),
    (
        "cave_sanctuary",
        "Cave sanctuary",
        "Cave sanctuary of the Cardial: a cave mouth in a limestone face painted with large red figures, a hearth.",
        "large",
    ),
    (
        "lookout",
        "Lookout post",
        "Lookout post of the Cardial: a platform on four poles over a mound of earth and stones, a painted hide.",
        "small",
    ),
]:
    ACTORS += [
        Actor(
            f"card/{name}",
            f"card_{name}",
            ground=GROUNDS[f"card_{name}_ground"],
            destruction=size,
            comment=what,
            props=SMOKE if name in SMOKY else [],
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

MESHES = {}
for name, (build, fndn, rubble) in {
    "fold": (build_fold, build_fold_foundation, build_fold_ruin),
    "rock_shelter": (build_rock_shelter, build_rock_shelter_foundation, build_rock_shelter_ruin),
    "cave_sanctuary": (build_cave_sanctuary, build_cave_sanctuary_foundation, build_cave_sanctuary_ruin),
    "lookout": (build_lookout, build_lookout_foundation, build_lookout_ruin),
}.items():
    MESHES[f"card_{name}"] = build
    MESHES[f"card_fndn_{name}"] = fndn
    MESHES[f"card_{name}_rubble"] = rubble

STRUCTURE = Structure("card_hills", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=card_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
