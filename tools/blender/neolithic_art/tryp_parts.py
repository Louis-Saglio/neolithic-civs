"""Parts of the Cucuteni-Trypillia buildings, at game scale, on the civilisation's atlas (`tryp_atlas`).

Archaeology (docs/research/cucuteni-trypillia.md, section 3.2; docs/civs/cucuteni-trypillia.md, section 14):
a rectangular timber-framed house standing on a clay platform (*ploshchadka*), its walls of clay over
split timber, plastered and painted white and red with lines and triangles stressing beams, doors and
windows; a wooden door with a clay threshold; one round window in the wall opposite the entrance; clay
cornices; wooden cattle-horn finials on some façades (house models). The reed-thatched pitched roof is the
experiments' (a hypothesis: no roof survives); its ridge sealed with red clay is a hypothesis too.

Scale (docs/DEVELOPER_GUIDE.md, section Art): heights 1.5 to 2 times the real ones, things people handle
scaled like the people (about 2.2). Axes as in `geometry.py`: X across, Y along the house (the door at
+Y), Z up, metres.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import lbk_ground as ground
from .camps import _blob, pot
from .geometry import MeshBuilder
from .lbk_parts import HANDLE, disc, log, plank_row, stake, wall_grid
from .parts import GabledRoof, gabled_roof
from .texture import Atlas, smoothstep


@dataclass
class TrypHouse:
    """A house on its platform. `length` is along Y between the outer faces of the gables, `wall_x` the outer
    face of the long walls. `storeys` 2 gives the Talianky reconstruction: a timber-framed lower cabin of oak
    boards under a clay floor and a daub upper storey (section 3.2)."""

    length: float = 17.0
    wall_x: float = 3.4
    platform: float = 0.6  # height of the clay platform's top
    platform_out: float = 0.55  # how far it reaches beyond the walls
    threshold: float = 1.6  # the platform runs on before the door as a clay threshold
    plate_top: float = 5.0  # top of the walls, under the thatch
    pitch: float = 40.0
    thatch: float = 0.7
    overhang_x: float = 0.9
    overhang_y: float = 0.9
    door_half: float = 1.05
    door_height: float = 3.9  # above the platform
    storeys: int = 1
    floor_z: float = 4.0  # two storeys: underside of the upper clay floor
    floor_thick: float = 0.55
    horns: bool = False  # cattle-horn finials on the front gable (house models, section 3.2)
    back_horns: bool = False
    windows: int = 2  # small windows per long wall (upper storey for two storeys)
    horn_span: float = 2.2
    seed: int = 1

    @property
    def half(self) -> float:
        return self.length / 2

    @property
    def slope(self) -> float:
        return math.tan(math.radians(self.pitch))

    @property
    def ridge_z(self) -> float:
        return self.plate_top + self.thatch + self.wall_x * self.slope

    def roof(self) -> GabledRoof:
        tiles = max(1, round((self.length + 2 * self.overhang_y) / 6.5))
        return GabledRoof(
            ridge_z=self.ridge_z,
            eave_x=self.wall_x + self.overhang_x,
            half_length=self.half + self.overhang_y,
            wall_half_length=self.half,
            wall_x=self.wall_x,
            pitch_deg=self.pitch,
            thickness=self.thatch,
            cells_y=tiles * 7,
            cells_x=8,
            tiles=tiles,
            ridge_width=0.85,
            seed=self.seed,
        )

    def footprint(self) -> tuple[float, float, float, float]:
        """The platform's rectangle (x0, y0, x1, y1), threshold included."""
        o = self.platform_out
        return (-self.wall_x - o, -self.half - o, self.wall_x + o, self.half + o + self.threshold)


