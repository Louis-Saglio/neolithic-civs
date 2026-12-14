"""The building site of a Longhouse section: what a Longhouse shows while its upgrade adds the next section.

The Longhouse grows by sections (the byre behind in Phase 2, the grain loft in front in Phase 3). While the
upgrade runs, the `UpgradeSteps` component (`mod/simulation/components/UpgradeSteps.js`) selects the actor
variants `upgrade_1` to `upgrade_3` by progress; each puts one mesh of this module at the house's
`upgrade_site` point:

1. the frame: wall and roof posts in their backfilled pits, the wall plates, purlins and ridge pole, tie
   beams; poles and planks stacked beside;
2. the roof frame and the walls going up: rafters and the lower laths; the byre's split-oak boards in half
   of the wall trench, or wattle woven to half height on the other sections; reed bundles heaped, a ladder;
3. the thatching: the lower half of both slopes thatched, the walls closed (the byre's boards all in and
   half of its plank gable; wattle to the plate, daubed low near the old house, the front gable framed
   round its door), what is left of the stores.

The section is built with the geometry of the next stage's house (the same posts with the same seeds, plates,
roof pitch and height, `lbk_parts.longhouse`), so that the next stage's mesh reads as the work finished, not as
a new house. The clay for the daub comes from the long pits beside the walls (docs/research/linear-pottery.md,
3.2: borrow pits for the daub); the decal of the site (`site_ground`) paints them where the next stage's ground
has them. Thatch, ladder and the order of the work are reconstructions (*hypotheses*).
"""

from __future__ import annotations

import math

import numpy as np

from .camps import Place
from .geometry import MeshBuilder, smooth_noise
from .lbk_parts import Longhouse, disc, dome, house_posts, log, plank_row, plank_stack, wall_grid, wattle_fence
from .parts import GabledRoof
from .texture import Atlas


STEPS = 3


def section_index(house: Longhouse, kind: str) -> tuple[int, float, float]:
    for k, (name, y0, y1) in enumerate(house.section_spans()):
        if name == kind:
            return k, y0, y1
    raise KeyError(kind)


def roof_span(house: Longhouse, kind: str) -> tuple[float, float, bool]:
    """The stretch of roof the new section adds, and whether it is at the back (-Y): it runs from the new
    gable's overhang to where the old roof's overhang ends."""
    k, y0, y1 = section_index(house, kind)
    back = k == 0
    if back:
        return y0 - house.overhang_y, y1 - house.overhang_y, True
    return y0 + house.overhang_y, y1 + house.overhang_y, False


def partial_thatch(
    b: MeshBuilder, atlas: Atlas, roof: GabledRoof, y_lo: float, y_hi: float, t_top: float, free_end: float | None
) -> None:
    """The lower part of both slopes thatched, from the eaves up to `t_top` (0 at the ridge, 1 at the eaves):
    the slope, the cut eaves, the upper edge of the last course and the edge at the free gable end."""
    cells_y = max(2, round((y_hi - y_lo) / 1.0))
    cells_t = max(2, round((1 - t_top) * 8))

    def along(s: float) -> float:
        return y_lo + s * (y_hi - y_lo)

    def slope_t(t: float) -> float:
        return t_top + t * (1 - t_top)

    for side in (-1, 1):
        flip = side > 0

        def slope_uv(i: int, j: int) -> tuple[float, float, float, float]:
            u0, u1 = (i % 7) / 7, (i % 7 + 1) / 7
            ta, tb = slope_t(j / cells_t), slope_t((j + 1) / cells_t)
            return atlas.uv("thatch", u0, 1 - ta, u1, 1 - tb)

        b.grid(
            lambda s, t, side=side: roof.surface(side, along(s), slope_t(t)),
            cells_y,
            cells_t,
            slope_uv,
            flip=flip,
            smooth=("site_thatch", side, round(y_lo, 2)),
        )

        def eave(s: float, t: float, side=side) -> tuple[float, float, float]:
            x, y, z = roof.surface(side, along(s), 1.0)
            return x, y, z - t * roof.thickness

        b.grid(eave, cells_y, 1, lambda i, _j: atlas.uv("butts", (i % 7) / 7, 1, (i % 7 + 1) / 7, 0), flip=flip)

        # The top edge of the last course laid: the cut butts of the bundles, seen from above and from the side.
        def top_edge(s: float, t: float, side=side) -> tuple[float, float, float]:
            x, y, z = roof.surface(side, along(s), t_top)
            return x, y, z - t * roof.thickness

        oriented_grid(
            b,
            top_edge,
            cells_y,
            1,
            lambda i, _j: atlas.uv("butts", (i % 7) / 7, 1, (i % 7 + 1) / 7, 0),
            towards=(-side, 0.0, 0.3),  # up the slope
        )
        if free_end is not None:

            def end_edge(s: float, t: float, side=side) -> tuple[float, float, float]:
                x, y, z = roof.surface(side, free_end, slope_t(s))
                return x, y, z - t * roof.thickness

            oriented_grid(
                b, end_edge, cells_t, 1, atlas.uv("butts", 0, 1, 1, 0), towards=(0.0, math.copysign(1, free_end), 0.0)
            )


