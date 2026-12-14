"""The longhouses of Linear Pottery: the three stages of the Longhouse, the Founders' longhouse with its yard,
the Daughter hamlet and the Great longhouse, each with its foundation, its ruin and its ground decal.

    blender -b --factory-startup --python tools/blender/lbk_longhouses.py -- --out mod/art

Archaeology (docs/research/linear-pottery.md, sections 3.1-3.3): a post-built house of three modules on a
north-west to south-east axis, entrance at the south-east gable; the north-west module with a full wall
trench (here split-oak boards all round, and the plank gable), the south-east one with heavy double posts
(a raised loft, here a hatch in the gable); wattle-and-daub walls; long clay pits beside the walls, one
chain per module; a gabled roof (thatch is the usual reconstruction). Sizes in docs/DEVELOPER_GUIDE.md,
section Art: the lengths are kept (28 m for a full house, 48 m for the Great longhouse), the widths and
heights scaled to the units.
"""

import math
import os
import sys

import numpy as np


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from neolithic_art import lbk_ground as ground
from neolithic_art.camps import Place
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import (
    Longhouse,
    bowl,
    goods_pole,
    hanging_hide,
    hay_heap,
    house_posts,
    jar,
    log,
    longhouse,
    oven,
    plank_stack,
    quern,
    rack,
    ruin,
    sheaf,
    site,
    stake,
    stones,
    storage_pit,
    trunk,
    wattle_fence,
    woodstack,
)
from neolithic_art.lbk_site import STEPS, site_section
from neolithic_art.structures import Actor, Ground, Structure, main


# Sections of a full Longhouse, back (north-west) to front (south-east): 28 m of walls.
BYRE, LIVING, LOFT = ("byre", 8.0), ("living", 11.0), ("loft", 9.0)


def stage_house(stage: int) -> tuple[Longhouse, float]:
    """The house of a stage and the Y offset of its centre in the 32 m footprint the template reserves."""
    if stage == 1:
        return Longhouse([LIVING], planned=[LOFT], planned_back=[BYRE], seed=11), -0.5
    if stage == 2:
        return Longhouse([BYRE, LIVING], planned=[LOFT], seed=12), -4.5
    return Longhouse([BYRE, LIVING, LOFT], seed=13), 0.0


def placed(build, dx: float = 0.0, dy: float = 0.0):
    def wrapped(b: MeshBuilder, *args):
        sub = MeshBuilder()
        result = build(sub, *args)
        sub.translate((dx, dy, 0.0))
        b.extend(sub)
        return result

    return wrapped


def spans_of(house: Longhouse, dy: float) -> list[tuple[float, float]]:
    return [(y0 + dy, y1 + dy) for _, y0, y1 in house.section_spans()]


def roof_rect(house: Longhouse, dx: float, dy: float) -> tuple[float, float, float, float]:
    return (dx - house.wall_x, dy - house.length / 2, dx + house.wall_x, dy + house.length / 2)


# ------------------------------------------------------------------ the Longhouse, three stages


def build_stage(stage: int):
    def build(atlas):
        b = MeshBuilder()
        house, dy = stage_house(stage)
        placed(longhouse, 0.0, dy)(b, atlas, house)
        half = house.length / 2
        # Life round the door: jars, a quern, a bowl; firewood against the wall.
        jar(b, atlas, 2.6, dy + half + 1.0, seed=stage)
        jar(b, atlas, 3.3, dy + half + 0.4, scale=0.8, seed=stage + 1)
        bowl(b, atlas, -2.4, dy + half + 0.9, seed=stage)
        woodstack(b, atlas, Place(house.wall_x + 0.9, dy + 1.0, 0.0), length=3.0, rows=3, radius=0.26, seed=stage)
        if stage == 1:
            # Timber waiting for the next sections.
            plank_stack(b, atlas, Place(2.5, dy + half + 6.0, 0.0), length=4.0, width=0.6, layers=3, seed=stage + 4)
            trunk(
                b,
                atlas,
                (-3.5, dy + half + 3.0, 0.42),
                (-2.0, dy + half + 9.5, 0.4),
                0.42,
                seed=stage + 5,
                charred_end=True,
            )
        elif stage == 2:
            # Timber waiting for the loft, stacked behind the byre: the front is the loft's building site.
            back = dy - half - 2.6
            plank_stack(b, atlas, Place(3.2, back, math.pi / 2), length=4.0, width=0.6, layers=3, seed=stage + 4)
            trunk(b, atlas, (-6.0, back - 0.6, 0.42), (0.4, back + 0.2, 0.4), 0.42, seed=stage + 5, charred_end=True)
        if stage < 3:
            # Where the next section's building site stands while the upgrade runs (lbk_site.py).
            b.prop_point("upgrade_site", (0.0, 0.0, 0.0))
        return b

    return build


