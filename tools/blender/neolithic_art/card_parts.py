"""Parts of the Cardial buildings, at game scale, on the Cardial atlas (`card_atlas`).

Scale as for every building of the mod (docs/DEVELOPER_GUIDE.md, section Art): units are 3.8 m tall,
heights 1.5 to 2 times the real ones, things people handle (pots, baskets, boats) about 2.2 times.
Axes as in `geometry.py`: X across, Y towards the front (+Y), Z up, metres, ground at z = 0.

What is attested and what is not (docs/research/cardial.md; docs/civs/cardial.md, sections 13 and 14): the
oval post-and-daub house of Peiro Signado with partly burnt daub and clay pits round it, house pits at Mas
d'Is (section 3); small round or oval huts of stone and mud at Cabecicos Negros (section 3); La Draga's
platforms of Y-forked oak piles and split triangular boards, about 30 cm off the ground, with a probably
gable-roofed hut on one part (section 3); dugouts hollowed by fire and adze, with transverse ribs left in the
trunk (section 8, Italian Impressa, by analogy); caves and rock shelters used as dwellings, folds and ritual
places (sections 3 and 9); cockles (section 5); shell-impressed pottery (section 6). The roofs (reed and
plant stems), the stone footing under every hut, the painted band and the hurdles are hypotheses.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

from . import lbk_ground as ground
from .camps import Place, _blob
from .geometry import MeshBuilder, smooth_noise
from .lbk_parts import disc, dome, log, stake, stones
from .texture import Atlas, hex_rgb, mix, smoothstep


HANDLE = 2.2  # scale of things people handle


def _tiled(atlas: Atlas, region: str, i: int, per_tile: int, v0: float, v1: float):
    u0 = (i % per_tile) / per_tile
    return atlas.uv(region, u0 * 0.995, v0, (u0 + 1 / per_tile) * 0.995, v1)


def _quad(b: MeshBuilder, pts, uv, outward_from=None, smooth=None) -> None:
    u0, v0, u1, v1 = uv
    b.polygon(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], outward_from=outward_from, smooth=smooth)


# ------------------------------------------------------------------ the oval hut


def oval_hut(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    rx: float,
    ry: float,
    wall: float = 3.6,
    top: float = 8.0,
    footing: float = 0.8,
    overhang: float = 0.5,
    ridge: float = 0.0,
    seed: int = 0,
    door: bool = True,
    curtain: bool = True,
) -> None:
    """An oval hut (Peiro Signado's plan, docs/research/cardial.md section 3), its door at the local +Y end.

    A low ring of fieldstones set in mud (`footing`), red daub over wattle above it up to `wall`, a roof of
    bleached reed from eaves overhanging by `overhang` up to `top`, rounded at both ends round a short ridge of
    half-length `ridge` along Y, the ridge bound with a roll of reed and two crossed poles at its ends. The door
    is a gap in the wall with a frame of two posts and a lintel and a hide curtain (owner's colour) half drawn;
    the inside is dark. Prop point `smoke` at the top of the roof."""
    sub = MeshBuilder()
    nt = 32  # cells round the hut
    door_half = 0.62 / max(rx, ry) * 2.0 if door else 0.0  # half-angle of the doorway at the front (+Y)
    door_h = min(wall - 0.25, 2.9)

    def at(theta: float, sx: float, sy: float, z: float) -> tuple[float, float, float]:
        lump = 1 + 0.018 * float(smooth_noise(theta * 3.0, z * 0.7, seed=seed))
        return (sx * lump * math.cos(theta), sy * lump * math.sin(theta), z)

    def in_door(theta: float) -> bool:
        d = math.atan2(math.sin(theta - math.pi / 2), math.cos(theta - math.pi / 2))
        return door and abs(d) < door_half

    perimeter = math.pi * (3 * (rx + ry) - math.sqrt((3 * rx + ry) * (rx + 3 * ry)))
    per_tile = max(1, round(nt / max(1, round(perimeter / 6.0))))
    foot_per_tile = max(1, round(nt / max(1, round(perimeter / 1.7))))
    for i in range(nt):
        t0, t1 = 2 * math.pi * i / nt, 2 * math.pi * (i + 1) / nt
        tm = (t0 + t1) / 2
        if in_door(tm):
            continue
        # The stone footing, leaning in a little, and its top.
        _quad(
            sub,
            [
                at(t0, rx + 0.18, ry + 0.18, 0.0),
                at(t1, rx + 0.18, ry + 0.18, 0.0),
                at(t1, rx + 0.02, ry + 0.02, footing),
                at(t0, rx + 0.02, ry + 0.02, footing),
            ],
            _tiled(atlas, "footing", i, foot_per_tile, 0.0, 1.0),
            outward_from=(0.0, 0.0, footing / 2),
        )
        _quad(
            sub,
            [
                at(t0, rx - 0.12, ry - 0.12, footing + 0.02),
                at(t1, rx - 0.12, ry - 0.12, footing + 0.02),
                at(t1, rx + 0.02, ry + 0.02, footing),
                at(t0, rx + 0.02, ry + 0.02, footing),
            ],
            atlas.uv("stones", 0.1, 0.1, 0.9, 0.3),
            outward_from=(0.0, 0.0, -5.0),
        )
        # The daub wall in three courses; the door cells are skipped above.
        for j in range(3):
            za, zb = footing + (wall - footing) * j / 3, footing + (wall - footing) * (j + 1) / 3
            _quad(
                sub,
                [
                    at(t0, rx - 0.1, ry - 0.1, za),
                    at(t1, rx - 0.1, ry - 0.1, za),
                    at(t1, rx - 0.1, ry - 0.1, zb),
                    at(t0, rx - 0.1, ry - 0.1, zb),
                ],
                _tiled(atlas, "daub", i, per_tile, j / 3, (j + 1) / 3),
                outward_from=(0.0, 0.0, (za + zb) / 2),
                smooth=("hutwall", seed, j),
            )
    # Above the doorway the wall goes on to the eaves.
    for i in range(nt):
        t0, t1 = 2 * math.pi * i / nt, 2 * math.pi * (i + 1) / nt
        if in_door((t0 + t1) / 2):
            _quad(
                sub,
                [
                    at(t0, rx - 0.1, ry - 0.1, door_h),
                    at(t1, rx - 0.1, ry - 0.1, door_h),
                    at(t1, rx - 0.1, ry - 0.1, wall),
                    at(t0, rx - 0.1, ry - 0.1, wall),
                ],
                _tiled(atlas, "daub", i, per_tile, 0.8, 1.0),
                outward_from=(0.0, 0.0, (door_h + wall) / 2),
            )
    # The dark inside, seen through the door, and the trodden floor.
    sub.grid(
        lambda s, t: at(2 * math.pi * s, rx - 0.3, ry - 0.3, t * wall),
        nt,
        2,
        atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
        flip=True,
    )
    disc(sub, atlas, "dark", 0.0, 0.0, min(rx, ry) - 0.3, 0.06, 16)
    # The roof: eaves out beyond the wall, a convex profile up to a short ridge (or a point).
    erx, ery = rx + overhang, ry + overhang
    eave_z = wall - 0.15
    nr = 6

    def roof(s: float, t: float, lift: float = 0.0, shrink: float = 1.0) -> tuple[float, float, float]:
        theta = 2 * math.pi * s
        t = t * 0.965  # stop short of the top, under the roll of reed: the slopes would meet in slivers
        f = 1 - t**1.1
        x = erx * shrink * f * math.cos(theta)
        y = ery * shrink * f * math.sin(theta) + ridge * (1 - f) * math.tanh(4 * math.sin(theta))
        z = eave_z + (top - eave_z) * (1 - (1 - t) ** 1.3) + lift
        z += 0.12 * float(smooth_noise(x * 0.6, y * 0.6, seed=seed + 3)) * (1 - t)
        return x, y, z

    roof_tiles = max(1, round((math.pi * (erx + ery)) / 7.0))
    roof_per_tile = max(1, nt // roof_tiles)
    sub.grid(
        roof,
        nt,
        nr,
        lambda i, j: _tiled(atlas, "thatch", i, roof_per_tile, j / nr, (j + 1) / nr),
        smooth=("roof", seed),
    )
    sub.grid(
        lambda s, t: roof(s, t * 0.6, -0.45, 0.97),
        nt,
        2,
        lambda i, _j: _tiled(atlas, "underside", i, roof_per_tile, 0.0, 1.0),
        flip=True,
    )
    # The butts of the reed at the eaves: a band from the roof's lip down to the underside.
    for i in range(nt):
        s0, s1 = i / nt, (i + 1) / nt
        _quad(
            sub,
            [roof(s0, 0.0, -0.45, 0.97), roof(s1, 0.0, -0.45, 0.97), roof(s1, 0.0), roof(s0, 0.0)],
            _tiled(atlas, "butts", i, 4, 0.0, 1.0),
            outward_from=(0.0, 0.0, eave_z),
        )
    # The roll of reed bound over the top, and the crossed poles at its ends.
    rl = ridge + 0.5
    sub.tube(
        [(0.0, -rl, top - 0.05), (0.0, 0.0, top + 0.12), (0.0, rl, top - 0.05)],
        [0.42, 0.48, 0.42],
        10,
        atlas.uv("ridge", 0.0, 0.0, 1.0, 1.0),
        cap=atlas.uv("ridge", 0.0, 0.0, 0.2, 0.3),
        seed=seed,
    )
    for sy in (-1, 1):
        for sx in (-1, 1):
            sub.beam(
                (sx * 0.9, sy * (rl - 0.2), top - 0.8),
                (-sx * 0.55, sy * (rl + 0.1), top + 1.1),
                0.07,
                6,
                atlas.uv("post"),
                cap=atlas.uv("log_ends"),
            )
    if door:
        y_door = ry - 0.1
        hw = math.cos(math.pi / 2 - door_half) * rx * 0.98
        for sx in (-1, 1):
            sub.post(
                (sx * hw, y_door, 0.0),
                door_h + 0.2,
                0.13,
                7,
                atlas.uv("post"),
                cap=atlas.uv("log_ends"),
                wobble=0.1,
                seed=seed + 5 + sx,
            )
        sub.beam(
            (-hw - 0.3, y_door, door_h + 0.1),
            (hw + 0.3, y_door, door_h + 0.1),
            0.11,
            6,
            atlas.uv("post"),
            cap=atlas.uv("log_ends"),
        )
        # A threshold stone, and the dark doorway behind the frame.
        _blob(sub, (0.0, ry + 0.15, 0.0), hw * 0.9, 0.18, atlas.uv("stones"), seed + 7, squash=0.5)
        _quad(
            sub,
            [
                (-hw, y_door - 0.25, 0.05),
                (hw, y_door - 0.25, 0.05),
                (hw, y_door - 0.25, door_h),
                (-hw, y_door - 0.25, door_h),
            ],
            atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
            outward_from=(0.0, -5.0, 1.0),
        )
        if curtain:
            u0, v0, u1, v1 = atlas.uv("hide", 0.06, 0.06, 0.94, 0.94)
            cw = hw * 1.05

            def skin(s: float, t: float) -> tuple[float, float, float]:
                x = -cw + s * cw * 1.25  # drawn aside to the left: it covers the left half and a little more
                sag = 0.08 * math.sin(math.pi * s) * (1 - t)
                return x, y_door + 0.12 + sag, door_h - t * (door_h - 0.15) * (1 - 0.3 * s)

            sub.grid(skin, 4, 3, (u0, v0, u1, v1), smooth=("curtain", seed))
            sub.grid(skin, 4, 3, (u0, v0, u1, v1), flip=True, smooth=("curtain_b", seed))
    sub.prop_point("smoke", (0.0, 0.0, top + 0.3))
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


def hut_posts(rx: float, ry: float, count: int = 10) -> list[tuple[float, float]]:
    """Where the posts of an oval hut stand (the stumps of its ruin, the pits of its foundation)."""
    return [
        (rx * 0.95 * math.cos(2 * math.pi * (k + 0.5) / count), ry * 0.95 * math.sin(2 * math.pi * (k + 0.5) / count))
        for k in range(count)
    ]


def footing_ring(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    rx: float,
    ry: float,
    height: float = 0.8,
    done: float = 1.0,
    seed: int = 0,
) -> None:
    """The stone footing of an oval hut on its own: a ring of fieldstones (a share `done` of it laid) with a gap
    for the door at +Y (foundations, and what is left of a burnt hut)."""
    n = round(2 * math.pi * max(rx, ry) / 0.75)
    for k in range(n):
        a = 2 * math.pi * k / n
        if abs(math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2))) < 0.3:
            continue
        if k / n > done:
            continue
        r = 1 + 0.06 * math.sin(k * 2.7 + seed)
        p = place((rx * r * math.cos(a), ry * r * math.sin(a), 0.0))
        _blob(b, p, 0.48, height * (0.75 + 0.25 * math.sin(k * 1.9)), atlas.uv("stones"), seed + k, squash=0.8)


def oval_ruin(
    b: MeshBuilder, atlas: Atlas, place: Place, rx: float, ry: float, seed: int = 0, heap: float = 1.2
) -> None:
    """A burnt oval hut: its stone footing standing, charred post stumps, a heap of burnt reed and lumps of daub
    fired red inside (the partly burnt daub of Peiro Signado, section 3)."""
    from .lbk_parts import ruin

    footing_ring(b, atlas, place, rx, ry, 0.75, seed=seed)
    sub = MeshBuilder()
    ruin(
        sub,
        atlas,
        [(-rx * 0.72, -ry * 0.72, rx * 0.72, ry * 0.72)],
        hut_posts(rx * 0.9, ry * 0.9, 8),
        seed=seed + 1,
        heap_height=heap,
    )
    rng = np.random.RandomState(seed)
    for k in range(8):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.3, 0.8)
        _blob(
            sub,
            (rx * r * math.cos(a), ry * r * math.sin(a), heap * 0.4),
            rng.uniform(0.4, 0.7),
            rng.uniform(0.3, 0.5),
            atlas.uv("earth", 0.1, 0.1, 0.6, 0.6),
            seed + 20 + k,
        )
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


# ------------------------------------------------------------------ boats


def dugout(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    length: float = 9.0,
    beam: float = 1.5,
    depth: float = 0.9,
    ribs: int = 3,
    z: float = 0.0,
    seed: int = 0,
    paddles: int = 0,
    half_done: bool = False,
) -> None:
    """A dugout along the local Y (La Marmotta's canoes, section 8, by analogy): a trunk hollowed by fire and
    adze, the inside blackened, transverse ribs left in the wood, blunt raised ends. `half_done`: the inside
    still being burnt out (no ribs, a glowing charred floor, a fire at one end is the caller's)."""
    sub = MeshBuilder()
    ny, nphi = 14, 8
    outer_uv = atlas.uv("split", 0.3, 0.0, 1.0, 1.0)
    inner_uv = atlas.uv("planks", 0.0, 0.0, 1.0, 1.0)  # adzed smooth after the burning-out

    def taper(v: float) -> float:
        return max(0.25, 1 - abs(2 * v - 1) ** 3.2)

    def hull(s: float, t: float, inner: bool = False) -> tuple[float, float, float]:
        y = (t - 0.5) * length
        k = taper(t)
        hw = beam / 2 * k * (0.86 if inner else 1.0)
        d = depth * (0.8 + 0.2 * k) * (0.8 if inner else 1.0)
        phi = math.pi * (s - 0.5)
        rise = 0.25 * abs(2 * t - 1) ** 4  # the ends rise a little
        top = z + depth + rise
        return (
            hw * math.sin(phi),
            y,
            top - d * math.cos(phi) + (0.02 if inner else 0.0),
        )

    sub.grid(hull, nphi, ny, outer_uv, flip=False, smooth=("hull", seed))
    sub.grid(
        lambda s, t: hull(s, t, True),
        nphi,
        ny,
        inner_uv if not half_done else atlas.uv("charred"),
        flip=True,
        smooth=("hull_in", seed),
    )
    # The gunwales: strips joining the outer and inner skins along both sides, and the ends closed.
    for side in (0.0, 1.0):
        for j in range(ny):
            t0, t1 = j / ny, (j + 1) / ny
            _quad(
                sub,
                [hull(side, t0), hull(side, t1), hull(side, t1, True), hull(side, t0, True)],
                atlas.uv("split", 0.0, 0.0, 0.2, 1.0),
                outward_from=hull(0.5, (t0 + t1) / 2),
            )
    for t in (0.0, 1.0):
        ring_out = [hull(i / nphi, t) for i in range(nphi + 1)]
        ring_in = [hull(i / nphi, t, True) for i in range(nphi + 1)]
        for i in range(nphi):
            _quad(
                sub,
                [ring_out[i], ring_out[i + 1], ring_in[i + 1], ring_in[i]],
                atlas.uv("log_ends", 0.1, 0.1, 0.9, 0.9),
                outward_from=(0.0, -(t - 0.5) * length * 3, z + depth),
            )
    if not half_done:
        for k in range(ribs):
            t = (k + 1) / (ribs + 1)
            pts = [hull(i / nphi, t, True) for i in range(nphi + 1)]
            pts = [(p[0] * 0.98, p[1], min(p[2], z + depth * 0.62)) for p in pts]
            su0, sv0, su1, sv1 = atlas.uv("split", 0.3, 0.2, 0.9, 0.6)
            rib_uv = [(su0 + (su1 - su0) * (0.5 + p[0] / beam), sv0 + (sv1 - sv0) * (p[2] - z) / depth) for p in pts]
            for dy in (-0.14, 0.14):
                sub.polygon(
                    [(p[0], p[1] + dy, p[2]) for p in pts],
                    rib_uv,
                    outward_from=(0.0, pts[0][1] - dy * 10, z + depth),
                )
    rng = np.random.RandomState(seed)
    for _ in range(paddles):
        y0 = (rng.uniform(-0.3, 0.3)) * length
        sub.beam(
            (-beam * 0.1, y0, z + depth * 0.7),
            (beam * 0.25, y0 + 2.6, z + depth * 0.8),
            0.05,
            5,
            atlas.uv("planks", 0.0, 0.0, 0.1, 1.0),
        )
        sub.tube(
            [(beam * 0.25, y0 + 2.6, z + depth * 0.8), (beam * 0.3, y0 + 3.6, z + depth * 0.82)],
            [(0.28, 0.04), (0.22, 0.04)],
            6,
            atlas.uv("planks", 0.2, 0.0, 0.5, 1.0),
            cap=atlas.uv("planks", 0.2, 0.0, 0.3, 0.1),
        )
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


def mooring_post(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, height: float = 3.2, z: float = 0.0, seed: int = 0
) -> None:
    """A mooring post topped with a mushroom-shaped bollard (La Marmotta, section 8, by analogy)."""
    b.post((x, y, z - 1.0), height + 1.0, 0.2, 8, atlas.uv("post"), top_radius=0.17, wobble=0.1, seed=seed)
    dome(b, atlas, "split", x, y, 0.42, 0.42, 0.32, seed=seed, z=z + height, sides=10, stacks=3)


# ------------------------------------------------------------------ hurdles


def hurdles(
    b: MeshBuilder,
    atlas: Atlas,
    points: Sequence[tuple[float, float]],
    height: float = 2.6,
    panel: float = 2.6,
    seed: int = 0,
    closed: bool = False,
    gaps: Sequence[int] = (),
) -> None:
    """A fence of hurdles: separate woven panels (rods round upright sails), each lashed to a stake at both
    ends, set a little out of line (a fold or a palisade of hurdles; the fold is a hypothesis, the hurdle
    palisade an Epicardial reading of Mas d'Is, section 3). Panels listed in `gaps` are left out."""
    pts = list(points) + ([points[0]] if closed else [])
    rng = np.random.RandomState(seed)
    k_panel = 0
    for k in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        length = math.hypot(bx - ax, by - ay)
        n = max(1, round(length / panel))
        dx, dy = (bx - ax) / length, (by - ay) / length
        nx, ny = -dy, dx
        for j in range(n):
            skip = k_panel in gaps
            k_panel += 1
            if skip:
                continue
            s0, s1 = j / n, (j + 1) / n
            off = rng.uniform(-0.12, 0.12)
            p0 = (ax + (bx - ax) * s0 + nx * off, ay + (by - ay) * s0 + ny * off)
            p1 = (ax + (bx - ax) * s1 + nx * off, ay + (by - ay) * s1 + ny * off)
            h = height * rng.uniform(0.92, 1.05)
            lean = rng.uniform(-0.1, 0.1)
            for p in (p0, p1):
                stake(b, atlas, p[0] - nx * 0.15, p[1] - ny * 0.15, h + 0.45, 0.1, seed=seed + k_panel * 3)
            u_tiles = max(1, round((length / n) / 2.0))

            def surf(s: float, t: float, p0=p0, p1=p1, h=h, lean=lean, nx=nx, ny=ny) -> tuple[float, float, float]:
                bulge = 0.08 * math.sin(math.pi * s) * (1 - 0.5 * t)
                return (
                    p0[0] + (p1[0] - p0[0]) * s + nx * (bulge + lean * t),
                    p0[1] + (p1[1] - p0[1]) * s + ny * (bulge + lean * t),
                    0.15 + t * (h - 0.15),
                )

            uv = atlas.uv("wattle", 0.0, 0.05, 0.5 * u_tiles, 0.95)
            b.grid(surf, 3, 2, uv)
            b.grid(surf, 3, 2, uv, flip=True)
            # Lashings of withy at the top and bottom of each stake.
            for p in (p0, p1):
                for zz in (0.5, h - 0.3):
                    ring = [
                        (p[0] - nx * 0.15 + 0.16 * math.cos(a), p[1] - ny * 0.15 + 0.16 * math.sin(a), zz)
                        for a in np.linspace(0, 2 * math.pi, 7)[:-1]
                    ]
                    b.tube(ring, [0.035] * 6, 4, atlas.uv("cord"), closed=True)


# ------------------------------------------------------------------ rock


def rock_mass(
    b: MeshBuilder,
    atlas: Atlas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    h: float,
    seed: int = 0,
    z: float = 0.0,
    beds: int | None = None,
    lump: float = 0.16,
    taper: float = 0.45,
    region: str = "limestone",
    sides: int = 16,
    tile: float = 6.0,
    underside: bool = False,
) -> None:
    """A limestone outcrop: a stack of `beds` horizontal beds of rock from `z` up to `z + h`, each an irregular
    slab a little smaller and shifted from the one under it (by `taper` of the radius over the whole height),
    so that the mass reads as bedded karst with ledges and a flat top rather than a smooth lump. The sides
    repeat the texture every `tile` metres; `underside` closes the bottom (an overhang seen from below)."""
    rng = np.random.RandomState(seed)
    nb = beds or max(1, round(h / 1.6))
    rings = []
    for k in range(nb + 1):
        f = k / nb
        shrink = 1 - taper * f**1.4 + (rng.uniform(-0.06, 0.06) if 0 < k < nb else 0.0)
        dx, dy = rng.uniform(-0.08, 0.08) * rx * f, rng.uniform(-0.08, 0.08) * ry * f
        rings.append((z + h * f + (rng.uniform(-0.12, 0.12) * h / nb if 0 < k < nb else 0.0), shrink, dx, dy))
    phase = rng.uniform(0, 6.3)

    def outline(k: int, inset: float = 1.0) -> list[tuple[float, float, float]]:
        zz, shrink, dx, dy = rings[k]
        pts = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            n = float(smooth_noise(math.cos(a + phase) * 1.6 + k * 0.37, math.sin(a + phase) * 1.6, seed=seed))
            n2 = float(smooth_noise(math.cos(a) * 4.0, math.sin(a) * 4.0 + k, seed=seed + 1))
            r = (1 + lump * n + lump * 0.6 * n2) * shrink * inset
            pts.append((cx + dx + rx * r * math.cos(a), cy + dy + ry * r * math.sin(a), zz))
        return pts

    perimeter = math.pi * (rx + ry)
    per_tile = max(1, round(sides / max(1, round(perimeter / tile))))
    u0, v0, u1, v1 = atlas.uv(region)
    for k in range(nb):
        lo = outline(k, 1.0)
        hi = outline(k + 1, 1.0)
        # Each bed: a face from the bed's own outline at its foot up to a slightly smaller outline at its top
        # (the batter), then a ledge inwards to the next bed's foot.
        zz_top = rings[k + 1][0]
        top_of_bed = [(x, y, zz_top) for (x, y, _z) in outline(k, 0.94)]
        bed_v0, bed_v1 = (k % 3) / 3, (k % 3 + 1) / 3
        for i in range(sides):
            j = (i + 1) % sides
            tu0 = (i % per_tile) / per_tile
            tu1 = tu0 + 1 / per_tile
            uv = (u0 + (u1 - u0) * tu0, v0 + (v1 - v0) * bed_v0, u0 + (u1 - u0) * tu1, v0 + (v1 - v0) * bed_v1)
            _quad(b, [lo[i], lo[j], top_of_bed[j], top_of_bed[i]], uv, outward_from=(cx, cy, (lo[i][2] + zz_top) / 2))
            if k + 1 < nb:  # the ledge
                ledge = (u0 + (u1 - u0) * tu0, v0 + (v1 - v0) * 0.9, u0 + (u1 - u0) * tu1, v1)
                _quad(b, [top_of_bed[i], top_of_bed[j], hi[j], hi[i]], ledge, outward_from=(cx, cy, zz_top - 10.0))

    def planar(pts):
        span = 2.2 * max(rx, ry)
        return [
            (
                u0 + (u1 - u0) * min(1.0, max(0.0, 0.5 + (x - cx) / span)),
                v0 + (v1 - v0) * min(1.0, max(0.0, 0.5 + (y - cy) / span)),
            )
            for x, y, _ in pts
        ]

    top = [(x, y, rings[nb][0]) for (x, y, _z) in outline(nb - 1, 0.94)]
    b.polygon(top, planar(top), outward_from=(cx, cy, rings[nb][0] - 10.0))
    if underside:
        bottom = outline(0, 1.0)
        b.polygon(bottom[::-1], planar(bottom[::-1]), outward_from=(cx, cy, z + 10.0))


def boulder(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float, seed: int = 0, z: float = 0.0) -> None:
    rock_mass(b, atlas, x, y, r, r * 0.85, r * 0.8, seed=seed, z=z - r * 0.1, beds=2, lump=0.2, sides=9, tile=r * 4)


def scrub(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float = 1.0, z: float = 0.0, seed: int = 0) -> None:
    """A clump of evergreen scrub (lentisk, kermes oak) on the rock: a dark olive lump."""
    dome(b, atlas, "seaweed", x, y, r, r * 0.9, r * 0.8, seed=seed, z=z - 0.1, lump=0.3, sides=8, stacks=3)


# ------------------------------------------------------------------ pots, baskets, shells


def vessel(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    kind: str = "jar",
    scale: float = 1.0,
    z: float = 0.0,
    seed: int = 0,
) -> None:
    """A Cardial vessel at handling scale (section 6): `jar` globular with a short neck and two lugs, `bottle`
    globular with a long neck, `bowl` deep and open, `cylinder` a cylindrical jar. Round-based, set in the
    ground a little; the mouth dark."""
    profiles = {
        "jar": ([(0.0, 0.0), (0.6, 0.05), (0.95, 0.3), (1.0, 0.5), (0.85, 0.78), (0.6, 0.9), (0.62, 1.0)], 0.5, 0.95),
        "bottle": (
            [(0.0, 0.0), (0.7, 0.05), (1.0, 0.3), (0.9, 0.55), (0.42, 0.72), (0.3, 0.85), (0.33, 1.0)],
            0.5,
            1.15,
        ),
        "bowl": ([(0.0, 0.0), (0.6, 0.06), (0.9, 0.3), (1.0, 0.65), (1.0, 1.0)], 0.6, 0.6),
        "cylinder": ([(0.0, 0.0), (0.75, 0.03), (0.92, 0.15), (0.95, 0.6), (0.9, 1.0)], 0.42, 1.0),
    }
    profile, radius, height = profiles[kind]
    radius *= scale
    height *= scale
    n = len(profile) - 1
    uv = atlas.uv("pot", 0.0, 0.0, 1.0, 1.0)
    rot = seed * 0.7

    def surf(s: float, t: float) -> tuple[float, float, float]:
        k = min(int(t * n), n - 1)
        f = t * n - k
        r = (profile[k][0] * (1 - f) + profile[k + 1][0] * f) * radius
        zz = (profile[k][1] * (1 - f) + profile[k + 1][1] * f) * height
        a = 2 * math.pi * s + rot
        return x + r * math.cos(a), y + r * math.sin(a), z + zz - 0.05

    b.grid(surf, 12, n * 2, uv, smooth=("vessel", seed, round(x, 2), round(y, 2)))
    disc(b, atlas, "dark", x, y, profile[-1][0] * radius * 0.92, z + height - 0.06, 12)
    if kind == "jar":
        for side in (-1, 1):
            a = rot + (0 if side > 0 else math.pi)
            _blob(
                b,
                (x + radius * 0.66 * math.cos(a), y + radius * 0.66 * math.sin(a), z + height * 0.8),
                0.09 * scale,
                0.12 * scale,
                atlas.uv("pot", 0.1, 0.2, 0.3, 0.4),
                seed + side,
            )


def coiled_basket(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    radius: float = 0.55,
    height: float = 0.75,
    fill: str | None = "grain",
    seed: int = 0,
) -> None:
    """A basket of coiled bundles sewn together (La Marmotta, section 6, by analogy), filled to the brim."""

    def surf(s: float, t: float) -> tuple[float, float, float]:
        a = 2 * math.pi * s
        r = radius * (0.72 + 0.28 * math.sin(math.pi * 0.5 * t))
        return x + r * math.cos(a), y + r * math.sin(a), t * height

    b.grid(surf, 12, 3, atlas.uv("mat", 0.0, 0.0, 1.0, 0.6), smooth=("basket", seed, x, y))
    if fill:
        dome(
            b,
            atlas,
            fill,
            x,
            y,
            radius * 0.95,
            radius * 0.95,
            radius * 0.35,
            seed=seed,
            z=height - 0.05,
            sides=10,
            stacks=2,
        )


def shell_heap(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float = 1.2, h: float = 0.6, seed: int = 0) -> None:
    """A heap of empty cockle shells (the midden by a house; pottery tools, section 6)."""
    dome(b, atlas, "shell", x, y, r, r * 0.9, h, seed=seed, lump=0.12)
    stones(b, atlas, x, y, r * 1.1, 10, 0.22, "shell", seed=seed + 1, height=h * 0.5)


def tall_pole(b: MeshBuilder, atlas: Atlas, x: float, y: float, height: float = 12.0, seed: int = 0) -> None:
    """A tall pole with a painted hide on a cross-bar and strings of shell beads (a hypothesis: a sign of the
    hamlet seen from the sea and from afar, as the other civilisations' poles)."""
    b.post(
        (x, y, 0.0),
        height,
        0.22,
        8,
        atlas.uv("post"),
        top_radius=0.14,
        cap=atlas.uv("log_ends"),
        wobble=0.08,
        seed=seed,
    )
    bar = height - 1.4
    log(b, atlas, (x - 1.6, y, bar), (x + 1.6, y, bar), 0.09, seed=seed + 1)
    u0, v0, u1, v1 = atlas.uv("hide", 0.05, 0.05, 0.95, 0.95)

    def skin(s: float, t: float) -> tuple[float, float, float]:
        sway = 0.12 * math.sin(math.pi * t) * (1 + 0.3 * math.sin(math.pi * s * 2 + seed))
        return x - 1.4 + 2.8 * s, y + sway, bar - 0.1 - t * 3.4 * (1 - 0.2 * abs(2 * s - 1))

    b.grid(skin, 5, 4, (u0, v0, u1, v1), smooth=("polehide", seed))
    b.grid(skin, 5, 4, (u0, v0, u1, v1), flip=True, smooth=("polehide_b", seed))
    for sx in (-1.55, 1.55):
        pts = [(x + sx, y + 0.02 * k, bar - 0.45 * k) for k in range(6)]
        b.tube(pts, [0.09] * 6, 5, atlas.uv("shell", 0.0, 0.0, 1.0, 1.0))


def fish_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 4.0, height: float = 3.2, seed: int = 0
) -> None:
    """A drying rack of two forked posts and two poles hung with split fish (fish at La Marmotta, section 5)."""
    from .lbk_parts import rack

    spots = rack(b, atlas, place, width=width, height=height, levels=2, seed=seed)
    for k, (sx, sy, sz) in enumerate(spots):
        b.tube(
            [(sx, sy, sz - 0.05), (sx, sy + 0.02, sz - 0.6), (sx, sy, sz - 1.0)],
            [(0.22, 0.04), (0.26, 0.05), (0.06, 0.03)],
            5,
            atlas.uv("bone", 0.0, 0.0, 1.0, 1.0),
            seed=seed + k,
        )


def ground_mat(b: MeshBuilder, atlas: Atlas, place: Place, width: float, length: float, seed: int = 0) -> None:
    """A mat of coiled esparto laid on the ground (goods, a seat), its edges a little rolled."""

    def surf(s: float, t: float) -> tuple[float, float, float]:
        curl = 0.12 * (max(0.0, abs(2 * s - 1) - 0.8) / 0.2) ** 2
        return place(
            ((s - 0.5) * width, (t - 0.5) * length, 0.05 + curl + 0.02 * float(smooth_noise(s * 3, t * 3, seed=seed)))
        )

    b.grid(surf, 6, 4, atlas.uv("mat", 0.0, 0.0, 1.0, 1.0), smooth=("mat", seed, place.x, place.y))


def awning(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float,
    depth: float,
    front: float = 4.4,
    back: float = 3.4,
    seed: int = 0,
) -> None:
    """A shade of reed laid on poles over four forked posts, sloping to the back (-Y of its frame): the open
    shelters of a hot coast (a hypothesis)."""
    hw, hd = width / 2, depth / 2
    for sx in (-1, 1):
        for sy, h in ((1, front), (-1, back)):
            b.post(
                place((sx * hw, sy * hd, 0.0)),
                h,
                0.15,
                7,
                atlas.uv("post"),
                top_radius=0.12,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + sx + 3 * sy,
            )
        log(
            b,
            atlas,
            place((sx * hw, -hd - 0.4, back + 0.05)),
            place((sx * hw, hd + 0.4, front + 0.05)),
            0.09,
            seed=seed + 10 + sx,
        )

    def roof(s: float, t: float, lift: float = 0.0) -> tuple[float, float, float]:
        y = -hd - 0.6 + t * (depth + 1.2)
        z = back + (front - back) * (y + hd) / depth + 0.2 + lift + 0.06 * float(smooth_noise(s * 4, t * 4, seed=seed))
        return place(((s - 0.5) * (width + 1.0), y, z))

    tiles = max(1, round(width / 4.0))
    thick = 0.4  # a layer of reed bundles, thick enough to read from the game camera
    b.grid(
        lambda s, t: roof(s, t, thick),
        4 * tiles,
        3,
        lambda i, j: _tiled(atlas, "thatch", i, 4, 0.1 + j * 0.25, 0.35 + j * 0.25),
        smooth=("awning", seed),
    )
    b.grid(roof, 4 * tiles, 1, atlas.uv("underside"), flip=True)
    for side in (-1, 1):  # the edges of the reed layer
        t = 0.0 if side < 0 else 1.0
        for i in range(4 * tiles):
            s0, s1 = i / (4 * tiles), (i + 1) / (4 * tiles)
            _quad(
                b,
                [roof(s0, t), roof(s1, t), roof(s1, t, thick), roof(s0, t, thick)],
                atlas.uv("butts", 0.0, 0.0, 0.25, 1.0),
                outward_from=place((0.0, -side * 10.0, front)),
            )
    for s_edge in (0.0, 1.0):  # the ends of the layer
        for j in range(3):
            t0, t1 = j / 3, (j + 1) / 3
            _quad(
                b,
                [roof(s_edge, t0), roof(s_edge, t1), roof(s_edge, t1, thick), roof(s_edge, t0, thick)],
                atlas.uv("butts", 0.3, 0.0, 0.55, 1.0),
                outward_from=place(((0.5 - s_edge) * 10.0 * width, 0.0, front)),
            )
    # A roll of reed bound along the front edge.
    edge = [roof(k / 8, 1.0, thick * 0.6) for k in range(9)]
    b.tube(edge, [0.26] * 9, 7, atlas.uv("ridge"), cap=atlas.uv("ridge", 0.0, 0.0, 0.2, 0.3), seed=seed)


def shed(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float,
    depth: float,
    front: float = 4.4,
    back: float = 3.0,
    seed: int = 0,
    sides: bool = False,
) -> None:
    """A work shed open to the front (+Y of its frame): a reed shade on forked posts (`awning`) with a back
    wall of hurdles and, with `sides`, hurdles at the ends; the reed seen from below is the pale underside of
    the stems, not a black hole."""
    awning(b, atlas, place, width, depth, front=front, back=back, seed=seed)
    hw, hd = width / 2, depth / 2
    wall = [place((-hw, -hd - 0.15, 0.0))[:2], place((hw, -hd - 0.15, 0.0))[:2]]
    hurdles(b, atlas, wall, height=back - 0.3, panel=2.3, seed=seed + 50)
    if sides:
        for sx in (-1, 1):
            hurdles(
                b,
                atlas,
                [place((sx * (hw + 0.15), -hd, 0.0))[:2], place((sx * (hw + 0.15), hd * 0.2, 0.0))[:2]],
                height=back - 0.4,
                panel=2.0,
                seed=seed + 60 + sx,
            )


def goods_mat(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float, length: float, goods: str, seed: int = 0
) -> None:
    """A mat with goods laid on it: `shell` (cockles and strings of beads), `obsidian` cores and blades, `flint`
    pebbles, `jasper` (red), `pots`."""
    ground_mat(b, atlas, place, width, length, seed=seed)
    rng = np.random.RandomState(seed)
    if goods == "pots":
        for k in range(4):
            x, y, _ = place(((k % 2 - 0.5) * width * 0.5, (k // 2 - 0.5) * length * 0.5, 0.0))
            vessel(b, atlas, x, y, ("jar", "bowl", "bottle", "cylinder")[k], scale=0.85, z=0.06, seed=seed + k)
        return
    region = {"shell": "shell", "obsidian": "obsidian", "flint": "flint", "jasper": "ochre"}[goods]
    for k in range(3):
        x, y, _ = place(((rng.uniform(-0.3, 0.3)) * width, (k - 1) * length * 0.3, 0.0))
        stones(b, atlas, x, y, min(width, length) * 0.18, 7, 0.2, region, seed=seed + k, height=0.25)


# ------------------------------------------------------------------ ground


def canvas(h: int, w: int, width: float, depth: float, seed: int, **kwargs) -> ground.Canvas:
    """The trodden ground of a Cardial building: red Mediterranean earth (terra rossa) worn bare, darker than the
    pale roofs and the stone footings, with pale limestone grit and crushed shell in it."""
    c = ground.canvas(h, w, width, depth, seed=seed, **kwargs)
    grey = c.rgb.mean(axis=2, keepdims=True)
    c.rgb = (c.rgb * 0.5 + grey * 0.5) * np.array([0.98, 0.7, 0.56])
    grit = smoothstep(0.88, 0.94, c.noise(0.5, 51))
    c.rgb = mix(c.rgb, hex_rgb("#CFC6B2"), grit[..., None] * 0.55)
    c.height = c.height + grit * 1.2
    return c


def sandy(c: ground.Canvas, spots: Sequence[tuple[float, float, float]], strength: float = 0.8) -> None:
    """Beach sand washed over the ground round (x, y, radius)."""
    ground.stain(c, spots, "#BFAE88", strength)


def shells(c: ground.Canvas, spots: Sequence[tuple[float, float, float]]) -> None:
    """A scatter of broken white shell round (x, y, radius)."""
    ground.debris(c, spots, colour="#E8E0CE", density=0.86)


def ochre_stain(c: ground.Canvas, spots: Sequence[tuple[float, float, float]], strength: float = 0.5) -> None:
    ground.stain(c, spots, "#8E3420", strength)


__all__ = [
    "HANDLE",
    "Place",
    "boulder",
    "canvas",
    "coiled_basket",
    "dugout",
    "fish_rack",
    "footing_ring",
    "hurdles",
    "hut_posts",
    "mooring_post",
    "ochre_stain",
    "oval_hut",
    "oval_ruin",
    "rock_mass",
    "sandy",
    "shell_heap",
    "shells",
    "tall_pole",
    "vessel",
]