def oriented_grid(b: MeshBuilder, surface, nu: int, nv: int, uv, towards: tuple[float, float, float]) -> None:
    """A one-sided grid whose faces look `towards` (the winding is chosen from the surface's own normal)."""
    p = np.asarray(surface(0.5, 0.5))
    ds = np.asarray(surface(0.51, 0.5)) - p
    dt = np.asarray(surface(0.5, 0.51)) - p
    b.grid(surface, nu, nv, uv, flip=float(np.dot(np.cross(ds, dt), towards)) < 0)


def ladder(
    b: MeshBuilder, atlas: Atlas, foot: tuple[float, float], top: tuple[float, float, float], seed: int = 0
) -> None:
    """Two poles and lashed rungs leaning from `foot` on the ground to `top`."""
    fx, fy = foot
    tx, ty, tz = top
    dx, dy = ty - fy, -(tx - fx)  # across the ladder, in the ground plane
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n * 0.42, dy / n * 0.42
    for s in (-1, 1):
        log(b, atlas, (fx + s * dx, fy + s * dy, 0.0), (tx + s * dx, ty + s * dy, tz + 0.5), 0.07, seed=seed + s)
    rungs = max(3, round(tz / 0.75))
    for k in range(1, rungs):
        t = k / rungs
        px, py, pz = fx + (tx - fx) * t, fy + (ty - fy) * t, tz * t
        log(b, atlas, (px - dx, py - dy, pz), (px + dx, py + dy, pz), 0.045, region="split", seed=seed + 10 + k)