def build_stage_ruin(stage: int):
    def build(atlas):
        b = MeshBuilder()
        house, dy = stage_house(stage)
        ruin(b, atlas, [roof_rect(house, 0.0, dy)], house_posts(house, 0.0, dy), seed=40 + stage)
        return b

    return build


def build_stage_foundation(atlas):
    """The full plan staked out: the posts of the living section going up, timber stacked beside."""
    b = MeshBuilder()
    house, _ = stage_house(3)
    site(
        b,
        atlas,
        (-house.wall_x, -house.length / 2, house.wall_x, house.length / 2),
        house_posts(house),
        seed=7,
        height=3.6,
    )
    plank_stack(b, atlas, Place(house.wall_x + 1.6, 3.0, 0.0), length=4.0, width=0.6, layers=4, seed=8)
    woodstack(b, atlas, Place(-house.wall_x - 1.4, -4.0, 0.0), length=4.0, rows=3, radius=0.35, seed=9)
    return b


def paint_stage_ground(stage: int):
    def paint(h, w):
        c = ground.canvas(h, w, 20.0, 38.0, seed=300 + stage, half_x=9.0, half_y=17.8, sharp=3.5)
        house, dy = stage_house(stage)
        ground.lateral_pits(c, house.wall_x, spans_of(house, dy))
        if stage < 3:
            full, _ = stage_house(3)
            built = spans_of(house, dy)
            todo = [p for p in house_posts(full) if not any(y0 - 0.1 < p[1] < y1 + 0.1 for y0, y1 in built)]
            ground.postholes(c, todo)
        ground.debris(c, [(4.5, dy + 1.0, 2.0)], colour="#B89A6A", density=0.88)  # wood chips by the woodpile
        return c.done()

    return paint


# ------------------------------------------------------------------ the building site of the next section

NEXT_SECTION = {1: "byre", 2: "loft"}  # what the upgrade of each stage adds


def build_site(stage: int, step: int):
    """The section added by the upgrade of `stage`, at `step` of its construction, in the entity's frame."""

    def build(atlas):
        b = MeshBuilder()
        house, dy = stage_house(stage + 1)
        placed(site_section, 0.0, dy)(b, atlas, house, NEXT_SECTION[stage], step, 900 + 10 * stage)
        return b

    return build


