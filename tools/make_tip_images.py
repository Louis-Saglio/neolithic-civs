#!/usr/bin/env python3
"""Make the loading-screen tip images: one in-game screenshot per tip.

    flock <screen lock> tools/make_tip_images.py [NAME ...] [--size 1280x960]

Each tip of mod/gui/reference/tips/tipfiles.json shows `art/textures/ui/tips/<image>.png`.
0 A.D.'s own tip images are screenshots of the game at 512 x 512 pixels, of which the top
512 x 384 are drawn (the tip frame is 4:3) and the rest is transparent. This script makes
the mod's the same way: it lays the scenes of `SCENES` (real entities of the mod, with orders
where people work, heal or fight) on one map of the art preview
(tools/art-preview/preview.py, a visual game: it needs the screen and goes through the lock),
takes one screenshot per scene and writes the 512 x 512 PNG. Without names, every scene.

The scenes are data: add a tip, then add a scene of the same name. A scene that shows an
unfinished model (stand-in art) is run again once the model is made.
"""

import argparse
import json
import math
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE / "art-preview"))
import scenes as art_scenes  # noqa: E402  (the preview's helper templates: wounded and dummy units)


TIPS_DIR = REPO / "mod/art/textures/ui/tips"
TIP_FILES = REPO / "mod/gui/reference/tips/tipfiles.json"
SIZE = 512  # the PNG is 512 x 512, the picture fills its top 512 x 384
PICTURE = (512, 384)
SPACING = 100.0  # metres between the stations of a map
CENTRE = 256.0  # the map is 512 m wide
FACING = math.pi  # an entity turned towards a camera that looks along +Z

# A target that never dies, for the fights.
TARGET = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <Health><Max>1000000</Max></Health>
  <Capturable disable=""/>
