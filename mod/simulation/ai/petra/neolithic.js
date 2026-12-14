import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { GarrisonManager } from "simulation/ai/petra/garrisonManager.js";
import { createObstructionMap } from "simulation/ai/petra/mapModule.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";
import { TrainingPlan } from "simulation/ai/petra/queueplanTraining.js";

/**
 * Neolithic civilisations mod: what Petra needs to play the mod's
 * civilisations (docs/civs/linear-pottery.md, "AI adaptations"). The rest of
 * Petra is 0 A.D. 0.28's; every change to its files is marked "NEOLITHIC".
 * Nothing here changes the game: it only decides what the AI orders.
 *
 * Roles: Petra names the buildings it wants by vanilla template names
 * ("structures/{civ}/house"). Each civilisation of the mod maps those names
 * to its own templates, so that Petra's economy finds them.
 */
const ROLES = {
	"lbk": {
		"structures/{civ}/civil_centre": "structures/lbk/civil_centre",
		"structures/{civ}/military_colony": "structures/lbk/daughter_hamlet",
		"structures/{civ}/house": "structures/lbk/longhouse_stage1",
		"structures/{civ}/farmstead": "structures/lbk/storage_pits",
		"structures/{civ}/storehouse": "structures/lbk/carpentry_yard",
		"structures/{civ}/field": "structures/lbk/field",
		"structures/{civ}/corral": "structures/lbk/cattle_pen",
		"structures/{civ}/forge": "structures/lbk/toolmaker",
		"structures/{civ}/temple": "structures/lbk/cemetery",
		"structures/{civ}/market": "structures/lbk/exchange_place",
		"structures/{civ}/fortress": "structures/lbk/great_longhouse",
		"structures/{civ}/dock": "structures/lbk/river_landing",
		"structures/{civ}/wonder": "structures/lbk/ritual_enclosure",
		"units/{civ}/support_trader": "units/lbk/support_trader",
		"units/{civ}/support_healer_b": "units/lbk/support_healer"
	}
};

/**
 * What the manager below needs to know of each civilisation.
 *  - upgrades: house template -> [next stage, wood cost, phase required];
 *  - soldierTrainers: classes of the buildings that train citizen soldiers
 *    (the civilisation has no Barracks);
 *  - cattle: the animal kept for its garrison trickle;
 *  - flintCamp: the dropsite built beside flint in a secondary centre's territory;
 *  - ditch: the wall set of the late-phase enclosure and the length of its pieces.
 */
const CIVS = {
	"lbk": {
		"upgrades": {
			"structures/lbk/longhouse_stage1": ["structures/lbk/longhouse_stage2", 60, 1],
			"structures/lbk/longhouse_stage2": ["structures/lbk/longhouse_stage3", 75, 2]
		},
		"soldierTrainers": ["LonghouseFull", "CivCentre", "Fortress"],
		"cattle": "units/lbk/cow",
		"flintCamp": "structures/lbk/flint_camp",
		"ditch": {
			"wallSet": "structures/lbk/wallset_ditch",
			"tower": ["structures/lbk/corner_post", 9],
			"long": ["structures/lbk/ditch_long", 36],
			"gate": ["structures/lbk/screened_gate", 36]
		}
	}
};

export function isNeolithicCiv(gameState)
{
	return gameState.getPlayerCiv() in CIVS;
}

/**
 * Makes gameState.applyCiv translate Petra's vanilla template names into the
 * civilisation's own, for a civilisation of the mod.
 */
export function installNeolithicRoles(gameState)
{
	const roles = ROLES[gameState.getPlayerCiv()];
	if (!roles)
		return;
	const applyCiv = Object.getPrototypeOf(gameState).applyCiv;
	gameState.applyCiv = function(str)
	{
		return applyCiv.call(this, roles[str] ?? str);
	};
}

/**
 * Number of built structures that train citizen soldiers, counted where
 * Petra counts its Barracks before launching attacks. The civic centre
 * trains soldiers from the start, so they count only from the population
 * at which Petra builds its first Barracks, as with the other civilisations.
 */
