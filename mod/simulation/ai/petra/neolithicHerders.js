import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { createObstructionMap } from "simulation/ai/petra/mapModule.js";
import { fullHerdCull, planKeptAnimal } from "simulation/ai/petra/neolithic.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";
import { ResearchPlan } from "simulation/ai/petra/queueplanResearch.js";
import { TrainingPlan } from "simulation/ai/petra/queueplanTraining.js";

/**
 * Neolithic civilisations mod: what Petra needs to play a herding
 * civilisation without fields whose dropsites are wagons (the Yamnaya,
 * docs/civs/yamnaya.md, "AI adaptations"). Called by the NeolithicManager
 * (neolithic.js) for the civilisations whose entry in CIVS has the keys used
 * here; each function reads its part of that entry:
 *  - herd: { kept: [templates of kept animals], slaughter: template,
 *    pensPerFoodGatherer, minPopForHerd, horseTech };
 *  - wagons: { template, perGatherers, max };
 *  - wagonCamp: template of a secondary centre built in own territory only;
 *  - kurgans: { template, perPhase: [wanted in phase 1, 2, 3] };
 *  - earlyForge: population from which the forge is built in Phase 1;
 *  - keyTechs: [[technology, phase, population, head of Cattle (optional)]...].
 * The state (parked wagons, retry times) lives in the manager and is
 * serialised with it. Nothing here changes the game.
 */

/** Built own entities of a class, with a position. */
function ownBuilt(gameState, cls)
{
	return gameState.getOwnEntitiesByClass(cls, true).filter(filters.isBuilt()).toEntityArray()
		.filter(ent => ent.position());
}

function mainCentre(gameState)
{
	return ownBuilt(gameState, "CivCentre").find(ent => ent.hasClass("CivilCentre") && !ent.hasClass("Colony")) ||
		ownBuilt(gameState, "CivCentre")[0];
}

function gatherersOf(gameState, type)
{
	return gameState.getOwnUnits().filter(filters.byMetadata(PlayerID, "gather-type", type)).length;
}

function queuedCount(gameState, template)
{
	let count = 0;
	for (const ent of gameState.getOwnTrainingFacilities().values())
		for (const item of ent.trainingQueue() || [])
			if (item.unitTemplate == template)
				count += item.count;
	return count;
}

/**
 * While Petra researches a phase, its research queue gets the income first:
 * without fields the food comes slowly, and the soldiers' queue would
 * otherwise take it all.
 */
export function prioritisePhase(gameState, state)
{
	const manager = gameState.ai.queueManager;
	const phasing = !!gameState.ai.HQ.phasing;
	if (phasing == !!state.phasePriority)
		return;
	state.phasePriority = phasing;
	manager.changePriority("majorTech", phasing ? 1200 : gameState.ai.Config.priorities.majorTech);
}

/**
 * The herd: Stock pens in proportion to the food gatherers (pens are the food
 * dropsites); slaughter animals trained at the pens for the gatherers to
 * butcher; kept animals (milk while alive) up to the herd limit once the
 * economy runs; grown kept animals above the limit slaughtered; part of the
 * herd driven to a Wagon camp, whose aura fattens it.
 */
