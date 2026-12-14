#!/usr/bin/env python3
"""Model the ox-drawn vehicles: the Yamnaya wagons and the Cucuteni-Trypillia ox sledge.

    tools/build_vehicles.py

Writes into mod/art (the output is committed; a rebuild leaves `git status` clean):

| file | what |
|---|---|
| meshes/skeletal/neolithic/yamn_{ox,tilt,trade,shelter}_wagon.pmd | the four wagons, skinned to an 8-bone skeleton |
| animation/neolithic/wagon/yamn_wagon_{walk,idle,death}.psa | the wheels turning, the wagon at rest, breaking down |
| meshes/structural/neolithic/tryp_{ox,work}_sledge.pmd | the two sledges (static) |
| textures/skins/structural/neolithic/vehicles{,_norm}.png | the shared texture |
| actors/units/neolithic/{yamn/*_wagon,tryp/*_sledge}.xml | actors |

The Yamnaya wagon follows docs/civs/yamnaya.md, section 14 (research dossier,
section 6): four solid wheels of three planks doweled together (no spokes),
a bed 1 m wide and 2.4 m long, a fixed axle under each end, a driver's box
seat on vertical struts, a pole to a yoke over a pair of oxen. The Tilt wagon
adds a tilt of painted reed mats on bent hoops (red, white and black stripes,
one band in the owner's colour); the Trade wagon carries bundled hides; the
Shelter wagon (a hypothesis) is screened on both sides by whole hides tied
by their legs to tall stakes and wattle hurdles under hides, a painted mat
across each end, so that archers inside are covered. Sizes
are real sizes times 2.3, the scale of the units (wheels 80 cm across, gauge
1.6 m). The oxen are the mod's cattle (fauna/neolithic/cow.xml) at two prop
points, so they walk, idle and fall with the wagon.

The wagons are written straight to the engine's binary formats
(tools/pyrogenesis_files.py), because the Blender pipeline exports static
meshes only. Their skeleton and animations are those of 0 A.D.'s Germanic
wagon (meshes/structural/germans/wagon.dae, animation/mechanical/wagon_*.dae):
the bone rotations are kept and the bones moved to the new wheel and pole
positions, so the wheels turn about their own hubs.

The Trypillia ox sledge follows docs/civs/cucuteni-trypillia.md (Ox Sledge,
sledge models with ox heads): two runners curved up at the front, a slatted
deck carrying painted pots and sacks, the same pole, yoke and oxen. A sledge
has no moving part: its mesh is static and only the oxen are animated. The
Work sledge is the same sledge loaded with split logs and blocks of stone.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools/blender"))
sys.path.insert(0, str(REPO / "tools"))

import pyrogenesis_files as pf  # noqa: E402
from neolithic_art import engine_mesh, materials  # noqa: E402
from neolithic_art.geometry import MeshBuilder  # noqa: E402
from neolithic_art.texture import Atlas, Painted, fbm, hex_rgb, mix, smoothstep  # noqa: E402


ART = REPO / "mod/art"
TEXTURE = "vehicles"
TEXTURE_DIR = "textures/skins/structural/neolithic"
OX = "fauna/neolithic/cow.xml"

# Authoring frame: Blender's (x right, y forward-back, z up), the front of a vehicle towards -y.
# The engine's model frame is (x, z, y) of it (see neolithic_art/collada.py).

# --------------------------------------------------------------------------- texture

REGIONS = {
    "wheel": (6, 6, 244, 244),
    "mat": (262, 6, 244, 180),
    "dark": (262, 198, 116, 52),
    "end_grain": (390, 198, 116, 52),
    "oak": (6, 262, 116, 244),
    "boards": (134, 262, 244, 116),
    "hide": (134, 390, 116, 116),
    "cord": (262, 390, 40, 116),
    "sack": (314, 390, 64, 116),
    "yamn_pot": (390, 262, 116, 100),
    "tryp_pot": (390, 374, 116, 100),
    "stone": (390, 486, 116, 20),
}

RED = hex_rgb("#9A3A22")
WHITE = hex_rgb("#E6DDC6")
BLACK = hex_rgb("#2A221C")


def paint_wheel(h: int, w: int) -> Painted:
    """A wheel face: three oak planks side by side (the middle one widest), their joints, the dowel
    ends showing at the edges, the rim worn dark by the ground."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx / (w - 1) * 2 - 1, yy / (h - 1) * 2 - 1
    r = np.hypot(u, v)
    joints = (-0.36, 0.36)
    plank = np.digitize(u, joints)
    rng = np.random.RandomState(401)
    tone = rng.uniform(-0.12, 0.12, 3)[plank]
    grain = fbm((h, w), beta=1.3, seed=402, stretch=(18.0, 1.0))
    rings = 0.5 + 0.5 * np.sin((u * 9 + grain * 6) * np.pi)
    rgb = mix(materials.OAK_MID, materials.OAK_LIGHT, np.clip(0.4 + tone + grain * 0.5 + rings * 0.12, 0, 1))
    joint = sum(smoothstep(0.025, 0.0, np.abs(u - j)) for j in joints)
    rgb *= (1 - 0.65 * np.clip(joint, 0, 1))[..., None]
    # Dowel ends: two through each joint, above and below the hub.
    dowels = np.zeros((h, w))
    for j in joints:
        for dv in (-0.55, 0.55):
            dowels = np.maximum(dowels, smoothstep(0.07, 0.04, np.hypot(u - j, v - dv)))
    rgb = mix(rgb, materials.OAK_DARK, dowels * 0.85)
    rim = smoothstep(0.82, 0.98, r)
    rgb = mix(rgb, materials.OAK_DARK * 0.8, rim * 0.6)
    height = grain * 1.4 + rings * 0.5 - joint * 4.0 - dowels * 2.0 - rim * 1.0
    return Painted(np.clip(rgb, 0, 1), height)


def paint_end_grain(h: int, w: int) -> Painted:
    """Cut oak seen end on (wheel rims, beam ends): tight growth rings, dark."""
    yy = np.mgrid[0:h, 0:w][0].astype(float)
    n = fbm((h, w), beta=1.6, seed=411)
    rings = 0.5 + 0.5 * np.sin((yy / h * 14 + n * 3) * np.pi)
    rgb = mix(materials.OAK_DARK, materials.OAK_MID, np.clip(0.3 + rings * 0.4 + n * 0.3, 0, 1))
    return Painted(np.clip(rgb, 0, 1), rings * 0.8)