export function soldierTrainerCount(gameState)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	if (!civ)
		return gameState.getOwnEntitiesByClass("Barracks", true).filter(filters.isBuilt()).length;
	if (gameState.getPopulation() < gameState.ai.Config.Military.popForBarracks1)
		return 0;
	return gameState.getOwnStructures().filter(filters.byClasses(civ.soldierTrainers))
		.filter(filters.isBuilt()).length;
}

function mainCentre(gameState)
{
	return gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt())
		.toEntityArray().find(ent => ent.position());
}

/**
 * Whether a food supply is one of our cattle to keep (for the trickle)
 * rather than slaughter: all of them up to the garrison slots of the pens
 * and byres, and the starting ones while the first pen is not built yet.
 * Petra's hunters skip these (worker.js).
 */
export function isKeptCattle(gameState, supply)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	if (!civ || supply.templateName() != civ.cattle || supply.owner() != PlayerID)
		return false;
	let slots = 0;
	for (const holder of gameState.getOwnStructures().filter(filters.byClasses(["Corral", "Byre"])).values())
		slots += +holder.garrisonMax();
	const cattle = gameState.getOwnUnits().filter(ent => ent.templateName() == civ.cattle).length;
	return cattle <= Math.max(slots, 2);
}

/**
 * Runs the civilisation-specific behaviours: grows the houses through their
 * stages, keeps cattle in pens and byres, sends the dogs to hunt and scout,
 * builds flint camps beside the secondary centres, closes the village
 * behind a ditch in the late phase. Petra's own defence already garrisons
 * Bowmen in attacked Screened gates (they shoot arrows per Archer inside).
 */
export function NeolithicManager(Config)
{
	this.Config = Config;
	// Entity ID -> elapsed time of the last upgrade order given to it.
	this.ordered = {};
	this.scoutStep = 0;
	this.ditchOrdered = false;
	this.ditchRetry = 0;
	// Secondary centre ID -> true once a flint camp was planned for it.
	this.flintCampFor = {};
}

/**
 * Strategy settings for the mod's civilisations, at the start of a game.
 * Petra waits for a population of popPhase2 before researching Phase 2;
 * Linear Pottery starts without chickens and its stage-3 Longhouses,
 * secondary trainers and flint camps come with Phase 2, so it phases up at
 * 70 % of that population.
 */
NeolithicManager.prototype.adjustConfig = function(gameState)
{
	if (!CIVS[gameState.getPlayerCiv()])
		return;
	this.Config.Economy.popPhase2 = Math.round(this.Config.Economy.popPhase2 * 0.7);
};

NeolithicManager.prototype.update = function(gameState, queues)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	if (!civ)
		return;
	const turn = gameState.ai.playedTurn;
	if (turn % 3 == 0)
		this.upgradeHouses(gameState, civ);
	if (turn % 4 == 1)
		this.manageCattle(gameState, queues, civ);
	if (turn % 2 == 0)
		this.manageDogs(gameState);
	if (turn % 10 == 7)
		this.buildDitch(gameState, civ);
	if (turn % 10 == 3)
		this.buildFlintCamps(gameState, queues, civ);
};

/**
 * One house upgrade at a time when wood allows, keeping a reserve for
 * Petra's own plans. Houses nearest the civic centre first: their lofts
 * become food dropsites beside the fields.
 */
