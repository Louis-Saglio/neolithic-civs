Engine.LoadLibrary("rmgen");

/**
 * Art preview map: flat ground and the entities listed in
 * simulation/data/neolithic_art_preview.json, written by tools/art-preview/preview.py:
 *
 *   {"items": [{"template": "actor|structures/neolithic/longhouse.xml",
 *               "x": 256, "z": 256, "angle": 0, "player": 1}, ...],
 *    "terrain": "temperate_grass_04", "landHeight": 3,
 *    "patches": [{"x0": 0, "z0": 0, "x1": 511, "z1": 200, "terrain": "desert_sand_dunes_50", "height": -5}]}
 *
 * Positions are in metres (the map functions want tiles: converted here).
 * `angle` is the entity's rotation about the vertical axis in radians, as in
 * simulation templates (rmgen measures orientations from the X axis instead).
 * Templates starting with "actor|" show a bare actor, without any gameplay.
 * A patch paints a rectangle with another terrain (biome comparisons) and, with
 * `height`, sets its ground to that height with a smooth slope of `blend` tiles:
 * below the water level (about 0 above a `landHeight` of 3) it makes a shore.
 * Items are placed in order, so their entity ids run from 150 (the director relies on it).
 */
export function* generateMap()
{
	const params = Engine.ReadJSONFile("simulation/data/neolithic_art_preview.json");

	globalThis.g_Map = new RandomMap(params.landHeight ?? 0, params.terrain || "temperate_grass_04");

	for (const patch of params.patches || [])
	{
		const placer = new RectPlacer(
			new Vector2D(patch.x0, patch.z0).div(TERRAIN_TILE_SIZE),
			new Vector2D(patch.x1, patch.z1).div(TERRAIN_TILE_SIZE));
		const painters = [];
		if (patch.terrain)
			painters.push(new TerrainPainter(patch.terrain));
		if (patch.height !== undefined)
			painters.push(new SmoothElevationPainter(ELEVATION_SET, patch.height, patch.blend ?? 3));
		createArea(placer, painters);
	}

	for (const item of params.items)
		g_Map.placeEntityAnywhere(item.template, item.player ?? 1, new Vector2D(item.x, item.z).div(TERRAIN_TILE_SIZE),
			Math.PI / 2 - (item.angle ?? 0));

	yield 50;

	return g_Map;
}
