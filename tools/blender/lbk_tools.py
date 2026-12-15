"""Hand-held tools, weapons, loads and ornaments of the Linear Pottery (LBK) people.

    blender -b --factory-startup --python tools/blender/lbk_tools.py -- --out mod/art

One atlas (`textures/skins/props/neolithic/lbk_tools.png`) and static meshes
(`meshes/props/neolithic/*.dae`) wired to the vanilla skeleton's prop points by
the actors of `art/actors/props/units/neolithic/` (tools/build_actors.py):

| mesh           | what                                                             | attach point  |
|----------------|------------------------------------------------------------------|---------------|
| adze           | shoe-last adze (Schuhleistenkeil): polished blade on a knee      | weapon_R      |
| adze_heavy     | the long, high-backed adze of the older men's graves             | weapon_R      |
| adze_flat      | flat adze (Flachhacke): short, broad and thin                    | weapon_R      |
| adze*_fell     | the same three, blade at +X, for the felling swing               | weapon_L      |
| hoe            | the adze on a long haft, for tilling                             | weapon_R      |
| sickle         | wooden haft with flint blades set along its inner edge           | weapon_R      |
| knife          | flint blade, wooden grip, lashing                                | weapon_R      |
| pick           | red-deer antler pick (pick_mine: blade at +X, the mining swing)  | weapon_R      |
| hammerstone    | quartzite cobble, for breaking rock                              | weapon_R      |
| maul           | wooden beetle (mallet), for building                             | weapon_R      |
| disc_mace      | drilled disc-shaped stone mace head on a haft                    | weapon_R      |
| club           | root-knob club of oak (the Clubman)                              | weapon_R      |
| spear          | hazel spear with a leaf-shaped flint point (the guards)          | weapon_R      |
| crook          | herder's crook, a long staff hooked at the top                   | weapon_R      |
| dagger         | tanged copper dagger with a midrib, bound wooden grip            | weapon_R      |
| stone_mace     | pear-shaped stone mace head on a stout haft                      | weapon_R      |
| flint_bag      | the flint miner's hide bag of nodules                            | back          |
| staff          | hazel walking staff                                              | weapon_R      |
| paddle         | oak paddle with a leaf-shaped blade                              | weapon_R      |
| paddle_row     | the paddle as the paddling fishermen hold it, longer              | weapon_L/_R   |
| leister        | fish spear with three bone points                                | weapon_R      |
| (bow)          | elm self-bow, 1.4 m, string on the +Y side: skinned by tools/build_bow.py | weapon_bow |
| quiver_back    | bark/leather quiver with fletched arrows                         | back          |
| pack           | exchange carrier's hide pack: flint blades, shells, a rolled hide | back          |
| shuttle_flint  | flint nodules carried in the arms                                | weapon_R      |
| shuttle_stone  | rough stone blanks carried in the arms                           | weapon_R      |
| tools_belt     | wedges and a small maul hanging at the hip (carpenter)           | sheath_L      |
| necklace_m/_f  | *Spondylus* bead necklace with a pendant (fitted to each body)   | bevor         |
| armring        | *Spondylus* arm ring on the left upper arm                       | armpad_L      |
| buckle         | oval *Spondylus* belt buckle                                     | fauld         |
| copper_club    | the Kutuluk hero's solid copper club, diamond in section         | weapon_R      |
| smith_hammer   | the Pershin hero's heavy stone hammer on a short haft            | weapon_R      |
| mould_belt     | a two-piece stone mould for a sleeved axe, bound, at the hip     | sheath_L      |
| gold_rings     | two gold hair rings at the temples (the Chief of Utyevka)        | helmet        |
| copper_club_hero | the Kutuluk club drawn larger still, for the hero              | weapon_R      |
| porphyrite_mace | pear-shaped head of dark green porphyrite on a stout haft (Yamnaya) | weapon_R    |
| torch          | birch-bark torch, burning (the Keeper of the House Fire)         | weapon_R      |
| figurine       | a painted clay figurine of a woman (the Keeper)                  | weapon_L      |
| painted_vessel | a small painted pot on a cord at the hip (the Trypillia Healer)  | sheath_L      |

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

Which way a blade must point depends on the animation that moves the hand, not
on the tool: tools held at rest and swung in a fight are turned so that their
blade lies at -Y (`leading`), those of the felling and mining swings keep it at
+X. A tool used in both is written twice.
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
    "shell_red",
    "serpentine_pale",
    "tusk",
    "ochre_hide",
    "fur",
    "copper",
    "fleece",
    "gold",
    "painted",
]
REGIONS = {name: (6 + (i % 5) * 101, 6 + (i // 5) * 101, 88, 88) for i, name in enumerate(NAMES)}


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


def shell_red(h: int, w: int, seed: int = 305) -> Painted:
    """The coral-red outer layer of the Spondylus valve, ground into beads."""
    tone = fbm((h, w), beta=2.2, seed=seed)
    rgb = mix(hex_rgb("#8E2F22"), hex_rgb("#C2563A"), np.clip(tone * 1.2, 0, 1))
    return Painted(np.clip(rgb, 0, 1), tone * 0.4)


def serpentine_pale(h: int, w: int, seed: int = 315) -> Painted:
    """The pale green-white serpentinite of the Schwanfeld disc maces, polished, with darker veins."""
    base = fbm((h, w), beta=2.4, seed=seed)
    veins = smoothstep(0.45, 0.5, np.abs(fbm((h, w), beta=1.8, seed=seed + 1) - 0.5) * -1 + 0.95)
    rgb = mix(hex_rgb("#9DAE93"), hex_rgb("#D6DECB"), np.clip(base * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#4F6449"), veins * 0.6)
    return Painted(np.clip(rgb, 0, 1), base * 0.3)


def tusk(h: int, w: int, seed: int = 325) -> Painted:
    """Boar tusk: ivory with a yellowed base."""
    tone = fbm((h, w), beta=2.0, seed=seed)
    rows = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    rgb = mix(hex_rgb("#C9B48A"), hex_rgb("#F1EAD8"), np.clip(rows * 0.8 + tone * 0.4, 0, 1))
    return Painted(np.clip(rgb, 0, 1), tone * 0.3)


def ochre_hide(h: int, w: int, seed: int = 335) -> Painted:
    """A strip of hide rubbed with red ochre."""
    tone = fbm((h, w), beta=2.0, seed=seed)
    rgb = mix(hex_rgb("#5A2016"), hex_rgb("#8E3A24"), np.clip(tone * 1.3, 0, 1))
    return Painted(np.clip(rgb, 0, 1), tone * 0.4)


def fur(h: int, w: int, seed: int = 345) -> Painted:
    """Short brown fur, streaked along the hair."""
    streak = fbm((h, w), beta=1.4, seed=seed, stretch=(1.0, 8.0))
    rgb = mix(hex_rgb("#2E2219"), hex_rgb("#7A5E44"), np.clip(streak * 1.3, 0, 1))
    return Painted(np.clip(rgb, 0, 1), streak * 0.6)


def fleece(h: int, w: int, seed: int = 347) -> Painted:
    """A sheepskin's wool, curly and creamy white."""
    curl = fbm((h, w), beta=0.9, seed=seed)
    rgb = mix(hex_rgb("#A89C86"), hex_rgb("#EFE8D8"), np.clip(curl * 1.4 - 0.1, 0, 1))
    return Painted(np.clip(rgb, 0, 1), curl * 1.2)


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


