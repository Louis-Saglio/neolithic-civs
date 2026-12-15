#!/usr/bin/env python3
"""Write the demo maps: one sandbox scenario per playable civilisation.

Each map (`mod/maps/scenarios/sandbox_<civ>.xml` and its `.pmp` terrain) holds
one of every building and one of every unit of the civilisation for player 1,
who starts with 100 000 of each resource and no victory condition, as 0 A.D.'s
own sandbox maps (keyword `demo`). The buildings stand in rows around the civic
centre, their fronts to the south; the people stand in rows in front of them,
one group per kind (support, soldiers in their three ranks, champions, heroes,
animals); the landings stand on the shore of a lake to the north with the boats
afloat before them. A forest lies to the west, stone and flint to the east, game
and fruit around, fish in the lake, in the civilisation's landscape (`BIOMES`).

Templates trained in a house that repeat another unit (`*_house*`) and the wall
sets (placement helpers, not buildings) are left out.

The map list shows `art/textures/ui/session/icons/mappreview/sandbox_<civ>.png`
when it exists: a 1600 x 900 screenshot of the village in the game, cropped
clear of the top bar and the minimap, laid as 0 A.D.'s previews
are (a 400 x 300 picture in the top left corner of a 512 x 512 image).

    tools/make_demo_maps.py            # every civilisation
    tools/make_demo_maps.py lbk card   # some of them
    tools/make_demo_maps.py --preview card shot.png   # the preview of a map, from a screenshot
"""

import argparse
import json
import math
import random
import struct
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_assets


REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "mod/simulation/templates"
OUT = REPO / "mod/maps/scenarios"
PREVIEWS = REPO / "mod/art/textures/ui/session/icons/mappreview"
PREVIEW_CROP = (500, 85, 1580, 895)  # of a 1600 x 900 screenshot: right of the minimap, below the top bar
CIVS = ("lbk", "tryp", "yamn", "card")
RESOURCES = 100000

# Terrain: 12 patches of 16 tiles of 4 m (768 m). Heights in metres; the engine stores 92 units per metre.
PATCHES = 12
TILES = PATCHES * 16
TILE = 4.0
SIZE = TILES * TILE
HEIGHT_UNITS = 92
LAND = 20.0
LAKE_FLOOR = 10.0
WATER = 17.0
SLOPE_START = 590.0  # z where the land starts to slope down to the lake floor
SLOPE_END = 620.0
WATERLINE = SLOPE_START + (LAND - WATER) / (LAND - LAKE_FLOOR) * (SLOPE_END - SLOPE_START)

CENTRE_X = SIZE / 2
ROW_WIDTH = 240.0  # widest row of buildings: wider rows put walls at their ends outside the territory
GAP = 10.0  # between two buildings of a row
ROW_GAP = 12.0
BUILDINGS_TOP = 578.0  # north edge of the first row, south of the landings
CENTRE_MAX_Z = 480.0  # the civic centre stays over 100 m from the shallows (Cardial ShoreBeds, StartingShip)
SOUTH = math.pi  # fronts and faces to the south, toward the default camera

