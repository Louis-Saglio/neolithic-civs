import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { isSupplyFull } from "simulation/ai/petra/entityExtend.js";
import { createObstructionMap } from "simulation/ai/petra/mapModule.js";
import { promoteSoldiers } from "simulation/ai/petra/neolithicArmy.js";
import { fightFires } from "simulation/ai/petra/neolithicFire.js";
import { buildEarlyForge, buildKurgans, buildWagonCamp, manageHerd, manageWagons, prioritisePhase,
	researchKeyTechs } from "simulation/ai/petra/neolithicHerders.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";
import { ResearchPlan } from "simulation/ai/petra/queueplanResearch.js";
import { TrainingPlan } from "simulation/ai/petra/queueplanTraining.js";
import { isBreedingPair, manageHunting, outlyingFarmsteads, provisionFields, scaleFieldCap,
	updateLandRoles } from "simulation/ai/petra/neolithicLand.js";
import { ROLE_GUARD_DOG, ROLE_PACK_DOG, isSpecialist, manGates, manageGuardDogs, manageMiners, managePackDogs, manageRiders,
	manageShelterWagons, reclaimSpecialists } from "simulation/ai/petra/neolithicUnits.js";

/**
 * Neolithic civilisations mod: what Petra needs to play the mod's
 * civilisations (the "AI adaptations" of each design in docs/civs/). The rest of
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
	},
	// No field, no storehouse (the Ox wagon), no dock, no tower.
	"yamn": {
		"structures/{civ}/civil_centre": "structures/yamn/civil_centre",
		"structures/{civ}/military_colony": "structures/yamn/wagon_camp",
		"structures/{civ}/house": "structures/yamn/mat_tent",
		"structures/{civ}/farmstead": "structures/yamn/stock_pen",
		"structures/{civ}/corral": "structures/yamn/stock_pen",
		"structures/{civ}/barracks": "structures/yamn/feasting_ground",
		"structures/{civ}/forge": "structures/yamn/smiths_hearth",
		"structures/{civ}/temple": "structures/yamn/kurgan",
		"structures/{civ}/market": "structures/yamn/exchange_ground",
		"structures/{civ}/fortress": "structures/yamn/central_place",
		"structures/{civ}/wonder": "structures/yamn/great_kurgan",
		"units/{civ}/support_trader": "units/yamn/support_trader",
		"units/{civ}/support_healer_b": "units/yamn/support_healer"
	},
	// Every House is a food dropsite, so there is no farmstead role: Petra
	// would build a House as farmstead over and over, since it looks for the
	// class Farmstead. The Neighbourhood Hall is barracks and temple; the
	// Settlement Hall is the market (no market template).
	"tryp": {
		"structures/{civ}/civil_centre": "structures/tryp/settlement_hall",
		"structures/{civ}/house": "structures/tryp/house",
		"structures/{civ}/storehouse": "structures/tryp/work_camp",
		"structures/{civ}/field": "structures/tryp/field",
		"structures/{civ}/corral": "structures/tryp/cattle_pen",
		"structures/{civ}/barracks": "structures/tryp/neighbourhood_hall",
		"structures/{civ}/temple": "structures/tryp/neighbourhood_hall",
		"structures/{civ}/forge": "structures/tryp/kiln",
		"structures/{civ}/fortress": "structures/tryp/plaza_hall",
		"structures/{civ}/dock": "structures/tryp/river_landing",
		"structures/{civ}/wonder": "structures/tryp/great_assembly_house",
		"units/{civ}/support_trader": "units/tryp/support_trader",
		"units/{civ}/support_healer_b": "units/tryp/support_healer"
	},
	// The Pioneer camp is the colony; no fortress, no tower.
	"card": {
		"structures/{civ}/military_colony": "structures/card/pioneer_camp",
		"structures/{civ}/farmstead": "structures/card/storage_pits",
		"structures/{civ}/storehouse": "structures/card/work_camp",
		"structures/{civ}/corral": "structures/card/fold",
		"structures/{civ}/barracks": "structures/card/bowyer",
		"structures/{civ}/forge": "structures/card/knapping_workshop",
		"structures/{civ}/temple": "structures/card/cave_sanctuary",
		"structures/{civ}/market": "structures/card/exchange_ground",
		"structures/{civ}/dock": "structures/card/canoe_landing",
		"units/{civ}/support_trader": "units/card/support_trader",
		"units/{civ}/support_healer_b": "units/card/support_healer"
	}
};

/**
 * What the manager below needs to know of each civilisation.
 *  - upgrades: house template -> [next stage, wood cost, phase required,
 *    technology required (optional)];
 *  - soldierTrainers: classes of the buildings that train citizen soldiers
 *    (the civilisation may have no Barracks);
 *  - houseSoldiers (optional): soldier template -> its slower version trained
 *    in houses, with houseSoldiersPerTrainer houses counted as one trainer
 *    (every rank: the rank technologies make houses train the higher ones);
 *  - houseWorkers (optional): worker template -> its version trained in
 *    houses (after a technology), one to each idle house;
 *  - cattle: the kept animal (it grows and gives milk), trained in buildings
 *    of the class cattleTrainer up to the player's entity limit "Cattle"; the
 *    slaughter animal comes from Petra's own corral logic;
 *  - herdTechs: technologies that improve the kept herd, with the herd size
 *    from which they pay (a number of heads, or "full" when the herd is near
 *    its limit);
 *  - grazeByFields: true when idle kept animals are led to graze beside the
 *    fields (where a manure aura works);
 *  - houseDropsites: true when every House is a food dropsite (first field);
 *  - marketCentre: true when the civic centre is the market (field cap);
 *  - burn (optional): houses upgraded into mounds (the templates, the mound,
 *    how many);
 *  - ditch: the wall set of the enclosure and the length of its pieces;
 *    ditch.ring (optional): a ring round the village instead of a straight
 *    line toward the enemy (buildDitchRing);
 *  - well (optional): a building with a gather aura for the fields around
 *    it, and its deeper upgrade;
 *  - largeField (optional): [template, technology]: the field Petra builds
 *    once the technology is researched (neolithicLand.js);
 *  - phasePopulation (optional): factors of Petra's phase-up populations;
 *  - keyTechs (optional): [technology, phase, population, head of Cattle
 *    (optional)] researched one at a time once phase, population and herd
 *    allow, for technologies Petra's own
 *    research choice would leave out (neolithicHerders.js);
 *  - exclusiveTechs (optional): the two sides of technology pairs whose
 *    sides sit in keyTechs or herdTechs; one side is drawn per game (leftOut);
 *  - herd, wagons, wagonCamp, kurgans, earlyForge: herders without fields whose
 *    dropsites are wagons (neolithicHerders.js); a ditch may name the
 *    technology that unlocks it (ditch.tech); wagons also serve a civilisation
 *    with fields whose mobile dropsite is another vehicle (wagons.class);
 *  - miners, packDogs, shelterWagons, riders: units with a mechanic of their
 *    own, trained and led by neolithicUnits.js (how many by phase);
 *  - moreKept (optional): [template, trainer class] of other kept animals,
 *    each up to the entity limit of its own training category;
 *  - pioneers (optional): secondary centres planted from Phase 1, up to the
 *    player's entity limit of their category (plantPioneers);
 *  - shellfish (optional): food gatherers of that class sent to the shellfish
 *    beds in own territory, so many per bed (gatherShellfish);
 *  - noRushes (optional): no early rush on the enemy's centre (adjustConfig).
 */
/** Petra role (unit metadata) of the Healers the NeolithicManager trains and leads. */
const ROLE_HEALER = "neolithicHealer";

