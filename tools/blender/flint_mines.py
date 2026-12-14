"""Flint mines: 0 A.D.'s metal mines redrawn as outcrops of chalk and limestone with bands of flint nodules.

    blender -b --factory-startup --python tools/blender/flint_mines.py -- --out mod/art

The mod plays flint where 0 A.D. has metal (docs/DESIGN.md, "Mechanics that
change"), so every metal mine its maps place is a flint mine here. The look is
the one of the flint sources of Neolithic Europe, which is general geology:
flint forms as nodules in bands along the bedding of chalk and limestone, and
was won where those beds come to the surface, from residual loams and from
pits and faces cut into the rock (the Linear Pottery's Rijckholt-type flint
came from such mining sites, docs/research/linear-pottery.md, section 6).

Each mine is a pale outcrop with rounded, weathered sides and a flat top, cut
on one side into a fresh worked face where the bands of black nodules show,
with nodules pulled out of the face and heaped at its foot, a heap of chalk
spoil, and a ground decal of spoil and knapping debris. Sizes are those of
0 A.D.'s mines: the small ones (`template_gaia_ore`, obstruction 7 x 7 m) about
8 m across and 3 to 4 m high, the large ones (`template_gaia_ore_large`,
13 x 13 m) about 15 m across and 5 to 6 m high, the same height as the stone
quarries beside them but white or buff with black spots where those are grey.

Written into the mod's art/ tree:

- meshes `meshes/gaia/neolithic/flint_mine_<size>_<x>.dae` (three small, two large),
  each with its baked ambient occlusion (`textures/skins/gaia/neolithic/<mesh>_ao.png`);
- one atlas per host rock (`textures/skins/gaia/neolithic/flint_mine_<rock>.png`):
  white chalk, buff limestone, ochre limestone, grey limestone, and one normal map for all
  (`flint_mine_norm.png`);
- ground decals of spoil (`flint_mine_spoil_<rock>_<size>`, actors under `actors/props/gaia/neolithic/`);
- the actors of 0 A.D.'s metal mines, by path (`actors/geology/<vanilla name>.xml`): the actor of every
  template of `simulation/templates/gaia/ore/` in 0 A.D.'s public.zip, each with the meshes of its size and
  the rock of its biome (`ROCK_OF_BIOME`). The templates themselves stay 0 A.D.'s.
"""

import math
import os
import re
import sys
import zipfile
from pathlib import Path


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import ao
from neolithic_art.collada import write_dae
from neolithic_art.geometry import MeshBuilder, smooth_noise
from neolithic_art.model import parse_args
from neolithic_art.texture import Atlas, Painted, fbm, hex_rgb, mix, save_decal, smoothstep


GAME_ZIP = Path("/usr/share/0ad/data/mods/public/public.zip")
MESH_DIR = "meshes/gaia/neolithic"
TEXTURE_DIR = "textures/skins/gaia/neolithic"
DECAL_ACTOR_DIR = "actors/props/gaia/neolithic"
ACTOR_DIR = "actors"  # followed by the vanilla actor path, geology/...

# Texture scale of the rock surfaces: the side and face regions span SPAN_U metres round an outcrop and
# SPAN_Z metres up, the top region TOP_SPAN metres square; one band of flint nodules every BAND metres.
SPAN_U, SPAN_Z, TOP_SPAN = 50.0, 8.0, 26.0
BAND = 1.45
BAND_FIRST = 0.7

REGIONS = {
    "side": (6, 6, 1012, 300),  # weathered sides
    "face": (6, 318, 1012, 300),  # the fresh worked face
    "top": (6, 630, 380, 380),  # the top, seen from above
    "nodule": (398, 630, 300, 180),  # flint: black glassy core, patches of white cortex
    "rubble": (398, 822, 300, 190),  # chalk spoil
}

# Host rocks: matrix (the rock), shade (its weathered and shadowed parts), stain (lichen, run-off), soil.
ROCKS = {
    "chalk": {"matrix": "#EAE6DA", "shade": "#B9B2A0", "stain": "#8F9579", "soil": "#6B5B45"},
    "limestone": {"matrix": "#DDCDA6", "shade": "#A8926B", "stain": "#9C8D69", "soil": "#7A6446"},
    "ochre": {"matrix": "#D6AE80", "shade": "#9E6F48", "stain": "#8C7651", "soil": "#7A4E32"},
    "grey": {"matrix": "#BEBDB6", "shade": "#86857F", "stain": "#9DA199", "soil": "#5E5A52"},
}

