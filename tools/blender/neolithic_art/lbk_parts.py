"""Parts of the Linear Pottery buildings, at game scale, on the shared atlas (`lbk_atlas`).

Scale (docs/DEVELOPER_GUIDE.md, section Art): 0 A.D.'s people are about 3.8 m
tall in mesh units, 2.2 times a real person. Buildings follow the rule agreed
for the mod: heights 1.5 to 2 times the real ones, footprints close to the
vanilla equivalents, house lengths kept. Things people handle (doors, pots,
fences, logs, querns) are scaled like the people (about 2.2), so that they
read next to the units; the long dimensions of buildings are not.

Axes as in `geometry.py`: X across, Y along the long axis (the front, door or
gate, at +Y), Z up, ground at z = 0, metres.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from .camps import Place, _blob, pot
from .geometry import MeshBuilder, smooth_noise
from .parts import GabledRoof, crossed_ridge_poles, gabled_roof
from .texture import Atlas


PERSON = 3.8  # height of a unit in mesh units
HANDLE = 2.2  # scale of things people handle (pots, logs, fences) against real metres


# ------------------------------------------------------------------ small helpers


def ring(
    cx: float, cy: float, r: float, n: int, z: float = 0.0, phase: float = 0.0
) -> list[tuple[float, float, float]]:
    return [
        (cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n), z)
        for k in range(n)
    ]


def disc(b: MeshBuilder, atlas: Atlas, region: str, cx: float, cy: float, r: float, z: float, n: int = 12) -> None:
    """A flat disc facing up (a hole seen from above, a pot's mouth, ash)."""
    u0, v0, u1, v1 = atlas.uv(region, 0.1, 0.1, 0.9, 0.9)
    pts = ring(cx, cy, r, n, z)
    uvs = [
        (
            u0 + (u1 - u0) * (0.5 + 0.5 * math.cos(2 * math.pi * k / n)),
            v0 + (v1 - v0) * (0.5 + 0.5 * math.sin(2 * math.pi * k / n)),
        )
        for k in range(n)
    ]
    b.polygon(pts, uvs, outward_from=(cx, cy, z - 1))


def dome(
    b: MeshBuilder,
    atlas: Atlas,
    region: str,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    h: float,
    seed: int = 0,
    z: float = 0.0,
    lump: float = 0.08,
    sides: int = 12,
    stacks: int = 5,
    uv: tuple[float, float, float, float] | None = None,
) -> None:
    """A lumpy half-ellipsoid on the ground: heaps of earth, hay, nodules, a clay oven, a pit's cap."""
    u = uv or atlas.uv(region, 0, 0, 1, 1)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        theta, elev = 2 * math.pi * s, 0.5 * math.pi * min(t, 0.999)
        wob = 1 + lump * float(
            smooth_noise(math.cos(theta) * 1.3 + cx, math.sin(theta) * 1.3 + cy, seed=seed, base=0.8)
        )
        r = math.cos(elev) * wob
        return (
            cx + rx * r * math.cos(theta),
            cy + ry * r * math.sin(theta),
            z + h * math.sin(elev) * (1 + 0.5 * lump * (wob - 1)),
        )

    b.grid(surf, sides, stacks, u, smooth=("dome", round(cx, 3), round(cy, 3), seed))


def log(
    b: MeshBuilder,
    atlas: Atlas,
    start: Sequence[float],
    end: Sequence[float],
    radius: float,
    region: str = "post",
    seed: int = 0,
    end_radius: float | None = None,
    caps: bool = True,
) -> None:
    """A trunk or pole between two points, with cut ends."""
    b.beam(
        start,
        end,
        radius,
        7,
        atlas.uv(region, 0, 0, 1, 1),
        end_radius=end_radius,
        cap=atlas.uv("log_ends") if caps else None,
        wobble=0.1,
        seed=seed,
    )


def stake(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, height: float, radius: float, seed: int = 0, region: str = "post"
) -> None:
    b.post(
        (x, y, 0.0),
        height,
        radius,
        7,
        atlas.uv(region),
        top_radius=radius * 0.8,
        cap=atlas.uv("log_ends"),
        wobble=0.12,
        seed=seed,
    )


def jar(b: MeshBuilder, atlas: Atlas, x: float, y: float, scale: float = 1.0, seed: int = 0) -> None:
    """A Linear Pottery jar at handling scale (about 0.4 m real)."""
    pot(b, atlas, x, y, radius=0.22 * HANDLE * scale, height=0.4 * HANDLE * scale, seed=seed)


def bowl(b: MeshBuilder, atlas: Atlas, x: float, y: float, scale: float = 1.0, seed: int = 0, z: float = 0.0) -> None:
    """A round-bottomed three-quarter-spherical bowl (*Kumpf*) with incised bands."""
    r, h = 0.16 * HANDLE * scale, 0.2 * HANDLE * scale
    uv = atlas.uv("pot", 0, 0.2, 1, 0.8)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        a = math.pi * (0.1 + 0.62 * t)  # from near the bottom to past the equator: the mouth closes in a little
        theta = 2 * math.pi * s
        rr = r * math.sin(a)
        return x + rr * math.cos(theta), y + rr * math.sin(theta), z + r * (1 - math.cos(a)) * h / r

    b.grid(surf, 12, 5, uv, smooth=("bowl", round(x, 3), round(y, 3), seed))
    disc(
        b,
        atlas,
        "dark",
        x,
        y,
        r * math.sin(math.pi * 0.72) * 0.98,
        z + r * (1 - math.cos(math.pi * 0.72)) * h / r - 0.01,
        10,
    )


def stones(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    r: float,
    count: int,
    size: float,
    region: str,
    seed: int = 0,
    height: float = 0.7,
) -> None:
    """A heap of small lumps (flint nodules, adze-rock blanks, cobbles), piled higher in the middle."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 1))
        s = size * rng.uniform(0.7, 1.3)
        z = max(0.0, (1 - d / r) * size * height * count / 12)
        _blob(
            b,
            (x + d * math.cos(a), y + d * math.sin(a), z * rng.uniform(0.4, 1.0)),
            s,
            s * rng.uniform(0.55, 0.9),
            atlas.uv(region),
            seed + k,
            squash=rng.uniform(0.7, 1.2),
            sides=6,
            stacks=2,
        )


# ------------------------------------------------------------------ walls


def wall_grid(
    b: MeshBuilder,
    atlas: Atlas,
    region: str,
    x: float,
    y_lo: float,
    y_hi: float,
    z_lo: float,
    z_hi: float,
    outward: int,
    tile_length: float,
    seed: int = 6,
    cells_z: int = 4,
    v_range: tuple[float, float] = (0.0, 1.0),
) -> None:
    """A hand-made wall face at lateral position x, facing `outward` (±1 along X); the region repeats every
    `tile_length` metres along Y (the `daub` region carries its painted band near the top)."""
    length = y_hi - y_lo
    tiles = max(1, round(length / tile_length))
    cells_per_tile = 4
    height = z_hi - z_lo

    def wall(s: float, t: float) -> tuple[float, float, float]:
        y = y_lo + s * length
        z = z_lo + t * height
        bulge = 0.07 * smooth_noise(y * 0.6, z * 0.6, seed=seed + outward)[()] + 0.06 * (1 - t)
        return x + outward * (bulge - 0.03), y, z

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        u0, u1 = (i % cells_per_tile) / cells_per_tile, (i % cells_per_tile + 1) / cells_per_tile
        va = v_range[0] + (v_range[1] - v_range[0]) * j / cells_z
        vb = v_range[0] + (v_range[1] - v_range[0]) * (j + 1) / cells_z
        return atlas.uv(region, u0 * 0.99, va, u1 * 0.99, vb)

    b.grid(wall, tiles * cells_per_tile, cells_z, uv, flip=(outward < 0), smooth=("wall", region, x, outward, y_lo))


def plank_row(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y_lo: float,
    y_hi: float,
    height: float,
    outward: int,
    board: float = 0.45,
    thickness: float = 0.16,
    seed: int = 0,
    top: float | None = None,
) -> None:
    """Split-oak boards standing side by side in a bedding trench along Y (the byre walls)."""
    rng = np.random.RandomState(seed)
    count = max(1, round((y_hi - y_lo) / board))
    width = (y_hi - y_lo) / count
    for k in range(count):
        y0, y1 = y_lo + k * width + 0.015, y_lo + (k + 1) * width - 0.015
        h = (top if top is not None else height) * rng.uniform(0.97, 1.02)
        shift = outward * rng.uniform(-0.04, 0.04)
        x_out, x_in = x + shift, x + shift - outward * thickness
        u = (k % 8) / 8
        uv = atlas.uv("planks", u, 0.0, u + 1 / 8, 0.98)
        edge = atlas.uv("planks", u, 0.0, u + 0.02, 0.98)
        lo, hi = (min(x_out, x_in), max(x_out, x_in))
        b.box(
            (lo, y0, 0.0),
            (hi, y1, h),
            {"x+" if outward > 0 else "x-": uv, "y+": edge, "y-": edge, "z+": atlas.uv("log_ends", 0.2, 0.2, 0.8, 0.8)},
        )


# ------------------------------------------------------------------ the longhouse


@dataclass
class Longhouse:
    """A Linear Pottery longhouse in up to three sections, back (north-west, -Y) to front (south-east, +Y):

    - `byre`: the section with a full wall trench (split-oak boards all round), the NW gable of planks;
    - `living`: the middle section, wattle and daub with the painted band (player colour), small windows;
    - `loft`: the SE section with heavy double posts outside the walls (the raised grain loft), a hatch
      above the door.
    `planned` lists sections not built yet (the stages of the Longhouse): their outline is staked out.
    The house is built centred on (0, y_centre) of its own sections; translate it afterwards."""

    sections: list[tuple[str, float]]
    wall_x: float = 4.4  # outer face of the long walls
    plate_top: float = 5.0  # top of the wall plate, under the thatch
    pitch: float = 45.0
    thatch: float = 0.75
    overhang_x: float = 1.1  # eaves beyond the walls
    overhang_y: float = 1.1  # gables beyond the end walls
    door_half: float = 1.1
    door_height: float = 4.0
    planned: list[tuple[str, float]] = field(default_factory=list)  # sections to come, after the front (+Y)
    planned_back: list[tuple[str, float]] = field(default_factory=list)  # sections to come, behind (-Y)
    seed: int = 1

    @property
    def length(self) -> float:
        return sum(length for _, length in self.sections)

    @property
    def ridge_z(self) -> float:
        return self.plate_top + self.thatch + self.wall_x * math.tan(math.radians(self.pitch))

    def roof(self) -> GabledRoof:
        half = self.length / 2
        tiles = max(1, round((2 * half + 2 * self.overhang_y) / 7.0))
        return GabledRoof(
            ridge_z=self.ridge_z,
            eave_x=self.wall_x + self.overhang_x,
            half_length=half + self.overhang_y,
            wall_half_length=half,
            wall_x=self.wall_x,
            pitch_deg=self.pitch,
            thickness=self.thatch,
            cells_y=tiles * 7,
            cells_x=8,
            tiles=tiles,
            ridge_width=1.1,
            seed=self.seed,
        )

    def section_spans(self) -> list[tuple[str, float, float]]:
        y = -self.length / 2
        spans = []
        for kind, length in self.sections:
            spans.append((kind, y, y + length))
            y += length
        return spans


def _door(b: MeshBuilder, atlas: Atlas, y_out: float, y_in: float, half: float, height: float, seed: int) -> None:
    """Door frame posts, lintel, the dark doorway and a hide curtain (player colour)."""
    post_uv = atlas.uv("post")
    b.quad(
        (-half, y_in, 0),
        (half, y_in, 0),
        (half, y_in, height),
        (-half, y_in, height),
        uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
    )
    for sx in (-1, 1):
        b.post(
            (sx * (half + 0.24), y_out + 0.1, 0.0),
            height + 0.45,
            0.26,
            8,
            post_uv,
            top_radius=0.22,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + sx,
        )
    b.box((-half - 0.6, y_in - 0.1, height), (half + 0.6, y_out + 0.25, height + 0.5), post_uv)

    def curtain(s: float, t: float) -> tuple[float, float, float]:
        x = -half + 0.06 + s * (2 * half - 0.12)
        z = height - 0.05 - t * (height - 0.25 + 0.2 * math.sin(s * 9))
        return x, y_out - 0.18 + 0.1 * math.sin(s * math.pi * 3) * (0.3 + t), z

    hide_uv = atlas.uv("hide", 0.03, 0.97, 0.97, 0.03)
    b.grid(curtain, 6, 6, hide_uv, flip=True)
    b.grid(curtain, 6, 6, hide_uv)


def _gable(
    b: MeshBuilder,
    atlas: Atlas,
    roof: GabledRoof,
    y_in: float,
    y_out: float,
    half_width: float,
    wall_top: float,
    region: str,
    door: tuple[float, float] | None,
    hatch: bool = False,
) -> None:
    """A solid wattle-and-daub gable wall up to the thatch, painted above the wall plate (`gable` region),
    with an optional doorway and loft hatch."""
    uv_low = atlas.uv(region, 0.0, 0.0, 0.9, 1.0)
    uv_up = atlas.uv("gable", 0.0, 0.0, 1.0, 1.0)  # painted: ochre and white friezes, the owner's band
    edge = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    hw = half_width

    def rect(x_lo: float, x_hi: float, z_lo: float, z_hi: float, uv) -> None:
        b.prism_xz([(x_lo, z_lo), (x_hi, z_lo), (x_hi, z_hi), (x_lo, z_hi)], y_in, y_out, uv, edge)

    if door:
        dw, dh = door
        rect(-hw, -dw, 0.0, wall_top, uv_low)
        rect(dw, hw, 0.0, wall_top, uv_low)
        rect(-dw, dw, dh, wall_top, uv_low)
    else:
        rect(-hw, hw, 0.0, wall_top, uv_low)
    outline = [
        (-hw, wall_top),
        (hw, wall_top),
        (hw, roof.under_z(hw)),
        (0.0, roof.under_z(0.0)),
        (-hw, roof.under_z(hw)),
    ]
    b.prism_xz(outline, y_in, y_out, uv_up, edge)
    if hatch:
        # The loft hatch: a dark square opening framed by four poles, high in the gable.
        z0, s = wall_top + 0.6, 0.85
        y = y_out + 0.03 if y_out > y_in else y_out - 0.03
        b.quad(
            (-s, y, z0),
            (s, y, z0),
            (s, y, z0 + 2 * s),
            (-s, y, z0 + 2 * s),
            uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
            outward_from=(0, y - (y_out - y_in), z0 + s),
        )
        for zz in (z0, z0 + 2 * s):
            log(b, atlas, (-s - 0.25, y, zz), (s + 0.25, y, zz), 0.1, seed=int(zz * 10))


def _plank_gable(
    b: MeshBuilder, atlas: Atlas, roof: GabledRoof, y0: float, y1: float, half_width: float, boards: int, seed: int = 77
) -> None:
    """The thick wall of split-oak planks at the north-west end, each plank a little out of line."""
    width = 2 * half_width / boards
    for k in range(boards):
        x_lo, x_hi = -half_width + k * width + 0.02, -half_width + (k + 1) * width - 0.02

        def top(x: float) -> float:
            return roof.under_z(x) - 0.01

        outline = [(x_lo, 0.0), (x_hi, 0.0), (x_hi, top(x_hi))]
        if x_lo < 0 < x_hi:
            outline.append((0.0, top(0.0)))
        outline.append((x_lo, top(x_lo)))
        shift = 0.08 * smooth_noise(float(k), 0.0, seed=seed)[()]
        u = (k % 8) / 8
        b.prism_xz(
            outline,
            y0 + shift,
            y1 + shift,
            atlas.uv("planks", u, 0.02, u + 1 / 8, 0.98),
            atlas.uv("planks", u, 0.3, u + 0.02, 0.9),
        )


def _window(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, outward: int, w: float = 0.7, h: float = 0.55
) -> None:
    """A small window under the eaves: a dark opening with a frame of poles (reconstruction)."""
    xf = x + outward * 0.11
    b.quad(
        (xf, y - w, z),
        (xf, y + w, z),
        (xf, y + w, z + 2 * h),
        (xf, y - w, z + 2 * h),
        uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
        outward_from=(x - outward, y, z + h),
    )
    xo = x + outward * 0.16
    for zz in (z, z + 2 * h):
        log(b, atlas, (xo, y - w - 0.2, zz), (xo, y + w + 0.2, zz), 0.07, caps=False)
    for yy in (y - w, y + w):
        log(b, atlas, (xo, yy, z - 0.2), (xo, yy, z + 2 * h + 0.2), 0.07, caps=False)


def longhouse(b: MeshBuilder, atlas: Atlas, house: Longhouse) -> GabledRoof:
    """The whole house: roof, walls of each section, gables, door, posts; prop points `smoke` (above the
    hearth of the living section) and `garrisoned` (beside the door)."""
    roof = house.roof()
    gabled_roof(b, atlas, roof)
    crossed_ridge_poles(b, atlas, roof)
    half = house.length / 2
    wx = house.wall_x
    post_uv = atlas.uv("post")
    spans = house.section_spans()
    wall_top = house.plate_top - 0.25
    for side in (-1, 1):
        # Wall plate along the whole house.
        x_lo, x_hi = (wx - 0.4, wx + 0.3) if side > 0 else (-wx - 0.3, -wx + 0.4)
        b.box((x_lo, -half - 0.15, wall_top - 0.02), (x_hi, half + 0.15, house.plate_top), post_uv)
        for k, (kind, y0, y1) in enumerate(spans):
            if kind == "byre":
                plank_row(b, atlas, side * wx, y0, y1, wall_top, side, seed=house.seed * 10 + k + side)
            else:
                region = "daub" if kind in ("living", "loft") else "daub_plain"  # the painted band
                wall_grid(
                    b, atlas, region, side * wx, y0, y1, 0.0, wall_top, side, tile_length=4.5, seed=house.seed + k
                )
            # Wall posts every 2.2 m, standing proud of the wall.
            count = max(2, round((y1 - y0) / 2.2) + 1)
            radius = 0.3 if kind == "loft" else 0.26
            for j in range(count):
                y = y0 + 0.3 + (y1 - y0 - 0.6) * j / (count - 1)
                b.post(
                    (side * (wx - 0.02), y, 0.0),
                    house.plate_top - 0.03,
                    radius,
                    8,
                    post_uv,
                    top_radius=radius * 0.88,
                    cap=atlas.uv("log_ends"),
                    wobble=0.12,
                    seed=house.seed * 100 + k * 20 + j + side,
                )
                if kind == "loft":
                    # The heavy double posts of the loft section: a second post just outside the first.
                    b.post(
                        (side * (wx + 0.5), y + 0.15, 0.0),
                        roof.under_z(wx + 1.1) - 0.35,
                        0.3,
                        8,
                        post_uv,
                        top_radius=0.26,
                        cap=atlas.uv("log_ends"),
                        wobble=0.12,
                        seed=house.seed * 300 + k * 20 + j + side,
                    )
            if kind == "living":
                for j in range(max(1, round((y1 - y0) / 7))):
                    y = y0 + (y1 - y0) * (j + 0.5) / max(1, round((y1 - y0) / 7))
                    _window(b, atlas, side * wx, y, wall_top - 1.6, side)
    # Gables: the front (+Y) has the door; the back has a plank wall if the byre is there.
    front_kind, back_kind = spans[-1][0], spans[0][0]
    t = 0.4
    _gable(
        b,
        atlas,
        roof,
        half - t,
        half,
        wx,
        wall_top,
        "daub_plain",
        (house.door_half, house.door_height),
        hatch=(front_kind == "loft"),
    )
    _door(b, atlas, half, half - t, house.door_half, house.door_height, house.seed)
    if back_kind == "byre":
        _plank_gable(b, atlas, roof, -half, -half + 0.55, wx, 16)
        # A painted hide over a pole high on the plank gable: the owner's colour seen from behind too.
        z = wall_top + 0.9
        log(b, atlas, (-1.9, -half - 0.35, z), (1.9, -half - 0.35, z), 0.09, seed=house.seed + 90)
        hanging_hide(b, atlas, Place(0.0, -half - 0.35, 0.0), (0.0, 0.0, z), 3.0, 2.8, region="hide", seed=house.seed)
    else:
        _gable(b, atlas, roof, -half + t, -half, wx, wall_top, "daub_plain", None)
    # The ground of the sections to come is the household's yard (the Hofplatz: pits, an oven, a pen; dossier
    # 3.1, 3.3), its middle left clear before the door. No stake-out: nothing shows the extension was planned.
    for planned, sign in ((house.planned, 1), (house.planned_back, -1)):
        length = sum(length for _kind, length in planned)
        if length:
            _yard(b, atlas, wx, sign * half, sign, length, house.seed + 50)
    living = [s for s in spans if s[0] == "living"] or spans
    _, ly0, ly1 = living[0]
    b.prop_point("smoke", (0.0, (ly0 + ly1) / 2, house.ridge_z + 0.6))
    b.prop_point("garrisoned", (wx + 0.6, half + 0.6, 0.0))
    return roof


# ------------------------------------------------------------------ yard things


def _yard(b: MeshBuilder, atlas: Atlas, wx: float, y: float, sign: int, length: float, seed: int) -> None:
    """A house's yard on `length` metres beyond its end at `y` (toward `sign`): a clay oven and a sealed pit on
    one side, firewood and a small wattle pen on the other, the middle (|x| < 1.6) left clear."""
    mid, far = y + sign * length * 0.35, y + sign * length * 0.78
    dome(b, atlas, "daub_plain", -wx + 1.3, mid, 1.0, 1.2, 1.15, seed=seed, lump=0.08, sides=12, stacks=5)
    storage_pit(b, atlas, -wx + 1.2, far, radius=0.9, seed=seed + 1)
    woodstack(b, atlas, Place(wx - 0.6, mid, math.pi / 2), length=2.4, rows=3, radius=0.22, seed=seed + 2)
    pen_y0, pen_y1 = far - sign * 1.6, far + sign * 1.6
    wattle_fence(
        b, atlas, [(2.0, pen_y0), (wx + 0.4, pen_y0), (wx + 0.4, pen_y1), (2.0, pen_y1)], height=1.1, seed=seed + 3
    )


def storage_pit(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 1.3, seed: int = 0, state: str = "sealed"
) -> None:
    """A beehive-shaped storage pit, seen from above ground.

    sealed: a dome of clay over the mouth (about half a metre in life, at handling scale here), on a rim
    of dug loam; open: the dark mouth with its clay cap broken beside it and a jar ready; covered: a hide
    stretched over the mouth, held by stones."""
    dome(b, atlas, "earth", x, y, radius * 1.4, radius * 1.4, 0.45, seed=seed, sides=14, stacks=3)
    if state == "sealed":
        dome(
            b,
            atlas,
            "daub_plain",
            x,
            y,
            radius * 0.95,
            radius * 0.95,
            radius * 0.9,
            seed=seed + 1,
            z=0.2,
            sides=14,
            stacks=6,
            uv=atlas.uv("daub_plain", 0.1, 0.1, 0.5, 0.6),
        )
    elif state == "open":
        disc(b, atlas, "dark", x, y, radius * 0.7, 0.27, 14)
        for k in range(3):
            a = seed + k * 2.1
            _blob(
                b,
                (x + radius * 1.5 * math.cos(a), y + radius * 1.5 * math.sin(a), 0.0),
                0.45,
                0.2,
                atlas.uv("daub_plain", 0.1, 0.1, 0.5, 0.6),
                seed + k,
            )
    else:
        u0, v0, u1, v1 = atlas.uv("hide", 0.05, 0.05, 0.95, 0.95)  # the owner's colour

        def cover(s: float, t: float) -> tuple[float, float, float]:
            xx, yy = (s - 0.5) * 2 * radius * 1.1, (t - 0.5) * 2 * radius * 1.1
            sag = 0.12 * (1 - min(1.0, math.hypot(xx, yy) / radius))
            return x + xx, y + yy, 0.3 + 0.06 * float(smooth_noise(xx, yy, seed=seed)) - sag

        b.grid(cover, 5, 5, (u0, v0, u1, v1), smooth=("cover", seed))
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            _blob(
                b,
                (x + radius * 1.15 * math.cos(a), y + radius * 1.15 * math.sin(a), 0.15),
                0.3,
                0.25,
                atlas.uv("stones"),
                seed + k,
            )


def woodstack(
    b: MeshBuilder, atlas: Atlas, place: Place, length: float = 3.0, rows: int = 4, radius: float = 0.3, seed: int = 0
) -> None:
    """Split oak logs stacked in a pyramid; ends towards ±Y of the stack's frame."""
    rng = np.random.RandomState(seed)
    for row in range(rows):
        count = rows - row
        for k in range(count):
            x = (k - (count - 1) / 2) * radius * 2.05
            z = radius + row * radius * 1.8
            ln = length * (1 + rng.uniform(-0.06, 0.06))
            dy = rng.uniform(-0.15, 0.15)
            log(
                b,
                atlas,
                place((x, -ln / 2 + dy, z)),
                place((x, ln / 2 + dy, z)),
                radius * rng.uniform(0.88, 1.12),
                seed=seed + 10 * row + k,
            )


def plank_stack(
    b: MeshBuilder, atlas: Atlas, place: Place, length: float = 4.4, width: float = 0.9, layers: int = 5, seed: int = 0
) -> None:
    """Adzed oak planks stacked crosswise on two bearers."""
    rng = np.random.RandomState(seed)
    for k, bx in enumerate((-length * 0.35, length * 0.35)):
        log(b, atlas, place((-width * 1.6, bx, 0.15)), place((width * 1.6, bx, 0.15)), 0.15, seed=seed + k)
    z = 0.3
    for layer in range(layers):
        for j in range(3):
            x = (j - 1) * width * 1.05 + rng.uniform(-0.05, 0.05)
            t = 0.16
            y0, y1 = -length / 2 + rng.uniform(-0.2, 0.2), length / 2 + rng.uniform(-0.2, 0.2)
            pts = [place((x - width / 2, y0, z)), place((x + width / 2, y1, z + t))]
            lo = [min(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), z]
            hi = [max(pts[0][0], pts[1][0]), max(pts[0][1], pts[1][1]), z + t]
            if (
                abs(place.angle) < 1e-6
                or abs(abs(place.angle) - math.pi) < 1e-6
                or abs(abs(place.angle) - math.pi / 2) < 1e-6
            ):
                u = (j + layer) % 8 / 8
                b.box(
                    lo,
                    hi,
                    {
                        "z+": atlas.uv("split", 0, 0, 1, 1),
                        "x+": atlas.uv("planks", u, 0, u + 0.12, 1),
                        "x-": atlas.uv("planks", u, 0, u + 0.12, 1),
                        "y+": atlas.uv("log_ends"),
                        "y-": atlas.uv("log_ends"),
                    },
                )
        z += 0.18


def trunk(
    b: MeshBuilder,
    atlas: Atlas,
    start: Sequence[float],
    end: Sequence[float],
    radius: float,
    seed: int = 0,
    charred_end: bool = False,
) -> None:
    """A felled oak trunk lying on the ground, bark on, cut ends (one charred where it was burnt through)."""
    log(b, atlas, start, end, radius, region="post", seed=seed, end_radius=radius * 0.85)
    if charred_end:
        s, e = np.asarray(start, float), np.asarray(end, float)
        d = (e - s) / np.linalg.norm(e - s)
        log(b, atlas, tuple(e - d * 0.5), tuple(e + d * 0.02), radius * 0.88, region="charred", seed=seed + 1)


def oven(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 1.6, angle: float = 0.0, seed: int = 0
) -> None:
    """A domed clay oven of the yard (Hofplatz ovens; form reconstructed), its mouth towards `angle`."""
    dome(
        b,
        atlas,
        "daub_plain",
        x,
        y,
        radius,
        radius * 1.1,
        radius * 1.05,
        seed=seed,
        sides=14,
        stacks=6,
        uv=atlas.uv("daub_plain", 0.05, 0.05, 0.6, 0.95),
    )
    mx, my = x + radius * 0.92 * math.cos(angle), y + radius * 0.92 * math.sin(angle)
    nx, ny = math.cos(angle), math.sin(angle)
    tx, ty = -ny, nx
    w, h = radius * 0.38, radius * 0.5
    pts = [
        (mx - tx * w, my - ty * w, 0.05),
        (mx + tx * w, my + ty * w, 0.05),
        (mx + tx * w * 0.7, my + ty * w * 0.7, h),
        (mx - tx * w * 0.7, my - ty * w * 0.7, h),
    ]
    b.quad(*pts, uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9), outward_from=(x, y, h / 2))
    disc(b, atlas, "dark", mx + nx * 0.5, my + ny * 0.5, 0.5, 0.02, 8)  # ash raked out