def paint_mat(h: int, w: int) -> Painted:
    """A reed mat painted in bands of red, white and black with running curves (the Yamnaya grave
    mats); one band takes the owner's colour so that wagons show whose they are."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # The plait: two sets of diagonal reeds over and under.
    a = np.sin((xx + yy) * 0.55)
    b = np.sin((xx - yy) * 0.55)
    weave = np.where(np.sin(xx * 0.275) * np.sin(yy * 0.275) > 0, a, b) * 0.5 + 0.5
    reed = mix(hex_rgb("#A88F5E"), hex_rgb("#D9C690"), np.clip(weave * 0.7 + fbm((h, w), 1.5, 421) * 0.4, 0, 1))
    t = yy / h  # the bands run along u (round the tilt), stacked along v (along the wagon... see build)
    band = np.zeros((h, w), dtype=int)
    edges = [0.0, 0.14, 0.2, 0.34, 0.4, 0.6, 0.66, 0.8, 0.86, 1.01]
    colours = [None, BLACK, WHITE, RED, None, RED, WHITE, BLACK, None]
    for k in range(len(edges) - 1):
        band[(t >= edges[k]) & (t < edges[k + 1])] = k
    rgb = reed.copy()
    paint = np.zeros((h, w))
    for k, colour in enumerate(colours):
        if colour is None:
            continue
        sel = band == k
        rgb[sel] = mix(reed[sel], colour, 0.85)
        paint[sel] = 1
    # A running wave of white over the middle red band... and a red wave over the plain reed.
    wave = 0.5 + 0.12 * np.sin(xx / w * 2 * np.pi * 3)
    on_wave = smoothstep(0.02, 0.0, np.abs(t - wave)) * (band == 4)
    rgb = mix(rgb, RED, on_wave * 0.9)
    # The owner's colour: the plain reed band in the middle (alpha mask).
    player = np.where(band == 4, 0.75, 0.0) * (1 - on_wave)
    rgb = mix(rgb, WHITE, (band == 4) * 0.35)
    rgb *= (0.85 + 0.3 * weave)[..., None]
    return Painted(np.clip(rgb, 0, 1), weave * 1.5 - paint * 0.2, player=player)


def paint_pot(h: int, w: int, yamnaya: bool) -> Painted:
    """Pottery seen round the pot (u) from foot to rim (v, rim at the top of the region).
    Yamnaya: grey-brown shell-tempered ware with cord impressions under the rim. Trypillia: orange
    ware painted with white bands and dark running spirals."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = 1 - yy / (h - 1)  # 0 at the foot, 1 at the rim
    n = fbm((h, w), beta=2.2, seed=431 if yamnaya else 441)
    if yamnaya:
        rgb = mix(hex_rgb("#4E4136"), hex_rgb("#8A7660"), np.clip(n * 1.2, 0, 1))
        cords = (t > 0.72) * (0.5 + 0.5 * np.sin((xx / w * 40 + yy / h * 18) * np.pi))
        rgb *= (1 - 0.35 * cords)[..., None]
        return Painted(np.clip(rgb, 0, 1), n + cords * 1.5)
    rgb = mix(hex_rgb("#B8622F"), hex_rgb("#D98B4E"), np.clip(n * 1.1, 0, 1))
    white = (np.abs(t - 0.62) < 0.16) | (np.abs(t - 0.25) < 0.05)
    rgb[white] = mix(rgb[white], hex_rgb("#EADBC0"), 0.85)
    phase = xx / w * 2 * np.pi * 4
    spiral = smoothstep(0.035, 0.0, np.abs(t - (0.62 + 0.11 * np.sin(phase)))) * (np.abs(t - 0.62) < 0.16)
    rgb = mix(rgb, hex_rgb("#2B1D16"), np.clip(spiral, 0, 1) * 0.95)
    return Painted(np.clip(rgb, 0, 1), n * 0.6)


def paint_stone(h: int, w: int) -> Painted:
    """Quarried sandstone blocks: warm brown and ochre, stained with iron, pitted (a grey stone reads pale
    blue under the game's sky light)."""
    n = fbm((h, w), beta=2.4, seed=455)
    pits = smoothstep(0.72, 0.88, fbm((h, w), beta=0.8, seed=456))
    stain = smoothstep(0.55, 0.8, fbm((h, w), beta=1.6, seed=457))
    rgb = mix(hex_rgb("#5E4A36"), hex_rgb("#957A58"), np.clip(n * 1.2, 0, 1))
    rgb = mix(rgb, hex_rgb("#8A5A34"), stain * 0.6)
    rgb *= (1 - 0.35 * pits)[..., None]
    return Painted(np.clip(rgb, 0, 1), n - pits)


def paint_atlas(atlas: Atlas) -> None:
    atlas.paint("wheel", paint_wheel(*atlas.size_of("wheel")), wrap_x=False)
    atlas.paint("mat", paint_mat(*atlas.size_of("mat")))
    atlas.paint("dark", materials.dark(*atlas.size_of("dark")))
    atlas.paint("end_grain", paint_end_grain(*atlas.size_of("end_grain")))
    atlas.paint("oak", materials.grain_wood(*atlas.size_of("oak"), seed=451, light="#9E7B50", dark="#5E4128"))
    atlas.paint("boards", materials.planks(*atlas.size_of("boards"), seed=461, boards=4))
    atlas.paint("hide", materials.tanned_hide(*atlas.size_of("hide"), seed=471))
    atlas.paint("cord", materials.cord(*atlas.size_of("cord"), seed=481))
    atlas.paint("sack", materials.sack(*atlas.size_of("sack"), seed=491))
    atlas.paint("yamn_pot", paint_pot(*atlas.size_of("yamn_pot"), yamnaya=True))
    atlas.paint("tryp_pot", paint_pot(*atlas.size_of("tryp_pot"), yamnaya=False))
    atlas.paint("stone", paint_stone(*atlas.size_of("stone")))


# --------------------------------------------------------------------------- shapes