# The rock of each biome, by a word of 0 A.D.'s actor name (first match): white chalk where the land is
# green, buff limestone on dry and Mediterranean land, ochre on red earth, grey on snow (white would vanish).
ROCK_OF_BIOME = [
    ("polar", "grey"),
    ("badlands", "ochre"),
    ("savanna", "ochre"),
    ("india", "ochre"),
    ("tropic", "ochre"),
    ("temperate", "chalk"),
    ("alpine", "chalk"),
    ("mediterranean", "limestone"),
    ("aegean", "limestone"),
    ("greek", "limestone"),
    ("desert", "limestone"),
    ("sahara", "limestone"),
]

FLINT_DARK, FLINT_MID, CORTEX = hex_rgb("#202128"), hex_rgb("#4A4F5C"), hex_rgb("#E9E3D2")


# --------------------------------------------------------------------------- painting


def bands_z() -> list[float]:
    return [BAND_FIRST + BAND * k for k in range(int((SPAN_Z - BAND_FIRST) / BAND) + 1)]


def nodule_field(h: int, w: int, seed: int, fresh: bool):
    """Black flint nodules strung along the bands, each with a thin white cortex: (core, cortex, relief)
    masks. Nodules are ellipses in metres (the region is SPAN_U x SPAN_Z metres)."""
    rng = np.random.RandomState(seed)
    core = np.zeros((h, w))
    cortex = np.zeros((h, w))
    relief = np.zeros((h, w))
    px_u, px_z = w / SPAN_U, h / SPAN_Z
    for zb in bands_z():
        u = rng.uniform(0, 0.6)
        while u < SPAN_U:
            width = rng.uniform(0.4, 0.85)
            height = rng.uniform(0.22, 0.36)
            z = zb - 0.16 + rng.uniform(-0.08, 0.08)
            if rng.uniform() < (0.85 if fresh else 0.7):
                cx, cy = u * px_u, (SPAN_Z - z) * px_z
                rx, ry = width / 2 * px_u, height / 2 * px_z
                x0, x1 = int(max(cx - rx - 2, 0)), int(min(cx + rx + 3, w))
                y0, y1 = int(max(cy - ry - 2, 0)), int(min(cy + ry + 3, h))
                if x1 > x0 and y1 > y0:
                    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
                    lobe = 1 + 0.25 * np.sin(np.arctan2(yy - cy, xx - cx) * rng.randint(2, 5) + rng.uniform(0, 6))
                    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) / lobe
                    inner = smoothstep(0.86, 0.7, d)
                    rim = smoothstep(1.02, 0.9, d) * (1 - inner)
                    core[y0:y1, x0:x1] = np.maximum(core[y0:y1, x0:x1], inner)
                    cortex[y0:y1, x0:x1] = np.maximum(cortex[y0:y1, x0:x1], rim)
                    relief[y0:y1, x0:x1] = np.maximum(relief[y0:y1, x0:x1], smoothstep(1.05, 0.2, d))
            u += width + rng.uniform(0.1, 0.8)
    return core, cortex, relief


def flint_colour(h: int, w: int, seed: int) -> np.ndarray:
    """Glassy black flint, mottled blue-grey."""
    return mix(FLINT_DARK, FLINT_MID, smoothstep(0.45, 0.8, fbm((h, w), beta=2.2, seed=seed)))


def paint_rock(h: int, w: int, rock: dict, seed: int, fresh: bool) -> Painted:
    """Side (weathered) or worked face (fresh) of the outcrop: the rock, its bedding, the bands of
    nodules; weathered sides darker, stained by run-off and lichen, some nodules fallen out."""
    matrix, shade, stain = hex_rgb(rock["matrix"]), hex_rgb(rock["shade"]), hex_rgb(rock["stain"])
    n1 = fbm((h, w), beta=2.4, seed=seed)
    n2 = fbm((h, w), beta=1.6, seed=seed + 1)
    rows = np.linspace(SPAN_Z, 0, h)[:, None] * np.ones((1, w))
    # Bedding: faint horizontal layers, and joints running down.
    bedding = 0.5 + 0.5 * np.sin(rows * 2 * math.pi / 0.38 + 3 * fbm((h, w), beta=3.0, seed=seed + 2))
    joints = smoothstep(0.93, 0.985, fbm((h, w), beta=2.0, seed=seed + 3, stretch=(0.08, 1.0)))
    if fresh:
        base = mix(matrix * 0.93, matrix, n1)
        base = base * (0.96 + 0.04 * bedding)[..., None]
        # Pick and wedge marks: short dark scores across the face.
        marks = smoothstep(0.9, 0.97, fbm((h, w), beta=1.2, seed=seed + 4, stretch=(1.0, 0.25)))
        base = mix(base, shade, (marks * 0.45)[..., None])
    else:
        base = mix(shade, matrix * 0.97, smoothstep(0.25, 0.75, n1))
        base = base * (0.93 + 0.07 * bedding)[..., None]
        runoff = smoothstep(0.55, 0.85, fbm((h, w), beta=2.0, seed=seed + 5, stretch=(0.06, 1.0)))
        base = mix(base, stain, (runoff * 0.5)[..., None])
        lichen = smoothstep(0.62, 0.8, n2) * smoothstep(1.5, 5.0, rows)
        base = mix(base, stain * 0.85, (lichen * 0.55)[..., None])
        # Soil splashed up the foot of the rock.
        base = mix(base, hex_rgb(rock["soil"]), (smoothstep(0.6, 0.0, rows) * 0.6)[..., None])
    base = mix(base, shade * 0.6, (joints * 0.7)[..., None])
    core, cortex, relief = nodule_field(h, w, seed + 10, fresh)
    flint = flint_colour(h, w, seed + 11)
    rgb = mix(base, CORTEX, cortex[..., None])
    rgb = mix(rgb, flint, core[..., None])
    height = n1 * 0.6 + bedding * 0.15 - joints * 0.8 + relief * 1.2
    return Painted(np.clip(rgb, 0, 1), height)