def quern(b: MeshBuilder, atlas: Atlas, x: float, y: float, angle: float = 0.0, seed: int = 0) -> None:
    """A saddle quern: a long slab, hollowed on top, and its hand stone."""
    place = Place(x, y, angle)
    _blob(
        b,
        place((0.0, 0.0, 0.0)),
        0.55 * HANDLE / 2.2 * 2.0,
        0.35,
        atlas.uv("amphibolite"),
        seed,
        squash=0.5,
        sides=8,
        stacks=2,
    )
    _blob(b, place((0.15, 0.05, 0.3)), 0.28, 0.16, atlas.uv("stones"), seed + 1, squash=0.6, sides=6, stacks=2)


SUB = 4  # grid subdivision of a woven fence with relief


def wattle_fence(
    b: MeshBuilder,
    atlas: Atlas,
    points: Sequence[tuple[float, float]],
    height: float = 2.2,
    seed: int = 0,
    closed: bool = False,
    weave: float = 0.0,
) -> None:
    """A woven hazel fence on stakes along a polyline (both faces textured). `weave` (metres) bulges the
    panel in and out between the stakes, course by course, as rods woven round them do (relief for tall
    hurdles seen close)."""
    pts = list(points) + ([points[0]] if closed else [])
    for k in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        length = math.hypot(bx - ax, by - ay)
        n = max(1, round(length / 1.6))
        for j in range(n + (1 if k == len(pts) - 2 and not closed else 0)):
            t = j / n
            stake(b, atlas, ax + (bx - ax) * t, ay + (by - ay) * t, height + 0.3, 0.1, seed=seed + 7 * k + j)
        tiles = max(1, round(length / 4.0))

        def surf(s: float, t: float, ax=ax, ay=ay, bx=bx, by=by, length=length, n=n) -> tuple[float, float, float]:
            wob = 0.05 * float(smooth_noise(ax + s * 5, ay + t, seed=seed))
            if weave:  # rods pass in front of one stake and behind the next, course after course
                course = round(t * 2 * SUB)
                wob += weave * math.sin(math.pi * s * n) * (1 if course % 2 else -1)
            nx, ny = -(by - ay) / max(length, 1e-6), (bx - ax) / max(length, 1e-6)
            return ax + (bx - ax) * s + nx * wob, ay + (by - ay) * s + ny * wob, 0.1 + t * (height - 0.1)

        def uv(i: int, j: int) -> tuple[float, float, float, float]:
            return atlas.uv("wattle", (i % 4) / 4, j / 2 * 0.9 + 0.05, (i % 4 + 1) / 4, (j + 1) / 2 * 0.9 + 0.05)

        sub = SUB if weave else 1

        def uv_dense(i: int, j: int, sub=sub, uv=uv) -> tuple[float, float, float, float]:
            u0, v0, u1, v1 = uv(i // sub, j // sub)
            fi, fj = (i % sub) / sub, (j % sub) / sub
            return (
                u0 + (u1 - u0) * fi,
                v0 + (v1 - v0) * fj,
                u0 + (u1 - u0) * (fi + 1 / sub),
                v0 + (v1 - v0) * (fj + 1 / sub),
            )

        b.grid(surf, tiles * 4 * sub, 2 * sub, uv_dense)
        b.grid(surf, tiles * 4 * sub, 2 * sub, uv_dense, flip=True)


def sheaf(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    height: float = 2.2,
    radius: float = 0.35,
    lean: float = 0.0,
    seed: int = 0,
) -> None:
    """A bound sheaf of emmer standing up, its ears spreading at the top."""
    top_dx, top_dy = lean * math.cos(seed), lean * math.sin(seed)
    path = [
        (x, y, 0.0),
        (x + top_dx * 0.4, y + top_dy * 0.4, height * 0.45),
        (x + top_dx * 0.7, y + top_dy * 0.7, height * 0.7),
        (x + top_dx, y + top_dy, height),
    ]
    b.tube(
        path,
        [radius * 1.15, radius * 0.7, radius * 1.1, radius * 0.6],
        8,
        atlas.uv("grain", 0, 0, 1, 1),
        cap=atlas.uv("grain", 0.2, 0.8, 0.8, 1.0),
        seed=seed,
    )


def hay_heap(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float = 1.4, h: float = 1.3, seed: int = 0) -> None:
    dome(b, atlas, "hay", x, y, r, r * 0.9, h, seed=seed, lump=0.15)


def rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 3.0, height: float = 2.6, levels: int = 2, seed: int = 0
) -> list[tuple[float, float, float]]:
    """A rack of two forked posts and horizontal poles. Returns points on the poles where things hang."""
    for sx in (-1, 1):
        b.post(
            place((sx * width / 2, 0.0, 0.0)),
            height,
            0.12,
            7,
            atlas.uv("post"),
            top_radius=0.1,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + sx,
        )
    spots = []
    for k in range(levels):
        z = height * (0.55 + 0.45 * k / max(levels - 1, 1)) - 0.1
        log(b, atlas, place((-width / 2 - 0.25, 0.0, z)), place((width / 2 + 0.25, 0.0, z)), 0.07, seed=seed + 5 + k)
        spots += [place((-width / 2 + width * (j + 0.5) / 4, 0.0, z)) for j in range(4)]
    return spots


