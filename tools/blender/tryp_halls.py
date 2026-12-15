"""The halls of Cucuteni-Trypillia: the Settlement Hall (civic centre and market), the Neighbourhood Hall, the
Plaza Hall and the Great Assembly House (wonder), with foundations, ruins and ground decals.

    blender -b --factory-startup --python tools/blender/tryp_halls.py -- --out mod/art

Archaeology (docs/research/cucuteni-trypillia.md, section 3.3; docs/civs/cucuteni-trypillia.md, sections 4,
9 and 14; Hofmann et al. 2019 and Chapman et al. 2014 on assembly houses and the Nebelivka mega-structure):
the halls are not houses writ large but buildings of their own kind, at ground level where dwellings stand
on clay platforms. Assembly houses of 120-475 m² served a neighbourhood: most of their floor was open, a
roofed bay at one end, fire platforms in a line on the long axis, doors at the ends of the long walls (the
Neighbourhood Hall, a walled court with a small roofed end). Maidanetske mega-structure 3, the model of the
Settlement Hall, was a one-storey hall with walls 3.5 m high and a raised fireplace, then, through an inner
wall, a walled court of food preparation and textile work; its yard of storage jars, timber, flint, a small
pen and racks of painted pots shows its roles (design section 4). The central mega-structures of about
500 m² are the long, narrow plaza type, fully roofed, fires on the axis (the Plaza Hall; its open porch is
a reconstruction). The Nebelivka mega-structure, 60 x 22 m, stood at a main entrance: a roofed range over two
thirds of its length, an enclosed court over the last third entered through a raised entrance with a fired
clay door frame, low fire platforms (some cross-shaped) and a long podium inside, 21 miniature vessels (the
Great Assembly House). The poles with painted hides before the halls are reconstructions (hypotheses).

Sizes: heights about twice the real ones, footprints the templates': Settlement Hall 28 x 32 m (hall 13 x 11 m,
court 12 x 15 m), Neighbourhood Hall 12 x 26 m (roofed bay 9 x 9 m, court 10 x 16 m), Plaza Hall 16 x 34 m (hall
12 x 26 m and a porch of 5 m), Great Assembly House 22 x 60 m (hall 19 x 36 m, court 19 x 20 m).
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art import tryp_atlas
from neolithic_art import tryp_parts as tp
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import hanging_hide, hay_heap, hearth, log, stake, stones, wattle_fence, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main


def placed(build, dx: float = 0.0, dy: float = 0.0):
    def wrapped(b: MeshBuilder, *args):
        sub = MeshBuilder()
        result = build(sub, *args)
        sub.translate((dx, dy, 0.0))
        b.extend(sub)
        return result

    return wrapped


def banner_pole(b: MeshBuilder, atlas, x: float, y: float, height: float, angle: float = 0.0, seed: int = 0) -> None:
    """A tall pole with a crossbar from which a hide painted in the owner's colour hangs (a reconstruction)."""
    b.post(
        (x, y, 0.0),
        height,
        0.26,
        8,
        atlas.uv("post"),
        top_radius=0.18,
        cap=atlas.uv("log_ends"),
        wobble=0.08,
        seed=seed,
    )
    place = Place(x, y, angle)
    z = height - 0.8
    log(b, atlas, place((-1.6, 0.0, z)), place((1.6, 0.0, z)), 0.1, seed=seed + 1)
    hanging_hide(b, atlas, place, (0.0, 0.0, z), width=2.6, drop=3.4, region="hide", seed=seed + 2)
    # Red bands painted round the pole's foot.
    for k in range(3):
        b.post((x, y, 0.6 + k * 0.9), 0.35, 0.3, 8, atlas.uv("clay_red"), top_radius=0.29, seed=seed + 3 + k)