def paint_top(h: int, w: int, rock: dict, seed: int) -> Painted:
    """The top seen from above: weathered rock with lichen and moss, thin soil with grass in the hollows,
    loose flint pebbles."""
    matrix, shade, stain = hex_rgb(rock["matrix"]), hex_rgb(rock["shade"]), hex_rgb(rock["stain"])
    n1 = fbm((h, w), beta=2.3, seed=seed)
    n2 = fbm((h, w), beta=1.8, seed=seed + 1)
    base = mix(shade, matrix * 0.95, smoothstep(0.3, 0.7, n1))
    base = mix(base, stain, (smoothstep(0.55, 0.8, n2) * 0.6)[..., None])
    grass = smoothstep(0.7, 0.85, fbm((h, w), beta=2.0, seed=seed + 2))
    base = mix(base, hex_rgb("#5F6A3A"), (grass * 0.7)[..., None])
    pebbles = smoothstep(0.88, 0.95, fbm((h, w), beta=0.6, seed=seed + 3))
    base = mix(base, FLINT_MID, (pebbles * 0.8)[..., None])
    return Painted(np.clip(base, 0, 1), n1 * 0.8 + pebbles * 0.6 - grass * 0.3)


def paint_nodule(h: int, w: int, seed: int) -> Painted:
    """Flint seen whole: black glassy core where it is broken, patches of white, chalky cortex."""
    flint = flint_colour(h, w, seed)
    n = fbm((h, w), beta=2.0, seed=seed + 1)
    shine = smoothstep(0.7, 0.9, fbm((h, w), beta=1.4, seed=seed + 2))
    cortex = smoothstep(0.58, 0.66, n)
    rgb = mix(flint, flint + 0.3, shine[..., None])
    rgb = mix(rgb, CORTEX * (0.85 + 0.15 * n[..., None]), cortex[..., None])
    return Painted(np.clip(rgb, 0, 1), n * 0.7 + cortex * 0.5)


def paint_rubble(h: int, w: int, rock: dict, seed: int) -> Painted:
    """Chalk spoil: broken lumps with dark gaps, flakes of flint among them."""
    matrix, shade = hex_rgb(rock["matrix"]), hex_rgb(rock["shade"])
    rng = np.random.RandomState(seed)
    # Lumps: the nearer of random seeds, kept two by two (no (h, w, n) array).
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    best, second = np.full((h, w), 1e9), np.full((h, w), 1e9)
    for _ in range(140):
        sx, sy = rng.uniform(0, w), rng.uniform(0, h)
        d = np.hypot(xx - sx, yy - sy)
        second = np.minimum(second, np.maximum(best, d))
        best = np.minimum(best, d)
    gap = smoothstep(4.0, 0.5, second - best)
    n = fbm((h, w), beta=2.2, seed=seed + 1)
    rgb = mix(matrix * 0.95, shade, (gap * 0.8)[..., None])
    rgb = mix(rgb, shade * 0.8, (smoothstep(0.6, 0.9, n) * 0.4)[..., None])
    flakes = smoothstep(0.9, 0.96, fbm((h, w), beta=0.4, seed=seed + 2))
    rgb = mix(rgb, FLINT_DARK, (flakes * 0.85)[..., None])
    return Painted(np.clip(rgb, 0, 1), -gap * 1.2 + n * 0.5 + flakes * 0.4)


def paint_atlas(rock_name: str) -> Atlas:
    rock = ROCKS[rock_name]
    atlas = Atlas(1024, REGIONS)
    for name, (_, _, w, h) in REGIONS.items():
        if name == "side":
            painted = paint_rock(h, w, rock, 101, fresh=False)
        elif name == "face":
            painted = paint_rock(h, w, rock, 201, fresh=True)
        elif name == "top":
            painted = paint_top(h, w, rock, 301)
        elif name == "nodule":
            painted = paint_nodule(h, w, 401)
        else:
            painted = paint_rubble(h, w, rock, 501)
        atlas.paint(name, painted, wrap_x=False)
    return atlas


