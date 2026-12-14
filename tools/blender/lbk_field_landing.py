"""Emmer field and River landing of Linear Pottery, with foundations, ruins and decals.

    blender -b --factory-startup --python tools/blender/lbk_field_landing.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, 5.1): small, permanent garden plots worked by hoe and
digging stick (no plough), emmer and einkorn with peas, lentils and flax. The low fence and the heap
of cleared stones are hypotheses. The River landing is the design's hypothesis (docs/civs/
linear-pottery.md, section 14): a log jetty on posts and a dugout hollowed by fire and adze on the bank.

The field's crops stand to a person's chest (emmer about 1.1 m, scaled like the people): they are
alpha-tested cards with their own texture and actor (`neolithic_art/lbk_crop.py`), emmer in rows, peas
and lentils in low tufts, flax in a strip with its blue flowers; the decal is the hoed soil.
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
    dome,
    half_log,
    hearth,
    log,
    rack,
    ruin,
    sheaf,
    shelter,
    stake,
    stones,
    wattle_fence,
    woodstack,
)
from neolithic_art.structures import Actor, Ground, Structure, main
from neolithic_art.texture import hex_rgb, mix, smoothstep


# ------------------------------------------------------------------ Emmer field (28 x 28 m)

HALF = 12.6  # the worked ground
# Plots (x0, y0, x1, y1): emmer stands in the two large ones; the strips are pulses and flax.
EMMER = [(-12.0, -12.0, -1.0, 12.0), (1.0, -12.0, 12.0, 4.0)]
PULSES = (1.0, 5.4, 12.0, 8.6)
FLAX = (1.0, 9.6, 12.0, 12.0)
CROP = 1.45  # emmer height


def build_field(atlas):
    b = MeshBuilder()
    b.prop_point("crop", (0.0, 0.0, 0.0))  # the standing crops, an actor of their own (lbk_crop.py)
    # A low wattle fence on the two sides towards the woods (+X, -Y), gaps for the paths.
    wattle_fence(b, atlas, [(-13.4, -13.4), (-1.6, -13.4)], height=1.5, seed=1210)
    wattle_fence(b, atlas, [(1.6, -13.4), (13.4, -13.4), (13.4, 4.0)], height=1.5, seed=1211)
    for k, (sx, sy) in enumerate([(-13.4, 13.4), (13.4, 13.4), (-13.4, 0.0)]):
        stake(b, atlas, sx, sy, 2.4, 0.14, seed=1215 + k)
    # Cleared stones heaped at a corner, the hoe and digging stick left at the end of a row.
    stones(b, atlas, -12.6, 13.0, 1.0, 14, 0.34, "stones", seed=1220)
    log(b, atlas, (0.0, -10.0, 0.1), (0.4, -7.6, 0.12), 0.05, seed=1221)
    log(b, atlas, (-0.2, -7.8, 0.12), (0.4, -7.7, 0.3), 0.08, region="bone", seed=1222)  # antler blade
    log(b, atlas, (0.3, 2.0, 0.08), (-0.4, 5.0, 0.12), 0.05, seed=1223)
    basket(b, atlas, 0.0, 4.6, fill=None, seed=1224)
    for k, (sx, sy) in enumerate([(2.2, 4.6), (3.0, 4.7), (3.8, 4.5)]):
        sheaf(b, atlas, sx, sy, height=1.8, radius=0.3, lean=0.2, seed=1225 + k)
    return b


def paint_field_ground(h, w):
    c = ground.canvas(h, w, 30.0, 30.0, seed=1200, half_x=HALF + 0.6, half_y=HALF + 0.6, sharp=6.0, opacity=0.95)
    # Hoed soil everywhere, then the crops on their plots.
    ground.furrows(c, (-HALF, -HALF, HALF, HALF), spacing=0.9, colour="#5A452E")
    rows = c.noise(1.2, 11)
    # Under the crops: straw-strewn soil under the emmer, green under the pulses and the flax.
    for rects, colour in ((EMMER, "#6E5E3A"), ([PULSES], "#4C5A2C"), ([FLAX], "#4E5A3E")):
        for x0, y0, x1, y1 in rects:
            inside = ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float)
            c.rgb = mix(c.rgb, hex_rgb(colour), (inside * (0.5 + 0.3 * rows))[..., None])
    # A path between the plots.
    path = ((np.abs(c.x) < 1.0) | ((c.x > 0) & (np.abs(c.y - 4.7) < 0.6))) & (np.abs(c.y) < HALF)
    c.rgb = mix(c.rgb, hex_rgb("#7A6448"), path[..., None] * 0.8)
    return c.done()


def build_field_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.2, 0.14, seed=1240 + k, region="split")
    pts = [(-HALF, -HALF, 1.8), (HALF, -HALF, 1.8), (HALF, HALF, 1.8), (-HALF, HALF, 1.8), (-HALF, -HALF, 1.8)]
    b.tube(pts, [0.035] * 5, 4, atlas.uv("cord"))
    stones(b, atlas, -10.0, 10.0, 1.0, 10, 0.3, "stones", seed=1245)
    basket(b, atlas, 2.0, 2.0, fill="grain", seed=1246)
    return b


def build_field_ruin(atlas):
    """A trampled, burnt field: charred stubble in patches, the fence down."""
    b = MeshBuilder()
    rng = np.random.RandomState(1250)
    for k in range(40):
        x, y = rng.uniform(-11, 11), rng.uniform(-11, 11)
        dome(
            b,
            atlas,
            "charred",
            x,
            y,
            rng.uniform(0.8, 1.6),
            rng.uniform(0.8, 1.6),
            0.25,
            seed=1251 + k,
            sides=7,
            stacks=2,
        )
    for k in range(6):
        x = -12 + k * 4.4
        log(b, atlas, (x, -13.6, 0.2), (x + 3.2, -13.0, 0.25), 0.12, region="charred", seed=1300 + k)
    return b


# ------------------------------------------------------------------ River landing (22 x 22 m)
# The front (+Y) is the water side: the engine checks that the front of a dock's obstruction is in water.

JETTY = (-3.0, 3.0, -0.5, 13.5)  # x0, x1, y0, y1 of the deck: 6 x 14 m, as far out as the Gaul dock
DECK = 0.9


def jetty(b: MeshBuilder, atlas, seed: int = 0) -> None:
    """A deck of logs laid across stringers, on pairs of posts driven into the river bed."""
    x0, x1, y0, y1 = JETTY
    for k, y in enumerate(np.arange(y0 + 1.0, y1 + 0.01, 2.25)):
        for sx in (x0 + 0.1, 0.0, x1 - 0.1):
            b.post(
                (sx, y, -4.0),
                4.0 + DECK + 0.9,
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 10 * k + int(sx > 0),
            )
    for sx in (x0 + 0.1, 0.0, x1 - 0.1):
        log(b, atlas, (sx, y0 - 0.5, DECK - 0.25), (sx, y1 + 0.3, DECK - 0.25), 0.2, seed=seed + 90 + int(sx * 10))
    n = round((y1 - y0) / 0.46)
    rng = np.random.RandomState(seed)
    for k in range(n):
        y = y0 + (k + 0.5) * (y1 - y0) / n
        over = rng.uniform(0.2, 0.5)
        log(
            b,
            atlas,
            (x0 - over, y, DECK),
            (x1 + rng.uniform(0.2, 0.5), y + rng.uniform(-0.05, 0.05), DECK),
            0.22,
            seed=seed + 100 + k,
        )


def dugout(
    b: MeshBuilder,
    atlas,
    x: float,
    y: float,
    length: float,
    radius: float,
    angle: float,
    z: float,
    worked: float,
    seed: int = 0,
) -> None:
    """A dugout canoe of one oak trunk on its side of bark: hollowed by fire (charred inside) and
    adze over `worked` of its length; the rest of the top is still the split face."""
    c, s = math.cos(angle), math.sin(angle)

    def p(u: float, v: float, h: float = 0.0) -> tuple[float, float, float]:
        return (x + u * c - v * s, y + u * s + v * c, z + h)

    half_log(b, atlas, p(-length / 2, 0.0, radius), p(length / 2, 0.0, radius), radius, seed=seed)
    # The hollow: a charred floor sunk into the top, its rims standing.
    h0, h1 = -length / 2 + 0.6, -length / 2 + 0.6 + (length - 1.2) * worked
    w = radius * 0.72
    floor = [p(h0, -w, radius * 0.55), p(h1, -w, radius * 0.55), p(h1, w, radius * 0.55), p(h0, w, radius * 0.55)]
    b.quad(*floor, uv=atlas.uv("charred", 0.1, 0.1, 0.9, 0.9), outward_from=p((h0 + h1) / 2, 0.0, -1.0))
    for side in (-1, 1):
        wall = [
            p(h0, side * w, radius * 0.55),
            p(h1, side * w, radius * 0.55),
            p(h1, side * w, radius + 0.01),
            p(h0, side * w, radius + 0.01),
        ]
        b.quad(*wall, uv=atlas.uv("charred", 0.2, 0.2, 0.8, 0.6), outward_from=p((h0 + h1) / 2, -side * 2.0, radius))
    for u in (h0, h1):
        end = [p(u, -w, radius * 0.55), p(u, w, radius * 0.55), p(u, w, radius + 0.01), p(u, -w, radius + 0.01)]
        b.quad(*end, uv=atlas.uv("charred", 0.2, 0.2, 0.8, 0.6), outward_from=p(0.0, 0.0, radius))


def fish_rack(b: MeshBuilder, atlas, place: Place, width: float = 4.0, seed: int = 0) -> None:
    """A rack of fish split and hung to dry over the smoke (fish shown as dark, slender bundles)."""
    spots = rack(b, atlas, place, width=width, height=3.4, levels=2, seed=seed)
    rng = np.random.RandomState(seed)
    for k, (sx, sy, sz) in enumerate(spots):
        for d in (-0.22, 0.22):
            dx, dy = d * math.cos(place.angle), d * math.sin(place.angle)
            ln = rng.uniform(0.9, 1.2)
            b.tube(
                [(sx + dx, sy + dy, sz), (sx + dx, sy + dy, sz - ln * 0.5), (sx + dx, sy + dy, sz - ln)],
                [(0.05, 0.04), (0.2, 0.06), (0.05, 0.03)],
                5,
                atlas.uv("amphibolite", 0.2, 0.2, 0.8, 0.8),
                seed=seed + 10 * k + (d > 0),
            )


def net_frame(b: MeshBuilder, atlas, place: Place, seed: int = 0) -> None:
    """A net hung between two poles to dry: a sagging mesh of cords."""
    width, top = 4.4, 3.6
    for sx in (-1, 1):
        log(b, atlas, place((sx * width / 2, 0.0, 0.0)), place((sx * width / 2, 0.0, top + 0.4)), 0.1, seed=seed + sx)
    for k in range(7):
        z = top - k * 0.42
        pts = [place((-width / 2 + width * t / 6, 0.0, z - 0.25 * math.sin(math.pi * t / 6))) for t in range(7)]
        b.tube(pts, [0.03] * 7, 4, atlas.uv("cord"), seed=seed + 10 + k)
    for k in range(9):
        x = -width / 2 + width * k / 8
        sag = 0.25 * math.sin(math.pi * k / 8)
        b.tube([place((x, 0.0, top - sag)), place((x, 0.0, top - sag - 2.6))], [0.03, 0.03], 4, atlas.uv("cord"))


def build_landing(atlas):
    b = MeshBuilder()
    jetty(b, atlas, seed=1400)
    # A dugout moored at the jetty, afloat; a painted hide on a pole at the jetty's root: the owner's mark.
    dugout(b, atlas, 4.6, 9.0, 8.5, 0.62, math.pi / 2, -0.7, worked=1.0, seed=1455)
    log(b, atlas, (3.4, 9.0, DECK), (4.2, 9.2, 0.0), 0.04, region="cord", seed=1456, caps=False)
    from neolithic_art.lbk_parts import goods_pole

    goods_pole(b, atlas, -3.6, -0.4, height=8.0, angle=0.0, seed=1457)
    fish_rack(b, atlas, Place(7.6, -4.0, math.pi / 2), width=4.4, seed=1460)
    net_frame(b, atlas, Place(7.0, 3.0, math.pi / 2 + 0.2), seed=1465)
    # The bank: a dugout on blocks being hollowed, a fire to char it, its adze chips.
    for u in (-3.0, 0.0, 3.0):
        block(b, atlas, -5.2 + u * 0.1, -3.6 + u, radius=0.35, height=0.5, seed=1410 + int(u))
    dugout(b, atlas, -5.0, -3.6, 9.0, 0.75, math.pi / 2, 0.5, worked=0.6, seed=1420)
    hearth(b, atlas, -2.4, -6.8, radius=0.7, seed=1425)
    woodstack(b, atlas, Place(-8.6, -6.0, math.pi / 2), length=2.6, rows=3, radius=0.22, seed=1426)
    # A finished dugout drawn up on the bank beside the jetty, paddles on a rack.
    place = Place(2.4, -8.6, 0.3)
    spots = rack(b, atlas, place, width=3.0, height=2.6, levels=1, seed=1435)
    for k, (sx, sy, sz) in enumerate(spots[:3]):
        b.tube([(sx - 0.3, sy + 0.5, 0.0), (sx, sy, sz)], [0.06, 0.06], 5, atlas.uv("split"), seed=1436 + k)
        b.tube(
            [(sx - 0.45, sy + 0.75, -0.2), (sx - 0.3, sy + 0.5, 0.0), (sx - 0.15, sy + 0.25, 0.7)],
            [0.02, 0.22, 0.06],
            6,
            atlas.uv("split"),
            seed=1440 + k,
        )
    shelter(b, atlas, Place(-7.0, -8.0, 0.0), 4.4, 3.8, eave=4.8, pitch=42.0, seed=1445, walls=("y-",))
    basket(b, atlas, -6.2, -8.6, fill="flint", seed=1450)
    basket(b, atlas, 2.2, -0.6, fill="grain", seed=1451)
    b.prop_point("hearth", (-2.4, -6.8, 0.2))
    return b


def build_landing_foundation(atlas):
    b = MeshBuilder()
    x0, x1, y0, y1 = JETTY
    for k, y in enumerate(np.arange(y0 + 1.0, y1 + 0.01, 4.5)):
        for sx in (x0 + 0.1, x1 - 0.1):
            b.post(
                (sx, y, -4.0),
                4.0 + DECK + 0.3,
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                seed=1460 + 2 * k + int(sx > 0),
            )
    half_log(b, atlas, (-5.0, -8.0, 0.75), (-5.0, 1.0, 0.75), 0.75, seed=1470)  # the trunk for the dugout
    woodstack(b, atlas, Place(4.0, -5.0, 0.0), length=3.0, rows=3, radius=0.24, seed=1471)
    return b


def build_landing_ruin(atlas):
    b = MeshBuilder()
    x0, x1, y0, y1 = JETTY
    posts = [(sx, y) for y in np.arange(y0 + 1.0, y1 + 0.01, 2.25) for sx in (x0 + 0.1, x1 - 0.1)]
    ruin(b, atlas, [(-9.0, -10.0, -5.0, -6.0), (-6.0, -8.0, -4.0, 1.0)], posts, seed=1480, heap_height=0.6)
    return b


def paint_landing_ground(h, w):
    c = ground.canvas(h, w, 24.0, 24.0, seed=1400, half_x=10.4, half_y=10.4, sharp=2.6)
    shore = c.y + (c.noise(2.0, 41) - 0.5) * 4.0  # a ragged waterline, not a straight cut
    land = smoothstep(2.0, -1.0, shore)  # the bank fades out into the water
    c.alpha = c.alpha * land
    ground.debris(c, [(-5.0, -3.6, 4.0)], colour="#C9A86E", density=0.78)  # adze chips
    ground.ash(c, [(-2.4, -6.8, 1.0)])
    ground.stain(c, [(0.0, 0.0, 4.0), (3.0, -2.0, 4.5)], "#4E4232", 0.5)  # wet, trodden mud
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "field_ground": Ground("field_ground", 30.0, 30.0, paint_field_ground, pixels_per_metre=34.0, normal_strength=3.0),
    "river_landing_ground": Ground("river_landing_ground", 24.0, 24.0, paint_landing_ground, pixels_per_metre=20.0),
}

ACTORS = [
    Actor(
        "field",
        "field",
        ground=GROUNDS["field_ground"],
        destruction="medium",
        garrison=False,
        comment="Emmer field: plots of emmer to the chest, strips of peas, lentils and flax, a low fence.",
        props=[("structures/neolithic/field_crop.xml", "crop")],
    ),
    Actor(
        "fndn_field",
        "fndn_field",
        kind="foundation",
        ground=GROUNDS["field_ground"],
        comment="Foundation of the Emmer field: the plot staked out and hoed.",
    ),
    Actor("field_rubble", "field_rubble", kind="rubble", comment="Burnt ruin of an Emmer field."),
    Actor(
        "river_landing",
        "river_landing",
        ground=GROUNDS["river_landing_ground"],
        props=[("particle/smoke_light.xml", "hearth")],
        destruction="medium",
        comment="River landing: a log jetty on posts, a dugout hollowed by fire on the bank, another drawn up.",
    ),
    Actor(
        "fndn_river_landing",
        "fndn_river_landing",
        kind="foundation",
        ground=GROUNDS["river_landing_ground"],
        comment="Foundation of the River landing.",
    ),
    Actor("river_landing_rubble", "river_landing_rubble", kind="rubble", comment="Burnt ruin of the River landing."),
]

MESHES = {
    "field": build_field,
    "fndn_field": build_field_foundation,
    "field_rubble": build_field_ruin,
    "river_landing": build_landing,
    "fndn_river_landing": build_landing_foundation,
    "river_landing_rubble": build_landing_ruin,
}

STRUCTURE = Structure("field_landing", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)


def build_crop() -> None:
    """The field's standing crops: their cards, texture and actor (lbk_crop.py)."""
    from neolithic_art import lbk_crop
    from neolithic_art.collada import write_dae
    from neolithic_art.structures import ACTOR_DIR, MESH_DIR, TEXTURE_DIR, parse_args

    out = parse_args().out
    b = lbk_crop.crop(EMMER, PULSES, FLAX, CROP, seed=1260)
    b.rotate_z(math.pi)  # like every mesh (structures.main): the prop point is in the field's turned frame
    stats = write_dae(b.to_blender("field_crop"), out / MESH_DIR / "field_crop.dae")
    print(f"[art] field_crop: {stats['vertices']} vertices, {stats['triangles']} triangles")
    lbk_crop.save(out / TEXTURE_DIR)
    (out / ACTOR_DIR / "field_crop.xml").write_text(lbk_crop.actor_xml("field_crop"))


if __name__ == "__main__":
    main(STRUCTURE)
    build_crop()