NeolithicManager.prototype.upgradeHouses = function(gameState, civ)
{
	// The phase research comes first.
	if (gameState.ai.HQ.saveResources || gameState.ai.HQ.phasing)
		return;
	const phase = gameState.currentPhase();
	// In Phase 2, the ditch (about 300 wood) comes before the upgrades.
	const reserve = phase == 1 ? 300 : this.ditchOrdered ? 150 : 450;
	const wood = gameState.getResources().wood;
	const centre = mainCentre(gameState);
	const now = gameState.ai.elapsedTime;
	let best;
	let bestDistance = Infinity;
	for (const house of gameState.getOwnStructures().filter(filters.isBuilt()).values())
	{
		const upgrade = civ.upgrades[house.templateName()];
		if (!upgrade || upgrade[2] > phase || wood < upgrade[1] + reserve || !house.position())
			continue;
		if (this.ordered[house.id()] !== undefined && now - this.ordered[house.id()] < 90)
			continue;
		const distance = centre ? SquareVectorDistance(centre.position(), house.position()) : 0;
		if (distance < bestDistance)
		{
			bestDistance = distance;
			best = house;
		}
	}
	if (!best)
		return;
	this.ordered[best.id()] = now;
	Engine.PostCommand(PlayerID, {
		"type": "upgrade",
		"entities": [best.id()],
		"template": civ.upgrades[best.templateName()][0],
		"queued": false
	});
};

/**
 * Cattle from Phase 1: a Cattle pen early, Cows trained up to the garrison
 * slots of the pens and byres, and every loose Cow led into one of them for
 * the trickle. Cows beyond the slots stay outside, where Petra's gatherers
 * slaughter them as any domestic animal.
 */
NeolithicManager.prototype.manageCattle = function(gameState, queues, civ)
{
	const pens = gameState.getOwnEntitiesByClass("Corral", true);
	if (!pens.hasEntities())
	{
		if (!queues.corral.hasQueuedUnits() && gameState.getPopulation() >= 15 &&
			gameState.ai.HQ.canBuild(gameState, "structures/{civ}/corral"))
			queues.corral.addPlan(new ConstructionPlan(gameState, "structures/{civ}/corral"));
		return;
	}
	const free = new Map();
	let slots = 0;
	for (const holder of gameState.getOwnStructures().filter(filters.byClasses(["Corral", "Byre"]))
		.filter(filters.isBuilt()).values())
	{
		const max = +holder.garrisonMax();
		slots += max;
		if (holder.position() && max > holder.garrisonedSlots())
			free.set(holder, max - holder.garrisonedSlots());
	}
	const cows = gameState.getOwnUnits().filter(ent => ent.templateName() == civ.cattle);
	for (const cow of cows.values())
	{
		// A penned cow stays in for good, like a trader on board a ship: without
		// this type, Petra's garrison manager warns about an unknown garrison
		// and turns the cow out of a longhouse under attack.
		if (cow.getMetadata(PlayerID, "garrisonType") != GarrisonManager.TYPE_TRADE)
			cow.setMetadata(PlayerID, "garrisonType", GarrisonManager.TYPE_TRADE);
		if (!cow.position() || !cow.isIdle())
			continue;
		let target;
		let targetDistance = Infinity;
		for (const [holder, room] of free)
		{
			const distance = SquareVectorDistance(cow.position(), holder.position());
			if (room > 0 && distance < targetDistance)
			{
				targetDistance = distance;
				target = holder;
			}
		}
		if (!target)
			break;
		free.set(target, free.get(target) - 1);
		cow.garrison(target);
	}
	const limit = gameState.getEntityLimits().Cattle ?? Infinity;
	if (queues.corral.hasQueuedUnits() || gameState.getResources().food < 250 || cows.length >= Math.min(slots, limit))
		return;
	const pen = pens.filter(filters.isBuilt()).toEntityArray().find(ent => !ent.trainingQueue()?.length);
	if (pen)
		queues.corral.addPlan(new TrainingPlan(gameState, civ.cattle, { "trainer": pen.id() }, 1));
};

/**
 * The Herd dog does cavalry's scouting and first hunting: when idle, it
 * kills the nearest huntable wild animal around the base for the
 * gatherers, otherwise it walks a widening circle around the village.
 */