def paint_spoil(h: int, w: int, rock_name: str, size: float, seed: int) -> tuple[Painted, np.ndarray]:
    """The ground round a mine: an apron of pale spoil thrown from the face, knapping debris (dark flakes,
    white chips), fading out raggedly into the terrain."""
    rock = ROCKS[rock_name]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    x, y = (xx / w - 0.5) * size, (yy / h - 0.5) * size
    r = np.hypot(x, y) / (size * 0.5)
    ragged = fbm((h, w), beta=1.9, seed=seed) - 0.5
    alpha = smoothstep(1.0, 0.55, r + ragged * 0.45) * 0.95
    n = fbm((h, w), beta=2.3, seed=seed + 1)
    spoil = mix(hex_rgb(rock["soil"]), hex_rgb(rock["matrix"]) * 0.92, smoothstep(0.25, 0.8, n))
    spoil = mix(spoil, hex_rgb(rock["soil"]) * 0.8, (smoothstep(0.5, 1.0, r) * 0.5)[..., None])
    flakes = smoothstep(0.86, 0.93, fbm((h, w), beta=0.3, seed=seed + 2)) * smoothstep(0.9, 0.3, r)
    chips = smoothstep(0.88, 0.94, fbm((h, w), beta=0.3, seed=seed + 3)) * smoothstep(0.95, 0.2, r)
    rgb = mix(spoil, FLINT_DARK, (flakes * 0.9)[..., None])
    rgb = mix(rgb, CORTEX, (chips * 0.7)[..., None])
    return Painted(np.clip(rgb, 0, 1), n * 0.6 + flakes * 0.5 + chips * 0.4), alpha


# --------------------------------------------------------------------------- geometry


def at(atlas: Atlas, region: str, u: float, v: float) -> tuple[float, float]:
    """Atlas coordinates of a point of a region (region-local u, v in [0, 1])."""
    u, v = min(max(u, 0.005), 0.995), min(max(v, 0.005), 0.995)
    gu, gv, _, _ = atlas.uv(region, u, v, u, v)
    return gu, gv


