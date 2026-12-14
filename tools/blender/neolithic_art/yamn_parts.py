"""Parts of the Yamnaya buildings, at game scale, on the Yamnaya atlas (`yamn_atlas`).

Scale as for every building of the mod (docs/DEVELOPER_GUIDE.md, section Art): units are 3.8 m tall,
heights 1.5 to 2 times the real ones, things people handle (pots, bones, wagons) about 2.2 times.
Axes as in `geometry.py`: X across, Y towards the front (+Y), Z up, metres, ground at z = 0.

What is attested and what is not (docs/research/yamnaya.md; docs/civs/yamnaya.md, section 13): reed mats
painted in red, white and black bands (sections 6 and 9), pit-houses at Mikhailovka II (section 3), stone walls
and stone foundations at Mikhailovka III (section 3), wagons of planks on solid wheels (section 6), ochre, copper
cast in two-piece moulds, ore mortars, stone hammers and crucibles (sections 5 and 6), cattle bones in the
thousands (section 3), stelae (section 9). The shape of the tent, the poles hung with skulls and hides, the
screens and awnings are hypotheses.
"""

from __future__ import annotations

import itertools
import math
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from . import lbk_ground as ground
from .camps import Place, _blob
from .geometry import MeshBuilder, smooth_noise
from .lbk_parts import disc, dome, log, stake
from .parts import GabledRoof, gable_end, gabled_roof
from .texture import Atlas, hex_rgb, mix, smoothstep


HANDLE = 2.2


def _vehicles():
    tools = str(Path(__file__).resolve().parents[2])
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import build_vehicles

    return build_vehicles


# ------------------------------------------------------------------ the mat tent