def paint_site_ground(stage: int):
    """The clay pits of the new section, dug where the next stage's ground has them, wood chips at the end."""

    def paint(h, w):
        c = ground.canvas(h, w, 20.0, 38.0, seed=300 + stage + 1, half_x=9.0, half_y=17.8, sharp=3.5)
        c.alpha[:] = 0.0  # the stage's own decal is the ground; this one adds the work
        house, dy = stage_house(stage + 1)
        ground.lateral_pits(c, house.wall_x, spans_of(house, dy))
        _, y0, y1 = next(s for s in house.section_spans() if s[0] == NEXT_SECTION[stage])
        y0, y1 = y0 + dy, y1 + dy
        keep = ((c.y > y0 - 0.5) & (c.y < y1 + 0.5)).astype(float)
        c.alpha *= keep
        end = y0 - 2.8 if stage == 1 else y1 + 2.8
        chips = np.zeros_like(c.x)
        ground.debris(c, [(0.0, end, 4.5), (5.8, end, 2.5)], colour="#B89A6A", density=0.84)
        zone = np.maximum(0.0, 1.0 - np.hypot(c.x / 7.0, (c.y - end) / 2.6))
        chips = np.maximum(chips, zone)
        c.rgb = c.rgb * (1 - 0.15 * chips[..., None])
        c.alpha = np.maximum(c.alpha, np.clip(chips * 1.6, 0, 0.85))
        # The trench of the byre's boards, dug along its walls and back end.
        if NEXT_SECTION[stage] == "byre":
            wx = house.wall_x
            along = (np.abs(np.abs(c.x) - wx) < 0.35) & (c.y > y0 - 0.2) & (c.y < y1)
            across = (np.abs(c.y - y0 - 0.27) < 0.35) & (np.abs(c.x) < wx + 0.2)
            trench = (along | across).astype(float)
            c.rgb = c.rgb * (1 - 0.55 * trench[..., None])
            c.alpha = np.maximum(c.alpha, trench * 0.9)
        return c.done()

    return paint


# ------------------------------------------------------------------ the Founders' longhouse and its yard

# The founding household's house is the village's landmark: wider, taller walls and a steeper roof than any
# other house (ridge about 14 m, the vanilla civic centres' 16 m with the poles at its yard gate).
FOUNDERS = Longhouse(
    [BYRE, ("living", 12.0), LOFT],
    wall_x=5.2,
    plate_top=6.2,
    pitch=52.0,
    overhang_x=1.3,
    door_half=1.3,
    door_height=4.8,
    seed=21,
)
FOUNDERS_X = -6.6  # the house stands on the west side of the footprint, the yard on the east


def founders_yard(b, atlas) -> None:
    """The yard of the founding household (the Hofplatz): what its dropsite roles look like.

    Food: storage pits (sealed, open, covered), sheaves, a saddle quern, an oven. Wood: oak trunks and a
    woodstack. Stone and flint: nodules from the residual loams and adze-rock blanks by a knapping floor.
    Cattle: a small wattle pen with hay. A low wattle fence closes the yard on the east."""
    storage_pit(b, atlas, 4.0, 9.5, 1.4, seed=1, state="sealed")
    storage_pit(b, atlas, 7.6, 11.4, 1.3, seed=2, state="open")
    storage_pit(b, atlas, 8.4, 7.2, 1.2, seed=3, state="covered")
    jar(b, atlas, 6.4, 12.6, seed=4)
    jar(b, atlas, 7.0, 13.4, scale=0.85, seed=5)
    for k, (sx, sy) in enumerate([(2.2, 13.2), (3.0, 13.8), (2.6, 12.4), (3.6, 12.9)]):
        sheaf(b, atlas, sx, sy, lean=0.25, seed=k)
    quern(b, atlas, 1.8, 6.0, angle=0.4, seed=6)
    oven(b, atlas, 4.2, 3.0, radius=1.5, angle=0.2, seed=7)
    # Wood.
    woodstack(b, atlas, Place(11.2, 1.5, 0.0), length=4.6, rows=4, radius=0.32, seed=8)
    trunk(b, atlas, (5.0, -2.4, 0.5), (12.0, -1.6, 0.46), 0.5, seed=9, charred_end=True)
    trunk(b, atlas, (5.6, -3.8, 0.42), (11.4, -4.4, 0.4), 0.42, seed=10)
    # Stone and flint.
    stones(b, atlas, 3.0, -4.5, 1.4, 22, 0.32, "flint", seed=11)
    stones(b, atlas, 3.4, -7.4, 1.0, 12, 0.3, "amphibolite", seed=12)
    # A small pen for a cow or two, in the back corner, with hay.
    pen = [(5.2, -8.4), (12.4, -8.4), (12.4, -15.0), (5.2, -15.0)]
    wattle_fence(b, atlas, [pen[0], pen[1], pen[2], pen[3], (5.2, -10.6)], height=2.0, seed=13)
    hay_heap(b, atlas, 10.6, -13.2, r=1.3, h=1.2, seed=14)
    log(b, atlas, (7.0, -10.2, 0.4), (9.8, -10.2, 0.4), 0.34, region="split", seed=15)  # a trough
    # The yard fence on the east, open in the middle.
    wattle_fence(b, atlas, [(12.6, 15.0), (12.6, 4.6)], height=1.9, seed=16)
    wattle_fence(b, atlas, [(12.6, -1.4), (12.6, -8.4)], height=1.9, seed=17)
    spots = rack(b, atlas, Place(10.0, 9.6, math.pi / 2), width=3.0, height=2.8, levels=1, seed=18)
    hanging_hide(b, atlas, Place(10.0, 9.6, math.pi / 2), (0.0, 0.0, 2.6), width=2.2, drop=1.8, region="hide", seed=19)
    del spots
    # Two tall poles at the yard's gate with painted hides and shell strings: the founders' mark, seen from
    # the whole village (a reconstruction).
    goods_pole(b, atlas, 13.2, 5.4, height=16.0, angle=math.pi / 2, seed=20)
    goods_pole(b, atlas, 13.2, -2.2, height=15.0, angle=math.pi / 2, seed=24)
    b.prop_point("hearth", (4.2 + 1.5 * math.cos(0.2), 3.0 + 1.5 * math.sin(0.2), 1.6))


