import * as filters from "simulation/ai/common-api/filters.js";
import { SquareVectorDistance } from "simulation/ai/common-api/utils.js";
import { createObstructionMap } from "simulation/ai/petra/mapModule.js";
import { ConstructionPlan } from "simulation/ai/petra/queueplanBuilding.js";

/**
 * Neolithic civilisations mod: villages laid out as their cultures laid them
 * out (docs/DEVELOPER_GUIDE.md, "The AI", Village layouts).
 *
 * Petra puts every building where a heat map of nearby buildings scores best,
 * all turned the same way. For a civilisation listed in LAYOUTS, the
 * buildings of a role are given the next free slot of a plan drawn around
 * the main centre instead; when no slot is free, Petra's own placement takes
 * over, so that the village never stops growing:
 *
 * - Cucuteni-Trypillia: Houses on concentric rings round an empty centre,
 *   their long axes radial and their doors towards the centre, with radial
 *   streets left open (dossier 3.1: "concentric circuits of houses facing at
 *   right angles to the circuit", radial streets, an empty central space;
 *   the gable end fronts the open area). Neighbourhood Halls stand in a
 *   house-free ring corridor between the first two rings, one per sector
 *   between two streets, their long axes along the corridor (dossier 3.3:
 *   assembly houses in the ring corridor at regular intervals, parallel to
 *   the circuits), so that their aura reaches the houses of both rings. The
 *   rings are closer than at the mega-sites: wider ones, and fields placed
 *   between them, cost the AI a tenth of its population at 25 minutes
 *   (tools/matrix.py).
 * - Linear Pottery: Longhouses in rows, side by side with their gables in
 *   line, in wards of four, parallel to the Founders' longhouse (dossier
 *   3.1-3.2: rows of longhouses with aligned gables, wards of two to five
 *   farms, one orientation).
 *
 * A slot is free when the building's rectangle, and a margin round it, is free
 * ground of the territory where it may be built. A slot the engine refused
 * (the plan was started there and nothing stands there a while later) is left
 * out for five minutes. Deterministic: positions and times only.
 */
const LAYOUTS = {
	"tryp": {
		"House": tripolyeHouseSlots,
		"NeighbourhoodHall": tripolyeHallSlots
	},
	"lbk": {
		"House": rowHouseSlots
	}
};

/** Free ground kept round a slot, in metres. */
const MARGIN = 2;
/** How long a refused slot is left out, in seconds. */
const REFUSED_FOR = 300;

let installed = false;

/**
 * Wraps Petra's ConstructionPlan.findGoodPosition once (every AI player of a
 * game shares the module); each call decides from the player's civilisation.
 */
export function installNeolithicLayout()
{
	if (installed)
		return;
	installed = true;
	const findGoodPosition = ConstructionPlan.prototype.findGoodPosition;
	ConstructionPlan.prototype.findGoodPosition = function(gameState)
	{
		if (!this.position && this.template.hasClass("Field") && isLong(this.template))
		{
			const spot = longFieldSpot(gameState, this.template);
			if (spot)
				return spot;
			// No room for it: the ordinary field of the civilisation (Petra would
			// otherwise mark the field unbuildable and build no field for 90 s).
			const ordinary = ordinaryField(gameState);
			if (!ordinary)
				return false;
			this.type = ordinary;
			this.template = gameState.getTemplate(ordinary);
		}
		const layout = LAYOUTS[gameState.getPlayerCiv()];
		if (!layout || this.position || this.template.buildPlacementType() == "shore")
			return findGoodPosition.call(this, gameState);
		const role = Object.keys(layout).find(cls => this.template.hasClass(cls));
		const spot = role && layoutSpot(gameState, this.template, role, layout[role]);
		return spot || findGoodPosition.call(this, gameState);
	};
}

/**
 * The first free slot of a layout, as Petra's placement returns it
 * ({ x, z, angle, base }), or undefined.
 */
