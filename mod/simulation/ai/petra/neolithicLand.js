import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";

/**
 * Neolithic civilisations mod: how Petra uses the land (docs/DEVELOPER_GUIDE.md,
 * "The AI", Fields).
 *
 * Fields hold one worker (two on a Trypillia Ploughed field), so a village
 * needs many of them and farms ever farther from its centre. Petra already
 * plans one field at a time as its farmers need one, near its food dropsites;
 * here:
 * - the field role becomes the large field once its technology is researched
 *   (largeField of a CIVS entry);
 * - Petra's cap on fields for a small starting land (one or two fields of
 *   five workers until a market) is scaled to the workers a field holds;
 * - a food dropsite (the farmstead role, or the house where houses take
 *   food) is planned among the fields that lie far from every food
 *   dropsite, so that the dropsites follow the fields outward (Petra itself
 *   builds a single farmstead).
 *
 * Deterministic: it reads the game state and orders through Petra's queues.
 */

/** Workers a vanilla field holds: Petra's own field caps count in such fields. */
const VANILLA_FIELD_WORKERS = 5;
/** A field whose centre is farther than this from every food dropsite is far (metres). */
const FAR_FIELD = 50;
/** Far fields that justify a new food dropsite among them. */
const FAR_FIELDS_FOR_DROPSITE = 3;
/** Fields within this distance of a far field count in its group (metres). */
const FIELD_GROUP = 45;

/**
 * Per-player role overrides read by installNeolithicRoles (gameState.applyCiv):
 * the large field once its technology is researched.
 */
export function updateLandRoles(gameState, civ)
{
	if (!civ.largeField)
		return;
	const [template, tech] = civ.largeField;
	if (!gameState.isResearched(tech))
		return;
	gameState.neolithicRoles ??= {};
	gameState.neolithicRoles["structures/{civ}/field"] = template;
}

/**
 * Petra caps its fields at one or two on a small starting land until it has a
 * market; those fields held five workers each. The cap is scaled once to the
 * workers of the civilisation's field.
 */
export function scaleFieldCap(gameState, state)
{
	const HQ = gameState.ai.HQ;
	if (state.fieldCapScaled || typeof HQ.maxFields != "number")
		return;
	const field = gameState.getTemplate(gameState.applyCiv("structures/{civ}/field"));
	const workers = field?.maxGatherers();
	if (!workers)
		return;
	HQ.maxFields = Math.ceil(HQ.maxFields * VANILLA_FIELD_WORKERS / workers);
	state.fieldCapScaled = true;
}

/**
 * Fields for every food gatherer: Petra keeps one or two field foundations
 * at a time, enough when a field held five workers; with one worker a field,
 * its food gatherers waited for fields. While the food gatherers outnumber
 * the places on built fields and foundations, up to MORE_FIELDS more fields
 * are planned at a time. The food gatherers counted are those who farm or
 * wait idle, not those on other food (game, fruit, milk).
 */
const MORE_FIELDS = 3;

export function provisionFields(gameState, queues)
{
	const HQ = gameState.ai.HQ;
	if (!HQ.canBuild(gameState, "structures/{civ}/field") || HQ.saveResources)
		return;
	const template = gameState.getTemplate(gameState.applyCiv("structures/{civ}/field"));
	const perField = template?.maxGatherers();
	if (!perField)
		return;
	const fields = gameState.getOwnEntitiesByClass("Field", true).toEntityArray();
	if (HQ.maxFields && fields.length + queues.field.countQueuedUnits() >= HQ.maxFields)
		return;
	const places = fields.reduce((sum, field) => {
		const name = field.templateName();
		const built = name.startsWith("foundation|") ? gameState.getBuiltTemplate(name) : gameState.getTemplate(name);
		return sum + (built?.maxGatherers() || perField);
	}, 0);
	// Farmers: the food workers who can farm and farm, or wait (idle); those on other food are left out.
	const gatherers = gameState.getOwnUnits().filter(filters.byMetadata(PlayerID, "gather-type", "food"))
		.filter(filters.byMetadata(PlayerID, "role", "worker")).toEntityArray()
		.filter(ent => ent.resourceGatherRates()?.["food.grain"] && (ent.isIdle() ||
			gameState.getEntityById(ent.unitAIOrderData()?.[0]?.target)?.hasClass("Field"))).length;
	const queued = queues.field.countQueuedUnits();
	const wanted = Math.min(MORE_FIELDS, Math.ceil((gatherers - places) / perField)) - queued;
	for (let i = 0; i < wanted; ++i)
		queues.field.addPlan(new ConstructionPlan(gameState, "structures/{civ}/field", { "favoredBase": mainBaseID(gameState) }));
}

function mainBaseID(gameState)
{
	const centre = gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt()).toEntityArray()
		.sort((a, b) => a.id() - b.id())[0];
	return centre?.getMetadata(PlayerID, "base");
}

/**
 * A food dropsite among the far fields: the largest group of built fields
 * whose centres lie farther than FAR_FIELD from every own food dropsite
 * (foundations included) gets one at its middle, one plan at a time.
 */
export function outlyingFarmsteads(gameState, queues)
{
	const role = foodDropsiteRole(gameState);
	if (!role || !gameState.ai.HQ.canBuild(gameState, role) ||
		queues.economicBuilding.hasQueuedUnitsWithClass("DropsiteFood") || gameState.ai.HQ.saveResources ||
		gameState.getOwnFoundations().filter(filters.byClass("DropsiteFood")).hasEntities())
		return;
	const dropsites = gameState.getOwnStructures().toEntityArray().filter(ent => ent.position() &&
		(ent.resourceDropsiteTypes() || []).indexOf("food") != -1);
	const far = gameState.getOwnEntitiesByClass("Field", true).filter(filters.isBuilt()).toEntityArray()
		.filter(field => field.position() && !dropsites.some(site =>
			SquareVectorDistance(site.position(), field.position()) < FAR_FIELD * FAR_FIELD));
	if (far.length < FAR_FIELDS_FOR_DROPSITE)
		return;
	let best;
	for (const field of far)
	{
		const group = far.filter(other => SquareVectorDistance(other.position(), field.position()) < FIELD_GROUP * FIELD_GROUP);
		if (group.length >= FAR_FIELDS_FOR_DROPSITE && (!best || group.length > best.length))
			best = group;
	}
	if (!best)
		return;
	const x = best.reduce((sum, ent) => sum + ent.position()[0], 0) / best.length;
	const z = best.reduce((sum, ent) => sum + ent.position()[1], 0) / best.length;
	queues.economicBuilding.addPlan(new ConstructionPlan(gameState, role,
		{ "base": best[0].getMetadata(PlayerID, "base") }, [x, z]));
}

/**
 * The role of the food dropsite planned among the fields: the farmstead, or
 * the house where houses take food (Cucuteni-Trypillia, no farmstead).
 */
function foodDropsiteRole(gameState)
{
	for (const role of ["structures/{civ}/farmstead", "structures/{civ}/house"])
	{
		const template = gameState.getTemplate(gameState.applyCiv(role));
		if (template && (template.resourceDropsiteTypes() || []).indexOf("food") != -1)
			return role;
	}
	return undefined;
}