def build_founders(atlas):
    b = MeshBuilder()
    placed(longhouse, FOUNDERS_X, 0.0)(b, atlas, FOUNDERS)
    founders_yard(b, atlas)
    half = FOUNDERS.length / 2
    jar(b, atlas, FOUNDERS_X + 2.8, half + 1.0, seed=31)
    bowl(b, atlas, FOUNDERS_X - 2.6, half + 0.8, seed=32)
    return b


def build_founders_foundation(atlas):
    b = MeshBuilder()
    h = FOUNDERS
    site(
        b,
        atlas,
        (FOUNDERS_X - h.wall_x, -h.length / 2, FOUNDERS_X + h.wall_x, h.length / 2),
        house_posts(h, FOUNDERS_X),
        seed=22,
        height=3.8,
    )
    plank_stack(b, atlas, Place(5.0, 6.0, 0.0), length=4.4, width=0.6, layers=4, seed=23)
    woodstack(b, atlas, Place(9.0, -3.0, 0.0), length=4.4, rows=4, radius=0.34, seed=24)
    trunk(b, atlas, (3.5, -9.0, 0.5), (11.0, -8.0, 0.48), 0.5, seed=25)
    for k in range(5):
        stake(b, atlas, 12.6, 15.0 - k * 5.8, 2.2, 0.1, seed=26 + k)
    return b


def build_founders_ruin(atlas):
    b = MeshBuilder()
    ruin(b, atlas, [roof_rect(FOUNDERS, FOUNDERS_X, 0.0)], house_posts(FOUNDERS, FOUNDERS_X), seed=27)
    stones(b, atlas, 3.0, -4.5, 1.4, 14, 0.32, "flint", seed=11)
    storage_pit(b, atlas, 7.6, 11.4, 1.3, seed=2, state="open")
    return b


