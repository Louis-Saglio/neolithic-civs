"""Hand-held tools, weapons, loads and ornaments of the Linear Pottery (LBK) people.

    blender -b --factory-startup --python tools/blender/lbk_tools.py -- --out mod/art

One atlas (`textures/skins/props/neolithic/lbk_tools.png`) and static meshes
(`meshes/props/neolithic/*.dae`) wired to the vanilla skeleton's prop points by
the actors of `art/actors/props/units/neolithic/` (tools/build_actors.py):

| mesh           | what                                                             | attach point  |
|----------------|------------------------------------------------------------------|---------------|
| adze           | shoe-last adze (Schuhleistenkeil): polished blade on a knee      | weapon_R/L    |
| adze_heavy     | the long, high-backed adze of the older men's graves             | weapon_R/L    |
| adze_flat      | flat adze (Flachhacke): short, broad and thin                    | weapon_R/L    |
| hoe            | the adze on a long haft, for tilling                             | weapon_R      |
| sickle         | wooden haft with flint blades set along its inner edge           | weapon_R      |
| knife          | flint blade, wooden grip, lashing                                | weapon_R      |
| pick           | red-deer antler pick                                             | weapon_R      |
| hammerstone    | quartzite cobble, for breaking rock                              | weapon_R      |
| maul           | wooden beetle (mallet), for building                             | weapon_R      |
| disc_mace      | drilled disc-shaped stone mace head on a haft                    | weapon_R      |
| staff          | hazel walking staff                                              | weapon_R      |
| paddle         | oak paddle with a leaf-shaped blade                              | weapon_R      |
| leister        | fish spear with three bone points                                | weapon_R      |
| bow            | elm self-bow, 1.4 m, string on the +Y side                       | weapon_bow    |
| quiver_back    | bark/leather quiver with fletched arrows                         | back          |
| pack           | exchange carrier's hide pack: flint blades, shells, a rolled hide | back          |
| shuttle_flint  | flint nodules carried in the arms                                | weapon_R      |
| shuttle_stone  | rough stone blanks carried in the arms                           | weapon_R      |
| tools_belt     | wedges and a small maul hanging at the hip (carpenter)           | sheath_L      |
| necklace_m/_f  | *Spondylus* bead necklace with a pendant (fitted to each body)   | bevor         |
| armring        | *Spondylus* arm ring on the left upper arm                       | armpad_L      |
| buckle         | oval *Spondylus* belt buckle                                     | fauld         |

Sources: docs/civs/linear-pottery.md section 14 and its dossier (section 4.3
for the ornaments of the Vedrovice graves, 6.1 for adzes and the disc mace):
the adze blade is hafted crosswise on a knee of wood; flint blades in sickles;
no metal anywhere.

The *prop frame* is the one of the vanilla props (art/meshes/props/tool_axe.dae):
the engine reads the Blender model's Z axis as the prop's long axis (the
handle runs up it, grip at the origin), X is where the blade points, and Y is
the thickness (the bow's string side is +Y). Models are written in metres and
scaled by `UNITS_PER_METRE` to the skeleton's scale (a 1.72 m person is 3.85
mesh units tall). Ornaments are fitted to the vanilla bodies: the bind pose of
`m_tunic_short` and `f_dress` (read from the installed game) gives the shape
of the neck, the arm and the waist, and the prop point's frame turns that
model-space shape into the prop's own frame.
"""

import math
import os
import sys
from collections.abc import Callable


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # tools/, for pyrogenesis_files

import numpy as np
import pyrogenesis_files as pf
from neolithic_art import materials
from neolithic_art.geometry import MeshBuilder
from neolithic_art.model import PropSet, main
from neolithic_art.texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep


UNITS_PER_METRE = 3.85 / 1.72