export function manageHerd(gameState, queues, civ, state)
{
	const herd = civ.herd;
	const HQ = gameState.ai.HQ;
	const foodGatherers = gatherersOf(gameState, "food");
	const pens = gameState.getOwnEntitiesByClass("Corral", true);
	const builtPens = ownBuilt(gameState, "Corral");
	const phase = gameState.currentPhase();

	// Pens: one per pensPerFoodGatherer food gatherers, and one per 12 of
	// population, so that a village whose food gatherers went elsewhere for
	// want of animals gets its pens all the same; at most 3 per phase reached
	// (a pen feeds about four gatherers).
	const wantedPens = Math.min(3 + 3 * phase, Math.max(1, Math.ceil(foodGatherers / herd.pensPerFoodGatherer),
		Math.ceil(gameState.getPopulation() / 12)));
	if (pens.length < wantedPens && !queues.field.hasQueuedUnits() &&
		HQ.canBuild(gameState, "structures/{civ}/corral"))
		queues.field.addPlan(new ConstructionPlan(gameState, "structures/{civ}/corral"));

	const civCode = gameState.getPlayerCiv();
	// Only pens of our own civilisation train our animals (not a captured one).
	const ownPens = builtPens.filter(pen => (pen.trainableEntities(civCode) || []).indexOf(herd.slaughter) != -1);
	if (!ownPens.length)
		return;
	const freePens = ownPens.filter(pen => (pen.trainingQueue() || []).length < 3);
	let food = gameState.getResources().food;

	// Slaughter animals: enough for the food gatherers and the pens. They
	// are ordered directly, not through a queue: each one returns twice its
	// price within a minute, and without them the food gatherers have nothing
	// to gather (and Petra would stop sending any).
	const flock = gameState.getOwnUnits().filter(filters.byType(herd.slaughter)).length +
		queuedCount(gameState, herd.slaughter);
	// Petra sends gatherers to food only where there is food to gather, so the
	// flock is kept up with the pens (one per pen) as well as with the food
	// gatherers: a flock sized on the gatherers alone shrinks with them. A
	// gatherer takes a few minutes to butcher an animal that a pen replaces
	// in 20 s: one standing animal per two food gatherers is enough, and more
	// would hold food that the village needs for workers and soldiers.
	const wantedFlock = Math.min(4 * builtPens.length + 2,
		Math.max(4, Math.ceil(foodGatherers / 2), builtPens.length));
	// The animals the food gatherers need now (one per three) are paid from
	// the stores; the rest of the flock only from food that no queue has
	// set aside. Orders given here bypass Petra's accounts: paid from the
	// whole stores, the batches spent the food saved for the phase, the
	// soldiers and the workers, which then waited for minutes.
	const neededFlock = Math.min(wantedFlock, Math.max(2, Math.ceil(foodGatherers / 3)));
	let spare = gameState.ai.queueManager.getAvailableResources(gameState).food;
	const price = +gameState.getTemplate(herd.slaughter).get("Cost/Resources/food") || 50;
	for (let missing = wantedFlock - flock; missing > 0 && food >= price && freePens.length;)
	{
		const needed = Math.max(0, neededFlock - (wantedFlock - missing));
		// Batches of up to five when the unreserved food allows (each further
		// animal of a batch comes cheaper in time, BatchTimeModifier), else one
		// or two.
		const batch = Math.min(missing, Math.max(Math.min(needed, 2), spare >= 400 ? 5 : Math.min(2, Math.floor(spare / price))),
			Math.floor(food / price));
		if (batch <= 0)
			break;
		freePens.shift().train(civCode, herd.slaughter, batch, { "base": builtPens[0].getMetadata(PlayerID, "base") });
		food -= batch * price;
		spare -= batch * price;
		missing -= batch;
	}

	// Kept animals up to their limits, once the village feeds itself,
	// through the herd queue (neolithic.js): once horses are kept, a horse
	// for two head of cattle, or whenever the cattle herd is full, up to the
	// horses' own limit.
	const now = gameState.ai.elapsedTime;
	if (gameState.getPopulation() >= herd.minPopForHerd)
	{
		const limits = gameState.getEntityLimits();
		const counts = gameState.getEntityCounts();
		const horse = herd.kept[1];
		const cattle = counts.Cattle || 0;
		const horses = counts.Horse || 0;
		const horseRoom = horse && gameState.isResearched(herd.horseTech) && horses < (limits.Horse ?? 0);
		const template = horseRoom && (cattle >= (limits.Cattle ?? Infinity) || 2 * horses < cattle) ? horse : herd.kept[0];
		planKeptAnimal(gameState, queues, template, "Corral");
	}

	// A full herd: grown animals slaughtered one at a time, young ones take their place.
	fullHerdCull(gameState, state);

	// Summer pasture: young animals driven to a Wagon camp.
	if (civ.wagonCamp && now > (state.nextPasture || 0))
	{
		state.nextPasture = now + 45;
		const camp = ownBuilt(gameState, "WagonCamp")[0];
		if (!camp)
			return;
		const pos = camp.position();
		let sent = 0;
		for (const animal of gameState.getOwnUnits().filter(filters.byClass("Kept")).values())
		{
			if (sent >= 4 || !animal.position() || !animal.isIdle() || animal.getMetadata(PlayerID, "slaughter") ||
				animal.resourceSupplyAmount() >= animal.resourceSupplyMax() ||
				SquareVectorDistance(animal.position(), pos) < 40 * 40)
				continue;
			const angle = (animal.id() % 12) * Math.PI / 6;
			animal.move(pos[0] + 28 * Math.cos(angle), pos[1] + 28 * Math.sin(angle));
			++sent;
		}
	}
}