def mat_tent(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    radius: float = 4.0,
    height: float = 6.0,
    seed: int = 0,
    door: float = 0.0,
) -> None:
    """A round tent of bent poles under reed mats and hides (shape: a hypothesis, docs/civs/yamnaya.md H2).

    A low wall of plain mats lashed round the frame, a broad band of painted mat above it (red, white and black
    stripes with the owner's colour in the middle), hides over the crown round a smoke hole, the poles sticking
    out at the top, cords round the wall and to pegs. The door (towards `door`, radians in the tent's frame from
    +Y) is a gap with a painted hide rolled up above it; the dark inside shows through."""
    sub = MeshBuilder()
    wall_h = height * 0.42
    cols = 18
    door_half = math.asin(min(1.6 / radius, 0.9))

    def shell(theta: float, t: float, scale: float = 1.0) -> tuple[float, float, float]:
        """t = 0 at the foot, 1 at the crown: a near-vertical wall to t = 0.4, then a dome."""
        lump = 1 + 0.035 * float(smooth_noise(math.cos(theta) * 2 + seed, math.sin(theta) * 2 + t * 3, seed=seed))
        if t <= 0.4:
            r = radius * (1.04 - 0.08 * t / 0.4)
            z = wall_h * t / 0.4
        else:
            a = (t - 0.4) / 0.6 * math.pi / 2 * 0.92
            r = radius * 0.96 * math.cos(a)
            z = wall_h + (height - wall_h) * math.sin(a)
        r *= lump * scale
        return (r * math.sin(theta), r * math.cos(theta), z * scale)

    def in_door(theta: float, t: float) -> bool:
        d = math.atan2(math.sin(theta - door), math.cos(theta - door))
        return abs(d) < door_half and t < 0.48

    courses = [  # (t0, t1, region, v0, v1)
        (0.0, 0.16, "mat_plain", 0.0, 1.0),
        (0.16, 0.42, "mat", 0.0, 1.0),
        (0.42, 0.62, "mat_plain", 0.0, 1.0),
        (0.62, 0.8, "hide", 0.0, 1.0),
        (0.8, 0.95, "hide", 0.0, 1.0),
    ]
    for c, (t0, t1, region, v0, v1) in enumerate(courses):
        rows = 2 if t1 - t0 > 0.15 else 1
        for i in range(cols):
            th0, th1 = 2 * math.pi * i / cols, 2 * math.pi * (i + 1) / cols
            for j in range(rows):
                ta, tb = t0 + (t1 - t0) * j / rows, t0 + (t1 - t0) * (j + 1) / rows
                if in_door((th0 + th1) / 2, (ta + tb) / 2):
                    continue
                k = i % 6
                u0, u1 = k / 6, (k + 1) / 6
                uv = atlas.uv(region, u0, v0 + (v1 - v0) * j / rows, u1, v0 + (v1 - v0) * (j + 1) / rows)
                pts = [shell(th0, ta), shell(th1, ta), shell(th1, tb), shell(th0, tb)]
                sub.polygon(
                    pts,
                    [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])],
                    smooth=("tent", seed, c),
                    outward_from=(0.0, 0.0, wall_h * 0.6),
                )
    # Inside, dark, seen through the door.
    sub.grid(
        lambda s, t: shell(2 * math.pi * s, t * 0.95, 0.97),
        cols,
        6,
        atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
        smooth=("tent_in", seed),
        flip=True,
    )
    # The smoke hole: a dark ring at the crown, poles crossing above it.
    disc(sub, atlas, "dark", 0.0, 0.0, radius * 0.16, shell(0, 0.95)[2] + 0.02, 10)
    rng = np.random.RandomState(seed)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.2, 0.2)
        p0 = shell(a, 0.86)
        p1 = (0.35 * math.sin(a + math.pi), 0.35 * math.cos(a + math.pi), height + 0.9 + rng.uniform(0, 0.5))
        sub.beam(p0, p1, 0.07, 5, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=seed + k)
    # Cords round the wall and down to pegs.
    for t in (0.17, 0.41):
        ring = [shell(2 * math.pi * k / 24, t, 1.012) for k in range(24)]
        sub.tube(ring, [0.04] * 24, 4, atlas.uv("cord"), closed=True)
    for k in range(6):
        a = door + math.pi / 6 + 2 * math.pi * k / 6
        p0 = shell(a, 0.6, 1.0)
        peg = (math.sin(a) * radius * 1.45, math.cos(a) * radius * 1.45, 0.0)
        sub.tube([p0, peg], [0.03, 0.03], 4, atlas.uv("cord"))
        stake(sub, atlas, peg[0], peg[1], 0.5, 0.07, seed=seed + 20 + k)
    # The door: two posts, a lintel, a painted hide rolled up over it and one side hanging.
    dx, dy = math.sin(door), math.cos(door)
    tx, ty = math.cos(door), -math.sin(door)
    r0 = radius * 1.02
    dw, dh = radius * math.sin(door_half) * 0.95, shell(0, 0.47)[2]
    for sgn in (-1, 1):
        sub.post(
            (dx * r0 + sgn * tx * dw, dy * r0 + sgn * ty * dw, 0.0),
            dh + 0.2,
            0.1,
            6,
            atlas.uv("post"),
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + 30 + sgn,
        )
    sub.beam(
        (dx * r0 - tx * (dw + 0.3), dy * r0 - ty * (dw + 0.3), dh + 0.1),
        (dx * r0 + tx * (dw + 0.3), dy * r0 + ty * (dw + 0.3), dh + 0.1),
        0.08,
        6,
        atlas.uv("post"),
    )
    sub.beam(
        (dx * (r0 + 0.2) - tx * dw, dy * (r0 + 0.2) - ty * dw, dh + 0.35),
        (dx * (r0 + 0.2) + tx * dw, dy * (r0 + 0.2) + ty * dw, dh + 0.35),
        0.32,
        10,
        atlas.uv("hide_paint", 0.05, 0.2, 0.95, 0.8),
        cap=atlas.uv("hide"),
    )

    def curtain(s: float, t: float) -> tuple[float, float, float]:
        off = -dw + s * dw * 0.9
        sag = 0.12 * math.sin(math.pi * s) * (1 - t)
        return (dx * (r0 + 0.15 + sag) + tx * off, dy * (r0 + 0.15 + sag) + ty * off, dh * (1 - t * 0.98))

    sub.grid(curtain, 3, 3, atlas.uv("hide_paint", 0.05, 0.05, 0.55, 0.95), smooth=("curtain", seed))
    sub.grid(curtain, 3, 3, atlas.uv("hide", 0.1, 0.1, 0.5, 0.9), flip=True, smooth=("curtain_b", seed))
    # Stones weighing the mats at the foot.
    for i in range(cols):
        theta = 2 * math.pi * (i + 0.5) / cols
        if in_door(theta, 0.0):
            continue
        x, y, _ = shell(theta, 0.0, 1.06)
        _blob(sub, (x, y, 0.0), 0.28, 0.22, atlas.uv("stones"), seed + 40 + i)
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


# ------------------------------------------------------------------ earthworks, roofs