def pot_shelf(b: MeshBuilder, atlas, place: Place, width: float = 5.0, seed: int = 0) -> None:
    """A rack of two board shelves on posts, laden with painted pots (racks of painted pots: design 4)."""
    rng = np.random.RandomState(seed)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.post(
                place((sx * width / 2, sy * 0.55, 0.0)),
                3.4,
                0.13,
                6,
                atlas.uv("post"),
                top_radius=0.11,
                cap=atlas.uv("log_ends"),
                seed=seed + sx + 3 * sy,
            )
    for z in (1.2, 2.6):
        a = place((-width / 2 - 0.2, -0.7, z))
        c = place((width / 2 + 0.2, 0.7, z + 0.12))
        b.box(
            (min(a[0], c[0]), min(a[1], c[1]), z),
            (max(a[0], c[0]), max(a[1], c[1]), z + 0.12),
            atlas.uv("planks", 0, 0.2, 0.5, 0.4),
        )
        n = round(width / 0.85)
        for k in range(n):
            px, py, _ = place((-width / 2 + 0.4 + (width - 0.8) * k / max(n - 1, 1), rng.uniform(-0.2, 0.2), 0.0))
            tp.painted_jar(b, atlas, px, py, scale=rng.uniform(0.35, 0.5), z=z + 0.12, seed=seed + 10 + k + int(z * 10))


def jar_cluster(b: MeshBuilder, atlas, x: float, y: float, count: int, r: float, seed: int = 0) -> None:
    rng = np.random.RandomState(seed)
    for k in range(count):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt((k + 0.5) / count)
        tp.painted_jar(b, atlas, x + d * math.cos(a), y + d * math.sin(a), scale=rng.uniform(0.8, 1.2), seed=seed + k)


def court(
    b: MeshBuilder,
    atlas,
    rect: tuple[float, float, float, float],
    height: float,
    gaps: list[tuple[str, float, float]],
    open_side: str | None = None,
) -> None:
    """The low walls of an unroofed court round `rect` (x0, y0, x1, y1): plastered clay 0.5 m thick, a red band
    painted along their tops. `gaps`: openings (side "x-", "x+", "y-" or "y+", centre along the side, width);
    `open_side`: a side left without a wall (where the roofed hall closes the court)."""
    x0, y0, x1, y1 = rect
    t = 0.5
    sides = {
        "y-": ((x0, x1), y0, "x"),
        "y+": ((x0, x1), y1, "x"),
        "x-": ((y0, y1), x0, "y"),
        "x+": ((y0, y1), x1, "y"),
    }
    faces = {k: atlas.uv("daub", 0.05, 0.1, 0.6, 0.35) for k in ("x+", "x-", "y+", "y-")}
    faces["z+"] = atlas.uv("clay_red", 0.2, 0.2, 0.8, 0.8)
    for side, ((a0, a1), at, along) in sides.items():
        if side == open_side:
            continue
        cuts = sorted((c - w / 2, c + w / 2) for s, c, w in gaps if s == side)
        start = a0
        for c0, c1 in [*cuts, (a1, a1)]:
            if c0 - start > 0.2:
                if along == "x":
                    b.box((start, at - t / 2, 0.0), (c0, at + t / 2, height), faces)
                else:
                    b.box((at - t / 2, start, 0.0), (at + t / 2, c0, height), faces)
            start = c1


def fire_platform(b: MeshBuilder, atlas, x: float, y: float, size: float, cross: bool, seed: int = 0) -> None:
    """A raised clay fire platform (assembly houses: in a line on the long axis; some cross-shaped)."""
    h = size / 2
    if cross:
        tp.clay_platform(b, atlas, (x - h, y - h / 3, x + h, y + h / 3), 0.35, seed=seed)
        tp.clay_platform(b, atlas, (x - h / 3, y - h, x + h / 3, y + h), 0.35, seed=seed + 1)
    else:
        tp.clay_platform(b, atlas, (x - h, y - h * 0.7, x + h, y + h * 0.7), 0.35, seed=seed)
    hearth(b, atlas, x, y, radius=h * 0.45, seed=seed + 2)


# ------------------------------------------------------------------ Settlement Hall (28 x 32 m)

# The hall itself (Maidanetske mega-structure 3): a one-storey hall at ground level over about a third of the
# length, then, through a wide opening, a walled, unroofed court of grinding troughs, storage jars and looms.
SETTLEMENT = tp.TrypHouse(
    length=11.0,
    wall_x=6.0,
    platform=0.2,
    platform_out=0.3,
    threshold=0.5,
    plate_top=7.0,
    pitch=40.0,
    thatch=0.8,
    overhang_x=1.1,
    overhang_y=1.0,
    door_half=1.5,
    door_height=4.6,
    horns=True,
    back_horns=True,
    horn_span=3.0,
    windows=3,
    seed=601,
)
SETTLEMENT_X, SETTLEMENT_Y = -6.9, -9.8
SETTLEMENT_COURT = (SETTLEMENT_X - 6.0, SETTLEMENT_Y + 5.5, SETTLEMENT_X + 6.0, 15.2)