BIOMES = {
    "temperate": {
        "ground": "temperate_grass_04",
        "forest_floor": "temperate_forestfloor_01",
        "shore": "temperate_mud_01",
        "bed": "temperate_rocks_dirt_01",
        "trees": ["gaia/tree/euro_beech", "gaia/tree/oak", "gaia/tree/elm"],
        "scattered": ["gaia/tree/oak", "gaia/tree/bush_temperate"],
        "fruit": "gaia/fruit/berry_01",
        "stone": "gaia/rock/temperate_large",
        "flint": "gaia/ore/temperate_large",
        "game": ["gaia/fauna_deer", "gaia/fauna_deer", "gaia/fauna_boar"],
        "fish": "gaia/fish/generic",
        "sky": "cumulus",
        "water": "lake",
    },
    "forest_steppe": {
        "ground": "steppe_grass_green_a",
        "forest_floor": "temperate_forestfloor_02",
        "shore": "temperate_grass_mud_01",
        "bed": "steppe_river_rocks_wet",
        "trees": ["gaia/tree/oak_hungarian", "gaia/tree/euro_birch", "gaia/tree/poplar"],
        "scattered": ["gaia/tree/oak_hungarian", "gaia/tree/bush_steppe_01"],
        "fruit": "gaia/fruit/berry_02",
        "stone": "gaia/rock/temperate_large",
        "flint": "gaia/ore/temperate_large",
        "game": ["gaia/fauna_deer", "gaia/fauna_deer", "gaia/fauna_boar"],
        "fish": "gaia/fish/generic",
        "sky": "cirrus",
        "water": "lake",
    },
    "steppe": {
        "ground": "steppe_grass_02",
        "forest_floor": "steppe_grass_dirt_01",
        "shore": "steppe_grass_mud_01",
        "bed": "steppe_river_rocks_wet",
        "trees": ["gaia/tree/poplar", "gaia/tree/euro_birch", "gaia/tree/poplar_lombardy"],
        "scattered": ["gaia/tree/bush_steppe_01", "gaia/tree/bush_steppe_02", "gaia/tree/bush_steppe_03"],
        "fruit": "gaia/fruit/berry_03",
        "stone": "gaia/rock/alpine_large",
        "flint": "gaia/ore/temperate_large",
        "game": ["gaia/fauna_horse", "gaia/fauna_horse", "gaia/fauna_deer"],
        "fish": "gaia/fish/generic",
        "sky": "sunny",
        "water": "lake",
    },
    "mediterranean": {
        "ground": "aegean_grass_02",
        "forest_floor": "aegean_forestfloor_01",
        "shore": "aegean_sand_01",
        "bed": "aegean_sand_02_wet",
        "trees": ["gaia/tree/aleppo_pine", "gaia/tree/oak_holly", "gaia/tree/carob"],
        "scattered": ["gaia/tree/bush_mediterranean", "gaia/tree/oak_holly"],
        "fruit": "gaia/fruit/berry_04",
        "stone": "gaia/rock/mediterranean_large",
        "flint": "gaia/ore/mediterranean_large",
        "game": ["gaia/fauna_deer", "gaia/fauna_deer", "gaia/fauna_boar"],
        "fish": "gaia/fish/generic",
        "sky": "sunny",
        "water": "ocean",
    },
}
CIV_BIOME = {"lbk": "temperate", "tryp": "forest_steppe", "yamn": "steppe", "card": "mediterranean"}
COLOUR = {"r": 46, "g": 92, "b": 230}

# Order of the groups of people, front row last (nearest the camera): a template goes to the first group
# whose test it passes.
ANIMAL_NAMES = ("cattle", "cow", "pig", "goat", "sheep", "horse", "herd_dog", "pack_dog")
GROUPS = [
    ("hero", lambda stem, _classes: stem.startswith("hero_")),
    ("champion", lambda stem, _classes: stem.startswith("champion_")),
    ("soldier", lambda stem, _classes: stem.startswith(("infantry_", "cavalry_"))),
    ("animal", lambda stem, _classes: stem in ANIMAL_NAMES),
    ("support", lambda _stem, _classes: True),
]


def merged(files, name):
    return check_assets.template(files, name)


def classes(entity):
    text = " ".join(entity.findtext(p) or "" for p in ("Identity/Classes", "Identity/VisibleClasses"))
    return set(text.split())


def footprint(entity):
    """(width, depth) in metres along x and z of an entity facing north or south."""
    square = entity.find("Footprint/Square")
    if square is not None:
        return float(square.get("width")), float(square.get("depth"))
    circle = entity.find("Footprint/Circle")
    radius = float(circle.get("radius")) if circle is not None else 1.0
    return 2 * radius, 2 * radius


def civ_templates(files, civ, kind):
    for path in sorted((TEMPLATES / kind / civ).glob("*.xml")):
        name = f"{kind}/{civ}/{path.stem}"
        yield path.stem, name, merged(files, name)


# --------------------------------------------------------------------------- layout


def pack_rows(items, width):
    """Rows of (w, d, name), largest first, each at most `width` wide."""
    rows, row, used = [], [], 0.0
    for item in items:
        if row and used + item[0] > width:
            rows.append(row)
            row, used = [], 0.0
        row.append(item)
        used += item[0] + GAP
    if row:
        rows.append(row)
    return rows


def centred(row):
    """The row with its first building (the civic centre) in the middle and the others, largest first,
    alternately on each side."""
    ordered = row[:1] + sorted(row[1:], key=lambda it: -it[0] * it[1])
    left, right = [], []
    for k, item in enumerate(ordered[1:]):
        (left if k % 2 else right).append(item)
    return left[::-1] + ordered[:1] + right


