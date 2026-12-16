/**
 * Fire (docs/civs/cores.md, "Materials and fire"): Petra sets fire to
 * undefended buildings and fights the fires set to its own.
 *
 * Attack. Petra decides building by building whether its soldiers capture or
 * destroy (allowCapture, entityExtend.js); ordered to destroy, a soldier uses
 * his torch where it hurts most (simulation/components/Attack_Fire.js). A
 * building that burns (fire resistance under BURNS_BELOW) with nobody inside
 * is burnt rather than captured; civic centres are still captured (they
 * carry the territory Petra's attacks aim at), and so is a building with
 * people inside, which hold off fire as well as capture.
 *
 * Defence. Petra's defence already sends soldiers against units attacking
 * its buildings in its territory. When one of its buildings is set on fire,
 * the nearest workers garrison it (garrison type "emergency", which Petra's
 * garrison manager keeps inside while an enemy unit is near, then releases),
 * since each person inside fights the fire.
 */

/** A structure whose Fire resistance is below this burns (timber, thatch, clay; not earth or stone). */
const BURNS_BELOW = 50;
/** How far workers come to fight a fire, in metres. */
const FIREFIGHTER_RANGE = 60;
/** Most workers sent into one building at a time. */
const MOST_FIREFIGHTERS = 5;
/** Turns between two calls for firefighters to one building. */
const CALL_EVERY = 6;

/** Whether `target` is a building that fire takes. */
export function burns(target)
{
	const fire = target.get("Resistance/Entity/Damage/Fire");
	return target.hasClass("Structure") && fire !== undefined && +fire < BURNS_BELOW;
}

/**
 * @return {boolean} - Whether `ent` should set fire to `target` rather than capture it.
 */
export function burnRatherThanCapture(gameState, ent, target)
{
	if (!ent.get("Attack/Fire") || !burns(target) || target.hasClass("CivCentre") || target.hasClass("Field"))
		return false;
	return !target.isGarrisonHolder() || !target.garrisoned().length;
}

/**
 * Sends the nearest workers into own buildings that are set on fire.
 * @param {Object} events - Petra's saved events of the turn.
 * @param {Object} calls - building id → turn of the last call (serialised with NeolithicManager).
 */
export function fightFires(gameState, events, calls)
{
	const turn = gameState.ai.playedTurn;
	const garrisonManager = gameState.ai.HQ.garrisonManager;
	for (const id in calls)
		if (turn - calls[id] >= CALL_EVERY)
			delete calls[id];
	for (const evt of events.Attacked || [])
	{
		if (evt.type != "Fire" && evt.type != "Burning")
			continue;
		const holder = gameState.getEntityById(evt.target);
		if (!holder || !gameState.isEntityOwn(holder) || !holder.isGarrisonHolder() || !holder.get("FireFighting") ||
		    !holder.position() || turn - (calls[holder.id()] ?? -Infinity) < CALL_EVERY)
			continue;
		calls[holder.id()] = turn;
		const classes = holder.garrisonableClasses();
		let free = Math.min(MOST_FIREFIGHTERS,
			holder.garrisonMax() - garrisonManager.numberOfGarrisonedSlots(holder));
		if (free <= 0)
			continue;
		const access = holder.position();
		const near = gameState.getOwnUnits().filter(ent => {
			if (!ent.hasClass("Support") || !ent.hasClass("Human") || !ent.position() || !ent.canGarrison() ||
			    (classes && !ent.hasClasses(classes)))
				return false;
			const plan = ent.getMetadata(PlayerID, "plan");
			if (plan == -2 || plan == -3 || ent.getMetadata(PlayerID, "transport") !== undefined)
				return false;
			const dx = ent.position()[0] - access[0];
			const dz = ent.position()[1] - access[1];
			return dx * dx + dz * dz < FIREFIGHTER_RANGE * FIREFIGHTER_RANGE;
		}).toEntityArray();
		const distance = ent => (ent.position()[0] - access[0]) ** 2 + (ent.position()[1] - access[1]) ** 2;
		near.sort((a, b) => distance(a) - distance(b));
		for (const ent of near)
		{
			if (free-- <= 0)
				break;
			garrisonManager.garrison(gameState, ent, holder, garrisonManager.constructor.TYPE_EMERGENCY);
		}
	}
}