NeolithicManager.prototype.manageDogs = function(gameState)
{
	const dogs = gameState.getOwnUnits().filter(filters.byClass("Dog"));
	const centre = mainCentre(gameState);
	if (!dogs.hasEntities() || !centre)
		return;
	const origin = centre.position();
	const mapSize = gameState.sharedScript.mapSize;
	for (const dog of dogs.values())
	{
		if (!dog.isIdle() || !dog.position())
			continue;
		let prey;
		let preyDistance = 120 * 120;
		for (const animal of gameState.getHuntableSupplies().values())
		{
			if (animal.owner() != 0 || !animal.position() || !animal.hasClass("Animal"))
				continue;
			const distance = SquareVectorDistance(origin, animal.position());
			if (distance < preyDistance)
			{
				preyDistance = distance;
				prey = animal;
			}
		}
		if (prey)
		{
			dog.attack(prey.id(), false);
			continue;
		}
		// Scouting: eight points on a circle whose radius grows each round.
		const radius = Math.min(80 + 60 * Math.floor(this.scoutStep / 8), mapSize / 2);
		const angle = this.scoutStep * Math.PI / 4;
		++this.scoutStep;
		dog.move(Math.max(10, Math.min(mapSize - 10, origin[0] + radius * Math.cos(angle))),
			Math.max(10, Math.min(mapSize - 10, origin[1] + radius * Math.sin(angle))));
	}
};

/**
 * Ditch and palisade (Phase 2 and later): once the economy can spare it, a
 * straight ditch with a Screened gate in the middle, across the way from
 * the civic centre to the nearest enemy centre, 45 to 90 m out where the
 * ground is free:
 * post, long piece, post, gate, post, long piece, post (shorter when the
 * ground is not free that far). Three workers are
 * sent to dig it; Petra's builders join the foundations as usual.
 */
NeolithicManager.prototype.buildDitch = function(gameState, civ)
{
	if (this.ditchOrdered || gameState.currentPhase() < 2 || gameState.ai.HQ.saveResources ||
		gameState.ai.elapsedTime < this.ditchRetry)
		return;
	// The whole ditch costs about 300 wood and 150 food.
	const resources = gameState.getResources();
	if (resources.wood < 450 || resources.food < 250)
		return;
	const centre = mainCentre(gameState);
	if (!centre)
		return;
	const origin = centre.position();
	let enemy;
	let enemyDistance = Infinity;
	for (const cc of gameState.getEnemyStructures().filter(filters.byClass("CivCentre")).values())
	{
		const distance = cc.position() ? SquareVectorDistance(origin, cc.position()) : Infinity;
		if (distance < enemyDistance)
		{
			enemyDistance = distance;
			enemy = cc;
		}
	}
	if (!enemy || enemyDistance < 150 * 150)
		return;
	const length = Math.sqrt(enemyDistance);
	const forward = [(enemy.position()[0] - origin[0]) / length, (enemy.position()[1] - origin[1]) / length];
	const side = [-forward[1], forward[0]];
	// An entity's width runs along (cos a, -sin a): turn it along the ditch.
	const angle = Math.atan2(-side[1], side[0]);
	const ditch = civ.ditch;
	// The longest ditch that fits: gate between two long pieces, else one long piece, else the gate alone.
	const sequences = [
		[ditch.tower, ditch.long, ditch.tower, ditch.gate, ditch.tower, ditch.long, ditch.tower],
		[ditch.tower, ditch.long, ditch.tower, ditch.gate, ditch.tower],
		[ditch.tower, ditch.gate, ditch.tower]
	];
	// Free ground in own territory, from Petra's obstruction map; the first
	// line (distance from the centre, sideways shift) whose ground is free all along wins.
	const free = createObstructionMap(gameState, 0, gameState.getTemplate(ditch.long[0]));
	const isFree = (x, z) => free.point([x, z]) > 0;
	let pieces;
	for (const sequence of sequences)
	{
		const total = sequence.reduce((sum, piece) => sum + piece[1], 0);
		for (let distance = 40; distance <= 110 && !pieces; distance += 10)
		{
			for (const shift of [0, -20, 20, -40, 40])
			{
				const line = [origin[0] + distance * forward[0] + shift * side[0], origin[1] + distance * forward[1] + shift * side[1]];
				let blocked = false;
				for (let along = -total / 2; along <= total / 2 && !blocked; along += 2)
					for (const across of [-4.5, 0, 4.5])
						blocked ||= !isFree(line[0] + along * side[0] + across * forward[0], line[1] + along * side[1] + across * forward[1]);
				if (blocked)
					continue;
				pieces = [];
				let cursor = -total / 2;
				for (const [template, pieceLength] of sequence)
				{
					const offset = cursor + pieceLength / 2;
					cursor += pieceLength;
					pieces.push({ "template": template, "x": line[0] + offset * side[0], "z": line[1] + offset * side[1], "angle": angle });
				}
				break;
			}
		}
		if (pieces)
			break;
	}
	if (!pieces)
	{
		// Try again later: the village may grow or clear trees.
		this.ditchRetry = gameState.ai.elapsedTime + 120;
		return;
	}
	const builders = gameState.getOwnUnits().filter(filters.byClass("Worker")).toEntityArray()
		.filter(ent => ent.position() && ent.isBuilder()).slice(0, 3).map(ent => ent.id());
	if (!builders.length)
		return;
	const wallSet = gameState.getTemplate(ditch.wallSet);
	Engine.PostCommand(PlayerID, {
		"type": "construct-wall",
		"entities": builders,
		"pieces": pieces,
		"wallSet": {
			"templates": { "tower": ditch.tower[0], "long": ditch.long[0], "gate": ditch.gate[0] },
			"maxTowerOverlap": +wallSet.get("WallSet/MaxTowerOverlap"),
			"minTowerOverlap": +wallSet.get("WallSet/MinTowerOverlap")
		},
		"autorepair": true,
		"autocontinue": true,
		"queued": false
	});
	this.ditchOrdered = true;
};