def settlement_court(b: MeshBuilder, atlas) -> None:
    """The court before the hall: troughs and querns, storage jars, a loom frame; the gate in its far wall."""
    x0, y0, x1, y1 = SETTLEMENT_COURT
    court(b, atlas, SETTLEMENT_COURT, 2.4, [("y+", SETTLEMENT_X, 3.2), ("x+", 10.0, 2.0)], open_side="y-")
    for k, (x, y, a) in enumerate([(x0 + 1.6, y0 + 3.0, 0.1), (x0 + 1.6, y0 + 6.4, -0.1), (x1 - 1.6, y0 + 4.6, 0.2)]):
        tp.grinding_trough(b, atlas, x, y, angle=a, seed=660 + k)
    jar_cluster(b, atlas, x0 + 2.4, y1 - 3.0, 6, 1.6, seed=665)
    jar_cluster(b, atlas, x1 - 2.4, y1 - 3.4, 5, 1.4, seed=672)
    # A warp-weighted loom against the east wall (loom weights are common finds).
    for dx in (-1.2, 1.2):
        b.post((x1 - 0.8, y0 + 9.0 + dx, 0.0), 4.0, 0.14, 6, atlas.uv("post"), top_radius=0.12, seed=678 + int(dx > 0))
    log(b, atlas, (x1 - 0.8, y0 + 7.6, 3.9), (x1 - 0.8, y0 + 10.4, 3.9), 0.1, seed=680)
    b.box((x1 - 0.95, y0 + 7.9, 1.2), (x1 - 0.75, y0 + 10.1, 3.8), atlas.uv("hide_plain", 0.1, 0.1, 0.9, 0.9))


def settlement_yard(b: MeshBuilder, atlas) -> None:
    """The yard east of the hall: storage jars (food), a timber stack (wood), a flint heap and sandstone blocks
    (flint, stone), a small pen (cattle), racks of painted pots under a shelter (the market), a domed oven."""
    jar_cluster(b, atlas, 6.0, 11.0, 6, 2.2, seed=610)
    tp.oven(b, atlas, 9.6, 4.6, radius=1.4, angle=math.pi, seed=613)
    woodstack(b, atlas, Place(11.4, -1.2, 0.0), length=5.0, rows=4, radius=0.34, seed=614)
    woodstack(b, atlas, Place(8.8, -1.2, 0.0), length=4.4, rows=3, radius=0.3, seed=615)
    stones(b, atlas, 3.6, 1.0, 1.6, 26, 0.36, "flint", seed=616)
    stones(b, atlas, 4.4, -2.6, 1.0, 9, 0.42, "amphibolite", seed=617)
    pot_shelf(b, atlas, Place(4.2, -7.2, 0.0), width=5.2, seed=618)
    from neolithic_art.lbk_parts import shelter

    shelter(b, atlas, Place(4.2, -7.2, 0.0), 3.4, 6.6, eave=4.4, seed=619)
    # A small pen in the back corner, with hay and a trough.
    pen = [(8.0, -5.6), (13.6, -5.6), (13.6, -15.2), (8.0, -15.2)]
    wattle_fence(b, atlas, [pen[0], pen[1], pen[2], pen[3], (8.0, -8.4)], height=2.0, seed=620)
    hay_heap(b, atlas, 11.4, -12.6, r=1.3, h=1.2, seed=621)
    log(b, atlas, (9.4, -7.6, 0.4), (12.0, -7.6, 0.4), 0.32, region="split", seed=622)
    banner_pole(b, atlas, 1.4, 14.6, 14.0, seed=623)
    b.prop_point("hearth", (9.6 - 1.4, 4.6, 1.6))


def build_settlement(atlas):
    b = MeshBuilder()
    placed(tp.trypillia_house, SETTLEMENT_X, SETTLEMENT_Y)(b, atlas, SETTLEMENT)
    settlement_court(b, atlas)
    settlement_yard(b, atlas)
    return b