def wheel(b: MeshBuilder, atlas: Atlas, centre, radius: float, outer: float, sides: int = 22) -> None:
    """A solid disc wheel turning about the x axis: thicker at the nave, a round hub through it.
    `outer` is +1 or -1, the side of the wagon the wheel is on."""
    cx, cy, cz = centre
    u0, v0, u1, v1 = atlas.uv("wheel")
    rim_uv = atlas.uv("end_grain")
    oak = atlas.uv("oak")

    def face_uv(dy: float, dz: float, r: float) -> tuple[float, float]:
        return (u0 + (u1 - u0) * (0.5 + dy / (2 * r)), v0 + (v1 - v0) * (0.5 + dz / (2 * r)))

    rim_half, nave_half, nave_r = 0.1, 0.15, 0.34
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    for side in (-1, 1):
        x_rim, x_nave = cx + side * rim_half, cx + side * nave_half
        # The face: a cone from the rim to the thicker nave, then the flat round of the nave.
        for k in range(sides):
            (ca, sa), (cb, sb) = ring[k], ring[(k + 1) % sides]
            pts = [
                (x_rim, cy + radius * ca, cz + radius * sa),
                (x_rim, cy + radius * cb, cz + radius * sb),
                (x_nave, cy + nave_r * cb, cz + nave_r * sb),
                (x_nave, cy + nave_r * ca, cz + nave_r * sa),
            ]
            uvs = [face_uv(p[1] - cy, p[2] - cz, radius) for p in pts]
            b.polygon(pts, uvs, outward_from=(cx - side, cy, cz))
        nave = [(x_nave, cy + nave_r * c, cz + nave_r * s) for c, s in ring]
        b.polygon(nave, [face_uv(p[1] - cy, p[2] - cz, radius) for p in nave], outward_from=(cx - side, cy, cz))
    for k in range(sides):  # the rim (tread), end grain
        (ca, sa), (cb, sb) = ring[k], ring[(k + 1) % sides]
        b.quad(
            (cx - rim_half, cy + radius * ca, cz + radius * sa),
            (cx - rim_half, cy + radius * cb, cz + radius * sb),
            (cx + rim_half, cy + radius * cb, cz + radius * sb),
            (cx + rim_half, cy + radius * ca, cz + radius * sa),
            uv=(
                rim_uv[0] + (rim_uv[2] - rim_uv[0]) * k / sides,
                rim_uv[1],
                rim_uv[0] + (rim_uv[2] - rim_uv[0]) * (k + 1) / sides,
                rim_uv[3],
            ),
            outward_from=(cx, cy, cz),
        )
    # The hub: a stout round boss through the nave, a linchpin through its outer end.
    b.beam((cx - 0.3, cy, cz), (cx + 0.3, cy, cz), 0.19, 10, oak, cap=rim_uv)
    b.beam((cx + outer * 0.26, cy, cz - 0.3), (cx + outer * 0.26, cy, cz + 0.3), 0.045, 6, oak)


def plank(b: MeshBuilder, atlas: Atlas, lo, hi, region: str = "boards") -> None:
    """A box of wood: the big faces in `region`, the ends in end grain."""
    end = atlas.uv("end_grain")
    main = atlas.uv(region)
    b.box(lo, hi, {"x+": main, "x-": main, "y+": end, "y-": end, "z+": main, "z-": main})


def pot(b: MeshBuilder, atlas: Atlas, base, height: float, radius: float, region: str, egg: bool) -> None:
    """A lathe-turned pot standing at `base`: egg-shaped with a round foot (Yamnaya) or a wide shoulder
    over a narrow foot (Trypillia)."""
    bx, by, bz = base
    if egg:
        profile = [(0.0, 0.0), (0.45, 0.05), (0.85, 0.3), (1.0, 0.6), (0.85, 0.85), (0.7, 0.95), (0.75, 1.0)]
    else:
        profile = [(0.0, 0.0), (0.45, 0.0), (0.7, 0.25), (1.0, 0.55), (0.85, 0.8), (0.55, 0.92), (0.6, 1.0)]
    u0, v0, u1, v1 = atlas.uv(region)

    def surface(s: float, t: float):
        x = t * (len(profile) - 1)
        i = min(int(x), len(profile) - 2)
        f = x - i
        r = (profile[i][0] * (1 - f) + profile[i + 1][0] * f) * radius
        z = (profile[i][1] * (1 - f) + profile[i + 1][1] * f) * height
        a = 2 * math.pi * s
        return (bx + r * math.cos(a), by + r * math.sin(a), bz + z)

    b.grid(surface, 12, 6, (u0, v0, u1, v1), smooth=("pot", base))
    rim = [surface(k / 12, 1.0) for k in range(12)]
    dark = atlas.uv("dark")
    b.polygon(rim, [(dark[0], dark[1])] * 12, outward_from=(bx, by, bz))


def bundle(b: MeshBuilder, atlas: Atlas, centre, size, seed: int, region: str = "hide") -> None:
    """A soft bundle (folded hides, a sack): a lumpy squashed ball, two cords round it."""
    cx, cy, cz = centre
    sx, sy, sz = size
    rng = np.random.RandomState(seed)
    lumps = rng.uniform(-0.08, 0.08, (9, 13))
    lumps[:, 12] = lumps[:, 0]  # closed round the seam and at the poles
    lumps[0, :], lumps[8, :] = lumps[0, 0], lumps[8, 0]
    u0, v0, u1, v1 = atlas.uv(region)

    def surface(s: float, t: float):
        a, p = 2 * math.pi * s, math.pi * (t - 0.5)
        k = 1 + lumps[round(t * 8), round(s * 12)]
        # Flattened underneath: it lies on the boards.
        z = math.sin(p) * sz * k
        return (
            cx + math.cos(a) * math.cos(p) * sx * k,
            cy + math.sin(a) * math.cos(p) * sy * k,
            cz + max(z, -sz * 0.6),
        )

    b.grid(surface, 12, 8, (u0, v0, u1, v1), smooth=("bundle", seed))
    cord = atlas.uv("cord")
    for off in (-0.4, 0.4):
        path = [
            (
                cx + off * sx,
                cy + math.cos(2 * math.pi * k / 10) * sy * 1.02,
                cz + math.sin(2 * math.pi * k / 10) * sz * 1.02,
            )
            for k in range(10)
        ]
        b.tube(path, [0.035] * 10, 5, cord, closed=True, up=(1.0, 0.0, 0.0))