def copper(h: int, w: int, seed: int = 365) -> Painted:
    """Cast arsenical copper: warm metal, brighter where it is worn, a dull green-brown patina in spots
    (drawn light so that a small blade reads at the game's distance)."""
    tone = fbm((h, w), beta=2.2, seed=seed)
    patina = smoothstep(0.66, 0.82, fbm((h, w), beta=1.0, seed=seed + 1))
    rgb = mix(hex_rgb("#8A4A26"), hex_rgb("#E0995E"), np.clip(tone * 1.25, 0, 1))
    rgb = mix(rgb, hex_rgb("#5E6A4A"), patina * 0.45)
    return Painted(np.clip(rgb, 0, 1), tone * 0.3)


def gold(h: int, w: int, seed: int = 367) -> Painted:
    """Gold, bright and warm, with the granules of the Utyevka rings as darker dots."""
    tone = fbm((h, w), beta=2.0, seed=seed)
    grains = smoothstep(0.78, 0.9, fbm((h, w), beta=0.6, seed=seed + 1))
    rgb = mix(hex_rgb("#A8781E"), hex_rgb("#F6D867"), np.clip(tone * 1.3, 0, 1))
    rgb = mix(rgb, hex_rgb("#7A5412"), grains * 0.6)
    return Painted(np.clip(rgb, 0, 1), tone * 0.3 + grains)


def painted_pottery(h: int, w: int, seed: int = 369) -> Painted:
    """Cucuteni-Trypillia painted pottery: a buff-white slip, bands of red-brown spirals between black lines,
    laid round the pot (u runs round it, v up it)."""
    tone = fbm((h, w), beta=2.2, seed=seed)
    u = np.linspace(0, 1, w)[None, :] * np.ones((h, 1))
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    rgb = mix(hex_rgb("#D8C7A4"), hex_rgb("#EFE3C6"), np.clip(tone * 1.2, 0, 1))
    band = np.abs(v - 0.5) < 0.2
    swirl = np.abs(np.sin(u * 2 * np.pi * 3 + np.sin(v * 2 * np.pi * 2.5) * 1.6)) < 0.32
    rgb = mix(rgb, hex_rgb("#8E3A22"), (band & swirl)[..., None] * 0.9)
    for edge in (0.28, 0.72, 0.12, 0.88):
        line = np.abs(v - edge) < 0.025
        rgb = mix(rgb, hex_rgb("#231A14"), line[..., None] * 0.9)
    return Painted(np.clip(rgb, 0, 1), tone * 0.2)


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
        ("shell_red", shell_red(*atlas.size_of("shell_red"))),
        ("serpentine_pale", serpentine_pale(*atlas.size_of("serpentine_pale"))),
        ("tusk", tusk(*atlas.size_of("tusk"))),
        ("ochre_hide", ochre_hide(*atlas.size_of("ochre_hide"))),
        ("fur", fur(*atlas.size_of("fur"))),
        ("fleece", fleece(*atlas.size_of("fleece"))),
        ("copper", copper(*atlas.size_of("copper"))),
        ("gold", gold(*atlas.size_of("gold"))),
        ("painted", painted_pottery(*atlas.size_of("painted"))),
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
    """The heavy shoe-last adze: a long blade, U-section, high back (older men's graves), dark amphibolite;
    drawn longer and deeper than the common adze so that it can be told from it at the game's distance."""
    return adze(atlas, length=0.74, thick=0.021, blade=0.42, width=0.03, height=0.036, region="amphibolite")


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
    """Disc mace (Scheibenkeule, Schwanfeld): a flat drilled disc of pale serpentinite, the haft through its
    hole (so the disc lies across the haft). About 23 cm across, 4.5 cm thick at the hole and thin at the
    rim, drawn large so that it reads at the game's distance as a disc, not a knob; a short, stout haft,
    a dark ring of pitch round the hole and a dark lashing under the head."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.06), (0, 0, 0.16), (0, 0, 0.38), (0, 0, 0.5)], [0.021, 0.021, 0.022, 0.02], seed=14)
    top = 0.44
    # The disc: a lens turned about the haft, from the hole (r 0.022) to the rim (r 0.115).
    radii = [0.024, 0.05, 0.085, 0.108, 0.115]
    halves = [0.023, 0.02, 0.014, 0.007, 0.0]
    sides = 24
    for sign in (1, -1):
        for k in range(len(radii) - 1):
            for i in range(sides):
                a0, a1 = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
                r0, r1 = radii[k], radii[k + 1]
                z0, z1 = top + sign * halves[k], top + sign * halves[k + 1]
                p = [
                    (r0 * math.cos(a0), r0 * math.sin(a0), z0),
                    (r1 * math.cos(a0), r1 * math.sin(a0), z1),
                    (r1 * math.cos(a1), r1 * math.sin(a1), z1),
                    (r0 * math.cos(a1), r0 * math.sin(a1), z0),
                ]
                u0, v0, u1, v1 = atlas.uv(
                    "serpentine_pale", 0.1 + 0.8 * i / sides, 0.1, 0.1 + 0.8 * (i + 1) / sides, 0.9
                )
                b.polygon(
                    p,
                    [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                    smooth=("disc", sign),
                    outward_from=(0, 0, top - sign * 1.0),
                )
    for z in (top + 0.024, top - 0.024):  # the dark ring of pitch round the hole, both faces
        ring = [(0.028 * math.cos(2 * math.pi * k / 12), 0.028 * math.sin(2 * math.pi * k / 12), z) for k in range(12)]
        b.tube(ring, [0.007] * 12, 5, atlas.uv("leather", 0.1, 0.1, 0.3, 0.3), closed=True, seed=15)
    lashing(b, atlas, (0, 0, top - 0.05), "z", 0.025, 3, 0.012, thickness=0.005)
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


def paddle_row(atlas: Atlas) -> MeshBuilder:
    """The paddle held as 0 A.D.'s paddling fishermen hold theirs (props/units/row.xml, in the left hand):
    the grip 0.55 m above the hand, a long loom, the leaf blade below, its flat across the hand (along Y).
    Longer than `paddle` so that the blade reaches the water from the dugout's floor."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.95), (0, 0, 0.0), (0, 0, 0.55)], [0.018, 0.018, 0.02], seed=18, region="oak")
    blade = [(0, 0, -0.95), (0, 0, -1.15), (0, 0, -1.4), (0, 0, -1.62), (0, 0, -1.72)]
    b.tube(
        blade,
        [(0.03, 0.012), (0.07, 0.01), (0.08, 0.009), (0.065, 0.008), (0.02, 0.006)],
        8,
        atlas.uv("oak"),
        up=(1, 0, 0),
        cap=atlas.uv("oak", 0.2, 0.2, 0.8, 0.8),
    )
    return b


