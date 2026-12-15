"""The shore and the fields of the Cardial: the Canoe landing, the Hoed plot and the Cockle bed (a Gaia
resource), each building with its foundation, its burnt ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/card_shore.py -- --out mod/art

Archaeology (docs/research/cardial.md; design docs/civs/cardial.md, sections 4, 5 and 14):
- Canoe landing: dugouts hollowed by burning and trimmed with polished adzes, transverse ribs left in the
  trunk, a mushroom-shaped bollard beside Canoe 2, possible oars or rudders (section 8, La Marmotta, Italian
  Impressa: an analogy); oak paddles at La Draga (section 8); canoes tied up beside the houses at La Marmotta
  (section 3). The landing itself is a reconstruction.
- Hoed plot: hulled wheats (emmer, einkorn) first, then naked wheat and naked six-row barley; peas and
  lentils; flax at La Marmotta (section 5); digging sticks of boxwood, composite sickles, no plough (sections 5
  and 11). Small plots and the stones cleared to their edges are a reconstruction.
- Cockle bed: cockles and dog cockles make more than 80 % of the shellfish at Cabecicos Negros (section 5). The
  bed as a map resource is a game form (design H23).

Footprints (templates): Canoe landing 22 x 22 m (its front, +Y, in the water); Hoed plot 24 x 24 m; Cockle bed
a circle of 3 m radius in shallow water.
"""

import math
import os
import sys

import numpy as np


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import card_atlas, lbk_crop
from neolithic_art import field_looks as fl
from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place, _blob
from neolithic_art.card_parts import (
    awning,
    canvas,
    coiled_basket,
    dugout,
    fish_rack,
    mooring_post,
    sandy,
    shells,
    tall_pole,
    vessel,
)
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.lbk_parts import dome, hanging_hide, log, ruin, sheaf, stake, stones, woodstack
from neolithic_art.structures import Actor, Alternative, Ground, Structure, main
from neolithic_art.texture import hex_rgb, mix, smoothstep


# ------------------------------------------------------------------ Canoe landing (22 x 22 m)

HOLLOWING = (-5.6, -4.6)  # the trunk being hollowed by fire


def build_landing(atlas):
    b = MeshBuilder()
    # Mooring posts out into the water (the front), two of them with bollards, a rail along them.
    for k in range(5):
        y = 1.6 + k * 2.3
        for sx in (-1.8, 1.8):
            b.post(
                (sx, y, -4.0),
                5.6 + (0.5 if k % 2 else 0.0),
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.19,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=3400 + k * 2 + int(sx > 0),
            )
    for sx in (-1.8, 1.8):
        log(b, atlas, (sx, 1.0, 1.2), (sx, 11.4, 1.2), 0.12, seed=3412 + int(sx > 0))
    mooring_post(b, atlas, -4.6, 2.6, height=2.2, seed=3414)
    mooring_post(b, atlas, 4.8, 3.4, height=2.2, seed=3415)
    dugout(
        b, atlas, Place(3.9, 7.8, 0.04), length=10.4, beam=1.6, depth=0.9, ribs=4, z=-0.75, seed=3420, paddles=2
    )  # Canoe 1
    dugout(
        b, atlas, Place(-3.8, 7.0, -0.05), length=6.2, beam=1.0, depth=0.6, ribs=0, z=-0.55, seed=3421, paddles=1
    )  # Canoe 2
    # On the beach: a trunk being hollowed by fire, a canoe pulled up, paddles, a fish rack, a shade.
    dugout(b, atlas, Place(*HOLLOWING, math.pi / 2 - 0.1), length=9.0, beam=1.6, depth=0.95, seed=3422, half_done=True)
    dugout(b, atlas, Place(5.6, -3.4, -0.2), length=8.4, beam=1.4, depth=0.8, ribs=3, seed=3423)
    for k in range(4):  # paddles leaning on a rack
        x = -1.2 + 0.6 * k
        b.tube(
            [(x, -8.8, 0.0), (x + 0.1, -8.2, 2.0), (x + 0.15, -7.9, 3.0)],
            [(0.25, 0.04), (0.05, 0.05), (0.05, 0.05)],
            6,
            atlas.uv("planks", 0.2, 0.0, 0.5, 1.0),
            cap=atlas.uv("planks", 0.2, 0.0, 0.3, 0.1),
        )
    log(b, atlas, (-1.8, -7.8, 2.8), (1.4, -7.8, 2.8), 0.07, seed=3430)
    for sx in (-1.8, 1.4):
        b.post((sx, -7.8, 0.0), 3.0, 0.09, 6, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=3431)
    fish_rack(b, atlas, Place(6.4, -8.2, 0.1), width=4.0, height=3.4, seed=3432)
    awning(b, atlas, Place(-6.6, -8.4, 0.0), 5.0, 3.2, front=4.2, back=3.2, seed=3433)
    hanging_hide(b, atlas, Place(-6.6, -8.4), (0.0, 0.0, 3.0), width=3.4, drop=1.4, region="cord", seed=3434)  # a net
    tall_pole(b, atlas, 0.0, -3.6, height=10.0, seed=3435)
    woodstack(b, atlas, Place(-9.2, -2.0, 0.0), length=3.0, rows=3, radius=0.22, seed=3436)
    for k, (x, y, kind) in enumerate([(-3.0, -6.6, "jar"), (2.6, -6.2, "bottle")]):
        vessel(b, atlas, x, y, kind, seed=90 + k)
    coiled_basket(b, atlas, 2.0, -5.2, radius=0.5, fill="shell", seed=3437)
    b.prop_point("hollowing", (HOLLOWING[0] + 0.3, HOLLOWING[1] - 1.6, 0.6))
    b.prop_point("garrisoned", (8.6, -8.8, 0.0))
    return b