def build_settlement_foundation(atlas):
    b = MeshBuilder()
    placed(tp.house_site, SETTLEMENT_X, SETTLEMENT_Y)(b, atlas, SETTLEMENT, 630, 0.4)
    woodstack(b, atlas, Place(6.0, 4.0, 0.0), length=5.0, rows=4, radius=0.34, seed=631)
    woodstack(b, atlas, Place(9.0, -6.0, 0.0), length=5.0, rows=3, radius=0.34, seed=632)
    stones(b, atlas, 6.0, 10.0, 1.4, 14, 0.4, "flint", seed=633)
    return b


def build_settlement_ruin(atlas):
    b = MeshBuilder()
    placed(tp.burnt_house, SETTLEMENT_X, SETTLEMENT_Y)(b, atlas, SETTLEMENT, 640, 2.6)
    stones(b, atlas, 3.6, 1.0, 1.6, 16, 0.36, "flint", seed=616)
    tp.figure_sherds(b, atlas, 4.0, 9.5, 2.8, 16, seed=641)
    return b


def paint_settlement_ground(h, w):
    c = tp.canvas(h, w, 32.0, 36.0, seed=650, half_x=15.0, half_y=16.8, sharp=3.5)
    tp.daub_spill(c, [(SETTLEMENT_X + 7.5, -8.0, 2.0), (SETTLEMENT_X - 7.5, -12.0, 2.0)])
    ground.stain(c, [(SETTLEMENT_X, 5.0, 6.0)], "#6A5640", 0.35)  # the court's trodden clay floor
    ground.debris(c, [(3.6, 1.0, 2.6)], colour="#C9C4BA", density=0.85)  # knapping waste
    ground.debris(c, [(10.0, -1.2, 3.0)], colour="#B89A6A", density=0.86)  # wood chips
    ground.ash(c, [(8.0, 4.6, 1.0)])
    ground.stain(c, [(10.8, -10.4, 3.6)], "#3E3426", 0.55)  # trodden dung in the pen
    return c.done()


# ------------------------------------------------------------------ Neighbourhood Hall (12 x 26 m)

# A walled open court with a small roofed end (assembly houses: mostly open, a roofed bay at one end, fire
# platforms in a line on the long axis, doors at the ends of the long walls; ground level, little paint).
NEIGHBOURHOOD = tp.TrypHouse(
    length=8.6,
    wall_x=4.6,
    platform=0.15,
    platform_out=0.3,
    threshold=0.4,
    plate_top=5.8,
    pitch=37.0,
    overhang_x=0.9,
    door_half=1.3,
    door_height=4.0,
    horns=False,
    back_horns=False,
    windows=1,
    seed=701,
)
NEIGHBOURHOOD_Y = -8.1
NEIGHBOURHOOD_COURT = (-4.8, NEIGHBOURHOOD_Y + 4.3, 4.8, 12.4)


def build_neighbourhood(atlas):
    b = MeshBuilder()
    placed(tp.trypillia_house, 0.0, NEIGHBOURHOOD_Y)(b, atlas, NEIGHBOURHOOD)
    _, y0, _, y1 = NEIGHBOURHOOD_COURT
    gaps = [(side, y, 1.6) for side in ("x-", "x+") for y in (y0 + 1.4, y1 - 1.4)]
    court(b, atlas, NEIGHBOURHOOD_COURT, 2.6, gaps, open_side="y-")
    for k, (y, cross) in enumerate(((y0 + 4.2, False), (y0 + 8.6, True), (y1 - 3.0, False))):
        fire_platform(b, atlas, 0.0, y, 2.6 if cross else 2.0, cross, seed=760 + 5 * k)
    # Clay benches along the long walls, storage jars in the corners.
    for sx in (-1, 1):
        tp.clay_platform(b, atlas, (sx * 4.5 - 0.5, y0 + 2.8, sx * 4.5 + 0.5, y1 - 2.8), 0.5, seed=780 + sx)
    for k, (x, y) in enumerate([(-3.4, y1 - 1.0), (3.5, y1 - 0.9), (3.3, y0 + 0.8)]):
        tp.painted_jar(b, atlas, x, y, seed=785 + k)
    tp.binocular_vessel(b, atlas, -2.2, y0 + 1.0, angle=0.3, scale=1.2, seed=719)
    woodstack(
        b, atlas, Place(NEIGHBOURHOOD.wall_x + 0.9, NEIGHBOURHOOD_Y, 0.0), length=4.0, rows=3, radius=0.28, seed=720
    )
    b.prop_point("hearth", (0.0, y0 + 8.6, 0.6))
    return b