/**
 * Flint (Phase 2 and later): Petra plants its secondary centres beside
 * distant flint (headquarters.js); here each of them gets a flint camp next
 * to the nearest flint in its territory, one plan at a time.
 */
NeolithicManager.prototype.buildFlintCamps = function(gameState, queues, civ)
{
	if (gameState.currentPhase() < 2 || queues.dropsites.hasQueuedUnits() ||
		!gameState.ai.HQ.canBuild(gameState, civ.flintCamp))
		return;
	const camps = gameState.getOwnStructures().filter(ent => ent.templateName() == civ.flintCamp).toEntityArray();
	const supplies = gameState.getResourceSupplies("metal");
	for (const centre of gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt()).values())
	{
		const origin = centre.position();
		if (!origin || centre.hasClass("CivilCentre") && !centre.hasClass("Colony"))
			continue;
		if (this.flintCampFor[centre.id()] ||
			camps.some(camp => camp.position() && SquareVectorDistance(origin, camp.position()) < 90 * 90))
			continue;
		let flint;
		let flintDistance = 70 * 70;
		for (const supply of supplies.values())
		{
			const distance = supply.position() ? SquareVectorDistance(origin, supply.position()) : Infinity;
			if (distance < flintDistance)
			{
				flintDistance = distance;
				flint = supply;
			}
		}
		if (!flint)
			continue;
		// Halfway between the centre and the flint, so that the camp stays in the territory.
		const position = [(origin[0] + flint.position()[0]) / 2, (origin[1] + flint.position()[1]) / 2];
		queues.dropsites.addPlan(new ConstructionPlan(gameState, civ.flintCamp,
			{ "base": centre.getMetadata(PlayerID, "base"), "type": "metal" }, position));
		this.flintCampFor[centre.id()] = true;
		return;
	}
};

NeolithicManager.prototype.Serialize = function()
{
	return {
		"ordered": this.ordered,
		"scoutStep": this.scoutStep,
		"ditchOrdered": this.ditchOrdered,
		"ditchRetry": this.ditchRetry,
		"flintCampFor": this.flintCampFor
	};
};

NeolithicManager.prototype.Deserialize = function(data)
{
	for (const key in data)
		this[key] = data[key];
};