def paint_founders_ground(h, w):
    c = ground.canvas(h, w, 36.0, 40.0, seed=320, half_x=17.0, half_y=18.6, sharp=3.5)
    spans = [(y0, y1) for _, y0, y1 in FOUNDERS.section_spans()]
    shifted = ground.Canvas(c.x - FOUNDERS_X, c.y, c.rgb, c.height, c.alpha, c.seed)
    ground.lateral_pits(shifted, FOUNDERS.wall_x, spans, gap=1.0, width=1.3)
    c.rgb, c.height, c.alpha = shifted.rgb, shifted.height, shifted.alpha
    ground.ash(c, [(4.2 + 2.0, 3.3, 0.9)])
    ground.debris(c, [(3.2, -5.5, 3.0)], colour="#E0D8C6", density=0.86)  # knapping debris
    ground.debris(c, [(9.0, -0.5, 3.5)], colour="#B89A6A", density=0.86)  # wood chips
    ground.stain(c, [(8.8, -11.8, 3.6)], "#4E4330", 0.55)  # trodden dung in the pen
    return c.done()


# ------------------------------------------------------------------ the Daughter hamlet

HAMLET = Longhouse([("byre", 7.0), ("living", 11.0)], wall_x=4.2, plate_top=4.8, seed=31)
HAMLET_X = -4.6


def build_hamlet(atlas):
    """A small longhouse of two sections with a palisaded yard: the producer settlement by the flint."""
    b = MeshBuilder()
    placed(longhouse, HAMLET_X, 0.0)(b, atlas, HAMLET)
    # Palisade of split oak stakes round the yard on the east, open towards the front.
    rng_heights = [3.1, 3.4, 2.9, 3.3, 3.0, 3.5, 3.2]
    pts = []
    for k in range(30):
        y = -9.6 + k * 0.64
        pts.append((8.8, y))
    for k in range(11):
        pts.append((1.6 + k * 0.66, -9.6))
    for k, (px, py) in enumerate(pts):
        b.post(
            (px, py, 0.0),
            rng_heights[k % 7] * 1.3,
            0.33,  # stakes touching, as a palisade, not a picket fence
            5,
            atlas.uv("split", 0.0, 0.0, 0.27, 1.0),  # weathered
            top_radius=0.05,
            cap=atlas.uv("split", 0.1, 0.9, 0.2, 1.0),
            wobble=0.25,
            seed=40 + k,
        )
    log(b, atlas, (8.6, -9.4, 2.2), (8.6, 9.3, 2.2), 0.1, seed=41)  # a rail binding the stakes
    stones(b, atlas, 4.0, -3.5, 1.8, 30, 0.34, "flint", seed=42)
    stones(b, atlas, 6.2, -6.6, 1.0, 10, 0.3, "flint", seed=43)
    storage_pit(b, atlas, 4.2, 4.0, 1.2, seed=44, state="sealed")
    storage_pit(b, atlas, 6.8, 6.4, 1.1, seed=45, state="covered")
    woodstack(b, atlas, Place(7.2, 0.6, 0.0), length=3.6, rows=3, radius=0.3, seed=46)
    jar(b, atlas, 2.8, 7.6, seed=47)
    return b


def build_hamlet_foundation(atlas):
    b = MeshBuilder()
    h = HAMLET
    site(
        b,
        atlas,
        (HAMLET_X - h.wall_x, -h.length / 2, HAMLET_X + h.wall_x, h.length / 2),
        house_posts(h, HAMLET_X),
        seed=48,
        height=3.4,
    )
    woodstack(b, atlas, Place(5.0, 0.0, 0.0), length=4.0, rows=3, radius=0.32, seed=49)
    for k in range(6):
        stake(b, atlas, 8.8, -9.6 + k * 3.8, 2.8, 0.18, seed=50 + k, region="split")
    return b


def build_hamlet_ruin(atlas):
    b = MeshBuilder()
    ruin(b, atlas, [roof_rect(HAMLET, HAMLET_X, 0.0)], house_posts(HAMLET, HAMLET_X), seed=51)
    stones(b, atlas, 4.0, -3.5, 1.8, 18, 0.34, "flint", seed=42)
    return b