const CIVS = {
	"lbk": {
		"guardDogs": { "template": "units/lbk/herd_dog", "perPhase": [0, 2, 3], "maxExtra": 6 },
		"upgrades": {
			"structures/lbk/longhouse_stage1": ["structures/lbk/longhouse_stage2", 50, 2],
			"structures/lbk/longhouse_stage2": ["structures/lbk/longhouse_stage3", 85, 3]
		},
		"soldierTrainers": ["CivCentre", "Fortress"],
		"houseSoldiers": {
			"units/lbk/infantry_adze_b": "units/lbk/infantry_adze_house",
			"units/lbk/infantry_bow_b": "units/lbk/infantry_bow_house",
			"units/lbk/infantry_adze_a": "units/lbk/infantry_adze_house_a",
			"units/lbk/infantry_bow_a": "units/lbk/infantry_bow_house_a",
			"units/lbk/infantry_adze_e": "units/lbk/infantry_adze_house_e",
			"units/lbk/infantry_bow_e": "units/lbk/infantry_bow_house_e"
		},
		"houseSoldiersPerTrainer": 8,
		// Petra's own choice reads only gather, trade and arrow technologies
		// before Phase 3 (and picks at random after): the fire, territory,
		// weapon and clothing ones come from here, after the Phase 1 economy;
		// so do the first stone and flint tiers, which its choice reached
		// only in Phase 3, after the wood and grain ones.
		"keyTechs": [
			["lbk_wattle_daub", 2, 0],
			["lbk_residual_loam", 2, 0],
			["lbk_adze_rock", 2, 0],
			["lbk_shoe_last_adzes", 2, 0],
			["lbk_elongated_points", 2, 0],
			["lbk_hide_wraps", 2, 80],
			["lbk_boundary_pots", 2, 100],
			["lbk_heavy_adze_heads", 3, 0],
			["lbk_retouched_armatures", 3, 0],
			["lbk_thick_hide_wraps", 3, 0],
			["lbk_v_ditch", 3, 0],
			["lbk_raiding_parties", 3, 150]
		],
		"cattle": "units/lbk/cow",
		"cattleTrainer": "Byre",
		"miners": { "template": "units/lbk/support_flint_miner", "perPhase": [2, 4, 5], "minPop": 25 },
		"packDogs": { "template": "units/lbk/pack_dog", "perPhase": [0, 4, 6] },
		"herdTechs": [["lbk_dairying", 6], ["lbk_neighbourhood_herds", "full"]],
		"well": { "template": "structures/lbk/well", "deep": "structures/lbk/well_deep" },
		"ditch": {
			"ring": { "phase": 3, "margin": 30 },
			"wallSet": "structures/lbk/wallset_ditch",
			"tower": ["structures/lbk/corner_post", 9],
			"long": ["structures/lbk/ditch_long", 36],
			"gate": ["structures/lbk/screened_gate", 36]
		}
	},
	"yamn": {
		"guardDogs": { "template": "units/yamn/herd_dog", "perPhase": [0, 2, 3], "maxExtra": 6 },
		"upgrades": {},
		"soldierTrainers": ["Barracks"],
		"herd": {
			"kept": ["units/yamn/cattle", "units/yamn/horse"],
			"slaughter": "units/yamn/sheep",
			"horseTech": "yamn_horse_keeping",
			"pensPerFoodGatherer": 4,
			"minPopForHerd": 20
		},
		"wagons": { "template": "units/yamn/support_wagon", "perGatherers": 6, "max": 6 },
		"packDogs": { "template": "units/yamn/pack_dog", "perPhase": [0, 4, 6] },
		"shelterWagons": { "template": "units/yamn/support_shelter_wagon", "perPhase": [0, 1, 2], "archers": 4 },
		"riders": { "template": "units/yamn/cavalry_herder", "perPhase": [0, 0, 2] },
		"wagonCamp": "structures/yamn/wagon_camp",
		"kurgans": { "template": "structures/yamn/kurgan", "perPhase": [0, 2, 3] },
		"earlyForge": 20,
		// Petra's own choice takes the wood, fruit, capacity and (from Phase 2)
		// stone and flint ones; Kargaly ore is the Phase 1 stone one. Milk
		// technologies wait for the Cattle that repay them.
		"keyTechs": [
			["yamn_hunting_steppe", 1, 15],
			["yamn_stockbreeding", 1, 20],
			["yamn_mat_tilts", 1, 30],
			["yamn_kargaly_ore", 1, 30],
			["yamn_concave_arrowheads", 1, 35],
			["yamn_milking", 1, 0, 10],
			["yamn_hide_garments", 1, 45],
			["yamn_large_bifaces", 2, 0],
			["yamn_horse_keeping", 2, 0],
			["yamn_tanged_arrowheads", 2, 0],
			["yamn_soured_milk", 2, 0, 20],
			["yamn_drilled_axe_hammers", 2, 0],
			["yamn_layered_hides", 2, 60],
			["yamn_fortification_ditches", 2, 60],
			["yamn_great_herds", 3, 0],
			["yamn_mares_milk", 3, 0]
		],
		"ditch": {
			"ring": { "phase": 3, "around": "structures/yamn/central_place", "min": 55, "margin": 0 },
			"tech": "yamn_fortification_ditches",
			"wallSet": "structures/yamn/wallset_ditch",
			"tower": ["structures/yamn/ditch_end", 6],
			"long": ["structures/yamn/ditch_long", 36],
			"gate": ["structures/yamn/causeway", 24]
		}
	},
	"tryp": {
		"guardDogs": { "template": "units/tryp/herd_dog", "perPhase": [0, 2, 3], "maxExtra": 6 },
		"upgrades": {
			"structures/tryp/house": ["structures/tryp/house_two_storey", 80, 2, "tryp_upper_floors"]
		},
		"keyTechs": [
			["tryp_intensive_cattle", 1, 25],
			["tryp_volhynian_flint", 1, 30],
			["tryp_sandstone_axes", 1, 45],
			["tryp_upper_floors", 2, 0],
			["tryp_manuring", 2, 0],
			["tryp_ox_traction", 2, 0],
			["tryp_ox_ard", 2, 0],
			["tryp_hide_garments", 2, 0],
			["tryp_flint_arrowheads", 2, 0],
			["tryp_clay_platforms", 2, 0],
			["tryp_hearth_care", 2, 80],
			["tryp_neighbourhood_muster", 2, 90],
			["tryp_spear_points", 2, 120],
			["tryp_crucible_casting", 3, 0]
		],
		// Intensive manured plots or extensive ploughed fields (pair_tryp_farming).
		"exclusiveTechs": [["tryp_manuring", "tryp_ox_ard"]],
		"soldierTrainers": ["Barracks", "CivCentre", "Fortress"],
		"cattle": "units/tryp/cattle",
		"cattleTrainer": "Corral",
		"miners": { "template": "units/tryp/support_flint_miner", "perPhase": [2, 4, 5], "minPop": 25 },
		"wagons": { "template": "units/tryp/support_sledge", "class": "Sledge", "perGatherers": 10, "max": 3 },
		"herdTechs": [["tryp_manuring", 4], ["tryp_milking", 6]],
		"grazeByFields": true,
		"largeField": ["structures/tryp/field_large", "tryp_ox_ard"],
		"houseDropsites": true,
		"marketCentre": true,
		// Its housing (Two-storey Houses) and the burning rite come with
		// Phase 2, whose requirement is buildings, not population.
		"phasePopulation": [0.55, 1],
		"burn": {
			"houses": ["structures/tryp/house", "structures/tryp/house_two_storey"],
			"mound": "structures/tryp/burnt_mound",
			"count": 3
		},
		"ditch": {
			"ring": { "phase": 2, "houses": 10, "radius": 120 },
			"wallSet": "structures/tryp/wallset_ditch",
			"tower": ["structures/tryp/ditch_end", 6],
			"long": ["structures/tryp/ditch_long", 36],
			"gate": ["structures/tryp/causeway", 24]
		}
	},
	"card": {
		"guardDogs": { "template": "units/card/herd_dog", "perPhase": [0, 2, 3], "maxExtra": 6 },
		// A Pioneer camp takes root as a Hamlet (stone and flint, no wood).
		"upgrades": {
			"structures/card/pioneer_camp": ["structures/card/civil_centre", 0, 2]
		},
		"soldierTrainers": ["CivCentre", "Barracks"],
		// Family farms: Oval houses train Household women beside the Hamlet.
		"houseWorkers": { "units/card/support_female_citizen": "units/card/support_female_citizen_house" },
		"cattle": "units/card/goat",
		"cattleTrainer": "Fold",
		"moreKept": [["units/card/cattle", "Fold"]],
		"packDogs": { "template": "units/card/pack_dog", "perPhase": [0, 4, 6] },
		"herdTechs": [["card_flocks", 4], ["card_goat_milk", 6], ["card_transhumance", "full"]],
		// Petra's own choice takes the gathering lines (wood, grain, fruit,
		// carry capacity; stone and flint from Phase 2) and the range
		// technologies; these are the ones it leaves out. Its army is mostly
		// Yew bowmen: Trapeze arrowheads rather than Bone and boxwood points.
		"keyTechs": [
			["card_family_farms", 1, 15],
			["card_woven_garments", 2, 0],
			["card_trapeze_arrowheads", 2, 0],
			["card_burnt_daub", 2, 0],
			["card_muster", 2, 80],
			["card_hide_clothing", 3, 0],
			["card_bows_of_standing", 3, 0],
			["card_jasper_points", 3, 0],
			["card_bone_spears", 3, 0],
			["card_travertine_paving", 3, 100]
		],
		"pioneers": { "category": "PioneerCamp", "minPop": 35, "popPerCamp": 15, "resources": ["wood", "metal"] },
		"shellfish": { "class": "FemaleCitizen", "perBed": 3 },
		// A light Phase 1 army (short bows, spears without shields, no line):
		// a rush on the enemy's centre and its arrows lost more than it killed.
		"noRushes": true,
		"ditch": {
			"wallSet": "structures/card/wallset_palisade",
			"tower": ["structures/card/palisade_tower", 3],
			"long": ["structures/card/palisade_long", 14],
			"gate": ["structures/card/palisade_gate", 14]
		}
	}
};