def lay_buildings(files, civ):
    """Entities (template, x, z, angle) of every building, the civic centre in the middle, the landings on
    the shore, and the south edge of the village."""
    land, shore, centre = [], [], None
    for stem, name, entity in civ_templates(files, civ, "structures"):
        if stem.startswith("wallset"):
            continue
        w, d = footprint(entity)
        if entity.findtext("BuildRestrictions/PlacementType") == "shore":
            shore.append(name)
        elif centre is None and ("CivCentre" in classes(entity) or stem in ("civil_centre", "settlement_hall")):
            centre = (w, d, name)
        else:
            land.append((w, d, name))
    if centre is None:
        raise SystemExit(f"{civ}: no civic centre")
    land.sort(key=lambda it: -it[0] * it[1])

    # The centre's row: the centre and the largest buildings beside it; the rest packed above and below.
    centre_row, rest, used = [centre], [], centre[0]
    for item in land:
        if used + GAP + item[0] <= ROW_WIDTH and len(centre_row) < 5:
            centre_row.append(item)
            used += GAP + item[0]
        else:
            rest.append(item)
    others = pack_rows(rest, ROW_WIDTH)
    rows = [*others[:1], centred(centre_row), *others[1:]]

    entities, z, centre_z = [], BUILDINGS_TOP, None
    for row in rows:
        depth = max(d for _w, d, _n in row)
        x = CENTRE_X - (sum(w for w, _d, _n in row) + GAP * (len(row) - 1)) / 2
        for w, _d, name in row:
            entities.append((name, x + w / 2, z - depth / 2, SOUTH))
            if name == centre[2]:
                centre_z = z - depth / 2
            x += w + GAP
        z -= depth + ROW_GAP
    assert centre_z is not None
    shift = min(0.0, CENTRE_MAX_Z - centre_z)
    entities = [(n, x, ez + shift, a) for n, x, ez, a in entities]
    south = z + shift

    # Landings face the water (angle 0: north, as GetDockAngle gives for water to the north).
    for k, name in enumerate(shore):
        entities.append((name, CENTRE_X - 40.0 * (len(shore) - 1) / 2 + 40.0 * k, WATERLINE, 0.0))
    return entities, south, centre_z + shift


def lay_people(files, civ, top):
    """Entities of every unit: ships afloat before the landings, the others in rows below `top`."""
    groups = {g: [] for g, _test in GROUPS}
    ships = []
    for stem, name, entity in civ_templates(files, civ, "units"):
        if "_house" in stem:
            continue
        cls = classes(entity)
        w, d = footprint(entity)
        if "Ship" in cls or stem.startswith("ship_"):
            ships.append((name, max(w, d)))
            continue
        group = next(g for g, test in GROUPS if test(stem, cls))
        groups[group].append((name, max(w, 2.0) + 3.0, d))

    entities, z = [], top - 10.0
    for group, _test in GROUPS:
        people = groups[group]
        if not people:
            continue
        rows, row, used = [], [], 0.0
        for person in people:
            if row and used + person[1] > ROW_WIDTH:
                rows.append(row)
                row, used = [], 0.0
            row.append(person)
            used += person[1]
        rows.append(row)
        for row in rows:
            depth = max(max(d, 2.0) for _n, _w, d in row)
            x = CENTRE_X - sum(w for _n, w, _d in row) / 2
            for name, w, _d in row:
                entities.append((name, x + w / 2, z - depth / 2, SOUTH))
                x += w
            z -= depth + 4.0
        z -= 6.0

    x = CENTRE_X - 20.0 * (len(ships) - 1) / 2
    for name, length in ships:
        entities.append((name, x, WATERLINE + 30.0 + length / 2, 0.0))
        x += 20.0
    return entities, z