def paint_hamlet_ground(h, w):
    c = ground.canvas(h, w, 26.0, 28.0, seed=330, half_x=12.0, half_y=12.8, sharp=3.5)
    spans = [(y0, y1) for _, y0, y1 in HAMLET.section_spans()]
    shifted = ground.Canvas(c.x - HAMLET_X, c.y, c.rgb, c.height, c.alpha, c.seed)
    ground.lateral_pits(shifted, HAMLET.wall_x, spans, gap=0.9, width=1.2)
    c.rgb, c.height, c.alpha = shifted.rgb, shifted.height, shifted.alpha
    ground.debris(c, [(4.6, -4.0, 4.5)], colour="#E0D8C6", density=0.84)
    return c.done()


# ------------------------------------------------------------------ the Great longhouse

GREAT = Longhouse(
    [("byre", 12.0), ("living", 22.0), ("loft", 14.0)],
    wall_x=5.4,
    plate_top=6.0,
    pitch=48.0,
    door_half=1.3,
    door_height=4.8,
    overhang_x=1.2,
    seed=41,
)


def build_great(atlas):
    b = MeshBuilder()
    longhouse(b, atlas, GREAT)
    half = GREAT.length / 2
    # The gathering place before the door: a hearth, logs to sit on, pots, a rack of hides.
    from neolithic_art.lbk_parts import hearth

    # The elite house's front: a porch on heavy doubled posts under the gable, painted hides hung either side of
    # the door, a large hearth before it (a reconstruction).
    wx = GREAT.wall_x
    for sx in (-1, 1):
        for dx in (0.0, 0.7):
            b.post(
                (sx * (wx - 1.2 + dx), half + 3.2, 0.0),
                GREAT.plate_top + 1.2,
                0.42,
                9,
                atlas.uv("post"),
                top_radius=0.36,
                cap=atlas.uv("log_ends"),
                wobble=0.1,
                seed=60 + int(sx * 10 + dx * 10),
            )
        log(
            b,
            atlas,
            (sx * (wx - 1.2), half - 0.2, GREAT.plate_top + 1.0),
            (sx * (wx - 1.2), half + 3.4, GREAT.plate_top + 1.0),
            0.2,
        )
        hide_place = Place(sx * (GREAT.door_half + 1.9), half + 0.45, 0.0)
        log(b, atlas, hide_place((-1.2, 0.0, 4.6)), hide_place((1.2, 0.0, 4.6)), 0.08, seed=70 + sx)
        hanging_hide(b, atlas, hide_place, (0.0, 0.0, 4.6), width=2.2, drop=3.2, region="hide", seed=72 + sx)
    log(
        b,
        atlas,
        (-(wx - 0.8), half + 3.2, GREAT.plate_top + 1.15),
        (wx - 0.8, half + 3.2, GREAT.plate_top + 1.15),
        0.24,
    )
    hearth(b, atlas, 0.0, half + 2.3, radius=1.3, seed=42)
    for k, a in enumerate((-0.4, 0.4)):
        log(
            b,
            atlas,
            (-3.6 * math.cos(a) - 1.2, half + 2.0 + 2.4 * math.sin(a), 0.38),
            (-3.6 * math.cos(a) + 1.2, half + 2.6 + 2.4 * math.sin(a), 0.38),
            0.36,
            seed=43 + k,
        )
    jar(b, atlas, 6.4, half + 1.2, seed=45)
    jar(b, atlas, 7.0, half + 2.0, scale=0.8, seed=46)
    bowl(b, atlas, 2.4, half + 3.0, seed=47)
    woodstack(b, atlas, Place(GREAT.wall_x + 1.0, -6.0, 0.0), length=4.0, rows=3, radius=0.3, seed=48)
    woodstack(b, atlas, Place(-GREAT.wall_x - 1.0, 4.0, 0.0), length=4.0, rows=3, radius=0.3, seed=49)
    b.prop_point("hearth", (0.0, half + 2.3, 0.2))
    return b