def build_landing_foundation(atlas):
    b = MeshBuilder()
    for k in range(3):
        for sx in (-1.8, 1.8):
            b.post(
                (sx, 1.6 + k * 4.6, -4.0),
                4.6,
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.19,
                cap=atlas.uv("log_ends"),
                seed=3440 + 2 * k + int(sx > 0),
            )
    log(b, atlas, (-5.6, -9.0, 0.7), (-5.0, 0.0, 0.7), 0.7, seed=3446)  # the trunk brought down to the shore
    woodstack(b, atlas, Place(4.0, -5.0, 0.0), length=3.0, rows=3, radius=0.24, seed=3447)
    return b


def build_landing_ruin(atlas):
    b = MeshBuilder()
    posts = [(sx, 1.6 + k * 2.3) for k in range(5) for sx in (-1.8, 1.8)]
    ruin(b, atlas, [(-9.1, -10.0, -4.1, -6.8), (4.4, -7.4, 7.0, -0.6)], posts, seed=3450, heap_height=0.6)
    return b


def paint_landing_ground(h, w):
    c = canvas(h, w, 24.0, 24.0, seed=3460, half_x=10.4, half_y=10.4, sharp=2.6)
    shore = c.y + (c.noise(2.0, 41) - 0.5) * 4.0
    c.alpha = c.alpha * smoothstep(2.0, -1.0, shore)
    sandy(c, [(0.0, -2.0, 9.0)], 0.75)
    ground.ash(c, [(HOLLOWING[0], HOLLOWING[1], 2.2)])
    ground.debris(c, [(HOLLOWING[0] + 1.5, HOLLOWING[1], 3.0)], colour="#C4A27A", density=0.83)  # adze chips
    shells(c, [(2.0, -5.2, 2.0), (-2.0, -1.0, 3.0)])
    return c.done()


# ------------------------------------------------------------------ Hoed plot (24 x 24 m)

HALF = 10.6
CEREALS = [(-10.2, -10.2, -1.0, 1.4), (1.0, -10.2, 10.2, -1.2)]
PULSES = (1.0, 0.6, 10.2, 5.6)
EINKORN = (-10.2, 3.4, -1.0, 10.2)
FLAX = (1.0, 7.4, 10.2, 10.2)
CROP = 1.35
CLEARED = [(-11.6, 6.0, 1.1), (11.6, -6.0, 1.2), (-6.0, -11.6, 0.9), (11.4, 9.0, 0.8)]