def lay_nature(biome, rng, village_south):
    """Gaia entities: a forest to the west, stone and flint to the east, fruit, game, fish, a few trees."""
    b = BIOMES[biome]
    out = []

    def add(template, x, z):
        out.append((template, x, z, rng.uniform(0, 2 * math.pi)))

    forest = (40.0, 175.0, 240.0, 575.0)
    x = forest[0]
    while x < forest[1]:
        z = forest[2]
        while z < forest[3]:
            add(rng.choice(b["trees"]), x + rng.uniform(-3, 3), z + rng.uniform(-3, 3))
            z += 11.0
        x += 11.0
    for _k in range(40):
        add(rng.choice(b["scattered"]), rng.uniform(40, 728), rng.uniform(40, min(200.0, village_south - 40)))
    for k, (template, z) in enumerate(
        ((b["stone"], 520.0), (b["flint"], 450.0), (b["stone"], 360.0), (b["flint"], 290.0))
    ):
        add(template, 650.0 + (k % 2) * 30.0, z)
    for k in range(6):
        add(b["fruit"], 580.0 + (k % 3) * 7.0, 560.0 - (k // 3) * 7.0)
    for k in range(9):
        add(b["game"][k % len(b["game"])], rng.uniform(590, 720), rng.uniform(120, 240))
    for k in range(10):
        add(b["fish"], 120.0 + 58.0 * k + rng.uniform(-10, 10), rng.uniform(670, 735))
    return out


def lay_shore_beds(civ):
    """Cardial Cockle beds in the shallows east of the landing (their ShoreBeds start only near a centre)."""
    if civ != "card":
        return []
    z = WATERLINE + 4.0  # 0.4 m of water at the slope's 1 m per 3 m
    return [("gaia/shellfish/cockle_bed", 470.0 + 14.0 * k, z, 0.0) for k in range(4)]


# --------------------------------------------------------------------------- terrain


def height_at(z):
    if z <= SLOPE_START:
        return LAND
    if z >= SLOPE_END:
        return LAKE_FLOOR
    t = (z - SLOPE_START) / (SLOPE_END - SLOPE_START)
    return LAND + (LAKE_FLOOR - LAND) * (3 * t * t - 2 * t * t * t)


def write_pmp(path, biome):
    """The heightmap (a lake along the north edge) and the textures, as CMapWriter::PackTerrain writes them."""
    b = BIOMES[biome]
    verts = TILES + 1
    heights = []
    for j in range(verts):
        h = round(height_at(j * TILE) * HEIGHT_UNITS)
        heights.extend([h] * verts)
    textures = [b["ground"], b["forest_floor"], b["shore"], b["bed"]]

    def tile_texture(i, j):
        x, z = (i + 0.5) * TILE, (j + 0.5) * TILE
        if z > WATERLINE + 6:
            return 3
        if z > WATERLINE - 10:
            return 2
        if 32 <= x <= 183 and 232 <= z <= 583:
            return 1
        return 0

    body = bytearray()
    body += struct.pack("<I", PATCHES)
    body += struct.pack(f"<{len(heights)}H", *heights)
    body += struct.pack("<I", len(textures))
    for name in textures:
        body += struct.pack("<I", len(name)) + name.encode()
    for pj in range(PATCHES):
        for pi in range(PATCHES):
            for m in range(16):
                for k in range(16):
                    tex = tile_texture(pi * 16 + k, pj * 16 + m)
                    body += struct.pack("<HHI", tex, 0xFFFF, tex)
    path.write_bytes(b"PSMP" + struct.pack("<II", 7, len(body)) + bytes(body))


# --------------------------------------------------------------------------- scenario


def scenario_xml(civ, civ_name, biome, entities, camera):
    b = BIOMES[biome]
    settings = {
        "CircularMap": False,
        "Description": (
            f"Every building and every unit of {civ_name}, with 100,000 of each resource, to try them out. "
            "No victory condition."
        ),
        "Keywords": ["demo"],
        "LockTeams": False,
        "Name": f"Sandbox - {civ_name}",
        "PlayerData": [
            None,
            {
                "Civ": civ,
                "Color": COLOUR,
                "Name": civ_name,
                "Resources": {res: RESOURCES for res in ("food", "wood", "stone", "metal")},
                "StartingCamera": {
                    "Position": {"x": camera[0], "y": LAND, "z": camera[1]},
                    "Rotation": {"x": 35, "y": 0, "z": 0},
                },
                "Team": -1,
            },
        ],
        "RevealMap": False,
        "VictoryConditions": [],
    }
    if (PREVIEWS / f"sandbox_{civ}.png").exists():
        settings["Preview"] = f"sandbox_{civ}.png"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "",
        '<Scenario version="7">',
        "\t<Environment>",
        f"\t\t<SkySet>{b['sky']}</SkySet>",
        '\t\t<SunColor r="1.0" g="0.93" b="0.8"/>',
        '\t\t<SunElevation angle="0.68"/>',
        '\t\t<SunRotation angle="-0.9"/>',
        '\t\t<AmbientColor r="0.42" g="0.45" b="0.5"/>',
        "\t\t<Fog>",
        "\t\t\t<FogFactor>0.0015</FogFactor>",
        "\t\t\t<FogThickness>0.2</FogThickness>",
        '\t\t\t<FogColor r="0.8" g="0.82" b="0.85"/>',
        "\t\t</Fog>",
        "\t\t<Water>",
        "\t\t\t<WaterBody>",
        f"\t\t\t\t<Type>{b['water']}</Type>",
        '\t\t\t\t<Color r="0.3" g="0.35" b="0.7"/>',
        '\t\t\t\t<Tint r="0.28" g="0.3" b="0.59"/>',
        f"\t\t\t\t<Height>{WATER}</Height>",
        "\t\t\t\t<Waviness>3</Waviness>",
        "\t\t\t\t<Murkiness>0.6</Murkiness>",
        "\t\t\t\t<WindAngle>0</WindAngle>",
        "\t\t\t</WaterBody>",
        "\t\t</Water>",
        "\t\t<Postproc>",
        "\t\t\t<Brightness>0</Brightness>",
        "\t\t\t<Contrast>1</Contrast>",
        "\t\t\t<Saturation>1</Saturation>",
        "\t\t\t<Bloom>0.15</Bloom>",
        "\t\t\t<PostEffect>hdr</PostEffect>",
        "\t\t</Postproc>",
        "\t</Environment>",
        "\t<Camera>",
        f'\t\t<Position x="{camera[0]:.1f}" y="{LAND + 50:.1f}" z="{camera[1] - 70:.1f}"/>',
        '\t\t<Rotation angle="0"/>',
        '\t\t<Declination angle="0.610865"/>',
        "\t</Camera>",
        "\t<ScriptSettings><![CDATA[",
        json.dumps(settings, indent=2),
        "]]></ScriptSettings>",
        "\t<Entities>",
    ]
    for uid, (template, player, x, z, angle) in enumerate(entities, start=10):
        lines += [
            f'\t\t<Entity uid="{uid}">',
            f"\t\t\t<Template>{template}</Template>",
            f"\t\t\t<Player>{player}</Player>",
            f'\t\t\t<Position x="{x:.2f}" z="{z:.2f}"/>',
            f'\t\t\t<Orientation y="{angle:.4f}"/>',
            "\t\t</Entity>",
        ]
    lines += ["\t</Entities>", "\t<Paths/>", "</Scenario>", ""]
    return "\n".join(lines)


def make(files, civ):
    biome = CIV_BIOME[civ]
    civ_name = merged(files, f"special/players/{civ}").findtext("Identity/GenericName")
    buildings, south, centre_z = lay_buildings(files, civ)
    people, people_south = lay_people(files, civ, south)
    rng = random.Random(f"sandbox_{civ}")
    nature = lay_nature(biome, rng, people_south) + lay_shore_beds(civ)
    entities = [(t, 1, x, z, a) for t, x, z, a in buildings + people] + [(t, 0, x, z, a) for t, x, z, a in nature]
    for template, _p, x, z, _a in entities:
        if not (8.0 < x < SIZE - 8.0 and 8.0 < z < SIZE - 8.0):
            raise SystemExit(f"{civ}: {template} at ({x:.0f}, {z:.0f}) is off the map")
    OUT.mkdir(parents=True, exist_ok=True)
    write_pmp(OUT / f"sandbox_{civ}.pmp", biome)
    camera = (CENTRE_X, (centre_z + south) / 2)
    (OUT / f"sandbox_{civ}.xml").write_text(scenario_xml(civ, civ_name, biome, entities, camera))
    print(f"{civ}: {len(buildings)} buildings, {len(people)} units, {len(nature)} gaia entities")


def make_preview(civ, shot):
    from PIL import Image

    picture = Image.open(shot).convert("RGB").crop(PREVIEW_CROP).resize((400, 300), Image.LANCZOS)
    preview = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    preview.paste(picture, (0, 0))
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    preview.save(PREVIEWS / f"sandbox_{civ}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("civs", nargs="*", default=list(CIVS))
    parser.add_argument("--preview", nargs=2, metavar=("CIV", "SHOT"), help="write the map preview from a screenshot")
    args = parser.parse_args()
    if args.preview:
        make_preview(*args.preview)
        args.civs = [args.preview[0]]
    files = check_assets.Files()
    for civ in args.civs:
        make(files, civ)


if __name__ == "__main__":
    main()