def build_great_foundation(atlas):
    b = MeshBuilder()
    g = GREAT
    site(b, atlas, (-g.wall_x, -g.length / 2, g.wall_x, g.length / 2), house_posts(g), seed=52, height=4.0)
    plank_stack(b, atlas, Place(g.wall_x + 1.8, 8.0, 0.0), length=4.4, width=0.6, layers=4, seed=53)
    woodstack(b, atlas, Place(-g.wall_x - 1.6, -10.0, 0.0), length=4.4, rows=4, radius=0.36, seed=54)
    return b


def build_great_ruin(atlas):
    b = MeshBuilder()
    ruin(b, atlas, [roof_rect(GREAT, 0.0, 0.0)], house_posts(GREAT), seed=55, heap_height=1.8)
    return b


def paint_great_ground(h, w):
    c = ground.canvas(h, w, 23.0, 60.0, seed=340, half_x=10.4, half_y=28.4, sharp=3.5)
    ground.lateral_pits(c, GREAT.wall_x, [(y0, y1) for _, y0, y1 in GREAT.section_spans()], gap=0.6, width=1.1)
    ground.ash(c, [(0.0, GREAT.length / 2 + 2.3, 1.7)])
    return c.done()


# ------------------------------------------------------------------ the structure

GROUNDS = {
    **{
        f"longhouse_stage{s}_ground": Ground(f"longhouse_stage{s}_ground", 20.0, 38.0, paint_stage_ground(s))
        for s in (1, 2, 3)
    },
    "longhouse_founders_ground": Ground("longhouse_founders_ground", 36.0, 40.0, paint_founders_ground),
    "longhouse_hamlet_ground": Ground("longhouse_hamlet_ground", 26.0, 28.0, paint_hamlet_ground),
    "longhouse_great_ground": Ground("longhouse_great_ground", 23.0, 60.0, paint_great_ground, pixels_per_metre=18.0),
    **{
        f"longhouse_site_{NEXT_SECTION[s]}_ground": Ground(
            f"longhouse_site_{NEXT_SECTION[s]}_ground", 20.0, 38.0, paint_site_ground(s), pixels_per_metre=14.0
        )
        for s in (1, 2)
    },
}

STAGE_LOOKS = [
    "the living section, the byre and loft staked out",
    "living section and byre, the loft staked out",
    "byre, living section and grain loft",
]
SMOKE = [("particle/smoke_light.xml", "smoke")]

STEP_LOOKS = [
    "posts, wall plates, purlins and tie beams up; poles and timber stacked; clay pits dug",
    "rafters and the lower laths on, the walls going up; reed bundles heaped, a ladder",
    "the lower half of the roof thatched, the walls closed and daubed low",
]


def site_name(stage: int, step: int) -> str:
    return f"longhouse_site_{NEXT_SECTION[stage]}_{step}"


def upgrade_group(stage: int) -> list[list[tuple[str, int, list[tuple[str, str]]]]]:
    """The variants UpgradeSteps.js selects while the stage upgrades: none, then the site at each step."""
    if stage not in NEXT_SECTION:
        return []
    return [
        [("upgrade_none", 1, [])]
        + [
            (f"upgrade_{step}", 0, [(f"structures/neolithic/{site_name(stage, step)}.xml", "upgrade_site")])
            for step in range(1, STEPS + 1)
        ]
    ]


ACTORS = []
for s in (1, 2, 3):
    ACTORS += [
        Actor(
            f"longhouse_stage{s}",
            f"longhouse_stage{s}",
            ground=GROUNDS[f"longhouse_stage{s}_ground"],
            props=SMOKE,
            destruction="large",
            comment=f"Longhouse, stage {s}: {STAGE_LOOKS[s - 1]}.",
            groups=upgrade_group(s),
        ),
        Actor(
            f"longhouse_stage{s}_rubble",
            f"longhouse_stage{s}_rubble",
            kind="rubble",
            comment=f"Burnt ruin of the Longhouse, stage {s}.",
        ),
    ]