def hanging_hide(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    at: tuple[float, float, float],
    width: float = 1.6,
    drop: float = 1.6,
    region: str = "hide_plain",
    seed: int = 0,
) -> None:
    """A hide hung over a pole at local height `at[2]`, falling on both sides."""
    ax, _, az = at
    u = atlas.uv(region, 0.05, 0.05, 0.95, 0.95)

    def skin(s: float, t: float, side: int) -> tuple[float, float, float]:
        sag = 0.06 * float(smooth_noise(s * 3, t * 2, seed=seed))
        return place(
            (ax + (s - 0.5) * width, side * (0.06 + 0.25 * t) + sag, az - t * drop * (1 - 0.25 * abs(2 * s - 1)))
        )

    for side in (-1, 1):
        b.grid(lambda s, t, side=side: skin(s, t, side), 5, 3, u, flip=side < 0, smooth=("hide", seed, side))
        b.grid(lambda s, t, side=side: skin(s, t, side), 5, 3, u, flip=side > 0, smooth=("hide_back", seed, side))


def shelter(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float,
    length: float,
    eave: float = 4.2,
    pitch: float = 38.0,
    seed: int = 0,
    walls: Sequence[str] = (),
) -> None:
    """An open-sided thatched shelter on posts: a small gabled roof along the local Y.

    `walls` lists the sides closed by wattle ('x-', 'x+', 'y-', 'y+')."""
    sub = MeshBuilder()
    hx, hy = width / 2, length / 2
    ridge = eave + 0.5 + (hx + 0.6) * math.tan(math.radians(pitch)) * 0.95
    roof = GabledRoof(
        ridge_z=ridge,
        eave_x=hx + 0.6,
        half_length=hy + 0.6,
        wall_half_length=hy,
        wall_x=hx,
        pitch_deg=pitch,
        thickness=0.5,
        cells_y=max(4, round(length / 1.0)),
        cells_x=4,
        tiles=max(1, round(length / 7.0)),
        ridge_width=0.6,
        seed=seed,
    )
    gabled_roof(sub, atlas, roof)
    post_top = roof.under_z(hx) + 0.05
    ny = max(2, round(length / 3.0) + 1)
    for sx in (-1, 1):
        for j in range(ny):
            y = -hy + 2 * hy * j / (ny - 1)
            sub.post(
                (sx * hx, y, 0.0),
                post_top,
                0.2,
                7,
                atlas.uv("post"),
                top_radius=0.17,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 10 * sx + j,
            )
        sub.box((sx * hx - 0.18, -hy - 0.2, post_top - 0.3), (sx * hx + 0.18, hy + 0.2, post_top), atlas.uv("post"))
    for gy in (-1, 1):
        sub.post(
            (0.0, gy * hy, 0.0),
            roof.under_z(0) + 0.05,
            0.22,
            7,
            atlas.uv("post"),
            top_radius=0.19,
            cap=atlas.uv("log_ends"),
            wobble=0.12,
            seed=seed + 40 + gy,
        )
        sub.box((-hx - 0.2, gy * hy - 0.17, post_top - 0.3), (hx + 0.2, gy * hy + 0.17, post_top), atlas.uv("post"))
    for wall in walls:
        if wall in ("x-", "x+"):
            sx = -1 if wall == "x-" else 1
            wattle_fence(sub, atlas, [(sx * hx, -hy), (sx * hx, hy)], height=post_top - 0.2, seed=seed + 60)
        else:
            sy = -1 if wall == "y-" else 1
            wattle_fence(sub, atlas, [(-hx, sy * hy), (hx, sy * hy)], height=post_top - 0.2, seed=seed + 70)
    sub.rotate_z(place.angle)
    sub.translate((place.x, place.y, 0.0))
    b.extend(sub)