def clay_platform(b: MeshBuilder, atlas: Atlas, rect: tuple[float, float, float, float], z: float, seed: int = 0):
    """The clay platform: a slab with rounded, uneven edges, its sides fired clay over a bed of logs, its top
    the red-painted floor plaster."""
    x0, y0, x1, y1 = rect
    rng = np.random.RandomState(seed)
    n_x, n_y = max(4, round((x1 - x0) / 1.2)), max(4, round((y1 - y0) / 1.2))
    pts = []
    for k in range(n_x):
        pts.append((x0 + (x1 - x0) * k / n_x, y0))
    for k in range(n_y):
        pts.append((x1, y0 + (y1 - y0) * k / n_y))
    for k in range(n_x):
        pts.append((x1 - (x1 - x0) * k / n_x, y1))
    for k in range(n_y):
        pts.append((x0, y1 - (y1 - y0) * k / n_y))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    jitter = [float(j) for j in rng.uniform(-0.12, 0.12, len(pts))]
    out = []
    for (px, py), j in zip(pts, jitter, strict=True):
        dx, dy = px - cx, py - cy
        d = math.hypot(dx, dy) or 1.0
        out.append((px + dx / d * j, py + dy / d * j))
    side = atlas.uv("platform", 0, 0.02, 1, 0.48)
    m = len(out)
    for k in range(m):
        (ax, ay), (bx, by) = out[k], out[(k + 1) % m]
        u0 = (k % 6) / 6
        su = (side[0] + (side[2] - side[0]) * u0, side[1], side[0] + (side[2] - side[0]) * (u0 + 1 / 6), side[3])
        # The edge leans out at its foot (slumped clay).
        fx, fy = (ax + bx) / 2 - cx, (ay + by) / 2 - cy
        fd = math.hypot(fx, fy) or 1.0
        lean = (fx / fd * 0.25, fy / fd * 0.25)
        b.quad(
            (ax + lean[0], ay + lean[1], 0.0),
            (bx + lean[0], by + lean[1], 0.0),
            (bx, by, z),
            (ax, ay, z),
            uv=su,
            outward_from=(cx, cy, z / 2),
        )
    top = atlas.uv("platform", 0.0, 0.55, 1.0, 0.98)
    uvs = [
        (top[0] + (top[2] - top[0]) * (px - x0) / (x1 - x0), top[1] + (top[3] - top[1]) * (py - y0) / (y1 - y0))
        for px, py in out
    ]
    # A fan from the centre (the outline is convex but has many corners).
    cu, cv = (top[0] + top[2]) / 2, (top[1] + top[3]) / 2
    for k in range(m):
        b.polygon(
            [(cx, cy, z), (*out[k], z), (*out[(k + 1) % m], z)],
            [(cu, cv), uvs[k], uvs[(k + 1) % m]],
            outward_from=(cx, cy, z - 1.0),
        )


def painted_gable(
    b: MeshBuilder,
    atlas: Atlas,
    roof: GabledRoof,
    y_in: float,
    y_out: float,
    half_width: float,
    z_floor: float,
    wall_top: float,
    door: tuple[float, float] | None = None,
    region: str = "daub",
) -> None:
    """A gable wall: below the wall plate the painted wall of `region` (its v mapped to the height, so the
    plinth and the frieze stay where they are on the long walls, also round a doorway), above it the painted
    `gable` region, whose chevrons follow the roof's slopes."""
    edge = atlas.uv("clay_red", 0.1, 0.1, 0.9, 0.9)
    hw = half_width
    span = wall_top - z_floor

    def rect(xa: float, xb: float, za: float, zb: float) -> None:
        u = atlas.uv(
            region, (xa + hw) / (2 * hw) * 0.9, (za - z_floor) / span, (xb + hw) / (2 * hw) * 0.9, (zb - z_floor) / span
        )
        b.prism_xz([(xa, za), (xb, za), (xb, zb), (xa, zb)], y_in, y_out, u, edge)

    if span <= 0.05:
        pass  # a gable triangle alone (an open porch)
    elif door:
        dw, dh = door
        rect(-hw, -dw, z_floor, wall_top)
        rect(dw, hw, z_floor, wall_top)
        rect(-dw, dw, z_floor + dh, wall_top)
    else:
        rect(-hw, hw, z_floor, wall_top)
    top = roof.under_z(0.0)
    reach = (top - wall_top) / roof.slope  # where the slope's underside meets the wall plate
    outline = [(-hw, wall_top), (hw, wall_top), (hw, roof.under_z(hw)), (0.0, top), (-hw, roof.under_z(hw))]
    uv = atlas.uv("gable", 0.5 - hw / (2 * reach), 0.0, 0.5 + hw / (2 * reach), 1.0)
    b.prism_xz(outline, y_in, y_out, uv, edge)