def rolled_mat(b: MeshBuilder, atlas: Atlas, start, end, radius: float) -> None:
    """A reed mat rolled up for the road, lying along `start`-`end`."""
    b.beam(start, end, radius, 10, atlas.uv("mat", 0.0, 0.55, 1.0, 0.75), cap=atlas.uv("mat", 0.0, 0.0, 0.2, 0.1))


def yoke_and_pole(b: MeshBuilder, atlas: Atlas, root, yoke_y: float, yoke_z: float, half: float) -> None:
    """The pole from `root` forward to the yoke, the yoke across both necks, its lashings and the bows
    that hang down round each ox's neck."""
    oak, cord = atlas.uv("oak"), atlas.uv("cord")
    b.beam(root, (0.0, yoke_y - 0.25, yoke_z - 0.05), 0.11, 8, oak, end_radius=0.08, cap=atlas.uv("end_grain"))
    b.tube(
        [
            (-half, yoke_y, yoke_z + 0.12),
            (-half * 0.5, yoke_y, yoke_z),
            (0.0, yoke_y, yoke_z + 0.05),
            (half * 0.5, yoke_y, yoke_z),
            (half, yoke_y, yoke_z + 0.12),
        ],
        [0.1, 0.12, 0.13, 0.12, 0.1],
        8,
        oak,
        up=(0.0, 1.0, 0.0),
        cap=atlas.uv("end_grain"),
    )
    for x in (-half * 0.5, half * 0.5):  # neck bows hanging from the yoke round each ox's neck
        path = [(x + 0.42 * math.cos(a), yoke_y, yoke_z - 0.85 * math.sin(a)) for a in np.linspace(0.0, math.pi, 9)]
        b.tube(path, [0.045] * len(path), 5, oak, up=(0.0, 1.0, 0.0))
    b.tube(
        [
            (0.0, yoke_y + 0.16 * math.cos(a), yoke_z + 0.16 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)
        ],
        [0.04] * 8,
        5,
        cord,
        closed=True,
        up=(1.0, 0.0, 0.0),
    )


# --------------------------------------------------------------------------- the wagons

WHEEL_R = 0.92  # 80 cm wheels at the units' scale
GAUGE_X = 1.82  # wheel centres: a gauge of 1.6 m
FRONT_AXLE, REAR_AXLE = -1.5, 2.1
BED_X, BED_Y0, BED_Y1 = 1.12, -2.5, 3.05  # 1 m by 2.4 m
FLOOR = 1.28
SIDE_TOP = 2.0
YOKE_Y, YOKE_Z = -7.55, 2.95
OX_Y, OX_X = -5.55, 0.88  # the oxen's origins (the cow mesh: nose 3.4 ahead, tail 1.8 behind)
SHIFT = 2.9  # moves the whole team so that the model's middle is at the entity's position


def wagon_body(atlas: Atlas, load: str) -> MeshBuilder:
    """Bed, axle beams, driver's seat and the load: everything that rides on the body bone."""
    b = MeshBuilder()
    # Axle beams (fixed axles) and the frame under the bed.
    for y in (FRONT_AXLE, REAR_AXLE):
        plank(b, atlas, (-GAUGE_X - 0.05, y - 0.14, WHEEL_R - 0.13), (GAUGE_X + 0.05, y + 0.14, WHEEL_R + 0.15), "oak")
        plank(b, atlas, (-BED_X + 0.1, y - 0.18, WHEEL_R + 0.15), (BED_X - 0.1, y + 0.18, FLOOR - 0.06), "oak")
    for x in (-BED_X + 0.12, BED_X - 0.12):  # longitudinal sills
        plank(b, atlas, (x - 0.1, BED_Y0, FLOOR - 0.2), (x + 0.1, BED_Y1, FLOOR - 0.06), "oak")
    # The floor braced underneath with two crossed planks.
    plank(b, atlas, (-BED_X, BED_Y0, FLOOR - 0.06), (BED_X, BED_Y1, FLOOR + 0.06))
    for sx in (-1, 1):
        b.beam(
            (-0.9 * sx, BED_Y0 + 0.3, FLOOR - 0.12), (0.9 * sx, BED_Y1 - 0.3, FLOOR - 0.12), 0.06, 5, atlas.uv("oak")
        )
    # Side and end boards, held by corner stakes.
    plank(b, atlas, (-BED_X, BED_Y0, FLOOR), (-BED_X + 0.08, BED_Y1, SIDE_TOP))
    plank(b, atlas, (BED_X - 0.08, BED_Y0, FLOOR), (BED_X, BED_Y1, SIDE_TOP))
    plank(b, atlas, (-BED_X, BED_Y1 - 0.08, FLOOR), (BED_X, BED_Y1, SIDE_TOP - 0.15))
    plank(b, atlas, (-BED_X, BED_Y0, FLOOR), (BED_X, BED_Y0 + 0.08, SIDE_TOP - 0.25))
    for x in (-BED_X - 0.03, BED_X + 0.03):
        for y in (BED_Y0 + 0.1, (BED_Y0 + BED_Y1) / 2, BED_Y1 - 0.1):
            b.beam((x, y, FLOOR - 0.15), (x, y, SIDE_TOP + 0.18), 0.07, 6, atlas.uv("oak"), cap=atlas.uv("end_grain"))
    # The driver's box seat on a cage of vertical struts, at the front of the bed.
    seat_y0, seat_y1, seat_z = BED_Y0 + 0.1, BED_Y0 + 0.85, 2.55
    for x in (-0.75, 0.75):
        for y in (seat_y0 + 0.08, seat_y1 - 0.08):
            b.beam((x, y, FLOOR), (x, y, seat_z), 0.055, 6, atlas.uv("oak"))
        b.beam((x, seat_y0, FLOOR + 0.55), (x, seat_y1, FLOOR + 0.55), 0.04, 5, atlas.uv("oak"))
    plank(b, atlas, (-0.9, seat_y0, seat_z), (0.9, seat_y1, seat_z + 0.1))
    bundle(b, atlas, (0.0, (seat_y0 + seat_y1) / 2, seat_z + 0.16), (0.55, 0.3, 0.1), seed=501)  # a hide on the seat
    if load == "ox":
        rolled_mat(b, atlas, (-0.55, -1.3, FLOOR + 0.3), (-0.55, 2.7, FLOOR + 0.3), 0.3)
        rolled_mat(b, atlas, (0.1, -1.3, FLOOR + 0.28), (0.1, 1.2, FLOOR + 0.28), 0.27)
        bundle(b, atlas, (0.55, 1.9, FLOOR + 0.35), (0.45, 0.75, 0.4), seed=511)
        bundle(b, atlas, (0.2, 1.9, FLOOR + 0.95), (0.4, 0.5, 0.3), seed=512, region="sack")
        pot(b, atlas, (0.6, -0.9, FLOOR + 0.06), 0.85, 0.36, "yamn_pot", egg=True)
        pot(b, atlas, (0.6, 0.05, FLOOR + 0.06), 0.7, 0.3, "yamn_pot", egg=True)
    elif load == "trade":
        for k, (x, y, z, s) in enumerate(
            [
                (-0.5, -1.0, 0.4, 0.45),
                (0.5, -0.9, 0.4, 0.45),
                (-0.5, 0.3, 0.4, 0.5),
                (0.5, 0.4, 0.4, 0.45),
                (-0.45, 1.8, 0.4, 0.45),
                (0.5, 1.9, 0.4, 0.45),
                (0.0, -0.4, 1.05, 0.42),
                (0.05, 1.0, 1.1, 0.45),
                (-0.1, 2.2, 1.0, 0.38),
            ]
        ):
            bundle(
                b, atlas, (x, y, FLOOR + z), (s, s * 1.3, s * 0.75), seed=520 + k, region="hide" if k % 3 else "sack"
            )
        rolled_mat(b, atlas, (-0.2, -1.6, FLOOR + 1.6), (-0.2, 2.4, FLOOR + 1.6), 0.26)
    elif load == "tilt":
        tilt(b, atlas)
    elif load == "shelter":
        shelter(b, atlas)
    return b