def build_field(atlas):
    b = MeshBuilder()
    b.prop_point("crop", (0.0, 0.0, 0.0))
    for k, (x, y, r) in enumerate(CLEARED):  # stones cleared from the plots, heaped at the edges
        stones(b, atlas, x, y, r, 12, 0.34, "stones", seed=3500 + k, height=0.9)
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.4, 0.12, seed=3510 + k)
    for k in range(2):  # boxwood digging sticks stuck in the soil
        b.beam(
            (0.2 + 0.5 * k, 2.4, 0.0),
            (0.5 + 0.6 * k, 2.2, 2.4),
            0.05,
            5,
            atlas.uv("planks", 0.0, 0.0, 0.1, 1.0),
            cap=atlas.uv("log_ends"),
        )
    coiled_basket(b, atlas, -0.2, 2.4, radius=0.45, seed=3515)
    for k, (sx, sy) in enumerate([(2.2, -0.2), (3.0, -0.1), (3.8, -0.3)]):
        sheaf(b, atlas, sx, sy, height=1.8, radius=0.3, lean=0.2, seed=3516 + k)
    return b


def paint_field_ground(h, w):
    c = canvas(h, w, 25.0, 25.0, seed=3530, half_x=HALF + 0.6, half_y=HALF + 0.6, sharp=6.0, opacity=0.95)
    # Hoed soil: clods in short irregular ridges, each plot hoed its own way, darker where watered.
    for k, rect in enumerate([*CEREALS, PULSES, EINKORN, FLAX]):
        ground.furrows(c, rect, spacing=0.75 + 0.1 * k, colour="#4A2E20", along="y" if k % 2 else "x")
    clods = smoothstep(0.55, 0.8, c.noise(0.9, 12))
    inside = (np.abs(c.x) < HALF) & (np.abs(c.y) < HALF)
    c.rgb = mix(c.rgb, hex_rgb("#7A5038"), (clods * inside * 0.35)[..., None])
    green = np.zeros_like(c.x)
    for x0, y0, x1, y1 in (PULSES, FLAX):
        green = np.maximum(green, ((c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)).astype(float))
    c.rgb = mix(c.rgb, hex_rgb("#4F5A2C"), (green * 0.45)[..., None])
    path = ((np.abs(c.x) < 0.9) | (np.abs(c.y - 2.4) < 0.7) | (np.abs(c.y + 0.0) < 0.5) & (c.x > 0)) & inside
    c.rgb = mix(c.rgb, hex_rgb("#5A3E2C"), path[..., None] * 0.85)
    for x, y, r in CLEARED:
        ground.stain(c, [(x, y, r * 1.4)], "#9C9282", 0.4)
    return c.done()


# The other looks of the Hoed plot, one drawn at random for each (field_looks): naked barley with peas, naked
# wheat half reaped, a plot left fallow with a bed of lentils (dossier 5: naked wheat the main cereal, naked
# six-row barley a staple, pea the most frequent pulse with lentil and grass pea, flax).
def dress_barley(b, atlas):
    for k, (x, y, r) in enumerate(CLEARED[:2]):
        stones(b, atlas, x, y, r, 12, 0.34, "stones", seed=3570 + k, height=0.9)
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.4, 0.12, seed=3575 + k)
    coiled_basket(b, atlas, 1.6, 1.0, radius=0.45, seed=3579)


def dress_reaped(b, atlas):
    for k, (x, y, r) in enumerate(CLEARED[2:]):
        stones(b, atlas, x, y, r, 12, 0.34, "stones", seed=3580 + k, height=0.9)
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.4, 0.12, seed=3585 + k)
    coiled_basket(b, atlas, -1.8, 1.0, radius=0.45, seed=3589)
    log(b, atlas, (0.2, 0.8, 0.08), (2.2, 1.1, 0.1), 0.05, seed=3590)  # a sickle's haft left on the edge


def dress_fallow(b, atlas):
    for k, (x, y, r) in enumerate(CLEARED):
        stones(b, atlas, x, y, r * 1.2, 14, 0.36, "stones", seed=3595 + k, height=1.0)
    for k in range(2):  # boxwood digging sticks stuck in the soil
        b.beam(
            (-2.0 + 0.5 * k, -1.0, 0.0),
            (-1.7 + 0.6 * k, -1.2, 2.4),
            0.05,
            5,
            atlas.uv("planks", 0.0, 0.0, 0.1, 1.0),
            cap=atlas.uv("log_ends"),
        )


