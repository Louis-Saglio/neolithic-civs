import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { isHouseSoldier, isNeolithicCiv, rankFamilyCount } from "simulation/ai/petra/neolithic.js";
import { isBreedingPair } from "simulation/ai/petra/neolithicLand.js";

/**
 * Neolithic civilisations mod: Petra and the mod's soldiers, who work only
 * at the trade of their weapon (docs/civs/cores.md, "Soldiers"). Petra's
 * citizen soldiers gather and build everything; here it learns who can do
 * what, which soldier to train for the work at hand, how many workers to keep
 * beside the soldiers, and when the club soldiers pay.
 */

/** Template name -> whether its Builder list holds an ordinary building (a House or a Field). */
const generalBuilderCache = new Map();

/**
 * Whether Petra may send this unit to any foundation: workers and club
 * soldiers build everything, axe-men only their civilisation's defences
 * (the engine keeps a builder to its list: Builder_Neolithic.js), so Petra
 * leaves those to the workers.
 */
export function isGeneralBuilder(gameState, ent)
{
	if (!ent.isBuilder())
		return false;
	const name = ent.templateName();
	if (!generalBuilderCache.has(name))
	{
		const list = (ent.get("Builder/Entities/_string") || "").replace(/\{civ\}/g, gameState.getPlayerCiv()).split(/\s+/);
		generalBuilderCache.set(name, list.some(template =>
			template && gameState.getTemplate(template)?.hasClasses(["House", "Field"])));
	}
	return generalBuilderCache.get(name);
}

/** Whether the unit's only work is hunting (meat is all it gathers): the bowmen, dart throwers and spearmen. */
export function huntsOnly(ent)
{
	const rates = ent.resourceGatherRates();
	if (!rates)
		return false;
	const types = Object.keys(rates).filter(type => rates[type] > 0);
	return types.length > 0 && types.every(type => type == "food.meat");
}

/** A club soldier: a citizen soldier who gathers every resource (the Clubman, the Staff herder). */
export function isClubSoldier(template)
{
	return template.hasClass("CitizenSoldier") && ["food", "wood", "stone", "metal"].every(type => template.canGather(type));
}

/**
 * Whether the village is rebuilding after a defeat: the population fell
 * below COMEBACK_SHARE of the highest it reached, in the last COMEBACK_TIME
 * seconds. Then club soldiers, who work and fight, are trained first.
 */
const COMEBACK_SHARE = 0.65;
const COMEBACK_TIME = 300;

export function isRebuilding(gameState)
{
	const state = gameState.ai.neolithic?.units;
	if (!state)
		return false;
	const population = gameState.getPopulation();
	const time = gameState.ai.elapsedTime;
	if (!state.peakPopulation || population > state.peakPopulation)
		state.peakPopulation = population;
	if (population < COMEBACK_SHARE * state.peakPopulation && state.peakPopulation >= 30)
	{
		state.rebuildingSince ??= time;
		// Rebuilt once the population is back near its peak: the next defeat counts from here.
		if (time - state.rebuildingSince > COMEBACK_TIME)
		{
			state.peakPopulation = population;
			delete state.rebuildingSince;
			return false;
		}
		return true;
	}
	delete state.rebuildingSince;
	return false;
}

/**
 * Club soldiers fight below an equal cost of other soldiers and work below
 * a worker, so Petra, which values a soldier by strength for its cost, gets
 * them only when they pay: while the village rebuilds after a defeat, or
 * while there is neither the stone nor the flint the other soldiers cost;
 * otherwise a few (two plus an eighth of the citizen soldiers).
 */
export function clubsAsNeeded(gameState, units)
{
	if (!isNeolithicCiv(gameState))
		return units;
	const clubs = units.filter(unit => isClubSoldier(unit[1]));
	if (!clubs.length || clubs.length == units.length)
		return units;
	if (isRebuilding(gameState))
		return clubs;
	const stock = gameState.ai.queueManager.getAvailableResources(gameState);
	if (stock.stone < 30 && stock.metal < 20)
		return units;
	const soldiers = gameState.getOwnEntitiesByClass("CitizenSoldier", true).length;
	const own = clubs.reduce((sum, unit) => sum + rankFamilyCount(gameState, unit[0]), 0);
	if (own < 2 + Math.floor(soldiers / 8))
		return units;
	return units.filter(unit => !isClubSoldier(unit[1]));
}