def stretched_hide(
    b: MeshBuilder, atlas: Atlas, x: float, sign: int, y0: float, y1: float, z0: float, z1: float, smooth
):
    """A whole hide hung in a side bay: the outline of a skin (its sides drawn in between the four leg
    tabs, the tabs tied to the stakes with cords), bulging out and sagging so that it does not read as a
    board."""
    hide, cord = atlas.uv("hide"), atlas.uv("cord")

    def surface(s, t):
        pinch_s = 0.5 + (s - 0.5) * (1 - 0.3 * math.sin(math.pi * t))  # the flanks drawn in
        pinch_t = 0.5 + (t - 0.5) * (1 - 0.22 * math.sin(math.pi * s))  # the neck and tail edges
        y = y0 + (y1 - y0) * pinch_s
        z = z0 + (z1 - z0) * pinch_t - 0.08 * math.sin(math.pi * s) * (1 - t)  # the lower edge sags
        bulge = 0.12 * math.sin(math.pi * s) * math.sin(math.pi * t)
        return (x + sign * bulge, y, z)

    b.grid(surface, 6, 6, hide, smooth=smooth, flip=sign < 0)
    for s, t in ((0, 0), (1, 0), (0, 1), (1, 1)):  # the leg tabs tied to the stakes
        p = np.array(surface(s, t))
        stake = np.array((x, y0 - 0.07 if s == 0 else y1 + 0.07, p[2]))
        b.tube([tuple(p), tuple(stake)], [0.02, 0.02], 4, cord)


def hurdle(b: MeshBuilder, atlas: Atlas, x: float, y0: float, y1: float, z0: float, z1: float, seed: int):
    """A wattle hurdle in a side bay: upright rods and withies woven in and out of them."""
    oak, rods = atlas.uv("oak"), np.linspace(y0, y1, 5)
    for y in rods:
        b.beam((x, y, z0), (x, y, z1 + 0.06), 0.022, 4, oak)
    rng = np.random.RandomState(700 + seed)
    for k, z in enumerate(np.arange(z0 + 0.06, z1, 0.085)):
        ys = np.linspace(y0 - 0.02, y1 + 0.02, 9)
        path = [(x + 0.035 * (1 if (j + k) % 2 else -1), y, z + rng.uniform(-0.01, 0.01)) for j, y in enumerate(ys)]
        b.tube(path, [0.03] * len(path), 5, oak)


def shelter(b: MeshBuilder, atlas: Atlas) -> None:
    """The Shelter wagon (a hypothesis): tall stakes along both sides of the bed, whole hides and wattle
    hurdles under hides between them to above a man's head, a painted mat across the back and one behind
    the driver's seat, a rail along the stake tops; a rolled hide and a pot on the floor inside."""
    top = 3.75
    oak, mat = atlas.uv("oak"), atlas.uv("mat")
    ys = np.linspace(BED_Y0 + 0.95, BED_Y1 - 0.05, 5)
    for x in (-BED_X - 0.06, BED_X + 0.06):
        for y in ys:  # the stakes, lashed to the side boards
            b.beam((x, y, FLOOR - 0.1), (x * 1.04, y, top + 0.2), 0.065, 6, oak, cap=atlas.uv("end_grain"))
        b.beam((x * 1.04, ys[0], top - 0.05), (x * 1.04, ys[-1], top - 0.05), 0.05, 5, oak)  # the rail
        sign = 1 if x > 0 else -1
        for k in range(len(ys) - 1):  # hides and wattle hurdles in turn between the stakes
            y0, y1 = ys[k] + 0.07, ys[k + 1] - 0.07
            if (k + (sign > 0)) % 2:
                hurdle(b, atlas, x * 1.02, y0, y1, SIDE_TOP - 0.2, SIDE_TOP + 1.0, seed=k + 3 * (sign > 0))
                stretched_hide(b, atlas, x * 1.03, sign, y0, y1, SIDE_TOP + 0.85, top - 0.1, ("shelter", k, sign))
            else:
                stretched_hide(b, atlas, x * 1.02, sign, y0, y1, SIDE_TOP - 0.25, top - 0.1, ("shelter", k, sign))
    for y, flip in ((ys[-1] + 0.02, False), (ys[0] - 0.02, True)):  # painted mats across the back and the front

        def end(s, t, y=y):
            return ((-BED_X - 0.06) + 2 * (BED_X + 0.06) * s, y, SIDE_TOP - 0.2 + (top - 0.15 - SIDE_TOP + 0.2) * t)

        b.grid(end, 4, 2, mat, smooth=("shelter_end", y), flip=flip)
    rolled_mat(b, atlas, (-0.5, -0.8, FLOOR + 0.25), (-0.5, 1.6, FLOOR + 0.25), 0.25)
    pot(b, atlas, (0.55, 1.9, FLOOR + 0.06), 0.8, 0.34, "yamn_pot", egg=True)