def bank_ring(
    b: MeshBuilder,
    atlas: Atlas,
    cx: float,
    cy: float,
    half_x: float,
    half_y: float,
    width: float,
    height: float,
    region: str = "turf",
    gap: float = 0.0,
    seed: int = 0,
    corner: float = 4.0,
) -> None:
    """A bank of earth round a rounded rectangle (superellipse of exponent `corner`), cut by a gap of `gap`
    radians round +Y (the front)."""
    n_s = 48
    start, end = (gap / 2, 2 * math.pi - gap / 2) if gap else (0.0, 2 * math.pi)

    def path(a: float) -> tuple[float, float, float, float]:
        c, s = math.sin(a), math.cos(a)  # a = 0 at +Y
        e = 2.0 / corner
        x = half_x * math.copysign(abs(c) ** e, c)
        y = half_y * math.copysign(abs(s) ** e, s)
        # Outward normal, numerically.
        da = 1e-3
        c2, s2 = math.sin(a + da), math.cos(a + da)
        x2 = half_x * math.copysign(abs(c2) ** e, c2)
        y2 = half_y * math.copysign(abs(s2) ** e, s2)
        tx, ty = x2 - x, y2 - y
        ln = math.hypot(tx, ty) or 1.0
        return cx + x, cy + y, ty / ln, -tx / ln

    def surf(s: float, t: float) -> tuple[float, float, float]:
        a = start + (end - start) * s
        x, y, nx, ny = path(a)
        d = (t - 0.5) * width
        lump = 1 + 0.12 * float(smooth_noise(x * 0.5, y * 0.5, seed=seed))
        ends = 1.0 if not gap else min(1.0, min(s, 1 - s) * 12)
        z = height * lump * max(0.0, math.sin(math.pi * t)) ** 0.7 * ends
        return x + nx * d, y + ny * d, z

    b.grid(
        surf,
        n_s,
        6,
        lambda i, j: atlas.uv(region, (i % 6) / 6, j / 6, (i % 6 + 1) / 6, (j + 1) / 6),
        smooth=("bank", seed, cx, cy),
        flip=True,
    )


def turf_patch(b: MeshBuilder, atlas: Atlas, x: float, y: float, rx: float, ry: float, h: float, seed: int = 0) -> None:
    """A low hump of steppe sod."""
    dome(b, atlas, "turf", x, y, rx, ry, h, seed=seed, lump=0.1, sides=12, stacks=3)


# ------------------------------------------------------------------ poles, screens, racks


def ox_skull(b: MeshBuilder, atlas: Atlas, at: Sequence[float], facing: float = 0.0, scale: float = 1.0, seed: int = 0):
    """A cattle skull with its horn cores: a long face, a broad brow, horns curving out and up (handling scale)."""
    x, y, z = at
    s = scale * HANDLE * 0.5
    fx, fy = math.sin(facing), math.cos(facing)
    tx, ty = math.cos(facing), -math.sin(facing)
    bone = atlas.uv("bone")
    b.tube(
        [
            (x, y, z + 0.1 * s),
            (x + fx * 0.25 * s, y + fy * 0.25 * s, z - 0.25 * s),
            (x + fx * 0.35 * s, y + fy * 0.35 * s, z - 0.65 * s),
        ],
        [(0.32 * s, 0.2 * s), (0.22 * s, 0.17 * s), (0.12 * s, 0.1 * s)],
        8,
        bone,
        up=(fx, fy, 0.0),
        cap=bone,
    )
    for sgn in (-1, 1):
        pts = [
            (x + sgn * tx * 0.25 * s, y + sgn * ty * 0.25 * s, z + 0.12 * s),
            (x + sgn * tx * 0.6 * s, y + sgn * ty * 0.6 * s, z + 0.15 * s),
            (x + sgn * tx * 0.85 * s - fx * 0.1 * s, y + sgn * ty * 0.85 * s - fy * 0.1 * s, z + 0.45 * s),
        ]
        b.tube(pts, [0.09 * s, 0.07 * s, 0.03 * s], 6, bone, seed=seed)


def standard_pole(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    height: float,
    seed: int = 0,
    skulls: int = 1,
    hide: bool = True,
    facing: float = 0.0,
) -> None:
    """A tall pole with ox skulls lashed near its top and a painted hide hung from a cross-bar (a hypothesis:
    seen from afar, it marks the camp and carries the owner's colour)."""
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
    for k in range(skulls):
        a = facing + k * 2 * math.pi / max(skulls, 1)
        z = height - 1.1 - k * 1.8
        ox_skull(b, atlas, (x + 0.34 * math.sin(a), y + 0.34 * math.cos(a), z), facing=a, scale=1.5, seed=seed + k)
    if hide:
        fx, fy = math.sin(facing + math.pi / 2), math.cos(facing + math.pi / 2)
        zb = height - 2.8 - 1.8 * max(skulls - 1, 0)
        w = 3.6
        b.beam((x - fx * w / 2, y - fy * w / 2, zb), (x + fx * w / 2, y + fy * w / 2, zb), 0.07, 6, atlas.uv("post"))
        nx, ny = math.sin(facing), math.cos(facing)

        def skin(s: float, t: float, side: float = 1.0) -> tuple[float, float, float]:
            off = (s - 0.5) * w * (1 - 0.2 * t)
            sway = 0.12 * math.sin(math.pi * s) * t + 0.05 * float(smooth_noise(s * 3, t * 2, seed=seed))
            return (x + fx * off + nx * (0.12 + sway) * side, y + fy * off + ny * (0.12 + sway) * side, zb - t * 4.6)

        b.grid(skin, 4, 4, atlas.uv("hide_paint", 0.05, 0.02, 0.95, 0.98), smooth=("std", seed), flip=True)
        b.grid(skin, 4, 4, atlas.uv("hide_paint", 0.05, 0.02, 0.95, 0.98), smooth=("std_b", seed))