CARD_STOOKS = ((-7.4, -7.6), (-2.0, -8.4), (3.6, -7.0), (8.0, -8.6), (-4.6, -3.4), (1.0, -4.0), (6.2, -3.6))
FIELD_LOOKS = [
    fl.Look(
        "barley",
        [
            lbk_crop.Plot("einkorn", (-10.2, -10.2, 10.2, 2.4), 1.2, 0.75, "x"),  # barley: einkorn's texture
            lbk_crop.Plot("pulses", (-10.2, 4.0, 10.2, 10.2), 0.8, 0.9, None, jitter=0.15),
        ],
        "#4A2E20",
        [(-10.8, 2.4, 10.8, 4.0)],
        dress_barley,
        "naked barley in rows across, a bed of peas",
        3600,
    ),
    fl.Look(
        "reaped",
        [
            lbk_crop.Plot("emmer", (-10.2, 1.2, 10.2, 10.2), CROP, 0.8, "x"),  # naked wheat: emmer's texture
            lbk_crop.Plot("stubble", (-10.2, -10.2, 10.2, -0.4), 0.4, 0.55, "x"),
            lbk_crop.Plot("stooks", (-10.2, -10.2, 10.2, -0.4), 2.2, spots=CARD_STOOKS),
        ],
        "#52342A",
        [],
        dress_reaped,
        "naked wheat half reaped: stubble set with stooks, the rest standing",
        3610,
    ),
    fl.Look(
        "fallow",
        [
            lbk_crop.Plot("weeds", (-10.2, -10.2, 10.2, 3.0), 1.0, 0.9, None, jitter=0.45, gaps=0.35),
            lbk_crop.Plot("pulses", (-10.2, 4.6, 10.2, 10.2), 0.75, 0.95, "y", jitter=0.15),  # lentils
        ],
        "#5A3A2A",
        [(-10.8, 3.0, 10.8, 4.6)],
        dress_fallow,
        "a plot left fallow, gone to weeds, beside a bed of lentils",
        3620,
    ),
]


def build_field_foundation(atlas):
    b = MeshBuilder()
    for k, (sx, sy) in enumerate([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)]):
        stake(b, atlas, sx, sy, 2.2, 0.12, seed=3540 + k)
    pts = [(-HALF, -HALF, 1.7), (HALF, -HALF, 1.7), (HALF, HALF, 1.7), (-HALF, HALF, 1.7), (-HALF, -HALF, 1.7)]
    b.tube(pts, [0.035] * 5, 4, atlas.uv("cord"))
    stones(b, atlas, -11.6, 6.0, 1.0, 8, 0.34, "stones", seed=3545, height=0.6)
    return b


def build_field_ruin(atlas):
    b = MeshBuilder()
    rng = np.random.RandomState(3550)
    for k in range(30):
        x, y = rng.uniform(-9.5, 9.5), rng.uniform(-9.5, 9.5)
        dome(
            b,
            atlas,
            "charred",
            x,
            y,
            rng.uniform(0.8, 1.5),
            rng.uniform(0.8, 1.5),
            0.22,
            seed=3551 + k,
            sides=7,
            stacks=2,
        )
    for k, (x, y, r) in enumerate(CLEARED):
        stones(b, atlas, x, y, r, 10, 0.34, "stones", seed=3500 + k, height=0.8)
    return b


def build_crop() -> None:
    """The plot's standing crops: cards of Linear Pottery's crop texture (`lbk_crop`) in this plot's beds."""
    from neolithic_art import lbk_crop
    from neolithic_art.collada import write_dae
    from neolithic_art.structures import ACTOR_DIR, MESH_DIR, parse_args

    out = parse_args().out
    plots = [
        lbk_crop.Plot("emmer", CEREALS[0], CROP, 0.8, "y"),
        lbk_crop.Plot("emmer", CEREALS[1], CROP * 0.95, 0.85, "x"),  # naked wheat has no texture of its own: emmer's
        lbk_crop.Plot("pulses", PULSES, 0.8, 0.9, None, jitter=0.15),
        lbk_crop.Plot("einkorn", EINKORN, 1.2, 0.75, "x"),  # barley has none either: einkorn's
        lbk_crop.Plot("flax", FLAX, 1.1, 0.8, "y"),
    ]
    b = lbk_crop.crop(plots, seed=3560)
    b.rotate_z(math.pi)
    stats = write_dae(b.to_blender("card_field_crop"), out / MESH_DIR / "card_field_crop.dae")
    print(f"[art] card_field_crop: {stats['vertices']} vertices, {stats['triangles']} triangles")
    (out / ACTOR_DIR / "card" / "field_crop.xml").write_text(
        lbk_crop.actor_xml("card_field_crop", "the Cardial Hoed plot")
    )
    fl.crop_actors(out, "card", "card_field_crop", FIELD_LOOKS, "a Cardial Hoed plot")