def build_neighbourhood_foundation(atlas):
    b = MeshBuilder()
    placed(tp.house_site, 0.0, NEIGHBOURHOOD_Y)(b, atlas, NEIGHBOURHOOD, 730, 0.5)
    woodstack(b, atlas, Place(NEIGHBOURHOOD.wall_x + 1.0, 4.0, 0.0), length=4.4, rows=3, radius=0.3, seed=731)
    return b


def build_neighbourhood_ruin(atlas):
    b = MeshBuilder()
    placed(tp.burnt_house, 0.0, NEIGHBOURHOOD_Y)(b, atlas, NEIGHBOURHOOD, 740, 2.2)
    return b


def paint_neighbourhood_ground(h, w):
    c = tp.canvas(h, w, 14.0, 29.0, seed=750, half_x=6.4, half_y=13.6, sharp=3.0)
    tp.daub_spill(c, [(-5.0, -8.0, 1.5), (5.2, -10.0, 1.4)])
    _, y0, _, _ = NEIGHBOURHOOD_COURT
    ground.ash(c, [(0.0, y0 + 4.2, 1.0), (0.0, y0 + 8.6, 1.3), (0.0, 9.4, 1.0)])
    return c.done()


# ------------------------------------------------------------------ Plaza Hall (16 x 34 m)

# The plaza type: long, narrow (12 m), fully roofed, one storey at ground level, a row of fireplaces on the axis.
PLAZA = tp.TrypHouse(
    length=26.0,
    wall_x=5.4,
    platform=0.2,
    platform_out=0.3,
    threshold=0.4,
    plate_top=7.6,
    pitch=37.0,
    thatch=0.8,
    overhang_x=1.0,
    door_half=1.5,
    door_height=4.6,
    horns=False,
    back_horns=True,
    horn_span=3.0,
    windows=4,
    seed=801,
)
PLAZA_Y = -2.6
PORCH = 5.0  # the roof runs on over an open porch before the door, on red-plastered posts


def porch(b: MeshBuilder, atlas, house: tp.TrypHouse, roof, y0: float, depth: float, rows: int, seed: int) -> float:
    """The roof run on over an open porch before the door (a reconstruction): a clay floor, `rows` pairs of
    red-plastered posts carrying beams, the porch's gable painted and crowned with horns. Returns the porch's
    front."""
    from neolithic_art.parts import GabledRoof, gabled_roof

    extension = GabledRoof(
        ridge_z=roof.ridge_z,
        eave_x=roof.eave_x,
        half_length=depth / 2 + 0.5,
        wall_half_length=depth / 2,
        wall_x=roof.wall_x,
        pitch_deg=roof.pitch_deg,
        thickness=roof.thickness,
        cells_y=max(7, round(depth / 6.5) * 7),
        cells_x=8,
        tiles=max(1, round(depth / 6.5)),
        ridge_width=roof.ridge_width,
        seed=seed,
    )
    sub = MeshBuilder()
    gabled_roof(sub, atlas, extension)
    sub.translate((0.0, y0 + depth / 2 + 0.4, 0.0))
    b.extend(sub)
    wx, top = house.wall_x, house.plate_top
    tp.clay_platform(b, atlas, (-wx - 0.4, y0, wx + 0.4, y0 + depth + 1.2), house.platform * 0.8, seed=seed + 1)
    for sx in (-1, 1):
        for k in range(rows):
            dy = depth * (k + 1) / rows + 0.3
            b.post(
                (sx * (wx - 0.3), y0 + dy, 0.0),
                top,
                0.38,
                8,
                atlas.uv("clay_red"),
                top_radius=0.34,
                cap=atlas.uv("log_ends"),
                wobble=0.06,
                seed=seed + 10 + k + sx,
            )
        b.box(
            (sx * (wx - 0.3) - 0.3, y0 - 0.3, top - 0.45),
            (sx * (wx - 0.3) + 0.3, y0 + depth + 0.9, top),
            atlas.uv("clay_red"),
        )
    gable = MeshBuilder()
    tp.painted_gable(gable, atlas, extension, depth / 2 + 0.1, depth / 2 + 0.5, wx, top - 0.25, top - 0.25)
    gable.translate((0.0, y0 + depth / 2 + 0.4, 0.0))
    b.extend(gable)
    tp.horn_finial(b, atlas, 0.0, y0 + depth + 0.95, roof.ridge_z - 0.2, house.horn_span, 1, seed=seed + 20)
    return y0 + depth + 1.2


