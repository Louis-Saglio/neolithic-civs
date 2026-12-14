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
CHEST = 2.4  # metres above the ground the camera aims at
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


# A sheep that neither flees nor roams and dies at the first blow: the hunter soon butchers it.
PREY_XML = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="gaia/fauna_sheep">
  <UnitAI><DefaultStance>passive-defensive</DefaultStance></UnitAI>
  <UnitMotion><WalkSpeed op="mul">0.01</WalkSpeed></UnitMotion>
  <Health><Max>2</Max></Health>
</Entity>
"""


SITE_XML = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <BuildRestrictions><Territory>own neutral</Territory></BuildRestrictions>
</Entity>
"""


def template_xml(parent: str, gatherer: bool, passive: bool = False) -> str:
    # A small load (10, at the game's own rates of 0.35 to 1.1 a second): the first shot shows the work and
    # the late one, 20 to 30 s in, the full load carried.
    small_load = (
        "  <ResourceGatherer><Capacities><food>10</food><wood>10</wood><stone>10</stone><metal>10</metal>"
        "</Capacities></ResourceGatherer>\n"
        if gatherer
        else ""
    )
    # A unit left idle stays put: otherwise it walks off to attack the dummies of the other stations.
    stance = "  <UnitAI><DefaultStance>passive</DefaultStance></UnitAI>\n" if passive else ""
    return f"""<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <Health><Max>1000000</Max></Health>
{small_load}{stance}</Entity>
"""


@dataclass
class Station:
    """One unit, what it works on, and how to look at it."""

    template: str  # the unit's template (units/lbk/...)
    order: str  # gather | attack | repair | heal | walk | idle (repair of a "foundation|..." target lays it first)
    target: str | None = None  # template of the thing it works on, or None
    offset: tuple[float, float] = (3.0, 0.0)  # the target's offset from the unit (x, z), metres
    name: str = ""  # shot name prefix
    settle: int = 6000
    zoom: float = 7.5  # distance from the camera to the subject
    pitch: float = 25.0
    yaw: float = 20.0  # from the unit's side: the unit stands left of its target
    late: int | None = None  # a second shot this many ms later (carrying what was gathered)
    walk_to: tuple[float, float] | None = None
    foe: bool = False  # a dummy of player 2 as the target, or the `target` owned by player 2
    wounded: bool = False  # a wounded ally of player 1 as the target
    look: tuple[float, float] | None = None  # where to look, from the unit (default: halfway to the target)


def build(
    stations: list[Station],
    limit: int | None = None,
    first_x: float = 60.0,
    z: float = CENTRE,
    spacing: float = SPACING,
):
    stations = stations[:limit]
    last = first_x + (len(stations) - 1) * spacing
    if last > 2 * CENTRE - 30:
        # A unit off the 512 m map trips an assertion in UnitMotion and hangs the game.
        raise ValueError(f"{len(stations)} stations {spacing} m apart leave the map (last at x = {last} m)")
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
        # Civilisation and unit: units of several civilisations share names (units/*/infantry_bow_b).
        stem = "_".join(st.template.split("/")[-2:])
        template = f"art_preview/{stem}_{st.order}"
        templates[template] = template_xml(st.template, st.order == "gather", passive=st.order in ("idle", "gather"))
        x = first_x + i * spacing
        unit_tag = f"u{i}"
        # Facing the camera (which looks along +Z): rotation pi.
        items.append({"template": template, "x": x, "z": z, "angle": math.pi, "player": 1, "tag": unit_tag})
        target_tag = None
        if st.foe and st.target:
            players = 2
            target_tag = f"t{i}"
            items.append(
                {
                    "template": st.target,
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                    "angle": 0.0,
                    "player": 2,
                    "tag": target_tag,
                }
            )
        elif st.foe or st.wounded:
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
        elif st.target and st.target.startswith("foundation|"):
            # A foundation is laid by a `construct` command (the director's), not placed by the map: only the
            # command gives it the template it becomes (Foundation.InitialiseConstruction).
            pass
        elif st.target:
            if st.target == PREY:
                templates[PREY] = PREY_XML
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
        if st.target and st.target.startswith("foundation|"):
            # The preview map has no civil centre, hence no territory: the copy may stand on neutral ground.
            building = st.target.removeprefix("foundation|")
            site = f"art_preview/{building.split('/')[-1]}_site"
            templates[site] = SITE_XML.format(parent=building)
            order.update(
                {
                    "type": "construct",
                    "template": site,
                    "x": x + st.offset[0],
                    "z": z + st.offset[1],
                }
            )
        if target_tag:
            order["target"] = target_tag
        if st.order == "walk":
            wx, wz = st.walk_to or (x + 12.0, z)
            order.update({"x": wx, "z": wz})
        # Look at the middle between the unit and what it works on, at chest height (people are 3.85 tall in
        # the game's units). The engine keeps the camera's pivot on the ground: the pivot is put beyond the
        # subject, on the line of sight that crosses the chest, and the zoom is the camera's distance to it.
        mid = ((x + (x + st.offset[0] if target_tag else x)) / 2, z + (st.offset[1] / 2 if target_tag else 0))
        if st.look:
            mid = (x + st.look[0], z + st.look[1])
        pitch, yaw = math.radians(st.pitch), math.radians(st.yaw)
        beyond = CHEST / math.tan(pitch)
        base = {
            "x": mid[0] + beyond * math.sin(yaw),
            "z": mid[1] + beyond * math.cos(yaw),
            "height": 0.0,
            "yaw": st.yaw,
            "pitch": st.pitch,
            "zoom": st.zoom + CHEST / math.sin(pitch),
        }
        orders = [] if st.order == "idle" else [order]
        shots.append({**base, "name": f"{st.name or st.order}_{stem}", "orders": orders, "settle": st.settle})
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
FIELD, FOUNDATION, PREY = "structures/lbk/field", "foundation|structures/lbk/storage_pits", "art_preview/prey"