def hearth(b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 1.1, seed: int = 0) -> None:
    """An open fire-place: a ring of cobbles round ash and a few charred logs."""
    for k in range(11):
        a = 2 * math.pi * k / 11 + seed
        rr = radius * (1 + 0.1 * math.sin(k * 2.3))
        _blob(b, (x + rr * math.cos(a), y + rr * math.sin(a), 0.0), 0.28, 0.24, atlas.uv("stones"), seed + k)
    disc(b, atlas, "dark", x, y, radius * 0.88, 0.05, 12)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5 + seed
        log(
            b,
            atlas,
            (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 0.25),
            (x + 1.2 * radius * math.cos(a), y + 1.2 * radius * math.sin(a), 0.32),
            0.1,
            region="charred",
            seed=seed + k,
        )


# ------------------------------------------------------------------ foundations and ruins


def site(
    b: MeshBuilder,
    atlas: Atlas,
    rect: tuple[float, float, float, float],
    posts: Sequence[tuple[float, float]],
    seed: int = 0,
    height: float = 2.4,
) -> None:
    """The building site: corner stakes and a cord round the plan `rect` (x0, y0, x1, y1), the post pits
    dug (dark holes in a ring of spoil) with every third post already standing."""
    x0, y0, x1, y1 = rect
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k, (cx, cy) in enumerate(corners):
        stake(b, atlas, cx, cy, 1.7, 0.13, seed=seed + k)
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        b.tube([(ax, ay, 1.45), (bx, by, 1.45)], [0.035, 0.035], 4, atlas.uv("cord"))
    rng = np.random.RandomState(seed)
    for k, (px, py) in enumerate(posts):
        dome(b, atlas, "earth", px, py, 0.75, 0.75, 0.22, seed=seed + 100 + k, sides=8, stacks=2)
        if k % 3 == 0:
            b.post(
                (px, py, 0.0),
                height * rng.uniform(0.8, 1.05),
                0.26,
                8,
                atlas.uv("post"),
                top_radius=0.23,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 200 + k,
            )
        else:
            disc(b, atlas, "dark", px, py, 0.4, 0.24, 8)


