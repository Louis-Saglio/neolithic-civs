"""Cemetery and Ritual enclosure of Linear Pottery, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_sacred.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, 9.1-9.2): dedicated cemeteries of flat graves, single
left-crouched inhumations roughly east-west, with pottery, shell ornaments and adzes, red ochre in
graves; no mounds. Herxheim: a double ring of connected long pits round an area, with feasting, fine
pottery fired to be smashed, grinding stones, animal bones and fragmented human remains, skull caps.
The cemetery's timber shelter and its marker posts are the design's hypotheses (docs/civs/
linear-pottery.md, section 14); human remains are shown with restraint: a few skull caps among the
sherds and bones, as the Herxheim deposits had them.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place, _blob
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    bowl,
    dome,
    hanging_hide,
    hearth,
    jar,
    log,
    quern,
    rack,
    ruin,
    shelter,
    site,
    stake,
    woodstack,
)
from neolithic_art.structures import Actor, Ground, Structure, main


# ------------------------------------------------------------------ Cemetery (24 x 22 m)

CEM_SHELTER = (-6.0, 4.2, 5.6, 6.4, 0.0)


def graves() -> list[tuple[float, float, float]]:
    """(x, y, angle) of the graves: rows running roughly east-west, a few out of line."""
    rng = np.random.RandomState(801)
    out = []
    for row, y in enumerate((-7.0, -3.6, -0.2, 3.2, 6.6)):
        for k in range(5):
            x = -1.5 + k * 2.6 + rng.uniform(-0.5, 0.5) + (row % 2) * 1.0
            if x < -2.5 and y > 1.0:
                continue  # the shelter
            out.append((x, y + rng.uniform(-0.6, 0.6), rng.uniform(-0.25, 0.25)))
    return out


def build_cemetery(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = CEM_SHELTER
    shelter(b, atlas, Place(x, y, a), w, ln, eave=4.0, seed=802, walls=("x-", "y-"))
    hanging_hide(
        b,
        atlas,
        Place(x + w / 2 - 0.2, y + 0.5, math.pi / 2),
        (0.0, 0.0, 3.6),
        width=2.6,
        drop=3.0,
        region="hide",
        seed=803,
    )
    rng = np.random.RandomState(804)
    for k, (gx, gy, ga) in enumerate(graves()):
        if k % 3 == 0:  # a marker post at the head of some graves
            stake(b, atlas, gx - 1.1 * math.cos(ga), gy - 1.1 * math.sin(ga), rng.uniform(2.6, 3.6), 0.16, seed=810 + k)
        if k % 4 == 1:
            bowl(b, atlas, gx + 0.9, gy + 0.5, scale=0.9, seed=850 + k)
    # A grave being dug: the pit, its spoil, the antler pick and a basket.
    dome(b, atlas, "earth", 7.4, 7.6, 1.4, 0.9, 0.8, seed=870)
    log(b, atlas, (6.0, 8.6, 0.1), (5.0, 9.6, 1.2), 0.07, region="bone", seed=871)
    # Elders' offerings under the shelter: jars and a quern; a hearth for the funeral meal.
    for k, (jx, jy) in enumerate([(-7.4, 2.6), (-6.6, 2.0), (-7.6, 5.8)]):
        jar(b, atlas, jx, jy, scale=0.9, seed=880 + k)
    quern(b, atlas, -5.0, 6.2, angle=0.5, seed=884)
    hearth(b, atlas, -6.2, -4.6, radius=0.8, seed=885)
    for k, (sx, sy) in enumerate([(-10.6, -9.6), (10.6, -9.6), (10.6, 9.6), (-10.6, 9.6)]):
        stake(b, atlas, sx, sy, 3.2, 0.2, seed=890 + k)
    b.prop_point("hearth", (-6.2, -4.6, 0.2))
    return b


def build_cemetery_foundation(atlas):
    b = MeshBuilder()
    x, y, w, ln, _ = CEM_SHELTER
    posts = [(x + sx * w / 2, y + sy * ln / 2) for sx in (-1, 1) for sy in (-1, 0, 1)]
    site(b, atlas, (x - w / 2, y - ln / 2, x + w / 2, y + ln / 2), posts, seed=891, height=2.6)
    for k, (sx, sy) in enumerate([(-10.6, -9.6), (10.6, -9.6), (10.6, 9.6), (-10.6, 9.6)]):
        stake(b, atlas, sx, sy, 2.0, 0.2, seed=895 + k)
    woodstack(b, atlas, Place(3.0, 0.0, 0.0), length=3.0, rows=3, radius=0.24, seed=899)
    return b


def build_cemetery_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, _ = CEM_SHELTER
    posts = [(x + sx * w / 2, y + sy * ln / 2) for sx in (-1, 1) for sy in (-1, 0, 1)]
    ruin(
        b,
        atlas,
        [(x - w / 2 - 0.5, y - ln / 2 - 0.5, x + w / 2 + 0.5, y + ln / 2 + 0.5)],
        posts,
        seed=900,
        heap_height=0.9,
    )
    for k, (gx, gy, ga) in enumerate(graves()[::3]):
        b.post(
            (gx - 1.1 * math.cos(ga), gy - 1.1 * math.sin(ga), 0.0),
            1.0,
            0.16,
            6,
            atlas.uv("charred"),
            cap=atlas.uv("charred"),
            wobble=0.2,
            seed=905 + k,
        )
    return b


def paint_cemetery_ground(h, w):
    c = ground.canvas(h, w, 27.0, 25.0, seed=800, half_x=12.0, half_y=11.0, sharp=3.0, opacity=0.8)
    fills = np.zeros_like(c.x)
    ochre = np.zeros_like(c.x)
    wob = c.noise(2.5, 9)
    for k, (gx, gy, ga) in enumerate(graves()):
        ca, sa = math.cos(ga), math.sin(ga)
        lx = (c.x - gx) * ca + (c.y - gy) * sa
        ly = -(c.x - gx) * sa + (c.y - gy) * ca
        d = (lx / 1.15) ** 2 + (ly / 0.62) ** 2 + (wob - 0.5) * 0.4
        g = ground.smoothstep(1.0, 0.7, d)
        fills = np.maximum(fills, g)
        if k % 3 == 1:
            ochre = np.maximum(ochre, g * ground.smoothstep(0.8, 0.2, d))
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#5E4A35"), fills[..., None] * 0.75)
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#9C3E22"), ochre[..., None] * 0.55)
    c.height += fills * 1.5
    c.alpha = np.maximum(c.alpha, fills * 0.95)
    ground.pits(c, [(7.4, 6.8, 1.1, 0.7)], depth=6.0)  # the open grave
    ground.ash(c, [(-6.2, -4.6, 1.0)])
    return c.done()


# ------------------------------------------------------------------ Ritual enclosure (circle of 20 m)

RINGS = (17.0, 12.6)  # radii of the two rings of long pits


def ring_pits(radius: float, count: int, offset: float) -> list[tuple[float, float, float, float]]:
    """Connected long pits along a ring: (x, y, angle of the long axis, half length)."""
    out = []
    for k in range(count):
        a = 2 * math.pi * (k + offset) / count
        out.append((radius * math.cos(a), radius * math.sin(a), a + math.pi / 2, math.pi * radius / count * 0.98))
    return out


PITS = ring_pits(RINGS[0], 18, 0.0) + ring_pits(RINGS[1], 14, 0.5)
GAP = 1.0  # the entrance (+Y) is a causeway through both rings


def open_pits() -> list[tuple[float, float, float, float]]:
    return [p for p in PITS if not (abs(math.atan2(p[0], p[1])) < 0.12 * GAP)]


def sherds(b: MeshBuilder, atlas, x: float, y: float, r: float, count: int, seed: int) -> None:
    """A heap of smashed fine pottery: curved sherds piled up, a few vessels whole."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 1))
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        z = (1 - d / r) * 0.5 * rng.uniform(0.3, 1.0)
        _blob(
            b,
            (px, py, z),
            rng.uniform(0.18, 0.32),
            rng.uniform(0.05, 0.12),
            atlas.uv("pot", 0.1, 0.2, 0.5, 0.8),
            seed + k,
            squash=rng.uniform(0.4, 0.9),
            sides=5,
            stacks=1,
        )
    bowl(b, atlas, x + r * 0.9, y + 0.2, seed=seed + 99)