/**
 * Wagons as dropsites. Petra builds a storehouse where gatherers walk too
 * far; the Yamnaya park an Ox wagon there instead, Cucuteni-Trypillia a Work
 * sledge (wagons.class names the class of the vehicle). They are
 * trained for the wood, stone and flint gatherers; each one is parked at the
 * richest cluster of a resource that no dropsite serves yet, and registered
 * with its base as a dropsite so that Petra's gatherers use the supplies
 * around it. A parked wagon leaves when its cluster is exhausted; wagons not
 * parked follow the gatherers as vanilla Petra moves mobile dropsites.
 */
export function manageWagons(gameState, queues, civ, state)
{
	const config = civ.wagons;
	const HQ = gameState.ai.HQ;
	state.registered ??= {};
	const wagons = gameState.getOwnUnits().filter(ent => ent.hasClass(config.class || "Wagon") &&
		!!ent.resourceDropsiteTypes()).toEntityArray();

	// Forget wagons that are gone (killed, or renamed by their promotion to Tilt wagons).
	for (const id in state.registered)
	{
		if (gameState.getEntityById(+id))
			continue;
		HQ.getBaseByID(state.registered[id])?.removeDropsite(gameState, { "id": () => +id });
		delete state.registered[id];
	}

	// Train wagons for the gatherers of wood, stone and flint.
	const gatherers = gatherersOf(gameState, "wood") + gatherersOf(gameState, "stone") + gatherersOf(gameState, "metal");
	const wanted = Math.min(config.max, 1 + Math.floor(gatherers / config.perGatherers));
	const resources = gameState.getResources();
	if (wagons.length + queuedCount(gameState, config.template) < wanted && !queues.dropsites.hasQueuedUnits() &&
		resources.food >= 150 && resources.wood >= 120 && gameState.getTemplate(config.template)?.available(gameState))
	{
		const centre = mainCentre(gameState);
		if (centre)
			queues.dropsites.addPlan(new TrainingPlan(gameState, config.template,
				{ "base": centre.getMetadata(PlayerID, "base"), "trainer": centre.id() }, 1));
	}

	const supplies = {};
	for (const type of ["wood", "stone", "metal"])
		supplies[type] = gameState.getResourceSupplies(type).toEntityArray().filter(ent => ent.position());

	for (const wagon of wagons)
	{
		if (!wagon.position())
			continue;
		const parkedAt = wagon.getMetadata(PlayerID, "parkedAt");
		if (!parkedAt)
			continue;
		const type = wagon.getMetadata(PlayerID, "parkType");
		// Leave when nothing of its resource is left around.
		const left = supplies[type].some(ent => SquareVectorDistance(ent.position(), parkedAt) < 40 * 40);
		const base = HQ.getBaseByID(wagon.getMetadata(PlayerID, "base"));
		if (!left)
		{
			if (state.registered[wagon.id()] !== undefined)
				HQ.getBaseByID(state.registered[wagon.id()])?.removeDropsite(gameState, wagon);
			delete state.registered[wagon.id()];
			wagon.setMetadata(PlayerID, "parkedAt", undefined);
			wagon.setMetadata(PlayerID, "parkType", undefined);
			wagon.setMetadata(PlayerID, "nextMoveToGatherer", gameState.ai.elapsedTime);
			continue;
		}
		const arrived = SquareVectorDistance(wagon.position(), parkedAt) < 12 * 12 || wagon.isIdle();
		if (arrived && state.registered[wagon.id()] === undefined && base)
		{
			base.assignResourceToDropsite(gameState, wagon);
			state.registered[wagon.id()] = base.ID;
		}
		else if (!arrived && wagon.isIdle())
			wagon.move(parkedAt[0], parkedAt[1]);
	}

	// Park one free wagon per turn at the best cluster that no dropsite serves.
	const free = wagons.find(ent => ent.position() && !ent.getMetadata(PlayerID, "parkedAt") &&
		ent.getMetadata(PlayerID, "transport") === undefined);
	if (!free)
		return;
	const spot = bestParking(gameState, supplies, wagons);
	if (!spot)
		return;
	free.setMetadata(PlayerID, "parkedAt", spot.pos);
	free.setMetadata(PlayerID, "parkType", spot.type);
	// Vanilla Petra leaves a mobile dropsite alone until this time.
	free.setMetadata(PlayerID, "nextMoveToGatherer", 1e9);
	free.move(spot.pos[0], spot.pos[1]);
}

