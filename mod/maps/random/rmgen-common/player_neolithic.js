/**
 * Neolithic civilisations: the player bases of random maps.
 *
 * The files of a map library load in name order, so this file comes after
 * player.js and wraps its functions. Placement uses the map generator's random
 * functions only, so it is deterministic for a given seed. A civilisation of
 * the mod is one whose civ file has "StartingAnimal".
 *
 * Starting animals: 0 A.D.'s player-base helper (placePlayerBaseStartingAnimal)
 * puts chickens beside every civic centre unless the map names another
 * animal. A civilisation of the mod gets "StartingAnimal"
 * ({ "Template", "Count" }) of its own animals instead of the chickens, owned
 * by the player and grouped near the civic centre. Linear Pottery: two cows,
 * since chickens do not belong to the culture (docs/civs/linear-pottery.md,
 * section 3). Animals that a map chose itself (deer, gazelles...) are left as
 * they are.
 *
 * Ground under the centre: maps lay a patch of city paving round each civic
 * centre (placePlayerBaseCityPatch, usually the biome's `road` and `roadWild`
 * terrains). For a civilisation of the mod, paving is replaced by the biome's
 * trodden earth (`dirt`), or left out where the biome has none; other
 * terrains a map chose, and the tile classes it paints, are kept.
 */
const neolithicPlacePlayerBaseStartingAnimal = placePlayerBaseStartingAnimal;
const neolithicPlacePlayerBaseCityPatch = placePlayerBaseCityPatch;

function isNeolithicPlayer(playerID)
{
	return !!g_CivData[getCivCode(playerID)]?.StartingAnimal;
}

placePlayerBaseStartingAnimal = function(args, baseResourceConstraint)
{
	const animal = g_CivData[getCivCode(args.playerID)]?.StartingAnimal;
	const chickens = args.template === undefined || args.template == "gaia/fauna_chicken";
	if (!animal || !chickens)
	{
		neolithicPlacePlayerBaseStartingAnimal(args, baseResourceConstraint);
		return;
	}

	for (let tries = 0; tries < (args.maxTries ?? 30); ++tries)
	{
		const position = new Vector2D(0, args.distance ?? 9).rotate(randomAngle()).add(args.playerPosition);
		const group = new SimpleGroup(
			[new SimpleObject(animal.Template, animal.Count, animal.Count, 0, 2)],
			true,
			args.BaseResourceClass,
			position);
		if (createObjectGroup(group, args.playerID, baseResourceConstraint))
			return;
	}
	error("Could not place the starting animals of player " + args.playerID);
};

/** Whether a terrain (a name, "name|actor", or a list of them) is paving. */
function isPaving(terrain)
{
	return [terrain].flat().some(name => /paving|city|tile|plaza|road/i.test(String(name)));
}

placePlayerBaseCityPatch = function(args)
{
	if (!isNeolithicPlayer(args.playerID) || !isPaving(args.outerTerrain) && !isPaving(args.innerTerrain))
	{
		neolithicPlacePlayerBaseCityPatch(args);
		return;
	}
	const dirt = typeof g_Terrains == "object" && g_Terrains.dirt && !isPaving(g_Terrains.dirt) ? g_Terrains.dirt : undefined;
	const ground = terrain => isPaving(terrain) ? dirt : terrain;
	const outerTerrain = ground(args.outerTerrain);
	const innerTerrain = ground(args.innerTerrain);
	neolithicPlacePlayerBaseCityPatch(Object.assign({}, args, {
		"outerTerrain": outerTerrain && innerTerrain ? outerTerrain : undefined,
		"innerTerrain": outerTerrain && innerTerrain ? innerTerrain : undefined,
		// Without terrains the patch still paints the map's tile classes.
		"painters": args.painters ?? []
	}));
};