export function isNeolithicCiv(gameState)
{
	return gameState.getPlayerCiv() in CIVS;
}

/**
 * Whether the civilisation lives from its herds without fields: its support
 * workers (Herders) then gather meat better than its soldiers, and Petra's
 * cut of support workers for civilisations without fields does not apply.
 */
export function herdersWithoutFields(gameState)
{
	return !!CIVS[gameState.getPlayerCiv()]?.herd;
}

/**
 * Whether Petra's expansion may plant the military colony: its search looks
 * for neutral ground only, so a colony built in own territory only (the
 * Yamnaya Wagon camp) is placed by the NeolithicManager instead.
 */
export function colonyOnNeutralGround(gameState)
{
	const template = gameState.getTemplate(gameState.applyCiv("structures/{civ}/military_colony"));
	return !template || (template.get("BuildRestrictions/Territory") || "").split(/\s+/).includes("neutral");
}

/**
 * Classes of phase requirements that the NeolithicManager builds itself
 * (Petra's own placement cannot): the Yamnaya Wagon camp.
 */
export function phaseClassPlacedByNeolithic(gameState, cls)
{
	return cls == "WagonCamp" && !!CIVS[gameState.getPlayerCiv()]?.wagonCamp;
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
		return applyCiv.call(this, this.neolithicRoles?.[str] ?? roles[str] ?? str);
	};
	// The list of phases was read at init from the civic centre named
	// "structures/{civ}/civil_centre"; read it again through the roles, for a
	// civilisation whose centre has another name.
	if (roles["structures/{civ}/civil_centre"])
		gameState.init(gameState.sharedScript, undefined, gameState.player);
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
	const trainers = gameState.getOwnStructures().filter(filters.byClasses(civ.soldierTrainers))
		.filter(filters.isBuilt()).length;
	if (!civ.houseSoldiers)
		return trainers;
	const houses = gameState.getOwnStructures().filter(filters.byClass("House")).filter(filters.isBuilt()).length;
	return trainers + Math.floor(houses / civ.houseSoldiersPerTrainer);
}

/**
 * The slower version of a soldier that the civilisation's houses train, or
 * undefined. Petra plans the ordinary soldier; TrainingPlan puts part of a
 * batch in idle houses as this version.
 */
export function houseSoldierVersion(gameState, type)
{
	return CIVS[gameState.getPlayerCiv()]?.houseSoldiers?.[type];
}

/**
 * The version of a worker that the civilisation's houses train (after a
 * technology), or undefined: TrainingPlan gives each idle house one of a
 * batch, the rest going to the centre as one batch.
 */
export function houseWorkerVersion(gameState, type)
{
	return CIVS[gameState.getPlayerCiv()]?.houseWorkers?.[type];
}

/**
 * Whether a template is left out of Petra's choice of unit: the house version
 * of a soldier, or a unit the NeolithicManager trains itself (neolithicUnits.js).
 */
export function isHouseSoldier(gameState, type)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	const houseVersions = Object.values(civ?.houseSoldiers || {}).concat(Object.values(civ?.houseWorkers || {}));
	return houseVersions.indexOf(type) != -1 || isSpecialist(civ, type);
}

/**
 * Own units (in training and planned included) of a soldier at every rank
 * and in its house versions: the template names of the three ranks end in "_b", "_a"
 * and "_e" (a rank technology makes the trainers list a higher rank, so
 * counting the listed template alone misses the soldiers trained before it).
 */
export function rankFamilyCount(gameState, name)
{
	const match = name.match(/^(.*)_[bae]$/);
	const types = match ? ["_b", "_a", "_e"].map(rank => match[1] + rank) : [name];
	const houseSoldiers = CIVS[gameState.getPlayerCiv()]?.houseSoldiers || {};
	let count = types.reduce((sum, type) => sum + gameState.countEntitiesByType(type, true) +
		(houseSoldiers[type] ? gameState.countEntitiesByType(houseSoldiers[type], true) : 0), 0);
	// Also the plans waiting in Petra's queues, not yet in a building's queue.
	const queues = gameState.ai.queueManager?.queues || {};
	for (const queue in queues)
		for (const plan of queues[queue].plans)
			if (plan.category == "unit" && types.indexOf(plan.type) != -1)
				count += plan.number || 0;
	return count;
}

/**
 * Whether a house was ordered to upgrade within the last minute (an upgrade
 * takes 20 to 30 s): a building being upgraded refuses to train, so
 * TrainingPlan gives it no soldier.
 */
export function isUpgradingHouse(gameState, ent)
{
	const ordered = gameState.ai.neolithic?.ordered?.[ent.id()];
	return ordered !== undefined && gameState.ai.elapsedTime - ordered < 60;
}

/**
 * Petra's choice among the soldiers a building can train (headquarters.js,
 * findBestTrainableUnit, sorted best first): it would always train the
 * same one. For the mod's civilisations, when two citizen soldiers fit the
 * request, the second is trained whenever the best one outnumbers it more
 * than twice, so that the roles the design gives each (Dart Throwers beside
 * Bowmen) appear in the army. The champions fitting a request are trained
 * in turn, so that each champion of the design serves (Petra would train
 * only the strongest for its cost); the turn is kept with the
 * NeolithicManager's state.
 */
export function variedSoldier(gameState, units)
{
	if (units.length < 2 || !isNeolithicCiv(gameState))
		return units[0][0];
	const [first, second] = units;
	const count = name => rankFamilyCount(gameState, name);
	if (first[1].hasClass("Champion"))
	{
		const champions = units.filter(unit => unit[1].hasClass("Champion"));
		const state = gameState.ai.neolithic?.units;
		if (!state)
			return first[0];
		state.championTurn = (state.championTurn || 0) + 1;
		return champions[state.championTurn % champions.length][0];
	}
	if (!first[1].hasClass("CitizenSoldier") || !second[1].hasClass("CitizenSoldier"))
		return first[0];
	return count(first[0]) > 2 * (count(second[0]) + 1) ? second[0] : first[0];
}

function mainCentre(gameState)
{
	return gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt())
		.toEntityArray().find(ent => ent.position());
}

/**
 * Whether a food supply is one of our live kept animals (a Cow that grows and
 * gives milk): Petra's hunters never slaughter them (worker.js). Carcasses
 * are fair game.
 */
export function isKeptCattle(gameState, supply)
{
	return supply.owner() == PlayerID && supply.hasClass("Kept") &&
		supply.templateName().indexOf("resource|") == -1 && !supply.getMetadata(PlayerID, "slaughter");
}

/**
 * Runs the civilisation-specific behaviours: grows the houses through their
 * stages, raises cattle up to the herd limit and pigs for slaughter, sends
 * the dogs to hunt and scout, closes the village behind a ditch in the late
 * phase, and puts Bowmen on the bank of threatened gates (manGates).
 */
export function NeolithicManager(Config)
{
	this.Config = Config;
	// Entity ID -> elapsed time of the last upgrade order given to it.
	this.ordered = {};
	this.scoutStep = 0;
	this.ditchOrdered = false;
	this.ditchRetry = 0;
	// Herders (neolithicHerders.js): parked wagons registered as dropsites, retry times.
	this.herders = {};
	// Specialist units (neolithicUnits.js): next raid time, scouting step.
	this.units = {};
	// Fires (neolithicFire.js): building id -> turn of the last call for firefighters.
	this.fireCalls = {};
}