def mat_screen(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float = 5.0,
    height: float = 3.6,
    painted: bool = True,
    seed: int = 0,
) -> None:
    """A reed mat hung between poles as a windbreak or screen, sagging a little, both faces textured."""
    region = "mat" if painted else "mat_plain"
    n = max(2, round(width / 2.5) + 1)
    for k in range(n):
        px = -width / 2 + width * k / (n - 1)
        b.post(place((px, 0.0, 0.0)), height + 0.4, 0.09, 6, atlas.uv("post"), cap=atlas.uv("log_ends"), seed=seed + k)

    def mat(s: float, t: float) -> tuple[float, float, float]:
        sag = 0.15 * math.sin(math.pi * ((s * (n - 1)) % 1.0)) + 0.06 * float(smooth_noise(s * 4, t * 2, seed=seed))
        return place((-width / 2 + s * width, sag, 0.25 + t * (height - 0.25)))

    cells = (n - 1) * 3
    b.grid(
        mat,
        cells,
        2,
        lambda i, j: atlas.uv(region, (i % 3) / 3, j / 2, (i % 3 + 1) / 3, (j + 1) / 2),
        smooth=("scr", seed),
    )
    b.grid(
        mat,
        cells,
        2,
        lambda i, j: atlas.uv(region, (i % 3) / 3, j / 2, (i % 3 + 1) / 3, (j + 1) / 2),
        flip=True,
        smooth=("scr_b", seed),
    )
    b.beam(place((-width / 2 - 0.2, 0.0, height)), place((width / 2 + 0.2, 0.0, height)), 0.06, 5, atlas.uv("post"))


def awning(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float,
    depth: float,
    front: float = 5.0,
    back: float = 3.2,
    region: str = "mat_plain",
    seed: int = 0,
) -> None:
    """A sloping roof of mats (or hides) on four forked posts, open on every side: shade over a work place."""
    for sx in (-1, 1):
        for sy, hgt in ((1, front), (-1, back)):
            b.post(
                place((sx * width / 2, sy * depth / 2, 0.0)),
                hgt,
                0.13,
                7,
                atlas.uv("post"),
                top_radius=0.1,
                cap=atlas.uv("log_ends"),
                wobble=0.1,
                seed=seed + 3 * sx + sy,
            )
        b.beam(
            place((sx * width / 2, depth / 2 + 0.2, front)),
            place((sx * width / 2, -depth / 2 - 0.2, back)),
            0.09,
            6,
            atlas.uv("post"),
        )

    def roof(s: float, t: float) -> tuple[float, float, float]:
        y = depth / 2 + 0.4 - t * (depth + 0.8)
        z = front + 0.12 - t * (front - back) - 0.18 * math.sin(math.pi * t) * math.sin(math.pi * s) * 0
        sag = 0.12 * math.sin(math.pi * ((s * 2) % 1.0))
        return place(
            (-width / 2 - 0.4 + s * (width + 0.8), y, z - sag + 0.04 * float(smooth_noise(s * 5, t * 3, seed=seed)))
        )

    cells = max(3, round(width / 1.5))
    uv = lambda i, j: atlas.uv(region, (i % 4) / 4, j / 3, (i % 4 + 1) / 4, (j + 1) / 3)  # noqa: E731
    b.grid(roof, cells, 3, uv, smooth=("awn", seed))
    b.grid(roof, cells, 3, uv, flip=True, smooth=("awn_b", seed))


def hide_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 3.6, height: float = 3.4, seed: int = 0
) -> None:
    """Two forked posts and a bar with hides drying over it, both faces of each hide."""
    for sx in (-1, 1):
        b.post(
            place((sx * width / 2, 0.0, 0.0)),
            height,
            0.1,
            6,
            atlas.uv("post"),
            top_radius=0.08,
            cap=atlas.uv("log_ends"),
            seed=seed + sx,
        )
    b.beam(
        place((-width / 2 - 0.3, 0.0, height - 0.1)),
        place((width / 2 + 0.3, 0.0, height - 0.1)),
        0.06,
        5,
        atlas.uv("post"),
    )
    for k, (cx, region, drop) in enumerate(((-width / 4, "hide", 2.2), (width / 4, "fleece", 1.8))):
        for side in (-1, 1):

            def skin(s: float, t: float, cx=cx, side=side, drop=drop) -> tuple[float, float, float]:
                return place(
                    (
                        (cx + (s - 0.5) * width * 0.45),
                        side * (0.05 + 0.22 * t),
                        height - 0.1 - t * drop * (1 - 0.3 * abs(2 * s - 1)),
                    )
                )

            b.grid(skin, 3, 3, atlas.uv(region, 0.05, 0.05, 0.95, 0.95), flip=side < 0, smooth=("hr", seed, k, side))
            b.grid(skin, 3, 3, atlas.uv(region, 0.05, 0.05, 0.95, 0.95), flip=side > 0, smooth=("hrb", seed, k, side))