def leister(atlas: Atlas) -> MeshBuilder:
    """Fish spear: a long hazel shaft with three barbed bone points lashed at its head."""
    b = MeshBuilder()
    # Drawn thicker than a real one (2 cm shaft) so that it does not vanish at the game's distance.
    haft(b, atlas, [(0, 0, -0.9), (0, 0, 0.3), (0, 0, 1.1)], [0.02, 0.021, 0.018], seed=24)
    for k, dx in enumerate((-0.03, 0.0, 0.03)):
        b.tube(
            [(dx * 0.6, 0, 1.06), (dx, 0, 1.2), (dx * 1.2, 0, 1.32)],
            [0.012, 0.009, 0.0015],
            5,
            atlas.uv("antler"),
            cap=atlas.uv("antler", 0.3, 0.3, 0.7, 0.7),
            seed=25 + k,
        )
    lashing(b, atlas, (0, 0, 1.08), "z", 0.028, 3, 0.015, thickness=0.006)
    return b


BOW_HALF = 0.70  # half the stave's length, metres
BOW_DRIFT = 0.16  # how far the nocks stand forward of the grip (+Y), metres


def bow(atlas: Atlas) -> MeshBuilder:
    """Self-bow: a 1.4 m elm stave, flat belly, limbs broad and thin, narrowing to the nocks;
    the string runs on the +Y side, 15 cm from the grip. tools/build_bow.py skins the two parts
    (`bow_parts`) to 0 A.D.'s bow skeleton, so that the string is drawn when the archer shoots."""
    stave, string = bow_parts(atlas)
    stave.extend(string)
    return stave


def bow_parts(atlas: Atlas) -> tuple[MeshBuilder, MeshBuilder]:
    """The bow's stave (with its grip) and its string, apart."""
    b = MeshBuilder()
    half = BOW_HALF
    n = 24
    zs = np.linspace(-half, half, n)
    drift = BOW_DRIFT / half**2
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
    string = MeshBuilder()
    # Several points along the string, so that it bends where the skeleton draws it back.
    string.tube(
        [(0, tip_y - 0.004 * (1 - abs(z) / half), z) for z in np.linspace(-half, half, 9)],
        [0.0025] * 9,
        4,
        atlas.uv("cord"),
        cap=atlas.uv("cord", 0.2, 0.2, 0.8, 0.8),
    )
    return b, string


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
    # The frame sticks, from the hips to well above the head, so that the load shows from the front too.
    for x in (-0.15, 0.15):
        b.tube(
            [(x, -0.34, 0.05), (x * 1.05, 0.0, 0.06), (x * 1.1, 0.3, 0.08), (x * 1.12, 0.62, 0.1)],
            [0.014, 0.014, 0.013, 0.011],
            6,
            atlas.uv("wood"),
            cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8),
            seed=41,
        )
    b.tube(  # the crossbar at the top
        [(-0.19, 0.58, 0.1), (0.0, 0.59, 0.1), (0.19, 0.58, 0.1)],
        [0.012, 0.012, 0.012],
        6,
        atlas.uv("wood"),
        cap=atlas.uv("wood", 0.2, 0.2, 0.8, 0.8),
        seed=44,
    )
    for y, r, seed in ((0.27, 0.06, 42), (0.42, 0.075, 45)):  # rolled hides tied on, one above the other
        b.tube(
            [(-0.21, y - 0.01, 0.11), (0.0, y, 0.11), (0.21, y - 0.01, 0.11)],
            [r * 0.92, r, r * 0.92],
            10,
            atlas.uv("leather" if seed == 42 else "hide"),
            up=(0, 1, 0),
            cap=atlas.uv("leather", 0.2, 0.2, 0.8, 0.8),
            seed=seed,
        )
        lashing(b, atlas, (-0.12, y, 0.11), "x", r + 0.003, 1, 0.0, thickness=0.006)
        lashing(b, atlas, (0.12, y, 0.11), "x", r + 0.003, 1, 0.0, thickness=0.006)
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


def club(atlas: Atlas) -> MeshBuilder:
    """A root-knob club (the Clubman, a hypothesis): a straight oak haft swelling into the knob of the
    root it was cut with, drawn large so that it reads as a club, not a stick, at the game's distance."""
    b = MeshBuilder()
    path = [(0, 0, -0.08), (0, 0, 0.1), (0.004, 0, 0.3), (0.01, 0, 0.42), (0.016, 0, 0.5)]
    haft(b, atlas, path, [0.017, 0.018, 0.022, 0.03, 0.036], seed=81, region="oak")
    lump(b, atlas, "oak", (0.02, 0.0, 0.58), (0.2, 0.13, 0.12), seed=82, sides=9)
    lump(b, atlas, "oak", (0.05, 0.0, 0.61), (0.08, 0.07, 0.07), seed=83, axis=(1, 0, 0.4))
    lashing(b, atlas, (0, 0, 0.02), "z", 0.02, 3, 0.012, thickness=0.004)
    return b