def outcrop(
    b: MeshBuilder,
    atlas: Atlas,
    centre: tuple[float, float],
    radius: float,
    height: float,
    seed: int,
    cuts: tuple[tuple[float, float, float], ...] | list[tuple[float, float, float]] = (),
    stretch: tuple[float, float] = (1.0, 1.0),
    nu: int = 36,
) -> list[dict]:
    """An outcrop of bedded rock: beds about BAND thick stacked and each set back from the one below
    (a stepped, rounded mass with a flat top), the bed joints at the heights of the painted bands of
    flint, where nodules stand out of the rock. Vertical cuts (angle, distance from the centre, lowest
    height) leave flat worked faces toward `angle`. Returns, per cut, its plane and the extent of the face."""
    cx, cy = centre
    rng = np.random.RandomState(seed)
    planes = []
    for k, (angle, dist, zmin) in enumerate(cuts):
        d = np.array([math.cos(angle), math.sin(angle), 0.0])
        planes.append({"dir": d, "dist": dist, "zmin": zmin, "k": k, "pts": []})
    joints = [z for z in bands_z() if z < height - 0.45]
    levels = [-0.35, *joints, height]
    # Set-back of each bed: little at the foot, more toward the top, a rounded shoulder under the top.
    setback = [1.0]
    for k in range(1, len(levels) - 1):
        t = levels[k] / height
        setback.append(min(setback[-1] * 0.975 - 0.03, 1.0 - 0.3 * t**1.6 + rng.uniform(-0.04, 0.03)))
    last = len(levels) - 1
    rings = []  # (z, radius factor, bed index, ledge?, joint: the bed joint whose undulation the ring follows)
    for k in range(last):
        rings.append((levels[k], setback[k], k, False, k))
        top = levels[k + 1] - (0.25 if k == last - 1 else 0.0)
        rings.append((top, setback[k] * 0.975, k, False, k + 1 if k < last - 1 else 0))
    rings.append((height, setback[-1] * 0.82, last - 1, True, 0))

    def point(theta: float, z: float, f: float, k: int, joint: int = 0):
        # Beds bulge and recede round the outcrop, each its own way; joints undulate (not a stack of rings).
        lump = 1 + 0.15 * smooth_noise(math.cos(theta) * 1.5, math.sin(theta) * 1.5, seed, 3, 1.0)
        lump += 0.09 * smooth_noise(math.cos(theta) * 2.5 + k, math.sin(theta) * 2.5, seed + 1 + k, 2, 1.0)
        if joint:
            z += 0.2 * smooth_noise(math.cos(theta) * 2, math.sin(theta) * 2 + joint, seed + 7 * joint, 2, 1.0)
        r = radius * f * lump
        p = np.array([cx + r * math.cos(theta) * stretch[0], cy + r * math.sin(theta) * stretch[1], z])
        on = None
        for plane in planes:
            off = np.dot(p[:2] - (cx, cy), plane["dir"][:2]) - plane["dist"]
            if off > 0 and z >= plane["zmin"]:
                p = p - off * plane["dir"]
                on = plane["k"]
        return p, on

    grid = [[point(2 * math.pi * (i % nu) / nu, z, f, k, jt) for (z, f, k, _, jt) in rings] for i in range(nu + 1)]
    mean_r = radius * (stretch[0] + stretch[1]) / 2
    for i in range(nu):
        for j in range(len(rings) - 1):
            (p0, f0), (p1, f1) = grid[i][j], grid[i + 1][j]
            (p2, f2), (p3, f3) = grid[i + 1][j + 1], grid[i][j + 1]
            pts, fl = [p0, p1, p2, p3], [f0, f1, f2, f3]
            ledge = rings[j][0] == rings[j + 1][0] or rings[j + 1][3]
            if fl[0] is not None and all(f == fl[0] for f in fl) and not ledge:
                plane = planes[fl[0]]
                side = np.array([-plane["dir"][1], plane["dir"][0]])
                uvs = [
                    at(atlas, "face", 0.5 + np.dot(p[:2] - (cx, cy), side) / SPAN_U, max(p[2], 0) / SPAN_Z) for p in pts
                ]
                plane["pts"] += pts
                smooth = ("cut", seed, fl[0])
            elif ledge:
                uvs = [at(atlas, "top", 0.5 + p[0] / TOP_SPAN, 0.5 + p[1] / TOP_SPAN) for p in pts]
                smooth = ("ledge", seed, j)
            else:
                us = [i / nu, (i + 1) / nu, (i + 1) / nu, i / nu]
                uvs = [
                    at(atlas, "side", 0.02 + u * 2 * math.pi * mean_r / SPAN_U, max(p[2], 0) / SPAN_Z)
                    for u, p in zip(us, pts, strict=True)
                ]
                smooth = ("bed", seed, rings[j][2])
            b.polygon(pts, uvs, smooth=smooth, outward_from=(cx, cy, rings[j][0] - 3.0 if ledge else rings[j][0]))
    # The flat top: a fan from a point a little above the middle.
    apex = np.array([cx, cy, height + 0.12])
    for i in range(nu):
        pts = [apex, grid[i][-1][0], grid[i + 1][-1][0]]
        b.polygon(
            pts,
            [at(atlas, "top", 0.5 + p[0] / TOP_SPAN, 0.5 + p[1] / TOP_SPAN) for p in pts],
            smooth=("top", seed),
            outward_from=(cx, cy, height - 3.0),
        )
    # Nodules standing out of the bed joints (not on the worked faces, which `face_nodules` dresses).
    for j, (z, f, k, _, jt) in enumerate(rings):
        if j % 2 == 0 or not jt:
            continue
        theta = rng.uniform(0, 0.5)
        while theta < 2 * math.pi:
            p, on = point(theta, z, f, k, jt)
            # Half out of the rock, just under the joint.
            p = p + np.array([math.cos(theta) * 0.14, math.sin(theta) * 0.14, -0.17])
            if on is None and rng.uniform() < 0.6:
                size = rng.uniform(0.45, 0.75)
                tangent = np.array(
                    [-math.sin(theta) * stretch[0], math.cos(theta) * stretch[1], rng.uniform(-0.2, 0.2)]
                )
                lump(b, atlas, "nodule", p, (size, size * 0.55, size * 0.5), int(rng.randint(1 << 30)), tangent)
            theta += rng.uniform(0.9, 1.9) / (radius * f)
    faces = []
    for plane in planes:
        if not plane["pts"]:
            continue
        pts = np.array(plane["pts"])
        side = np.array([-plane["dir"][1], plane["dir"][0]])
        along = (pts[:, :2] - (cx, cy)) @ side
        faces.append(
            {
                "origin": np.array([cx, cy, 0.0]) + plane["dir"] * plane["dist"],
                "dir": plane["dir"],
                "side": np.array([side[0], side[1], 0.0]),
                "span": (float(along.min()), float(along.max())),
                "top": float(pts[:, 2].max()),
                "zmin": plane["zmin"],
            }
        )
    return faces