def spit(b: MeshBuilder, atlas: Atlas, place: Place, length: float = 3.6, height: float = 2.2, seed: int = 0) -> None:
    """A roasting spit on two forked uprights over a fire, a joint of beef on it."""
    for sx in (-1, 1):
        p0 = place((sx * length / 2, 0.0, 0.0))
        b.beam(
            p0, place((sx * length / 2 * 0.95, 0.25, height + 0.3)), 0.08, 6, atlas.uv("post"), cap=atlas.uv("log_ends")
        )
        b.beam(
            p0,
            place((sx * length / 2 * 0.95, -0.25, height + 0.3)),
            0.08,
            6,
            atlas.uv("post"),
            cap=atlas.uv("log_ends"),
        )
    b.beam(place((-length / 2 - 0.4, 0.0, height)), place((length / 2 + 0.4, 0.0, height)), 0.05, 5, atlas.uv("post"))
    b.tube(
        [
            place((-0.8, 0.0, height)),
            place((-0.2, 0.0, height + 0.05)),
            place((0.5, 0.0, height)),
            place((0.9, 0.0, height - 0.05)),
        ],
        [(0.28, 0.25), (0.48, 0.42), (0.45, 0.4), (0.2, 0.18)],
        8,
        atlas.uv("meat"),
        cap=atlas.uv("meat"),
        seed=seed,
    )


def bone_heap(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float, height: float, seed: int = 0) -> None:
    """A heap of cattle bones (research section 3: Mikhailovka's 52,542 bones, read as feasting): a mound of
    earth and bone, long bones and skulls piled on it."""
    dome(b, atlas, "earth", x, y, r, r * 0.85, height * 0.55, seed=seed, lump=0.15, sides=12, stacks=3)
    rng = np.random.RandomState(seed)
    for k in range(int(r * 6)):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 0.85))
        z = height * 0.55 * (1 - (d / r) ** 2) + 0.05
        px, py = x + d * math.cos(a), y + d * math.sin(a)
        ang = rng.uniform(0, math.pi)
        ln = rng.uniform(0.6, 1.1) * HANDLE * 0.5
        p0 = (px - ln * math.cos(ang), py - ln * math.sin(ang), z + rng.uniform(0, 0.3))
        p1 = (px + ln * math.cos(ang), py + ln * math.sin(ang), z + rng.uniform(0, 0.3))
        b.beam(p0, p1, 0.07, 5, atlas.uv("bone"), cap=atlas.uv("bone"))
        for p in (p0, p1):
            _blob(b, (p[0], p[1], p[2] - 0.1), 0.14, 0.18, atlas.uv("bone"), seed + 100 + k)
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi)
        d = r * rng.uniform(0.1, 0.7)
        z = height * 0.55 * (1 - (d / r) ** 2) + 0.4
        ox_skull(
            b,
            atlas,
            (x + d * math.cos(a), y + d * math.sin(a), z),
            facing=rng.uniform(0, 2 * math.pi),
            scale=0.9,
            seed=seed + k,
        )


def ground_mat(b: MeshBuilder, atlas: Atlas, place: Place, width: float, length: float, painted: bool = False) -> None:
    """A mat laid flat on the ground (to sit on, to lay goods out)."""
    region = "mat" if painted else "mat_plain"
    pts = [
        place((-width / 2, -length / 2, 0.06)),
        place((width / 2, -length / 2, 0.06)),
        place((width / 2, length / 2, 0.06)),
        place((-width / 2, length / 2, 0.06)),
    ]
    u0, v0, u1, v1 = atlas.uv(region, 0.0, 0.0, 0.5, 1.0)
    b.polygon(pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], outward_from=(place.x, place.y, -1.0))


def egg_pot(b: MeshBuilder, atlas: Atlas, x: float, y: float, scale: float = 1.0, z: float = 0.0) -> None:
    """An egg-shaped, round-bottomed Yamnaya pot with cord impressions under the rim (research section 6)."""
    _vehicles().pot(b, atlas, (x, y, z), 0.85 * scale * 1.2, 0.36 * scale * 1.2, "yamn_pot", egg=True)


def hide_bundle(
    b: MeshBuilder, atlas: Atlas, centre: Sequence[float], size: Sequence[float], seed: int, region: str = "hide"
):
    _vehicles().bundle(b, atlas, tuple(centre), tuple(size), seed=seed, region=region)


# ------------------------------------------------------------------ the wagon at rest