</Entity>
"""
TARGET_TEMPLATE = "art_preview/tip_target"
TARGET_PARENT = "structures/lbk/longhouse_stage3"
WOUNDED = "art_preview/wounded"
DUMMY_FREE = "art_preview/tip_free"
LBK, TRYP, YAMN, CARD = "lbk", "tryp", "yamn", "card"

TREE = "gaia/tree/oak"
POPLAR = "gaia/tree/poplar"
FLINT = "gaia/ore/temperate_small"
FLINT_BIG = "gaia/ore/temperate_large"
MEDITERRANEAN = "medit_grass_field_dry"
SHORE = "aegean_sand_01_wet"


@dataclass
class Item:
    template: str
    dx: float
    dz: float
    angle: float = FACING
    player: int = 1
    tag: str | None = None


@dataclass
class Scene:
    """What one tip image shows: entities around a station, orders, and the camera."""

    items: list[Item]
    # Camera: the ground point looked at (offset from the station), its height, yaw, pitch (degrees), distance.
    look: tuple[float, float] = (0.0, 0.0)
    height: float = 2.0
    yaw: float = 0.0
    pitch: float = 28.0
    zoom: float = 40.0
    # (unit tag, type, target): the target is an item's tag, or for "walk" an (x, z) offset from the station.
    orders: list[tuple[str, str, str | tuple[float, float]]] = field(default_factory=list)
    settle: int = 3000
    # Orders given in a shot without a picture before the scene's own, and how long it lasts (ms): what has
    # happened by the time of the picture (an animal killed, then left).
    before: list[tuple[str, str, str | tuple[float, float]]] = field(default_factory=list)
    before_settle: int = 10000
    terrain: str = "temperate_grass_04"
    players: int = 1
    # Water at the station: (dx, dz, half-size) of a square sunk below the water level, its edge a beach.
    water: tuple[float, float, float] | None = None


def unit(civ: str, name: str) -> str:
    return f"units/{civ}/{name}"


def structure(civ: str, name: str) -> str:
    return f"structures/{civ}/{name}"


def trees(*spots: tuple[float, float], template: str = TREE) -> list[Item]:
    return [Item(template, x, z, 0.7 * i) for i, (x, z) in enumerate(spots)]


def person(template: str, x: float, z: float, tag: str | None = None, angle: float = FACING) -> Item:
    return Item(template, x, z, angle, 1, tag)


SCENES: dict[str, Scene] = {
    "three_peoples": Scene(
        [
            person(unit(LBK, "infantry_adze_b"), -5, 0),
            person(unit(TRYP, "infantry_axe_hammer_b"), 0, 0),
            person(unit(YAMN, "infantry_bow_b"), 5, 0),
            Item(structure(LBK, "longhouse_stage3"), -22, 30, FACING),
            Item(structure(TRYP, "house"), 0, 26, FACING),
            Item(unit(YAMN, "support_wagon_tilt"), 20, 24, FACING),
        ],
        look=(0, 12),
        height=3,
        pitch=20,
        zoom=46,
    ),
    "flint": Scene(
        [
            Item(FLINT_BIG, 0, 10, 0.3, 0, "m1"),
            Item(FLINT, 7, 8, 1.1, 0, "m2"),
            Item(FLINT, -7, 9, 2.0, 0, "m3"),
            person(unit(LBK, "infantry_adze_b"), -2, 4, "w1", 0.5),
            person(unit(LBK, "infantry_bow_b"), 4, 3, "w2", -0.5),
            person(unit(LBK, "support_female_citizen"), 0, 3, "w3", 0.2),
            Item(structure(LBK, "stone_yard"), -16, 6, FACING),
        ],
        look=(-2, 6),
        yaw=20,
        zoom=38,
        orders=[("w1", "gather", "m3"), ("w2", "gather", "m2"), ("w3", "gather", "m1")],
        settle=5000,
    ),
    "cattle": Scene(
        [
            person(unit(LBK, "cow"), -4, 0, None, 0.6),
            person(unit(LBK, "cow"), 2, 2, None, 2.4),
            person(unit(LBK, "cow"), 7, -1, None, 4.0),
            person(unit(LBK, "cow"), -1, 6, None, 1.2),
            Item(structure(LBK, "civil_centre"), 4, 40, FACING),
        ],
        look=(2, 13),
        yaw=15,
        pitch=20,
        zoom=38,
    ),
    "rotting_meat": Scene(
        # A carcass left where it fell: bowmen shoot a cow (of the second player, so that they may), then walk
        # off out of the picture and nobody butchers it. The cow beyond is alive.
        [
            Item(unit(LBK, "cow"), 0, 5, 1.0, 2, "c1"),
            person(unit(LBK, "infantry_bow_b"), -22, -4, "b1", 1.2),
            person(unit(LBK, "infantry_bow_b"), -23, -1, "b2", 1.2),
            person(unit(LBK, "infantry_bow_b"), -24, 2, "b3", 1.2),
            person(unit(LBK, "infantry_bow_b"), -22, 5, "b4", 1.2),
            person(unit(LBK, "cow"), 9, 13, None, 2.0),
            Item(structure(LBK, "storage_pits"), -6, 24, FACING),
        ],
        look=(0, 6),
        yaw=25,
        pitch=30,
        zoom=13,
        before=[(b, "attack", "c1") for b in ("b1", "b2", "b3", "b4")],
        before_settle=14000,
        orders=[(b, "walk", (-45.0, -30.0 + 3 * k)) for k, b in enumerate(("b1", "b2", "b3", "b4"))],
        settle=9000,
        players=2,
    ),
    "slaughter_animals": Scene(
        [
            Item(structure(LBK, "cattle_pen"), 0, 14, FACING),
            person(unit(LBK, "pig"), -6, -2, None, 0.5),
            person(unit(LBK, "pig"), 0, -3, None, 2.2),
            person(unit(LBK, "pig"), 5, -1, None, 4.0),
            person(unit(YAMN, "sheep"), 11, -3, None, 1.0),
            person(unit(YAMN, "sheep"), 13, 2, None, 3.0),
            person(unit(LBK, "support_female_citizen"), -2, 6, None, 0.4),
        ],
        look=(3, 5),
        yaw=20,
        pitch=26,
        zoom=30,
    ),
    "no_cavalry": Scene(
        [
            person(unit(LBK, "infantry_adze_b"), -3, 0, "a1", 0),
            person(unit(LBK, "infantry_adze_b"), 0, 0, "a2", 0),
            person(unit(LBK, "infantry_adze_e"), 3, 0, "a3", 0),
            person(unit(LBK, "herd_dog"), 8, -5, None, 0.4),
            Item(TARGET_TEMPLATE, 0, 14, FACING, 2, "t1"),
        ],
        look=(0, 7),
        yaw=25,
        pitch=26,
        zoom=34,
        orders=[("a1", "attack", "t1"), ("a2", "attack", "t1"), ("a3", "attack", "t1")],
        settle=7000,
        players=2,
    ),
    "ditches": Scene(
        [
            Item(structure(LBK, "ditch_long"), -34, 8, math.pi / 2),
            Item(structure(LBK, "corner_post"), -16, 8, math.pi / 2),
            Item(structure(LBK, "ditch_medium"), 2, 8, math.pi / 2),
            Item(structure(LBK, "ditch_long"), 38, 8, math.pi / 2),
            person(unit(LBK, "infantry_adze_b"), -2, -3),
            person(unit(LBK, "support_female_citizen"), 6, -4),
        ],
        look=(2, 8),
        yaw=15,
        pitch=32,
        zoom=44,
    ),
    "healers": Scene(
        [
            person(unit(LBK, "support_healer"), -9, 0, "h1", 0.3),
            Item(WOUNDED, -6, 2.5, 0.0, 1, "x1"),
            person(unit(TRYP, "support_healer"), 0, 0, "h2", 0.3),
            Item(WOUNDED, 3, 2.5, 0.0, 1, "x2"),
            person(unit(YAMN, "support_healer"), 9, 0, "h3", 0.3),
            Item(WOUNDED, 12, 2.5, 0.0, 1, "x3"),
        ],
        look=(1, 2),
        yaw=10,
        pitch=26,
        zoom=22,
        orders=[("h1", "heal", "x1"), ("h2", "heal", "x2"), ("h3", "heal", "x3")],
        settle=4500,
    ),
    "technology_steps": Scene(
        [
            *trees((8, 17), (15, 19), (21, 16)),
            person(unit(LBK, "infantry_adze_b"), 6, 12, "w1", 0.5),
            person(unit(LBK, "infantry_adze_a"), 13, 14, "w2", -0.5),
            person(unit(LBK, "support_female_citizen"), 19, 11, "w3", 0.2),
            Item(structure(LBK, "carpentry_yard"), -4, 12, FACING),
        ],
        look=(7, 12),
        yaw=12,
        pitch=30,
        zoom=34,
        orders=[("w1", "gather", "t0"), ("w2", "gather", "t1"), ("w3", "gather", "t2")],
        settle=6000,
    ),
    "longhouses_grow": Scene(
        [
            Item(structure(LBK, "longhouse_stage1"), -20, 0, FACING),
            Item(structure(LBK, "longhouse_stage2"), 0, 0, FACING),
            Item(structure(LBK, "longhouse_stage3"), 20, 0, FACING),
        ],
        look=(0, 0),
        yaw=25,
        pitch=32,
        zoom=70,
    ),
    "barracks_in_every_house": Scene(
        [
            Item(structure(LBK, "longhouse_stage3"), -16, 12, FACING),
            Item(structure(LBK, "longhouse_stage3"), 4, 12, FACING),
            Item(structure(LBK, "longhouse_stage3"), 24, 12, FACING),
            person(unit(LBK, "infantry_adze_house"), -14, -4),
            person(unit(LBK, "infantry_bow_house"), -10, -5),
            person(unit(LBK, "infantry_adze_house"), 4, -4),
            person(unit(LBK, "infantry_bow_house"), 8, -5),
            person(unit(LBK, "infantry_adze_house"), 26, -4),
        ],
        look=(4, 8),
        yaw=15,
        pitch=28,
        zoom=64,
    ),
    "daughter_hamlets": Scene(
        [
            Item(structure(LBK, "daughter_hamlet"), -12, 4, FACING),
            Item(FLINT_BIG, 14, 6, 0.3, 0, "m1"),
            Item(FLINT, 20, 2, 1.1, 0, "m2"),
            Item(FLINT, 10, 14, 2.0, 0, "m3"),
            person(unit(LBK, "infantry_adze_b"), 12, 1, "w1", 0.5),
            person(unit(LBK, "support_female_citizen"), 18, -1, "w2", 0.2),
            person(unit(LBK, "infantry_bow_b"), 8, 11, "w3", 0.3),
        ],
        look=(3, 6),
        yaw=20,
        pitch=28,
        zoom=52,
        orders=[("w1", "gather", "m1"), ("w2", "gather", "m2"), ("w3", "gather", "m3")],
        settle=5000,
    ),
    "bowmen_on_the_bank": Scene(
        [
            Item(structure(LBK, "ditch_long"), -22, 6, math.pi / 2, 1, "d1"),
            Item(structure(LBK, "screened_gate"), 0, 6, math.pi / 2, 1, "g1"),
            Item(structure(LBK, "ditch_long"), 22, 6, math.pi / 2, 1, "d2"),
            person(unit(LBK, "infantry_bow_b"), -14, -2, "b1"),
            person(unit(LBK, "infantry_bow_b"), -8, -2, "b2"),
            person(unit(LBK, "infantry_bow_b"), 14, -2, "b3"),
            person(unit(LBK, "infantry_adze_b"), 0, -6),
        ],
        look=(-10, 6),
        yaw=-30,
        pitch=24,
        zoom=40,
        orders=[("b1", "occupy-turret", "d1"), ("b2", "occupy-turret", "d1"), ("b3", "occupy-turret", "d2")],
        settle=9000,
    ),
    "houses_are_dropsites": Scene(
        [
            Item(structure(TRYP, "house"), -16, 14, FACING),
            Item(structure(TRYP, "house"), 4, 14, FACING),
            Item(structure(TRYP, "field"), 0, -6, FACING, 1, "f1"),
            person(unit(TRYP, "support_worker"), -6, -6, "w1", 0.5),
            person(unit(TRYP, "support_worker"), 6, -4, "w2", 0.2),
        ],
        look=(0, 4),
        yaw=20,
        pitch=30,
        zoom=50,
        orders=[("w1", "gather", "f1"), ("w2", "gather", "f1")],
        settle=7000,
        terrain="steppe_grass_02",
    ),
    "burn_the_house": Scene(
        [
            Item(structure(TRYP, "burnt_mound"), 0, 8, FACING),
            Item(structure(TRYP, "house"), -22, 8, FACING),
            Item(structure(TRYP, "house"), 22, 8, FACING),
            Item(structure(TRYP, "house"), 0, 28, FACING),
            person(unit(TRYP, "support_worker"), 4, -2),
            person(unit(TRYP, "support_worker"), -4, -1),
        ],
        look=(0, 10),
        yaw=15,
        pitch=32,
        zoom=64,
        terrain="steppe_grass_02",
    ),
    "two_storey_houses": Scene(
        [
            Item(structure(TRYP, "house_two_storey"), -12, 10, FACING),
            Item(structure(TRYP, "house_two_storey"), 10, 10, FACING),
            person(unit(TRYP, "infantry_bow_b"), -6, -4),
            person(unit(TRYP, "infantry_dart_b"), 0, -5),
            person(unit(TRYP, "infantry_bow_b"), 6, -4),
        ],
        look=(0, 6),
        yaw=18,
        pitch=26,
        zoom=46,
        terrain="steppe_grass_02",
    ),
    "manured_fields": Scene(
        [
            Item(structure(TRYP, "field"), -10, 16, FACING, 1, "f1"),
            Item(structure(TRYP, "field"), 12, 16, FACING, 1, "f2"),
            person(unit(TRYP, "cattle"), 1, 4, None, 1.0),
            person(unit(TRYP, "cattle"), 5, 0, None, 2.6),
            person(unit(TRYP, "cattle"), -3, 1, None, 4.2),
            person(unit(TRYP, "support_worker"), -8, 8, "w1", 0.5),
            person(unit(TRYP, "support_worker"), 10, 9, "w2", 0.2),
        ],
        look=(1, 8),
        yaw=15,
        pitch=26,
        zoom=34,
        orders=[("w1", "gather", "f1"), ("w2", "gather", "f2")],
        settle=7000,
        terrain="steppe_grass_02",
    ),
    "herds_without_fields": Scene(
        [
            Item(structure(YAMN, "stock_pen"), 0, 14, FACING),
            person(unit(YAMN, "cattle"), -8, -2, None, 0.6),
            person(unit(YAMN, "cattle"), -3, -5, None, 2.0),
            person(unit(YAMN, "sheep"), 5, -3, None, 1.0),
            person(unit(YAMN, "sheep"), 9, 0, None, 3.0),
            person(unit(YAMN, "sheep"), 7, -6, None, 4.0),
            person(unit(YAMN, "support_herder"), 1, -1, None, 0.3),
        ],
        look=(0, 6),
        yaw=20,
        pitch=26,
        zoom=44,
        terrain="steppe_grass_01",
    ),
    "ox_wagons": Scene(
        [
            *trees((-4, 14), (3, 16), (9, 13), template=POPLAR),
            person(unit(YAMN, "support_wagon"), 0, 4, None, 0.6),
            person(unit(YAMN, "support_wagon_tilt"), -14, 2, None, 0.0),
            person(unit(YAMN, "support_herder"), -4, 9, "w1", 0.3),
            person(unit(YAMN, "support_herder"), 4, 10, "w2", 0.3),
            person(unit(YAMN, "support_herder"), 9, 8, "w3", 0.3),
        ],
        look=(-4, 8),
        yaw=25,
        pitch=26,
        zoom=30,
        orders=[("w1", "gather", "t0"), ("w2", "gather", "t1"), ("w3", "gather", "t2")],
        settle=7000,
        terrain="steppe_grass_01",
    ),
    "wagon_camps": Scene(
        [
            Item(structure(YAMN, "wagon_camp"), -6, 16, FACING),
            person(unit(YAMN, "cattle"), 12, 2, None, 0.6),
            person(unit(YAMN, "cattle"), 18, 7, None, 2.0),
            person(unit(YAMN, "horse"), 8, -4, None, 1.0),
            person(unit(YAMN, "horse"), 15, -3, None, 3.0),
            person(unit(YAMN, "support_wagon"), -8, -2, None, 0.5),
        ],
        look=(4, 8),
        yaw=20,
        pitch=26,
        zoom=58,
        terrain="steppe_grass_01",
    ),
    "kurgans": Scene(
        [
            Item(structure(YAMN, "kurgan"), 0, 14, FACING),
            person(unit(YAMN, "support_healer"), -4, -2, None, 0.4),
            person(unit(YAMN, "support_herder"), 4, -3, None, 2.6),
            person(unit(YAMN, "infantry_bow_b"), 8, -1, None, 3.2),
        ],
        look=(0, 8),
        yaw=18,
        pitch=26,
        zoom=52,
        terrain="steppe_grass_01",
    ),
    "pioneer_camps": Scene(
        [
            Item(structure(CARD, "civil_centre"), -18, 34, FACING),
            Item(structure(CARD, "pioneer_camp"), 10, 10, FACING + 0.4),
            person(unit(CARD, "support_female_citizen"), 4, 2, None, 0.6),
            person(unit(CARD, "support_female_citizen"), 7, 0, None, 2.0),
            person(unit(CARD, "infantry_bow_b"), 13, 1, None, 3.0),
            *trees((24, 18), (28, 6), template="gaia/tree/euro_beech"),
        ],
        look=(4, 12),
        yaw=15,
        pitch=26,
        zoom=46,
        terrain=MEDITERRANEAN,
    ),
    "rock_shelters": Scene(
        [
            Item(structure(CARD, "rock_shelter"), 0, 12, FACING),
            person(unit(CARD, "goat"), -6, 0, None, 0.6),
            person(unit(CARD, "goat"), -2, -2, None, 2.0),
            person(unit(CARD, "sheep"), 4, -1, None, 1.0),
            person(unit(CARD, "sheep"), 8, 2, None, 3.0),
            person(unit(CARD, "support_female_citizen"), 1, 1, None, 0.3),
        ],
        look=(0, 6),
        yaw=20,
        pitch=26,
        zoom=36,
        terrain=MEDITERRANEAN,
    ),
    "goats_and_sheep": Scene(
        [
            Item(structure(CARD, "fold"), -4, 16, FACING),
            person(unit(CARD, "goat"), -6, 0, None, 0.6),
            person(unit(CARD, "goat"), -1, -3, None, 2.4),
            person(unit(CARD, "goat"), 3, 1, None, 4.0),
            person(unit(CARD, "goat"), -3, 4, None, 1.2),
            person(unit(CARD, "sheep"), 8, -1, None, 2.0),
            person(unit(CARD, "sheep"), 10, 3, None, 3.6),
        ],
        look=(0, 6),
        yaw=15,
        pitch=24,
        zoom=32,
        terrain=MEDITERRANEAN,
    ),
    "cockle_beds": Scene(
        # The sea lies behind the station (away from the map's middle, where the other stations are), so the
        # camera turns round to face it.
        [
            Item("gaia/shellfish/cockle_bed", 6, -16, 0.4, 0, "s1"),
            Item("gaia/shellfish/cockle_bed", -5, -17, 2.0, 0, "s2"),
            Item("gaia/shellfish/cockle_bed", -15, -14, 4.2, 0),
            Item(unit(CARD, "ship_fishing"), -2, -34, 1.2),
            person(unit(CARD, "support_female_citizen"), 7, -9, "w1", 0.0),
            person(unit(CARD, "support_female_citizen"), -3, -8, "w2", 0.3),
            person(unit(CARD, "support_female_citizen"), -6, -6, "w3", -0.2),
            Item(structure(CARD, "pioneer_camp"), 26, 4, 0.0),
        ],
        look=(0, -18),
        yaw=190,
        pitch=30,
        zoom=30,
        orders=[("w1", "gather", "s1"), ("w2", "gather", "s2"), ("w3", "gather", "s2")],
        settle=7000,
        terrain=MEDITERRANEAN,
        water=(0, -114, 100),
    ),
    "horses": Scene(
        [
            person(unit(YAMN, "horse"), -6, 0, None, 0.6),
            person(unit(YAMN, "horse"), 0, 2, None, 2.2),
            person(unit(YAMN, "horse"), 6, -1, None, 4.0),
            person(unit(YAMN, "horse"), 11, 4, None, 1.2),
            person(unit(YAMN, "support_herder"), -2, -4, None, 0.5),
            Item(structure(YAMN, "stock_pen"), 2, 22, FACING),
        ],
        look=(2, 6),
        yaw=15,
        pitch=22,
        zoom=40,
        terrain="steppe_grass_01",
    ),
}


def place(ox: float, oz: float, turn: float, dx: float, dz: float) -> tuple[float, float]:
    """The world position of the offset (dx, dz) of a station at (ox, oz) turned by `turn` radians."""
    return ox + dx * math.cos(turn) + dz * math.sin(turn), oz - dx * math.sin(turn) + dz * math.cos(turn)


def build(names: list[str]) -> dict:
    """The scene file of preview.py for the named scenes: one station each, on a grid round the middle
    of the map. Each station is turned to look at the middle (the map's edge never shows)."""
    items: list[dict] = []
    shots: list[dict] = []
    patches: list[dict] = []
    templates = {
        TARGET_TEMPLATE: TARGET.format(parent=TARGET_PARENT),
        WOUNDED: art_scenes.WOUNDED,
    }
    players = 1
    columns = math.ceil(math.sqrt(len(names)))
    rows = math.ceil(len(names) / columns)
    for n, name in enumerate(names):
        scene = SCENES[name]
        ox = CENTRE + (n % columns - (columns - 1) / 2) * SPACING
        oz = CENTRE + (n // columns - (rows - 1) / 2) * SPACING
        turn = math.atan2(CENTRE - ox, CENTRE - oz) if abs(ox - CENTRE) + abs(oz - CENTRE) > 1 else 0.0

        players = max(players, scene.players)
        patches.append(
            {
                "x0": ox - SPACING / 2,
                "z0": oz - SPACING / 2,
                "x1": ox + SPACING / 2 - 1,
                "z1": oz + SPACING / 2 - 1,
                "terrain": scene.terrain,
            }
        )
        if scene.water:
            wx, wz = place(ox, oz, turn, scene.water[0], scene.water[1])
            half = scene.water[2]
            patches.append(
                {
                    "x0": wx - half,
                    "z0": wz - half,
                    "x1": wx + half,
                    "z1": wz + half,
                    "terrain": SHORE,
                    "height": -1.5,
                    "blend": 5,
                }
            )
        tags: dict[str, str] = {}
        tree_count = 0
        for item in scene.items:
            tag = item.tag
            if tag is None and item.template.startswith("gaia/tree/"):
                tag = f"t{tree_count}"
                tree_count += 1
            tag = f"{n}:{tag}" if tag else None
            if tag:
                tags[tag.split(":", 1)[1]] = tag
            x, z = place(ox, oz, turn, item.dx, item.dz)
            items.append(
                {
                    "template": item.template,
                    "x": x,
                    "z": z,
                    "angle": item.angle + turn,
                    "player": item.player,
                    **({"tag": tag} if tag else {}),
                }
            )

        def order(unit: str, kind: str, target, ox=ox, oz=oz, turn=turn, tags=tags) -> dict:
            if isinstance(target, tuple):
                wx, wz = place(ox, oz, turn, *target)
                return {"unit": tags[unit], "type": kind, "x": wx, "z": wz}
            return {"unit": tags[unit], "type": kind, "target": tags[target]}

        orders = [order(*o) for o in scene.orders]
        x, z = place(ox, oz, turn, *scene.look)
        if scene.before:
            shots.append(
                {
                    "name": f"_{name}_before",
                    "x": x,
                    "z": z,
                    "height": scene.height,
                    "yaw": scene.yaw + math.degrees(turn),
                    "pitch": scene.pitch,
                    "zoom": scene.zoom,
                    "orders": [order(*o) for o in scene.before],
                    "settle": scene.before_settle,
                }
            )
        shots.append(
            {
                "name": name,
                "x": x,
                "z": z,
                "height": scene.height,
                "yaw": scene.yaw + math.degrees(turn),
                "pitch": scene.pitch,
                "zoom": scene.zoom,
                "orders": orders,
                "settle": scene.settle,
            }
        )
    # The window is placed while the first shots run, and the textures are converted in the background:
    # two shots without a picture (names starting with "_") come first.
    warm = {**shots[0], "settle": 7000}
    shots = [{**warm, "name": "_window"}, {**warm, "name": "_textures"}, *shots]
    return {
        "hideTerritory": True,
        "name": "tips",
        "items": items,
        "shots": shots,
        "templates": templates,
        "players": players,
        "patches": patches,
    }


def finish(shot: Path, name: str) -> Path:
    """The screenshot as a tip image: 512 x 384 at the top of a transparent 512 x 512 PNG."""
    frame = Image.open(shot).convert("RGB")
    if abs(frame.width * 3 - frame.height * 4) > 8:
        # Hyprland gave the game a fullscreen window of the screen's shape (a new window takes over the
        # fullscreen state of its workspace): keep the middle 4:3 of it, the same view as a 4:3 window.
        width = frame.height * 4 // 3
        left = (frame.width - width) // 2
        frame = frame.crop((left, 0, left + width, frame.height))
    picture = frame.resize(PICTURE, Image.Resampling.LANCZOS)
    # 255 colours and index 255 for transparency: about a fifth of the size of a true-colour PNG.
    indexed = picture.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    canvas = Image.new("P", (SIZE, SIZE), 255)
    canvas.putpalette([*indexed.getpalette()[: 255 * 3], 0, 0, 0])
    canvas.paste(indexed, (0, 0))
    TIPS_DIR.mkdir(parents=True, exist_ok=True)
    target = TIPS_DIR / name
    canvas.save(target, optimize=True, transparency=255)
    return target


def tips() -> list[tuple[str, str, str]]:
    """(category, tip name, image file) of every tip of tipfiles.json; the tip name is the text file's
    stem without the `neolithic_` prefix, and names a scene."""
    out = []
    for category in json.loads(TIP_FILES.read_text()):
        for tip in category["files"]:
            stem = tip["textFile"].removesuffix(".txt").removeprefix("neolithic_")
            out.append((category["name"], stem, tip["imageFiles"][0]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="scenes to make (default: all)")
    ap.add_argument("--size", default="1280x960", help="window size, 4:3")
    ap.add_argument("--out", type=Path, default=Path("/tmp/neolithic-tip-shots"), help="raw screenshots")
    ap.add_argument("--hold-ms", type=int, default=2500)
    ap.add_argument("--scene-only", action="store_true", help="write the scene files and stop")
    args = ap.parse_args()
    wanted = args.names or list(SCENES)
    unknown = [n for n in wanted if n not in SCENES]
    if unknown:
        ap.error(f"unknown scenes: {', '.join(unknown)}")
    listed = tips()
    images = {name: image for _, name, image in listed}
    missing = [n for n in wanted if n not in images]
    if missing:
        ap.error(f"scenes without a tip in tipfiles.json: {', '.join(missing)}")
    # One game per category: the stations of a map are neighbours in the background of each other's picture.
    groups: dict[str, list[str]] = {}
    for category, name, _ in listed:
        if name in wanted:
            groups.setdefault(category, []).append(name)

    args.out.mkdir(parents=True, exist_ok=True)
    made, failed = 0, False
    for index, names in enumerate(groups.values()):
        scene_file = args.out / f"tips_scene_{index}.json"
        scene_file.write_text(json.dumps(build(names)))
        if args.scene_only:
            continue
        command = [
            sys.executable,
            str(HERE / "art-preview/preview.py"),
            "--scene-file",
            str(scene_file),
            "--full-size",
            "--size",
            args.size,
            "--hold-ms",
            str(args.hold_ms),
            "--out",
            str(args.out),
            "--timeout",
            "900",
        ]
        failed |= subprocess.run(command, check=False).returncode != 0
        for name in names:
            shot = args.out / f"tips_{name}.png"
            if shot.exists():
                finish(shot, images[name])
                made += 1
    if args.scene_only:
        return 0
    print(f"[tips] {made} of {len(wanted)} images written to {TIPS_DIR}")
    return 0 if made == len(wanted) and not failed else 1


if __name__ == "__main__":
    sys.exit(main())