/** Wild game within this distance of an own food dropsite is within reach of the hunters (metres). */
export const HUNT_REACH = 160;
/** How far from itself a hunting soldier looks for game (metres; Petra: 158). */
export const FAR_HUNT_SEARCH = 260;
/** Wild animals that keep one hunter at work: a herd feeds a hunter or two between births. */
const GAME_PER_HUNTER = 2;

/**
 * Wild animals the hunting soldiers can go for: alive, out of enemy
 * territory, within HUNT_REACH of an own food dropsite, not one of the last
 * pair of a herd (neolithicLand.js). Computed once per turn.
 */
function reachableGame(gameState)
{
	const turn = gameState.ai.playedTurn;
	const cache = gameState.ai.neolithicGame;
	if (cache && cache.turn == turn)
		return cache.count;
	const dropsites = gameState.getOwnDropsites("food").toEntityArray().filter(ent => ent.position());
	const territory = gameState.ai.HQ.territoryMap;
	let count = 0;
	for (const animal of gameState.getHuntableSupplies().values())
	{
		const pos = animal.position();
		if (!pos || animal.owner() != 0 || animal.hasClass("Domestic") || !animal.hasClass("Animal") ||
			[0, PlayerID].indexOf(territory.getOwner(pos)) == -1 || isBreedingPair(gameState, animal))
			continue;
		if (dropsites.some(site => SquareVectorDistance(site.position(), pos) < HUNT_REACH * HUNT_REACH))
			++count;
	}
	gameState.ai.neolithicGame = { "turn": turn, "count": count };
	return count;
}

/** Hunting soldiers that the wild game within reach could still keep at work (may be negative). */
export function huntingRoom(gameState)
{
	const hunters = gameState.getOwnEntitiesByClass("CitizenSoldier", true)
		.filter(filters.byMetadata(PlayerID, "subrole", "hunter")).length;
	return Math.ceil(reachableGame(gameState) / GAME_PER_HUNTER) - hunters;
}

/** Whether Petra is under attack or prepares a rush: then it arms, work or no work. */
function isArming(gameState)
{
	const HQ = gameState.ai.HQ;
	return HQ.defenseManager.armies.length > 0 || HQ.attackManager.upcomingAttacks.Rush?.length > 0;
}

function trainableSoldier(gameState, cls)
{
	return gameState.findTrainableUnits([["CitizenSoldier", cls]], ["Hero"])
		.some(unit => !isHouseSoldier(gameState, unit[0]));
}

/**
 * The class of soldier trained as a worker: one whose weapon does the work
 * the economy needs among the soldiers' trades: wood for the axe-men (class
 * Axeman) while wood is short, hunting for the others (class Ranged) while
 * the wild game within reach could keep one more hunter at work; the club
 * soldiers while the village rebuilds. Null when no soldier would work: a
 * soldier trained then stood idle (20 to 70 per player at minutes 20 to 30),
 * so Petra trains a worker instead. Under attack, or while a rush is
 * prepared, Petra's own choice (undefined): an army, work or no work.
 */
export function workingSoldierClass(gameState)
{
	if (!isNeolithicCiv(gameState))
		return undefined;
	if (isRebuilding(gameState))
		return "Maceman";
	if (isArming(gameState))
		return undefined;
	const needs = gameState.ai.HQ.pickMostNeededResources(gameState);
	const rank = type => needs.findIndex(need => need.type == type);
	const short = type => needs.some(need => need.type == type && need.current < need.wanted);
	const hunt = huntingRoom(gameState) > 0 && trainableSoldier(gameState, "Ranged");
	const wood = short("wood") && trainableSoldier(gameState, "Axeman");
	if (hunt && (!wood || rank("food") < rank("wood")))
		return "Ranged";
	if (wood)
		return "Axeman";
	return soldierCount(gameState, gameState.getOwnUnits()) < guardTarget(gameState) ? undefined : null;
}

/*
 * Tried and left out (tools/matrix.py, 96 games each): idle soldiers posted
 * by the outer fields lost as many farmers as soldiers left at home, and
 * games where one side was overrun rose from 11 to 17-23; hunters without
 * game made available to Petra's attack plans (its idle subrole) gave larger
 * attacks and the same overruns, and Phase 3 by minute 30 in 119 player-games
 * of 192 against 131 without.
 */