def lump(b: MeshBuilder, atlas: Atlas, region: str, centre, size, seed: int, axis=(1.0, 0.0, 0.0)) -> None:
    """A rough rounded stone: a short closed tube along `axis`, wobbled (a flint nodule, a block)."""
    c = np.asarray(centre, dtype=np.float64)
    a = np.asarray(axis, dtype=np.float64)
    a = a / np.linalg.norm(a)
    length, width, depth = size
    ts = (-0.5, -0.32, 0.0, 0.32, 0.5)
    widths = (0.2, 0.82, 1.0, 0.82, 0.2)
    b.tube(
        [c + a * length * t for t in ts],
        [(width * k / 2, depth * k / 2) for k in widths],
        7,
        atlas.uv(region, 0.05, 0.05, 0.95, 0.95),
        up=(0, 0, 1) if abs(a[2]) < 0.9 else (1, 0, 0),
        cap=atlas.uv(region, 0.3, 0.3, 0.7, 0.7),
        wobble=0.28,
        seed=seed,
    )


def face_nodules(b: MeshBuilder, atlas: Atlas, face: dict, seed: int) -> None:
    """Nodules standing out of the worked face along its bands, half in the rock."""
    rng = np.random.RandomState(seed)
    lo, hi = face["span"]
    for zb in bands_z():
        if zb < face["zmin"] + 0.2 or zb > face["top"] - 0.35:
            continue
        s = lo + 0.5 + rng.uniform(0, 0.5)
        while s < hi - 0.5:
            size = (rng.uniform(0.45, 0.75), rng.uniform(0.28, 0.4), rng.uniform(0.25, 0.36))
            p = face["origin"] + face["side"] * s + np.array([0, 0, zb + rng.uniform(-0.1, 0.1)])
            p = p + face["dir"] * size[1] * 0.15
            axis = face["side"] + np.array([0, 0, rng.uniform(-0.25, 0.25)])
            lump(b, atlas, "nodule", p, size, seed=int(rng.randint(1 << 30)), axis=axis)
            s += size[0] + rng.uniform(0.5, 1.6)


def nodule_heap(b: MeshBuilder, atlas: Atlas, centre, count: int, spread: float, seed: int) -> None:
    """Nodules won from the face, heaped on the ground: a low pile, the larger ones at the bottom."""
    rng = np.random.RandomState(seed)
    cx, cy = centre
    for k in range(count):
        a = rng.uniform(0, 2 * math.pi)
        r = spread * math.sqrt(rng.uniform(0, 1))
        size = rng.uniform(0.42, 0.7)
        z = size * 0.28 + max(0.0, (spread - r) / spread) * 0.45 * (k % 3) / 2
        lump(
            b,
            atlas,
            "nodule",
            (cx + r * math.cos(a), cy + r * math.sin(a), z),
            (size, size * rng.uniform(0.6, 0.8), size * rng.uniform(0.5, 0.65)),
            seed=seed + 7 * k,
            axis=(math.cos(a * 3), math.sin(a * 3), rng.uniform(-0.2, 0.2)),
        )


def spoil_heap(b: MeshBuilder, atlas: Atlas, centre, radius: float, height: float, seed: int, squash=1.0) -> None:
    """A heap of chalk spoil: a lumpy half ellipsoid."""
    cx, cy = centre
    rng = np.random.RandomState(seed)
    wob = 1 + rng.uniform(-0.18, 0.18, 13)

    def surf(s: float, t: float):
        theta, elev = 2 * math.pi * s, 0.5 * math.pi * t
        r = radius * math.cos(elev) * wob[int(s * 12) % 12]
        return cx + r * math.cos(theta), cy + r * squash * math.sin(theta), -0.15 + (height + 0.15) * math.sin(elev)

    b.grid(surf, 12, 4, atlas.uv("rubble", 0.05, 0.05, 0.95, 0.95), smooth=("spoil", seed))


def face_foot(face: dict, out: float, along: float = 0.5) -> tuple[float, float]:
    """A point on the ground `out` metres in front of a worked face, at a fraction of its width."""
    lo, hi = face["span"]
    p = face["origin"] + face["side"] * (lo + (hi - lo) * along) + face["dir"] * out
    return float(p[0]), float(p[1])


def flint_mine_small_a(atlas: Atlas) -> MeshBuilder:
    """One rounded outcrop, cut into a face on its south side."""
    b = MeshBuilder()
    (face,) = outcrop(b, atlas, (0.0, 0.4), 3.5, 3.7, seed=11, cuts=[(-math.pi / 2, 1.5, -1.0)], stretch=(1.1, 1.0))
    face_nodules(b, atlas, face, seed=12)
    nodule_heap(b, atlas, face_foot(face, 1.5, 0.65), 14, 1.2, seed=13)
    spoil_heap(b, atlas, face_foot(face, 1.5, 0.15), 1.3, 0.7, seed=14)
    return b