def tilt(b: MeshBuilder, atlas: Atlas) -> None:
    """Hoops of bent withies over the bed and painted reed mats over them; the back hung with a mat,
    the front open behind the driver."""
    y0, y1 = BED_Y0 + 0.95, BED_Y1 + 0.08
    half, base, apex = BED_X + 0.1, SIDE_TOP - 0.1, 4.55

    def arch(s: float, y: float, grow: float = 0.0) -> tuple[float, float, float]:
        a = math.pi * s
        return (-math.cos(a) * (half + grow), y, base + math.sin(a) * (apex - base + grow))

    mat = atlas.uv("mat")
    b.grid(lambda s, t: arch(s, y0 + (y1 - y0) * t), 10, 4, (mat[0], mat[1], mat[2], mat[3]), smooth="tilt")
    # The inside of the tilt, dark (seen through the open front).
    dark = atlas.uv("dark")
    b.grid(lambda s, t: arch(s, y0 + (y1 - y0) * t, -0.04), 10, 1, dark, flip=True, smooth="tilt_in")
    for k in range(4):  # the hoops, standing out a little
        y = y0 + 0.08 + (y1 - y0 - 0.16) * k / 3
        b.tube([arch(s, y, 0.04) for s in np.linspace(0, 1, 9)], [0.06] * 9, 5, atlas.uv("oak"), up=(0.0, 1.0, 0.0))
    # The back: a mat hung across, painted the same.
    back = [arch(s, y1 + 0.02, -0.02) for s in np.linspace(0, 1, 11)]
    b.polygon(
        back,
        [
            (
                mat[0] + (mat[2] - mat[0]) * (p[0] + half) / (2 * half),
                mat[1] + (mat[3] - mat[1]) * (p[2] - base) / (apex - base),
            )
            for p in back
        ],
        outward_from=(0, y1 - 1, base + 1),
    )
    # Lashings of the mats to the side boards.
    for y in np.linspace(y0 + 0.3, y1 - 0.3, 5):
        for x in (-BED_X - 0.06, BED_X + 0.06):
            b.beam((x, y, SIDE_TOP - 0.35), (x * 1.05, y, SIDE_TOP + 0.15), 0.03, 4, atlas.uv("cord"))


def wagon_pole(atlas: Atlas) -> MeshBuilder:
    b = MeshBuilder()
    yoke_and_pole(b, atlas, (0.0, FRONT_AXLE - 0.1, WHEEL_R + 0.05), YOKE_Y, YOKE_Z, OX_X * 2.2)
    # The pole's fork onto the front axle.
    for x in (-0.45, 0.45):
        b.beam((x, FRONT_AXLE, WHEEL_R + 0.02), (0.0, FRONT_AXLE - 1.6, WHEEL_R + 0.25), 0.07, 6, atlas.uv("oak"))
    return b


# Bones of 0 A.D.'s wagon skeleton (structural/germans/wagon.dae) and what each carries here.
ROOT, POLE, WHEEL_FR, SPARE, WHEEL_RR, WHEEL_FL, BODY, WHEEL_RL = range(8)
WHEELS = {
    WHEEL_FR: (GAUGE_X + 0.0, FRONT_AXLE, 1),
    WHEEL_RR: (GAUGE_X, REAR_AXLE, 1),
    WHEEL_FL: (-GAUGE_X, FRONT_AXLE, -1),
    WHEEL_RL: (-GAUGE_X, REAR_AXLE, -1),
}


def to_game(p) -> np.ndarray:
    """Authoring frame (x, y, z up), shifted to centre the team, to the engine's model frame."""
    p = np.asarray(p, dtype=np.float64)
    return np.array([p[0], p[2], p[1] + SHIFT])


def bind_positions() -> dict[int, np.ndarray]:
    """The new place of every bone (engine frame)."""
    out = {
        ROOT: np.array([0.0, 0.0, 0.0]),
        POLE: to_game((0.0, FRONT_AXLE, WHEEL_R)),
        SPARE: to_game((0.0, (FRONT_AXLE + REAR_AXLE) / 2, WHEEL_R)),
        BODY: to_game((0.0, (FRONT_AXLE + REAR_AXLE) / 2, WHEEL_R)),
    }
    for bone, (x, y, _) in WHEELS.items():
        out[bone] = to_game((x, y, WHEEL_R))
    return out


def bake(b: MeshBuilder) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Faces of a builder as engine-frame arrays, the team centred (neolithic_art/engine_mesh.py)."""
    return engine_mesh.bake(b, (0.0, 0.0, SHIFT))


def model(parts: list[tuple[int, MeshBuilder]], bones: pf.Model | None, props: dict[str, tuple]) -> pf.Model:
    """One PMD from builders, each bound wholly to one bone (255: a static mesh)."""
    arrays = [(bone, *bake(b)) for bone, b in parts]
    positions = np.concatenate([a[1] for a in arrays])
    normals = np.concatenate([a[2] for a in arrays])
    uvs = np.concatenate([a[3] for a in arrays])[:, None, :]
    faces, offset = [], 0
    bone_ids = []
    for bone, p, _, _, t in arrays:
        faces.append(t + offset)
        offset += len(p)
        bone_ids += [bone] * len(p)
    if offset > 65535:
        raise ValueError(f"{offset} vertices exceed the 16-bit index limit")
    bones_of_vertex = np.full((offset, 4), 255, dtype=np.uint8)
    weights = np.zeros((offset, 4))
    for i, bone in enumerate(bone_ids):
        if bone != 255:
            bones_of_vertex[i, 0], weights[i, 0] = bone, 1.0
    if bones is None:
        translations, rotations = np.zeros((0, 3)), np.zeros((0, 4))
    else:
        moved = bind_positions()
        translations = np.array([moved[i] for i in range(len(bones.bone_translations))])
        rotations = bones.bone_rotations.copy()
    prop_points = [pf.PropPoint("root", 255, np.zeros(3), np.array([0.0, 0.0, 0.0, 1.0]))]
    prop_points += [
        pf.PropPoint(name, 255, to_game(at), np.array([0.0, 0.0, 0.0, 1.0])) for name, at in sorted(props.items())
    ]
    return pf.Model(
        4,
        positions,
        normals,
        uvs,
        bones_of_vertex,
        weights,
        np.concatenate(faces),
        translations,
        rotations,
        prop_points,
    )


def animations(vanilla: pf.Model) -> dict[str, pf.Animation]:
    """0 A.D.'s wagon animations with every bone moved to its new place (rotations kept)."""
    moved = bind_positions()
    out = {}
    for name in ("walk", "idle", "death"):
        anim = pf.read_psa(pf.vanilla(f"art/animation/mechanical/wagon_{name}.dae"))
        shift = np.array([moved[i] - vanilla.bone_translations[i] for i in range(anim.translations.shape[1])])
        out[name] = pf.Animation(anim.name, anim.frame_time, anim.translations + shift[None], anim.rotations)
    return out