def build_plaza(atlas):
    b = MeshBuilder()
    roof = placed(tp.trypillia_house, 0.0, PLAZA_Y)(b, atlas, PLAZA)
    y0 = PLAZA.half + PLAZA_Y
    porch(b, atlas, PLAZA, roof, y0, PORCH, 2, seed=802)
    # Under the porch: benches, jars, a binocular vessel, the raised oval fireplace's smoke inside.
    for sx in (-1, 1):
        log(b, atlas, (sx * 3.6, y0 + 1.0, 1.0), (sx * 3.6, y0 + PORCH - 0.4, 1.0), 0.32, region="split", seed=821 + sx)
    tp.painted_jar(b, atlas, -4.6, y0 + PORCH + 0.2, z=PLAZA.platform * 0.8, seed=823)
    tp.painted_jar(b, atlas, 4.8, y0 + 1.6, z=PLAZA.platform * 0.8, seed=824)
    tp.binocular_vessel(b, atlas, 2.4, y0 + PORCH - 0.3, angle=-0.4, scale=1.2, seed=825)
    banner_pole(b, atlas, -PLAZA.wall_x - 0.5, y0 + PORCH + 1.0, 13.0, seed=826)
    banner_pole(b, atlas, PLAZA.wall_x + 0.5, y0 + PORCH + 1.0, 13.0, seed=830)
    b.prop_point("garrisoned", (PLAZA.wall_x + 1.2, y0 + PORCH + 0.2, 0.0))
    # The smoke of the fireplaces in a line along the ridge (the house's own point is the first).
    for k, dy in enumerate((-8.0, 8.0)):
        b.prop_point(f"smoke{k + 2}", (0.0, PLAZA_Y + dy, roof.ridge_z + 0.5))
    return b


def build_plaza_foundation(atlas):
    b = MeshBuilder()
    placed(tp.house_site, 0.0, PLAZA_Y)(b, atlas, PLAZA, 840, 0.45)
    woodstack(b, atlas, Place(0.0, PLAZA.half + PLAZA_Y + 3.0, math.pi / 2), length=5.0, rows=4, radius=0.34, seed=841)
    for sx in (-1, 1):
        stake(b, atlas, sx * (PLAZA.wall_x - 0.3), PLAZA.half + PLAZA_Y + PORCH + 0.3, 5.0, 0.3, seed=842 + sx)
    return b


def build_plaza_ruin(atlas):
    b = MeshBuilder()
    placed(tp.burnt_house, 0.0, PLAZA_Y)(b, atlas, PLAZA, 850, 2.5)
    y0 = PLAZA.half + PLAZA_Y
    for sx in (-1, 1):
        b.post(
            (sx * (PLAZA.wall_x - 0.3), y0 + PORCH + 0.3, 0.0),
            2.6,
            0.34,
            7,
            atlas.uv("charred"),
            top_radius=0.15,
            wobble=0.2,
            seed=851 + sx,
        )
    return b


def paint_plaza_ground(h, w):
    c = tp.canvas(h, w, 18.0, 37.0, seed=860, half_x=8.4, half_y=17.4, sharp=3.0)
    tp.daub_spill(c, [(-6.6, 8.0, 1.6), (6.8, -8.0, 1.5)])
    ground.ash(c, [(0.0, 16.0, 1.0)])
    return c.done()


# ------------------------------------------------------------------ Great Assembly House (22 x 60 m)

