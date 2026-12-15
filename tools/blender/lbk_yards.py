"""The work yards of Linear Pottery: Storage pits, Carpentry yard, Stone yard, Toolmaker's yard and Exchange
place, each with its foundation, its ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/lbk_yards.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md): beehive-shaped storage pits sealed for years (3.3, 5.3);
oak felled with adzes, split with wooden wedges and mauls, cut with adze work and burning charcoal, split
again to boards (3.4, 6.4); flint from residual loams 25-30 km away and adze rock from distant quarries,
roughed out at the source and carried to the villages, flint knapped by every house, saddle querns
everywhere (5.1, 5.3, 6.4); long blades from cores, adze blanks of dark green amphibolite ground on site
(5.3, 6.1); long-distance exchange of flint, adze rock, *Spondylus* shell and pottery (5.3, 9.4). No
building is attested for these trades: the shelters and the Stone yard's tripod are hypotheses
(docs/civs/linear-pottery.md, sections 13 and 14).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place, bundle
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    basket,
    bead_strings,
    block,
    board,
    bowl,
    dome,
    goods_hide,
    goods_pole,
    grinding_slab,
    haft_rack,
    half_log,
    hanging_hide,
    hearth,
    hide_frame,
    jar,
    log,
    maul,
    pack_frame,
    plank_rack,
    plank_stack,
    pot_stack,
    quern,
    rack,
    ruin,
    sheaf_rack,
    shelter,
    site,
    stake,
    stones,
    stook,
    storage_pit,
    trunk,
    wedge,
    woodstack,
)
from neolithic_art.structures import Actor, Ground, Structure, main


def waste_flecks(b, atlas, cx, cy, rx, ry, h, count, seed):
    """Flakes and broken cores of black flint lying on the surface of a heap of knapping waste."""
    import numpy as np
    from neolithic_art.camps import _blob

    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0, 0.9))
        x, y = cx + rx * d * math.cos(a), cy + ry * d * math.sin(a)
        z = h * math.sqrt(max(0.0, 1 - d * d))
        s = rng.uniform(0.05, 0.11)
        _blob(b, (x, y, z), s, s * 0.4, atlas.uv("dark"), seed + k, squash=rng.uniform(1.2, 2.0), sides=5, stacks=2)


def shelter_posts(x: float, y: float, width: float, length: float, angle: float = 0.0) -> list[tuple[float, float]]:
    """The posts of a `shelter`, for its foundation and ruin."""
    c, s = math.cos(angle), math.sin(angle)
    ny = max(2, round(length / 3.0) + 1)
    pts = [(sx * width / 2, -length / 2 + length * j / (ny - 1)) for sx in (-1, 1) for j in range(ny)]
    return [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]


def rect_of(x: float, y: float, width: float, length: float, angle: float = 0.0) -> tuple[float, float, float, float]:
    if abs(math.sin(angle)) > 0.7:
        width, length = length, width
    return (x - width / 2, y - length / 2, x + width / 2, y + length / 2)


# ------------------------------------------------------------------ Storage pits (16 x 16 m)

PIT_SHELTER = (-3.6, 0.8, 5.4, 8.0, 0.0)  # x, y, width, length, angle
PITS = [
    (3.0, 4.2, 1.4, "sealed"),
    (4.4, -0.8, 1.3, "sealed"),
    (0.6, -4.6, 1.35, "open"),
    (4.6, -5.2, 1.2, "covered"),
    (-4.4, -5.6, 1.2, "sealed"),
]


def build_pits(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = PIT_SHELTER
    shelter(b, atlas, Place(x, y, a), w, ln, eave=5.0, pitch=45.0, seed=101, walls=("x-",))
    for k, (px, py, r, state) in enumerate(PITS):
        storage_pit(b, atlas, px, py, r, seed=110 + k, state=state)
    # The open pit: a notched log to climb down, a basket waiting.
    log(b, atlas, (0.6, -4.6, -0.5), (1.6, -3.4, 2.8), 0.12, seed=120)
    basket(b, atlas, 2.2, -3.2, seed=121)
    # Under the shelter: jars, sacks, sheaves, a quern.
    for k, (jx, jy) in enumerate([(-4.6, 3.6), (-3.8, 4.3), (-4.8, 2.4), (-2.6, 3.9)]):
        jar(b, atlas, jx, jy, scale=1.0 if k % 2 else 0.85, seed=130 + k)
    # Big storage jars at the front of the shelter, and the tall rack where sheaves dry before threshing.
    for k, (jx, jy) in enumerate([(-1.2, 5.6), (-2.6, 6.2), (-0.2, 6.6)]):
        jar(b, atlas, jx, jy, scale=1.7 - 0.2 * k, seed=170 + k)
    sheaf_rack(b, atlas, Place(3.6, 1.8, 0.0), width=5.0, height=7.6, seed=175)
    bundle(b, atlas, Place(-4.2, -0.6, 0.3), length=1.6, radius=0.45, seed=134)
    bundle(b, atlas, Place(-4.4, 0.6, -0.2), length=1.5, radius=0.42, seed=135)
    quern(b, atlas, -2.4, -1.6, angle=1.2, seed=136)
    stook(b, atlas, 5.9, 5.2, count=7, height=3.8, seed=140)
    stook(b, atlas, 6.4, -3.0, count=6, height=3.4, seed=147)
    bowl(b, atlas, 1.8, 5.8, seed=146)
    return b


def build_pits_foundation(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = PIT_SHELTER
    site(b, atlas, rect_of(x, y, w, ln, a), shelter_posts(x, y, w, ln, a), seed=150, height=3.0)
    for k, (px, py, r, _) in enumerate(PITS[:3]):
        storage_pit(b, atlas, px, py, r, seed=151 + k, state="open")
    woodstack(b, atlas, Place(4.5, 5.0, 0.0), length=3.0, rows=3, radius=0.25, seed=155)
    return b


def build_pits_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = PIT_SHELTER
    ruin(b, atlas, [rect_of(x, y, w + 1.0, ln + 1.0, a)], shelter_posts(x, y, w, ln, a), seed=156, heap_height=0.9)
    for k, (px, py, r, _) in enumerate(PITS):
        storage_pit(b, atlas, px, py, r, seed=157 + k, state="open")
    return b


def paint_pits_ground(h, w):
    c = ground.canvas(h, w, 20.0, 20.0, seed=400, half_x=8.8, half_y=8.8, sharp=3.0)
    ground.stain(c, [(2.0, 0.0, 6.0)], "#C2A878", 0.35)  # threshing floor, beaten and pale
    ground.debris(c, [(2.5, 1.0, 6.0)], colour="#D8C58E", density=0.82)  # chaff
    ground.pits(c, [(px, py, r * 1.55, r * 1.55) for px, py, r, _ in PITS], depth=3.0)
    return c.done()


# ------------------------------------------------------------------ Carpentry yard (15 x 15 m)

CARP_SHELTER = (3.6, -4.9, 5.0, 4.0, 0.0)
CARP_TRUNK = ((-4.4, -6.0), (-4.0, 5.6))  # the split oak on its cribs, 11.6 m long


def split_trunk(b, atlas, start, end, radius: float, z: float, seed: int = 0) -> None:
    """The oak being split: a trunk on cribs of cross logs, the split opened along its top with wedges
    standing in it, the fresh pale wood showing in the gap."""
    (x0, y0), (x1, y1) = start, end
    length = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -dy, dx
    for k, t in enumerate((0.12, 0.5, 0.88)):
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for layer in range(2):
            zz = 0.3 + layer * 0.55
            ox, oy = (dx * 0.6, dy * 0.6) if layer else (0.0, 0.0)
            log(
                b,
                atlas,
                (cx - nx * 1.6 + ox, cy - ny * 1.6 + oy, zz),
                (cx + nx * 1.6 + ox, cy + ny * 1.6 + oy, zz),
                0.28,
                seed=seed + 10 * k + layer,
            )
    trunk(b, atlas, (x0, y0, z), (x1, y1, z), radius, seed=seed + 40, charred_end=True)
    # The split: a V of fresh wood along the top, opened by the wedges.
    top = z + radius * 0.93
    for side in (-1, 1):
        pts = [
            (x0 + dx * 0.8, y0 + dy * 0.8, top),
            (x1 - dx * 0.6, y1 - dy * 0.6, top),
            (x1 - dx * 0.6 + side * nx * 0.32, y1 - dy * 0.6 + side * ny * 0.32, top + 0.05),
            (x0 + dx * 0.8 + side * nx * 0.12, y0 + dy * 0.8 + side * ny * 0.12, top + 0.05),
        ]
        sunk = [(px, py, pz - 0.4) if k < 2 else (px, py, pz) for k, (px, py, pz) in enumerate(pts)]
        b.quad(*sunk, uv=atlas.uv("split", 0.35, 0.0, 0.65, 1.0), outward_from=(x0, y0, top + 2.0))
    for k in range(5):
        t = 0.2 + 0.15 * k
        wedge(b, atlas, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, top + 0.15, seed=seed + 60 + k)


def build_carpentry(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = CARP_SHELTER
    shelter(b, atlas, Place(x, y, a), w, ln, eave=5.0, pitch=45.0, seed=201, walls=("x+",))
    split_trunk(b, atlas, *CARP_TRUNK, radius=0.78, z=1.9, seed=210)
    half_log(b, atlas, (-1.6, -4.4, 0.5), (-1.2, 3.6, 0.5), 0.5, seed=216)
    half_log(b, atlas, (-0.2, -4.0, 0.48), (0.2, 3.4, 0.48), 0.48, seed=217)
    maul(b, atlas, -2.4, -5.6, 0.0, angle=0.4, seed=218)
    bundle(b, atlas, Place(1.6, -6.4, 0.0), length=2.0, radius=0.5, seed=228, region="hide_plain")
    block(b, atlas, 1.6, 0.4, radius=0.55, height=1.1, seed=219)
    maul(b, atlas, 1.2, 0.2, 1.1, angle=-0.6, seed=220)
    plank_rack(b, atlas, Place(4.6, 2.2, math.pi / 2), width=5.0, height=6.6, seed=221)
    plank_stack(b, atlas, Place(2.0, 3.2, 0.0), length=4.2, width=0.6, layers=4, seed=227)
    woodstack(b, atlas, Place(3.4, -1.4, 0.0), length=2.6, rows=4, radius=0.26, seed=222)
    hearth(b, atlas, 0.6, 5.6, radius=0.8, seed=223)
    trunk(b, atlas, (3.4, 5.4, 0.4), (0.8, 6.2, 0.36), 0.4, seed=224, charred_end=True)
    # Wood only (stone and flint go to the Stone yard): split billets stacked, bark peeled for bags and cord.
    woodstack(b, atlas, Place(5.6, 5.4, math.pi / 2), length=2.2, rows=3, radius=0.24, seed=225)
    bundle(b, atlas, Place(-6.0, 6.4, 0.3), length=1.5, radius=0.38, seed=226, region="bark")
    b.prop_point("hearth", (0.6, 5.6, 0.2))
    return b


def build_carpentry_foundation(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = CARP_SHELTER
    site(b, atlas, rect_of(x, y, w, ln, a), shelter_posts(x, y, w, ln, a), seed=230, height=2.8)
    (x0, y0), (x1, y1) = CARP_TRUNK
    trunk(b, atlas, (x0, y0, 0.7), (x1, y1, 0.7), 0.7, seed=231)
    woodstack(b, atlas, Place(2.0, 1.5, 0.0), length=3.0, rows=3, radius=0.26, seed=232)
    return b


def build_carpentry_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = CARP_SHELTER
    ruin(b, atlas, [rect_of(x, y, w + 1.0, ln + 1.0, a)], shelter_posts(x, y, w, ln, a), seed=233, heap_height=0.9)
    (x0, y0), (x1, y1) = CARP_TRUNK
    log(b, atlas, (x0, y0, 0.7), (x1, y1, 0.7), 0.7, region="charred", seed=234)
    log(b, atlas, (4.6, 4.8, 0.3), (6.4, 6.0, 0.25), 0.25, region="charred", seed=235)
    return b


def paint_carpentry_ground(h, w):
    c = ground.canvas(h, w, 19.0, 19.0, seed=410, half_x=8.2, half_y=8.2, sharp=3.0)
    ground.debris(c, [(-3.6, 0.0, 6.0), (1.6, 0.4, 2.5)], colour="#C9A86E", density=0.78)  # chips
    ground.ash(c, [(0.6, 5.6, 1.2)])
    ground.debris(c, [(5.4, 5.4, 2.0)], colour="#B89A66", density=0.8)  # bark shreds by the billets
    return c.done()


# ------------------------------------------------------------------ Stone yard (15 x 15 m)

STONE_SHELTER = (-3.6, -4.9, 5.0, 4.0, 0.0)
TRIPOD = (3.4, -2.6)  # foot of the lifting tripod, its head 9 m up


def quern_blank(b, atlas, x: float, y: float, angle: float = 0.0, scale: float = 1.0, seed: int = 0) -> None:
    """A slab of sandstone roughed out for a saddle quern: long, flat, its edges still rough."""
    from neolithic_art.camps import _blob

    c, s = math.cos(angle), math.sin(angle)
    for k, (dx, r, hgt) in enumerate(((-0.45, 0.75, 0.42), (0.45, 0.7, 0.4))):
        _blob(
            b,
            (x + dx * c * scale, y + dx * s * scale, 0.0),
            r * scale,
            hgt * scale,
            atlas.uv("daub_plain", 0.1, 0.3, 0.5, 0.65),  # buff sandstone
            seed + k,
            squash=0.6,
            sides=8,
            stacks=2,
        )


def nodule_heap(b, atlas, x: float, y: float, rx: float, ry: float, h: float, count: int, size: float, seed: int):
    """A heap of flint nodules brought from the loam pits: loam under them, nodules in their pale cortex and
    nodules split open, black (half and half), piled over it and rolled to its foot."""
    import numpy as np
    from neolithic_art.camps import _blob

    dome(b, atlas, "earth", x, y, rx * 0.85, ry * 0.85, h * 0.75, seed=seed, lump=0.18, sides=12, stacks=4)
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0.0, 1.1))
        px, py = x + rx * d * math.cos(a), y + ry * d * math.sin(a)
        z = h * math.sqrt(max(0.0, 1 - d * d))
        r = size * rng.uniform(0.7, 1.3)
        uv = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9) if k % 2 else atlas.uv("flint", 0.3, 0.05, 0.6, 0.2)
        _blob(
            b,
            (px, py, z - r * 0.45),
            r,
            r * rng.uniform(0.6, 0.9),
            uv,
            seed + 10 + k,
            squash=rng.uniform(0.7, 1.2),
            sides=6,
            stacks=2,
        )


def rock_heap(b, atlas, x: float, y: float, r: float, count: int, size: float, seed: int) -> None:
    """Angular blocks and blanks of dark green adze rock, piled in courses that narrow upwards."""
    import numpy as np
    from neolithic_art.camps import _blob

    rng = np.random.RandomState(seed)
    layers = 4
    per = [max(1, round(count * (layers - k) / sum(range(1, layers + 1)))) for k in range(layers)]
    for layer, n in enumerate(per):
        ring = r * (1 - layer / layers)
        for k in range(n):
            a, d = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3) + layer, ring * math.sqrt(rng.uniform(0.15, 1.0))
            s = size * rng.uniform(0.8, 1.4)
            # Blocky, as split from the outcrop: five faces round, three courses high, standing proud
            # of the heap (low squashed blobs read as a flat crust close up).
            _blob(
                b,
                (x + d * math.cos(a), y + d * math.sin(a), layer * size * 0.7),
                s,
                s * rng.uniform(0.6, 0.9),
                atlas.uv("amphibolite"),
                seed + 10 * layer + k,
                squash=rng.uniform(0.7, 1.05),
                sides=5,
                stacks=3,
            )


def lifting_tripod(b, atlas, x: float, y: float, height: float = 9.0, seed: int = 0) -> None:
    """Three poles lashed at the head, a cord down to a quern block hanging in a sling (a reconstruction: cord
    and timber are attested, such a tripod is not)."""
    head = (x, y, height)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        foot = (x + 2.3 * math.cos(a), y + 2.3 * math.sin(a), 0.0)
        log(b, atlas, foot, (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), height + 0.5), 0.25, seed=seed + k)
    # The lashing and the cord, the block in its sling of cord.
    b.tube([(x, y, height - 0.3), (x, y, height + 0.2)], [0.34, 0.34], 6, atlas.uv("cord"))
    b.tube([head, (x, y, 2.4)], [0.07, 0.07], 4, atlas.uv("cord"))
    quern_blank(b, atlas, x, y - 0.05, angle=0.5, scale=1.0, seed=seed + 5)
    sub = MeshBuilder()
    quern_blank(sub, atlas, 0.0, 0.0, angle=0.5, scale=1.1, seed=seed + 6)
    sub.translate((x, y, 1.3))
    b.extend(sub)
    for sx in (-1, 1):
        b.tube(
            [(x + sx * 0.6, y - 0.35, 1.4), (x, y, 2.4), (x - sx * 0.6, y + 0.35, 1.4)], [0.05] * 3, 4, atlas.uv("cord")
        )


def build_stone_yard(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = STONE_SHELTER
    shelter(b, atlas, Place(x, y, a), w, ln, eave=4.8, pitch=45.0, seed=601, walls=("x-",))
    # Under the shelter: baskets of nodules, a seat to test them at, blanks waiting.
    for k, (bx, by) in enumerate([(-4.9, -6.0), (-4.6, -3.9), (-2.4, -6.4)]):
        basket(b, atlas, bx, by, fill="flint", seed=610 + k)
    block(b, atlas, -2.6, -4.2, radius=0.45, height=0.8, seed=614)
    stones(b, atlas, -1.8, -3.4, 0.6, 5, 0.22, "flint", seed=615, height=0.0)
    # The heap of flint nodules, dark broken faces among the pale cortex: the yard's largest mass.
    nodule_heap(b, atlas, -3.6, 2.4, 2.8, 2.4, 2.5, count=120, size=0.42, seed=620)
    stones(b, atlas, -1.0, 1.0, 0.9, 6, 0.3, "flint", seed=660, height=0.0)
    stones(b, atlas, -6.2, -1.4, 0.9, 10, 0.3, "flint", seed=662)
    basket(b, atlas, -5.4, -2.6, fill="flint", seed=664)
    # Quern blanks stacked, waiting for the pecking.
    for k, (qx, qy, qz, qa) in enumerate([(-5.4, 6.0, 0.0, 0.2), (-5.0, 6.4, 0.0, -0.1), (-5.2, 6.1, 0.42, 0.4)]):
        sub = MeshBuilder()
        quern_blank(sub, atlas, 0.0, 0.0, angle=qa, scale=1.0, seed=680 + 2 * k)
        sub.translate((qx, qy, qz))
        b.extend(sub)
    # The heap of adze rock: dark green blocks and blanks.
    rock_heap(b, atlas, 4.2, 4.4, 2.1, 34, 0.62, seed=670)
    # Querns: finished ones in a row at the front, blanks being pecked into shape.
    for k, qx in enumerate((-2.2, -0.4, 1.4)):
        quern(b, atlas, qx, 6.2, angle=math.pi / 2 + 0.15 * (k - 1), seed=700 + 3 * k)
    quern_blank(b, atlas, 1.2, 2.4, angle=0.3, seed=710)
    block(b, atlas, 2.6, 1.6, radius=0.42, height=0.75, seed=712)
    stones(b, atlas, 1.6, 1.8, 0.25, 2, 0.18, "stones", seed=713, height=0.0)  # hammerstones
    quern_blank(b, atlas, -0.2, 4.0, angle=-0.4, seed=714)
    # The tall tripod lifting a quern block: the yard's signature from afar.
    lifting_tripod(b, atlas, *TRIPOD, height=9.0, seed=720)
    # The carriers' pack frames, leaning where they were put down.
    pack_frame(b, atlas, Place(5.6, 0.2, -1.2), seed=730)
    basket(b, atlas, 5.2, -4.8, fill="flint", seed=733)
    basket(b, atlas, 6.0, -3.6, fill=None, seed=734)
    return b


def build_stone_yard_foundation(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = STONE_SHELTER
    site(b, atlas, rect_of(x, y, w, ln, a), shelter_posts(x, y, w, ln, a), seed=740, height=2.8)
    stones(b, atlas, -3.0, 2.4, 1.2, 14, 0.32, "flint", seed=741)
    stones(b, atlas, 4.2, 4.2, 0.9, 8, 0.45, "amphibolite", seed=742)
    woodstack(b, atlas, Place(3.0, -2.0, 0.0), length=3.0, rows=3, radius=0.25, seed=743)
    return b


def build_stone_yard_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = STONE_SHELTER
    ruin(b, atlas, [rect_of(x, y, w + 1.0, ln + 1.0, a)], shelter_posts(x, y, w, ln, a), seed=744, heap_height=0.9)
    # Stone does not burn: the heaps stay, the tripod lies charred across them.
    nodule_heap(b, atlas, -3.6, 2.4, 2.6, 2.2, 1.8, count=70, size=0.42, seed=620)
    rock_heap(b, atlas, 4.2, 4.4, 1.9, 22, 0.62, seed=670)
    quern_blank(b, atlas, 1.2, 2.4, angle=0.3, seed=710)
    log(b, atlas, (1.4, -4.6, 0.25), (5.0, 3.6, 0.3), 0.17, region="charred", seed=745)
    log(b, atlas, (5.6, -3.4, 0.2), (2.2, 2.0, 0.35), 0.16, region="charred", seed=746)
    return b


def paint_stone_yard_ground(h, w):
    c = ground.canvas(h, w, 19.0, 19.0, seed=440, half_x=8.2, half_y=8.2, sharp=3.0)
    ground.stain(c, [(-3.6, 2.6, 4.2), (-3.4, -5.0, 3.0)], "#9A7A4A", 0.4)  # loam from the pits on the nodules
    ground.debris(c, [(-2.6, 0.8, 3.6), (-2.4, -4.0, 2.2)], colour="#3E3A36", density=0.84)  # flint spalls
    ground.debris(c, [(0.6, 3.0, 3.0), (0.0, 6.2, 3.0)], colour="#A89C8A", density=0.8)  # pecking grit
    ground.stain(c, [(4.4, 4.4, 2.6)], "#4E5446", 0.3)  # rock dust under the adze-rock heap
    return c.done()


# ------------------------------------------------------------------ Toolmaker's yard (18 x 18 m)

TOOL_SHELTER = (0.0, -5.4, 9.0, 4.4, math.pi / 2)


def build_toolmaker(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = TOOL_SHELTER
    shelter(b, atlas, Place(x, y, a), ln, w, eave=5.0, pitch=45.0, seed=301, walls=("x-",))
    # Under the shelter: hafts drying on a rack, blanks of adze rock on a board.
    top = board(b, atlas, 2.4, -5.6, 3.6, 1.2, seed=310)
    for k in range(5):
        stones(b, atlas, 1.0 + k * 0.7, -5.6, 0.05, 1, 0.3, "amphibolite", seed=311 + k, height=0.0)
    del top
    # The hafts seasoning on a tall rack, and the white heap of knapping waste: the yard's signature.
    haft_rack(b, atlas, Place(-6.6, -3.0, math.pi / 2), width=4.4, height=6.4, seed=302)
    # A low, spread heap (a tall white dome read as a boulder), flecked all over with dark flint.
    dome(b, atlas, "bone", -6.2, 6.0, 3.0, 2.5, 0.4, seed=326, lump=0.14, uv=atlas.uv("bone", 0.1, 0.1, 0.4, 0.4))
    waste_flecks(b, atlas, -6.2, 6.0, 3.0, 2.5, 0.4, count=140, seed=327)
    # The knapping floor: seats, cores and nodules.
    for k, (sx, sy) in enumerate([(-4.0, 1.2), (-1.4, 2.6), (-4.6, 4.0)]):
        block(b, atlas, sx, sy, radius=0.45, height=0.8, seed=320 + k)
    stones(b, atlas, -2.6, 0.4, 1.2, 16, 0.4, "flint", seed=323)
    stones(b, atlas, -3.4, 6.4, 1.2, 14, 0.4, "flint", seed=324)
    basket(b, atlas, -2.8, 4.6, fill="flint", seed=325)
    # Grinding the adzes: sandstone slabs with water, a heap of amphibolite.
    grinding_slab(b, atlas, 3.2, 1.4, angle=0.3, seed=330)
    grinding_slab(b, atlas, 5.8, 3.6, angle=2.0, seed=333)
    stones(b, atlas, 6.2, -0.8, 1.4, 12, 0.5, "amphibolite", seed=336)
    hearth(b, atlas, 1.0, 5.6, radius=0.75, seed=337)
    goods_hide(b, atlas, Place(-0.6, 3.2, 0.4), 2.4, 1.8, "flint", seed=345)
    goods_hide(b, atlas, Place(3.6, -2.0, -0.3), 2.2, 1.6, "adze", seed=346)
    basket(b, atlas, 6.6, 1.6, fill="flint", seed=347)
    hide_frame(b, atlas, Place(5.4, 6.8, 0.0), width=3.0, height=3.6, region="hide_plain", seed=338)
    return b


def build_toolmaker_foundation(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = TOOL_SHELTER
    site(b, atlas, rect_of(x, y, w, ln, a), shelter_posts(x, y, ln, w, a), seed=340, height=2.8)
    stones(b, atlas, -2.6, 1.0, 1.2, 14, 0.3, "flint", seed=341)
    woodstack(b, atlas, Place(4.0, 2.5, 0.0), length=3.0, rows=3, radius=0.25, seed=342)
    return b


def build_toolmaker_ruin(atlas):
    b = MeshBuilder()
    x, y, w, ln, a = TOOL_SHELTER
    ruin(b, atlas, [rect_of(x, y, w + 1.0, ln + 1.0, a)], shelter_posts(x, y, ln, w, a), seed=343, heap_height=0.9)
    stones(b, atlas, -2.6, 0.4, 1.2, 12, 0.3, "flint", seed=323)
    grinding_slab(b, atlas, 3.2, 1.4, angle=0.3, seed=330)
    return b


def paint_toolmaker_ground(h, w):
    c = ground.canvas(h, w, 23.0, 23.0, seed=420, half_x=10.2, half_y=10.2, sharp=3.0)
    ground.debris(c, [(-3.0, 2.0, 4.5), (-6.2, 6.0, 3.6)], colour="#E4DCCA", density=0.74)  # knapping debris
    ground.debris(c, [(-3.0, 2.0, 4.0)], colour="#4A4038", density=0.86)  # dark flint flakes
    ground.stain(c, [(3.2, 1.4, 2.2), (5.8, 3.6, 2.2)], "#5E5A4E", 0.45)  # grinding mud
    ground.ash(c, [(1.0, 5.6, 1.0)])
    return c.done()


# ------------------------------------------------------------------ Exchange place (24 x 24 m)

EX_SHELTERS = [(-6.2, -5.8, 5.6, 4.6, 0.0), (6.4, -5.4, 5.2, 4.6, 0.0)]
EX_GOODS = [
    (-3.6, 4.2, 0.3, "flint"),
    (3.8, 4.6, -0.4, "adze"),
    (-6.6, 0.6, 1.4, "shell"),
    (6.8, 0.8, 1.7, "pots"),
    (0.4, 7.4, 0.1, "shell"),
    (-1.8, -4.8, 0.2, "flint"),
]


def build_exchange(atlas):
    b = MeshBuilder()
    for k, (x, y, w, ln, a) in enumerate(EX_SHELTERS):
        shelter(b, atlas, Place(x, y, a), w, ln, eave=4.6, pitch=42.0, seed=401 + k)
    # Racks of goods: shell beads, hides, flint blades bundled.
    for k, (rx, ry, ra) in enumerate([(-8.4, 3.6, 0.3), (8.6, 3.0, -0.3), (0.0, -9.6, 0.0)]):
        place = Place(rx, ry, ra)
        spots = rack(b, atlas, place, width=3.8, height=3.4, levels=1, seed=410 + k)
        if k == 0:
            bead_strings(b, atlas, place, (-0.8, 0.0, 3.2), count=4, seed=420)
            hanging_hide(b, atlas, place, (0.9, 0.0, 3.2), width=1.6, drop=2.0, region="hide", seed=421)
        elif k == 1:
            hanging_hide(b, atlas, place, (-0.8, 0.0, 3.2), width=1.6, drop=2.0, region="hide_plain", seed=422)
            bead_strings(b, atlas, place, (0.9, 0.0, 3.2), count=3, seed=423)
        else:
            hanging_hide(b, atlas, place, (0.0, 0.0, 3.2), width=3.0, drop=2.2, region="hide", seed=424)
        del spots
    # Boards with flint blades, adze blanks and pots.
    top = board(b, atlas, -4.2, 6.6, 3.4, 1.0, angle=0.2, seed=430)
    stones(b, atlas, -4.2, 6.6, 1.2, 8, 0.14, "flint", seed=431, height=0.0)
    top = board(b, atlas, 4.4, 6.8, 3.4, 1.0, angle=-0.2, seed=432)
    for k in range(4):
        stones(b, atlas, 3.2 + k * 0.8, 6.8 - k * 0.15, 0.05, 1, 0.18, "amphibolite", seed=433 + k, height=0.0)
    del top
    for k, (jx, jy) in enumerate(
        [(-6.6, -2.2), (-5.8, -1.6), (-6.4, -1.0), (6.4, -1.4), (7.2, -2.0), (0.8, 9.4), (-0.4, 9.8)]
    ):
        jar(b, atlas, jx, jy, scale=0.8 + 0.2 * (k % 2), seed=440 + k)
    for k, (bx, by) in enumerate([(-1.0, 8.6), (1.8, 8.4)]):
        bowl(b, atlas, bx, by, seed=450 + k)
    for k, (gx, gy, ga, goods) in enumerate(EX_GOODS):
        goods_hide(b, atlas, Place(gx, gy, ga), 2.6, 1.9, goods, seed=500 + 10 * k)
    stones(b, atlas, -9.0, -1.4, 1.0, 12, 0.3, "flint", seed=470)
    basket(b, atlas, -8.4, -3.0, fill="flint", seed=471)
    basket(b, atlas, 9.0, -2.6, fill="grain", seed=472)
    # Bundles and packs of the carriers, a hearth to sit at.
    bundle(b, atlas, Place(-7.0, -6.4, 0.4), length=1.6, radius=0.45, seed=460, region="hide_plain")
    bundle(b, atlas, Place(6.4, -6.0, -0.3), length=1.5, radius=0.42, seed=461)
    pack_frame(b, atlas, Place(-2.8, -3.6, 0.6), seed=462)
    pack_frame(b, atlas, Place(3.0, -3.2, -0.5), seed=463)
    hearth(b, atlas, 0.0, 0.6, radius=1.0, seed=464)
    for k, a in enumerate((0.3, 2.4, 4.4)):
        log(
            b,
            atlas,
            (2.8 * math.cos(a) - 0.9 * math.sin(a), 0.6 + 2.8 * math.sin(a) + 0.9 * math.cos(a), 0.35),
            (2.8 * math.cos(a) + 0.9 * math.sin(a), 0.6 + 2.8 * math.sin(a) - 0.9 * math.cos(a), 0.35),
            0.32,
            seed=465 + k,
        )
    # Tall poles hung with shell strings and painted hides at the front of the place, a hide stretched on a
    # frame, pots stacked for exchange: seen from afar.
    goods_pole(b, atlas, -9.4, 9.4, height=9.5, angle=-math.pi / 4, seed=480)
    goods_pole(b, atlas, 9.4, 9.4, height=9.0, angle=math.pi / 4, seed=484)
    hide_frame(b, atlas, Place(-9.6, -9.2, math.pi / 4), width=3.0, height=3.6, region="hide_plain", seed=488)
    pot_stack(b, atlas, 9.2, -9.4, seed=490)
    b.prop_point("hearth", (0.0, 0.6, 0.2))
    return b


def build_exchange_foundation(atlas):
    b = MeshBuilder()
    for k, (x, y, w, ln, a) in enumerate(EX_SHELTERS):
        site(b, atlas, rect_of(x, y, w, ln, a), shelter_posts(x, y, w, ln, a), seed=480 + k, height=2.6)
    for k, (sx, sy) in enumerate([(-9.4, 9.4), (9.4, 9.4)]):
        stake(b, atlas, sx, sy, 3.2, 0.26, seed=482 + k)
    woodstack(b, atlas, Place(0.0, 4.0, 0.0), length=3.0, rows=3, radius=0.25, seed=486)
    return b


def build_exchange_ruin(atlas):
    b = MeshBuilder()
    rects = [rect_of(x, y, w + 1.0, ln + 1.0, a) for x, y, w, ln, a in EX_SHELTERS]
    posts = [p for x, y, w, ln, a in EX_SHELTERS for p in shelter_posts(x, y, w, ln, a)]
    ruin(b, atlas, rects, posts, seed=487, heap_height=0.8)
    for k, (jx, jy) in enumerate([(-4.0, 6.0), (4.0, 6.6), (0.6, 9.0)]):
        bowl(b, atlas, jx, jy, seed=490 + k)
    return b


def paint_exchange_ground(h, w):
    c = ground.canvas(h, w, 28.0, 28.0, seed=430, half_x=12.4, half_y=12.4, sharp=2.6)
    ground.ash(c, [(0.0, 0.6, 1.4)])
    ground.debris(c, [(-4.2, 6.6, 3.0), (0.0, 0.0, 9.0)], colour="#E4DCCA", density=0.88)
    ground.debris(c, [(-8.4, 3.6, 2.5)], colour="#D07A52", density=0.9)  # broken shell beads
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "storage_pits_ground": Ground("storage_pits_ground", 20.0, 20.0, paint_pits_ground, pixels_per_metre=26.0),
    "carpentry_yard_ground": Ground("carpentry_yard_ground", 19.0, 19.0, paint_carpentry_ground, pixels_per_metre=26.0),
    "stone_yard_ground": Ground("stone_yard_ground", 19.0, 19.0, paint_stone_yard_ground, pixels_per_metre=26.0),
    "toolmaker_ground": Ground("toolmaker_ground", 23.0, 23.0, paint_toolmaker_ground, pixels_per_metre=22.0),
    "exchange_place_ground": Ground("exchange_place_ground", 28.0, 28.0, paint_exchange_ground, pixels_per_metre=18.0),
}

ACTORS = []
for name, ground_name, what, size, extra in [
    (
        "storage_pits",
        "storage_pits_ground",
        "Storage pits: sealed beehive pits and a thatched shelter with jars, sacks and sheaves.",
        "medium",
        [],
    ),
    (
        "carpentry_yard",
        "carpentry_yard_ground",
        "Carpentry yard: oak trunks split with wedges, planks, a charring fire, billets and bark.",
        "medium",
        [("particle/smoke_light.xml", "hearth")],
    ),
    (
        "stone_yard",
        "stone_yard_ground",
        "Stone yard: heaps of flint nodules and adze rock, querns being shaped, a lifting tripod, a shelter.",
        "medium",
        [],
    ),
    (
        "toolmaker",
        "toolmaker_ground",
        "Toolmaker's yard: knapping floor, grinding slabs for adzes, hafts drying under a shelter.",
        "medium",
        [],
    ),
    (
        "exchange_place",
        "exchange_place_ground",
        "Exchange place: open ground with racks of shell beads and hides, boards of blades and adze blanks, pots.",
        "large",
        [("particle/smoke_light.xml", "hearth")],
    ),
]:
    ACTORS += [
        Actor(name, name, ground=GROUNDS[ground_name], props=extra, destruction=size, comment=what),
        Actor(
            f"fndn_{name}",
            f"fndn_{name}",
            kind="foundation",
            ground=GROUNDS[ground_name],
            comment=f"Foundation of the {what.split(':')[0]}.",
        ),
        Actor(f"{name}_rubble", f"{name}_rubble", kind="rubble", comment=f"Burnt ruin of the {what.split(':')[0]}."),
    ]

MESHES = {
    "storage_pits": build_pits,
    "fndn_storage_pits": build_pits_foundation,
    "storage_pits_rubble": build_pits_ruin,
    "carpentry_yard": build_carpentry,
    "fndn_carpentry_yard": build_carpentry_foundation,
    "carpentry_yard_rubble": build_carpentry_ruin,
    "stone_yard": build_stone_yard,
    "fndn_stone_yard": build_stone_yard_foundation,
    "stone_yard_rubble": build_stone_yard_ruin,
    "toolmaker": build_toolmaker,
    "fndn_toolmaker": build_toolmaker_foundation,
    "toolmaker_rubble": build_toolmaker_ruin,
    "exchange_place": build_exchange,
    "fndn_exchange_place": build_exchange_foundation,
    "exchange_place_rubble": build_exchange_ruin,
}

STRUCTURE = Structure("yards", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)

if __name__ == "__main__":
    main(STRUCTURE)