def ruin(
    b: MeshBuilder,
    atlas: Atlas,
    rects: Sequence[tuple[float, float, float, float]],
    posts: Sequence[tuple[float, float]],
    seed: int = 0,
    heap_height: float = 1.4,
) -> None:
    """What is left after a fire: charred stumps of the posts, the collapsed roof as a low heap of burnt
    thatch over each roofed rectangle (x0, y0, x1, y1), fallen rafters, lumps of fired daub. Prop points
    `smoke` and `embers` for the actor's particles."""
    rng = np.random.RandomState(seed)
    for k, (px, py) in enumerate(posts):
        h = rng.uniform(0.4, 2.2) if k % 4 else rng.uniform(2.0, 3.4)
        b.post(
            (px, py, 0.0),
            h,
            0.25,
            7,
            atlas.uv("charred"),
            top_radius=0.12,
            cap=atlas.uv("charred", 0.3, 0.3, 0.6, 0.6),
            wobble=0.25,
            seed=seed + k,
        )
    for k, (x0, y0, x1, y1) in enumerate(rects):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
        nx = max(4, round(hx * 2 / 1.5))
        ny = max(4, round(hy * 2 / 1.5))

        def heap(s: float, t: float, cx=cx, cy=cy, hx=hx, hy=hy, k=k) -> tuple[float, float, float]:
            x, y = cx + (s - 0.5) * 2 * hx, cy + (t - 0.5) * 2 * hy
            edge = min(s, 1 - s, t, 1 - t) * 2
            hgt = heap_height * min(1.0, edge * 3) * (0.6 + 0.4 * float(smooth_noise(x * 0.4, y * 0.4, seed=seed + k)))
            return x, y, max(0.02, hgt)

        def uv(i: int, j: int) -> tuple[float, float, float, float]:
            region = "charred" if (i * 7 + j * 3) % 5 else "underside"
            return atlas.uv(region, (i % 4) / 4, (j % 4) / 4, (i % 4 + 1) / 4, (j % 4 + 1) / 4)

        b.grid(heap, nx, ny, uv, smooth=("heap", k))
        # Fallen rafters across the heap (across its short side, as a roof falls), and lumps of daub fired red
        # by the blaze. A rafter is at most 12 m long: the long side of a wall's heap would throw 40 m poles.
        across, along = (hx, hy) if hx <= hy else (hy, hx)
        for j in range(max(3, round(along / 1.5))):
            t = -along + 2 * along * rng.uniform(0.05, 0.95)
            a = rng.uniform(-0.6, 0.6)
            ln = min(across * rng.uniform(0.9, 1.6), 6.0)
            if hx <= hy:
                sx, sy = cx - ln * math.cos(a), cy + t - ln * math.sin(a)
                ex, ey = cx + ln * math.cos(a), cy + t + ln * math.sin(a)
            else:
                sx, sy = cx + t - ln * math.sin(a), cy - ln * math.cos(a)
                ex, ey = cx + t + ln * math.sin(a), cy + ln * math.cos(a)
            log(
                b,
                atlas,
                (sx, sy, heap_height * rng.uniform(0.3, 0.9)),
                (ex, ey, rng.uniform(0.1, heap_height)),
                0.16,
                region="charred",
                seed=seed + 50 + j,
                caps=False,
            )
        for j in range(round(hy * 1.2)):
            side = rng.choice([-1, 1])
            px = cx + side * (hx + rng.uniform(-0.3, 0.9))
            py = cy - hy + 2 * hy * rng.uniform(0, 1)
            _blob(
                b,
                (px, py, 0.0),
                rng.uniform(0.3, 0.6),
                rng.uniform(0.2, 0.4),
                atlas.uv("daub_plain", 0.1, 0.1, 0.5, 0.5),
                seed + 300 + j,
            )
    x0, y0, x1, y1 = rects[0]
    b.prop_point("smoke", ((x0 + x1) / 2, (y0 + y1) / 2, heap_height))
    b.prop_point("embers", ((x0 + x1) / 2 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.3, heap_height * 0.6))


