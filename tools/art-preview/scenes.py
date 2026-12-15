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

# --------------------------------------------------------------------------- line-ups at game zoom

# The people of each civilisation by class, as the player meets them (the base rank, a stand-in phenotype
# drawn at random by the engine): the rows of `variety_<civ>` and the blocks of `classes`.
CLASSES = {
    "lbk": [
        "support_female_citizen",
        "infantry_adze_b",
        "infantry_bow_b",
        "infantry_club_b",
        "support_flint_miner",
        "support_healer",
        "support_trader",
        "champion_infantry_adze",
        "champion_infantry_mace",
        "champion_infantry_bow",
        "hero_carpenter",
        "hero_armring",
        "hero_raid_leader",
    ],
    "tryp": [
        "support_worker",
        "infantry_axe_hammer_b",
        "infantry_bow_b",
        "infantry_dart_b",
        "infantry_spear_b",
        "support_flint_miner",
        "support_healer",
        "champion_copper_axe",
        "champion_stone_mace",
        "hero_speaker",
        "hero_axe_bearer",
        "hero_keeper",
    ],
    "yamn": [
        "support_herder",
        "infantry_axe_hammer_b",
        "infantry_bow_b",
        "infantry_dart_b",
        "infantry_staff_b",
        "support_healer",
        "champion_mace",
        "champion_copper_axe",
        "champion_dagger",
        "hero_kutuluk",
        "hero_utyevka",
        "hero_pershin",
        "hero_peschany",
    ],
    "card": [
        "support_female_citizen",
        "infantry_bow_b",
        "infantry_spear_b",
        "infantry_javelin_b",
        "infantry_axe_b",
        "support_healer",
        "support_trader",
        "champion_bow",
        "champion_spear",
        "hero_voyage_leader",
        "hero_elder_sarsa",
        "hero_draga_archer",
        "goat",
        "sheep",
    ],
}
# Citizen soldiers with three ranks.
RANKED = {
    "lbk": ["infantry_adze", "infantry_bow", "infantry_club"],
    "tryp": ["infantry_axe_hammer", "infantry_bow", "infantry_dart", "infantry_spear"],
    "yamn": ["infantry_axe_hammer", "infantry_bow", "infantry_dart", "infantry_staff"],
    "card": ["infantry_axe", "infantry_bow", "infantry_javelin", "infantry_spear"],
}
TERRAIN = {
    "lbk": "temperate_grass_04",
    "tryp": "temperate_grass_04",
    "yamn": "steppe_grass_02",
    "card": "temperate_grass_04",
}
# 0 A.D. units for scale, in each block.
VANILLA = ["units/brit/support_female_citizen", "units/brit/infantry_spearman_b", "units/gaul/infantry_slinger_b"]
STILL = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <UnitAI><DefaultStance>passive</DefaultStance></UnitAI>
</Entity>
"""
GAME_PITCH = 35.0  # the game's camera


def game_shot(name: str, x: float, z: float, zoom: float, settle: int = 2500, yaw: float = 0.0) -> dict:
    """A shot as the game's camera sees the ground point (x, z) from `zoom` metres (50 closest, 120 default)."""
    return {
        "name": name,
        "x": x,
        "z": z,
        "height": 0.0,
        "yaw": yaw,
        "pitch": GAME_PITCH,
        "zoom": zoom,
        "settle": settle,
    }


def lineup(
    rows: list[tuple[str, list[str]]], spacing: float = 2.4, gap: float = 9.0, close: float = 42.0, seed: int = 1
):
    """Rows of people standing still, one row per (name, templates), each facing the camera within a quarter
    turn either way (the engine picks each one's looks at random, so a row shows a unit's variety), and a
    shot of every row at a close game zoom, then the whole at the default zoom."""
    import random

    rng = random.Random(seed)
    items, shots, templates = [], [], {}
    z0 = CENTRE - (len(rows) - 1) * gap / 2
    for r, (name, row) in enumerate(rows):
        z = z0 + r * gap
        for i, template in enumerate(row):
            still = template
            if not template.startswith("actor|"):
                still = f"art_preview/still_{template.replace('/', '_')}"
                templates[still] = STILL.format(parent=template)
            x = CENTRE + (i - (len(row) - 1) / 2) * spacing
            angle = math.pi + rng.uniform(-0.8, 0.8) + (math.pi if rng.random() < 0.2 else 0.0)
            items.append({"template": still, "x": x, "z": z, "angle": angle, "player": 1})
        shots.append(game_shot(name, CENTRE, z + 1.0, close))
    shots.insert(0, {**game_shot("_warmup", CENTRE, CENTRE, 160.0), "settle": 9000})
    shots.insert(1, game_shot("_warmup2", CENTRE, z0, close))
    for k in range(0, len(rows), 4):
        shots.append(game_shot(f"default_{k // 4}", CENTRE, z0 + (k + 1.5) * gap + 6.0, 120.0))
    return items, shots, templates, 1