def bones(b: MeshBuilder, atlas, x: float, y: float, r: float, count: int, seed: int, skulls: int = 0) -> None:
    """Animal bones from the feasts (long bones, a jaw), and `skulls` skull caps among them."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 1))
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        t = rng.uniform(0, math.pi)
        ln = rng.uniform(0.5, 1.0)
        b.tube(
            [
                (px - ln * math.cos(t), py - ln * math.sin(t), 0.12),
                (px + ln * math.cos(t), py + ln * math.sin(t), 0.12),
            ],
            [(0.13, 0.11), (0.08, 0.07)],
            5,
            atlas.uv("bone"),
            cap=atlas.uv("bone", 0.4, 0.4, 0.6, 0.6),
            seed=seed + k,
        )
    for k in range(skulls):
        a = rng.uniform(0, 2 * math.pi)
        dome(
            b,
            atlas,
            "bone",
            x + r * 0.6 * math.cos(a),
            y + r * 0.6 * math.sin(a),
            0.32,
            0.38,
            0.24,
            seed=seed + 50 + k,
            sides=8,
            stacks=3,
        )


def bank_ring(b: MeshBuilder, atlas, radius: float, width: float, height: float, gap: float, seed: int = 0) -> None:
    """An earth bank along a circle, cut by a causeway of half-angle `gap` (radians) round the +Y axis."""
    from neolithic_art.geometry import smooth_noise

    span = 2 * math.pi - 2 * gap
    cells = 64

    def surf(s: float, t: float) -> tuple[float, float, float]:
        a = math.pi / 2 + gap + s * span
        r = radius + (t - 0.5) * width
        ends = min(1.0, min(s, 1 - s) * span * radius / 2.0)  # the bank slopes down at the causeway
        hgt = height * math.sin(math.pi * t) ** 0.8 * ends * (0.8 + 0.25 * float(smooth_noise(a * 3, r, seed=seed)))
        return r * math.cos(a), r * math.sin(a), max(0.02, hgt)

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        return atlas.uv("earth", (i % 4) / 4, j / 6, (i % 4 + 1) / 4, (j + 1) / 6)

    b.grid(surf, cells, 6, uv, flip=True, smooth=("bank", seed))


def build_enclosure(atlas):
    b = MeshBuilder()
    # Continuous spoil banks inside each ring of pits, cut by the causeway at the front.
    for k, r in enumerate(RINGS):
        bank_ring(b, atlas, r - 2.6, 3.2, 2.0 - 0.3 * k, gap=0.16 * GAP * 17.0 / r, seed=951 + k)
    # Feasting at the centre: four fires, heaps of smashed pottery and bones, grinding stones, racks.
    for k, (hx, hy) in enumerate([(0.0, 0.0), (-6.0, 3.0), (5.8, 3.4), (0.4, -6.6)]):
        hearth(b, atlas, hx, hy, radius=1.1 if k == 0 else 0.85, seed=960 + k)
        b.prop_point(f"fire{k}", (hx, hy, 0.25))
    for k, (sx, sy) in enumerate([(-3.2, -2.6), (3.6, -3.0), (-7.4, -3.6), (7.6, -2.2), (-2.6, 6.8)]):
        sherds(b, atlas, sx, sy, 1.5, 40, seed=970 + 10 * k)
    for k, (bx, by, sk) in enumerate([(2.8, 5.8, 0), (-8.2, 0.4, 1), (8.4, 0.8, 0), (-4.6, -7.6, 2), (5.0, -7.2, 0)]):
        bones(b, atlas, bx, by, 1.1, 9, seed=1020 + 10 * k, skulls=sk)
    for k, (qx, qy, qa) in enumerate([(-1.8, 3.4, 0.3), (2.2, 2.6, 2.0), (-4.4, 0.6, 1.0), (1.0, -3.6, 2.6)]):
        quern(b, atlas, qx, qy, angle=qa, seed=1080 + k)
    for k, (jx, jy) in enumerate([(-1.6, -1.8), (1.8, -1.2), (-0.6, 2.0), (6.6, 5.4), (-6.8, 5.2), (1.8, -8.0)]):
        jar(b, atlas, jx, jy, scale=1.0, seed=1090 + k)
    for k, (rx, ry, ra) in enumerate([(-8.6, 5.8, 0.9), (8.8, 5.4, -0.9)]):
        place = Place(rx, ry, ra)
        rack(b, atlas, place, width=3.8, height=4.4, levels=1, seed=1100 + k)
        hanging_hide(b, atlas, place, (0.0, 0.0, 4.2), width=3.0, drop=2.8, region="hide", seed=1102 + k)
    for k, a in enumerate((0.4, 2.1, 3.7, 5.3)):
        log(
            b,
            atlas,
            (3.0 * math.cos(a) - 1.0 * math.sin(a), 3.0 * math.sin(a) + 1.0 * math.cos(a), 0.36),
            (3.0 * math.cos(a) + 1.0 * math.sin(a), 3.0 * math.sin(a) - 1.0 * math.cos(a), 0.36),
            0.34,
            seed=1110 + k,
        )
    # The causeway is marked by a pair of posts at each ring.
    for k, r in enumerate(RINGS):
        for sx in (-1, 1):
            stake(b, atlas, sx * 1.8, r + 0.4, 4.2 - k * 0.6, 0.26, seed=1120 + 2 * k + sx)
    return b


def build_enclosure_foundation(atlas):
    b = MeshBuilder()
    for k, (px, py, _, _) in enumerate(open_pits()[::2]):
        stake(b, atlas, px, py, 1.8, 0.14, seed=1130 + k)
        if k % 3 == 0:
            dome(b, atlas, "earth", px * 0.9, py * 0.9, 1.2, 1.2, 0.6, seed=1150 + k, sides=8, stacks=2)
    woodstack(b, atlas, Place(0.0, 0.0, 0.0), length=3.6, rows=4, radius=0.28, seed=1170)
    return b


def build_enclosure_ruin(atlas):
    b = MeshBuilder()
    ruin(
        b,
        atlas,
        [(-2.0, -2.0, 2.0, 2.0)],
        [(-8.6, 5.8), (8.8, 5.4), (1.8, 17.4), (-1.8, 17.4)],
        seed=1171,
        heap_height=0.5,
    )
    for k, (sx, sy) in enumerate([(-3.2, -2.6), (3.6, -3.0), (-7.4, -3.6), (7.6, -2.2)]):
        sherds(b, atlas, sx, sy, 1.2, 14, seed=1180 + 10 * k)
    return b


def paint_enclosure_ground(h, w):
    size = 44.0
    c = ground.canvas(h, w, size, size, seed=900, half_x=19.0, half_y=19.0, sharp=2.0, opacity=0.85)
    ellipses = []
    for px, py, pa, half in open_pits():
        for t in (-0.55, 0.0, 0.55):  # each long pit as three overlapping ellipses: lumpy, connected
            ex, ey = px + t * half * math.cos(pa), py + t * half * math.sin(pa)
            ellipses.append((ex, ey, 1.4, 1.4))
    ground.pits(c, ellipses, depth=10.0)
    ground.ash(c, [(0.0, 0.0, 1.6), (-6.0, 3.0, 1.2), (5.8, 3.4, 1.2), (0.4, -6.6, 1.2)])
    ground.debris(c, [(0.0, 0.0, 10.0)], colour="#8C6E52", density=0.85)  # sherds trodden in
    ground.debris(c, [(0.0, 0.0, 9.0)], colour="#DCD3BE", density=0.9)  # bone splinters
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "cemetery_ground": Ground("cemetery_ground", 27.0, 25.0, paint_cemetery_ground, pixels_per_metre=20.0),
    "ritual_enclosure_ground": Ground(
        "ritual_enclosure_ground", 44.0, 44.0, paint_enclosure_ground, pixels_per_metre=24.0
    ),
}

ENCLOSURE = (
    "Ritual enclosure: two rings of connected long pits round a feasting ground of smashed pottery, bones, grinding"
    " stones and fires (Herxheim)."
)
FIRES = [(f"particle/flame_firepit_{1 + k % 2}.xml", f"fire{k}") for k in range(4)] + [
    ("particle/smoke_light.xml", f"fire{k}") for k in range(4)
]

ACTORS = [
    Actor(
        "cemetery",
        "cemetery",
        ground=GROUNDS["cemetery_ground"],
        props=[("particle/smoke_light.xml", "hearth")],
        destruction="medium",
        comment="Cemetery: flat graves in rows, some with red ochre, marker posts, offerings, a timber shelter.",
    ),
    Actor(
        "fndn_cemetery",
        "fndn_cemetery",
        kind="foundation",
        ground=GROUNDS["cemetery_ground"],
        comment="Foundation of the Cemetery.",
    ),
    Actor("cemetery_rubble", "cemetery_rubble", kind="rubble", comment="Burnt ruin of the Cemetery."),
    Actor(
        "ritual_enclosure",
        "ritual_enclosure",
        ground=GROUNDS["ritual_enclosure_ground"],
        props=FIRES,
        destruction="large",
        comment=ENCLOSURE,
    ),
    Actor(
        "fndn_ritual_enclosure",
        "fndn_ritual_enclosure",
        kind="foundation",
        ground=GROUNDS["ritual_enclosure_ground"],
        comment="Foundation of the Ritual enclosure: the rings staked out, digging begun.",
    ),
    Actor("ritual_enclosure_rubble", "ritual_enclosure_rubble", kind="rubble", comment="Ruin of the Ritual enclosure."),
]

MESHES = {
    "cemetery": build_cemetery,
    "fndn_cemetery": build_cemetery_foundation,
    "cemetery_rubble": build_cemetery_ruin,
    "ritual_enclosure": build_enclosure,
    "fndn_ritual_enclosure": build_enclosure_foundation,
    "ritual_enclosure_rubble": build_enclosure_ruin,
}

STRUCTURE = Structure("sacred", MESHES, ACTORS, list(GROUNDS.values()))

if __name__ == "__main__":
    main(STRUCTURE)