def flint_mine_small_b(atlas: Atlas) -> MeshBuilder:
    """A long, low outcrop cut along one flank, with a stepped face."""
    b = MeshBuilder()
    faces = outcrop(
        b,
        atlas,
        (0.0, 0.0),
        3.3,
        3.2,
        seed=21,
        cuts=[(0.3, 1.9, -1.0), (0.3, 0.9, 1.8)],
        stretch=(0.8, 1.25),
    )
    for k, face in enumerate(faces):
        face_nodules(b, atlas, face, seed=22 + k)
    nodule_heap(b, atlas, face_foot(faces[0], 1.4, 0.35), 13, 1.1, seed=24)
    spoil_heap(b, atlas, face_foot(faces[0], 1.0, 0.9), 1.1, 0.6, seed=25)
    return b


def flint_mine_small_c(atlas: Atlas) -> MeshBuilder:
    """Two outcrops side by side, the larger one worked."""
    b = MeshBuilder()
    (face,) = outcrop(b, atlas, (-0.7, 0.5), 2.8, 3.5, seed=31, cuts=[(-math.pi / 2 - 0.4, 1.2, -1.0)])
    outcrop(b, atlas, (2.2, -0.9), 1.7, 2.0, seed=32, stretch=(1.2, 0.9))
    face_nodules(b, atlas, face, seed=33)
    nodule_heap(b, atlas, face_foot(face, 1.4, 0.4), 13, 1.1, seed=34)
    spoil_heap(b, atlas, (-3.0, -1.6), 1.0, 0.55, seed=35)
    return b


def flint_mine_large_a(atlas: Atlas) -> MeshBuilder:
    """A broad outcrop cut back in two benches, a lesser outcrop beside it, heaps of nodules and spoil."""
    b = MeshBuilder()
    faces = outcrop(
        b,
        atlas,
        (0.8, 1.0),
        6.4,
        6.3,
        seed=41,
        cuts=[(-math.pi / 2, 2.6, -1.0), (-math.pi / 2, 0.6, 2.9)],
        stretch=(1.05, 0.85),
        nu=44,
    )
    outcrop(b, atlas, (-5.4, -1.6), 2.6, 2.8, seed=42, cuts=[(-math.pi / 2 - 0.5, 1.0, -1.0)])
    for k, face in enumerate(faces):
        face_nodules(b, atlas, face, seed=43 + k)
    nodule_heap(b, atlas, face_foot(faces[0], 1.9, 0.7), 24, 1.8, seed=45)
    nodule_heap(b, atlas, face_foot(faces[0], 1.6, 0.2), 12, 1.2, seed=46)
    spoil_heap(b, atlas, (5.6, -4.6), 2.0, 1.1, seed=47)
    spoil_heap(b, atlas, (-3.0, 5.4), 1.6, 0.9, seed=48, squash=0.8)
    return b


def flint_mine_large_b(atlas: Atlas) -> MeshBuilder:
    """Three outcrops round a worked hollow: two faces looking into it."""
    b = MeshBuilder()
    f1 = outcrop(b, atlas, (-2.0, 2.6), 4.6, 5.2, seed=51, cuts=[(-math.pi / 2 + 0.3, 1.6, -1.0)], nu=40)
    f2 = outcrop(b, atlas, (3.6, -1.0), 3.6, 4.2, seed=52, cuts=[(math.pi + 0.5, 1.2, -1.0)], stretch=(0.9, 1.2))
    outcrop(b, atlas, (-4.4, -3.8), 2.4, 2.4, seed=53, stretch=(1.2, 0.9))
    for k, face in enumerate(f1 + f2):
        face_nodules(b, atlas, face, seed=54 + k)
    nodule_heap(b, atlas, (0.2, -0.8), 26, 1.9, seed=56)
    spoil_heap(b, atlas, (4.2, 4.6), 2.0, 1.2, seed=57)
    spoil_heap(b, atlas, (-0.2, -5.6), 1.5, 0.8, seed=58, squash=0.7)
    return b


MESHES = {
    "flint_mine_small_a": flint_mine_small_a,
    "flint_mine_small_b": flint_mine_small_b,
    "flint_mine_small_c": flint_mine_small_c,
    "flint_mine_large_a": flint_mine_large_a,
    "flint_mine_large_b": flint_mine_large_b,
}
SIZES = {"small": 11.0, "large": 19.0}  # spoil decal across, metres


# --------------------------------------------------------------------------- actors


