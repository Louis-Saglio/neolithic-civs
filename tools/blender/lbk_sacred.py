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
    basket,
    bead_strings,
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
    shelter(b, atlas, Place(x, y, a), w, ln, eave=5.0, pitch=42.0, seed=802, walls=("x-", "y-"))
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
        hx, hy = gx - 1.5 * math.cos(ga), gy - 1.5 * math.sin(ga)
        if k % 2 == 0:  # a tall marker post at the head of a grave, a bowl or a string of shells on it
            top = rng.uniform(4.2, 5.6)
            stake(b, atlas, hx, hy, top, 0.22, seed=810 + k)
            if k % 4 == 0:
                bowl(b, atlas, hx, hy, scale=1.1, seed=830 + k, z=top)
            else:
                bead_strings(b, atlas, Place(hx, hy, ga), (0.0, 0.25, top - 0.3), count=1, drop=1.4, seed=840 + k)
        if k % 4 == 1:
            bowl(b, atlas, gx + 1.2, gy + 0.7, scale=1.0, seed=850 + k)
    # A grave being dug: its spoil heaped in a long mound beside the dark pit, the antler pick, a basket.
    dome(b, atlas, "earth", 8.6, 7.4, 0.9, 2.0, 1.4, seed=870, lump=0.15)
    log(b, atlas, (6.6, 9.0, 0.1), (5.6, 9.8, 1.6), 0.08, region="bone", seed=871)
    basket(b, atlas, 6.0, 5.4, fill="earth", seed=872)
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
    """Grass with the graves cut in it: dark fills edged with pale spoil, some red with ochre; only the paths and
    the shelter's floor are trodden bare."""
    c = ground.canvas(h, w, 27.0, 25.0, seed=800, half_x=12.0, half_y=11.0, sharp=3.0, opacity=0.35)
    fills = np.zeros_like(c.x)
    rims = np.zeros_like(c.x)
    ochre = np.zeros_like(c.x)
    wob = c.noise(2.5, 9)
    for k, (gx, gy, ga) in enumerate(graves()):
        ca, sa = math.cos(ga), math.sin(ga)
        lx = (c.x - gx) * ca + (c.y - gy) * sa
        ly = -(c.x - gx) * sa + (c.y - gy) * ca
        d = (lx / 1.6) ** 2 + (ly / 0.85) ** 2 + (wob - 0.5) * 0.3
        g = ground.smoothstep(1.0, 0.8, d)
        fills = np.maximum(fills, g)
        rims = np.maximum(rims, ground.smoothstep(1.0, 1.15, d) * ground.smoothstep(1.7, 1.25, d))
        if k % 3 == 1:
            ochre = np.maximum(ochre, g * ground.smoothstep(0.8, 0.2, d))
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#B8A27A"), rims[..., None] * 0.85)
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#3A2C1E"), fills[..., None] * 0.9)
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#8E3420"), ochre[..., None] * 0.6)
    c.height += fills * 1.5 + rims * 2.0
    c.alpha = np.maximum(c.alpha, np.maximum(fills, rims * 0.9))
    floor = ground.smoothstep(0.7, 0.3, np.hypot((c.x + 6.0) / 4.0, (c.y - 4.2) / 4.4))  # under the shelter
    path = ground.smoothstep(1.2, 0.5, np.abs(c.x - 2.4)) * (np.abs(c.y) < 10.5)
    c.alpha = np.maximum(c.alpha, np.maximum(floor, path * 0.7) * 0.85)
    ground.pits(c, [(7.2, 7.0, 1.4, 0.8)], depth=6.0)  # the open grave
    c.rgb = ground.mix(
        c.rgb,
        ground.hex_rgb("#1E1812"),
        (ground.smoothstep(1.0, 0.5, np.hypot((c.x - 7.2) / 1.3, (c.y - 7.0) / 0.7)))[..., None],
    )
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


def build_enclosure(atlas):
    b = MeshBuilder()
    # The rings of long pits are the monument (painted dark on the decal); beside some of them, inside, a low
    # lumpy heap of spoil not yet thrown back.
    for k, (px, py, pa, half) in enumerate(open_pits()):
        if k % 2:
            continue
        r = math.hypot(px, py)
        inward = (px / r, py / r)
        cx, cy = px - inward[0] * 2.4, py - inward[1] * 2.4
        along = (math.cos(pa), math.sin(pa))
        rx = abs(along[0]) * half * 0.45 + abs(inward[0]) * 0.7
        ry = abs(along[1]) * half * 0.45 + abs(inward[1]) * 0.7
        dome(b, atlas, "earth", cx, cy, max(rx, 0.7), max(ry, 0.7), 0.55, seed=951 + k, lump=0.2, sides=10, stacks=3)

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
    c = ground.canvas(h, w, size, size, seed=900, half_x=19.0, half_y=19.0, sharp=2.0, opacity=0.7)
    # Each long pit an elongated dark cut along the ring, its ends overlapping the next pit's (connected pits),
    # a pale rim of trodden spoil round it; dark, damp fill, water standing in places.
    cut = np.zeros_like(c.x)
    wob = c.noise(2.2, 31)
    for px, py, pa, half in open_pits():
        ca, sa = math.cos(pa), math.sin(pa)
        lx = (c.x - px) * ca + (c.y - py) * sa
        ly = -(c.x - px) * sa + (c.y - py) * ca
        d = (lx / (half * 1.1)) ** 2 + (ly / 1.6) ** 2 + (wob - 0.5) * 0.35
        cut = np.maximum(cut, ground.smoothstep(1.0, 0.75, d))
    rim = ground.smoothstep(0.0, 0.3, cut) * ground.smoothstep(0.7, 0.3, cut)
    fill = ground.mix(ground.hex_rgb("#2B2118"), ground.hex_rgb("#4A3A2A"), c.noise(2.0, 32))
    c.rgb = ground.mix(c.rgb, fill, cut[..., None])
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#A08A66"), rim[..., None] * 0.5)
    wet = cut * ground.smoothstep(0.6, 0.75, c.noise(3.0, 33))
    c.rgb = ground.mix(c.rgb, ground.hex_rgb("#2D3233"), wet[..., None] * 0.6)
    c.height = c.height - cut * 10.0 + rim * 2.0
    c.alpha = np.maximum(c.alpha, cut)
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

STRUCTURE = Structure("sacred", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)

if __name__ == "__main__":
    main(STRUCTURE)