def house_posts(house: Longhouse, x_shift: float = 0.0, y_shift: float = 0.0) -> list[tuple[float, float]]:
    """Plan of the posts of a longhouse: the two wall rows and the three inner rows that carried the roof."""
    half = house.length / 2
    n = max(3, round(house.length / 2.6))
    posts = []
    for j in range(n):
        y = -half + 0.4 + (house.length - 0.8) * j / (n - 1)
        for x in (-house.wall_x, house.wall_x):
            posts.append((x + x_shift, y + y_shift))
        if j % 2 == 0:
            for x in (-house.wall_x * 0.45, 0.0, house.wall_x * 0.45):
                posts.append((x + x_shift, y + y_shift))
    return posts


# ------------------------------------------------------------------ crafts and goods


def half_log(
    b: MeshBuilder, atlas: Atlas, start: Sequence[float], end: Sequence[float], radius: float, seed: int = 0
) -> None:
    """Half of a split oak trunk lying on its bark, the split face up; `start` and `end` are on the split
    face, `radius` above the ground."""
    s, e = np.asarray(start, float), np.asarray(end, float)
    d = (e - s) / float(np.linalg.norm(e - s))
    side = np.array([-d[1], d[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    n = 8
    bark = atlas.uv("post")
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p0 = side * math.cos(a0) * radius - up * math.sin(a0) * radius
        p1 = side * math.cos(a1) * radius - up * math.sin(a1) * radius
        u0, u1 = bark[0] + (bark[2] - bark[0]) * k / n, bark[0] + (bark[2] - bark[0]) * (k + 1) / n
        b.polygon(
            [s + p0, s + p1, e + p1, e + p0],
            [(u0, bark[1]), (u1, bark[1]), (u1, bark[3]), (u0, bark[3])],
            smooth=("half", seed),
            outward_from=(s + e) / 2 + up * radius * 0.5,
        )
    face = [s + side * radius, e + side * radius, e - side * radius, s - side * radius]
    b.quad(*face, uv=atlas.uv("split", 0.1, 0.0, 0.5, 1.0), outward_from=(s + e) / 2 - up * radius)
    lu = atlas.uv("log_ends")
    for end_c, other in ((s, e), (e, s)):
        pts = [
            end_c + side * math.cos(math.pi * k / n) * radius - up * math.sin(math.pi * k / n) * radius
            for k in range(n + 1)
        ]
        uvs = [
            (
                lu[0] + (lu[2] - lu[0]) * (0.5 + 0.5 * math.cos(math.pi * k / n)),
                lu[1] + (lu[3] - lu[1]) * (0.5 - 0.5 * math.sin(math.pi * k / n)),
            )
            for k in range(n + 1)
        ]
        b.polygon(pts, uvs, outward_from=other)


def block(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 0.5, height: float = 1.0, seed: int = 0
) -> None:
    """A chopping block or seat: a short upright log."""
    b.post(
        (x, y, 0.0),
        height,
        radius,
        9,
        atlas.uv("post"),
        top_radius=radius * 0.97,
        cap=atlas.uv("log_ends"),
        wobble=0.06,
        seed=seed,
    )


def maul(b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, angle: float = 0.0, seed: int = 0) -> None:
    """A wooden maul lying down: a heavy club of root wood on a handle."""
    c, s = math.cos(angle), math.sin(angle)
    log(b, atlas, (x, y, z + 0.1), (x + 1.4 * c, y + 1.4 * s, z + 0.1), 0.07, seed=seed, caps=False)
    log(b, atlas, (x + 1.3 * c, y + 1.3 * s, z + 0.2), (x + 2.0 * c, y + 2.0 * s, z + 0.2), 0.22, seed=seed + 1)


def wedge(b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, seed: int = 0) -> None:
    """A wooden wedge driven into a split."""
    b.tube(
        [(x, y, z - 0.25), (x, y, z + 0.35)],
        [(0.03, 0.14), (0.12, 0.16)],
        4,
        atlas.uv("split"),
        cap=atlas.uv("log_ends"),
        seed=seed,
    )


def board(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    length: float,
    width: float,
    height: float = 0.9,
    angle: float = 0.0,
    seed: int = 0,
) -> float:
    """A plank laid on two blocks, a table for goods. Returns the height of its top."""
    c, s = math.cos(angle), math.sin(angle)
    for k in (-1, 1):
        block(b, atlas, x + k * length * 0.35 * c, y + k * length * 0.35 * s, 0.3, height - 0.12, seed=seed + k)
    hl, hw = length / 2, width / 2
    corners = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    pts = [(x + cx * c - cy * s, y + cx * s + cy * c) for cx, cy in corners]
    top = [(px, py, height) for px, py in pts]
    bot = [(px, py, height - 0.12) for px, py in pts]
    b.quad(*top, uv=atlas.uv("split", 0, 0, 1, 0.5), outward_from=(x, y, 0))
    for k in range(4):
        b.quad(
            bot[k],
            bot[(k + 1) % 4],
            top[(k + 1) % 4],
            top[k],
            uv=atlas.uv("planks", 0, 0, 0.12, 0.1),
            outward_from=(x, y, height - 0.06),
        )
    return height


def basket(
    b: MeshBuilder,
    atlas: Atlas,
    x: float,
    y: float,
    radius: float = 0.45,
    height: float = 0.7,
    fill: str | None = "grain",
    seed: int = 0,
) -> None:
    """A bark basket (bark bags are known from the Altscherbitz well), filled to the brim."""
    b.post(
        (x, y, 0.0),
        height,
        radius * 0.85,
        10,
        atlas.uv("bark", 0, 0, 1, 0.5),
        top_radius=radius,
        wobble=0.05,
        seed=seed,
    )
    if fill:
        dome(
            b, atlas, fill, x, y, radius * 0.95, radius * 0.95, 0.2, z=height - 0.06, seed=seed + 1, sides=10, stacks=2
        )


def pack_frame(b: MeshBuilder, atlas: Atlas, place: Place, seed: int = 0) -> None:
    """An exchange carrier's pack: a bundle tied to a frame of two poles, leaning on a block."""
    for sx in (-0.4, 0.4):
        log(b, atlas, place((sx, -0.3, 0.0)), place((sx, 0.5, 2.6)), 0.06, seed=seed)
    from .camps import bundle

    bundle(
        b,
        atlas,
        Place(place.x, place.y, place.angle + math.pi / 2),
        length=1.4,
        radius=0.42,
        seed=seed,
        region="hide_plain",
    )


def bead_strings(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    at: tuple[float, float, float],
    count: int = 4,
    drop: float = 1.1,
    seed: int = 0,
) -> None:
    """Strings of *Spondylus* beads hanging from a pole."""
    ax, ay, az = at
    for k in range(count):
        x = ax + (k - (count - 1) / 2) * 0.3
        pts = [place((x + 0.05 * math.sin(j + k), ay, az - drop * j / 5)) for j in range(6)]
        b.tube(pts, [0.06] * 6, 5, atlas.uv("shell"), seed=seed + k)


def grinding_slab(b: MeshBuilder, atlas: Atlas, x: float, y: float, angle: float = 0.0, seed: int = 0) -> None:
    """A sandstone slab for grinding adze blades, with a bowl of water beside it."""
    _blob(b, (x, y, 0.0), 1.1, 0.45, atlas.uv("stones", 0.2, 0.2, 0.8, 0.8), seed, squash=0.55, sides=9, stacks=2)
    c, s = math.cos(angle), math.sin(angle)
    stones(b, atlas, x + 0.2 * c, y + 0.2 * s, 0.4, 3, 0.16, "amphibolite", seed=seed + 1, height=0.0)
    bowl(b, atlas, x + 1.5 * c - 0.6 * s, y + 1.5 * s + 0.6 * c, seed=seed + 2)


def goods_hide(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float, depth: float, goods: str, seed: int = 0
) -> None:
    """A hide spread on the ground with goods laid out on it: `flint` blades and cores, `adze` blanks of
    amphibolite, `shell` beads and arm rings, `pots`."""
    u = atlas.uv("hide_plain", 0.05, 0.05, 0.95, 0.95)

    def surf(s: float, t: float) -> tuple[float, float, float]:
        return place(((s - 0.5) * width, (t - 0.5) * depth, 0.06 + 0.04 * float(smooth_noise(s * 3, t * 3, seed=seed))))

    b.grid(surf, 4, 4, u, smooth=("goods", seed))
    rng = np.random.RandomState(seed)
    n = 9 if goods != "pots" else 4
    for k in range(n):
        lx, ly = (rng.uniform(-0.38, 0.38) * width, rng.uniform(-0.38, 0.38) * depth)
        x, y, _ = place((lx, ly, 0.0))
        if goods == "flint":
            a = rng.uniform(0, math.pi)
            b.tube(
                [
                    (x - 0.35 * math.cos(a), y - 0.35 * math.sin(a), 0.14),
                    (x + 0.35 * math.cos(a), y + 0.35 * math.sin(a), 0.14),
                ],
                [(0.1, 0.03), (0.06, 0.02)],
                4,
                atlas.uv("flint", 0.6, 0.6, 0.9, 0.9),
                seed=seed + k,
            )
        elif goods == "adze":
            _blob(b, (x, y, 0.08), 0.32, 0.18, atlas.uv("amphibolite"), seed + k, squash=0.4, sides=6, stacks=2)
        elif goods == "shell":
            if k % 3 == 0:
                b.tube(ring(x, y, 0.3, 8, 0.16), [0.07] * 8, 5, atlas.uv("shell"), closed=True, seed=seed + k)
            else:
                _blob(b, (x, y, 0.08), 0.2, 0.12, atlas.uv("shell"), seed + k, sides=6, stacks=2)
        else:
            bowl(b, atlas, x, y, scale=0.9, seed=seed + k, z=0.05)


# ------------------------------------------------------------------ tall yard features (silhouettes)


def stook(b: MeshBuilder, atlas: Atlas, x: float, y: float, count: int = 6, height: float = 3.6, seed: int = 0) -> None:
    """Sheaves stood up leaning together to dry in the field or the yard, ears up."""
    for k in range(count):
        a = 2 * math.pi * k / count + seed
        foot = (x + 0.75 * math.cos(a), y + 0.75 * math.sin(a), 0.0)
        top = (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), height)
        mid = tuple((np.asarray(foot) + np.asarray(top)) / 2)
        b.tube(
            [foot, mid, top],
            [0.42, 0.3, 0.5],
            7,
            atlas.uv("grain", 0, 0, 1, 1),
            cap=atlas.uv("grain", 0.2, 0.8, 0.8, 1.0),
            seed=seed + k,
        )


def sheaf_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 5.2, height: float = 7.2, seed: int = 0
) -> None:
    """A tall drying rack of two posts and three poles, sheaves hung head down from each pole
    (a reconstruction: drying before threshing and storage)."""
    spots = rack(b, atlas, place, width=width, height=height, levels=3, seed=seed)
    rng = np.random.RandomState(seed)
    for k, (sx, sy, sz) in enumerate(spots):
        for d in (-0.35, 0.35):
            lx = d * math.cos(place.angle)
            ly = d * math.sin(place.angle)
            ln = rng.uniform(1.3, 1.7)
            b.tube(
                [(sx + lx, sy + ly, sz + 0.1), (sx + lx, sy + ly, sz - ln * 0.5), (sx + lx, sy + ly, sz - ln)],
                [0.18, 0.24, 0.32],
                6,
                atlas.uv("grain", 0, 0, 1, 1),
                cap=atlas.uv("grain", 0.2, 0.8, 0.8, 1.0),
                seed=seed + 10 * k + (d > 0),
            )


def plank_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 4.6, height: float = 6.4, boards: int = 8, seed: int = 0
) -> None:
    """Split oak planks stood on end against a frame of two posts and a pole: fresh boards drying."""
    for sx in (-1, 1):
        b.post(
            place((sx * width / 2, 0.0, 0.0)),
            height,
            0.2,
            7,
            atlas.uv("post"),
            top_radius=0.16,
            cap=atlas.uv("log_ends"),
            wobble=0.1,
            seed=seed + sx,
        )
    log(b, atlas, place((-width / 2 - 0.3, 0.0, height - 0.3)), place((width / 2 + 0.3, 0.0, height - 0.3)), 0.12)
    rng = np.random.RandomState(seed)
    w = (width - 0.4) / boards
    for k in range(boards):
        x = -width / 2 + 0.2 + (k + 0.5) * w
        top = height - 0.3 - rng.uniform(0.0, 0.9)
        foot = place((x, rng.uniform(2.1, 2.5), 0.0))  # leaning enough for the tube to keep its width along X
        head = place((x + rng.uniform(-0.1, 0.1), -0.22, top))
        u = 0.3 + 0.7 * (k % 4) / 4
        b.tube([foot, head], [(w * 0.46, 0.09), (w * 0.44, 0.08)], 8, atlas.uv("split", u, 0.0, u + 0.17, 1.0))