def variety(civ: str, count: int = 12):
    """A row of `count` of every class of a civilisation, then each ranked soldier in its three ranks."""
    rows = [(f"{civ}_{t}", [f"units/{civ}/{t}"] * count) for t in CLASSES[civ]]
    rows += [
        (f"{civ}_{t}_ranks", [f"units/{civ}/{t}_{rank}" for rank in "bae" for _ in range(count // 3)])
        for t in RANKED[civ]
    ]
    items, shots, templates, players = lineup(rows)
    return items, shots, templates, players, {"terrain": TERRAIN[civ]}


def classes():
    """Every class of each civilisation side by side (two of each, the ranks of the soldiers), 0 A.D.'s units
    beside them, on temperate grass (the line-ups of `variety_yamn` stand on the steppe)."""
    rows = []
    for civ in ("lbk", "tryp", "yamn"):
        row = [v for v in VANILLA[:2]]
        for t in CLASSES[civ]:
            row += [f"units/{civ}/{t}"] * 2
        rows.append((f"classes_{civ}", row))
        ranks = [VANILLA[2]]
        for t in RANKED[civ]:
            ranks += [f"units/{civ}/{t}_{rank}" for rank in "bae"]
        rows.append((f"ranks_{civ}", ranks))
    items, shots, templates, players = lineup(rows, spacing=2.6, gap=10.0, close=60.0)
    for k, (name, _row) in enumerate(rows):  # each row's left and right halves, closer
        z = CENTRE - (len(rows) - 1) * 10.0 / 2 + k * 10.0 + 1.0
        shots += [game_shot(f"{name}_left", CENTRE - 22.0, z, 45.0), game_shot(f"{name}_right", CENTRE + 22.0, z, 45.0)]
    return items, shots, templates, players, {"terrain": "temperate_grass_04"}


TOUGH = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="{parent}">
  <Health><Max>1000000</Max></Health>
</Entity>
"""


def battle(first: str, second: str, terrain: str):
    """Two armies of every soldier class (ranks mixed, champions and a hero behind) of two civilisations
    closing in: the fight as the player sees it, then a closer look at its middle."""
    rng_ranks = "bbbaae"
    items, templates = [], {}
    for player, civ in ((1, first), (2, second)):
        army = [f"units/{civ}/{t}_{rng_ranks[k % 6]}" for t in RANKED[civ] for k in range(6)]
        army += [f"units/{civ}/{t}" for t in CLASSES[civ] if t.startswith("champion")] * 2
        army.append(next(f"units/{civ}/{t}" for t in CLASSES[civ] if t.startswith("hero")))
        side = -1 if player == 1 else 1
        for i, template in enumerate(army):
            tough = f"art_preview/tough_{template.replace('/', '_')}"
            templates[tough] = TOUGH.format(parent=template)
            x = CENTRE + ((i % 10) - 4.5) * 2.6
            z = CENTRE + side * (9.0 + (i // 10) * 3.0)
            items.append(
                {"template": tough, "x": x, "z": z, "angle": 0.0 if player == 1 else math.pi, "player": player}
            )
    shots = [
        {**game_shot("_warmup", CENTRE, CENTRE, 160.0), "settle": 9000},
        game_shot("battle_default", CENTRE, CENTRE, 120.0, settle=9000),
        game_shot("battle_close", CENTRE, CENTRE, 60.0, settle=3000),
        game_shot("battle_side", CENTRE, CENTRE, 55.0, settle=3000, yaw=90.0),
    ]
    return items, shots, templates, 2, {"terrain": terrain}


UPGRADE_XML = """<?xml version="1.0" encoding="utf-8"?>
<Entity parent="structures/lbk/longhouse_stage{stage}">
  <Upgrade>
    <{choice}>
      <Time>{time}</Time>
      <Requirements disable=""/>
    </{choice}>
  </Upgrade>
</Entity>
"""
UPGRADE_TIME = 60  # seconds: each of the three steps of the building site lasts 20 s


def longhouse_upgrade(terrain: str):
    """Two Longhouses upgrading at once (stage 1 adds the byre, stage 2 the loft), with the phase requirement
    lifted and the time set to UPGRADE_TIME: before, at each step of the building site, and after, at the game's
    zoom and closer. A centre of the same player stands by, or the houses would decay to Gaia (which cancels an
    upgrade)."""
    houses = [("byre", 1, "Byre", CENTRE - 16.0), ("loft", 2, "Loft", CENTRE + 16.0)]
    items, templates = [], {}
    for tag, stage, choice, z in houses:
        name = f"art_preview/upgrade_stage{stage}"
        templates[name] = UPGRADE_XML.format(stage=stage, choice=choice, time=UPGRADE_TIME)
        items.append({"template": name, "x": CENTRE, "z": z, "angle": math.pi / 2, "player": 1, "tag": tag})
    items.append(
        {"template": "structures/lbk/civil_centre", "x": CENTRE - 80.0, "z": CENTRE, "angle": 0.0, "player": 1}
    )
    items += [
        {
            "template": "units/lbk/support_female_citizen",
            "x": CENTRE + 22.0 + 2.0 * k,
            "z": CENTRE,
            "angle": 3.0,
            "player": 1,
        }
        for k in range(3)
    ]
    orders = [
        {"unit": tag, "type": "upgrade", "template": f"structures/lbk/longhouse_stage{stage + 1}"}
        for tag, stage, _choice, _z in houses
    ]

    def round_of(label: str, progress: float, first: dict | None = None) -> list[dict]:
        """A wide shot once the upgrades have reached `progress` (the director waits for it), then each house."""
        wide = game_shot(f"{label}_wide", CENTRE, CENTRE, 95.0, settle=1500, yaw=25.0)
        wide = {**wide, "until": {"tag": "loft", "progress": progress}, **(first or {})}
        return [
            wide,
            game_shot(f"{label}_byre", CENTRE - 11.0, CENTRE - 16.0, 50.0, settle=500, yaw=-35.0),
            game_shot(f"{label}_loft", CENTRE + 11.0, CENTRE + 16.0, 50.0, settle=500, yaw=35.0),
        ]

    # Each round of three shots takes about 5.5 s (holds of 1.5 s), a tenth of the upgrade: rounds starting at
    # 5 %, 40 % and 72 % stay inside the three steps (0-33 %, 33-67 %, 67-100 %); the last waits for the end.
    shots = [
        {**game_shot("_warmup", CENTRE, CENTRE, 160.0), "settle": 9000},
        game_shot("_warmup2", CENTRE, CENTRE, 95.0),
        *round_of("before", 0.0),
        *round_of("step1", 0.05, {"orders": orders}),
        *round_of("step2", 0.4),
        *round_of("step3", 0.72),
        *round_of("after", 1.01),
    ]
    return items, shots, templates, 1, {"terrain": terrain}


def fields(terrain: str, columns: int = 4, rows: int = 3):
    """A block of Linear Pottery fields side by side (each draws its look from its actor seed, its entity id),
    0 A.D.'s field and a few people for scale: at the game's default zoom, then each row closer."""
    gap = 31.0
    items = []
    for r in range(rows):
        for c in range(columns):
            x = CENTRE + (c - (columns - 1) / 2) * gap
            z = CENTRE + (r - (rows - 1) / 2) * gap
            items.append({"template": "structures/lbk/field", "x": x, "z": z, "angle": 0.0, "player": 1})
    edge = CENTRE + (columns / 2) * gap + 4.0
    items.append({"template": "structures/brit/field", "x": edge + 14.0, "z": CENTRE, "angle": 0.0, "player": 1})
    items += [
        {
            "template": "units/lbk/support_female_citizen",
            "x": edge - 2.0,
            "z": CENTRE - 4.0 + 2.5 * k,
            "angle": 1.5,
            "player": 1,
        }
        for k in range(3)
    ]
    shots = [
        {**game_shot("_warmup", CENTRE, CENTRE, 160.0), "settle": 9000},
        game_shot("_warmup2", CENTRE, CENTRE, 120.0),
        game_shot("default", CENTRE, CENTRE, 120.0),
        game_shot("far", CENTRE, CENTRE, 200.0),
    ]
    for r in range(rows):
        z = CENTRE + (r - (rows - 1) / 2) * gap
        shots.append(game_shot(f"row{r}_left", CENTRE - gap, z, 60.0))
        shots.append(game_shot(f"row{r}_right", CENTRE + gap, z, 60.0))
    return items, shots, {}, 1, {"terrain": terrain, "hideTerritory": True}


def footprint(template: str) -> tuple[float, float]:
    """(width, depth) in metres of a structure's footprint, its template merged with its parents."""
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import check_assets

    entity = check_assets.template(check_assets.Files(), template)
    square = entity.find("Footprint/Square")
    if square is not None:
        return float(square.get("width")), float(square.get("depth"))
    radius = float(entity.find("Footprint/Circle").get("radius"))
    return 2 * radius, 2 * radius


def village(civ: str, terrain: str):
    """Every building of a civilisation laid out in rows, the largest first (wall sets aside; the river
    landing on dry land), and its people in front: two of each class, the soldiers in their three ranks,
    beside three of 0 A.D.'s women and, for the other civilisations, a Linear Pottery Longhouse (scale and
    palette). Shots at the default game zoom over the whole, then a closer one along each row of buildings."""
    from pathlib import Path

    folder = Path(__file__).resolve().parent.parent.parent / "mod/simulation/templates/structures" / civ
    names = [f"structures/{civ}/{p.stem}" for p in sorted(folder.glob("*.xml")) if not p.stem.startswith("wallset")]
    sizes = sorted(((footprint(n), n) for n in names), key=lambda s: -s[0][0] * s[0][1])
    items, shots, templates = [], [], {}
    rows, row, width = [], [], 0.0
    for (w, d), name in sizes:
        if row and width + w > 190.0:
            rows.append(row)
            row, width = [], 0.0
        row.append((w, d, name))
        width += w + 8.0
    rows.append(row)
    z = CENTRE - 60.0
    row_z = []
    for row in rows:
        depth = max(d for _w, d, _n in row)
        total = sum(w + 8.0 for w, _d, _n in row) - 8.0
        x = CENTRE - total / 2
        for w, _d, name in row:
            items.append({"template": name, "x": x + w / 2, "z": z + depth / 2, "angle": math.pi, "player": 1})
            x += w + 8.0
        row_z.append(z + depth / 2)
        z += depth + 10.0
    people = [f"units/{civ}/{t}" for t in CLASSES[civ] for _ in range(2)]
    people += [f"units/{civ}/{t}_{rank}" for t in RANKED[civ] for rank in "bae"]
    people += [VANILLA[0]] * 3
    for i, template in enumerate(people):
        still = f"art_preview/still_{template.replace('/', '_')}"
        templates[still] = STILL.format(parent=template)
        x = CENTRE + ((i % 25) - 12) * 2.6
        items.append({"template": still, "x": x, "z": z + 6.0 + (i // 25) * 3.0, "angle": math.pi, "player": 1})
    if civ != "lbk":
        items.append(
            {
                "template": "structures/lbk/longhouse_stage1",
                "x": CENTRE + 50.0,
                "z": z + 12.0,
                "angle": math.pi,
                "player": 1,
            }
        )
    shots.append({**game_shot("_warmup", CENTRE, CENTRE, 200.0), "settle": 12000})
    shots.append(game_shot("village", CENTRE, (CENTRE - 60.0 + z) / 2, 150.0, settle=4000))
    for k, rz in enumerate(row_z):
        shots.append(game_shot(f"row{k}_left", CENTRE - 50.0, rz - 4.0, 75.0))
        shots.append(game_shot(f"row{k}_right", CENTRE + 50.0, rz - 4.0, 75.0))
    shots.append(game_shot("people", CENTRE, z + 6.0, 50.0))
    if civ != "lbk":
        shots.append(game_shot("beside_lbk", CENTRE + 36.0, z + 8.0, 75.0))
    return items, shots, templates, 1, {"terrain": terrain}


SCENES = {
    "longhouse_upgrade": lambda _n=None: longhouse_upgrade("temperate_grass_04"),
    "longhouse_upgrade_steppe": lambda _n=None: longhouse_upgrade("steppe_grass_02"),
    "fields": lambda _n=None: fields("temperate_grass_04"),
    "fields_steppe": lambda _n=None: fields("steppe_grass_02"),
    "variety_lbk": lambda _n=None: variety("lbk"),
    "variety_tryp": lambda _n=None: variety("tryp"),
    "variety_yamn": lambda _n=None: variety("yamn"),
    "variety_card": lambda _n=None: variety("card"),
    "classes": lambda _n=None: classes(),
    **{
        f"village_{civ}_{ground}": (lambda _n=None, c=civ, g=terrain: village(c, g))
        for civ in ("lbk", "tryp", "yamn", "card")
        for ground, terrain in (
            ("temperate", "temperate_grass_04"),
            ("steppe", "steppe_grass_02"),
            ("mediterranean", "medit_grass_field_dry"),
        )
    },
    "battle_lbk_yamn": lambda _n=None: battle("lbk", "yamn", "temperate_grass_04"),
    "battle_tryp_yamn": lambda _n=None: battle("tryp", "yamn", "steppe_grass_02"),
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
