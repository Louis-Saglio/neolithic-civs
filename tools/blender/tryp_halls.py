"""The halls of Cucuteni-Trypillia: the Settlement Hall (civic centre and market), the Neighbourhood Hall, the
Plaza Hall and the Great Assembly House (wonder), with foundations, ruins and ground decals.

    blender -b --factory-startup --python tools/blender/tryp_halls.py -- --out mod/art

Archaeology (docs/research/cucuteni-trypillia.md, section 3.3; docs/civs/cucuteni-trypillia.md, sections 4,
9 and 14): assembly houses and mega-structures are houses writ large, with the same internal features
(podium, platforms, bin). Maidanetske mega-structure 3, the model of the Settlement Hall, was a one-storey
building with walls of clay over split timber 3.5 m high, a raised oval fireplace, an internal wall, areas
for textile work and food preparation; surplus storage and consumption are read in it. Assembly houses of
120-475 m² served a neighbourhood (the Neighbourhood Hall), the central mega-structures of about 500 m²
a main plaza (the Plaza Hall); the Nebelivka mega-structure, 60 x 22 m, stood at a main entrance and held
21 miniature vessels, clay tokens and a gold hair ornament (the Great Assembly House). The yard of the
Settlement Hall (storage jars, grinding troughs, timber, flint, a small pen, racks of painted pots) shows
its roles (design section 4); the poles with painted hides before the halls, the porch of the Plaza Hall
and the podium of vessels before the Great Assembly House are reconstructions (hypotheses).

Sizes: heights about twice the real ones, footprints the templates': Settlement Hall 28 x 32 m (hall
13 x 27 m, ridge 13.6 m), Neighbourhood Hall 12 x 26 m (ridge 11 m), Plaza Hall 16 x 34 m (hall 13 x
26 m and a porch of 5 m, ridge 13 m), Great Assembly House 22 x 60 m (hall 19 x 48 m and a porch of
6 m, ridge 17.9 m).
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


# ------------------------------------------------------------------ Settlement Hall (28 x 32 m)

SETTLEMENT = tp.TrypHouse(
    length=27.0,
    wall_x=6.0,
    platform=0.8,
    platform_out=0.6,
    threshold=1.6,
    plate_top=7.8,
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
SETTLEMENT_X, SETTLEMENT_Y = -6.9, -0.8


def settlement_yard(b: MeshBuilder, atlas) -> None:
    """The yard east of the hall: storage jars and grinding troughs (food), a timber stack (wood), a flint heap
    and sandstone blocks (flint, stone), a small pen (cattle), racks of painted pots under a shelter (the
    market), a domed oven."""
    jar_cluster(b, atlas, 4.0, 9.5, 9, 2.6, seed=610)
    tp.grinding_trough(b, atlas, 8.4, 11.6, angle=0.3, seed=611)
    tp.grinding_trough(b, atlas, 10.8, 9.4, angle=-0.2, seed=612)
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
    tp.daub_spill(c, [(SETTLEMENT_X + 7.5, 6.0, 2.0), (SETTLEMENT_X - 7.5, -6.0, 2.0)])
    ground.debris(c, [(3.6, 1.0, 2.6)], colour="#C9C4BA", density=0.85)  # knapping waste
    ground.debris(c, [(10.0, -1.2, 3.0)], colour="#B89A6A", density=0.86)  # wood chips
    ground.ash(c, [(8.0, 4.6, 1.0)])
    ground.stain(c, [(10.8, -10.4, 3.6)], "#3E3426", 0.55)  # trodden dung in the pen
    return c.done()


# ------------------------------------------------------------------ Neighbourhood Hall (12 x 26 m)

NEIGHBOURHOOD = tp.TrypHouse(
    length=22.4,
    wall_x=4.6,
    platform=0.7,
    platform_out=0.5,
    threshold=1.4,
    plate_top=6.8,
    pitch=37.0,
    overhang_x=0.9,
    door_half=1.3,
    door_height=4.3,
    horns=True,
    back_horns=True,
    horn_span=2.6,
    windows=3,
    seed=701,
)
NEIGHBOURHOOD_Y = -0.7


def build_neighbourhood(atlas):
    b = MeshBuilder()
    placed(tp.trypillia_house, 0.0, NEIGHBOURHOOD_Y)(b, atlas, NEIGHBOURHOOD)
    front = NEIGHBOURHOOD.half + NEIGHBOURHOOD.platform_out + NEIGHBOURHOOD.threshold + NEIGHBOURHOOD_Y
    # Two poles with painted hides either side of the threshold, jars and a binocular vessel by the door.
    banner_pole(b, atlas, -4.4, front - 0.4, 11.5, seed=710)
    banner_pole(b, atlas, 4.4, front - 0.4, 11.5, seed=714)
    tp.painted_jar(b, atlas, 2.4, front - 0.8, z=NEIGHBOURHOOD.platform, seed=718)
    tp.binocular_vessel(b, atlas, -2.5, front - 0.9, angle=0.3, scale=1.2, seed=719)
    woodstack(b, atlas, Place(NEIGHBOURHOOD.wall_x + 0.9, -4.0, 0.0), length=4.0, rows=3, radius=0.28, seed=720)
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
    tp.daub_spill(c, [(-5.0, 6.0, 1.5), (5.2, -6.0, 1.4)])
    ground.ash(c, [(0.0, 13.2, 0.9)])
    return c.done()


# ------------------------------------------------------------------ Plaza Hall (16 x 34 m)

PLAZA = tp.TrypHouse(
    length=26.0,
    wall_x=6.0,
    platform=0.8,
    platform_out=0.6,
    threshold=0.6,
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

GREAT = tp.TrypHouse(
    length=48.0,
    wall_x=8.8,
    platform=1.0,
    platform_out=0.7,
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
    windows=6,
    seed=901,
)
GREAT_Y = -5.0
GREAT_PORCH = 6.0


def build_great(atlas):
    b = MeshBuilder()
    roof = placed(tp.trypillia_house, 0.0, GREAT_Y)(b, atlas, GREAT)
    front = porch(b, atlas, GREAT, roof, GREAT.half + GREAT_Y, GREAT_PORCH, 3, seed=902) + 0.6
    # Before the door: a low clay podium with rows of miniature vessels (21 at Nebelivka), a hearth, two poles.
    tp.clay_platform(b, atlas, (-5.2, front - 1.6, -2.6, front + 1.4), 0.9, seed=910)
    tp.clay_platform(b, atlas, (2.6, front - 1.6, 5.2, front + 1.4), 0.9, seed=911)
    rng = np.random.RandomState(912)
    for side in (-1, 1):
        for k in range(10):
            x = side * (3.0 + (k % 3) * 0.75)
            y = front - 1.2 + (k // 3) * 0.85
            tp.painted_jar(b, atlas, x, y, scale=rng.uniform(0.28, 0.36), z=0.9, seed=913 + k + 20 * (side > 0))
    hearth(b, atlas, 0.0, front + 2.4, radius=1.5, seed=950)
    banner_pole(b, atlas, -GREAT.wall_x + 0.6, front + 0.6, 18.0, seed=951)
    banner_pole(b, atlas, GREAT.wall_x - 0.6, front + 0.6, 18.0, seed=955)
    for k, sx in enumerate((-1, 1)):
        tp.binocular_vessel(b, atlas, sx * 1.9, front - 0.3, angle=0.2 * sx, scale=1.4, seed=960 + k)
    woodstack(b, atlas, Place(GREAT.wall_x + 1.3, -12.0, 0.0), length=5.0, rows=4, radius=0.34, seed=962)
    woodstack(b, atlas, Place(-GREAT.wall_x - 1.3, 6.0, 0.0), length=5.0, rows=4, radius=0.34, seed=963)
    b.prop_point("hearth", (0.0, front + 2.4, 0.2))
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
    tp.daub_spill(c, [(-9.6, 12.0, 2.0), (9.8, -14.0, 2.0), (0.0, 27.0, 2.6)])
    ground.ash(c, [(0.0, GREAT.half + GREAT_Y + GREAT_PORCH + 1.8 + 2.4, 1.9)])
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
        "Settlement Hall: a painted hall (Maidanetske mega-structure 3), its yard of jars, troughs, timber, flint.",
        props=[*SMOKE, ("particle/smoke_light.xml", "hearth")],
    ),
    *building(
        "neighbourhood_hall", "Neighbourhood Hall: an assembly house with horned gables, poles with painted hides."
    ),
    *building(
        "plaza_hall", "Plaza Hall: a central hall with an open porch on red posts, horned gables, poles with hides."
    ),
    *building(
        "great_assembly_house",
        "Great Assembly House: the Nebelivka mega-structure, a hall of 48 m, a porch, podiums of miniature vessels.",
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