def haft_rack(
    b: MeshBuilder, atlas: Atlas, place: Place, width: float = 4.0, height: float = 5.4, seed: int = 0
) -> None:
    """A rack of long hafts (ash and maple for adzes, shafts) stood up to season, leaning on a pole."""
    for sx in (-1, 1):
        b.post(
            place((sx * width / 2, 0.0, 0.0)),
            height * 0.8,
            0.16,
            7,
            atlas.uv("post"),
            top_radius=0.13,
            cap=atlas.uv("log_ends"),
            seed=seed + sx,
        )
    log(b, atlas, place((-width / 2 - 0.2, 0.0, height * 0.75)), place((width / 2 + 0.2, 0.0, height * 0.75)), 0.09)
    rng = np.random.RandomState(seed)
    for k in range(11):
        x = -width / 2 + 0.3 + (width - 0.6) * k / 10 + rng.uniform(-0.1, 0.1)
        foot = place((x + rng.uniform(-0.2, 0.2), 1.2 + rng.uniform(0, 0.3), 0.0))
        top = place((x + rng.uniform(-0.3, 0.3), -0.25, height * rng.uniform(0.9, 1.05)))
        log(b, atlas, foot, top, 0.07, region="split", seed=seed + 10 + k)


def hide_frame(
    b: MeshBuilder,
    atlas: Atlas,
    place: Place,
    width: float = 3.4,
    height: float = 4.2,
    region: str = "hide_plain",
    seed: int = 0,
) -> None:
    """A hide laced into a frame of four poles to dry and be scraped, standing upright."""
    z0, z1 = 0.6, 0.6 + height
    for sx in (-1, 1):
        log(b, atlas, place((sx * width / 2, 0.0, 0.0)), place((sx * width / 2, 0.0, z1 + 0.5)), 0.11, seed=seed + sx)
    for zz in (z0, z1):
        log(b, atlas, place((-width / 2 - 0.3, 0.0, zz)), place((width / 2 + 0.3, 0.0, zz)), 0.09, seed=seed + 5)
    u = atlas.uv(region, 0.04, 0.04, 0.96, 0.96)

    def skin(s: float, t: float) -> tuple[float, float, float]:
        x = (s - 0.5) * (width - 0.5) * (1 - 0.12 * math.sin(math.pi * t) ** 2)
        z = z0 + 0.25 + t * (height - 0.5)
        return place((x, 0.04 * math.sin(s * 7 + t * 5 + seed), z))

    b.grid(skin, 5, 5, u, smooth=("frame", seed))
    b.grid(skin, 5, 5, u, flip=True, smooth=("frame_back", seed))


