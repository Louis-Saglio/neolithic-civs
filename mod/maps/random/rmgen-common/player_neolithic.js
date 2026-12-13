/**
 * Neolithic civilisations: starting animals chosen by the civilisation.
 *
 * 0 A.D.'s player-base helper (player.js, placePlayerBaseStartingAnimal)
 * puts chickens beside every civic centre unless the map names another
 * animal. A civilisation whose civ file has "StartingAnimal"
 * ({ "Template", "Count" }) gets that many of its own animals instead of
 * the chickens, owned by the player and grouped near the civic centre.
 * Linear Pottery: two cows, since chickens do not belong to the culture
 * (docs/civs/linear-pottery.md, section 3). Animals that a map chose itself
 * (deer, gazelles...) are left as they are.
 *
 * The files of a map library load in name order, so this file comes after
 * player.js and wraps its function. Placement uses the map generator's random
 * functions only, so it is deterministic for a given seed.
 */
const neolithicPlacePlayerBaseStartingAnimal = placePlayerBaseStartingAnimal;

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