/**
 * The richest cluster of wood, stone or flint in reach (own or neutral
 * territory, not enemy), with no dropsite for that resource within 45 m:
 * supplies are binned in 24 m cells and each cell is scored with its
 * neighbours. Types with more gatherers come first. The wagon stands at the
 * cluster's edge on the side of the main centre.
 */
function bestParking(gameState, supplies, wagons)
{
	const centre = mainCentre(gameState);
	if (!centre)
		return undefined;
	const origin = centre.position();
	const territory = gameState.ai.HQ.territoryMap;
	const cell = 24;
	const types = ["wood", "stone", "metal"].sort((a, b) => gatherersOf(gameState, b) - gatherersOf(gameState, a));
	for (const type of types)
	{
		if (!gatherersOf(gameState, type) && type != "wood")
			continue;
		const dropsites = gameState.getOwnStructures().filter(filters.isDropsite(type)).toEntityArray()
			.filter(ent => ent.position()).map(ent => ent.position());
		for (const wagon of wagons)
		{
			const at = wagon.getMetadata(PlayerID, "parkedAt");
			if (at)
				dropsites.push(at);
		}
		const bins = new Map();
		for (const supply of supplies[type])
		{
			const pos = supply.position();
			if (SquareVectorDistance(pos, origin) > 220 * 220)
				continue;
			const owner = territory.getOwner(pos);
			if (owner != 0 && owner != PlayerID)
				continue;
			const key = Math.floor(pos[0] / cell) + "," + Math.floor(pos[1] / cell);
			const bin = bins.get(key) || { "amount": 0, "x": 0, "z": 0, "n": 0 };
			bin.amount += supply.resourceSupplyAmount();
			bin.x += pos[0];
			bin.z += pos[1];
			++bin.n;
			bins.set(key, bin);
		}
		let best;
		let bestScore = 0;
		for (const [key, bin] of bins)
		{
			const [i, j] = key.split(",").map(Number);
			let score = 0;
			for (let di = -1; di <= 1; ++di)
				for (let dj = -1; dj <= 1; ++dj)
					score += bins.get((i + di) + "," + (j + dj))?.amount || 0;
			const pos = [bin.x / bin.n, bin.z / bin.n];
			if (dropsites.some(dp => SquareVectorDistance(dp, pos) < 45 * 45))
				continue;
			// Nearer clusters are worth more: less walking for the wagon and less exposure.
			score /= 1 + Math.sqrt(SquareVectorDistance(pos, origin)) / 100;
			if (score > bestScore)
			{
				bestScore = score;
				best = pos;
			}
		}
		if (!best || bestScore < (type == "wood" ? 800 : 400))
			continue;
		// Stand 8 m out of the cluster, toward the centre.
		const dx = origin[0] - best[0];
		const dz = origin[1] - best[1];
		const length = Math.sqrt(dx * dx + dz * dz) || 1;
		return { "type": type, "pos": [best[0] + 8 * dx / length, best[1] + 8 * dz / length] };
	}
	return undefined;
}

/**
 * A Wagon camp in Phase 2: in own territory only, at least 120 m from every
 * centre, so Petra's expansion (which looks for neutral ground) cannot place
 * it. The spot is searched on rings around the main centre, away from the
 * nearest enemy centre, on ground free for its footprint.
 */