# Two joined parts (Nebelivka): a roofed range over about two thirds of the length at the back, its floor half
# a metre above the yard, and an enclosed, unroofed court before it, entered through a monumental entrance in
# its end wall: a wide clay threshold raised by steps, a red fired-clay door frame. In the court: low clay fire
# platforms of unequal size, some cross-shaped, and a long low painted podium along one wall.
GREAT = tp.TrypHouse(
    length=36.0,
    wall_x=8.8,
    platform=0.55,
    platform_out=0.5,
    threshold=0.6,
    plate_top=10.0,
    pitch=38.0,
    thatch=1.0,
    overhang_x=1.4,
    overhang_y=1.2,
    door_half=2.0,
    door_height=5.6,
    horns=True,
    back_horns=True,
    horn_span=4.2,
    windows=5,
    seed=901,
)
GREAT_Y = -11.0
GREAT_COURT = (-9.6, GREAT_Y + 18.0 + 0.4, 9.6, 27.6)


def build_great(atlas):
    b = MeshBuilder()
    placed(tp.trypillia_house, 0.0, GREAT_Y)(b, atlas, GREAT)
    x0, y0, _, y1 = GREAT_COURT
    court(b, atlas, GREAT_COURT, 3.2, [("y+", 0.0, 4.4)], open_side="y-")
    # The entrance: a red door frame on two posts with a lintel, a clay threshold in steps before it.
    for sx in (-1, 1):
        b.box(
            (sx * 2.2 - 0.45, y1 - 0.4, 0.0), (sx * 2.2 + 0.45, y1 + 0.4, 5.2), atlas.uv("clay_red", 0.1, 0.1, 0.9, 0.9)
        )
    b.box((-2.8, y1 - 0.45, 5.2), (2.8, y1 + 0.45, 5.9), atlas.uv("clay_red", 0.1, 0.1, 0.9, 0.9))
    for k, (dy, z) in enumerate(((1.8, 0.2), (1.2, 0.4), (0.6, 0.6))):
        tp.clay_platform(b, atlas, (-2.6, y1 - 0.6, 2.6, y1 + dy), z, seed=905 + k)
    # Fire platforms of unequal size in the court, two of them cross-shaped; the podium along the west wall.
    for k, (x, y, size, cross) in enumerate(
        (
            (-3.6, y0 + 3.0, 2.2, False),
            (3.4, y0 + 3.6, 3.4, True),
            (0.0, y0 + 7.0, 4.4, True),
            (-4.0, y1 - 3.2, 2.0, False),
        )
    ):
        fire_platform(b, atlas, x, y, size, cross, seed=920 + 5 * k)
    tp.clay_platform(b, atlas, (x0 + 0.4, y0 + 0.8, x0 + 1.6, y1 - 1.2), 0.4, seed=945)
    rng = np.random.RandomState(946)
    for k in range(7):
        tp.painted_jar(b, atlas, x0 + 1.0, y0 + 1.6 + k * 1.3, scale=rng.uniform(0.3, 0.4), z=0.4, seed=947 + k)
    banner_pole(b, atlas, -3.8, y1 + 1.6, 18.0, seed=951)
    banner_pole(b, atlas, 3.8, y1 + 1.6, 18.0, seed=955)
    for k, sx in enumerate((-1, 1)):
        tp.binocular_vessel(b, atlas, sx * 4.6, y1 - 1.2, angle=0.2 * sx, scale=1.4, seed=960 + k)
    woodstack(b, atlas, Place(GREAT.wall_x + 1.3, -16.0, 0.0), length=5.0, rows=4, radius=0.34, seed=962)
    woodstack(b, atlas, Place(-GREAT.wall_x - 1.3, -2.0, 0.0), length=5.0, rows=4, radius=0.34, seed=963)
    b.prop_point("hearth", (0.0, y0 + 7.0, 0.6))
    return b


def build_great_foundation(atlas):
    b = MeshBuilder()
    placed(tp.house_site, 0.0, GREAT_Y)(b, atlas, GREAT, 970, 0.35)
    for k, y in enumerate((-18.0, 4.0, 18.0)):
        woodstack(b, atlas, Place(GREAT.wall_x + 1.5, y, 0.0), length=6.0, rows=4, radius=0.38, seed=971 + k)
    return b


def build_great_ruin(atlas):
    b = MeshBuilder()
    placed(tp.burnt_house, 0.0, GREAT_Y)(b, atlas, GREAT, 980, 3.4)
    return b