/**
 * Strategy settings for the mod's civilisations, at the start of a game.
 * Petra waits for a population of popPhase2 before researching Phase 2, and
 * for workPhase3 workers before Phase 3. Linear Pottery starts without
 * chickens and its stage-3 Longhouses and secondary trainers come with
 * Phase 2, so it phases up at 70 % of that population; a civilisation's
 * phasePopulation factors replace these. The Yamnaya use Linear Pottery's:
 * at a quarter of the population (minute 6-7) Petra saved for the phase
 * for 7 to 17 minutes, through the opponent's first attacks, with its
 * research queue served first (prioritisePhase).
 */
NeolithicManager.prototype.adjustConfig = function(gameState)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	if (!civ)
		return;
	const [phase2, phase3] = civ.phasePopulation || [0.7, 1];
	// Petra stops training workers in Phase 1 at the population where it
	// starts the phase research; a civilisation that starts it earlier keeps
	// growing up to Linear Pottery's threshold while the phase waits for its
	// buildings and resources (headquarters.js, trainMoreWorkers).
	this.Config.Economy.boomPhase1 = Math.round(this.Config.Economy.popPhase2 * Math.max(phase2, 0.7));
	this.Config.Economy.popPhase2 = Math.round(this.Config.Economy.popPhase2 * phase2);
	this.Config.Economy.workPhase3 = Math.round(this.Config.Economy.workPhase3 * phase3);
	// Petra's rushes (one to three, by personality) go for the enemy's centre.
	if (civ.noRushes)
		gameState.ai.HQ.attackManager.maxRushes = 0;
	// Healers (manageHealers): a small share, like the minor technologies'.
	this.Config.priorities.healer = Math.round(this.Config.priorities.minorTech / 2);
	gameState.ai.queueManager.changePriority("healer", this.Config.priorities.healer);
};

NeolithicManager.prototype.update = function(gameState, queues, events)
{
	const civ = CIVS[gameState.getPlayerCiv()];
	if (!civ)
		return;
	fightFires(gameState, events, this.fireCalls);
	const turn = gameState.ai.playedTurn;
	// Petra caps its fields on a small starting land until it builds a
	// market, where it can barter for food; a civic centre that is the
	// market lifts the cap from the start.
	if (civ.marketCentre && gameState.ai.HQ.maxFields)
		gameState.ai.HQ.maxFields = false;
	scaleFieldCap(gameState, this);
	if (turn % 10 == 2)
	{
		updateLandRoles(gameState, civ);
		outlyingFarmsteads(gameState, queues);
	}
	if (turn % 5 == 3)
		manageHunting(gameState, queues, this.land ??= {});
	if (turn % 5 == 1)
		provisionFields(gameState, queues);
	if (turn % 3 == 0)
		this.upgradeHouses(gameState, civ);
	if (civ.herd || civ.cattle)
		this.herdPriority(gameState);
	if (turn % 4 == 1 && civ.cattle)
	{
		this.manageCattle(gameState, queues, civ);
		for (const [template, cls] of civ.moreKept || [])
			planKeptAnimal(gameState, queues, template, cls);
		if (civ.grazeByFields)
			this.grazeByFields(gameState, civ);
	}
	if (turn % 5 == 4 && civ.houseDropsites)
		this.startFields(gameState, queues);
	if (turn % 10 == 5 && civ.burn)
		this.burnHouses(gameState, civ);
	if (turn % 2 == 0)
		this.manageDogs(gameState);
	if (turn % 10 == 7 && civ.ditch)
		this.buildDitch(gameState, civ);
	if (turn % 4 == 3 && civ.herd)
		manageHerd(gameState, queues, civ, this.herders);
	prioritisePhase(gameState, this.herders);
	if (turn % 10 == 0)
		phaseUpWhenRich(gameState, queues);
	if (turn % 5 == 2 && civ.wagons)
		manageWagons(gameState, queues, civ, this.herders);
	if (turn % 10 == 5 && civ.wagonCamp)
		buildWagonCamp(gameState, queues, civ, this.herders);
	if (turn % 10 == 9 && civ.kurgans)
		buildKurgans(gameState, queues, civ, this.herders);
	if (turn % 10 == 3 && civ.earlyForge)
		buildEarlyForge(gameState, queues, civ);
	if (turn % 7 == 4 && civ.keyTechs)
		researchKeyTechs(gameState, queues, { ...civ, "keyTechs": civ.keyTechs.filter(([tech]) => !this.leftOut(civ, tech)) });
	if (turn % 7 == 6)
		this.researchRankTechs(gameState, queues);
	if (turn % 5 == 2)
		promoteSoldiers(gameState);
	if (turn % 10 == 1)
		this.manageHealers(gameState, queues);
	if (turn % 10 == 4)
		this.manageHeroes(gameState, queues);
	if (turn % 10 == 6 && this.ditchOrdered)
		this.adoptDitch(gameState, civ);
	if (turn % 30 == 11)
		this.buildMonument(gameState, queues);
	if (turn % 10 == 8 && civ.well)
		this.buildWells(gameState, queues, civ);
	reclaimSpecialists(gameState);
	if (turn % 3 == 1 && civ.miners)
		manageMiners(gameState, queues, civ, this.units);
	if (turn % 2 == 1 && civ.packDogs)
		managePackDogs(gameState, queues, civ, this.units);
	if (turn % 2 == 0 && civ.guardDogs)
		manageGuardDogs(gameState, queues, civ, this.units);
	if (turn % 3 == 2 && civ.shelterWagons)
		manageShelterWagons(gameState, queues, civ, this.units);
	if (turn % 4 == 2 && civ.riders)
		manageRiders(gameState, queues, civ, this.units);
	if (turn % 3 == 0 && civ.ditch)
		manGates(gameState, this.units);
	if (turn % 10 == 4 && civ.pioneers)
		this.plantPioneers(gameState, queues, civ);
	if (turn % 6 == 5 && civ.shellfish)
		this.gatherShellfish(gameState, civ);
};

/**
 * Shellfish beds (the Cardial Cockle beds): Petra's gatherers look for food
 * near their dropsites and fields first, and the beds lie on the shore
 * farther out, so they were left alone. Food gatherers of the class that
 * can gather shellfish are sent to the beds in own territory, up to perBed
 * on each; they keep Petra's food role and come back to it when a bed is
 * empty.
 */
NeolithicManager.prototype.gatherShellfish = function(gameState, civ)
{
	const territory = gameState.ai.HQ.territoryMap;
	const beds = gameState.getResourceSupplies("food").toEntityArray().filter(ent =>
		ent.resourceSupplyType()?.specific == "shellfish" && ent.position() &&
		territory.getOwner(ent.position()) == PlayerID && !isSupplyFull(gameState, ent));
	if (!beds.length)
		return;
	const onBeds = new Set(beds.map(bed => bed.id()));
	const gatherers = gameState.getOwnUnits().filter(filters.byClass(civ.shellfish.class)).toEntityArray()
		.filter(ent => ent.position() && ent.getMetadata(PlayerID, "gather-type") == "food" &&
			ent.unitAIState() == "INDIVIDUAL.GATHER.GATHERING" &&
			!onBeds.has(ent.unitAIOrderData()?.[0]?.target));
	for (const bed of beds)
	{
		let missing = civ.shellfish.perBed - bed.resourceSupplyNumGatherers();
		while (missing-- > 0 && gatherers.length)
		{
			let best = 0;
			for (let i = 1; i < gatherers.length; ++i)
				if (SquareVectorDistance(gatherers[i].position(), bed.position()) <
					SquareVectorDistance(gatherers[best].position(), bed.position()))
					best = i;
			const [gatherer] = gatherers.splice(best, 1);
			gatherer.setMetadata(PlayerID, "supply", bed.id());
			gatherer.gather(bed);
		}
	}
};

/**
 * Pioneer camps (Cardial, docs/civs/cardial.md, AI adaptations): Petra plants
 * new centres only from Phase 2 and by population. A civilisation with
 * pioneers plants one from Phase 1, by a source of each resource in turn,
 * once the population reaches minPop plus popPerCamp for each camp standing,
 * up to the player's limit of the category (which grows by phase). In Phase
 * 1, only once Petra has decided to research Phase 2: Petra does not take
 * that decision while a centre waits in its queue (researchManager.js,
 * checkPhase), and a camp planned first delayed the phase by minutes. From
 * Phase 2, while the next phase research waits for its resources, only from
 * a surplus of wood. Petra's placement for a new base (base -1) chooses the
 * spot; the centre queue has a house's weight until the camp is started.
 */