def work(worker: str) -> list[Station]:
    """Every kind of work of one gatherer, one station each: gather, then carry back (the late shot)."""
    return [
        Station(worker, "gather", TREE, (2.0, 2.5), name="tree", late=22000, settle=5000),
        Station(worker, "gather", BUSH, (2.0, 2.5), name="fruit", late=22000, settle=5000),
        Station(worker, "gather", ROCK, (2.5, 3.0), name="stone", late=22000, settle=5000),
        Station(worker, "gather", FLINT, (2.5, 3.0), name="flint", late=22000, settle=5000),
        Station(worker, "gather", FIELD, (0.0, 14.0), name="grain", late=22000, settle=6000, yaw=90, look=(0.0, 4.5)),
        Station(worker, "gather", PREY, (3.0, 0.0), name="meat", late=18000, settle=7000),
        Station(worker, "repair", FOUNDATION, (6.0, 0.0), name="build", settle=5000, look=(1.0, 0.0)),
    ]


def fight(soldier: str, ranged: bool) -> Station:
    if ranged:
        return Station(soldier, "attack", offset=(0.0, 14.0), foe=True, name="fight", settle=4000, yaw=90, look=(0, 0))
    return Station(soldier, "attack", offset=(2.0, 0.0), foe=True, name="fight", settle=4000, zoom=9)


def walk(unit: str, x: float) -> Station:
    return Station(unit, "walk", name="walk", settle=2500, yaw=90, walk_to=(x, CENTRE - 14.0), look=(2.0, -3.0))


def hafted(unit: str, building: bool = True, fell: bool = False) -> list[Station]:
    """A unit with a hafted tool at rest, striking a unit (twice, two moments of the swing), striking a
    building (no capture), and felling a tree: where the blade points in each animation."""
    stations = [
        Station(unit, "idle", name="idle", settle=2500, zoom=6.5, yaw=60, look=(0.0, 0.0)),
        Station(unit, "attack", offset=(2.0, 0.0), foe=True, name="fight", settle=3000, late=1100, zoom=7.5),
    ]
    if building:
        stations.append(
            Station(
                unit,
                "attack",
                HUT,
                (11.0, 0.0),
                foe=True,
                name="fight_building",
                settle=6000,
                late=900,
                zoom=8,
                yaw=35,
                look=(2.0, 0.0),
            )
        )
    if fell:
        stations.append(Station(unit, "gather", TREE, (2.0, 2.5), name="tree", settle=5000, late=900))
    return stations