export function buildWagonCamp(gameState, queues, civ, state)
{
	const now = gameState.ai.elapsedTime;
	if (gameState.currentPhase() < 2 || now < (state.wagonCampRetry || 0) ||
		gameState.getOwnEntitiesByClass("WagonCamp", true).hasEntities() || queues.economicBuilding.hasQueuedUnits())
		return;
	const HQ = gameState.ai.HQ;
	if (!HQ.canBuild(gameState, civ.wagonCamp))
		return;
	const centre = mainCentre(gameState);
	if (!centre)
		return;
	state.wagonCampRetry = now + 90;
	const origin = centre.position();
	const template = gameState.getTemplate(civ.wagonCamp);
	const free = createObstructionMap(gameState, 0, template);
	const radius = template.obstructionRadius().max + 2;
	const centres = gameState.getOwnStructures().filter(filters.byClass("CivilCentre")).toEntityArray()
		.filter(ent => ent.position()).map(ent => ent.position());
	const enemies = gameState.getEnemyStructures().filter(filters.byClass("CivCentre")).toEntityArray()
		.filter(ent => ent.position()).map(ent => ent.position());
	let best;
	let bestScore = -Infinity;
	for (let distance = 130; distance <= 175; distance += 9)
		for (let step = 0; step < 24; ++step)
		{
			const angle = step * Math.PI / 12;
			const pos = [origin[0] + distance * Math.cos(angle), origin[1] + distance * Math.sin(angle)];
			if (HQ.territoryMap.getOwner(pos) != PlayerID ||
				centres.some(cc => SquareVectorDistance(cc, pos) < 126 * 126))
				continue;
			let blocked = false;
			for (const [dx, dz] of [[0, 0], [radius, 0], [-radius, 0], [0, radius], [0, -radius]])
				blocked ||= !(free.point([pos[0] + dx, pos[1] + dz]) > 0) ||
					HQ.territoryMap.getOwner([pos[0] + dx, pos[1] + dz]) != PlayerID;
			if (blocked)
				continue;
			const score = enemies.length ? Math.min(...enemies.map(e => SquareVectorDistance(e, pos))) : 0;
			if (score > bestScore)
			{
				bestScore = score;
				best = pos;
			}
		}
	if (!best)
		return;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, civ.wagonCamp,
		{ "base": centre.getMetadata(PlayerID, "base") }, best));
}

/**
 * Kurgans up to the number wanted in each phase (Phase 3 needs two) and the
 * limit, at the edge of the territory, turning around the main centre.
 */
export function buildKurgans(gameState, queues, civ, state)
{
	const config = civ.kurgans;
	const wanted = config.perPhase[gameState.currentPhase() - 1];
	const count = gameState.getOwnEntitiesByClass("Kurgan", true).length;
	if (count >= wanted || queues.economicBuilding.hasQueuedUnits() ||
		gameState.ai.HQ.saveResources || !gameState.ai.HQ.canBuild(gameState, config.template))
		return;
	const limit = gameState.getEntityLimits().Kurgan;
	if (limit !== undefined && count >= limit)
		return;
	const resources = gameState.getResources();
	if (resources.food < 250 || resources.wood < 200 || resources.stone < 100)
		return;
	const centre = mainCentre(gameState);
	if (!centre)
		return;
	const origin = centre.position();
	state.kurganStep = (state.kurganStep || 0) + 1;
	const angle = state.kurganStep * 2.4;
	const radius = 0.7 * (+centre.get("TerritoryInfluence/Radius") || 140);
	const pos = [origin[0] + radius * Math.cos(angle), origin[1] + radius * Math.sin(angle)];
	if (gameState.ai.HQ.territoryMap.getOwner(pos) != PlayerID)
		return;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, config.template,
		{ "base": centre.getMetadata(PlayerID, "base") }, pos));
}

/**
 * The forge early, for a civilisation whose gathering technologies are at its
 * forge (the Yamnaya Smith's hearth: wood and flint): Petra's own rule waits
 * for a Market and a population of popForForge, which comes in Phase 2 or
 * later, so the Phase 1 gathering technologies would wait as long.
 */
export function buildEarlyForge(gameState, queues, civ)
{
	if (gameState.getPopulation() < civ.earlyForge || gameState.getOwnEntitiesByClass("Forge", true).hasEntities() ||
		queues.economicBuilding.hasQueuedUnits() || !gameState.ai.HQ.canBuild(gameState, "structures/{civ}/forge"))
		return;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, "structures/{civ}/forge"));
}

/**
 * Technologies Petra's research manager does not value (housing on wagons,
 * milk, horses, the herd limit, the ditch): one at a time, from its phase and
 * population, and for a milk technology (optional fourth number) from a
 * number of head of Cattle, below which it does not repay its price.
 */
export function researchKeyTechs(gameState, queues, civ)
{
	if (queues.minorTech.hasQueuedUnits() || gameState.ai.HQ.saveResources)
		return;
	const phase = gameState.currentPhase();
	const population = gameState.getPopulation();
	const cattle = gameState.getEntityCounts().Cattle || 0;
	for (const [tech, techPhase, techPopulation, techCattle = 0] of civ.keyTechs)
	{
		if (techPhase > phase || techPopulation > population || techCattle > cattle || gameState.isResearched(tech) ||
			gameState.isResearching(tech) || !gameState.hasResearchers(tech))
			continue;
		queues.minorTech.addPlan(new ResearchPlan(gameState, tech));
		return;
	}
}