NeolithicManager.prototype.plantPioneers = function(gameState, queues, civ)
{
	const HQ = gameState.ai.HQ;
	// Petra decides a phase-up only while no centre waits in its queue: once
	// it has the workers for the next phase, the camp waits for that decision.
	const phaseDue = gameState.currentPhase() == 2 && !HQ.phasing &&
		HQ.getAccountedWorkers(gameState) > this.Config.Economy.workPhase3;
	const colony = gameState.applyCiv("structures/{civ}/military_colony");
	if (phaseDue && queues.civilCentre.plans.length && queues.civilCentre.plans.every(plan => plan.type == colony))
	{
		queues.civilCentre.empty();
		gameState.ai.queueManager.changePriority("civilCentre", this.Config.priorities.civilCentre);
	}
	if (HQ.saveResources || gameState.currentPhase() == 1 && !HQ.phasing || phaseDue ||
		gameState.currentPhase() > 1 && savingForPhase(gameState) && gameState.getResources().wood < 800 ||
		queues.civilCentre.hasQueuedUnits() ||
		gameState.getOwnFoundations().filter(filters.byClass("CivCentre")).hasEntities())
		return;
	const pioneers = civ.pioneers;
	const limit = gameState.getEntityLimits()[pioneers.category];
	const count = gameState.getEntityCounts()[pioneers.category] || 0;
	if (limit === undefined || count >= limit ||
		gameState.getPopulation() < pioneers.minPop + pioneers.popPerCamp * count ||
		!HQ.canBuild(gameState, "structures/{civ}/military_colony"))
		return;
	const resource = pioneers.resources[count % pioneers.resources.length];
	const plan = new ConstructionPlan(gameState, "structures/{civ}/military_colony", { "base": -1, "resource": resource });
	// Petra's centre queue weighs 1, enough for its rare late expansions only:
	// a house's weight until the camp is started.
	plan.queueToReset = "civilCentre";
	gameState.ai.queueManager.changePriority("civilCentre", this.Config.priorities.house);
	queues.civilCentre.addPlan(plan);
};

/**
 * Soldiers of one type, every rank and house version counted, from which a
 * rank technology is researched.
 */
const RANK_TECH_SOLDIERS = 12;

/**
 * The soldier templates a rank technology swaps in the training lists (its
 * "Trainer/Entities/_string" tokens "old>new", both sides), or none for
 * another technology.
 */
function rankTechTypes(template)
{
	const types = new Set();
	for (const modification of template._template.modifications || [])
		if (modification.value == "Trainer/Entities/_string" && modification.tokens)
			for (const token of modification.tokens.split(/\s+/))
				if (token.indexOf(">") != -1)
					token.split(">").forEach(type => types.add(type));
	return [...types];
}

/**
 * Rank technologies (docs/civs/*.md, section 6): each makes the trainers of
 * one soldier type train it at a higher rank. Petra's research choice does
 * not value them (it reads attack, armour and gather modifications), so one
 * is researched once the army holds RANK_TECH_SOLDIERS of the type it
 * upgrades, the type with the most soldiers first, outside a phase-up. The
 * training plans already queued for the lower rank follow (TrainingPlan,
 * canStart).
 */