def pot_stack(b: MeshBuilder, atlas: Atlas, x: float, y: float, seed: int = 0) -> None:
    """Pots for exchange stacked in a pyramid of three rows, mouths down on the top rows."""
    rng = np.random.RandomState(seed)
    for row, (n, z) in enumerate(((4, 0.0), (3, 0.82), (1, 1.62))):
        for k in range(n):
            px = x + (k - (n - 1) / 2) * 1.0 + rng.uniform(-0.05, 0.05)
            sub = MeshBuilder()
            jar(sub, atlas, 0.0, 0.0, scale=0.95, seed=seed + 10 * row + k)
            sub.translate((px, y + (0.25 if row == 1 else 0.0), z))
            b.extend(sub)


def goods_pole(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, height: float = 9.0, angle: float = 0.0, seed: int = 0
) -> None:
    """A tall pole with a crossbar at the head of the Exchange place: strings of shell beads and a painted
    hide hang from it, seen from afar (a reconstruction)."""
    b.post(
        (x, y, 0.0),
        height,
        0.26,
        8,
        atlas.uv("post"),
        top_radius=0.2,
        cap=atlas.uv("log_ends"),
        wobble=0.08,
        seed=seed,
    )
    place = Place(x, y, angle)
    bar = height - 1.0
    log(b, atlas, place((-1.8, 0.0, bar)), place((1.8, 0.0, bar)), 0.1, seed=seed + 1)
    bead_strings(b, atlas, place, (-1.0, 0.0, bar - 0.1), count=3, drop=2.6, seed=seed + 2)
    hanging_hide(b, atlas, place, (0.9, 0.0, bar), width=1.6, drop=2.6, region="hide", seed=seed + 3)
