"""The House, the Two-storey House and the Burnt House Mound of Cucuteni-Trypillia, with foundations,
ruins and ground decals.

    blender -b --factory-startup --python tools/blender/tryp_houses.py -- --out mod/art

Archaeology (docs/research/cucuteni-trypillia.md, sections 3.2 and 9.1; docs/civs/cucuteni-trypillia.md,
section 14): the standard mega-site house, 12.7 x 4.8 m, a timber frame on sleeper beams under a thick
clay platform, its walls of clay over split timber plastered white and painted red with lines and
triangles at beams, doors and windows; a door with a clay threshold at one end, a round window in the
wall opposite; an oven inside (smoke from the roof). Wooden cattle-horn finials crown some façades (the
house models): one House in two carries them. The Two-storey House follows the Talianky reconstruction:
a timber-framed cabin of oak under a clay floor, a daub upper storey (storeys are disputed, section 3.2).
At the end of its life a house was burnt with much added fuel; about one burning in eleven left a low
mound of fired daub that stayed a landmark, where rites went on with animal bones (section 9.1).

Sizes: the footprint is the template's 8 x 19 m; walls 16.6 x 6.8 m (the house at about x1.4), 5 m high
on the platform under a ridge at 8.8 m (the experimental one-storey house had walls of 1.8 m and a roof
of 2 m: x2), the Two-storey House's ridge 11.6 m.
"""

import math
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from neolithic_art import lbk_ground as ground
from neolithic_art import tryp_atlas
from neolithic_art import tryp_parts as tp
from neolithic_art.camps import Place, _blob
from neolithic_art.geometry import MeshBuilder
from neolithic_art.lbk_parts import dome, log, woodstack
from neolithic_art.structures import Actor, Ground, Structure, main


DY = -0.5  # the house sits back in its 19 m footprint, the threshold before it

HOUSE = tp.TrypHouse(length=16.6, wall_x=3.4, threshold=1.0, platform_out=0.5, plate_top=5.6, pitch=36.0, seed=501)
TWO = tp.TrypHouse(
    length=16.6,
    wall_x=3.4,
    threshold=1.0,
    platform_out=0.5,
    plate_top=8.4,
    pitch=36.0,
    storeys=2,
    floor_z=3.9,
    floor_thick=0.55,
    door_height=3.6,
    horns=True,
    seed=502,
)


def placed(build, dx: float = 0.0, dy: float = 0.0):
    def wrapped(b: MeshBuilder, *args):
        sub = MeshBuilder()
        result = build(sub, *args)
        sub.translate((dx, dy, 0.0))
        b.extend(sub)
        return result

    return wrapped


def door_life(b: MeshBuilder, atlas, house: tp.TrypHouse, seed: int) -> None:
    """Jars by the door, a woodstack along a wall."""
    front = house.half + house.platform_out + house.threshold + DY
    tp.painted_jar(b, atlas, 2.3, front - 0.9, scale=1.0, z=house.platform, seed=seed)
    tp.painted_jar(b, atlas, 2.9, front - 1.9, scale=0.8, z=house.platform, seed=seed + 1)
    woodstack(b, atlas, Place(-house.wall_x - 1.0, DY - 2.0, 0.0), length=3.6, rows=3, radius=0.26, seed=seed + 2)


def build_house(atlas):
    b = MeshBuilder()
    roof = placed(tp.trypillia_house, 0.0, DY)(b, atlas, HOUSE)
    door_life(b, atlas, HOUSE, 510)
    b.prop_point("horns", (0.0, roof.half_length - 0.1 + DY, roof.ridge_z - 0.2))
    return b


def build_horns(atlas):
    b = MeshBuilder()
    tp.horn_finial(b, atlas, 0.0, 0.0, 0.0, 2.2, 1, seed=520)
    return b


def build_two(atlas):
    b = MeshBuilder()
    placed(tp.trypillia_house, 0.0, DY)(b, atlas, TWO)
    door_life(b, atlas, TWO, 530)
    # A ladder up to the upper storey's door-hatch on the long wall (the access is unknown: a hypothesis).
    x = TWO.wall_x + 0.9
    for side in (-0.55, 0.55):
        log(
            b,
            atlas,
            (x + 0.6, DY + 3.0 + side, 0.0),
            (TWO.wall_x + 0.15, DY + 3.0 + side, TWO.floor_z + 2.0),
            0.09,
            seed=531,
        )
    for k in range(7):
        t = (k + 1) / 8
        xx = x + 0.6 + (TWO.wall_x + 0.15 - x - 0.6) * t
        log(
            b,
            atlas,
            (xx, DY + 2.3, TWO.floor_z * 1.4 * t),
            (xx, DY + 3.7, TWO.floor_z * 1.4 * t),
            0.06,
            caps=False,
            seed=540 + k,
        )
    return b


def build_foundation(atlas):
    b = MeshBuilder()
    placed(tp.house_site, 0.0, DY)(b, atlas, HOUSE, 550)
    woodstack(b, atlas, Place(HOUSE.wall_x + 1.3, DY + 3.0, 0.0), length=4.0, rows=3, radius=0.3, seed=551)
    dome(
        b,
        atlas,
        "earth",
        -HOUSE.wall_x - 1.2,
        DY + 5.0,
        1.1,
        1.6,
        0.9,
        seed=552,
        uv=atlas.uv("platform", 0, 0.05, 1, 0.45),
    )
    return b