NeolithicManager.prototype.researchRankTechs = function(gameState, queues)
{
	if (queues.minorTech.hasQueuedUnits() || gameState.ai.HQ.saveResources || gameState.ai.HQ.phasing)
		return;
	let best;
	let bestCount = RANK_TECH_SOLDIERS - 1;
	for (const [name, template] of gameState.findAvailableTech())
	{
		const types = rankTechTypes(template);
		if (!types.length)
			continue;
		const count = types.reduce((sum, type) => sum + gameState.countEntitiesByType(type, true), 0);
		if (count > bestCount)
		{
			best = name;
			bestCount = count;
		}
	}
	if (best)
		queues.minorTech.addPlan(new ResearchPlan(gameState, best));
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
	// In Phase 3, the ditch (about 200 wood) comes before the upgrades.
	const reserve = phase == 1 ? 300 : phase >= 3 && !this.ditchOrdered ? 450 : 150;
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
		if (upgrade[3] && !gameState.isResearched(upgrade[3]))
			continue;
		if (this.ordered[house.id()] !== undefined && now - this.ordered[house.id()] < 90)
			continue;
		// A building that trains cannot start an upgrade (the order is refused).
		if (house.trainingQueue()?.length)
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
 * Livestock. Cows: trained through the herd queue (planKeptAnimal) at the
 * byres, while the herd is under the player's limit; they stay in the open,
 * giving milk and growing. A Cow costs no population and is worth its price
 * on the hoof from birth; in Phase 1 the workers come first. Once the herd
 * is full, grown Cows are slaughtered one at a time (fullHerdCull) and young
 * ones take their place. Pigs: one Stock pen once the village grows, then
 * Petra's own corral logic trains them and its gatherers slaughter them as
 * any domestic animal; a second pen when the pens are too busy to raise the
 * herd. The herd technologies are researched once the herd is large enough
 * for them to pay.
 */
NeolithicManager.prototype.manageCattle = function(gameState, queues, civ)
{
	const pens = gameState.getOwnEntitiesByClass("Corral", true);
	const limit = gameState.getEntityLimits().Cattle;
	const count = gameState.getEntityCounts().Cattle || 0;
	// Kept animals trained in the pens themselves (not in houses, as the
	// Linear Pottery byres): more pens while they are busy.
	const pensTrainHerd = !!gameState.getTemplate(gameState.applyCiv("structures/{civ}/corral"))?.hasClass(civ.cattleTrainer);
	if (gameState.getPopulation() >= 20 && !queues.corral.hasQueuedUnits() &&
		gameState.ai.HQ.canBuild(gameState, "structures/{civ}/corral") &&
		(!pens.hasEntities() || pensTrainHerd && pens.length < 3 && limit !== undefined &&
			count < limit - 4 && pens.toEntityArray().every(pen => (pen.trainingQueue() || []).length >= 2)))
	{
		queues.corral.addPlan(new ConstructionPlan(gameState, "structures/{civ}/corral"));
		gameState.ai.HQ.needCorral = true;
	}
	if (civ.herdTechs && !queues.minorTech.hasQueuedUnits())
	{
		const available = gameState.findAvailableTech().map(tech => tech[0]);
		const tech = civ.herdTechs.find(([name, from]) => available.indexOf(name) != -1 && !this.leftOut(civ, name) &&
			(from == "full" ? limit >= 20 && count >= 0.8 * limit : count >= from));
		if (tech)
			queues.minorTech.addPlan(new ResearchPlan(gameState, tech[0]));
	}
	fullHerdCull(gameState, this);
	planKeptAnimal(gameState, queues, civ.cattle, civ.cattleTrainer);
};

/**
 * One kept animal at a time is planned in the herd queue (corral), while the
 * herd is under its limit (the entity limit of the animal's training
 * category); one animal per plan, so that each starts as soon
 * as its price is saved. The queue's weight follows the phase
 * (herdPriority); the phase research, whose queue weighs more, is paid
 * first. Food that piles up in the stores (more than 400 beyond the
 * animal's price, often held in the accounts of plans that wait for another
 * resource) trains one directly.
 */
export function planKeptAnimal(gameState, queues, template, cls)
{
	const category = gameState.getTemplate(template)?.trainingCategory() || "Cattle";
	const limit = gameState.getEntityLimits()[category];
	const count = gameState.getEntityCounts()[category] || 0;
	if (limit === undefined || count >= limit)
		return;
	const trainers = keptTrainers(gameState, template, cls);
	if (!trainers.length)
		return;
	const price = +gameState.getTemplate(template).get("Cost/Resources/food") || 150;
	// Not while the phase research waits for its resources: an order given
	// here bypasses Petra's accounts, so it spent the food saved for a
	// phase that costs 500 food whenever the stores reached the price + 400
	// (the Yamnaya saved for Phase 2 for 7 to 17 minutes).
	if (!savingForPhase(gameState) && gameState.getResources().food >= price + 400)
	{
		trainers[0].train(gameState.getPlayerCiv(), template, 1, { "base": trainers[0].getMetadata(PlayerID, "base") });
		return;
	}
	if (!queues.corral.plans.some(plan => plan.template && plan.template.hasClass("Kept")))
		queues.corral.addPlan(new TrainingPlan(gameState, template, { "base": 0 }, 1, 1));
}

/**
 * The herd queue's weight. In Phase 1 a worker repays its price within a
 * minute or two and a kept animal in about six (milk and growth), so the
 * herd gets a quarter of the field queue's weight; from Phase 2 it gets the
 * field queue's (without fields, the herd feeds the village).
 */
NeolithicManager.prototype.herdPriority = function(gameState)
{
	const phase = gameState.currentPhase();
	if (this.herdPhase == phase)
		return;
	this.herdPhase = phase;
	this.Config.priorities.corral = phase == 1 ? Math.round(this.Config.priorities.field / 4) : this.Config.priorities.field;
	gameState.ai.queueManager.changePriority("corral", this.Config.priorities.corral);
};

/**
 * Petra decides its last phase-up on a number of workers (workPhase3, 150
 * on a normal map). Soldiers that cannot work count as workers only while
 * they gather, and a village whose soldiers mostly hunt or wait reached it
 * late or never: the Yamnaya held thousands of stone and flint and the
 * buildings the phase asks for at minute 24-27 with 100-130 workers. The
 * phase is decided as Petra decides it (researchManager.checkPhase) once the
 * workers reach RICH_WORKERS of that number and the stores already hold
 * RICH_STORES times its price.
 */
const RICH_WORKERS = 0.7;
const RICH_STORES = 1.5;

function phaseUpWhenRich(gameState, queues)
{
	const HQ = gameState.ai.HQ;
	const phase = gameState.currentPhase();
	const next = gameState.getPhaseName(phase + 1);
	if (phase != 2 || !next || HQ.phasing || queues.majorTech.hasQueuedUnits() ||
		queues.civilCentre.hasQueuedUnits() || queues.wonder.hasQueuedUnits() ||
		HQ.getAccountedWorkers(gameState) < RICH_WORKERS * gameState.ai.Config.Economy.workPhase3 ||
		!gameState.hasResearchers(next, true))
		return;
	const cost = gameState.getTemplate(next)?.cost() || {};
	const stores = gameState.getResources();
	if (Object.keys(cost).some(type => stores[type] < RICH_STORES * cost[type]))
		return;
	HQ.phasing = phase + 1;
	gameState.ai.queueManager.changePriority("majorTech", gameState.ai.Config.priorities.majorTech);
	queues.majorTech.addPlan(new ResearchPlan(gameState, next, true));
}

/**
 * Whether the phase research is waiting for its resources: Petra then saves
 * for it, and the herd waits.
 */
export function savingForPhase(gameState)
{
	const HQ = gameState.ai.HQ;
	return !!HQ.phasing && !gameState.isResearching(gameState.getPhaseName(HQ.phasing));
}

/**
 * Own built structures of a class that can train a template (a captured
 * building of another civilisation may share the class but not the list),
 * with room in their queue.
 */
export function keptTrainers(gameState, template, cls)
{
	const civ = gameState.getPlayerCiv();
	return gameState.getOwnStructures().filter(filters.byClass(cls)).filter(filters.isBuilt()).toEntityArray()
		.filter(ent => (ent.trainableEntities(civ) || []).indexOf(template) != -1 && (ent.trainingQueue() || []).length < 2);
}

/**
 * A full herd no longer grows: one grown kept animal at a time (every 40 s)
 * is marked for slaughter, so that the gatherers butcher it (twice its
 * price) and a young one takes its place in the herd. Also after a lost
 * battle, when the limit falls under the herd.
 */
export function fullHerdCull(gameState, state)
{
	const limit = gameState.getEntityLimits().Cattle;
	const count = gameState.getEntityCounts().Cattle || 0;
	const now = gameState.ai.elapsedTime;
	if (limit === undefined || count < limit || now < (state.nextCull || 0))
		return;
	const marked = gameState.getOwnUnits().filter(filters.byClass("Kept")).toEntityArray()
		.filter(ent => ent.getMetadata(PlayerID, "slaughter"));
	if (marked.length && count <= limit)
		return;
	// Cattle only: a Horse has a limit of its own, its slaughter frees no place.
	const grown = gameState.getOwnUnits().filter(filters.byClass("Kept")).toEntityArray()
		.find(ent => ent.hasClass("Cattle") && !ent.getMetadata(PlayerID, "slaughter") &&
			ent.resourceSupplyAmount() >= ent.resourceSupplyMax());
	if (!grown)
		return;
	grown.setMetadata(PlayerID, "slaughter", true);
	state.nextCull = now + 40;
}

/**
 * The Herd dog does cavalry's scouting and first hunting: when idle, it
 * kills the nearest huntable wild animal around the base for the
 * gatherers, otherwise it walks a widening circle around the village.
 */
NeolithicManager.prototype.manageDogs = function(gameState)
{
	const dogs = gameState.getOwnUnits().filter(filters.byClass("Dog"))
		.filter(ent => ![ROLE_PACK_DOG, ROLE_GUARD_DOG].includes(ent.getMetadata(PlayerID, "role")));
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
			if (animal.owner() != 0 || !animal.position() || !animal.hasClass("Animal") || isBreedingPair(gameState, animal))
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
 * Ditch and palisade (Phase 3): once the economy can spare it, a
 * straight ditch with a Screened gate in the middle, across the way from
 * the civic centre to the nearest enemy centre, 45 to 90 m out where the
 * ground is free:
 * post, long piece, post, gate, post, long piece, post (shorter when the
 * ground is not free that far). Three workers are
 * sent to dig it; Petra's builders join the foundations as usual.
 */
NeolithicManager.prototype.buildDitch = function(gameState, civ)
{
	if (civ.ditch.ring)
	{
		this.buildDitchRing(gameState, civ);
		return;
	}
	if (this.ditchOrdered || gameState.currentPhase() < 3 || gameState.ai.HQ.saveResources ||
		gameState.ai.elapsedTime < this.ditchRetry || civ.ditch.tech && !gameState.isResearched(civ.ditch.tech))
		return;
	// The whole ditch costs about 200 wood and 100 food: only from a surplus.
	const resources = gameState.getResources();
	if (resources.wood < 600 || resources.food < 400)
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
	// An entity's front is (sin a, cos a) and its width runs along (cos a, -sin a): the
	// pieces lie along the ditch with their front, the side of the ditch, toward the enemy.
	const angle = Math.atan2(forward[0], forward[1]);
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
 * Enclosure round the village (civ.ditch.ring): a ring of ditch pieces, in
 * arcs of four sides with an opening between two arcs, the ditch outward
 * (the pieces' front), as Linear Pottery's interrupted ditches and
 * Cucuteni-Trypillia's causewayed enclosures closed whole settlements
 * (dossiers: LBK 3.5, Trypillia 3.1 and 3.4). It is drawn round the centre
 * given by ring.around (the main centre, or the first building of that
 * template), at ring.radius, or past the houses (ring.margin metres beyond
 * the farthest of the nearest four fifths); one opening in two
 * holds the set's gate piece when the gate is as long as a side's piece. A
 * side whose ground is not free is left out (one more opening). It is
 * ordered once, from ring.phase (and ring.houses Houses), when the stores
 * hold a third more than its price; each arc is one wall order, so that a
 * piece the engine refuses loses only its arc. Petra's builders finish the
 * foundations (adoptDitch).
 */
NeolithicManager.prototype.buildDitchRing = function(gameState, civ)
{
	const ditch = civ.ditch;
	const ring = ditch.ring;
	if (this.ditchOrdered || gameState.currentPhase() < ring.phase || gameState.ai.HQ.saveResources ||
		gameState.ai.elapsedTime < this.ditchRetry || ditch.tech && !gameState.isResearched(ditch.tech))
		return;
	const houses = gameState.getOwnStructures().filter(filters.byClass("House")).filter(filters.isBuilt())
		.toEntityArray().filter(ent => ent.position());
	if (houses.length < (ring.houses || 0))
		return;
	let centre = mainCentre(gameState);
	if (ring.around)
		centre = gameState.getOwnStructures().filter(filters.isBuilt()).toEntityArray()
			.find(ent => ent.position() && ent.templateName() == ring.around);
	if (!centre)
		return;
	const origin = centre.position();
	const distances = houses.map(ent => Math.sqrt(SquareVectorDistance(ent.position(), origin))).sort((a, b) => a - b);
	const reach = ring.around ? 0 : distances[Math.floor(0.8 * (distances.length - 1))] || 0;
	const territory = +gameState.getTemplate(mainCentre(gameState).templateName()).get("TerritoryInfluence/Radius") || 140;
	const radius = ring.radius || Math.max(ring.min || 40, Math.min(reach + ring.margin, 1.1 * territory));
	const side = ditch.tower[1] + ditch.long[1];
	const count = Math.floor(2 * Math.PI * radius / side);
	if (count < 6)
		return;
	const step = 2 * Math.PI / count;
	// The radius at which a chord of the circle is one side long.
	const chordRadius = side / (2 * Math.sin(step / 2));
	const vertex = k => [origin[0] + chordRadius * Math.cos(k * step), origin[1] + chordRadius * Math.sin(k * step)];
	const free = createObstructionMap(gameState, 0, gameState.getTemplate(ditch.long[0]));
	const isFree = (x, z) => free.point([x, z]) > 0;
	const sideFree = k => {
		const [a, b] = [vertex(k), vertex(k + 1)];
		for (let s = 0; s <= 1.001; s += 2 / side)
			for (const across of [-4, 0, 4])
			{
				const out = [Math.cos((k + 0.5) * step), Math.sin((k + 0.5) * step)];
				if (!isFree(a[0] + s * (b[0] - a[0]) + across * out[0], a[1] + s * (b[1] - a[1]) + across * out[1]))
					return false;
			}
		return true;
	};
	// The pieces of side k: its first post and its long piece (or gate), the front outward.
	const sidePieces = (k, template) => {
		const out = [Math.cos((k + 0.5) * step), Math.sin((k + 0.5) * step)];
		const angle = Math.atan2(out[0], out[1]);
		const [a, b] = [vertex(k), vertex(k + 1)];
		const postAngle = Math.atan2(Math.cos(k * step), Math.sin(k * step));
		return [
			{ "template": ditch.tower[0], "x": a[0], "z": a[1], "angle": postAngle },
			{ "template": template, "x": (a[0] + b[0]) / 2, "z": (a[1] + b[1]) / 2, "angle": angle }
		];
	};
	const gateFits = ditch.gate && ditch.gate[1] == ditch.long[1];
	const arcs = [];
	let arc = [];
	let openings = 0;
	const closeArc = k => {
		if (arc.length)
		{
			const end = vertex(k);
			arc.push({ "template": ditch.tower[0], "x": end[0], "z": end[1], "angle": Math.atan2(Math.cos(k * step), Math.sin(k * step)) });
			arcs.push(arc);
		}
		arc = [];
	};
	for (let k = 0; k < count; ++k)
	{
		const opening = k % 5 == 4;
		if (opening && gateFits && openings++ % 2 == 0 && sideFree(k))
		{
			arc.push(...sidePieces(k, ditch.gate[0]));
			continue;
		}
		if (opening || !sideFree(k))
		{
			closeArc(k);
			continue;
		}
		arc.push(...sidePieces(k, ditch.long[0]));
	}
	closeArc(count);
	if (!arcs.length)
	{
		this.ditchRetry = gameState.ai.elapsedTime + 120;
		return;
	}
	// The price of the whole ring, and a third more in the stores.
	const price = {};
	for (const piece of arcs.flat())
	{
		const cost = gameState.getTemplate(piece.template).cost();
		for (const type in cost)
			price[type] = (price[type] || 0) + cost[type];
	}
	const resources = gameState.getResources();
	if (Object.keys(price).some(type => resources[type] < 1.34 * price[type]))
		return;
	const builders = gameState.getOwnUnits().filter(filters.byClass("Worker")).toEntityArray()
		.filter(ent => ent.position() && ent.isBuilder() && [undefined, -1].indexOf(ent.getMetadata(PlayerID, "plan")) != -1)
		.slice(0, 2 * arcs.length).map(ent => ent.id());
	if (builders.length < arcs.length)
		return;
	const wallSet = gameState.getTemplate(ditch.wallSet);
	arcs.forEach((pieces, i) => Engine.PostCommand(PlayerID, {
		"type": "construct-wall",
		"entities": builders.slice(2 * i, 2 * i + 2),
		"pieces": pieces,
		"wallSet": {
			"templates": { "tower": ditch.tower[0], "long": ditch.long[0], "gate": ditch.gate[0] },
			"maxTowerOverlap": +wallSet.get("WallSet/MaxTowerOverlap"),
			"minTowerOverlap": +wallSet.get("WallSet/MinTowerOverlap")
		},
		"autorepair": true,
		"autocontinue": true,
		"queued": false
	}));
	this.ditchOrdered = true;
};

/**
 * Idle kept animals are led to graze beside the nearest field, around it,
 * where their manure aura works.
 */
NeolithicManager.prototype.grazeByFields = function(gameState, civ)
{
	const fields = gameState.getOwnEntitiesByClass("Field", true).filter(filters.isBuilt()).toEntityArray()
		.filter(ent => ent.position());
	if (!fields.length)
		return;
	for (const cow of gameState.getOwnUnits().filter(ent => ent.templateName() == civ.cattle).values())
	{
		if (!cow.position() || !cow.isIdle())
			continue;
		let field;
		let fieldDistance = Infinity;
		for (const candidate of fields)
		{
			const distance = SquareVectorDistance(cow.position(), candidate.position());
			if (distance < fieldDistance)
			{
				fieldDistance = distance;
				field = candidate;
			}
		}
		if (fieldDistance < 18 * 18)
			continue;
		// A spot around the field, spread by the animal's id.
		const angle = cow.id() * 2.4;
		cow.move(field.position()[0] + 14 * Math.cos(angle), field.position()[1] + 14 * Math.sin(angle));
	}
};

/**
 * The first field of a civilisation whose houses are food dropsites. Petra
 * builds its first field only once the food near its dropsites runs low;
 * with every House a dropsite, the berries and fruit trees of the whole
 * village count as near and the first field comes very late. From a
 * population of 15 a field is planned; Petra's own count of fields then
 * takes over.
 */
NeolithicManager.prototype.startFields = function(gameState, queues)
{
	if (gameState.getPopulation() < 15 || queues.field.hasQueuedUnits() ||
		gameState.getOwnStructures().filter(filters.byClass("Field")).hasEntities() ||
		!gameState.ai.HQ.canBuild(gameState, "structures/{civ}/field"))
		return;
	const centre = mainCentre(gameState);
	queues.field.addPlan(new ConstructionPlan(gameState, "structures/{civ}/field",
		{ "favoredBase": centre ? centre.getMetadata(PlayerID, "base") : undefined }));
};

/**
 * The house-burning rite (Phase 3, when wood is no longer short): one
 * House at a time is burnt into a mound, up to the civilisation's count,
 * when wood and 12 places of housing room allow. The House with the most
 * other Houses within 40 m is chosen, since the mound's aura gives each of
 * them +1 population; three mounds open the wonder.
 */
NeolithicManager.prototype.burnHouses = function(gameState, civ)
{
	const burn = civ.burn;
	if (gameState.currentPhase() < 3 || gameState.ai.HQ.saveResources || gameState.ai.HQ.phasing)
		return;
	if (gameState.getResources().wood < 300 || gameState.getPopulationLimit() - gameState.getPopulation() < 12)
		return;
	const structures = gameState.getOwnStructures();
	const mounds = structures.filter(ent => ent.templateName() == burn.mound).length;
	if (mounds >= burn.count)
		return;
	const now = gameState.ai.elapsedTime;
	const houses = structures.filter(filters.isBuilt()).toEntityArray()
		.filter(ent => burn.houses.indexOf(ent.templateName()) != -1 && ent.position());
	if (houses.some(ent => this.ordered[ent.id()] !== undefined && now - this.ordered[ent.id()] < 60))
		return;
	let best;
	let bestNeighbours = -1;
	for (const house of houses)
	{
		if (house.garrisoned()?.length || house.trainingQueue()?.length)
			continue;
		const neighbours = houses.filter(other => other != house &&
			SquareVectorDistance(other.position(), house.position()) < 40 * 40).length;
		if (neighbours > bestNeighbours)
		{
			bestNeighbours = neighbours;
			best = house;
		}
	}
	if (!best)
		return;
	this.ordered[best.id()] = now;
	Engine.PostCommand(PlayerID, {
		"type": "upgrade",
		"entities": [best.id()],
		"template": burn.mound,
		"queued": false
	});
};

/**
 * Healers (Phase 2 and later): one per 15 soldiers, at most 6. Petra trains
 * Healers only to guard a hero in regicide games; these stand by the main
 * centre, where they heal the wounded, and walk with the largest army out
 * on an attack, guarding one of its soldiers.
 */
NeolithicManager.prototype.manageHealers = function(gameState, queues)
{
	if (gameState.currentPhase() < 2)
		return;
	const template = gameState.applyCiv("units/{civ}/support_healer_b");
	const healers = gameState.getOwnUnits().filter(ent => ent.getMetadata(PlayerID, "role") == ROLE_HEALER);
	const soldiers = gameState.getOwnEntitiesByClass("Soldier", true).length;
	const wanted = Math.min(6, Math.floor(soldiers / 15));
	if (healers.length + queues.healer.countQueuedUnits() < wanted && !queues.healer.hasQueuedUnits() &&
		!gameState.ai.HQ.saveResources && gameState.isTemplateAvailable(template) && gameState.findTrainers(template).hasEntities())
		queues.healer.addPlan(new TrainingPlan(gameState, template, { "role": ROLE_HEALER, "base": 0 }, 1, 1));
	if (!healers.hasEntities())
		return;
	// The largest attack under way.
	let army;
	for (const type in gameState.ai.HQ.attackManager.startedAttacks)
		for (const attack of gameState.ai.HQ.attackManager.startedAttacks[type])
			if (attack.unitCollection && (!army || attack.unitCollection.length > army.length))
				army = attack.unitCollection;
	const soldiersOut = army ? army.filter(filters.byClass("Soldier")).toEntityArray().filter(ent => ent.position()) : [];
	const centre = mainCentre(gameState);
	for (const healer of healers.values())
	{
		if (!healer.position() || !healer.isIdle())
			continue;
		if (soldiersOut.length)
			healer.guard(soldiersOut[healer.id() % soldiersOut.length]);
		else if (centre && SquareVectorDistance(healer.position(), centre.position()) > 40 * 40)
			healer.move(centre.position()[0] + 15, centre.position()[1] + 15);
	}
};

/**
 * Heroes: Petra trains a hero only for its third attack and later (a
 * "huge attack"), so the mod's heroes, from Phase 2 or 3, seldom served in
 * a game of normal length. Once one is available, the village holds 50
 * people and the stores hold its price and 300 more of each resource (not
 * while the phase research waits), one hero is planned with the soldiers;
 * the heroes of the design are trained in turn, one alive at a time. Like
 * any soldier without a role, the hero then joins Petra's armies.
 */
NeolithicManager.prototype.manageHeroes = function(gameState, queues)
{
	if (gameState.getPopulation() < 50 || gameState.ai.HQ.saveResources || savingForPhase(gameState) ||
		gameState.getOwnUnits().filter(filters.byClass("Hero")).hasEntities() ||
		Object.values(queues).some(queue => queue.plans.some(plan => plan.category == "unit" && plan.template.hasClass("Hero"))))
		return;
	const heroes = gameState.findTrainableUnits(["Hero"], []);
	if (!heroes.length)
		return;
	this.heroTurn = (this.heroTurn || 0) + 1;
	const [name, template] = heroes[this.heroTurn % heroes.length];
	const cost = template.cost();
	const resources = gameState.getResources();
	for (const res in cost)
		if (resources[res] < cost[res] + 300)
			return;
	queues.citizenSoldier.addPlan(new TrainingPlan(gameState, name, { "base": 0 }, 1, 1));
};

/**
 * Foundations of the ditch are laid by one wall command, outside Petra's
 * bases, so its builders never come to them: each is given to the main
 * centre's base, whose builders then finish it like any foundation.
 */
NeolithicManager.prototype.adoptDitch = function(gameState, civ)
{
	const centre = mainCentre(gameState);
	const base = centre && gameState.ai.HQ.getBaseByID(centre.getMetadata(PlayerID, "base"));
	if (!base)
		return;
	const pieces = [civ.ditch.tower[0], civ.ditch.long[0], civ.ditch.gate[0]];
	for (const foundation of gameState.getOwnFoundations().values())
		if (foundation.getMetadata(PlayerID, "base") === undefined &&
			pieces.indexOf(foundation.templateName().replace(/^foundation\|/, "")) != -1)
			base.assignEntity(gameState, foundation);
};

/**
 * The monument (Petra's wonder role): Petra plans it only near the
 * population cap, and its queue has almost no weight, so it is never built
 * in a game of normal length. In the last phase, once the stores hold half
 * of its price in every resource, it is planned in the queue of economic
 * buildings, which pays for it from then on.
 */
NeolithicManager.prototype.buildMonument = function(gameState, queues)
{
	const HQ = gameState.ai.HQ;
	if (gameState.currentPhase() < 3 || HQ.saveResources || HQ.phasing || queues.economicBuilding.hasQueuedUnits() ||
		gameState.getOwnEntitiesByClass("Wonder", true).hasEntities() || !HQ.canBuild(gameState, "structures/{civ}/wonder"))
		return;
	const template = gameState.getTemplate(gameState.applyCiv("structures/{civ}/wonder"));
	const cost = template.cost();
	const resources = gameState.getResources();
	for (const res in cost)
		if (resources[res] < cost[res] / 2)
			return;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, "structures/{civ}/wonder"));
};

/**
 * Wells among the fields (Phase 2 and later): one per six fields (a field
 * holds one worker; the aura's 30 m reach about six of them), on the
 * middle of a group of fields that no well serves (the aura reaches 30 m;
 * wells stand 60 m apart), then deepened in Phase 3 when wood and stone
 * allow.
 */
NeolithicManager.prototype.buildWells = function(gameState, queues, civ)
{
	const well = civ.well;
	if (gameState.currentPhase() < 2 || gameState.ai.HQ.saveResources || savingForPhase(gameState))
		return;
	const wells = gameState.getOwnStructures().filter(filters.byClass("Well")).toEntityArray().filter(ent => ent.position());
	const resources = gameState.getResources();
	if (well.deep && gameState.currentPhase() >= 3 && resources.wood > 500 && resources.stone > 300)
	{
		const shallow = wells.find(ent => ent.templateName() == well.template && ent.foundationProgress() === undefined &&
			!ent.trainingQueue()?.length);
		const now = gameState.ai.elapsedTime;
		if (shallow && (this.ordered[shallow.id()] === undefined || now - this.ordered[shallow.id()] > 90))
		{
			this.ordered[shallow.id()] = now;
			Engine.PostCommand(PlayerID, { "type": "upgrade", "entities": [shallow.id()], "template": well.deep, "queued": false });
		}
	}
	const fields = gameState.getOwnEntitiesByClass("Field", true).filter(filters.isBuilt()).toEntityArray()
		.filter(ent => ent.position());
	if (wells.length >= Math.floor(fields.length / 6) || queues.economicBuilding.hasQueuedUnits() ||
		resources.wood < 300 || !gameState.ai.HQ.canBuild(gameState, well.template))
		return;
	let best;
	let bestCount = 2;
	for (const field of fields)
	{
		const pos = field.position();
		if (wells.some(ent => SquareVectorDistance(ent.position(), pos) < 60 * 60))
			continue;
		const near = fields.filter(other => SquareVectorDistance(other.position(), pos) < 30 * 30);
		if (near.length <= bestCount)
			continue;
		bestCount = near.length;
		best = [near.reduce((sum, ent) => sum + ent.position()[0], 0) / near.length,
			near.reduce((sum, ent) => sum + ent.position()[1], 0) / near.length, field];
	}
	if (!best)
		return;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, well.template,
		{ "base": best[2].getMetadata(PlayerID, "base") }, [best[0], best[1]]));
};