function layoutSpot(gameState, template, role, slots)
{
	const centre = startCentre(gameState);
	const size = staticSize(template);
	if (!centre || !size)
		return undefined;
	const state = layoutState(gameState);
	const now = gameState.ai.elapsedTime;
	const name = template.templateName();

	// The slot proposed last time: if nothing of the template stands on it now, the engine refused it.
	if (state.last && state.last.template == name && now - state.last.time > 10)
	{
		const built = gameState.getOwnStructures().filter(filters.byClass(role))
			.toEntityArray().some(ent => ent.position() && SquareVectorDistance(ent.position(), [state.last.x, state.last.z]) < 9);
		if (!built)
			state.refused[state.last.key] = now + REFUSED_FOR;
		state.last = undefined;
	}

	const free = createObstructionMap(gameState, 0, template);
	const HQ = gameState.ai.HQ;
	for (const slot of slots(gameState, centre, size))
	{
		const key = Math.round(slot.x) + "," + Math.round(slot.z);
		if (state.refused[key] > now || !rectangleFree(free, slot.x, slot.z, slot.angle, size.width, size.depth, MARGIN))
			continue;
		const cell = HQ.territoryMap.gamePosToMapPos([slot.x, slot.z]);
		const base = HQ.baseAtIndex(cell[0] + cell[1] * HQ.territoryMap.width);
		if (!base)
			continue;
		state.last = { "key": key, "template": name, "time": now, "x": slot.x, "z": slot.z };
		return { "x": slot.x, "z": slot.z, "angle": slot.angle, "base": base };
	}
	return undefined;
}

function layoutState(gameState)
{
	const manager = gameState.ai.neolithic;
	if (!manager.layout)
		manager.layout = { "refused": {} };
	return manager.layout;
}

/** The first civic centre of the player, which the plans are drawn round. */
function startCentre(gameState)
{
	const centres = gameState.getOwnEntitiesByClass("CivCentre", true).filter(filters.isBuilt())
		.toEntityArray().filter(ent => ent.position());
	return centres.sort((a, b) => a.id() - b.id())[0];
}

function staticSize(template)
{
	const width = +template.get("Obstruction/Static/@width");
	const depth = +template.get("Obstruction/Static/@depth");
	return width && depth ? { "width": width, "depth": depth } : undefined;
}

/**
 * Whether a rectangle of the given width (local x) and depth (local z),
 * turned by angle, and the margin round it, lie on free ground. An entity's
 * local x runs along (cos a, -sin a) and its local z along (sin a, cos a).
 */
function rectangleFree(map, x, z, angle, width, depth, margin)
{
	const across = [Math.cos(angle), -Math.sin(angle)];
	const along = [Math.sin(angle), Math.cos(angle)];
	const halfWidth = width / 2 + margin;
	const halfDepth = depth / 2 + margin;
	for (let a = -halfWidth; a <= halfWidth + 0.01; a += Math.min(2, halfWidth))
		for (let b = -halfDepth; b <= halfDepth + 0.01; b += Math.min(2, halfDepth))
			if (!(map.point([x + a * across[0] + b * along[0], z + a * across[1] + b * along[1]]) > 0))
				return false;
	return true;
}

/**
 * Long fields (the Trypillia Ploughed field, 50 x 22 m). Petra places every
 * building where a disc of its half-diagonal is free (31 m here, 62 m
 * across), always turned 3pi/4: a large field seldom found room among the
 * fields and houses, Petra then built no field at all for 90 s, and the
 * Ploughed field was built in 2 Trypillia games of 16. Here it is laid
 * round the food dropsites like a plough strip: its long side along the
 * circle round a dropsite, or across it, at the nearest distance where its
 * rectangle (and a margin of FIELD_MARGIN) is free ground of a base, the
 * dropsites nearest the main centre first.
 */
const FIELD_MARGIN = 1;
/** Distances from a dropsite tried, and the step along each circle (metres). */
const FIELD_RINGS = [16, 22, 28, 34, 40, 48, 56, 64, 72, 80];
const FIELD_STEP = 8;
/** Food dropsites tried, the nearest to the main centre first. */
const FIELD_DROPSITES = 8;

function isLong(template)
{
	const size = staticSize(template);
	return !!size && Math.max(size.width, size.depth) >= 1.5 * Math.min(size.width, size.depth);
}