def spear(atlas: Atlas) -> MeshBuilder:
    """A thrusting spear (the guards): a hazel shaft held at the origin, a leaf-shaped flint point
    bound on with cord and birch tar. 1.9 m, as 0 A.D.'s spear shafts (grip 0.87 m from the butt); the
    point is drawn broad so that it shows."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.87), (0, 0, 0.0), (0, 0, 0.6), (0, 0, 1.0)], [0.016, 0.018, 0.017, 0.015], seed=84)
    point = [(0, 0, 0.96), (0, 0, 1.02), (0, 0, 1.1), (0, 0, 1.18), (0, 0, 1.23)]
    b.tube(
        point,
        [(0.012, 0.007), (0.034, 0.009), (0.036, 0.009), (0.022, 0.006), (0.002, 0.001)],
        6,
        atlas.uv("flint"),
        up=(0, 1, 0),
        cap=atlas.uv("flint", 0.2, 0.2, 0.8, 0.8),
    )
    lashing(b, atlas, (0, 0, 0.97), "z", 0.02, 3, 0.012, thickness=0.005)
    return b


def crook(atlas: Atlas) -> MeshBuilder:
    """A herder's crook: a long staff, thicker than the walking staff, its top bent over into a hook
    (the crooks of the stelae)."""
    b = MeshBuilder()
    path = [
        (0, 0, -1.0),
        (0.008, 0, -0.5),
        (0.0, 0, 0.1),
        (0.004, 0, 0.55),
        (0.0, 0, 0.72),
        (0.03, 0, 0.82),
        (0.09, 0, 0.85),
        (0.14, 0, 0.8),
        (0.14, 0, 0.72),
    ]
    haft(b, atlas, path, [0.018, 0.019, 0.02, 0.02, 0.019, 0.018, 0.017, 0.016, 0.014], seed=85)
    return b


def dagger(atlas: Atlas) -> MeshBuilder:
    """A tanged copper dagger: a leaf-shaped blade with a raised midrib, its tang in a wooden grip bound
    with cord. About 22 cm, drawn two and a half times as large so that the blade shows at the game's distance,
    the blade towards +Z."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.09), (0, 0, 0.0), (0, 0, 0.1)], [0.019, 0.02, 0.021], seed=86)
    lashing(b, atlas, (0, 0, 0.0), "z", 0.022, 3, 0.027, thickness=0.005)
    blade = [(0, 0, 0.095), (0, 0, 0.15), (0, 0, 0.28), (0, 0, 0.42), (0, 0, 0.54)]
    b.tube(
        blade,
        [(0.055, 0.009), (0.062, 0.009), (0.051, 0.008), (0.029, 0.006), (0.002, 0.001)],
        8,
        atlas.uv("copper"),
        up=(0, 1, 0),
        cap=atlas.uv("copper", 0.2, 0.2, 0.8, 0.8),
    )
    b.tube(  # the midrib, standing out on both faces
        [(0, 0, 0.1), (0, 0, 0.35), (0, 0, 0.5)],
        [(0.01, 0.014), (0.009, 0.013), (0.002, 0.004)],
        6,
        atlas.uv("copper", 0.4, 0.4, 0.6, 0.6),
        up=(0, 1, 0),
    )
    return b


def stone_mace(atlas: Atlas) -> MeshBuilder:
    """A stone mace (Trypillia): a pear-shaped head of pale sandstone with a shaft hole, on a stout haft
    that shows above it; a dark lashing under the head. Drawn large, as the disc mace."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.06), (0, 0, 0.2), (0, 0, 0.45), (0, 0, 0.6)], [0.02, 0.021, 0.022, 0.018], seed=87)
    head = [(0, 0, 0.4), (0, 0, 0.43), (0, 0, 0.48), (0, 0, 0.54), (0, 0, 0.58)]
    b.tube(
        head,
        [0.035, 0.07, 0.085, 0.07, 0.03],
        12,
        atlas.uv("cobble"),
        up=(0, 1, 0),
        cap=atlas.uv("cobble", 0.2, 0.2, 0.8, 0.8),
        wobble=0.06,
        seed=88,
    )
    lashing(b, atlas, (0, 0, 0.36), "z", 0.025, 3, 0.012, thickness=0.005)
    return b


def flint_bag(atlas: Atlas) -> MeshBuilder:
    """The flint miner's load: a hide bag on the back, nodules of flint heaped in its open mouth (white
    cortex, black where knocked), a cord across it."""
    b = MeshBuilder()
    # 'back' prop frame (x across the back, y up it, z away from it), metres.
    bag = [np.array([0.0, y, 0.12]) for y in (-0.3, -0.22, -0.05, 0.1, 0.16)]
    b.tube(
        bag,
        [(0.09, 0.06), (0.16, 0.11), (0.18, 0.12), (0.17, 0.12), (0.15, 0.11)],
        10,
        atlas.uv("hide"),
        up=(0, 0, 1),
        cap=atlas.uv("hide", 0.3, 0.3, 0.7, 0.7),
        wobble=0.06,
        seed=91,
    )
    rng = np.random.RandomState(92)
    for k in range(6):
        x = rng.uniform(-0.11, 0.11)
        z = 0.12 + rng.uniform(-0.06, 0.06)
        lump(
            b,
            atlas,
            "nodule",
            (x, 0.19 + 0.03 * (k % 2), z),
            (0.11, 0.08, 0.08),
            seed=93 + k,
            axis=rng.uniform(-1, 1, 3),
        )
    b.tube(  # the cord over the shoulder
        [(-0.16, 0.1, 0.03), (-0.05, 0.22, 0.0), (0.08, 0.3, -0.01)],
        [0.008, 0.008, 0.008],
        5,
        atlas.uv("cord"),
        seed=99,
    )
    b.swap_yz()
    return b


def placed(b: MeshBuilder, rotation: np.ndarray, offset) -> MeshBuilder:
    """Turn every face of a builder by a 3x3 rotation, then move it (to sling a tool in another frame)."""
    off = np.asarray(offset, dtype=np.float64)
    for face in b._faces:
        face.points = [rotation @ p + off for p in face.points]
        face.normal = rotation @ face.normal
    b.prop_points = {k: rotation @ v + off for k, v in b.prop_points.items()}
    return b


def turn(axis: str, degrees: float) -> np.ndarray:
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return {
        "x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]),
        "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
        "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]),
    }[axis]


def maul_back(atlas: Atlas) -> MeshBuilder:
    """The master carpenter's great beetle, slung across the back, its oak head above the right shoulder.
    'back' prop frame after swap_yz: X across the back, Z up it, Y away from it (metres)."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.05), (0, 0, 0.3), (0, 0, 0.62)], [0.019, 0.02, 0.022], seed=12, region="oak")
    b.tube(
        [(-0.17, 0, 0.68), (-0.08, 0, 0.68), (0.08, 0, 0.68), (0.17, 0, 0.68)],
        [0.07, 0.078, 0.078, 0.072],
        12,
        atlas.uv("oak"),
        up=(0, 0, 1),
        cap=atlas.uv("oak", 0.2, 0.2, 0.8, 0.8),
        wobble=0.05,
        seed=13,
    )
    return placed(b, turn("y", -38), (0.14, 0.13, -0.36))