OXEN = {"ox_left": (-OX_X, OX_Y, 0.0), "ox_right": (OX_X, OX_Y, 0.0)}

WAGON_ACTOR = """<?xml version="1.0" encoding="utf-8"?>
<!--
  {comment}
  Solid three-plank wheels, a pair of oxen on a pole (tools/build_vehicles.py).
-->
<actor version="1">
  <castshadow/>
  <group>
    <variant frequency="1" name="{name}">
      <mesh>skeletal/neolithic/{mesh}.dae</mesh>
      <props>
        <prop actor="{ox}" attachpoint="ox_left"/>
        <prop actor="{ox}" attachpoint="ox_right"/>
      </props>
      <animations>
        <animation file="neolithic/wagon/yamn_wagon_walk.dae" name="Walk" speed="18"/>
        <animation file="neolithic/wagon/yamn_wagon_walk.dae" name="Run" speed="20"/>
        <animation file="neolithic/wagon/yamn_wagon_idle.dae" name="Idle" speed="120"/>
        <animation file="neolithic/wagon/yamn_wagon_idle.dae" name="collecting_treasure" speed="120"/>
        <animation file="neolithic/wagon/yamn_wagon_idle.dae" name="promotion" speed="120"/>
        <animation file="neolithic/wagon/yamn_wagon_death.dae" name="Death" speed="100"/>{extra}
      </animations>
      <textures>
        <texture file="structural/neolithic/{texture}.png" name="baseTex"/>
        <texture file="structural/neolithic/{texture}_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>player_trans_norm_spec.xml</material>
</actor>
"""

SLEDGE_ACTOR = """<?xml version="1.0" encoding="utf-8"?>
<!--
  {comment}, a pair of oxen on a pole
  (tools/build_vehicles.py). The sledge is static; the oxen walk and idle.
-->
<actor version="1">
  <castshadow/>
  <group>
    <variant frequency="1" name="{name}">
      <mesh>structural/neolithic/{mesh}.dae</mesh>
      <props>
        <prop actor="{ox}" attachpoint="ox_left"/>
        <prop actor="{ox}" attachpoint="ox_right"/>
      </props>
      <textures>
        <texture file="structural/neolithic/{texture}.png" name="baseTex"/>
        <texture file="structural/neolithic/{texture}_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>player_trans_norm_spec.xml</material>
</actor>
"""


# --------------------------------------------------------------------------- the sledge

SLEDGE_Y0, SLEDGE_Y1, SLEDGE_X = -2.6, 3.4, 1.15


def sledge(atlas: Atlas, load: str = "pots") -> MeshBuilder:
    b = MeshBuilder()
    oak = atlas.uv("oak")
    for x in (-SLEDGE_X, SLEDGE_X):  # runners, their fronts curved up
        path = [
            (x, SLEDGE_Y1, 0.14),
            (x, SLEDGE_Y0 + 0.6, 0.14),
            (x, SLEDGE_Y0 - 0.1, 0.3),
            (x, SLEDGE_Y0 - 0.45, 0.75),
        ]
        b.tube(path, [(0.12, 0.14)] * 4, 6, oak, up=(1.0, 0.0, 0.0), cap=atlas.uv("end_grain"))
        for y in np.linspace(SLEDGE_Y0 + 0.4, SLEDGE_Y1 - 0.3, 4):  # posts up to the deck
            b.beam((x, y, 0.2), (x, y, 0.72), 0.06, 5, oak)
    for y in np.linspace(SLEDGE_Y0 + 0.4, SLEDGE_Y1 - 0.3, 4):  # cross-bars
        b.beam((-SLEDGE_X - 0.1, y, 0.62), (SLEDGE_X + 0.1, y, 0.62), 0.07, 6, oak, cap=atlas.uv("end_grain"))
    for k in range(9):  # the deck, slats laid lengthwise
        x = -SLEDGE_X + 0.13 + (2 * SLEDGE_X - 0.26) * k / 8
        plank(b, atlas, (x - 0.12, SLEDGE_Y0 + 0.2, 0.69), (x + 0.12, SLEDGE_Y1, 0.77))
    deck = 0.77
    if load == "work":
        work_load(b, atlas, deck)
    else:
        # The load: painted pots packed in straw, sacks (of salt, after Chapman's suggestion).
        for x, y, h, r in [
            (-0.5, -1.4, 1.1, 0.45),
            (0.45, -1.2, 0.95, 0.4),
            (-0.45, -0.1, 1.0, 0.42),
            (0.5, 0.05, 1.15, 0.46),
        ]:
            pot(b, atlas, (x, y, deck), h, r, "tryp_pot", egg=False)
        for k, (x, y) in enumerate([(-0.45, 1.4), (0.45, 1.5), (0.0, 2.6)]):
            bundle(b, atlas, (x, y, deck + 0.35), (0.45, 0.55, 0.38), seed=601 + k, region="sack")
        bundle(b, atlas, (0.0, 2.0, deck + 0.95), (0.4, 0.5, 0.3), seed=611, region="hide")
    # Pole and yoke: the pole fixed to the runners' front cross-bar.
    yoke_and_pole(b, atlas, (0.0, SLEDGE_Y0 + 0.4, 0.62), YOKE_Y + 0.4, YOKE_Z, OX_X * 2.2)
    for x in (-0.6, 0.6):
        b.beam((x, SLEDGE_Y0 + 0.4, 0.62), (0.0, SLEDGE_Y0 - 1.0, 1.0), 0.07, 6, oak)
    return b