for s in NEXT_SECTION:
    for step in range(1, STEPS + 1):
        ACTORS.append(
            Actor(
                site_name(s, step),
                site_name(s, step),
                kind="plain",
                bake=True,
                ground=GROUNDS[f"longhouse_site_{NEXT_SECTION[s]}_ground"],
                comment=(
                    f"Building site of the {NEXT_SECTION[s]} while the Longhouse, stage {s}, upgrades "
                    f"(step {step} of {STEPS}, UpgradeSteps.js): {STEP_LOOKS[step - 1]}."
                ),
            )
        )
ACTORS += [
    Actor(
        "fndn_longhouse",
        "fndn_longhouse",
        kind="foundation",
        ground=GROUNDS["longhouse_stage3_ground"],
        comment="Foundation of the Longhouse: the plan of the full house staked out, posts going up.",
    ),
    Actor(
        "longhouse_founders",
        "longhouse_founders",
        ground=GROUNDS["longhouse_founders_ground"],
        props=[*SMOKE, ("particle/smoke_light.xml", "hearth")],
        comment="Founders' longhouse: a full longhouse and its yard (pits, oven, woodstack, flint, a small pen).",
    ),
    Actor(
        "fndn_longhouse_founders",
        "fndn_longhouse_founders",
        kind="foundation",
        ground=GROUNDS["longhouse_founders_ground"],
        comment="Foundation of the Founders' longhouse.",
    ),
    Actor(
        "longhouse_founders_rubble",
        "longhouse_founders_rubble",
        kind="rubble",
        comment="Burnt ruin of the Founders' longhouse.",
    ),
    Actor(
        "longhouse_hamlet",
        "longhouse_hamlet",
        ground=GROUNDS["longhouse_hamlet_ground"],
        props=SMOKE,
        comment="Daughter hamlet: a longhouse of two sections and a palisaded yard with flint.",
    ),
    Actor(
        "fndn_longhouse_hamlet",
        "fndn_longhouse_hamlet",
        kind="foundation",
        ground=GROUNDS["longhouse_hamlet_ground"],
        comment="Foundation of the Daughter hamlet.",
    ),
    Actor(
        "longhouse_hamlet_rubble",
        "longhouse_hamlet_rubble",
        kind="rubble",
        comment="Burnt ruin of the Daughter hamlet.",
    ),
    Actor(
        "longhouse_great",
        "longhouse_great",
        ground=GROUNDS["longhouse_great_ground"],
        props=[*SMOKE, ("particle/flame_firepit_1.xml", "hearth"), ("particle/smoke_light.xml", "hearth")],
        comment="Great longhouse: a longhouse of 48 m with a gathering place before its door.",
    ),
    Actor(
        "fndn_longhouse_great",
        "fndn_longhouse_great",
        kind="foundation",
        ground=GROUNDS["longhouse_great_ground"],
        comment="Foundation of the Great longhouse.",
    ),
    Actor(
        "longhouse_great_rubble", "longhouse_great_rubble", kind="rubble", comment="Burnt ruin of the Great longhouse."
    ),
]

MESHES = {
    **{f"longhouse_stage{s}": build_stage(s) for s in (1, 2, 3)},
    **{f"longhouse_stage{s}_rubble": build_stage_ruin(s) for s in (1, 2, 3)},
    "fndn_longhouse": build_stage_foundation,
    "longhouse_founders": build_founders,
    "fndn_longhouse_founders": build_founders_foundation,
    "longhouse_founders_rubble": build_founders_ruin,
    "longhouse_hamlet": build_hamlet,
    "fndn_longhouse_hamlet": build_hamlet_foundation,
    "longhouse_hamlet_rubble": build_hamlet_ruin,
    "longhouse_great": build_great,
    "fndn_longhouse_great": build_great_foundation,
    "longhouse_great_rubble": build_great_ruin,
    **{site_name(s, step): build_site(s, step) for s in NEXT_SECTION for step in range(1, STEPS + 1)},
}

STRUCTURE = Structure("longhouses", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True)

if __name__ == "__main__":
    main(STRUCTURE)