/**
 * The two sides of a technology pair (exclusiveTechs): Petra draws one side
 * per game and leaves the other out of keyTechs and herdTechs, rather than
 * taking whichever side its lists reach first.
 */
NeolithicManager.prototype.leftOut = function(civ, tech)
{
	const pair = (civ.exclusiveTechs || []).find(techs => techs.indexOf(tech) != -1);
	if (!pair)
		return false;
	this.techChoices ??= {};
	this.techChoices[pair.join(" ")] ??= pickRandom(pair);
	return this.techChoices[pair.join(" ")] != tech;
};

NeolithicManager.prototype.Serialize = function()
{
	return {
		"ordered": this.ordered,
		"scoutStep": this.scoutStep,
		"ditchOrdered": this.ditchOrdered,
		"ditchRetry": this.ditchRetry,
		"herders": this.herders,
		"herdPhase": this.herdPhase,
		"nextCull": this.nextCull,
		"heroTurn": this.heroTurn,
		"units": this.units,
		"fireCalls": this.fireCalls,
		"layout": this.layout,
		"fieldCapScaled": this.fieldCapScaled,
		"land": this.land,
		"techChoices": this.techChoices
	};
};

NeolithicManager.prototype.Deserialize = function(data)
{
	for (const key in data)
		this[key] = data[key];
};