def wagon(b: MeshBuilder, atlas: Atlas, place: Place, load: str = "tilt", pole: str = "down") -> None:
    """A Yamnaya wagon standing unyoked (the model of tools/build_vehicles.py, its body, wheels and pole as one
    static mesh): `load` "tilt" (the mat tilt), "ox" (mats, bundles and pots), "trade" (bundled hides);
    `pole` "down" (resting on the ground ahead) or "up" (propped on a forked stick)."""
    v = _vehicles()
    sub = v.wagon_body(atlas, load)
    for _bone, (x, y, outer) in v.WHEELS.items():
        v.wheel(sub, atlas, (x, y, v.WHEEL_R), v.WHEEL_R, outer)
    root = (0.0, v.FRONT_AXLE - 0.1, v.WHEEL_R + 0.05)
    oak = atlas.uv("oak")
    tip = (0.0, v.FRONT_AXLE - 5.2, 0.12) if pole == "down" else (0.0, v.FRONT_AXLE - 4.8, 1.7)
    sub.beam(root, tip, 0.11, 8, oak, end_radius=0.08, cap=atlas.uv("end_grain"))
    for x in (-0.45, 0.45):
        sub.beam(
            (x, v.FRONT_AXLE, v.WHEEL_R + 0.02),
            (0.0, v.FRONT_AXLE - 1.6, v.WHEEL_R - 0.05 if pole == "down" else v.WHEEL_R + 0.25),
            0.07,
            6,
            oak,
        )
    if pole == "up":
        sub.beam((-0.3, tip[1] + 0.2, 0.0), (0.0, tip[1], tip[2]), 0.05, 5, oak)
        sub.beam((0.3, tip[1] + 0.2, 0.0), (0.0, tip[1], tip[2]), 0.05, 5, oak)
    # The wagon is authored with its front towards -Y: turn it so that `place.angle` 0 faces +Y like a building.
    sub.rotate_z(math.pi + place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


# ------------------------------------------------------------------ stone


def drystone_wall(
    b: MeshBuilder,
    atlas: Atlas,
    points: Sequence[tuple[float, float]],
    height: float,
    thickness: float,
    closed: bool = False,
    seed: int = 0,
) -> None:
    """A dry-stone wall along a polyline: both faces battered (narrower at the top), a rough top of slabs, ends
    closed. Course heights follow the `drystone` region, which repeats every 6 m along the wall."""
    pts = list(points) + ([points[0]] if closed else [])
    for k in range(len(pts) - 1):
        # Joints: extend each segment by half the thickness so that corners close.
        ext = thickness / 2 if closed or 0 < k < len(pts) - 2 else 0.0
        ends = (k == 0 and not closed, k == len(pts) - 2 and not closed)
        _wall_segment(b, atlas, pts[k], pts[k + 1], height, thickness, ext, ends, seed, k)


def _wall_segment(b, atlas, start, end, height, thickness, ext, ends, seed, k) -> None:
    """One straight length of `drystone_wall`; `ends` (start, end) close an open end with a face."""
    top_t = thickness * 0.7
    (ax, ay), (bx, by) = start, end
    ln = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / ln, (by - ay) / ln
    nx, ny = dy, -dx
    tiles = max(1, round(ln / 6.0))
    a0 = (ax - dx * ext, ay - dy * ext)
    b0 = (bx + dx * ext, by + dy * ext)

    def top_z(s: float) -> float:
        return height * (1 + 0.06 * float(smooth_noise(s * ln * 0.4, k, seed=seed)))

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        u0 = (i % 4) / 4
        return atlas.uv("drystone", u0, j / 3, u0 + 1 / 4, (j + 1) / 3)

    for side in (-1, 1):

        def face(s: float, t: float, side=side) -> tuple[float, float, float]:
            half = thickness / 2 + (top_t - thickness) / 2 * t
            bump = 0.06 * float(smooth_noise(s * ln * 0.8, t * 3, seed=seed + side))
            x = a0[0] + (b0[0] - a0[0]) * s + nx * side * (half + bump)
            y = a0[1] + (b0[1] - a0[1]) * s + ny * side * (half + bump)
            return x, y, top_z(s) * t

        b.grid(face, tiles * 4, 3, uv, flip=side > 0, smooth=None)

    def top(s: float, t: float) -> tuple[float, float, float]:
        x = a0[0] + (b0[0] - a0[0]) * s + nx * (t - 0.5) * top_t
        y = a0[1] + (b0[1] - a0[1]) * s + ny * (t - 0.5) * top_t
        return x, y, top_z(s) + 0.08 * math.sin(math.pi * t)

    b.grid(top, tiles * 4, 1, lambda i, _j: atlas.uv("drystone", (i % 4) / 4, 0.35, (i % 4 + 1) / 4, 0.5), flip=True)
    for closes, (ex, ey), sgn, s in ((ends[0], a0, -1, 0.0), (ends[1], b0, 1, 1.0)):
        if not closes:
            continue
        quad = [
            (ex - nx * thickness / 2, ey - ny * thickness / 2, 0.0),
            (ex + nx * thickness / 2, ey + ny * thickness / 2, 0.0),
            (ex + nx * top_t / 2, ey + ny * top_t / 2, top_z(s)),
            (ex - nx * top_t / 2, ey - ny * top_t / 2, top_z(s)),
        ]
        u0, v0, u1, v1 = atlas.uv("drystone", 0.0, 0.0, 0.15, 1.0)
        b.polygon(
            quad, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], outward_from=(ex - sgn * dx, ey - sgn * dy, height / 2)
        )