# ------------------------------------------------------------------ Cockle bed (Gaia, radius 3 m)


def cockle_shell(b, atlas, x, y, z, r, angle, tilt, seed=0):
    """One cockle valve, oversized to read at the game's zoom: a ribbed cap lying on the sand."""
    ca, sa = math.cos(angle), math.sin(angle)

    def surf(s, t):
        a = 2 * math.pi * s
        rr = r * math.cos(t * math.pi / 2) * (1 + 0.04 * math.cos(a * 16))
        lx, ly = rr * math.cos(a), rr * math.sin(a) * 0.9
        lz = r * 0.55 * math.sin(t * math.pi / 2) + tilt * lx
        return x + ca * lx - sa * ly, y + sa * lx + ca * ly, z + lz

    b.grid(surf, 10, 3, atlas.uv("shell", 0.1, 0.1, 0.4, 0.4), smooth=("cockle", seed))


def seaweed_tuft(b, atlas, x, y, z, height, seed=0):
    rng = np.random.RandomState(seed)
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.9, 1.4)
        b.tube(
            [
                (x, y, z),
                (x + math.cos(a) * lean * 0.4, y + math.sin(a) * lean * 0.4, z + height * 0.5),
                (x + math.cos(a) * lean, y + math.sin(a) * lean, z + height),
            ],
            [(0.16, 0.03), (0.14, 0.03), (0.05, 0.02)],
            4,
            atlas.uv("seaweed", 0.0, 0.0, 1.0, 1.0),
            seed=seed + k,
        )


def build_cockle_bed(atlas):
    """A bank of sand rising out of the shallows, strewn with cockles, a few stones and wrack (the bed is placed
    0.2 to 1.2 m deep: its top stands above the water)."""
    b = MeshBuilder()

    def bank(s, t):
        a = 2 * math.pi * s
        r = 3.0 * (1 - t) * (1 + 0.12 * float(smooth_noise(math.cos(a) * 2, math.sin(a) * 2, seed=3601)))
        return r * math.cos(a), r * math.sin(a) * 0.85, -0.3 + 1.2 * math.sin(t * math.pi / 2) ** 0.8

    b.grid(bank, 16, 4, atlas.uv("sand", 0.0, 0.0, 1.0, 1.0), smooth=("bank", 0))
    rng = np.random.RandomState(3602)
    for k in range(34):
        a, r = rng.uniform(0, 2 * math.pi), 2.6 * math.sqrt(rng.uniform(0.0, 1.0))
        t = 1 - r / 3.0
        z = -0.3 + 1.2 * math.sin(max(t, 0) * math.pi / 2) ** 0.8
        cockle_shell(
            b,
            atlas,
            r * math.cos(a),
            r * math.sin(a) * 0.85,
            z - 0.08,
            rng.uniform(0.22, 0.34),
            rng.uniform(0, 6.3),
            rng.uniform(-0.2, 0.2),
            seed=k,
        )
    stones(b, atlas, 0.4, 0.2, 1.2, 14, 0.2, "shell", seed=3603, height=1.1)  # the heap of shells on the top
    for k, (x, y) in enumerate([(-2.2, 1.0), (1.8, -1.6), (2.4, 1.4)]):
        _blob(b, (x, y, 0.2), 0.45, 0.45, atlas.uv("stones"), 3610 + k)
    for k, (x, y) in enumerate([(-1.6, -1.8), (-2.6, -0.2), (2.6, -0.2), (0.6, 2.2)]):
        seaweed_tuft(b, atlas, x, y, 0.2, 0.45, seed=3620 + 5 * k)
    return b