def paint_great_ground(h, w):
    c = tp.canvas(h, w, 24.0, 64.0, seed=990, half_x=11.0, half_y=30.4, sharp=3.5)
    tp.daub_spill(c, [(-9.6, -4.0, 2.0), (9.8, -18.0, 2.0)])
    _, y0, _, y1 = GREAT_COURT
    ground.stain(c, [(0.0, (y0 + y1) / 2, 7.0)], "#6A5640", 0.35)  # the court's trodden clay floor
    ground.ash(c, [(-3.6, y0 + 3.0, 0.9), (3.4, y0 + 3.6, 1.3), (0.0, y0 + 7.0, 1.6), (-4.0, y1 - 3.2, 0.9)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    "tryp_settlement_hall_ground": Ground(
        "tryp_settlement_hall_ground", 32.0, 36.0, paint_settlement_ground, pixels_per_metre=16.0
    ),
    "tryp_neighbourhood_hall_ground": Ground("tryp_neighbourhood_hall_ground", 14.0, 29.0, paint_neighbourhood_ground),
    "tryp_plaza_hall_ground": Ground("tryp_plaza_hall_ground", 18.0, 37.0, paint_plaza_ground),
    "tryp_great_assembly_house_ground": Ground(
        "tryp_great_assembly_house_ground", 24.0, 64.0, paint_great_ground, pixels_per_metre=16.0
    ),
}

SMOKE = [("particle/smoke_light.xml", "smoke")]


def building(name: str, comment: str, props=None, destruction: str = "large") -> list[Actor]:
    """The building, its foundation and its ruin."""
    stem = f"tryp_{name}"
    return [
        Actor(
            f"tryp/{name}",
            stem,
            ground=GROUNDS[f"{stem}_ground"],
            props=props or SMOKE,
            destruction=destruction,
            comment=comment,
        ),
        Actor(
            f"tryp/fndn_{name}",
            f"fndn_{stem}",
            kind="foundation",
            ground=GROUNDS[f"{stem}_ground"],
            comment=f"Foundation of the {name.replace('_', ' ').title()}: the platform's bed of logs, posts going up.",
        ),
        Actor(
            f"tryp/{name}_rubble",
            f"{stem}_rubble",
            kind="rubble",
            comment=f"Burnt ruin of the {name.replace('_', ' ').title()}.",
        ),
    ]


ACTORS = [
    *building(
        "settlement_hall",
        "Settlement Hall: a hall over a third of its length (Maidanetske mega-structure 3), a walled court of troughs "
        "and jars before it, its yard of jars, timber, flint.",
        props=[*SMOKE, ("particle/smoke_light.xml", "hearth")],
    ),
    *building(
        "neighbourhood_hall",
        "Neighbourhood Hall: a walled open court with a small roofed end, fire platforms on its axis.",
        props=[*SMOKE, ("particle/smoke_light.xml", "hearth")],
    ),
    *building(
        "plaza_hall",
        "Plaza Hall: a long, narrow central hall at ground level, fires in a line on its axis, an open porch.",
        props=[*SMOKE, ("particle/smoke_light.xml", "smoke2"), ("particle/smoke_light.xml", "smoke3")],
    ),
    *building(
        "great_assembly_house",
        "Great Assembly House: the Nebelivka mega-structure, a hall over two thirds of its length and a walled court "
        "with fire platforms and a podium, entered by a raised gate in its end wall.",
        props=[*SMOKE, ("particle/flame_firepit_1.xml", "hearth"), ("particle/smoke_light.xml", "hearth")],
    ),
]

MESHES = {
    "tryp_settlement_hall": build_settlement,
    "fndn_tryp_settlement_hall": build_settlement_foundation,
    "tryp_settlement_hall_rubble": build_settlement_ruin,
    "tryp_neighbourhood_hall": build_neighbourhood,
    "fndn_tryp_neighbourhood_hall": build_neighbourhood_foundation,
    "tryp_neighbourhood_hall_rubble": build_neighbourhood_ruin,
    "tryp_plaza_hall": build_plaza,
    "fndn_tryp_plaza_hall": build_plaza_foundation,
    "tryp_plaza_hall_rubble": build_plaza_ruin,
    "tryp_great_assembly_house": build_great,
    "fndn_tryp_great_assembly_house": build_great_foundation,
    "tryp_great_assembly_house_rubble": build_great_ruin,
}

STRUCTURE = Structure("tryp_halls", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=tryp_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