NAMES = [
    "wood",
    "elm",
    "stone",
    "flint",
    "cord",
    "leather",
    "antler",
    "feather",
    "shell",
    "serpentine",
    "cobble",
    "nodule",
    "hide",
    "oak",
    "amphibolite",
    "bark",
]
REGIONS = {name: (8 + (i % 4) * 126, 8 + (i // 4) * 126, 114, 114) for i, name in enumerate(NAMES)}


# --------------------------------------------------------------------------- painters


def shell(h: int, w: int, seed: int = 301) -> Painted:
    """Spondylus shell, ground into beads and rings: chalky cream with the shell's coral red in streaks."""
    tone = fbm((h, w), beta=2.2, seed=seed)
    streak = smoothstep(0.62, 0.8, fbm((h, w), beta=1.6, seed=seed + 1, stretch=(4.0, 1.0)))
    rgb = mix(hex_rgb("#D9CDB6"), hex_rgb("#F2EBDD"), np.clip(tone * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#B8583C"), streak * 0.7)
    return Painted(np.clip(rgb, 0, 1), tone * 0.4)


def serpentine(h: int, w: int, seed: int = 311) -> Painted:
    """Polished serpentinite: mottled dark green with paler veins."""
    base = fbm((h, w), beta=2.4, seed=seed)
    veins = smoothstep(0.45, 0.5, np.abs(fbm((h, w), beta=1.8, seed=seed + 1) - 0.5) * -1 + 0.95)
    rgb = mix(hex_rgb("#2E3B2C"), hex_rgb("#5E7254"), np.clip(base * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#A3B08E"), veins * 0.5)
    return Painted(np.clip(rgb, 0, 1), base * 0.3)


def cobble(h: int, w: int, seed: int = 321) -> Painted:
    """A river cobble or quarried stone: pale grey-brown quartzite, pitted."""
    base = fbm((h, w), beta=2.6, seed=seed)
    pits = smoothstep(0.75, 0.9, fbm((h, w), beta=0.7, seed=seed + 1))
    rgb = mix(hex_rgb("#8C877C"), hex_rgb("#C4BCAA"), np.clip(base * 1.2, 0, 1))
    rgb *= (1 - 0.3 * pits)[..., None]
    return Painted(np.clip(rgb, 0, 1), base - pits)


def nodule(h: int, w: int, seed: int = 331) -> Painted:
    """Flint nodules: chalk-white cortex with the black, glossy flint showing where it is knocked off."""
    patches = fbm((h, w), beta=2.8, seed=seed)
    rough = fbm((h, w), beta=0.8, seed=seed + 1)
    flint = smoothstep(0.55, 0.6, patches)
    rgb = mix(hex_rgb("#CFC8B6"), hex_rgb("#E8E2D2"), np.clip(rough, 0, 1))
    rgb = mix(rgb, mix(hex_rgb("#1E1D1F"), hex_rgb("#4A4645"), rough), flint)
    return Painted(np.clip(rgb, 0, 1), rough * (1 - flint))


def oak(h: int, w: int, seed: int = 341) -> Painted:
    return materials.grain_wood(h, w, seed=seed, light="#8E6C45", dark="#4E3824")


def amphibolite(h: int, w: int, seed: int = 351) -> Painted:
    """Dark green amphibolite of the adze blades, ground smooth."""
    base = fbm((h, w), beta=2.6, seed=seed)
    flecks = smoothstep(0.72, 0.86, fbm((h, w), beta=0.8, seed=seed + 1))
    rgb = mix(hex_rgb("#26332B"), hex_rgb("#4C5E50"), np.clip(base * 1.1, 0, 1))
    rgb = mix(rgb, hex_rgb("#8E9C89"), flecks * 0.45)
    return Painted(np.clip(rgb, 0, 1), base * 0.25)


def bark(h: int, w: int, seed: int = 361) -> Painted:
    """Birch bark: white with dark horizontal lenticels."""
    tone = fbm((h, w), beta=2.0, seed=seed)
    marks = smoothstep(0.7, 0.8, fbm((h, w), beta=1.2, seed=seed + 1, stretch=(1.0, 6.0)))
    rgb = mix(hex_rgb("#C9C1AE"), hex_rgb("#EAE4D6"), np.clip(tone, 0, 1))
    rgb = mix(rgb, hex_rgb("#3A3430"), marks * 0.8)
    return Painted(np.clip(rgb, 0, 1), tone * 0.5 - marks)


def paint(atlas: Atlas) -> None:
    for name, painted in [
        ("wood", materials.grain_wood(*atlas.size_of("wood"), seed=121)),
        ("elm", materials.grain_wood(*atlas.size_of("elm"), seed=122, light="#A9703F", dark="#5E3A20")),
        ("stone", materials.polished_stone(*atlas.size_of("stone"))),
        ("flint", materials.flint(*atlas.size_of("flint"))),
        ("cord", materials.cord(*atlas.size_of("cord"))),
        ("leather", materials.leather(*atlas.size_of("leather"))),
        ("antler", materials.antler(*atlas.size_of("antler"))),
        ("feather", materials.feather(*atlas.size_of("feather"))),
        ("shell", shell(*atlas.size_of("shell"))),
        ("serpentine", serpentine(*atlas.size_of("serpentine"))),
        ("cobble", cobble(*atlas.size_of("cobble"))),
        ("nodule", nodule(*atlas.size_of("nodule"))),
        ("hide", materials.tanned_hide(*atlas.size_of("hide"))),
        ("oak", oak(*atlas.size_of("oak"))),
        ("amphibolite", amphibolite(*atlas.size_of("amphibolite"))),
        ("bark", bark(*atlas.size_of("bark"))),
    ]:
        atlas.paint(name, painted, wrap_x=True, wrap_y=True)


# --------------------------------------------------------------------------- parts


def lashing(
    b: MeshBuilder, atlas: Atlas, centre, axis: str, radius: float, turns: int, spacing: float, thickness: float = 0.006
) -> None:
    """Rings of cord around a part: `axis` is the direction the part runs in ('x' or 'z')."""
    cord = atlas.uv("cord")
    cx, cy, cz = centre
    for k in range(turns):
        off = (k - (turns - 1) / 2) * spacing
        ring = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            if axis == "x":
                ring.append((cx + off, cy + radius * math.cos(a), cz + radius * math.sin(a)))
            else:
                ring.append((cx + radius * math.cos(a), cy + radius * math.sin(a), cz + off))
        b.tube(ring, [thickness] * 10, 5, cord, closed=True, seed=k)


def haft(b: MeshBuilder, atlas: Atlas, path, radii, seed: int = 1, region: str = "wood") -> None:
    b.tube(
        path, radii, 8, atlas.uv(region), up=(0, 1, 0), cap=atlas.uv(region, 0.2, 0.2, 0.8, 0.8), wobble=0.06, seed=seed
    )


def lump(b: MeshBuilder, atlas: Atlas, region: str, centre, size, seed: int, axis=(0, 0, 1), sides: int = 7) -> None:
    """A rough rounded stone: a short tube with closed ends, wobbled, along `axis`."""
    c = np.asarray(centre, dtype=np.float64)
    a = np.asarray(axis, dtype=np.float64)
    a = a / np.linalg.norm(a)
    length, width, depth = size
    ts = (-0.5, -0.35, 0.0, 0.35, 0.5)
    widths = (0.15, 0.8, 1.0, 0.8, 0.15)
    path = [c + a * length * t for t in ts]
    radii = [(width * k / 2, depth * k / 2) for k in widths]
    b.tube(
        path,
        radii,
        sides,
        atlas.uv(region),
        up=(0, 1, 0) if abs(a[1]) < 0.9 else (1, 0, 0),
        cap=atlas.uv(region, 0.3, 0.3, 0.7, 0.7),
        wobble=0.25,
        seed=seed,
    )


# --------------------------------------------------------------------------- tools and weapons


def adze(
    atlas: Atlas,
    length: float = 0.62,
    thick: float = 0.016,
    blade: float = 0.25,
    width: float = 0.022,
    height: float = 0.016,
    region: str = "stone",
) -> MeshBuilder:
    """Shoe-last adze: a bent haft (the grip vertical, the knee turning forward to +X) with the
    narrow, high-backed polished blade lashed on top of the knee; its cutting end overhangs the knee,
    the edge a line along Y. `blade` is its length, `width` (across, Y) and `height` (Z) half sizes."""
    b = MeshBuilder()
    knee_z = length
    path = [
        (0, 0, -0.04),
        (0, 0, 0.12),
        (0.004, 0, 0.30),
        (0.012, 0, length - 0.16),
        (0.03, 0, length - 0.07),
        (0.07, 0, knee_z - 0.015),
        (0.15, 0, knee_z),
    ]
    radii = [thick * 0.9, thick, thick * 1.0, thick * 1.05, thick * 1.25, thick * 1.3, thick * 1.1]
    haft(b, atlas, path, radii, seed=3)
    z0 = knee_z + thick * 1.1
    xs = [0.02, 0.02 + blade * 0.25, 0.02 + blade * 0.52, 0.02 + blade * 0.8, 0.02 + blade]
    lifts = [0.004, 0.01, 0.014, 0.008, -0.004]
    profile = [(0.82, 0.75), (0.95, 0.94), (1.0, 1.0), (0.9, 0.75), (0.72, 0.2)]
    b.tube(
        [(x, 0, z0 + lift) for x, lift in zip(xs, lifts, strict=True)],
        [(width * w, height * h) for w, h in profile],
        8,
        atlas.uv(region),
        up=(0, 0, 1),
        cap=atlas.uv(region, 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0.07, 0, z0 - 0.004), "x", max(0.036, height * 2.2), 3, 0.022)
    return b


def adze_standard(atlas: Atlas) -> MeshBuilder:
    return adze(atlas)


def adze_heavy(atlas: Atlas) -> MeshBuilder:
    """The heavy shoe-last adze: a long blade, U-section, high back (older men's graves)."""
    return adze(atlas, length=0.68, thick=0.019, blade=0.32, width=0.024, height=0.026, region="amphibolite")


def adze_flat(atlas: Atlas) -> MeshBuilder:
    """The flat adze: a short, broad, thin blade."""
    return adze(atlas, length=0.58, thick=0.015, blade=0.15, width=0.032, height=0.009)


def hoe(atlas: Atlas) -> MeshBuilder:
    return adze(atlas, length=0.95, thick=0.017)


def sickle(atlas: Atlas) -> MeshBuilder:
    """Reaping knife: a wooden haft bending forward (+X), flint blades set along its inner (+X) edge."""
    b = MeshBuilder()
    path = [(0, 0, -0.05), (0, 0, 0.06), (0.004, 0, 0.14), (0.02, 0, 0.24), (0.05, 0, 0.32), (0.095, 0, 0.37)]
    radii = [(0.014, 0.012), (0.015, 0.012), (0.013, 0.01), (0.012, 0.009), (0.011, 0.008), (0.008, 0.006)]
    b.tube(path, radii, 8, atlas.uv("wood"), up=(0, 1, 0), cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8), seed=11)
    # Four flint inserts along the inner side of the curve, each a thin flake standing out of the groove.
    pts = np.array(path[2:], dtype=np.float64)
    for k in range(len(pts) - 1):
        a, c = pts[k], pts[k + 1]
        t = (c - a) / np.linalg.norm(c - a)
        normal = np.cross(t, (0, 1, 0))
        normal = -normal if normal[0] < 0 else normal
        mid0, mid1 = a + t * 0.006 + normal * 0.012, c - t * 0.006 + normal * 0.012
        b.tube(
            [mid0, (mid0 + mid1) / 2 + normal * 0.004, mid1],
            [(0.012, 0.002), (0.014, 0.0025), (0.012, 0.002)],
            4,
            atlas.uv("flint"),
            up=(0, 1, 0),
            cap=atlas.uv("flint", 0.2, 0.2, 0.8, 0.8),
            seed=20 + k,
        )
    lashing(b, atlas, (0, 0, 0.09), "z", 0.016, 2, 0.014, thickness=0.004)
    return b


def knife(atlas: Atlas) -> MeshBuilder:
    """Flint knife: a leaf-shaped blade flake set in a short wooden grip, bound with cord."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.06), (0, 0, 0.0), (0, 0, 0.06)], [0.011, 0.012, 0.013], seed=6)
    blade = [(0, 0, 0.05), (0, 0, 0.10), (0, 0, 0.16), (0, 0, 0.21), (0, 0, 0.24)]
    b.tube(
        blade,
        [(0.009, 0.003), (0.015, 0.004), (0.017, 0.0045), (0.012, 0.003), (0.002, 0.001)],
        6,
        atlas.uv("flint"),
        up=(0, 1, 0),
        cap=atlas.uv("flint", 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0, 0, 0.055), "z", 0.016, 2, 0.012, thickness=0.004)
    return b


def pick(atlas: Atlas) -> MeshBuilder:
    """Red-deer antler pick: the beam is the handle, the brow tine bent forward does the digging."""
    b = MeshBuilder()
    beam = [(0, 0, -0.08), (0.004, 0, 0.1), (0.002, 0, 0.28), (0, 0, 0.4), (0.02, 0, 0.5), (0.06, 0, 0.55)]
    b.tube(
        beam,
        [0.021, 0.022, 0.02, 0.019, 0.016, 0.01],
        7,
        atlas.uv("antler"),
        up=(0, 1, 0),
        cap=atlas.uv("antler", 0.2, 0.2, 0.8, 0.8),
        wobble=0.12,
        seed=7,
    )
    tine = [(0.0, 0, 0.36), (0.06, 0, 0.4), (0.12, 0, 0.38), (0.17, 0, 0.31)]
    b.tube(
        tine,
        [0.017, 0.014, 0.01, 0.003],
        6,
        atlas.uv("antler"),
        up=(0, 1, 0),
        cap=atlas.uv("antler", 0.2, 0.2, 0.8, 0.8),
        wobble=0.1,
        seed=8,
    )
    lashing(b, atlas, (0, 0, 0.02), "z", 0.024, 2, 0.04, thickness=0.005)
    return b


def hammerstone(atlas: Atlas) -> MeshBuilder:
    """A fist-sized quartzite cobble held in the hand (its centre a little above the grip)."""
    b = MeshBuilder()
    lump(b, atlas, "cobble", (0.0, 0.0, 0.05), (0.11, 0.085, 0.075), seed=31)
    return b


def maul(atlas: Atlas) -> MeshBuilder:
    """Wooden beetle: a straight handle and a thick head of oak across it."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.06), (0, 0, 0.15), (0, 0, 0.33)], [0.015, 0.016, 0.018], seed=12, region="oak")
    b.tube(
        [(-0.1, 0, 0.37), (-0.05, 0, 0.37), (0.05, 0, 0.37), (0.1, 0, 0.37)],
        [0.045, 0.05, 0.05, 0.046],
        10,
        atlas.uv("oak"),
        up=(0, 0, 1),
        cap=atlas.uv("oak", 0.2, 0.2, 0.8, 0.8),
        wobble=0.05,
        seed=13,
    )
    return b


def disc_mace(atlas: Atlas) -> MeshBuilder:
    """Disc mace (Scheibenkeule, Schwanfeld): a flat drilled disc of green stone, the haft through its hole."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.08), (0, 0, 0.2), (0, 0, 0.5), (0, 0, 0.6)], [0.016, 0.016, 0.017, 0.015], seed=14)
    # About 17 cm across and 3.5 cm thick, drawn large so that it reads at the game's distance as a flat
    # disc, not a knob.
    ring = [(0.05 * math.cos(2 * math.pi * k / 20), 0.05 * math.sin(2 * math.pi * k / 20), 0.53) for k in range(20)]
    b.tube(ring, [(0.034, 0.017)] * 20, 8, atlas.uv("serpentine"), up=(0, 0, 1), closed=True, seed=15)
    lashing(b, atlas, (0, 0, 0.49), "z", 0.019, 2, 0.012, thickness=0.004)
    return b


def staff(atlas: Atlas) -> MeshBuilder:
    """A hazel staff, a little crooked, held two thirds of the way up."""
    b = MeshBuilder()
    path = [(0, 0, -1.0), (0.01, 0, -0.6), (-0.006, 0, -0.2), (0.0, 0, 0.2), (0.012, 0, 0.45), (0.03, 0, 0.55)]
    haft(b, atlas, path, [0.016, 0.017, 0.018, 0.019, 0.02, 0.018], seed=16)
    return b


def paddle(atlas: Atlas) -> MeshBuilder:
    """A paddle carved from one piece of oak: round loom, leaf-shaped blade below the hand."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.45), (0, 0, 0.0), (0, 0, 0.55)], [0.018, 0.018, 0.02], seed=17, region="oak")
    blade = [(0, 0, -0.45), (0, 0, -0.6), (0, 0, -0.8), (0, 0, -0.98), (0, 0, -1.06)]
    b.tube(
        blade,
        [(0.03, 0.012), (0.065, 0.01), (0.075, 0.009), (0.06, 0.008), (0.02, 0.006)],
        8,
        atlas.uv("oak"),
        up=(0, 1, 0),
        cap=atlas.uv("oak", 0.2, 0.2, 0.8, 0.8),
    )
    return b


def leister(atlas: Atlas) -> MeshBuilder:
    """Fish spear: a long hazel shaft with three barbed bone points lashed at its head."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.9), (0, 0, 0.3), (0, 0, 1.1)], [0.014, 0.015, 0.013], seed=24)
    for k, dx in enumerate((-0.025, 0.0, 0.025)):
        b.tube(
            [(dx * 0.6, 0, 1.06), (dx, 0, 1.18), (dx * 1.2, 0, 1.28)],
            [0.008, 0.006, 0.001],
            5,
            atlas.uv("antler"),
            cap=atlas.uv("antler", 0.3, 0.3, 0.7, 0.7),
            seed=25 + k,
        )
    lashing(b, atlas, (0, 0, 1.08), "z", 0.022, 3, 0.015, thickness=0.005)
    return b


def bow(atlas: Atlas) -> MeshBuilder:
    """Self-bow: a 1.4 m elm stave, flat belly, limbs broad and thin, narrowing to the nocks;
    the string runs on the +Y side, 15 cm from the grip."""
    b = MeshBuilder()
    half = 0.70
    n = 24
    zs = np.linspace(-half, half, n)
    drift = 0.16 / half**2
    path = [(0.0, drift * z * z, z) for z in zs]
    radii = []
    for z in zs:
        t = abs(z) / half
        width = (
            0.0125 + 0.0105 * (1 - t**2) ** 0.7
            if t < 0.12
            else 0.0145 * (1 - 0.65 * ((t - 0.12) / 0.88) ** 1.5) + 0.002
        )
        thick = 0.0105 * (1 - 0.55 * t**2) + 0.002
        radii.append((width, thick))
    b.tube(path, radii, 8, atlas.uv("elm"), up=(0, 1, 0), cap=atlas.uv("elm", 0.2, 0.2, 0.8, 0.8), seed=9)
    grip_z = np.linspace(-0.07, 0.07, 5)
    b.tube(
        [(0.0, drift * z * z, z) for z in grip_z],
        [(0.021, 0.0155)] * 5,
        8,
        atlas.uv("leather"),
        up=(0, 1, 0),
        cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
    )
    tip_y = drift * half * half
    b.tube(
        [(0, tip_y, -half), (0, tip_y - 0.004, 0), (0, tip_y, half)],
        [0.0025] * 3,
        4,
        atlas.uv("cord"),
        cap=atlas.uv("cord", 0.2, 0.2, 0.8, 0.8),
    )
    return b


def quiver_back(atlas: Atlas) -> MeshBuilder:
    """A tube quiver of birch bark and hide on the back, tilted, with seven fletched arrows."""
    b = MeshBuilder()
    # Described in the 'back' prop point's frame (x across the back, y up it, z away from it), in metres.
    bottom, top = np.array([-0.07, -0.20, 0.07]), np.array([0.09, 0.16, 0.07])
    axis = (top - bottom) / np.linalg.norm(top - bottom)
    body = [bottom + (top - bottom) * t for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    b.tube(
        body,
        [0.032, 0.05, 0.056, 0.056, 0.058],
        10,
        atlas.uv("leather"),
        up=(0, 0, 1),
        cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
        wobble=0.03,
        seed=10,
    )
    b.tube(
        [bottom + (top - bottom) * 0.86, bottom + (top - bottom) * 0.97],
        [0.061, 0.061],
        10,
        atlas.uv("bark"),
        up=(0, 0, 1),
    )
    side = np.cross(axis, [0, 0, 1])
    rng = np.random.RandomState(17)
    for k in range(7):
        a = 2 * math.pi * k / 7
        base = top + side * 0.03 * math.cos(a) + np.array([0, 0, 1]) * 0.03 * math.sin(a)
        spread = side * (0.02 * math.cos(a) + rng.uniform(-0.01, 0.01)) + np.array([0, 0, 1]) * (0.02 * math.sin(a))
        tip = base + axis * (0.16 + 0.03 * rng.uniform()) + spread
        shaft_start = base - axis * 0.06
        b.tube(
            [shaft_start, tip], [0.0045, 0.0045], 4, atlas.uv("wood"), cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8), seed=k
        )
        for sign in (-1, 1):
            n_dir = np.cross(axis, spread / (np.linalg.norm(spread) + 1e-9))
            a0, a1 = tip - axis * 0.065, tip - axis * 0.012
            off = n_dir * 0.015 * sign
            b.quad(a0, a1, a1 + off, a0 + off, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
            b.quad(a0, a0 + off, a1 + off, a1, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
    b.swap_yz()  # written above in the prop frame (x, up, depth)
    return b


def pack(atlas: Atlas) -> MeshBuilder:
    """The exchange carrier's load: a hide bag on a frame of two sticks, a rolled hide across the top,
    a bundle of flint blades and a string of shells tied on the side."""
    b = MeshBuilder()
    # 'back' prop frame (x across the back, y up it, z away from it), metres.
    bag = [np.array([0.0, y, 0.12]) for y in (-0.26, -0.18, 0.0, 0.14, 0.2)]
    b.tube(
        bag,
        [(0.1, 0.06), (0.17, 0.1), (0.18, 0.11), (0.16, 0.1), (0.1, 0.06)],
        10,
        atlas.uv("hide"),
        up=(0, 0, 1),
        cap=atlas.uv("hide", 0.3, 0.3, 0.7, 0.7),
        wobble=0.05,
        seed=40,
    )
    for x in (-0.15, 0.15):  # the frame sticks, from the hips to above the shoulders
        b.tube(
            [(x, -0.34, 0.05), (x * 1.05, 0.0, 0.06), (x * 1.1, 0.3, 0.07)],
            [0.013, 0.013, 0.011],
            6,
            atlas.uv("wood"),
            cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8),
            seed=41,
        )
    b.tube(  # rolled hide on top
        [(-0.2, 0.24, 0.1), (0.0, 0.25, 0.1), (0.2, 0.24, 0.1)],
        [0.055, 0.06, 0.055],
        10,
        atlas.uv("leather"),
        up=(0, 1, 0),
        cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
        seed=42,
    )
    lashing(b, atlas, (-0.12, 0.25, 0.1), "x", 0.062, 1, 0.0, thickness=0.006)
    lashing(b, atlas, (0.12, 0.25, 0.1), "x", 0.062, 1, 0.0, thickness=0.006)
    # A bundle of long flint blades, standing at the side of the bag.
    for k in range(5):
        x0 = 0.2 + 0.012 * k
        b.tube(
            [(x0, -0.12, 0.1 + 0.01 * (k % 2)), (x0 + 0.005, 0.08, 0.1 + 0.01 * (k % 2))],
            [(0.012, 0.003), (0.008, 0.002)],
            4,
            atlas.uv("flint"),
            up=(0, 0, 1),
            cap=atlas.uv("flint", 0.2, 0.2, 0.8, 0.8),
            seed=43 + k,
        )
    lashing(b, atlas, (0.225, -0.02, 0.105), "z", 0.035, 1, 0.0, thickness=0.005)
    # A string of shell beads hanging from the bottom of the bag.
    for k in range(7):
        t = k / 6
        lump(
            b,
            atlas,
            "shell",
            (-0.12 + 0.24 * t, -0.3 - 0.05 * math.sin(math.pi * t), 0.2),
            (0.02, 0.02, 0.016),
            seed=50 + k,
            axis=(1, 0, 0),
            sides=5,
        )
    b.swap_yz()
    return b


def shuttle(atlas: Atlas, region: str, count: int, size: float, seed: int) -> MeshBuilder:
    """A load carried in both arms (carry_ore animations), where vanilla's stone block sits at weapon_R."""
    b = MeshBuilder()
    rng = np.random.RandomState(seed)
    # Centre of vanilla's shuttle_stone block in the weapon_R frame, in metres (Blender axes).
    centre = np.array([0.12, -0.06, 0.18])
    for k in range(count):
        offset = rng.uniform(-1, 1, 3) * np.array([0.09, 0.06, 0.05])
        if k == 0:
            offset[:] = 0
        dims = size * rng.uniform(0.75, 1.15, 3)
        lump(b, atlas, region, centre + offset, tuple(dims), seed=seed + k, axis=rng.uniform(-1, 1, 3))
    return b


def shuttle_flint(atlas: Atlas) -> MeshBuilder:
    return shuttle(atlas, "nodule", 5, 0.13, 60)


def shuttle_stone(atlas: Atlas) -> MeshBuilder:
    return shuttle(atlas, "amphibolite", 3, 0.17, 70)


def tools_belt(atlas: Atlas) -> MeshBuilder:
    """At the carpenter's left hip: a small maul and two antler wedges hanging from a cord."""
    b = MeshBuilder()
    # sheath_L frame is close to the model's: Blender X sideways (out), Z up, -Y forward.
    haft(b, atlas, [(0.04, -0.02, 0.02), (0.04, -0.04, -0.2)], [0.012, 0.012], seed=18, region="oak")
    b.tube(
        [(0.04, -0.02, -0.2), (0.04, -0.05, -0.2), (0.04, -0.08, -0.2)],
        [0.03, 0.034, 0.03],
        8,
        atlas.uv("oak"),
        up=(0, 0, 1),
        cap=atlas.uv("oak", 0.2, 0.2, 0.8, 0.8),
        seed=19,
    )
    for k, dx in enumerate((-0.01, 0.025)):
        b.tube(
            [(0.07 + dx, 0.04, 0.0), (0.07 + dx, 0.045, -0.08), (0.07 + dx, 0.05, -0.15)],
            [(0.016, 0.01), (0.014, 0.008), (0.006, 0.003)],
            6,
            atlas.uv("antler"),
            up=(1, 0, 0),
            cap=atlas.uv("antler", 0.2, 0.2, 0.8, 0.8),
            seed=21 + k,
        )
    return b


# --------------------------------------------------------------------------- ornaments fitted to the bodies


def body(mesh: str) -> pf.Model:
    return pf.read_pmd(pf.vanilla(f"art/meshes/skeletal/new/{mesh}.dae"))


def section(model: pf.Model, origin, normal) -> np.ndarray:
    """Points where the body's surface crosses a plane (model space, bind pose)."""
    v, n = model.positions, np.asarray(normal, dtype=np.float64)
    d = (v - np.asarray(origin)) @ n
    out = []
    for face in model.faces:
        for i in range(3):
            p, q = face[i], face[(i + 1) % 3]
            if (d[p] > 0) != (d[q] > 0):
                out.append(v[p] + d[p] / (d[p] - d[q]) * (v[q] - v[p]))
    return np.array(out)


def surface_ring(model: pf.Model, centre, axis, height_of, count: int, gap: float, limit: float) -> np.ndarray:
    """A loop round the body: for each of `count` directions round `axis` (from the front, -Z),
    the point of the body's surface at `height_of(angle)` along the axis, pushed `gap` outwards.
    `limit` drops surface points further than that from the axis (arms beside a neck)."""
    axis = np.asarray(axis, dtype=np.float64)
    axis /= np.linalg.norm(axis)
    front = np.array([0.0, 0.0, -1.0])
    front = front - axis * np.dot(front, axis)
    front /= np.linalg.norm(front)
    side = np.cross(axis, front)
    out = []
    for k in range(count):
        a = 2 * math.pi * k / count
        direction = front * math.cos(a) + side * math.sin(a)
        level = np.asarray(centre) + axis * height_of(a)
        pts = section(model, level, axis)
        rel = pts - level
        dist = np.linalg.norm(rel, axis=1)
        rel, dist = rel[dist < limit], dist[dist < limit]
        cos = (rel @ direction) / np.maximum(dist, 1e-9)
        ahead = cos > 0.95
        # The first surface the ray from the axis crosses (the neck, not the shoulder beyond it).
        radius = (
            float(np.min(rel[ahead] @ direction))
            if ahead.any()
            else float(np.max(rel[np.argsort(-cos)[:3]] @ direction))
        )
        out.append(level + direction * (radius + gap))
    return np.array(out)


def to_prop_frame(model: pf.Model, point: str, pts: np.ndarray) -> np.ndarray:
    """Model-space points (mesh units) → the prop point's frame, in Blender axes and metres."""
    inverse = np.linalg.inv(model.prop_matrix(point))
    local = (inverse[:3, :3] @ pts.T).T + inverse[:3, 3]
    return local[:, [0, 2, 1]] / UNITS_PER_METRE


def beads(b: MeshBuilder, atlas: Atlas, path: np.ndarray, size: float, seed: int) -> None:
    """A closed string of round beads along a loop (bead every other ring of the tube)."""
    radii = [size if k % 2 == 0 else size * 0.55 for k in range(len(path))]
    b.tube(list(path), radii, 6, atlas.uv("shell"), closed=True, wobble=0.1, seed=seed)


def necklace(mesh: str, front_drop: float) -> Callable[[Atlas], MeshBuilder]:
    def build(atlas: Atlas) -> MeshBuilder:
        model = body(mesh)
        neck = model.bone_translations[16]  # the head bone, top of the neck
        centre = np.array([0.0, neck[1] - 0.16, 0.03])

        def height(a: float) -> float:
            return -front_drop * ((1 + math.cos(a)) / 2) ** 1.6

        loop = surface_ring(model, centre, (0, 1, 0), height, 36, 0.05, 0.6)
        path = to_prop_frame(model, "bevor", loop)
        b = MeshBuilder()
        beads(b, atlas, path, 0.013, seed=80)
        # The pendant: a flat oval of shell hanging at the front.
        low = path[0]
        b.tube(
            [low + np.array(d) for d in ((0, -0.004, -0.008), (0, -0.006, -0.032), (0, -0.006, -0.05))],
            [(0.012, 0.004), (0.02, 0.005), (0.01, 0.004)],
            8,
            atlas.uv("shell"),
            up=(0, 1, 0),
            cap=atlas.uv("shell", 0.3, 0.3, 0.7, 0.7),
            seed=81,
        )
        return b

    return build


def armring(atlas: Atlas) -> MeshBuilder:
    """A Spondylus arm ring on the left upper arm: a thick ring of cut shell, fitted to the arm."""
    model = body("m_tunic_short")
    shoulder, elbow = model.bone_translations[5], model.bone_translations[6]
    axis = elbow - shoulder
    centre = shoulder + axis * 0.55
    loop = surface_ring(model, centre, axis, lambda _a: 0.0, 18, 0.015, 0.25)
    b = MeshBuilder()
    b.tube(
        list(to_prop_frame(model, "armpad_L", loop)),
        [(0.012, 0.016)] * 18,
        8,
        atlas.uv("shell"),
        closed=True,
        seed=82,
    )
    return b


def buckle(atlas: Atlas) -> MeshBuilder:
    """An oval Spondylus buckle at the front of the belt."""
    model = body("m_tunic_short")
    level = np.array([0.0, 2.33, 0.0])
    pts = section(model, level, (0, 1, 0))
    front = pts[np.abs(pts[:, 0]) < 0.12]
    z = float(front[:, 2].min()) - 0.02
    centre = to_prop_frame(model, "fauld", np.array([[0.0, 2.33, z]]))[0]
    b = MeshBuilder()
    b.tube(
        [centre + np.array((dx, 0, 0)) for dx in (-0.04, -0.02, 0.02, 0.04)],
        [(0.012, 0.004), (0.026, 0.006), (0.026, 0.006), (0.012, 0.004)],
        10,
        atlas.uv("shell"),
        up=(0, 1, 0),
        cap=atlas.uv("shell", 0.3, 0.3, 0.7, 0.7),
        seed=83,
    )
    return b


MODEL = PropSet(
    name="lbk_tools",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    props={
        "adze": adze_standard,
        "adze_heavy": adze_heavy,
        "adze_flat": adze_flat,
        "hoe": hoe,
        "sickle": sickle,
        "knife": knife,
        "pick": pick,
        "hammerstone": hammerstone,
        "maul": maul,
        "disc_mace": disc_mace,
        "staff": staff,
        "paddle": paddle,
        "leister": leister,
        "bow": bow,
        "quiver_back": quiver_back,
        "pack": pack,
        "shuttle_flint": shuttle_flint,
        "shuttle_stone": shuttle_stone,
        "tools_belt": tools_belt,
        "necklace_m": necklace("m_tunic_short", 0.2),
        "necklace_f": necklace("f_dress", 0.24),
        "armring": armring,
        "buckle": buckle,
    },
    scale=UNITS_PER_METRE,
)

if __name__ == "__main__":
    main(MODEL)