def paint_cockle_ground(h, w):
    c = canvas(h, w, 8.0, 8.0, seed=3640, half_x=3.6, half_y=3.4, sharp=2.0, opacity=0.95)
    c.rgb = mix(c.rgb, hex_rgb("#B8A684"), np.full(c.x.shape, 0.75))  # sand
    shells(c, [(0.0, 0.0, 3.4)])
    ground.stain(c, [(-2.0, 2.0, 1.4), (2.2, -1.8, 1.2)], "#3E4426", 0.5)  # wrack
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "card_canoe_landing_ground": Ground(
        "card_canoe_landing_ground", 24.0, 24.0, paint_landing_ground, pixels_per_metre=20.0
    ),
    "card_field_ground": Ground("card_field_ground", 25.0, 25.0, paint_field_ground, pixels_per_metre=20.0),
    **{
        f"card_field_{look.name}_ground": Ground(
            f"card_field_{look.name}_ground",
            25.0,
            25.0,
            fl.painter(look, canvas, 25.0, HALF, tint=(0.78, 0.56, 0.46)),
            pixels_per_metre=17.0,
        )
        for look in FIELD_LOOKS
    },
    "card_cockle_bed_ground": Ground("card_cockle_bed_ground", 8.0, 8.0, paint_cockle_ground),
}

ACTORS = [
    Actor(
        "card/canoe_landing",
        "card_canoe_landing",
        ground=GROUNDS["card_canoe_landing_ground"],
        destruction="medium",
        comment="Canoe landing of the Cardial: mooring posts, dugouts afloat, a trunk hollowed by fire on the beach.",
        props=[("particle/flame_firepit_1.xml", "hollowing"), ("particle/smoke_light.xml", "hollowing")],
    ),
    Actor(
        "card/fndn_canoe_landing",
        "card_fndn_canoe_landing",
        kind="foundation",
        ground=GROUNDS["card_canoe_landing_ground"],
        comment="Foundation of the Canoe landing.",
    ),
    Actor(
        "card/canoe_landing_rubble",
        "card_canoe_landing_rubble",
        kind="rubble",
        comment="Burnt ruin of the Canoe landing.",
    ),
    Actor(
        "card/field",
        "card_field",
        ground=GROUNDS["card_field_ground"],
        destruction="medium",
        garrison=False,
        comment=(
            "Hoed plot of the Cardial, one of four looks drawn at random for each plot: small beds of emmer, naked "
            "wheat, barley, peas and flax, cleared stones; " + "; ".join(look.comment for look in FIELD_LOOKS) + "."
        ),
        props=[("structures/neolithic/card/field_crop.xml", "crop")],
        look="beds",
        alternatives=[
            Alternative(
                look.name,
                f"card_field_{look.name}",
                GROUNDS[f"card_field_{look.name}_ground"],
                [(f"structures/neolithic/card/field_crop_{look.name}.xml", "crop")],
            )
            for look in FIELD_LOOKS
        ],
    ),
    Actor(
        "card/fndn_field",
        "card_fndn_field",
        kind="foundation",
        ground=GROUNDS["card_field_ground"],
        comment="Foundation of the Hoed plot.",
    ),
    Actor("card/field_rubble", "card_field_rubble", kind="rubble", comment="Burnt ruin of the Hoed plot."),
    Actor(
        "card/cockle_bed",
        "card_cockle_bed",
        kind="plain",
        ground=GROUNDS["card_cockle_bed_ground"],
        bake=True,
        comment="Cockle bed: a bank of sand in the shallows strewn with cockles, stones and wrack (a Gaia resource).",
    ),
]

MESHES = {
    "card_canoe_landing": build_landing,
    "card_fndn_canoe_landing": build_landing_foundation,
    "card_canoe_landing_rubble": build_landing_ruin,
    "card_field": build_field,
    **{f"card_field_{look.name}": fl.builder(look) for look in FIELD_LOOKS},
    "card_fndn_field": build_field_foundation,
    "card_field_rubble": build_field_ruin,
    "card_cockle_bed": build_cockle_bed,
}

STRUCTURE = Structure("card_shore", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=card_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
    build_crop()