def vanilla_mines() -> dict[str, str]:
    """0 A.D.'s metal mine actors, by the size of their template: {actor path: "small" | "large"}."""
    mines = {}
    with zipfile.ZipFile(GAME_ZIP) as z:
        for name in sorted(z.namelist()):
            if not re.fullmatch(r"simulation/templates/gaia/ore/[^/]+\.xml", name):
                continue
            text = z.read(name).decode()
            actor = re.search(r"<Actor>([^<]+)</Actor>", text)
            parent = re.search(r'parent="([^"]+)"', text)
            if actor:
                mines[actor.group(1)] = "large" if parent and parent.group(1).endswith("_large") else "small"
    return mines


def rock_of(actor: str) -> str:
    for word, rock in ROCK_OF_BIOME:
        if word in actor:
            return rock
    raise ValueError(f"{actor}: no rock for its biome (ROCK_OF_BIOME)")


def decal_xml(name: str, size: float) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f"<!-- Spoil and knapping debris round a flint mine, {size} m across. Generated by"
        " tools/blender/flint_mines.py. -->\n"
        '<actor version="1">\n'
        "  <group>\n"
        '    <variant frequency="1" name="Base">\n'
        f'      <decal angle="0" depth="{size}" offsetx="0" offsetz="0" width="{size}"/>\n'
        "      <textures>\n"
        f'        <texture file="gaia/neolithic/{name}.png" name="baseTex"/>\n'
        f'        <texture file="gaia/neolithic/{name}_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        "  </group>\n"
        "  <material>terrain_norm_spec.xml</material>\n"
        "</actor>\n"
    )


def mine_xml(vanilla: str, size: str, rock: str) -> str:
    meshes = [m for m in MESHES if m.startswith(f"flint_mine_{size}_")]
    rows = "".join(
        f'    <variant frequency="1" name="{m}">\n'
        f"      <mesh>gaia/neolithic/{m}.dae</mesh>\n"
        "      <textures>\n"
        f'        <texture file="gaia/neolithic/{m}_ao.png" name="aoTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        for m in meshes
    )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f"<!-- Flint mine in place of 0 A.D.'s {vanilla} ({size}, {rock}): an outcrop with bands of flint"
        " nodules and a worked face. Generated by tools/blender/flint_mines.py. -->\n"
        '<actor version="1">\n'
        "  <castshadow/>\n"
        f"  <group>\n{rows}  </group>\n"
        "  <group>\n"
        f'    <variant frequency="1" name="{rock}">\n'
        "      <props>\n"
        f'        <prop actor="props/gaia/neolithic/flint_mine_spoil_{rock}_{size}.xml" attachpoint="root"/>\n'
        "      </props>\n"
        "      <textures>\n"
        f'        <texture file="gaia/neolithic/flint_mine_{rock}.png" name="baseTex"/>\n'
        '        <texture file="gaia/neolithic/flint_mine_norm.png" name="normTex"/>\n'
        '        <texture file="null_black.dds" name="specTex"/>\n'
        "      </textures>\n"
        "    </variant>\n"
        "  </group>\n"
        "  <material>no_trans_ao_norm_spec.xml</material>\n"
        "</actor>\n"
    )


def main(geology) -> None:
    import bpy

    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out: Path = args.out
    if not args.no_textures:
        for k, rock in enumerate(ROCKS):
            colour, norm = paint_atlas(rock).save(out / TEXTURE_DIR, f"flint_mine_{rock}", normal_strength=2.2)
            # The relief is the same in every rock: one normal map for all.
            if k == 0:
                norm.replace(out / TEXTURE_DIR / "flint_mine_norm.png")
            else:
                norm.unlink()
            print(f"[art] atlas: {colour}")
            for size, across in SIZES.items():
                name = f"flint_mine_spoil_{rock}_{size}"
                px = 256 if across < 15 else 512
                painted, alpha = paint_spoil(px, px, rock, across, seed=sum(map(ord, name)))
                save_decal(out / TEXTURE_DIR, name, painted, alpha, 2.0)
                path = out / DECAL_ACTOR_DIR / f"{name}.xml"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(decal_xml(name, across))
                print(f"[art] decal {name}")
    atlas = Atlas(1024, REGIONS)  # UVs only: every rock's atlas has the same regions
    for stem, build in geology.items():
        builder = build(atlas)
        obj = builder.to_blender(stem)
        if ao.bake(obj, out / TEXTURE_DIR / f"{stem}_ao.png", 512):
            print(f"[art] {stem}: ambient occlusion baked")
        obj.hide_render = True
        stats = write_dae(obj, out / MESH_DIR / f"{stem}.dae")
        print(f"[art] {stem}: {stats['vertices']} vertices, {stats['triangles']} triangles")
    for vanilla, size in vanilla_mines().items():
        path = out / ACTOR_DIR / vanilla
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(mine_xml(vanilla, size, rock_of(vanilla)))
        print(f"[art] actor {path.relative_to(out)}")


GEOLOGY = MESHES

if __name__ == "__main__":
    main(GEOLOGY)