def build_ruin(house: tp.TrypHouse, seed: int, height: float):
    def build(atlas):
        b = MeshBuilder()
        placed(tp.burnt_house, 0.0, DY)(b, atlas, house, seed, height)
        return b

    return build


def build_mound(atlas):
    """The burnt house mound: an old heap of fired daub, grassed at its foot, with what the later rites left
    on it: cattle skulls, bowls, a hearth (section 9.1)."""
    b = MeshBuilder()
    placed(tp.burnt_house, 0.0, DY)(b, atlas, HOUSE, 560, 2.4, False)
    rng = np.random.RandomState(561)
    for k, (x, y) in enumerate([(-1.2, -4.0), (1.0, 2.5), (-0.6, 6.0)]):
        z = 2.4 * (1 - (abs(y) / 9.5) ** 2.2) * 0.8
        _blob(b, (x, y + DY, z), 0.75, 0.55, tp_uv(atlas, "bone"), 562 + k, squash=1.3, sides=7, stacks=3)  # skull
        for side in (-1, 1):
            b.tube(
                [
                    (x + side * 0.5, y + DY, z + 0.35),
                    (x + side * 1.4, y + DY + 0.3, z + 0.9),
                    (x + side * 1.5, y + DY + 0.6, z + 1.6),
                ],
                [0.2, 0.13, 0.03],
                6,
                tp_uv(atlas, "bone"),
            )
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi)
        tp.painted_jar(b, atlas, 1.6 * math.cos(a), DY + 1.8 * math.sin(a) - 1.0, scale=0.6, z=1.9, seed=570 + k)
    b.prop_point("smoke", (0.0, DY - 1.0, 2.6))
    b.prop_point("embers", (0.9, DY + 1.5, 2.2))
    return b


def tp_uv(atlas, region):
    return atlas.uv(region, 0.1, 0.1, 0.9, 0.9)


# ------------------------------------------------------------------ decals


def paint_house_ground(seed: int, burnt: bool = False):
    def paint(h, w):
        c = tp.canvas(h, w, 11.0, 22.0, seed=seed, half_x=5.0, half_y=10.4, sharp=3.0)
        tp.daub_spill(c, [(-3.6, 4.0 + DY, 1.4), (4.2, -3.0 + DY, 1.2)])
        ground.ash(c, [(-4.6, DY - 2.0, 0.6)])
        if burnt:
            tp.red_wash(c, [(0.0, DY, 5.5), (2.0, DY + 4.0, 3.0)], 0.55)
            ground.ash(c, [(0.0, DY - 3.0, 2.5), (-1.5, DY + 4.0, 2.0)])
        return c.done()

    return paint


GROUNDS = {
    "tryp_house_ground": Ground("tryp_house_ground", 11.0, 22.0, paint_house_ground(580)),
    "tryp_burnt_mound_ground": Ground("tryp_burnt_mound_ground", 11.0, 22.0, paint_house_ground(581, burnt=True)),
}

SMOKE = [("particle/smoke_light.xml", "smoke")]
HORNS = "structures/neolithic/tryp/house_horns.xml"

ACTORS = [
    Actor(
        "tryp/house",
        "tryp_house",
        ground=GROUNDS["tryp_house_ground"],
        props=SMOKE,
        destruction="medium",
        groups=[[("horned", 1, [(HORNS, "horns")]), ("plain", 1, [])]],
        comment="House of Cucuteni-Trypillia: a painted daub house on its clay platform; one in two has horn finials.",
    ),
    Actor(
        "tryp/house_horns",
        "tryp_house_horns",
        kind="plain",
        comment="Cattle-horn finials of a House's front gable (a prop of the House).",
    ),
    Actor(
        "tryp/house_two_storey",
        "tryp_house_two_storey",
        ground=GROUNDS["tryp_house_ground"],
        props=SMOKE,
        destruction="medium",
        comment="Two-storey House: a timber cabin under a clay floor and a painted daub upper storey (Talianky).",
    ),
    Actor(
        "tryp/fndn_house",
        "fndn_tryp_house",
        kind="foundation",
        ground=GROUNDS["tryp_house_ground"],
        comment="Foundation of a House: the bed of split logs for the clay platform, the first posts.",
    ),
    Actor("tryp/house_rubble", "tryp_house_rubble", kind="rubble", comment="Burnt ruin of a House."),
    Actor(
        "tryp/house_two_storey_rubble",
        "tryp_house_two_storey_rubble",
        kind="rubble",
        comment="Burnt ruin of a Two-storey House.",
    ),
    Actor(
        "tryp/burnt_mound",
        "tryp_burnt_mound",
        ground=GROUNDS["tryp_burnt_mound_ground"],
        props=[("particle/smoke_light.xml", "smoke"), ("particle/smoke_jav.xml", "embers")],
        garrison=False,
        destruction="medium",
        comment="Burnt House Mound: fired daub heaped over the platform, cattle skulls and bowls of later rites.",
    ),
]

MESHES = {
    "tryp_house": build_house,
    "tryp_house_horns": build_horns,
    "tryp_house_two_storey": build_two,
    "fndn_tryp_house": build_foundation,
    "tryp_house_rubble": build_ruin(HOUSE, 590, 1.7),
    "tryp_house_two_storey_rubble": build_ruin(TWO, 591, 2.3),
    "tryp_burnt_mound": build_mound,
}

STRUCTURE = Structure("tryp_houses", MESHES, ACTORS, list(GROUNDS.values()), ambient_occlusion=True, atlas=tryp_atlas)

if __name__ == "__main__":
    main(STRUCTURE)