def leading(build: Callable[[Atlas], MeshBuilder]) -> Callable[[Atlas], MeshBuilder]:
    """The tool turned a quarter about its haft, its blade from +X to -Y: the way a hafted tool must sit
    in the right hand at rest and in vanilla's melee swings (`tools/build_actors.py`).

    In the prop frame of `weapon_R`, 0 A.D.'s idle and walk animations of men and women hang the haft
    from the hand with -Y (the game's -Z) pointing to the ground, and their one-handed axe swings
    (`biped/infantry/axe/attack_melee_*`) move the head toward -Y at the blow: 0 A.D.'s own weapon axes
    have their blade there. +X (the convention of 0 A.D.'s tool axe, `art/meshes/props/tool_axe.dae`)
    leads only in the felling swing in the left hand and the mining swing (`biped/gatherer/gather_wood`,
    `gather_mine`). So the shoe-last adze, its blade across the haft as a hoe's, hangs its blade down at
    rest and strikes edge first only when turned."""

    def built(atlas: Atlas) -> MeshBuilder:
        return placed(build(atlas), turn("z", -90), (0, 0, 0))

    return built


def quiver_adze(atlas: Atlas) -> MeshBuilder:
    """The raid leader's quiver with his adze slung across it, head above the left shoulder."""
    b = quiver_back(atlas)
    b.extend(placed(adze(atlas), turn("y", 32) @ turn("z", 90), (-0.12, 0.15, -0.3)))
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


def beads(
    b: MeshBuilder,
    atlas: Atlas,
    path: np.ndarray,
    size: float,
    seed: int,
    every: int = 3,
    regions: tuple[str, str] = ("shell_red", "shell"),
    step: int = 2,
) -> None:
    """A closed string of small barrel beads on a thin cord, white Spondylus with a red bead every `every`
    (or the two `regions` given: copper and teeth...), a bead every `step` points of the path."""
    n = len(path)
    b.tube(list(path), [size * 0.3] * n, 4, atlas.uv("cord"), closed=True, seed=seed)
    for k in range(0, n, step):
        along = path[(k + 1) % n] - path[k - 1]
        region = regions[0] if (k // step) % every == 0 else regions[1]
        lump(b, atlas, region, path[k], (size * 1.8, size * 2, size * 2), seed=seed + k, axis=along, sides=5)


def pendant(b: MeshBuilder, atlas: Atlas, at: np.ndarray, width: float, height: float, seed: int) -> None:
    """A flat oval of Spondylus hanging below a point (frame: Y out of the chest), its rim the shell's red."""
    drops = (0.0, 0.25, 0.6, 0.9, 1.0)
    widths = (0.35, 0.85, 1.0, 0.8, 0.3)
    path = [at + np.array((0, -0.006 - 0.004 * t, -0.006 - height * t)) for t in drops]
    b.tube(
        path,
        [(width / 2 * w, 0.0035 + 0.004 * w) for w in widths],
        10,
        atlas.uv("shell"),
        up=(0, 1, 0),
        cap=atlas.uv("shell", 0.3, 0.3, 0.7, 0.7),
        seed=seed,
    )
    rim = [
        at
        + np.array((0, -0.01, -0.006 - height * 0.6))
        + np.array((width / 2 * math.cos(a), 0, height * 0.55 * math.sin(a)))
        for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)
    ]
    b.tube(rim, [0.0035] * 14, 5, atlas.uv("shell_red"), closed=True, seed=seed + 1)


def necklace(
    mesh: str,
    front_drop: float,
    pendant_size: tuple[float, float] | None = (0.035, 0.045),
    regions: tuple[str, str] = ("shell_red", "shell"),
    size: float = 0.0075,
    every: int = 3,
) -> Callable[[Atlas], MeshBuilder]:
    """Beads hanging low on the chest in a U (not a collar round the neck), one Spondylus pendant (None:
    none); `regions` and `size` make strings of teeth or of copper beads."""

    def build(atlas: Atlas) -> MeshBuilder:
        model = body(mesh)
        neck = model.bone_translations[16]  # the head bone, top of the neck
        centre = np.array([0.0, neck[1] - 0.14, 0.03])

        def height(a: float) -> float:
            return -front_drop * ((1 + math.cos(a)) / 2) ** 1.4

        loop = surface_ring(model, centre, (0, 1, 0), height, 48, 0.035, 0.6)
        path = to_prop_frame(model, "bevor", loop)
        b = MeshBuilder()
        beads(b, atlas, path, size, seed=80, every=every, regions=regions)
        if pendant_size:
            pendant(b, atlas, path[0], *pendant_size, seed=81)
        return b

    return build


def armring(side: str, region: str = "shell") -> Callable[[Atlas], MeshBuilder]:
    """A broad Spondylus arm ring on an upper arm (Vedrovice), a band of cut shell fitted to the arm,
    drawn broad (5 cm) so that it shows from above."""
    arm, forearm = (5, 6) if side == "L" else (20, 21)

    def build(atlas: Atlas) -> MeshBuilder:
        model = body("m_tunic_short")
        shoulder, elbow = model.bone_translations[arm], model.bone_translations[forearm]
        axis = elbow - shoulder
        centre = shoulder + axis * 0.5
        loop = surface_ring(model, centre, axis, lambda _a: 0.0, 18, 0.02, 0.25)
        frame = to_prop_frame(model, f"armpad_{side}", np.vstack([loop, [centre, centre + axis]]))
        along = frame[-1] - frame[-2]
        b = MeshBuilder()
        # Sections: e1 = across the ring (radial), e2 = along the arm: a thin, broad band.
        b.tube(list(frame[:-2]), [(0.008, 0.025)] * 18, 8, atlas.uv(region), up=tuple(along), closed=True, seed=82)
        return b

    return build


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


class _Surface:
    """Positions and faces, enough for `section` and `surface_ring`."""

    def __init__(self, positions: np.ndarray, faces: np.ndarray) -> None:
        self.positions, self.faces = positions, faces