def round_window(b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, r: float, outward: int) -> None:
    """The round window of a gable (opposite the door): a dark opening in a red clay ring (section 3.2)."""
    n = 14
    face = y + outward * 0.06
    pts = [(x + r * math.cos(2 * math.pi * k / n), face, z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    d = atlas.uv("dark", 0.1, 0.1, 0.9, 0.9)
    b.polygon(pts, [((d[0] + d[2]) / 2, (d[1] + d[3]) / 2)] * n, outward_from=(x, y - outward, z))
    b.tube(
        [
            (
                x + (r + 0.12) * math.cos(2 * math.pi * k / n),
                face + outward * 0.04,
                z + (r + 0.12) * math.sin(2 * math.pi * k / n),
            )
            for k in range(n)
        ],
        [0.16] * n,
        6,
        atlas.uv("clay_red"),
        closed=True,
        up=(0.0, 1.0, 0.0),
    )


def side_window(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, outward: int, w: float = 0.55, h: float = 0.5
):
    """A small window in a long wall: a dark opening framed by a broad band of red paint (section 3.2)."""
    for pad, region, off in ((0.28, "clay_red", 0.07), (0.0, "dark", 0.1)):
        xf = x + outward * off
        b.quad(
            (xf, y - w - pad, z - pad),
            (xf, y + w + pad, z - pad),
            (xf, y + w + pad, z + 2 * h + pad),
            (xf, y - w - pad, z + 2 * h + pad),
            uv=atlas.uv(region, 0.1, 0.1, 0.9, 0.9),
            outward_from=(x - outward, y, z + h),
        )


def doorway(b: MeshBuilder, atlas: Atlas, y_out: float, y_in: float, half: float, z0: float, height: float, seed: int):
    """A door of oak boards standing ajar in a dark doorway, its posts and lintel plastered red, a clay
    threshold (section 3.2)."""
    b.quad(
        (-half, y_in, z0),
        (half, y_in, z0),
        (half, y_in, z0 + height),
        (-half, y_in, z0 + height),
        uv=atlas.uv("dark", 0.1, 0.1, 0.9, 0.9),
    )
    red = atlas.uv("clay_red")
    for sx in (-1, 1):
        x_lo, x_hi = (half - 0.02, half + 0.3) if sx > 0 else (-half - 0.3, -half + 0.02)
        b.box((x_lo, y_in, z0), (x_hi, y_out + 0.16, z0 + height + 0.32), red)
    b.box((-half - 0.3, y_in, z0 + height), (half + 0.3, y_out + 0.18, z0 + height + 0.42), red)
    # The leaf, opened inwards by a third: boards on a frame, seen through the doorway.
    a = math.radians(55)
    hinge = (-half + 0.05, y_in + 0.02)
    width = 2 * half - 0.1
    tip = (hinge[0] + width * math.cos(a), hinge[1] - width * math.sin(a))
    planks = atlas.uv("planks", 0.0, 0.05, 0.5, 0.95)
    for flip in (False, True):
        pts = [(*hinge, z0 + 0.05), (*tip, z0 + 0.05), (*tip, z0 + height - 0.1), (*hinge, z0 + height - 0.1)]
        if flip:
            pts = pts[::-1]
        b.quad(*pts, uv=planks if not flip else (planks[2], planks[1], planks[0], planks[3]))
    del seed


def horn_finial(b: MeshBuilder, atlas: Atlas, x: float, y: float, z: float, span: float, outward: int, seed: int = 0):
    """A pair of wooden cattle horns at a gable's apex, painted pale with red tips (house models, section 3.2):
    a frontal plaque with two horns curving up and out."""
    rng = np.random.RandomState(seed)
    _blob(
        b,
        (x, y + outward * 0.15, z - 0.2),
        span * 0.18,
        span * 0.3,
        atlas.uv("daub_plain", 0.1, 0.2, 0.6, 0.8),
        seed,
        squash=0.9,
        sides=8,
        stacks=3,
    )
    for side in (-1, 1):
        path = [
            (x + side * span * 0.08, y + outward * 0.2, z),
            (x + side * span * 0.32, y + outward * 0.35, z + span * 0.18),
            (x + side * span * 0.5, y + outward * 0.35, z + span * 0.5),
            (x + side * span * 0.44, y + outward * 0.3, z + span * (0.78 + rng.uniform(-0.03, 0.03))),
        ]
        b.tube(
            path,
            [span * 0.11, span * 0.085, span * 0.06, span * 0.02],
            7,
            atlas.uv("bone", 0.1, 0.1, 0.9, 0.9),
            cap=atlas.uv("clay_red"),
        )
        tip = path[-2:]
        b.tube([tip[0], tip[1]], [span * 0.062, span * 0.022], 7, atlas.uv("clay_red"), cap=atlas.uv("clay_red"))


def trypillia_house(b: MeshBuilder, atlas: Atlas, house: TrypHouse) -> GabledRoof:
    """The whole house: platform, walls (one or two storeys), gables with the door (+Y) and the round window
    (-Y), long-wall windows, the roof with its clay ridge, horn finials. Prop points `smoke` (from the ridge
    over the oven, near the door) and `garrisoned` (by the door)."""
    roof = house.roof()
    gabled_roof(b, atlas, roof)
    h, wx, pz = house.half, house.wall_x, house.platform
    clay_platform(b, atlas, house.footprint(), pz, seed=house.seed)
    wall_top = house.plate_top - 0.25
    post_uv = atlas.uv("post")
    upper = house.storeys > 1
    z_daub = house.floor_z + house.floor_thick if upper else pz
    for side in (-1, 1):
        # Wall plate: a clay cornice under the eaves (clay cornices tempered with chaff, section 3.2).
        x_lo, x_hi = (wx - 0.35, wx + 0.25) if side > 0 else (-wx - 0.25, -wx + 0.35)
        b.box((x_lo, -h - 0.2, wall_top - 0.05), (x_hi, h + 0.2, house.plate_top), atlas.uv("clay_red"))
        if upper:
            # The lower cabin: oak boards between posts, as the Talianky reconstruction's ground floor.
            plank_row(
                b,
                atlas,
                side * (wx - 0.15),
                -h + 0.2,
                h - 0.2,
                house.floor_z - pz,
                side,
                board=0.55,
                seed=house.seed * 7 + side,
            )
            for k in range(round(house.length / 2.4) + 1):
                y = -h + 0.3 + (house.length - 0.6) * k / round(house.length / 2.4)
                b.post(
                    (side * (wx - 0.05), y, pz),
                    house.floor_z - pz,
                    0.24,
                    7,
                    post_uv,
                    top_radius=0.22,
                    cap=atlas.uv("log_ends"),
                    wobble=0.1,
                    seed=house.seed * 50 + k + side,
                )
            # The clay floor of the upper storey, the joists' ends showing under it.
            b.box(
                (-wx - 0.25 if side < 0 else wx - 0.4, -h - 0.25, house.floor_z),
                (-wx + 0.4 if side < 0 else wx + 0.25, h + 0.25, house.floor_z + house.floor_thick),
                {
                    "x+" if side > 0 else "x-": atlas.uv("platform", 0, 0.05, 1, 0.45),
                    "z+": atlas.uv("platform", 0, 0.6, 1, 0.9),
                    "z-": atlas.uv("dark"),
                },
            )
            for k in range(round(house.length / 1.1) + 1):
                y = -h + 0.2 + (house.length - 0.4) * k / round(house.length / 1.1)
                log(
                    b,
                    atlas,
                    (side * (wx - 0.3), y, house.floor_z - 0.12),
                    (side * (wx + 0.5), y, house.floor_z - 0.12),
                    0.13,
                    seed=house.seed * 90 + k,
                )
        # The painted wall repeats about as wide as it is tall times 1.2, so that tall halls keep its proportions.
        tile = max(5.2, (wall_top - z_daub) * 1.2)
        wall_grid(b, atlas, "daub", side * wx, -h, h, z_daub, wall_top, side, tile_length=tile, seed=house.seed + side)
        n = house.windows
        for k in range(n):
            y = -h + house.length * (k + 0.5) / n + (0.8 if k % 2 else -0.8)
            side_window(b, atlas, side * wx, y, z_daub + (wall_top - z_daub) * 0.4, side)
    # Gables: the front with the door, the back with the round window.
    t = 0.4
    if upper:
        # Front: the boards of the cabin with the door; above the floor, the painted gable.
        plank_row_gable(b, atlas, h - 0.2, wx, pz, house.floor_z, (house.door_half, house.door_height), house.seed)
        plank_row_gable(b, atlas, -h + 0.2, wx, pz, house.floor_z, None, house.seed + 3)
        for y_end in (h, -h):
            b.box(
                (-wx - 0.25, y_end - 0.4 if y_end > 0 else y_end - 0.25, house.floor_z),
                (wx + 0.25, y_end + 0.25 if y_end > 0 else y_end + 0.4, house.floor_z + house.floor_thick),
                atlas.uv("platform", 0, 0.05, 1, 0.45),
            )
        painted_gable(b, atlas, roof, h - t, h, wx, z_daub, wall_top)
        painted_gable(b, atlas, roof, -h + t, -h, wx, z_daub, wall_top)
        doorway(b, atlas, h - 0.15, h - 0.55, house.door_half, pz, house.door_height - pz, house.seed)
        round_window(b, atlas, 0.0, -h, z_daub + (wall_top - z_daub) * 0.5, 0.55, -1)
    else:
        painted_gable(b, atlas, roof, h - t, h, wx, pz, wall_top, door=(house.door_half, house.door_height))
        doorway(b, atlas, h, h - t, house.door_half, pz, house.door_height, house.seed)
        painted_gable(b, atlas, roof, -h + t, -h, wx, pz, wall_top)
        round_window(b, atlas, 0.0, -h, pz + (wall_top - pz) * 0.55, 0.6, -1)
    apex = roof.ridge_z - 0.2
    if house.horns:
        horn_finial(b, atlas, 0.0, roof.half_length - 0.1, apex, house.horn_span, 1, seed=house.seed)
    if house.back_horns:
        horn_finial(b, atlas, 0.0, -roof.half_length + 0.1, apex, house.horn_span, -1, seed=house.seed + 1)
    b.prop_point("smoke", (0.0, h * 0.45, roof.ridge_z + 0.5))
    b.prop_point("garrisoned", (wx + 0.9, h + house.platform_out + 0.4, 0.0))
    return roof


def plank_row_gable(
    b: MeshBuilder, atlas: Atlas, y: float, wx: float, z0: float, z1: float, door: tuple[float, float] | None, seed: int
) -> None:
    """The boarded end wall of a two-storey house's lower cabin, with an optional doorway."""
    rng = np.random.RandomState(seed)
    count = round(2 * wx / 0.55)
    width = 2 * wx / count
    for k in range(count):
        x0, x1 = -wx + k * width + 0.015, -wx + (k + 1) * width - 0.015
        u = (k % 8) / 8
        uv = atlas.uv("planks", u, 0.0, u + 1 / 8, 0.98)
        lo = z0
        if door and x1 > -door[0] and x0 < door[0]:
            lo = z0 + door[1]
            if lo >= z1:
                continue
        b.box(
            (x0, y - 0.16, lo),
            (x1, y + 0.16 * rng.uniform(0.9, 1.1), z1),
            {"y+": uv, "y-": uv, "z+": atlas.uv("log_ends"), "x+": uv, "x-": uv},
        )


def painted_jar(b: MeshBuilder, atlas: Atlas, x: float, y: float, scale: float = 1.0, z: float = 0.0, seed: int = 0):
    """A large painted storage jar (section 6), at handling scale."""
    sub = MeshBuilder()
    pot(sub, atlas, x, y, radius=0.3 * HANDLE * scale, height=0.6 * HANDLE * scale, seed=seed)
    sub.translate((0.0, 0.0, z))
    b.extend(sub)


def binocular_vessel(
    b: MeshBuilder, atlas: Atlas, x: float, y: float, angle: float = 0.0, scale: float = 1.0, seed: int = 0
):
    """A binocular vessel: two painted bowls on hollow stands joined by bridges (section 6)."""
    c, s = math.cos(angle), math.sin(angle)
    r = 0.16 * HANDLE * scale
    for side in (-1, 1):
        px, py = x + side * r * 1.15 * c, y + side * r * 1.15 * s
        pot(b, atlas, px, py, radius=r, height=0.5 * HANDLE * scale, seed=seed + side)
    b.box(
        (x - r * 0.4, y - 0.06, 0.25 * HANDLE * scale),
        (x + r * 0.4, y + 0.06, 0.32 * HANDLE * scale),
        atlas.uv("pot", 0, 0.4, 0.2, 0.8),
    )


def figure_sherds(b: MeshBuilder, atlas: Atlas, x: float, y: float, r: float, count: int, seed: int = 0) -> None:
    """Broken painted sherds strewn on the ground."""
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0, 1))
        _blob(
            b,
            (x + d * math.cos(a), y + d * math.sin(a), 0.02),
            rng.uniform(0.18, 0.32),
            0.06,
            atlas.uv("pot", 0.1, 0.45, 0.4, 0.8),
            seed + k,
            squash=0.3,
            sides=5,
            stacks=1,
        )