/** The civilisation's own field (the field role without the large field's override). */
function ordinaryField(gameState)
{
	const large = gameState.neolithicRoles?.["structures/{civ}/field"];
	if (!large)
		return undefined;
	delete gameState.neolithicRoles["structures/{civ}/field"];
	const ordinary = gameState.applyCiv("structures/{civ}/field");
	gameState.neolithicRoles["structures/{civ}/field"] = large;
	return ordinary != large && gameState.getTemplate(ordinary) ? ordinary : undefined;
}

function longFieldSpot(gameState, template)
{
	const centre = startCentre(gameState);
	const size = staticSize(template);
	if (!centre || !size)
		return undefined;
	const HQ = gameState.ai.HQ;
	const home = centre.position();
	const dropsites = gameState.getOwnStructures().toEntityArray().filter(ent => ent.position() &&
		(ent.resourceDropsiteTypes() || []).indexOf("food") != -1)
		.sort((a, b) => SquareVectorDistance(a.position(), home) - SquareVectorDistance(b.position(), home))
		.slice(0, FIELD_DROPSITES);
	const free = createObstructionMap(gameState, 0, template);
	// The long side along local x when the width is the longer, else along local z.
	const alongX = size.width >= size.depth;
	const angleFor = u => alongX ? Math.atan2(-u[1], u[0]) : Math.atan2(u[0], u[1]);
	let best;
	for (const radius of FIELD_RINGS)
	{
		for (const site of dropsites)
		{
			const origin = site.position();
			const count = Math.ceil(2 * Math.PI * radius / FIELD_STEP);
			for (let i = 0; i < count; ++i)
			{
				const phi = 2 * Math.PI * i / count;
				const radial = [Math.cos(phi), Math.sin(phi)];
				const x = origin[0] + radius * radial[0];
				const z = origin[1] + radius * radial[1];
				if (!(free.point([x, z]) > 0) || HQ.isNearInvadingArmy([x, z]))
					continue;
				for (const u of [[-radial[1], radial[0]], radial])
				{
					const angle = angleFor(u);
					if (!rectangleFree(free, x, z, angle, size.width, size.depth, FIELD_MARGIN))
						continue;
					const cell = HQ.territoryMap.gamePosToMapPos([x, z]);
					const base = HQ.baseAtIndex(cell[0] + cell[1] * HQ.territoryMap.width);
					if (!base)
						continue;
					// Nearest the dropsite first, then the village.
					const score = radius + 0.2 * Math.sqrt(SquareVectorDistance([x, z], home));
					if (!best || score < best.score)
						best = { "x": x, "z": z, "angle": angle, "base": base, "score": score };
				}
			}
		}
		if (best)
			break;
	}
	if (!best)
		return undefined;
	delete best.score;
	return best;
}

/** Direction, in radians, from the centre away from the nearest enemy centre (0 without one). */
function backAngle(gameState, centre)
{
	const origin = centre.position();
	let nearest;
	let distance = Infinity;
	for (const cc of gameState.getEnemyStructures().filter(filters.byClass("CivCentre")).values())
	{
		const d = cc.position() ? SquareVectorDistance(origin, cc.position()) : Infinity;
		if (d < distance)
		{
			distance = d;
			nearest = cc.position();
		}
	}
	return nearest ? Math.atan2(origin[1] - nearest[1], origin[0] - nearest[0]) : 0;
}

/** Angular distance between two angles, in [0, pi]. */
function angleGap(a, b)
{
	const d = Math.abs(a - b) % (2 * Math.PI);
	return d > Math.PI ? 2 * Math.PI - d : d;
}

/**
 * Cucuteni-Trypillia rings: radii of the house rings round the main centre
 * (the inner ends of the first ring's houses leave the centre's yard empty;
 * the first two rings leave a corridor of 19 m between the ends of their
 * houses, where the Neighbourhood Halls stand, 10 m deep), the radius of
 * that corridor, the number of radial streets, and the arc between two
 * houses.
 */
const TRYPILLIA = {
	"rings": [36, 72, 100],
	"corridor": 54,
	"streets": 6,
	"streetWidth": 14,
	"pitch": 11
};

