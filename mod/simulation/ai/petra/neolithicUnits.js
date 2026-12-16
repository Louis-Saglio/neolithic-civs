import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";
import { TrainingPlan } from "simulation/ai/petra/queueplanTraining.js";
import { Worker } from "simulation/ai/petra/worker.js";
import { isBreedingPair } from "simulation/ai/petra/neolithicLand.js";

/**
 * Neolithic civilisations mod: Petra's use of the units with a mechanic of
 * their own (the "AI adaptations" of each design in docs/civs/): Flint
 * miners, Pack dogs, Shelter wagons and Mounted herders. Each is trained
 * here (Petra's own choice of unit never picks them: isSpecialist) and led
 * by a role of its own, out of Petra's workers and armies. The Work sledge is
 * a mobile dropsite parked like the Yamnaya Ox wagons (neolithicHerders.js,
 * manageWagons).
 *
 * The civilisation's entry in CIVS (neolithic.js) names them:
 *  - miners: { template, perPhase: [phase 1, phase 2, phase 3], minPop };
 *  - packDogs: { template, perPhase };
 *  - guardDogs: { template, perPhase }, Herd dogs kept at home as guards, two
 *    more per three enemy dogs seen (at most maxExtra more);
 *  - shelterWagons: { template, perPhase, archers };
 *  - riders: { template, perPhase }.
 */

export const ROLE_MINER = "neolithicMiner";
export const ROLE_PACK_DOG = "neolithicPackDog";
export const ROLE_GUARD_DOG = "neolithicGuardDog";
export const ROLE_SHELTER = "neolithicShelter";
export const ROLE_SHELTERED = "neolithicSheltered";
export const ROLE_RIDER = "neolithicRider";
export const ROLE_GATE = "neolithicGate";

const SPECIALISTS = ["miners", "packDogs", "guardDogs", "shelterWagons", "riders"];

// Petra's garrison manager takes charge of a holder that is attacked; units of
// this garrison type stay inside it (the type of traders on ships), so that
// it does not put the Shelter wagons' archers out.
const GARRISON_KEEP = "trade";

function mainCentre(gameState)
{
	return gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt())
		.toEntityArray().find(ent => ent.position());
}