def work_load(b: MeshBuilder, atlas: Atlas, deck: float) -> None:
    """The Work sledge's load: split oak logs stacked lengthwise and held by two stakes and a cord, and
    rough blocks of stone at the back."""
    oak, end = atlas.uv("oak"), atlas.uv("end_grain")
    logs = [(-0.55, 0.3), (0.0, 0.3), (0.55, 0.3), (-0.28, 0.78), (0.28, 0.78)]
    for k, (x, z) in enumerate(logs):
        r = 0.27 - 0.02 * (k % 2)
        b.beam((x, SLEDGE_Y0 + 0.3, deck + z), (x, 1.2 + 0.15 * (k % 3), deck + z), r, 8, oak, cap=end)
    for x in (-SLEDGE_X + 0.05, SLEDGE_X - 0.05):  # stakes that hold the stack
        for y in (-1.6, 0.6):
            b.beam((x, y, deck - 0.05), (x, y, deck + 1.35), 0.06, 5, oak, cap=end)
    for y in (-1.6, 0.6):
        b.tube(
            [(-SLEDGE_X + 0.05, y, deck + 1.2), (0.0, y, deck + 1.12), (SLEDGE_X - 0.05, y, deck + 1.2)],
            [0.035] * 3,
            5,
            atlas.uv("cord"),
            up=(0.0, 1.0, 0.0),
        )
    stone = atlas.uv("stone")
    rng = np.random.RandomState(621)
    for k, (x, y) in enumerate([(-0.5, 1.75), (0.45, 1.8), (-0.05, 2.65), (0.5, 2.85), (-0.55, 2.8)]):
        sx, sy, sz = rng.uniform(0.32, 0.45), rng.uniform(0.3, 0.42), rng.uniform(0.25, 0.4)
        b.box(
            (x - sx, y - sy, deck),
            (x + sx, y + sy, deck + 2 * sz),
            {f: stone for f in ("x+", "x-", "y+", "y-", "z+", "z-")},
        )
        if k == 2:
            b.box(
                (x - 0.28, y - 0.25, deck + 2 * sz),
                (x + 0.3, y + 0.28, deck + 2 * sz + 0.45),
                {f: stone for f in ("x+", "x-", "y+", "y-", "z+", "z-")},
            )


SLEDGE_OXEN = {"ox_left": (-OX_X, OX_Y + 0.4, 0.0), "ox_right": (OX_X, OX_Y + 0.4, 0.0)}


# --------------------------------------------------------------------------- main


def main() -> None:
    atlas = Atlas(512, REGIONS)
    paint_atlas(atlas)
    written = atlas.save(ART / TEXTURE_DIR, TEXTURE, normal_strength=2.0)
    vanilla = pf.read_pmd(pf.vanilla("art/meshes/structural/germans/wagon.dae"))
    pole = wagon_pole(atlas)
    wheels = []
    for bone, (x, y, outer) in WHEELS.items():
        wb = MeshBuilder()
        wheel(wb, atlas, (x, y, WHEEL_R), WHEEL_R, outer)
        wheels.append((bone, wb))
    meshes = ART / "meshes/skeletal/neolithic"
    for load, mesh in (
        ("ox", "yamn_ox_wagon"),
        ("tilt", "yamn_tilt_wagon"),
        ("trade", "yamn_trade_wagon"),
        ("shelter", "yamn_shelter_wagon"),
    ):
        pmd = model([(BODY, wagon_body(atlas, load)), (POLE, pole), *wheels], vanilla, OXEN)
        (meshes / f"{mesh}.pmd").write_bytes(pf.write_pmd(pmd))
        print(f"{mesh}: {len(pmd.positions)} vertices, {len(pmd.faces)} triangles")
    anim_dir = ART / "animation/neolithic/wagon"
    anim_dir.mkdir(parents=True, exist_ok=True)
    for name, anim in animations(vanilla).items():
        (anim_dir / f"yamn_wagon_{name}.psa").write_bytes(pf.write_psa(anim))
    for load, mesh in (("pots", "tryp_ox_sledge"), ("work", "tryp_work_sledge")):
        sledge_pmd = model([(255, sledge(atlas, load))], None, SLEDGE_OXEN)
        (ART / f"meshes/structural/neolithic/{mesh}.pmd").write_bytes(pf.write_pmd(sledge_pmd))
        print(f"{mesh}: {len(sledge_pmd.positions)} vertices, {len(sledge_pmd.faces)} triangles")

    actors = ART / "actors/units/neolithic"
    for file, name, mesh, comment in (
        ("ox_wagon", "Ox wagon", "yamn_ox_wagon", "Ox wagon of the Yamnaya, loaded with rolled mats, hides and pots."),
        ("tilt_wagon", "Tilt wagon", "yamn_tilt_wagon", "Tilt wagon of the Yamnaya: a tilt of painted reed mats."),
        ("trade_wagon", "Trade wagon", "yamn_trade_wagon", "Trade wagon of the Yamnaya, piled with bundled hides."),
        (
            "shelter_wagon",
            "Shelter wagon",
            "yamn_shelter_wagon",
            "Shelter wagon of the Yamnaya: hides on tall stakes screen the archers inside.\n"
            "  It shoots from its garrison (BuildingAI): its attack plays the wagon at rest.",
        ),
    ):
        extra = (
            '\n        <animation file="neolithic/wagon/yamn_wagon_idle.dae" name="attack_ranged" speed="120"/>'
            if file == "shelter_wagon"
            else ""
        )
        text = WAGON_ACTOR.format(comment=comment, name=name, mesh=mesh, ox=OX, texture=TEXTURE, extra=extra)
        (actors / f"yamn/{file}.xml").write_text(text)
    for file, name, mesh, comment in (
        (
            "ox_sledge",
            "Ox sledge",
            "tryp_ox_sledge",
            "Ox Sledge of Cucuteni-Trypillia: runners, a deck of painted pots and sacks",
        ),
        (
            "work_sledge",
            "Work sledge",
            "tryp_work_sledge",
            "Work Sledge of Cucuteni-Trypillia: runners, a deck of split logs and stone blocks",
        ),
    ):
        text = SLEDGE_ACTOR.format(ox=OX, texture=TEXTURE, name=name, mesh=mesh, comment=comment)
        (actors / f"tryp/{file}.xml").write_text(text)
    print("written:", ", ".join(str(p.relative_to(REPO)) for p in written))


if __name__ == "__main__":
    main()