/** The directions of the radial streets: one of them runs straight away from the enemy. */
function streetAngles(back)
{
	const angles = [];
	for (let k = 0; k < TRYPILLIA.streets; ++k)
		angles.push(back + Math.PI / TRYPILLIA.streets + 2 * Math.PI * k / TRYPILLIA.streets);
	return angles;
}

function tripolyeHouseSlots(gameState, centre, size)
{
	const origin = centre.position();
	const back = backAngle(gameState, centre);
	const streets = streetAngles(back);
	const slots = [];
	for (const radius of TRYPILLIA.rings)
	{
		const count = Math.floor(2 * Math.PI * radius / TRYPILLIA.pitch);
		const ring = [];
		for (let i = 0; i < count; ++i)
		{
			const phi = back + 2 * Math.PI * i / count;
			if (streets.some(street => angleGap(phi, street) * radius < (TRYPILLIA.streetWidth + size.width) / 2))
				continue;
			const direction = [Math.cos(phi), Math.sin(phi)];
			ring.push({
				"x": origin[0] + radius * direction[0],
				"z": origin[1] + radius * direction[1],
				// The long axis (local z) radial, the door (the house's +z gable) towards the centre.
				"angle": Math.atan2(-direction[0], -direction[1]),
				"order": angleGap(phi, back)
			});
		}
		// Each ring from the side away from the enemy round to the side facing it.
		slots.push(...ring.sort((a, b) => a.order - b.order));
	}
	return slots;
}

/**
 * Neighbourhood Halls: in the corridor between the first two rings, the
 * long axis along the corridor, one per sector between two streets; from the
 * sector away from the enemy round to the one facing it, each sector from its
 * middle towards the streets (fields often take part of the corridor), never
 * across a street.
 */
function tripolyeHallSlots(gameState, centre, size)
{
	const origin = centre.position();
	const back = backAngle(gameState, centre);
	const radius = TRYPILLIA.corridor;
	const sector = 2 * Math.PI / TRYPILLIA.streets;
	// How far from the middle of a sector a hall may stand, clear of the streets on both sides.
	const room = sector / 2 - (TRYPILLIA.streetWidth + size.depth) / 2 / radius;
	const step = 2 / radius;
	const slots = [];
	for (const street of streetAngles(back))
	{
		const middle = street - sector / 2;
		for (let offset = 0; offset <= room; offset += step)
			for (const phi of offset ? [middle - offset, middle + offset] : [middle])
			{
				const direction = [Math.cos(phi), Math.sin(phi)];
				slots.push({
					"x": origin[0] + radius * direction[0],
					"z": origin[1] + radius * direction[1],
					// The long axis (local z) along the tangent of the corridor.
					"angle": Math.atan2(-direction[1], direction[0]),
					"order": angleGap(middle, back) * 100 + offset
				});
			}
	}
	return slots.sort((a, b) => a.order - b.order);
}

/**
 * Linear Pottery rows: Longhouses side by side at a pitch of 18 m across
 * their axis, in wards of four with a wider gap between wards, the rows of
 * wards 46 m apart along the axis (the gables leave a lane), all parallel
 * to the Founders' longhouse; the nearest slots first.
 */
const ROWS = {
	"pitch": 18,
	"ward": 4,
	"wardGap": 14,
	"rowPitch": 46,
	"first": 26
};

function rowHouseSlots(gameState, centre, size)
{
	const origin = centre.position();
	const angle = centre.angle();
	const along = [Math.sin(angle), Math.cos(angle)];
	const across = [Math.cos(angle), -Math.sin(angle)];
	const slots = [];
	for (let row = -3; row <= 3; ++row)
		for (let k = 0; k < 16; ++k)
			for (const side of [1, -1])
			{
				const v = side * (ROWS.first + k * ROWS.pitch + Math.floor(k / ROWS.ward) * ROWS.wardGap);
				const u = row * ROWS.rowPitch;
				slots.push({
					"x": origin[0] + u * along[0] + v * across[0],
					"z": origin[1] + u * along[1] + v * across[1],
					"angle": angle,
					"order": Math.hypot(u, v * 0.8)
				});
			}
	return slots.sort((a, b) => a.order - b.order);
}