def head_loop(gap: float = 0.012):
    """A loop round the brow of the vanilla head (head_beard_longhair, the largest hair) in the `helmet`
    point's frame, metres, and the head's up direction in that frame."""
    model = body("m_tunic_short")
    head = pf.read_pmd(pf.vanilla("art/meshes/props/new/head_beard_longhair.dae"))
    m = model.prop_matrix("head")
    pts = (m[:3, :3] @ head.positions.T).T + m[:3, 3]
    surface = _Surface(pts, head.faces)
    top, chin = pts[:, 1].max(), pts[:, 1].min()
    centre = np.array([pts[:, 0].mean(), top - (top - chin) * 0.3, pts[:, 2].mean()])
    loop = surface_ring(surface, centre, (0, 1, 0), lambda a: 0.02 * math.cos(a), 24, gap, 0.6)
    path = to_prop_frame(model, "helmet", loop)
    up = to_prop_frame(model, "helmet", np.array([centre + np.array((0.0, 1.0, 0.0)), centre]))
    return path, (up[0] - up[1]) / np.linalg.norm(up[0] - up[1])


def fur_cap(atlas: Atlas) -> MeshBuilder:
    """The elite rank's cap (a hypothesis, as all dress): a dome of dark fur over the hair with a thick
    roll of pale fleece round the brow, at `helmet`. Seen from the game's camera it changes the head's
    colour and size, which a mantle seen from the front does not."""
    path, up = head_loop(0.03)
    centre = path.mean(axis=0)
    n = len(path)

    def ring(s: float, scale: float, rise: float) -> np.ndarray:
        k = s * n
        i, f = int(k) % n, k - int(k)
        p = path[i] * (1 - f) + path[(i + 1) % n] * f
        return centre + (p - centre) * scale + up * rise

    def dome(s: float, t: float):
        return tuple(ring(s, 1.05 * math.cos(t * math.pi / 2) ** 0.7, 0.02 + 0.15 * math.sin(t * math.pi / 2)))

    b = MeshBuilder()
    b.grid(dome, 12, 4, atlas.uv("fur"), smooth="cap", flip=True)
    roll = [tuple(ring(s, 1.12, 0.015)) for s in np.linspace(0, 1, 24, endpoint=False)]
    b.tube(roll, [0.032] * len(roll), 6, atlas.uv("fleece"), closed=True, seed=99)
    return b


def cord_band(atlas: Atlas) -> MeshBuilder:
    """A plain band of dark hide round the brow (a hypothesis, as all hair and dress), at `helmet`."""
    path, _up = head_loop()
    b = MeshBuilder()
    b.tube(list(path), [(0.01, 0.004)] * len(path), 6, atlas.uv("leather"), closed=True, seed=96)
    return b


