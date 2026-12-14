"""Scenes of the art preview: units at work, in a fight, healing, on the move (`preview.py --scene work_woman`).

A static `actor|...` entity only ever shows its idle animation. To see every
animation of a unit (walk, gather, carry, build, fight, heal), a scene puts
*real units* of the mod on the map, each next to what it works on (a tree, a
bush, a rock, a flint outcrop, a field, a foundation, an animal, a wounded
ally) or, for fights, a harmless dummy of the second player. The template of
each unit is a thin child of the real one (huge health, fast gathering, so
that it soon carries what it gathered). The director (gui/session/.../director.js)
gives the orders when a shot starts and the screenshot is taken a few seconds
later.

A scene is `(items, shots, templates, players)`: map entities, camera shots
with orders, the generated templates (name → XML) and the number of players.
"""

import math
from dataclasses import dataclass


CENTRE = 256.0
SPACING = 40.0  # metres between stations: a station is out of the others' view

DUMMY = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="units/lbk/infantry_adze_b">
  <Attack disable=""/>
  <Health><Max>1000000</Max></Health>
</Entity>
"""

WOUNDED = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="units/lbk/infantry_adze_b">
  <Attack disable=""/>
  <Health><Max>1000000</Max><Initial>0.2</Initial></Health>
</Entity>
"""