/**
 * Soldiers kept whether they work or not: a share of the population, or more
 * to match the enemies' soldiers. With workers only, the Cardial (whose
 * Phase 1 soldiers only hunt) were overrun by the first rushes at minutes 8
 * to 13 in 12 games of 48 (tools/matrix.py); a standing guard sized on the
 * enemy keeps the boom while the enemy does not arm, and arms when he does.
 */
const GUARD_SHARE = 0.2;
const ENEMY_MATCH = 0.8;

function soldierCount(gameState, units)
{
	return units.filter(filters.byClasses(["CitizenSoldier", "Champion"])).length;
}

function guardTarget(gameState)
{
	return Math.max(GUARD_SHARE * gameState.getPopulation(),
		ENEMY_MATCH * soldierCount(gameState, gameState.getEnemyUnits()));
}

/**
 * Share of workers (support units) among the workforce. Soldiers work only
 * at their weapon's trade, so fields and mines need workers: Petra's 0.3
 * leaves the village without farmers. A village at peace booms with workers;
 * one under attack, or preparing an attack, arms. A rebuilding village
 * trains club soldiers, who do both. Soldiers left idle by their trade (no
 * game, no tree near) call for workers whatever happens.
 */
const SUPPORT_BOOM = 0.75;
const SUPPORT_ARMED = 0.55;
const SUPPORT_IDLE = 0.9;
/** Idle soldiers beyond which only workers are worth training as workforce. */
const IDLE_SOLDIERS = 6;

function idleSoldiers(gameState)
{
	return gameState.getOwnEntitiesByClass("CitizenSoldier", true).filter(ent => ent.isIdle()).length;
}

export function neolithicSupportRatio(gameState, ratio)
{
	if (!isNeolithicCiv(gameState))
		return ratio;
	const HQ = gameState.ai.HQ;
	if (isRebuilding(gameState))
		return SUPPORT_ARMED;
	if (idleSoldiers(gameState) > IDLE_SOLDIERS)
		return SUPPORT_IDLE;
	const threatened = HQ.defenseManager.armies.length > 0;
	const arming = HQ.attackManager.upcomingAttacks.Rush?.length > 0;
	return threatened || arming ? SUPPORT_ARMED : SUPPORT_BOOM;
}

/**
 * Paid promotion (the Upgrade a rank technology unlocks on its soldier
 * type, docs/civs/cores.md "Rank technologies"): a promoted soldier fights
 * better but gathers 30 % slower, so Petra promotes only soldiers that do
 * not work: idle ones and those gathered in an attack plan, out of combat.
 * At most PROMOTIONS_PER_CALL each call, only while the stores keep
 * PROMOTION_RESERVE of every resource beyond the price.
 */
const PROMOTIONS_PER_CALL = 4;
const PROMOTION_RESERVE = 300;

export function promoteSoldiers(gameState)
{
	if (!isNeolithicCiv(gameState) || gameState.ai.HQ.saveResources || gameState.ai.HQ.phasing)
		return;
	const stock = gameState.ai.queueManager.getAvailableResources(gameState);
	let promoted = 0;
	for (const ent of gameState.getOwnEntitiesByClass("CitizenSoldier", true).values())
	{
		if (promoted >= PROMOTIONS_PER_CALL)
			break;
		if (!ent.position() || ent.isUpgrading?.())
			continue;
		const state = ent.unitAIState() || "";
		const free = ent.isIdle() || ent.getMetadata(PlayerID, "plan") !== undefined && !state.includes("COMBAT");
		if (!free)
			continue;
		const choices = ent.get("Upgrade");
		if (!choices)
			continue;
		for (const choice of Object.values(choices))
		{
			const techs = (choice.Requirements?.Techs?._string || "").split(/\s+/).filter(tech => tech);
			if (!choice.Entity || techs.some(tech => !gameState.isResearched(tech)))
				continue;
			const cost = choice.Cost || {};
			if (Object.keys(cost).some(type => stock[type] < +cost[type] + PROMOTION_RESERVE))
				continue;
			for (const type in cost)
				stock[type] -= +cost[type];
			Engine.PostCommand(PlayerID, { "type": "upgrade", "entities": [ent.id()], "template": choice.Entity, "queued": false });
			++promoted;
			break;
		}
	}
}