def hair_ring(region: str) -> Callable[[Atlas], MeshBuilder]:
    """A spiral hair ring of one and a half coils at the left temple (Yamnaya: copper or silver, the bone
    ring of Peschany IV), at `helmet`, drawn about 4 cm across so that it catches the light."""

    def build(atlas: Atlas) -> MeshBuilder:
        path, up = head_loop(0.02)
        n = len(path)
        temple = path[n // 4]
        out = temple - path.mean(axis=0)
        out /= np.linalg.norm(out)
        side = np.cross(up, out)
        coil = [
            temple - up * 0.03 + up * 0.02 * math.cos(a) + side * 0.02 * math.sin(a) + out * (0.002 * a)
            for a in np.linspace(0, 3 * math.pi, 22)
        ]
        b = MeshBuilder()
        b.tube(coil, [0.0045] * len(coil), 5, atlas.uv(region), seed=97)
        return b

    return build


def pouch(atlas: Atlas) -> MeshBuilder:
    """A hide pouch hanging from the belt at the right hip (`sheath_R`)."""
    model = body("m_tunic_short")
    level = np.array([0.0, 2.2, 0.0])
    pts = section(model, level, (0, 1, 0))
    # The right hip (-x, by the sheath_R point). At this height the hanging hands cross the plane too
    # (|x| 0.73 to 0.96): taking the outermost point put the pouch at the left hand, where it floated.
    torso = pts[np.abs(pts[:, 0]) < 0.6]
    hip = torso[np.argmin(torso[:, 0])] + np.array([-0.06, 0.0, -0.04])
    path = np.array([hip + np.array([0.0, dy, 0.0]) for dy in (0.06, 0.02, -0.12, -0.24, -0.29)])
    frame = to_prop_frame(model, "sheath_R", path)
    b = MeshBuilder()
    b.tube(
        list(frame),
        [(0.035, 0.02), (0.06, 0.035), (0.07, 0.04), (0.06, 0.035), (0.025, 0.015)],
        8,
        atlas.uv("hide"),
        up=tuple(frame[1] - frame[0]),
        cap=atlas.uv("hide", 0.3, 0.3, 0.7, 0.7),
        wobble=0.06,
        seed=98,
    )
    return b


def headband(atlas: Atlas) -> MeshBuilder:
    """The raid leader's headband (hypothesis): a strip of ochre-red hide round the brow, two boar tusks
    at the temples and two feathers standing at the back. At the `helmet` point, fitted to his head."""
    path, up = head_loop()
    b = MeshBuilder()
    b.tube(list(path), [(0.012, 0.004)] * 24, 6, atlas.uv("ochre_hide"), closed=True, seed=90)
    n = len(path)
    centre_p = path.mean(axis=0)
    for k in (n // 6, n - n // 6):  # tusks hanging at the temples, their points curving forward
        base = path[k]
        out = (base - centre_p) / np.linalg.norm(base - centre_p)
        front = path[0] - centre_p
        front = front / np.linalg.norm(front)
        tusk_path = [
            base + out * 0.006,
            base + out * 0.014 - up * 0.025,
            base + out * 0.016 - up * 0.05 + front * 0.012,
            base + out * 0.012 - up * 0.065 + front * 0.03,
        ]
        b.tube(
            tusk_path,
            [0.007, 0.0065, 0.0045, 0.0012],
            6,
            atlas.uv("tusk"),
            cap=atlas.uv("tusk", 0.3, 0.3, 0.7, 0.7),
            seed=91 + k,
        )
    for k, lean in ((n // 2 - 1, -0.3), (n // 2 + 1, 0.3)):  # feathers at the back
        base = path[k]
        out = (base - centre_p) / np.linalg.norm(base - centre_p)
        side = np.cross(up, out)
        tip = base + up * 0.05 + out * 0.17 + side * lean * 0.1  # lying back, not standing like horns
        mid = (base + tip) / 2
        for sign in (-1, 1):
            off = side * 0.018 * sign
            b.quad(base, tip, tip + off * 0.3, mid + off, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
            b.quad(base, mid + off, tip + off * 0.3, tip, uv=atlas.uv("feather", 0.2, 0, 0.8, 1))
        b.tube([base, tip], [0.003, 0.0015], 4, atlas.uv("antler"), seed=95 + k)
    return b


def copper_club(atlas: Atlas) -> MeshBuilder:
    """The copper club of Kutuluk I, kurgan 4 (docs/research/yamnaya.md, section 7): a solid bar of copper
    48.7 cm long, over 1 cm thick, diamond in section, laid on the dead man's left arm. Drawn half as large again
    (0.7 m) so that the copper shows at the game's distance; a cord grip at the origin, the bar swelling a little
    to its striking end."""
    b = MeshBuilder()
    path = [(0, 0, -0.09), (0, 0, 0.0), (0, 0, 0.2), (0, 0, 0.45), (0, 0, 0.58), (0, 0, 0.64)]
    b.tube(
        path,
        [(0.016, 0.012), (0.017, 0.013), (0.022, 0.016), (0.03, 0.021), (0.034, 0.024), (0.012, 0.009)],
        4,
        atlas.uv("copper"),
        up=(0, 1, 0),
        cap=atlas.uv("copper", 0.3, 0.3, 0.7, 0.7),
    )
    lashing(b, atlas, (0, 0, -0.04), "z", 0.02, 4, 0.016, thickness=0.005)
    return b


def smith_hammer(atlas: Atlas) -> MeshBuilder:
    """A smith's heavy stone hammer (Lebedi I, research section 6): an egg-shaped cobble, grooved and lashed
    across a short haft, drawn very large (a head of 37 cm) so that it reads as the hero's sign at the game's
    distance."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.1), (0, 0, 0.16), (0, 0, 0.44)], [0.024, 0.025, 0.027], seed=14, region="oak")
    lump(b, atlas, "cobble", (0.04, 0.0, 0.47), (0.37, 0.21, 0.19), seed=15, axis=(1, 0, 0), sides=9)
    lashing(b, atlas, (0.0, 0.0, 0.47), "z", 0.105, 2, 0.055, thickness=0.008)
    return b


def mould_belt(atlas: Atlas) -> MeshBuilder:
    """At the smith's left hip (sheath_L): the two halves of a stone mould for a sleeved axe, tied together
    with cord (Pershin, research section 6), hanging from the belt."""
    b = MeshBuilder()
    for k, dy in enumerate((-0.022, 0.022)):
        b.box((0.03, -0.06 + dy - 0.02, -0.27), (0.13, -0.06 + dy + 0.02, -0.06), atlas.uv("serpentine_pale"))
        del k
    for z in (-0.12, -0.21):
        ring = [
            (0.08 + 0.058 * math.cos(a), -0.06 + 0.05 * math.sin(a), z)
            for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)
        ]
        b.tube(ring, [0.004] * 10, 4, atlas.uv("cord"), closed=True)
    b.tube([(0.08, -0.06, -0.06), (0.06, -0.04, 0.02)], [0.004, 0.004], 4, atlas.uv("cord"))
    return b


def gold_rings(atlas: Atlas) -> MeshBuilder:
    """Two gold rings at the temples, wound one and a half times (the Chief of Utyevka: two gold rings with
    granulated decoration, research section 4), drawn about 6 cm across."""
    path, up = head_loop(0.02)
    n = len(path)
    centre = path.mean(axis=0)
    b = MeshBuilder()
    for k, at in enumerate((n // 4, 3 * n // 4)):
        temple = path[at]
        out = temple - centre
        out /= np.linalg.norm(out)
        side = np.cross(up, out)
        coil = [
            temple - up * 0.045 + up * 0.03 * math.cos(a) + side * 0.03 * math.sin(a) + out * (0.003 * a)
            for a in np.linspace(0, 3 * math.pi, 24)
        ]
        b.tube(coil, [0.006] * len(coil), 6, atlas.uv("gold"), seed=99 + k)
    return b


def copper_club_hero(atlas: Atlas) -> MeshBuilder:
    """The hero's copper club, drawn larger than the Mace-bearers' (0.95 m, a thick bar swelling to its
    striking end), so that the copper shows on one man at the game's distance."""
    b = MeshBuilder()
    path = [(0, 0, -0.1), (0, 0, 0.0), (0, 0, 0.3), (0, 0, 0.66), (0, 0, 0.86), (0, 0, 0.95)]
    b.tube(
        path,
        [(0.024, 0.018), (0.026, 0.02), (0.034, 0.025), (0.048, 0.034), (0.054, 0.038), (0.018, 0.013)],
        4,
        atlas.uv("copper"),
        up=(0, 1, 0),
        cap=atlas.uv("copper", 0.3, 0.3, 0.7, 0.7),
    )
    lashing(b, atlas, (0, 0, -0.04), "z", 0.03, 4, 0.02, thickness=0.006)
    return b


def porphyrite_mace(atlas: Atlas) -> MeshBuilder:
    """A mace head of dark green porphyrite from the Caucasus (research section 7, Kalmykia): pear-shaped,
    drilled, on a stout haft that shows above it; drawn large so that the dark head reads against the sky."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.08), (0, 0, 0.25), (0, 0, 0.55), (0, 0, 0.72)], [0.022, 0.023, 0.024, 0.02], seed=89)
    head = [(0, 0, 0.47), (0, 0, 0.51), (0, 0, 0.57), (0, 0, 0.64), (0, 0, 0.69)]
    b.tube(
        head,
        [0.045, 0.088, 0.105, 0.088, 0.036],
        12,
        atlas.uv("amphibolite"),
        up=(0, 1, 0),
        cap=atlas.uv("amphibolite", 0.2, 0.2, 0.8, 0.8),
        wobble=0.05,
        seed=90,
    )
    lashing(b, atlas, (0, 0, 0.43), "z", 0.027, 3, 0.012, thickness=0.005)
    return b


def torch(atlas: Atlas) -> MeshBuilder:
    """A torch: a stick with rolled birch bark bound round its head, burning (prop point `flame`). Held
    upright as the walking staff, 1.1 m, the head well above the hand."""
    b = MeshBuilder()
    haft(b, atlas, [(0, 0, -0.5), (0, 0, 0.0), (0, 0, 0.45)], [0.018, 0.019, 0.02], seed=91)
    b.tube(
        [(0, 0, 0.4), (0, 0, 0.46), (0, 0, 0.56), (0, 0, 0.62)],
        [0.035, 0.05, 0.052, 0.04],
        8,
        atlas.uv("bark"),
        up=(0, 1, 0),
        cap=atlas.uv("leather", 0.1, 0.1, 0.3, 0.3),
        wobble=0.12,
        seed=92,
    )
    lashing(b, atlas, (0, 0, 0.47), "z", 0.052, 2, 0.06, thickness=0.006)
    b.prop_point("flame", (0.0, 0.0, 0.64))
    return b


def figurine(atlas: Atlas) -> MeshBuilder:
    """A Trypillia clay figurine of a woman (female figurines outnumber the others, research dossier section 4):
    legs joined in a tapering column, broad hips, a slim body, a disc-like head, painted with lines; 15 cm
    drawn twice as large, held up in the hand."""
    b = MeshBuilder()
    body = [(0, 0, -0.02), (0, 0, 0.03), (0, 0, 0.1), (0, 0, 0.15), (0, 0, 0.21), (0, 0, 0.25), (0, 0, 0.27)]
    b.tube(
        body,
        [(0.014, 0.012), (0.03, 0.022), (0.05, 0.034), (0.034, 0.024), (0.032, 0.02), (0.016, 0.014), (0.016, 0.014)],
        10,
        atlas.uv("painted", 0.1, 0.0, 0.9, 1.0),
        up=(0, 1, 0),
        cap=atlas.uv("painted", 0.4, 0.4, 0.6, 0.6),
        seed=93,
    )
    b.tube(  # the head, a flattened disc
        [(0, 0, 0.265), (0, 0, 0.29), (0, 0, 0.325), (0, 0, 0.34)],
        [(0.012, 0.01), (0.03, 0.016), (0.026, 0.014), (0.006, 0.005)],
        10,
        atlas.uv("shell"),
        up=(0, 1, 0),
        cap=atlas.uv("shell", 0.4, 0.4, 0.6, 0.6),
        seed=94,
    )
    for sy in (-1, 1):  # stumps of arms
        b.tube([(0, 0.0, 0.215), (0, sy * 0.05, 0.2)], [0.012, 0.009], 6, atlas.uv("shell"), seed=95 + sy)
    return b


def painted_vessel(atlas: Atlas) -> MeshBuilder:
    """A small painted pot hung on a cord at the hip (sheath_L, the frame of `mould_belt`): the Healer's
    remedies, a hypothesis (docs/civs/cucuteni-trypillia.md, section 14). 20 cm drawn half as large again."""
    b = MeshBuilder()
    cx, cy = 0.09, -0.07
    profile = [(-0.33, 0.03), (-0.3, 0.07), (-0.25, 0.1), (-0.2, 0.095), (-0.16, 0.06), (-0.13, 0.045), (-0.11, 0.05)]
    b.tube(
        [(cx, cy, z) for z, _ in profile],
        [r for _, r in profile],
        12,
        atlas.uv("painted"),
        up=(1, 0, 0),
        cap=atlas.uv("painted", 0.4, 0.05, 0.6, 0.15),
        seed=96,
    )
    for sx in (-1, 1):  # the cord from the belt to the neck
        b.tube(
            [(cx + sx * 0.045, cy, -0.12), (cx + sx * 0.02, cy, -0.02), (cx, cy, 0.02)],
            [0.004] * 3,
            4,
            atlas.uv("cord"),
        )
    return b


MODEL = PropSet(
    name="lbk_tools",
    atlas_size=512,
    regions=REGIONS,
    paint=paint,
    props={
        # Held at rest and swung in a fight (blade leading, `leading`); the `_fell` ones in the felling swing.
        "adze": leading(adze_standard),
        "adze_heavy": leading(adze_heavy),
        "adze_flat": leading(adze_flat),
        "adze_fell": adze_standard,
        "adze_heavy_fell": adze_heavy,
        "adze_flat_fell": adze_flat,
        "hoe": hoe,
        "sickle": sickle,
        "knife": knife,
        # The Flint miner's pick at rest; `pick_mine` in the mining swing.
        "pick": leading(pick),
        "pick_mine": pick,
        "hammerstone": hammerstone,
        # The builder's beetle strikes with a face of its head, which the swing moves toward -Y.
        "maul": leading(maul),
        "disc_mace": disc_mace,
        "club": club,
        "spear": spear,
        "crook": crook,
        "dagger": dagger,
        "stone_mace": stone_mace,
        "flint_bag": flint_bag,
        "staff": staff,
        "paddle": paddle,
        "paddle_row": paddle_row,
        "leister": leister,
        "quiver_back": quiver_back,
        "pack": pack,
        "shuttle_flint": shuttle_flint,
        "shuttle_stone": shuttle_stone,
        "tools_belt": tools_belt,
        "maul_back": maul_back,
        "quiver_adze": quiver_adze,
        "necklace_m": necklace("m_tunic_short", 0.36),
        "necklace_f": necklace("f_dress", 0.36),
        "pectoral": necklace("m_tunic_short", 0.42, (0.11, 0.1)),
        "armring": armring("L"),
        "armring_R": armring("R"),
        "headband": headband,
        "buckle": buckle,
        # Worn by some people of a unit and not by others (tools/build_actors.py, options).
        "cord_band": cord_band,
        "fur_cap": fur_cap,
        "pouch": pouch,
        "tooth_necklace": necklace("m_tunic_short", 0.3, None, ("tusk", "tusk"), 0.011),
        "tooth_necklace_f": necklace("f_dress", 0.3, None, ("tusk", "tusk"), 0.011),
        "copper_necklace": necklace("m_tunic_short", 0.34, None, ("copper", "shell"), 0.009, 2),
        "copper_necklace_f": necklace("f_dress", 0.34, None, ("copper", "shell"), 0.009, 2),
        "copper_armring": armring("L", "copper"),
        "copper_armring_R": armring("R", "copper"),
        "hair_ring": hair_ring("copper"),
        "hair_ring_bone": hair_ring("antler"),
        "copper_club": copper_club,
        "smith_hammer": leading(smith_hammer),
        "mould_belt": mould_belt,
        "gold_rings": gold_rings,
        "copper_club_hero": copper_club_hero,
        "porphyrite_mace": porphyrite_mace,
        "torch": torch,
        "figurine": figurine,
        "painted_vessel": painted_vessel,
    },
    scale=UNITS_PER_METRE,
)

if __name__ == "__main__":
    main(MODEL)