function byRole(gameState, role)
{
	return gameState.getOwnUnits().filter(filters.byMetadata(PlayerID, "role", role));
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

/** Whether a unit template is one the NeolithicManager trains itself (left out of Petra's choice of unit). */
export function isSpecialist(civ, type)
{
	return !!civ && SPECIALISTS.some(key => civ[key]?.template == type);
}

/** Petra roles (unit metadata) of the units this file leads. */
const OWN_ROLES = [ROLE_MINER, ROLE_PACK_DOG, ROLE_GUARD_DOG, ROLE_SHELTER, ROLE_RIDER];

/**
 * Petra's defence enlists any unit near a fight and leaves it out of every
 * plan afterwards (plan -1), where the next attack plan in preparation takes
 * it and, at the start, makes it a soldier: Pack dogs went to war and were
 * replaced over and over. Each turn, such a unit of a role led here leaves
 * the attack plans still in preparation and comes back to its role.
 */
export function reclaimSpecialists(gameState)
{
	const own = ent => OWN_ROLES.indexOf(ent.getMetadata(PlayerID, "role")) != -1;
	const attackManager = gameState.ai.HQ.attackManager;
	for (const type in attackManager.upcomingAttacks)
		for (const attack of attackManager.upcomingAttacks[type])
			for (const ent of attack.unitCollection.toEntityArray())
				if (own(ent))
					attack.removeUnit(ent, true);
	for (const ent of attackManager.outOfPlan.toEntityArray())
		if (own(ent))
			ent.setMetadata(PlayerID, "plan", undefined);
}

/**
 * Plans one more unit of a specialist kind when fewer than its wanted number
 * (by phase) are alive or queued, the template is available and a trainer
 * stands. Returns the units alive with the role.
 */
function keepNumber(gameState, queue, config, role, extra = {})
{
	const units = byRole(gameState, role);
	const wanted = config.perPhase[Math.min(gameState.currentPhase(), 3) - 1] || 0;
	const template = config.template;
	const planned = queue.plans.some(plan => plan.type == template);
	if (units.length + queuedCount(gameState, template) < wanted && !planned && !gameState.ai.HQ.saveResources &&
		gameState.isTemplateAvailable(template) && gameState.getTemplate(template).available(gameState) &&
		gameState.findTrainers(template).hasEntities())
		queue.addPlan(new TrainingPlan(gameState, template, { "role": role, "base": 0, ...extra }, 1, 1));
	return units;
}

/**
 * Flint miners: a few once the village has grown (Linear Pottery's producer
 * settlements, Trypillia's mines). Each idle miner mines the nearest flint
 * that an own flint dropsite serves (within 60 m), or else stone so served,
 * or else the nearest flint or stone in own territory (he carries it to the
 * nearest dropsite); with none, he waits at the centre. He stays a miner:
 * Petra's workers do not take him. Petra builds a dropsite where its own
 * workers walk too far, and does not count the miners: while they find no
 * flint that a dropsite serves, a flint dropsite is planned by the flint of
 * the territory (minerDropsite).
 */
export function manageMiners(gameState, queues, civ, state)
{
	const config = civ.miners;
	if (gameState.getPopulation() >= config.minPop)
		keepNumber(gameState, queues.villager, config, ROLE_MINER);
	const miners = byRole(gameState, ROLE_MINER).toEntityArray().filter(ent => ent.position() && ent.isIdle());
	if (!miners.length)
		return;
	const territory = gameState.ai.HQ.territoryMap;
	const served = [];
	const own = [];
	for (const type of ["metal", "stone"])
	{
		const dropsites = gameState.getOwnStructures().filter(filters.isDropsite(type)).filter(filters.isBuilt())
			.toEntityArray().filter(ent => ent.position()).map(ent => ent.position());
		const supplies = gameState.getResourceSupplies(type).toEntityArray().filter(supply => {
			const pos = supply.position();
			if (!pos || supply.resourceSupplyAmount() <= 0)
				return false;
			const owner = territory.getOwner(pos);
			return owner == 0 || owner == PlayerID;
		});
		served.push([type, supplies.filter(supply =>
			dropsites.some(dp => SquareVectorDistance(dp, supply.position()) < 60 * 60))]);
		own.push([type, supplies.filter(supply => territory.getOwner(supply.position()) == PlayerID)]);
	}
	if (!served[0][1].length && own[0][1].length)
		minerDropsite(gameState, queues, state);
	for (const [type, supplies] of [...served, ...own])
	{
		if (!supplies.length)
			continue;
		for (let i = miners.length - 1; i >= 0; --i)
		{
			const miner = miners[i];
			let best;
			let bestDistance = Infinity;
			for (const supply of supplies)
			{
				const distance = SquareVectorDistance(miner.position(), supply.position());
				if (distance < bestDistance)
				{
					bestDistance = distance;
					best = supply;
				}
			}
			miner.setMetadata(PlayerID, "gather-type", type);
			miner.gather(best);
			miners.splice(i, 1);
		}
	}
	const centre = mainCentre(gameState);
	for (const miner of miners)
		if (centre && SquareVectorDistance(miner.position(), centre.position()) > 30 * 30)
			miner.move(centre.position()[0] - 10, centre.position()[1] + 10);
}

/**
 * A flint dropsite for the miners, at most one plan every 30 s and none while
 * Petra already plans or builds a dropsite (foundations do not show what they
 * will take, hence the class): the best place of any base for a building that
 * takes flint, as Petra chooses it (findBestDropsiteAndLocation: the Linear
 * Pottery Stone yard, the Trypillia Work camp), if it is worth at least the
 * quality Petra itself accepts when no better place exists (25).
 */
function minerDropsite(gameState, queues, state)
{
	const now = gameState.ai.elapsedTime;
	if (now < (state.minerDropsite || 0) || queues.dropsites.hasQueuedUnits() ||
		gameState.getOwnFoundations().filter(filters.byClass("Storehouse")).hasEntities())
		return;
	state.minerDropsite = now + 30;
	let best;
	for (const base of gameState.ai.HQ.baseManagers())
	{
		if (!base.anchor)
			continue;
		const dp = base.findBestDropsiteAndLocation(gameState, "metal");
		if (dp.templateName && dp.quality > 25 && (!best || dp.quality > best.dp.quality))
			best = { base, dp };
	}
	if (best && gameState.ai.HQ.canBuild(gameState, best.dp.templateName))
		queues.dropsites.addPlan(new ConstructionPlan(gameState, best.dp.templateName,
			{ "base": best.base.ID, "type": "metal" }, best.dp.pos));
}

/**
 * Pack dogs (Phase 2 and later). When fewer than three are idle at home, an
 * idle dog kills the nearest wild game around the village for the gatherers.
 * From three idle dogs, the pack raids: the nearest enemy worker, herd animal
 * or Archer away from his soldiers (at most two enemy soldiers within 30 m),
 * by the shortest way from the village; it keeps biting whatever is near once
 * the prey is dead, and a dog under a third of its health comes home.
 */
export function managePackDogs(gameState, queues, civ, state)
{
	const config = civ.packDogs;
	const dogs = keepNumber(gameState, queues.citizenSoldier, config, ROLE_PACK_DOG).toEntityArray()
		.filter(ent => ent.position() && ent.getMetadata(PlayerID, "plan") === undefined);
	const centre = mainCentre(gameState);
	if (!dogs.length || !centre)
		return;
	const home = centre.position();
	const now = gameState.ai.elapsedTime;
	for (const dog of dogs)
		if (dog.healthLevel() < 0.33 && SquareVectorDistance(dog.position(), home) > 60 * 60 &&
			dog.getMetadata(PlayerID, "raid"))
		{
			dog.setMetadata(PlayerID, "raid", undefined);
			dog.move(home[0], home[1]);
		}
	const idle = dogs.filter(dog => dog.isIdle());
	for (const dog of idle)
		dog.setMetadata(PlayerID, "raid", undefined);

	releaseEscorts(gameState, dogs, now);
	if (idle.length >= 3 && now >= (state.nextRaid || 0))
	{
		const prey = raidTarget(gameState, home);
		if (prey)
		{
			state.nextRaid = now + 45;
			for (const dog of idle)
			{
				dog.setMetadata(PlayerID, "raid", prey.id());
				dog.attack(prey.id(), false);
			}
			escortRaid(gameState, prey, home, now);
			state.raids = (state.raids || 0) + 1;
			return;
		}
	}
	// Hunting: wild game within 150 m of the centre, the last pair of a herd left to breed.
	for (const dog of idle)
	{
		let game;
		let gameDistance = 150 * 150;
		for (const animal of gameState.getHuntableSupplies().values())
		{
			if (animal.owner() != 0 || !animal.position() || !animal.hasClass("Animal") || isBreedingPair(gameState, animal))
				continue;
			const distance = SquareVectorDistance(home, animal.position());
			if (distance < gameDistance)
			{
				gameDistance = distance;
				game = animal;
			}
		}
		if (game)
			dog.attack(game.id(), false);
		else if (SquareVectorDistance(dog.position(), home) > 40 * 40)
			dog.move(home[0] + 12, home[1] - 12);
	}
}

/**
 * Guard dogs (Herd dogs kept at home): a few by phase, and two more for three
 * enemy dogs seen. An idle guard stays by the civic centre; an enemy dog
 * within 90 m of it is attacked by every guard (the Herd dog goes for dogs
 * first, and its bite holds them for the workers' defenders).
 */
export function manageGuardDogs(gameState, queues, civ, state)
{
	const config = civ.guardDogs;
	const enemyDogs = gameState.getEnemyUnits().filter(filters.byClass("Dog")).toEntityArray().filter(ent => ent.position());
	const extra = Math.min(config.maxExtra, Math.floor(2 * enemyDogs.length / 3));
	const wanted = { "template": config.template, "perPhase": config.perPhase.map(n => n ? n + extra : 0) };
	const guards = keepNumber(gameState, queues.citizenSoldier, wanted, ROLE_GUARD_DOG).toEntityArray()
		.filter(ent => ent.position() && ent.getMetadata(PlayerID, "plan") === undefined);
	const centre = mainCentre(gameState);
	if (!guards.length || !centre)
		return;
	const home = centre.position();
	let intruder;
	let intruderDistance = 90 * 90;
	for (const dog of enemyDogs)
	{
		const distance = SquareVectorDistance(home, dog.position());
		if (distance < intruderDistance)
		{
			intruderDistance = distance;
			intruder = dog;
		}
	}
	for (const guard of guards)
		if (intruder && (guard.isIdle() || guard.unitAIOrderData()?.[0]?.target != intruder.id()))
			guard.attack(intruder.id(), false);
		else if (!intruder && guard.isIdle() && SquareVectorDistance(guard.position(), home) > 30 * 30)
			guard.move(home[0] - 12, home[1] + 12);
}

/**
 * Escorts of a dog raid (docs/DESIGN.md: dogs hold, a few spearmen kill):
 * up to RAID_ESCORTS melee soldiers without work (idle, out of any plan and
 * defence army), Spearmen first, the nearest to the village, go for the
 * prey with the dogs. The dogs, faster, catch and hold it; the escorts kill
 * it and what stands by. They have a role of their own while out (out of
 * Petra's workers, armies and attack plans) and come back to work when the
 * dogs are home or after RAID_TIME seconds.
 */
const RAID_ESCORTS = 2;
const RAID_TIME = 90;
export const ROLE_ESCORT = "neolithicEscort";

function escortRaid(gameState, prey, home, now)
{
	const candidates = gameState.getOwnEntitiesByClass("CitizenSoldier", true).toEntityArray().filter(ent =>
		ent.position() && ent.hasClass("Melee") && ent.isIdle() &&
		ent.getMetadata(PlayerID, "role") == Worker.ROLE_WORKER &&
		ent.getMetadata(PlayerID, "PartOfArmy") === undefined &&
		(ent.getMetadata(PlayerID, "plan") === undefined || ent.getMetadata(PlayerID, "plan") == -1))
		.sort((a, b) => (b.hasClass("Spearman") - a.hasClass("Spearman")) ||
			SquareVectorDistance(a.position(), home) - SquareVectorDistance(b.position(), home));
	for (const ent of candidates.slice(0, RAID_ESCORTS))
	{
		ent.setMetadata(PlayerID, "role", ROLE_ESCORT);
		ent.setMetadata(PlayerID, "plan", -2);
		ent.setMetadata(PlayerID, "escortUntil", now + RAID_TIME);
		ent.attack(prey.id(), false);
	}
}

function releaseEscorts(gameState, dogs, now)
{
	const raiding = dogs.some(dog => dog.getMetadata(PlayerID, "raid") !== undefined);
	for (const ent of byRole(gameState, ROLE_ESCORT).values())
	{
		if (raiding && now < ent.getMetadata(PlayerID, "escortUntil") && !ent.isIdle())
			continue;
		ent.setMetadata(PlayerID, "role", Worker.ROLE_WORKER);
		ent.setMetadata(PlayerID, "plan", -1);
		ent.setMetadata(PlayerID, "subrole", undefined);
		ent.setMetadata(PlayerID, "escortUntil", undefined);
		// Home first: a soldier left at the prey's spot stands in the enemy's land.
		const centre = mainCentre(gameState);
		if (centre)
			ent.move(centre.position()[0], centre.position()[1]);
	}
}

function raidTarget(gameState, home)
{
	const enemies = gameState.getEnemyUnits().toEntityArray().filter(ent => ent.position());
	const soldiers = enemies.filter(ent => ent.hasClass("Soldier") && !ent.hasClass("Archer"));
	let best;
	let bestDistance = 400 * 400;
	for (const ent of enemies)
	{
		if (!ent.hasClasses(["Support", "Domestic", "Archer"]) || ent.hasClass("Wagon"))
			continue;
		const pos = ent.position();
		const distance = SquareVectorDistance(home, pos);
		if (distance >= bestDistance)
			continue;
		let guards = 0;
		for (const soldier of soldiers)
			if (SquareVectorDistance(soldier.position(), pos) < 30 * 30 && ++guards > 2)
				break;
		if (guards > 2)
			continue;
		bestDistance = distance;
		best = ent;
	}
	return best;
}

/**
 * Shelter wagons (Yamnaya, Phase 2 and later): each takes in a few Archers
 * taken from the workers, then stands as a mobile defence point beside the
 * largest herd away from the centre (its arrows cover the grazing animals),
 * or follows the largest attack under way. Archers put out (the wagon broken)
 * go back to the workers.
 */
export function manageShelterWagons(gameState, queues, civ, state)
{
	const config = civ.shelterWagons;
	const wagons = keepNumber(gameState, queues.citizenSoldier, config, ROLE_SHELTER).toEntityArray()
		.filter(ent => ent.position());

	// Archers outside: on their way to a wagon, or back to work.
	for (const archer of byRole(gameState, ROLE_SHELTERED).values())
	{
		if (!archer.position())
			continue;
		const wagon = gameState.getEntityById(archer.getMetadata(PlayerID, "shelter"));
		if (wagon && wagon.position() && wagon.canGarrisonInside() && archer.isIdle())
			archer.garrison(wagon);
		else if (!wagon || !wagon.position() || archer.isIdle())
		{
			archer.setMetadata(PlayerID, "role", Worker.ROLE_WORKER);
			archer.setMetadata(PlayerID, "shelter", undefined);
			// Clear only the type given here: an Archer put out of a broken
			// wagon may already be on his way into a building that Petra's
			// defence garrisons (type "protection"), and its garrison manager
			// warns about a unit inside without a type.
			if (archer.getMetadata(PlayerID, "garrisonType") == GARRISON_KEEP)
				archer.setMetadata(PlayerID, "garrisonType", undefined);
		}
	}
	if (!wagons.length)
		return;

	// Fill each wagon up to its number of Archers from the workers nearest to it.
	const sheltered = byRole(gameState, ROLE_SHELTERED).toEntityArray();
	for (const wagon of wagons)
	{
		const crew = sheltered.filter(ent => ent.getMetadata(PlayerID, "shelter") == wagon.id()).length;
		if (crew >= config.archers)
			continue;
		const archers = gameState.getOwnUnits().filter(ent => ent.position() && ent.hasClass("Archer") &&
			ent.hasClass("CitizenSoldier") && ent.getMetadata(PlayerID, "role") == Worker.ROLE_WORKER &&
			ent.getMetadata(PlayerID, "plan") === undefined).toEntityArray()
			.sort((a, b) => SquareVectorDistance(a.position(), wagon.position()) -
				SquareVectorDistance(b.position(), wagon.position()));
		for (const archer of archers.slice(0, config.archers - crew))
		{
			archer.setMetadata(PlayerID, "role", ROLE_SHELTERED);
			archer.setMetadata(PlayerID, "shelter", wagon.id());
			archer.setMetadata(PlayerID, "garrisonType", GARRISON_KEEP);
			archer.garrison(wagon);
		}
	}

	// Where they stand.
	const centre = mainCentre(gameState);
	if (!centre)
		return;
	let army;
	for (const type in gameState.ai.HQ.attackManager.startedAttacks)
		for (const attack of gameState.ai.HQ.attackManager.startedAttacks[type])
			if (attack.unitCollection && (!army || attack.unitCollection.length > army.length))
				army = attack.unitCollection;
	const armyAt = army && centroid(army.toEntityArray().filter(ent => ent.position()).map(ent => ent.position()));
	const herdAt = herdSpot(gameState, centre.position());
	wagons.forEach((wagon, i) => {
		const spot = i == 0 && armyAt ? armyAt : herdAt || [centre.position()[0] - 20, centre.position()[1] + 20];
		if (SquareVectorDistance(wagon.position(), spot) > 25 * 25)
			wagon.move(spot[0] + 6 * i, spot[1]);
	});
}

function centroid(points)
{
	if (!points.length)
		return undefined;
	const sum = points.reduce((s, p) => [s[0] + p[0], s[1] + p[1]], [0, 0]);
	return [sum[0] / points.length, sum[1] / points.length];
}

/** The middle of the largest group of own herd animals grazing more than 30 m from the centre. */
function herdSpot(gameState, home)
{
	const animals = gameState.getOwnUnits().filter(filters.byClass("Domestic")).toEntityArray()
		.map(ent => ent.position()).filter(pos => pos && SquareVectorDistance(pos, home) > 30 * 30);
	const cell = 40;
	const bins = new Map();
	for (const pos of animals)
	{
		const key = Math.floor(pos[0] / cell) + "," + Math.floor(pos[1] / cell);
		const bin = bins.get(key) || [];
		bin.push(pos);
		bins.set(key, bin);
	}
	let best;
	for (const bin of bins.values())
		if (!best || bin.length > best.length)
			best = bin;
	return best && best.length >= 3 ? centroid(best) : undefined;
}

/**
 * Mounted herders (Yamnaya, Phase 3): the first rides out to look at the
 * enemy centres one after another, stopping short of them, and comes back
 * when hurt; the others stay with the largest herd (their aura speeds it).
 */
export function manageRiders(gameState, queues, civ, state)
{
	const riders = keepNumber(gameState, queues.citizenSoldier, civ.riders, ROLE_RIDER).toEntityArray()
		.filter(ent => ent.position());
	const centre = mainCentre(gameState);
	if (!riders.length || !centre)
		return;
	const home = centre.position();
	const herdAt = herdSpot(gameState, home) || home;
	riders.forEach((rider, i) => {
		if (i > 0 || rider.healthLevel() < 0.5)
		{
			if (SquareVectorDistance(rider.position(), herdAt) > 20 * 20)
				rider.move(herdAt[0] + 5, herdAt[1] + 5);
			return;
		}
		if (!rider.isIdle())
			return;
		const targets = gameState.getEnemyStructures().filter(filters.byClass("CivCentre")).toEntityArray()
			.filter(ent => ent.position());
		state.scoutIndex = (state.scoutIndex || 0) + 1;
		if (!targets.length || state.scoutIndex % 2 == 0)
		{
			rider.move(herdAt[0], herdAt[1]);
			return;
		}
		const target = targets[Math.floor(state.scoutIndex / 2) % targets.length].position();
		// Stop 70 m short of the enemy centre, on the way from home.
		const dx = target[0] - home[0];
		const dz = target[1] - home[1];
		const length = Math.max(1, Math.sqrt(dx * dx + dz * dz));
		const reach = Math.max(0, length - 70) / length;
		rider.move(home[0] + dx * reach, home[1] + dz * reach);
		state.scouted = (state.scouted || 0) + 1;
	});
}

// A gate is threatened while enemy units are this close, and released this long after the last one.
const GATE_ALERT = 60;
const GATE_QUIET = 20;
// Bowmen are called from this far to the bank of a threatened gate.
const GATE_CALL = 100;

/**
 * Bowmen on the bank of threatened gates. A gate with turret points (the
 * Screened gate) holds no garrison: ranged infantry stand on its bank and
 * shoot with their own bows. While enemy units are near a gate, the nearest
 * working Archers take its free points; some time after the last enemy has
 * gone, or when the gate is lost, they leave the bank and go back to work.
 */
export function manGates(gameState, state)
{
	const now = gameState.ai.elapsedTime;
	state.gateQuiet = state.gateQuiet || {};
	const gates = gameState.getOwnStructures().filter(filters.byClass("Gate")).filter(filters.isBuilt())
		.toEntityArray().filter(gate => gate.position() && gate.isTurretHolder());
	const crews = new Map();
	for (const archer of byRole(gameState, ROLE_GATE).values())
	{
		const gate = gameState.getEntityById(archer.getMetadata(PlayerID, "gate"));
		if (!gate || !gate.position() || gate.owner() != PlayerID)
		{
			releaseFromGate(archer);
			continue;
		}
		if (!crews.has(gate.id()))
			crews.set(gate.id(), []);
		crews.get(gate.id()).push(archer);
	}
	if (!gates.length)
		return;
	const enemies = gameState.getEnemyUnits().filter(ent => ent.position() && !ent.hasClass("Animal")).toEntityArray();
	for (const gate of gates)
	{
		const pos = gate.position();
		const threatened = enemies.some(ent => SquareVectorDistance(ent.position(), pos) < GATE_ALERT * GATE_ALERT);
		if (threatened)
			state.gateQuiet[gate.id()] = now;
		const crew = crews.get(gate.id()) || [];
		if (!threatened && now - (state.gateQuiet[gate.id()] || 0) > GATE_QUIET)
		{
			if (crew.length)
				Engine.PostCommand(PlayerID, { "type": "leave-turret", "entities": crew.map(ent => ent.id()) });
			crew.forEach(releaseFromGate);
			delete state.gateQuiet[gate.id()];
			continue;
		}
		if (!threatened)
			continue;
		// Crew that went astray (the order failed or was overridden): order again, a few times.
		for (const archer of crew)
		{
			if (!archer.isIdle() || SquareVectorDistance(archer.position(), pos) < 20 * 20)
				continue;
			const tries = (archer.getMetadata(PlayerID, "gateTries") || 0) + 1;
			if (tries > 3)
			{
				releaseFromGate(archer);
				continue;
			}
			archer.setMetadata(PlayerID, "gateTries", tries);
			archer["occupy-turret"](gate);
		}
		const points = Object.keys(gate.get("TurretHolder/TurretPoints") || {}).length;
		if (crew.length >= points)
			continue;
		const archers = gameState.getOwnUnits().filter(ent => ent.position() && ent.hasClasses(["Ranged+Infantry"]) &&
			ent.canOccupyTurret() && ent.getMetadata(PlayerID, "role") == Worker.ROLE_WORKER &&
			(ent.getMetadata(PlayerID, "plan") === undefined || ent.getMetadata(PlayerID, "plan") == -1) &&
			SquareVectorDistance(ent.position(), pos) < GATE_CALL * GATE_CALL).toEntityArray()
			.sort((a, b) => SquareVectorDistance(a.position(), pos) - SquareVectorDistance(b.position(), pos));
		for (const archer of archers.slice(0, points - crew.length))
		{
			// Taken from a defence army if it was in one: the bank is its post now.
			const army = archer.getMetadata(PlayerID, "PartOfArmy");
			if (army !== undefined)
				gameState.ai.HQ.defenseManager.getArmy(army)?.removeOwn(gameState, archer.id());
			archer.setMetadata(PlayerID, "role", ROLE_GATE);
			archer.setMetadata(PlayerID, "gate", gate.id());
			// Out of reach of Petra's defence armies and attacks while on the bank.
			archer.setMetadata(PlayerID, "plan", -2);
			archer["occupy-turret"](gate);
		}
	}
}

function releaseFromGate(archer)
{
	archer.setMetadata(PlayerID, "role", Worker.ROLE_WORKER);
	// Out of any plan, as Petra's garrison manager leaves the units it puts out.
	archer.setMetadata(PlayerID, "plan", -1);
	archer.setMetadata(PlayerID, "gate", undefined);
	archer.setMetadata(PlayerID, "gateTries", undefined);
}