def slab(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    w: float,
    d: float,
    h: float,
    angle: float = 0.0,
    region: str = "limestone",
    z: float = 0.0,
):
    """A roughly squared block of stone (an anvil, a step, a quern-like slab)."""
    place = Place(x, y, angle)
    sub = MeshBuilder()
    sub.box((-w / 2, -d / 2, z), (w / 2, d / 2, z + h), atlas.uv(region))
    sub.rotate_z(angle)
    sub.translate((x, y, 0.0))
    del place
    b.extend(sub)


def heap(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    r: float,
    h: float,
    region: str,
    count: int,
    size: float,
    seed: int = 0,
):
    """A heap of lumps (ore, charcoal, stones) on a low dome of the same stuff."""
    dome(b, atlas, region, x, y, r, r * 0.9, h * 0.6, seed=seed, lump=0.18, sides=10, stacks=3)
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 0.9))
        z = h * 0.6 * (1 - (d / r) ** 2) * rng.uniform(0.6, 1.0)
        s = size * rng.uniform(0.7, 1.3)
        _blob(
            b,
            (x + d * math.cos(a), y + d * math.sin(a), z),
            s,
            s * 0.8,
            atlas.uv(region),
            seed + k,
            squash=rng.uniform(0.7, 1.2),
            sides=6,
            stacks=2,
        )


def log_pile(
    b: MeshBuilder, atlas: Atlas, place: Place, length: float = 3.4, count: int = 9, radius: float = 0.22, seed: int = 0
):
    """Brushwood and poles from the valley woods, leaning together in a cone (fuel is scarce on the steppe)."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a = 2 * math.pi * k / count + rng.uniform(-0.15, 0.15)
        r = length * 0.35
        p0 = place((r * math.cos(a), r * math.sin(a), 0.0))
        p1 = place((0.1 * math.cos(a + 2), 0.1 * math.sin(a + 2), length * rng.uniform(0.8, 1.0)))
        log(b, atlas, p0, p1, radius * rng.uniform(0.7, 1.1), seed=seed + k)


# ------------------------------------------------------------------ ground


def steppe_canvas(h: int, w: int, width: float, depth: float, seed: int, **kwargs) -> ground.Canvas:
    """The trodden ground of a camp: black steppe earth worn bare, darker and greyer than the loess of the Linear
    Pottery villages, tufts of dry grass and trampled dung at the edge."""
    c = ground.canvas(h, w, width, depth, seed=seed, **kwargs)
    grey = c.rgb.mean(axis=2, keepdims=True)
    c.rgb = (c.rgb * 0.45 + grey * 0.55) * np.array([0.78, 0.72, 0.64])
    tufts = smoothstep(0.62, 0.78, c.noise(1.0, 41)) * smoothstep(0.2, 0.7, c.noise(2.2, 42))
    c.rgb = mix(c.rgb, hex_rgb("#8C8550"), tufts[..., None] * 0.55)
    dung = smoothstep(0.86, 0.92, c.noise(0.8, 43))
    c.rgb = mix(c.rgb, hex_rgb("#3B2E22"), dung[..., None] * 0.6)
    c.height = c.height + tufts * 1.5
    return c


def ruts(c: ground.Canvas, points: Sequence[tuple[float, float]], gauge: float = 3.6, width: float = 0.5) -> None:
    """Wheel ruts along a polyline: two dark grooves a wagon's gauge apart, with pale ridges beside them."""
    groove = np.zeros_like(c.x)
    for (ax, ay), (bx, by) in itertools.pairwise(points):
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        t = np.clip((c.x - ax) * dx + (c.y - ay) * dy, 0, ln)
        px, py = ax + dx * t, ay + dy * t
        side = (c.x - px) * dy - (c.y - py) * dx
        along = np.hypot(c.x - px - side * dy, c.y - py + side * dx)
        on = smoothstep(0.3, 0.0, along)
        for g in (-gauge / 2, gauge / 2):
            groove = np.maximum(groove, smoothstep(width, width * 0.3, np.abs(side - g)) * on)
    wob = c.noise(2.0, 51)
    c.rgb = mix(c.rgb, hex_rgb("#2C241C"), (groove * (0.6 + 0.3 * wob))[..., None])
    c.height = c.height - groove * 4.0
    c.alpha = np.maximum(c.alpha, groove * 0.9)