def template_xml(parent: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <Health><Max>1000000</Max></Health>
  <ResourceGatherer><BaseSpeed>4</BaseSpeed></ResourceGatherer>
</Entity>
"""


@dataclass
class Station:
    """One unit, what it works on, and how to look at it."""

    template: str  # the unit's template (units/lbk/...)
    order: str  # gather | attack | repair | heal | walk
    target: str | None = None  # template of the thing it works on, or None
    offset: tuple[float, float] = (3.0, 0.0)  # the target's offset from the unit (x, z), metres
    name: str = ""  # shot name prefix
    settle: int = 6000
    zoom: float = 12.0
    pitch: float = 20.0
    yaw: float = 0.0
    late: int | None = None  # a second shot this many ms later (carrying what was gathered)
    walk_to: tuple[float, float] | None = None
    foe: bool = False  # a dummy of player 2 as the target
    wounded: bool = False  # a wounded ally of player 1 as the target


def build(
    stations: list[Station],
    limit: int | None = None,
    first_x: float = 60.0,
    z: float = CENTRE,
    spacing: float = SPACING,
):
    stations = stations[:limit]
    items, shots, templates = [], [], {}
    players = 1
    # Textures are converted by the engine in the background when first seen: look at every station
    # from far away first (shot names starting with "_" are not photographed), or the first shots
    # show the engine's placeholder texture, tinted with the player's colour.
    span = (len(stations) - 1) * spacing
    shots.append(
        {
            "name": "_warmup",
            "x": first_x + span / 2,
            "z": z,
            "height": 0,
            "yaw": 0,
            "pitch": 40,
            "zoom": span + 100,
            "settle": 9000,
        }
    )
    for i, st in enumerate(stations):
        stem = st.template.split("/")[-1]
        template = f"art_preview/{stem}"
        templates[template] = template_xml(st.template)
        x = first_x + i * spacing
        unit_tag = f"u{i}"
        # Facing the camera (which looks along +Z): rotation pi.
        items.append({"template": template, "x": x, "z": z, "angle": math.pi, "player": 1, "tag": unit_tag})
        target_tag = None
        if st.foe or st.wounded:
            if st.foe:
                players = 2
            name = "art_preview/dummy" if st.foe else "art_preview/wounded"
            templates[name] = DUMMY if st.foe else WOUNDED
            target_tag = f"t{i}"
            items.append(
                {
                    "template": name,
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                    "angle": 0.0,
                    "player": 2 if st.foe else 1,
                    "tag": target_tag,
                }
            )
        elif st.target:
            target_tag = f"t{i}"
            items.append(
                {
                    "template": st.target,
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                    "angle": 0.0,
                    "player": 1 if "structures" in st.target or "foundation" in st.target else 0,
                    "tag": target_tag,
                }
            )
        order: dict = {"unit": unit_tag, "type": st.order}
        if target_tag:
            order["target"] = target_tag
        if st.order == "walk":
            wx, wz = st.walk_to or (x + 12.0, z)
            order.update({"x": wx, "z": wz})
        mid = ((x + (x + st.offset[0] if target_tag else x)) / 2, z + (st.offset[1] / 2 if target_tag else 0))
        # The engine keeps the camera's pivot on the ground, so a person (1.7 m) would stand with the feet at
        # the centre of the picture: push the pivot away along the view direction to bring the torso there.
        shift = 0.12 * st.zoom
        yaw = math.radians(st.yaw)
        base = {
            "x": mid[0] + shift * math.sin(yaw),
            "z": mid[1] + shift * math.cos(yaw),
            "height": 0.0,
            "yaw": st.yaw,
            "pitch": st.pitch,
            "zoom": st.zoom,
        }
        shots.append({**base, "name": f"{st.name or st.order}_{stem}", "orders": [order], "settle": st.settle})
        if st.late:
            shots.append({**base, "name": f"{st.name or st.order}_{stem}_late", "settle": st.late})
    return items, shots, templates, players


U = "units/lbk/"
TREE, BUSH, ROCK, FLINT = (
    "gaia/tree/oak",
    "gaia/fruit/berry_01",
    "gaia/rock/temperate_small",
    "gaia/ore/temperate_small",
)
FIELD, FOUNDATION, PREY = "structures/lbk/field", "foundation|structures/lbk/storage_pits", "gaia/fauna_sheep"


def work(worker: str) -> list[Station]:
    """Every kind of work of one gatherer, one station each: gather, then carry back (the late shot)."""
    return [
        Station(worker, "gather", TREE, name="tree", late=8000, settle=5000),
        Station(worker, "gather", BUSH, (2.5, 0.0), name="fruit", late=8000, settle=5000),
        Station(worker, "gather", ROCK, (3.0, 0.0), name="stone", late=8000, settle=5000, pitch=30),
        Station(worker, "gather", FLINT, (3.0, 0.0), name="flint", late=8000, settle=5000, pitch=30),
        Station(worker, "gather", FIELD, (0.0, 14.0), name="grain", late=8000, settle=6000, zoom=14, pitch=30, yaw=90),
        Station(worker, "gather", PREY, (3.0, 0.0), name="meat", late=10000, settle=7000),
        Station(worker, "repair", FOUNDATION, (5.0, 0.0), name="build", settle=5000, zoom=16),
    ]


def fight(soldier: str, ranged: bool) -> Station:
    if ranged:
        return Station(soldier, "attack", offset=(0.0, 14.0), foe=True, name="fight", settle=4000, zoom=16, yaw=90)
    return Station(soldier, "attack", offset=(1.4, 0.0), foe=True, name="fight", settle=4000, zoom=9)


def walk(unit: str, x: float) -> Station:
    return Station(unit, "walk", name="walk", settle=2500, zoom=9, yaw=90, walk_to=(x, CENTRE - 14.0))


SCENES = {
    "work_woman": lambda n=None: build(work(U + "support_female_citizen"), n),
    "work_adze": lambda n=None: build(work(U + "infantry_adze_b"), n),
    "work_bow": lambda n=None: build(work(U + "infantry_bow_b"), n),
    "fight": lambda n=None: build(
        [
            fight(U + "infantry_adze_b", False),
            fight(U + "infantry_adze_e", False),
            fight(U + "infantry_bow_b", True),
            fight(U + "champion_infantry_adze", False),
            fight(U + "champion_infantry_mace", False),
            fight(U + "champion_infantry_bow", True),
            fight(U + "hero_carpenter", False),
            fight(U + "hero_armring", False),
            fight(U + "hero_raid_leader", True),
            fight(U + "herd_dog", False),
            fight(U + "support_female_citizen", False),
        ],
        n,
    ),
    "heal": lambda n=None: build(
        [Station(U + "support_healer", "heal", offset=(2.0, 0.0), wounded=True, name="heal", settle=4000, zoom=9)], n
    ),
    "walk": lambda n=None: build(
        [
            walk(U + "support_female_citizen", 70.0),
            walk(U + "infantry_bow_b", 110.0),
            walk(U + "support_trader", 150.0),
            walk(U + "support_healer", 190.0),
            walk(U + "herd_dog", 230.0),
        ],
        n,
    ),
}