def grinding_trough(b: MeshBuilder, atlas: Atlas, x: float, y: float, angle: float = 0.0, seed: int = 0) -> None:
    """A clay box framing a sandstone grinding slab (section 3.2: troughs with embedded grain graters)."""
    c, s = math.cos(angle), math.sin(angle)
    hw, hl, hh = 0.55 * 1.6, 0.9 * 1.6, 0.5

    def p(u: float, v: float, z: float) -> tuple[float, float, float]:
        return (x + u * c - v * s, y + u * s + v * c, z)

    clay = atlas.uv("daub_plain", 0.1, 0.1, 0.4, 0.4)
    corners = [(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)]
    for k in range(4):
        (ua, va), (ub, vb) = corners[k], corners[(k + 1) % 4]
        b.quad(p(ua, va, 0), p(ub, vb, 0), p(ub, vb, hh), p(ua, va, hh), uv=clay, outward_from=p(0, 0, hh / 2))
    inner = [(-hw + 0.18, -hl + 0.18), (hw - 0.18, -hl + 0.18), (hw - 0.18, hl - 0.18), (-hw + 0.18, hl - 0.18)]
    for k in range(4):
        (ua, va), (ub, vb), (uc, vc), (ud, vd) = corners[k], corners[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        b.quad(p(ua, va, hh), p(ub, vb, hh), p(uc, vc, hh), p(ud, vd, hh), uv=clay, outward_from=p(0, 0, -1))
    slab = atlas.uv("amphibolite")
    b.quad(*(p(u, v, hh * 0.7) for u, v in inner), uv=slab, outward_from=p(0, 0, -1))
    _blob(b, p(0.1, 0.2, hh * 0.75), 0.3, 0.18, atlas.uv("amphibolite"), seed, squash=0.6, sides=6, stacks=2)


def oven(b: MeshBuilder, atlas: Atlas, x: float, y: float, radius: float = 1.4, angle: float = 0.0, seed: int = 0):
    """A domed clay oven plastered white, its mouth framed red (ovens with three to five coats of plaster,
    section 3.2)."""
    from .lbk_parts import dome

    dome(
        b,
        atlas,
        "daub_plain",
        x,
        y,
        radius,
        radius * 1.1,
        radius * 1.1,
        seed=seed,
        sides=14,
        stacks=6,
        uv=atlas.uv("daub_plain", 0.05, 0.1, 0.6, 0.9),
    )
    mx, my = x + radius * 0.92 * math.cos(angle), y + radius * 0.92 * math.sin(angle)
    nx, ny = math.cos(angle), math.sin(angle)
    tx, ty = -ny, nx
    w, hgt = radius * 0.42, radius * 0.6
    for pad, region, off in ((0.2, "clay_red", 0.0), (0.0, "dark", 0.04)):
        pts = [
            (mx - tx * (w + pad) + nx * off, my - ty * (w + pad) + ny * off, 0.05),
            (mx + tx * (w + pad) + nx * off, my + ty * (w + pad) + ny * off, 0.05),
            (mx + tx * (w + pad) * 0.7 + nx * off, my + ty * (w + pad) * 0.7 + ny * off, hgt + pad),
            (mx - tx * (w + pad) * 0.7 + nx * off, my - ty * (w + pad) * 0.7 + ny * off, hgt + pad),
        ]
        b.quad(*pts, uv=atlas.uv(region, 0.1, 0.1, 0.9, 0.9), outward_from=(x, y, hgt / 2))
    disc(b, atlas, "dark", mx + nx * 0.55, my + ny * 0.55, 0.5, 0.02, 8)


# ------------------------------------------------------------------ foundations and ruins


def house_site(b: MeshBuilder, atlas: Atlas, house: TrypHouse, seed: int = 0, stage: float = 0.5) -> None:
    """A house going up: the platform's bed of split logs laid on sleeper beams, clay heaped on part of it,
    the first wall posts standing, a cord round the plan (no post-holes: section 3.2)."""
    x0, y0, x1, y1 = house.footprint()
    rng = np.random.RandomState(seed)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k, (cx, cy) in enumerate(corners):
        stake(b, atlas, cx, cy, 1.8, 0.13, seed=seed + k)
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        b.tube([(ax, ay, 1.5), (bx, by, 1.5)], [0.035, 0.035], 4, atlas.uv("cord"))
    for sx in (-1, 0, 1):
        log(
            b,
            atlas,
            (sx * house.wall_x * 0.8, -house.half, 0.22),
            (sx * house.wall_x * 0.8, house.half, 0.22),
            0.22,
            seed=seed + 10 + sx,
        )
    n = round(house.length / 0.55)
    for k in range(n):
        y = -house.half + 0.3 + (house.length - 0.6) * k / (n - 1)
        if k > n * stage:
            break
        log(
            b,
            atlas,
            (-house.wall_x - 0.2, y, 0.5),
            (house.wall_x + 0.2, y + rng.uniform(-0.05, 0.05), 0.5),
            0.2,
            region="split",
            seed=seed + 40 + k,
            caps=True,
        )
    from .lbk_parts import dome

    dome(
        b,
        atlas,
        "earth",
        0.0,
        -house.half * 0.55,
        house.wall_x * 0.9,
        house.half * 0.35,
        0.9,
        seed=seed + 2,
        sides=12,
        stacks=3,
        uv=atlas.uv("platform", 0, 0.05, 1, 0.45),
    )
    for k in range(4):
        y = -house.half + 0.4 + k * 2.4
        for sx in (-1, 1):
            b.post(
                (sx * house.wall_x, y, 0.0),
                house.plate_top * rng.uniform(0.75, 1.0),
                0.22,
                7,
                atlas.uv("post"),
                top_radius=0.2,
                cap=atlas.uv("log_ends"),
                wobble=0.12,
                seed=seed + 80 + k * 2 + sx,
            )


def burnt_house(
    b: MeshBuilder, atlas: Atlas, house: TrypHouse, seed: int = 0, height: float = 1.6, fresh: bool = True
) -> None:
    """What the fire leaves of a house: the platform under a heap of fired daub (orange, black, vitrified),
    burnt wall stumps standing at the corners, charred roof timbers across the heap, broken painted pots
    (section 9.1). `fresh` keeps more stumps and timbers (a house just destroyed); a mound is older."""
    rng = np.random.RandomState(seed)
    x0, y0, x1, y1 = house.footprint()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - house.threshold / 2
    hx, hy = house.wall_x + 1.0, house.half + 0.9

    def heap(s: float, t: float) -> tuple[float, float, float]:
        # Polar: s round the heap, t from the edge (0) to the top (1); a squarish oval outline, ragged.
        theta = 2 * math.pi * s
        c, sn = math.cos(theta), math.sin(theta)
        ragged = 1.0 + 0.1 * ground_noise(c * 3.0, sn * 3.0, seed)
        rx = hx * ragged * math.copysign(abs(c) ** 0.6, c)
        ry = hy * ragged * math.copysign(abs(sn) ** 0.6, sn)
        r = 1.0 - t
        x, y = cx + rx * r, cy + ry * r
        lump = 0.75 + 0.35 * ground_noise(x * 1.3, y * 1.3, seed + 1)
        z = height * (1.0 - r**2.2) * lump
        return x, y, max(0.03, z)

    def uv(i: int, j: int) -> tuple[float, float, float, float]:
        return atlas.uv("burnt_daub", (i % 4) / 4, (j % 3) / 3, (i % 4 + 1) / 4, (j % 3 + 1) / 3)

    b.grid(heap, 32, 6, uv, smooth=("mound", seed))

    def at(px: float, py: float) -> float:
        rr = max(abs(px - cx) / hx, abs(py - cy) / hy)
        return max(0.0, height * (1.0 - min(1.0, rr) ** 2.2) * 0.75)

    # Blackened patches where the fire smothered, and lumps of fired daub.
    for j in range(round(hy * (0.6 if fresh else 0.3))):
        px, py = cx + rng.uniform(-0.7, 0.7) * hx, cy + rng.uniform(-0.8, 0.8) * hy
        _blob(
            b,
            (px, py, at(px, py)),
            rng.uniform(0.8, 1.6),
            0.18,
            atlas.uv("charred"),
            seed + 200 + j,
            squash=0.3,
            sides=7,
            stacks=1,
        )
    for j in range(round(hy * (1.4 if fresh else 0.8))):
        px = cx + rng.uniform(-1.05, 1.05) * hx
        py = cy + rng.uniform(-1.0, 1.0) * hy
        _blob(
            b,
            (px, py, at(px, py) * 0.9),
            rng.uniform(0.35, 0.8),
            rng.uniform(0.25, 0.5),
            atlas.uv("burnt_daub"),
            seed + 100 + j,
            squash=rng.uniform(0.6, 1.1),
            sides=6,
            stacks=2,
        )
    stumps = [(sx * house.wall_x, sy * (house.half - 0.3)) for sx in (-1, 1) for sy in (-1, 1)]
    stumps += [(sx * house.wall_x, rng.uniform(-house.half, house.half)) for sx in (-1, 1)]
    for k, (px, py) in enumerate(stumps):
        if not fresh and k % 2:
            continue
        b.post(
            (px, py, 0.0),
            rng.uniform(1.6, 3.4) if fresh else rng.uniform(0.6, 1.4),
            0.26,
            7,
            atlas.uv("charred"),
            top_radius=0.12,
            cap=atlas.uv("charred", 0.3, 0.3, 0.6, 0.6),
            wobble=0.25,
            seed=seed + k,
        )
    if fresh:
        for j in range(round(hy / 1.6)):
            t = cy - hy + 2 * hy * rng.uniform(0.1, 0.9)
            a = rng.uniform(-0.5, 0.5)
            ln = rng.uniform(3.0, 5.0)
            log(
                b,
                atlas,
                (cx - ln * math.cos(a), t - ln * math.sin(a), height * rng.uniform(0.5, 1.0)),
                (cx + ln * math.cos(a), t + ln * math.sin(a), rng.uniform(0.2, height)),
                0.17,
                region="charred",
                seed=seed + 50 + j,
                caps=False,
            )
    figure_sherds(b, atlas, cx + hx + 0.8, cy + hy * 0.3, 1.6, 9, seed=seed + 300)
    b.prop_point("smoke", (cx, cy, height))
    b.prop_point("embers", (cx + hx * 0.3, cy - hy * 0.3, height * 0.7))


def ground_noise(x: float, y: float, seed: int) -> float:
    from .geometry import smooth_noise

    return float(smooth_noise(x * 0.5, y * 0.5, seed=seed))


# ------------------------------------------------------------------ ground decals


def canvas(h: int, w: int, width: float, depth: float, seed: int, **kwargs) -> ground.Canvas:
    """The trodden ground of a Trypillia building: the forest-steppe's black earth (chernozem), darker and
    browner than Linear Pottery's loess, so that the white walls stand out from it on every biome."""
    c = ground.canvas(h, w, width, depth, seed, **kwargs)
    grey = c.rgb.mean(axis=2, keepdims=True)
    c.rgb = (c.rgb * 0.55 + grey * 0.45) * np.array([0.78, 0.72, 0.68])
    return c


def daub_spill(c: ground.Canvas, spots, strength: float = 0.5) -> None:
    """Pale crumbs of clay and daub trodden into the ground (round platforms, ovens, kilns)."""
    ground.debris(c, spots, colour="#CDB89A", density=0.86)
    del strength


def red_wash(c: ground.Canvas, spots, strength: float = 0.5) -> None:
    """Red ochre and fired clay crumbs (kilns, burnt houses)."""
    ground.stain(c, spots, "#8E3E26", strength)


__all__ = [
    "TrypHouse",
    "binocular_vessel",
    "burnt_house",
    "canvas",
    "clay_platform",
    "doorway",
    "figure_sherds",
    "grinding_trough",
    "horn_finial",
    "house_site",
    "oven",
    "painted_gable",
    "painted_jar",
    "red_wash",
    "round_window",
    "side_window",
    "smoothstep",
    "trypillia_house",
]