# ------------------------------------------------------------------ the pit-house


def pit_roof(hx: float, hy: float, bank_w: float, ridge: float, seed: int = 0) -> GabledRoof:
    return GabledRoof(
        ridge_z=ridge,
        eave_x=hx + bank_w * 0.45,
        half_length=hy + 0.9,
        wall_half_length=hy + 0.2,
        wall_x=hx,
        pitch_deg=math.degrees(math.atan((ridge - 1.1) / (hx + bank_w * 0.45))),
        thickness=0.5,
        cells_y=max(8, round(hy * 1.4)),
        cells_x=7,
        tiles=2,
        ridge_width=0.7,
        seed=seed,
    )


def pit_house(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    hx: float = 4.3,
    hy: float = 5.2,
    bank_w: float = 2.2,
    bank_h: float = 1.35,
    ridge: float = 7.6,
    seed: int = 860,
) -> None:
    """A pit-house (Mikhailovka II, research section 3; plan and roof reconstructed): a sunken floor of half
    sizes (hx, hy) behind a bank of turf, a reed roof from the bank to the ridge with sods on its lower courses,
    a plank gable at the front (+Y) with a door hide in the owner's colour and steps down, wattle at the back."""
    sub = MeshBuilder()
    roof = pit_roof(hx, hy, bank_w, ridge, seed + 1)
    bank_ring(sub, atlas, 0.0, 0.0, hx + bank_w / 2, hy + bank_w / 2, bank_w, bank_h, gap=0.45, seed=seed)
    gabled_roof(sub, atlas, roof)
    half = roof.half_length - 0.1
    for side in (-1, 1):

        def sods(s, t, side=side):
            x, y, z = roof.surface(side, -half + s * 2 * half, 0.74 + 0.28 * t)
            return x, y, z + 0.14 + 0.05 * math.sin(s * 37.0)

        sub.grid(
            sods,
            8,
            2,
            lambda i, j: atlas.uv("turf", (i % 4) / 4, j / 2, (i % 4 + 1) / 4, (j + 1) / 2),
            flip=side > 0,
            smooth=("sods", side),
        )
    y_front = roof.wall_half_length
    door_w = min(1.25, hx * 0.32)
    door_h = min(3.4, roof.under_z(door_w) - 0.4)
    gable_end(
        sub,
        atlas,
        roof,
        y_front - 0.25,
        y_front,
        0.0,
        bank_h * 0.5,
        roof.eave_x - 0.3,
        region="boards",
        door=(door_w, door_h),
    )
    gable_end(sub, atlas, roof, -y_front, -y_front + 0.25, 0.0, bank_h * 0.5, roof.eave_x - 0.3, region="wattle")
    for sx in (-1, 1):
        sub.post(
            (sx * (door_w + 0.1), y_front + 0.1, 0.0),
            door_h + 0.4,
            0.16,
            7,
            atlas.uv("post"),
            cap=atlas.uv("log_ends"),
            seed=seed + sx,
        )
    sub.beam(
        (-door_w - 0.45, y_front + 0.12, door_h + 0.2),
        (door_w + 0.45, y_front + 0.12, door_h + 0.2),
        0.14,
        7,
        atlas.uv("post"),
        cap=atlas.uv("log_ends"),
    )
    u0, v0, u1, v1 = atlas.uv("hide_paint", 0.05, 0.05, 0.95, 0.95)

    def curtain(s, t):
        return (
            -door_w + 2 * door_w * s,
            y_front + 0.2 + 0.08 * math.sin(math.pi * s),
            (door_h + 0.05) - t * (door_h - 0.5) * (1 - 0.15 * math.sin(math.pi * s)),
        )

    sub.grid(curtain, 4, 3, (u0, v1, u1, v0), smooth="curtain", flip=True)
    sub.grid(curtain, 4, 3, atlas.uv("hide", 0.1, 0.1, 0.9, 0.9), smooth="curtain_b")
    steps = max(2, round(bank_w / 0.6))
    for k in range(steps):
        y = y_front + 0.6 + 0.7 * k
        log(sub, atlas, (-door_w - 0.15, y, 0.08), (door_w + 0.15, y, 0.08), 0.12, seed=seed + 10 + k)
    for sx in (-1, 1):
        for k in range(steps - 1):
            stake(sub, atlas, sx * (door_w + 0.45), y_front + 0.6 + 0.9 * k, 1.2, 0.1, seed=seed + 20 + 3 * sx + k)
    sub.prop_point("smoke", (0.0, -1.0, roof.ridge_z + 0.3))
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)