HUT = "structures/lbk/storage_pits"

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
    # Bowmen of every civilisation shooting, seen from the side at close range (the bow must stay in hand).
    "archers": lambda n=None: build(
        [
            # Three moments of the draw-and-loose cycle per bowman (each station a unit of its own).
            Station(
                f"units/{civ}/{unit}",
                "attack",
                offset=(0.0, 14.0),
                foe=True,
                name=f"shoot{k}",
                settle=settle,
                zoom=7.0,
                pitch=12.0,
                yaw=60,
                look=(0, 0),
            )
            for civ, unit in (
                ("lbk", "infantry_bow_b"),
                ("lbk", "champion_infantry_bow"),
                ("lbk", "hero_raid_leader"),
                ("tryp", "infantry_bow_b"),
                ("yamn", "infantry_bow_b"),
            )
            for k, settle in enumerate((2600, 3200))
        ],
        n,
        spacing=30.0,
    ),
    # The Trypillia and Yamnaya people derived from the Linear Pottery actors: melee weapons kept in hand
    # while fighting, healers healing.
    "derived": lambda n=None: build(
        [
            fight("units/tryp/infantry_axe_hammer_b", False),
            fight("units/tryp/champion_copper_axe", False),
            fight("units/yamn/infantry_axe_hammer_b", False),
            fight("units/yamn/champion_mace", False),
            fight("units/yamn/champion_copper_axe", False),
            fight("units/yamn/support_herder", False),
            *(
                Station(t, "heal", offset=(2.5, 0.0), wounded=True, name="heal", settle=4000, zoom=9)
                for t in (
                    "units/tryp/support_healer",
                    "units/tryp/hero_keeper",
                    "units/yamn/support_healer",
                    "units/yamn/hero_peschany",
                )
            ),
        ],
        n,
    ),
    # Ox-drawn vehicles driving off (wheels turning, oxen walking), then standing (the late shot).
    "vehicles": lambda n=None: build(
        [
            Station(
                template,
                "walk",
                name="drive",
                settle=2200,
                late=7000,
                zoom=26.0,
                pitch=22.0,
                yaw=0,
                walk_to=(60.0 + 40.0 * i + 20.0, CENTRE),
                look=(10.0, 0.0),
            )
            for i, template in enumerate(
                (
                    "units/yamn/support_wagon",
                    "units/yamn/support_wagon_tilt",
                    "units/yamn/support_trader",
                    "units/tryp/support_trader",
                )
            )
        ],
        n,
    ),
    # The units added with the second army of each civilisation: fighting, mining, driving, riding.
    "new_units": lambda n=None: build(
        [
            fight(U + "infantry_club_b", False),
            fight(U + "infantry_club_e", False),
            fight(U + "pack_dog", False),
            Station(U + "support_flint_miner", "gather", FLINT, (2.5, 3.0), name="flint", late=16000, settle=5000),
            Station(U + "support_flint_miner", "gather", ROCK, (2.5, 3.0), name="stone", late=16000, settle=5000),
            Station("units/tryp/support_flint_miner", "gather", FLINT, (2.5, 3.0), name="flint", settle=5000),
            fight("units/tryp/infantry_spear_b", False),
            fight("units/tryp/champion_stone_mace", False),
            fight("units/yamn/infantry_staff_b", False),
            fight("units/yamn/champion_dagger", False),
            fight("units/yamn/pack_dog", False),
        ],
        n,
    ),
    "new_vehicles": lambda n=None: build(
        [
            Station(
                template,
                "walk",
                name="drive",
                settle=2200,
                late=7000,
                zoom=26.0,
                pitch=22.0,
                yaw=0,
                walk_to=(60.0 + 40.0 * i + 20.0, CENTRE),
                look=(10.0, 0.0),
            )
            for i, template in enumerate(
                ("units/tryp/support_sledge", "units/yamn/support_shelter_wagon", "units/yamn/cavalry_herder")
            )
        ],
        n,
    ),
    # Hafted tools (adzes, axe-hammers, the miner's pick) at rest and in every swing.
    "hafted": lambda n=None: build(
        [
            *hafted(U + "infantry_adze_b", fell=True),
            *hafted(U + "champion_infantry_adze"),
            *hafted(U + "hero_armring", building=False),
            Station(U + "support_flint_miner", "idle", name="idle", settle=2500, zoom=6.5, yaw=60, look=(0.0, 0.0)),
            Station(U + "support_flint_miner", "gather", FLINT, (2.5, 3.0), name="flint", settle=5000, late=900),
        ],
        n,
        spacing=30.0,
    ),
    "hafted_derived": lambda n=None: build(
        [
            *hafted("units/tryp/infantry_axe_hammer_b"),
            *hafted("units/yamn/infantry_axe_hammer_b", building=False),
            *hafted("units/tryp/champion_copper_axe", building=False),
        ],
        n,
        spacing=30.0,
    ),
    "heal": lambda n=None: build(
        [
            Station(U + "support_healer", "heal", offset=(2.5, 0.0), wounded=True, name="heal", settle=4000, zoom=9),
            Station(U + "support_healer", "heal", offset=(2.5, 0.0), wounded=True, name="heal2", settle=4000, zoom=9),
        ],
        n,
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