def pole_pile(b: MeshBuilder, atlas: Atlas, place: Place, count: int, length: float, radius: float, seed: int) -> None:
    """Peeled poles (rafters, laths) lying side by side, the top ones across the others."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        layer = 0 if k < max(1, count * 2 // 3) else 1
        x = (k - count / 3) * radius * 2.1 if layer == 0 else (k - count) * radius * 3.0
        shift = rng.uniform(-0.4, 0.4)
        z = radius + layer * radius * 1.9
        log(
            b,
            atlas,
            place((x, -length / 2 + shift, z)),
            place((x + rng.uniform(-0.2, 0.2), length / 2 + shift, z)),
            radius * rng.uniform(0.85, 1.1),
            region="split" if k % 3 else "post",
            seed=seed + k,
        )


def reed_bundles(b: MeshBuilder, atlas: Atlas, place: Place, rows: int, length: float = 2.6, seed: int = 0) -> None:
    """Bundles of reed for the thatch, tied and stacked in a ridge; their cut butts all one way."""
    rng = np.random.RandomState(seed)
    r = 0.36
    for row in range(rows):
        count = rows - row + 1
        for k in range(count):
            x = (k - (count - 1) / 2) * r * 2.0
            z = r + row * r * 1.6
            y0 = -length / 2 + rng.uniform(-0.2, 0.2)
            path = [place((x, y0, z)), place((x, y0 + length * 0.55, z + 0.03)), place((x, y0 + length, z - 0.05))]
            b.tube(
                path,
                [r * 1.05, r * 0.85, r * 0.55],
                7,
                atlas.uv("thatch", 0.0, 0.1, 0.3, 0.9),
                cap=atlas.uv("butts", 0.1, 0.1, 0.4, 0.9),
                seed=seed + 10 * row + k,
            )


def clay_heap(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float, h: float, seed: int) -> None:
    """Dug loess heaped by a pit, and a mixing hollow of wet daub (clay worked with straw) beside it."""
    dome(b, atlas, "earth", x, y, r, r * 0.8, h, seed=seed, lump=0.18)
    mx, my = x, y + r * 1.8
    dome(b, atlas, "earth", mx, my, r * 0.75, r * 0.75, h * 0.35, seed=seed + 1, sides=10, stacks=2)
    disc(b, atlas, "dark", mx, my, r * 0.55, h * 0.37, 10)  # wet clay worked in the hollow


def site_section(b: MeshBuilder, atlas: Atlas, house: Longhouse, kind: str, step: int, seed: int = 0) -> None:
    """Section `kind` of `house` (the next stage's house, in its own frame) under construction at `step`
    (1 to STEPS), with the stores and the clay beside it."""
    k, y0, y1 = section_index(house, kind)
    yr0, yr1, back = roof_span(house, kind)
    roof = house.roof()
    wx = house.wall_x
    wall_top = house.plate_top - 0.25
    post_uv, cap = atlas.uv("post"), atlas.uv("log_ends")
    rng = np.random.RandomState(seed)
    length = y1 - y0
    joint = y1 if back else y0  # the end against the old house
    free = y0 if back else y1  # the new gable
    away = -1 if back else 1  # from the house towards the new gable

    # Posts: the wall posts as the finished section has them (same places, sizes and seeds), the three inner
    # rows up to the roof; earth heaped round their feet where the pits were backfilled.
    count = max(2, round(length / 2.2) + 1)
    radius = 0.3 if kind == "loft" else 0.26
    feet = []
    for side in (-1, 1):
        for j in range(count):
            y = y0 + 0.3 + (length - 0.6) * j / (count - 1)
            b.post(
                (side * (wx - 0.02), y, 0.0),
                house.plate_top - 0.03,
                radius,
                8,
                post_uv,
                top_radius=radius * 0.88,
                cap=cap,
                wobble=0.12,
                seed=house.seed * 100 + k * 20 + j + side,
            )
            feet.append((side * (wx - 0.02), y))
            if kind == "loft":
                b.post(
                    (side * (wx + 0.5), y + 0.15, 0.0),
                    roof.under_z(wx + 1.1) - 0.35,
                    0.3,
                    8,
                    post_uv,
                    top_radius=0.26,
                    cap=cap,
                    wobble=0.12,
                    seed=house.seed * 300 + k * 20 + j + side,
                )
            # Tie beams across the house on each pair of wall posts.
            if side > 0:
                log(b, atlas, (-wx + 0.2, y, wall_top - 0.18), (wx - 0.2, y, wall_top - 0.18), 0.15, seed=seed + j)
    inner = [(px, py) for px, py in house_posts(house) if y0 + 0.2 < py < y1 - 0.2 and abs(px) < wx - 0.5]
    for j, (px, py) in enumerate(inner):
        b.post(
            (px, py, 0.0),
            roof.under_z(px) - 0.05,
            0.24,
            8,
            post_uv,
            top_radius=0.21,
            cap=cap,
            wobble=0.12,
            seed=seed + 40 + j,
        )
        feet.append((px, py))
    if step < 3:
        for j, (px, py) in enumerate(feet):
            r = 0.6 if step == 1 else 0.45
            dome(b, atlas, "earth", px, py, r, r, 0.2 if step == 1 else 0.12, seed=seed + 100 + j, sides=7, stacks=2)
    # Wall plates along both walls, purlins on the inner rows, the ridge pole: into the old roof at the joint.
    p_lo, p_hi = (yr0 - 0.1, joint - 0.4) if back else (joint + 0.4, yr1 + 0.1)
    w_lo, w_hi = (y0 - 0.15, joint) if back else (joint, y1 + 0.15)
    for side in (-1, 1):
        x_lo, x_hi = (wx - 0.4, wx + 0.3) if side > 0 else (-wx - 0.3, -wx + 0.4)
        b.box((x_lo, w_lo, wall_top - 0.02), (x_hi, w_hi, house.plate_top), post_uv)
    for px in (-0.45 * wx, 0.0, 0.45 * wx):
        z = roof.under_z(px) + 0.08
        log(b, atlas, (px, p_lo, z), (px, p_hi, z), 0.17, seed=seed + 60 + round(px))

    # Rafters and laths.
    if step >= 2:
        n = max(2, round((yr1 - yr0) / 0.9))
        for j in range(n + 1):
            y = yr0 + (yr1 - yr0) * j / n
            for side in (-1, 1):
                ex = roof.eave_x - 0.15
                log(
                    b,
                    atlas,
                    (side * ex, y, roof.under_z(ex) - 0.1),
                    (-side * 0.3, y, roof.under_z(0.0) + 0.3 * roof.slope),
                    0.1,
                    seed=seed + 200 + 2 * j + (side > 0),
                )
        laths = [0.95, 0.82, 0.69] if step == 2 else [0.95 - 0.13 * i for i in range(7)]
        for t in laths:
            for side in (-1, 1):
                x = side * t * roof.eave_x
                z = roof.under_z(x) + 0.14
                log(b, atlas, (x, yr0 - 0.2, z), (x, yr1 + 0.2, z), 0.055, region="split", caps=False)
    if step >= 3:
        partial_thatch(b, atlas, roof, yr0, yr1, 0.5, free_end=(yr0 if back else yr1))
        # Bundles carried up, lying on the laths above the last course.
        for j in range(4):
            side = 1 if j % 2 else -1
            y = yr0 + (yr1 - yr0) * (0.2 + 0.2 * j)
            t0, t1 = 0.46, 0.2
            a = roof.surface(side, y, t0)
            c = roof.surface(side, y + rng.uniform(-0.3, 0.3), t1)
            b.tube(
                [(a[0], a[1], a[2] + 0.2), (c[0], c[1], c[2] + 0.2)],
                [0.34, 0.24],
                7,
                atlas.uv("thatch", 0.0, 0.1, 0.3, 0.9),
                cap=atlas.uv("butts", 0.1, 0.1, 0.4, 0.9),
                seed=seed + 300 + j,
            )

    # Walls.
    if kind == "byre":
        # Split-oak boards stood in the wall trench, from the old house outwards.
        if step >= 2:
            for side in (-1, 1):
                share = 0.5 if step == 2 else 1.0
                lo, hi = (y1 - length * share, y1) if back else (y0, y0 + length * share)
                plank_row(b, atlas, side * wx, lo, hi, wall_top, side, seed=house.seed * 10 + k + side)
        if step >= 3 and back:
            half_gable_boards(b, atlas, roof, y0, y0 + 0.55, wx, 16, upto=9)
    else:
        sail_x = wx - 0.08
        if step >= 2:
            woven = wall_top * (0.45 if step == 2 else 0.97)
            for side in (-1, 1):
                wattle_fence(
                    b,
                    atlas,
                    [(side * sail_x, y0 + 0.25), (side * sail_x, y1 - 0.25)],
                    height=woven,
                    seed=seed + 400 + side,
                )
                # The sails: rods standing to the plate, round which the wattle is woven upwards.
                if step == 2:
                    for j in range(round(length / 0.55)):
                        y = y0 + 0.4 + (length - 0.8) * j / max(1, round(length / 0.55) - 1)
                        b.post(
                            (side * sail_x, y, 0.0),
                            wall_top,
                            0.05,
                            5,
                            atlas.uv("split"),
                            top_radius=0.04,
                            seed=seed + 500 + j,
                        )
        if step >= 3:
            # Daub thrown on the wattle, low, from the old house outwards (painted at the end, with the band).
            for side in (-1, 1):
                lo, hi = (joint - length * 0.55, joint) if back else (joint, joint + length * 0.55)
                wall_grid(
                    b,
                    atlas,
                    "daub_plain",
                    side * wx,
                    lo,
                    hi,
                    0.0,
                    wall_top * 0.5,
                    side,
                    tile_length=4.5,
                    seed=seed + 600 + side,
                    cells_z=2,
                    v_range=(0.0, 0.5),
                )
        if not back and step >= 2:
            # The new front gable: door posts and lintel, then wattle either side of the doorway.
            dh, dw = house.door_height, house.door_half
            for sx in (-1, 1):
                b.post(
                    (sx * (dw + 0.24), free + 0.1, 0.0),
                    dh + 0.45,
                    0.26,
                    8,
                    post_uv,
                    top_radius=0.22,
                    cap=cap,
                    wobble=0.1,
                    seed=house.seed + sx,
                )
            b.box((-dw - 0.6, free - 0.5, dh), (dw + 0.6, free - 0.15, dh + 0.5), post_uv)
            if step >= 3:
                for sx in (-1, 1):
                    wattle_fence(
                        b,
                        atlas,
                        [(sx * (dw + 0.45), free - 0.3), (sx * (wx - 0.2), free - 0.3)],
                        height=wall_top - 0.1,
                        seed=seed + 700 + sx,
                    )

    # The stores beside the site, used up step by step: poles, planks or rods, reed bundles, clay.
    end = free + away * 2.9
    poles = {1: 10, 2: 5, 3: 2}[step]
    pole_pile(b, atlas, Place(-0.6, end, math.pi / 2), poles, 7.6, 0.13, seed=seed + 800)
    if kind == "byre":
        layers = {1: 4, 2: 2, 3: 0}[step]
        if layers:
            plank_stack(
                b, atlas, Place(5.8, end + away * 0.4, math.pi / 2), length=4.0, width=0.6, layers=layers, seed=seed
            )
    else:
        rods = {1: 14, 2: 8, 3: 3}[step]
        pole_pile(b, atlas, Place(6.0, end + away * 0.6, math.pi / 2 + 0.15), rods, 4.4, 0.06, seed=seed + 820)
    bundles = {1: 0, 2: 4, 3: 2}[step]
    if bundles:
        reed_bundles(b, atlas, Place(-6.6, end - away * 0.4, 0.2), bundles, seed=seed + 840)
    for j, sx in enumerate((-1, 1)):
        cy = joint + away * length * (0.3 + 0.4 * j)
        size = {1: 1.0, 2: 0.85, 3: 0.65}[step]
        clay_heap(b, atlas, sx * 9.3, cy, 1.4 * size, 0.7 * size, seed=seed + 860 + j)
    if step >= 2:
        # A ladder against the wall plate, on the side away from the stores.
        ly = joint + away * length * 0.45
        ladder(b, atlas, (-wx - 2.4, ly), (-wx - 0.25, ly + 0.3, house.plate_top + 0.2), seed=seed + 880)


def half_gable_boards(
    b: MeshBuilder, atlas: Atlas, roof: GabledRoof, y0: float, y1: float, half_width: float, boards: int, upto: int
) -> None:
    """The first `upto` boards of the plank gable (`lbk_parts._plank_gable`, the same boards), the rest open."""
    width = 2 * half_width / boards
    for k in range(min(upto, boards)):
        x_lo, x_hi = -half_width + k * width + 0.02, -half_width + (k + 1) * width - 0.02

        def top(x: float) -> float:
            return roof.under_z(x) - 0.01

        outline = [(x_lo, 0.0), (x_hi, 0.0), (x_hi, top(x_hi))]
        if x_lo < 0 < x_hi:
            outline.append((0.0, top(0.0)))
        outline.append((x_lo, top(x_lo)))
        shift = 0.08 * smooth_noise(float(k), 0.0, seed=77)[()]
        u = (k % 8) / 8
        b.prism_xz(
            outline,
            y0 + shift,
            y1 + shift,
            atlas.uv("planks", u, 0.02, u + 1 / 8, 0.98),
            atlas.uv("planks", u, 0.3, u + 0.02, 0.9),
        )
