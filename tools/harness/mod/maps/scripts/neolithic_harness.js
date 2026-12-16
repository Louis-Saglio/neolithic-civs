/**
 * Neolithic harness: every few game minutes, prints the state of each player
 * as one "[NEOLITHIC] {json}" line on stdout (phase, population, entities by
 * template, what the non-soldier units do, the units gathering by resource
 * subtype, soldiers inside enemy territory,
 * combat statistics, what lies around each dropsite and where gatherers
 * drop, the rank technologies and the soldiers trained at a higher rank);
 * ends the
 * game after the set number of minutes. With "validate", it first creates
 * one entity of every listed template for player 1 and loads every
 * technology and aura and researches the mod's technologies, so that schema,
 * missing-file and modification errors of the whole mod show in one run (on a grid around the map centre; in a visual run they stay on the map). Settings: simulation/data/neolithic_harness.json
 * (written by tools/run.py).
 */
Trigger.prototype.NeolithicHarnessPlayerState = function(player)
{
	const cmpPlayer = QueryPlayerIDInterface(player);
	const cmpTechnologyManager = QueryPlayerIDInterface(player, IID_TechnologyManager);
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const cmpTerritoryManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TerritoryManager);
	const counts = {};
	const usage = {};
	let soldiers = 0;
	let soldiersIdle = 0;
	let soldiersInEnemyTerritory = 0;
	// Live kept animals (Cows): how many, the food they carry, the milk they give per second.
	const herd = { "head": 0, "onHoof": 0, "milkPerSecond": 0 };
	// Built dropsites and units gathering, for the dropsite summary below.
	const dropsites = [];
	const gatherers = [];
	// Units of every kind gathering, by the resource subtype they last carried.
	const gatheringBy = {};
	for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
	{
		const template = cmpTemplateManager.GetCurrentTemplateName(entity);
		if (!template)
			continue;
		if (template.startsWith("foundation|"))
		{
			const name = "foundation|" + template.replace(/^.*\|/, "");
			counts[name] = (counts[name] || 0) + 1;
			continue;
		}
		// Other filtered templates (mirages of the fog of war, previews) are not real entities.
		if (template.indexOf("|") != -1)
			continue;
		const name = template;
		counts[name] = (counts[name] || 0) + 1;
		const cmpIdentity = Engine.QueryInterface(entity, IID_Identity);
		const cmpPlace = Engine.QueryInterface(entity, IID_Position);
		const cmpDropsite = Engine.QueryInterface(entity, IID_ResourceDropsite);
		if (cmpDropsite && cmpPlace?.IsInWorld())
			dropsites.push({ "name": name, "dropsite": cmpDropsite, "at": cmpPlace.GetPosition2D() });
		const gathering = Engine.QueryInterface(entity, IID_UnitAI)?.GetCurrentState()?.startsWith("INDIVIDUAL.GATHER");
		const lastCarried = gathering && Engine.QueryInterface(entity, IID_ResourceGatherer)?.GetLastCarriedType();
		if (lastCarried && cmpPlace?.IsInWorld())
			gatherers.push({ "name": name, "type": lastCarried.generic, "at": cmpPlace.GetPosition2D() });
		if (lastCarried)
		{
			const key = lastCarried.generic + "." + lastCarried.specific;
			gatheringBy[key] = (gatheringBy[key] || 0) + 1;
		}
		// What the units other than citizen soldiers and animals do (specialists, dogs, wagons, riders):
		// their order states, the resource they last carried, the units inside a holder that moves.
		const cmpUnitAI = Engine.QueryInterface(entity, IID_UnitAI);
		if (cmpUnitAI && !cmpIdentity?.HasClass("CitizenSoldier") && !cmpIdentity?.HasClass("Animal"))
		{
			usage[name] ??= {};
			const use = usage[name];
			const state = (cmpUnitAI.GetCurrentState() || "").split(".")[1] || "NONE";
			use[state] = (use[state] || 0) + 1;
			const carried = Engine.QueryInterface(entity, IID_ResourceGatherer)?.GetLastCarriedType();
			if (carried)
				use["carried." + carried.generic] = (use["carried." + carried.generic] || 0) + 1;
			const inside = Engine.QueryInterface(entity, IID_GarrisonHolder)?.GetEntities().length;
			if (inside)
				use.garrisoned = (use.garrisoned || 0) + inside;
		}
		if (cmpIdentity?.HasClass("Kept") && Engine.QueryInterface(entity, IID_Health))
		{
			++herd.head;
			herd.onHoof += Engine.QueryInterface(entity, IID_ResourceSupply)?.GetCurrentAmount() || 0;
			const cmpTrickle = Engine.QueryInterface(entity, IID_ResourceTrickle);
			if (cmpTrickle?.GetRates()?.food)
				herd.milkPerSecond += cmpTrickle.GetRates().food * 1000 / cmpTrickle.GetInterval();
		}
		if (!cmpIdentity?.HasClass("Soldier"))
			continue;
		++soldiers;
		if (cmpUnitAI?.IsIdle())
			++soldiersIdle;
		const cmpPosition = Engine.QueryInterface(entity, IID_Position);
		if (!cmpPosition?.IsInWorld())
			continue;
		const position = cmpPosition.GetPosition2D();
		const owner = cmpTerritoryManager.GetOwner(position.x, position.y);
		if (owner > 0 && owner != player && QueryPlayerIDInterface(player, IID_Diplomacy).IsEnemy(owner))
			++soldiersInEnemyTerritory;
	}
	// Each dropsite other than a centre with the resource supplies within 40 m of
	// it (by generic type), and for each gathering unit the nearest dropsite that
	// takes what it carries (where it drops).
	const around = {};
	for (const site of dropsites)
	{
		if (Engine.QueryInterface(site.dropsite.entity, IID_Identity)?.HasClass("CivCentre"))
			continue;
		const near = {};
		for (const supply of cmpRangeManager.ExecuteQuery(site.dropsite.entity, 0, 40, [0], IID_ResourceSupply, false))
		{
			const type = Engine.QueryInterface(supply, IID_ResourceSupply).GetType().generic;
			near[type] = (near[type] || 0) + 1;
		}
		(around[site.name] ??= []).push(near);
	}
	const drops = {};
	for (const unit of gatherers)
	{
		let best;
		let bestDistance = Infinity;
		for (const site of dropsites)
		{
			if (!site.dropsite.AcceptsType(unit.type))
				continue;
			const distance = unit.at.distanceToSquared(site.at);
			if (distance < bestDistance)
			{
				bestDistance = distance;
				best = site.name;
			}
		}
		if (!best)
			continue;
		drops[unit.name] ??= {};
		drops[unit.name][unit.type + ">" + best] = (drops[unit.name][unit.type + ">" + best] || 0) + 1;
	}
	// Farmland: the built fields, their ground (footprint area) and how far their centres lie from the
	// nearest own civic centre.
	const centres = [];
	const fields = [];
	for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
	{
		const cmpIdentity = Engine.QueryInterface(entity, IID_Identity);
		const cmpPlace = Engine.QueryInterface(entity, IID_Position);
		if (!cmpIdentity || !cmpPlace?.IsInWorld() || Engine.QueryInterface(entity, IID_Foundation))
			continue;
		if (cmpIdentity.HasClass("CivCentre"))
			centres.push(cmpPlace.GetPosition2D());
		else if (cmpIdentity.HasClass("Field"))
		{
			const shape = Engine.QueryInterface(entity, IID_Footprint)?.GetShape();
			fields.push({ "at": cmpPlace.GetPosition2D(), "area": shape?.width * shape?.depth || 0 });
		}
	}
	const fieldDistances = fields.map(field => Math.min(...centres.map(centre => centre.distanceTo(field.at)))).
		filter(Number.isFinite).sort((a, b) => a - b);
	const quantile = q => fieldDistances.length ? Math.round(fieldDistances[Math.min(fieldDistances.length - 1, Math.floor(q * fieldDistances.length))]) : null;
	const farmland = {
		"fields": fields.length,
		"area": Math.round(fields.reduce((sum, field) => sum + field.area, 0)),
		"distanceMedian": quantile(0.5),
		"distanceMax": quantile(1)
	};
	const statistics = QueryPlayerIDInterface(player, IID_StatisticsTracker).GetStatistics();
	let phase = "village";
	if (cmpTechnologyManager.IsTechnologyResearched("phase_city"))
		phase = "city";
	else if (cmpTechnologyManager.IsTechnologyResearched("phase_town"))
		phase = "town";
	return {
		"player": player,
		"civ": QueryPlayerIDInterface(player, IID_Identity).GetCiv(),
		"state": cmpPlayer.GetState(),
		"phase": phase,
		"population": cmpPlayer.GetPopulationCount(),
		"popLimit": cmpPlayer.GetPopulationLimit(),
		"resources": cmpPlayer.GetResourceCounts(),
		"soldiers": soldiers,
		"soldiersIdle": soldiersIdle,
		"soldiersInEnemyTerritory": soldiersInEnemyTerritory,
		"trained": statistics.unitsTrained.total,
		"soldiersTrained": statistics.unitsTrained.Infantry || 0,
		// Only "trained" keeps a total; the other counters are per class ("Unit", "Structure").
		"enemyUnitsKilled": statistics.enemyUnitsKilled.Unit,
		"unitsLost": statistics.unitsLost.Unit,
		// Losses by tracked class, and the price of the units lost and killed.
		"unitsLostBy": Object.fromEntries(Object.entries(statistics.unitsLost).filter(([cls, count]) => cls != "total" && count)),
		"unitsLostValue": Math.round(statistics.unitsLostValue),
		"enemyUnitsKilledValue": Math.round(statistics.enemyUnitsKilledValue),
		"enemyBuildingsDestroyed": statistics.enemyBuildingsDestroyed.Structure,
		"enemyBuildingsCaptured": statistics.buildingsCaptured.Structure,
		"buildingsLost": statistics.buildingsLost.Structure,
		"researched": Array.from(cmpTechnologyManager.GetResearchedTechs()).filter(tech => !tech.startsWith("phase_village")).length,
		// The technologies researched by name (the civilisation's own first ones are free at the start).
		"techs": Array.from(cmpTechnologyManager.GetResearchedTechs()).sort(),
		"gathered": Object.fromEntries(Object.entries(statistics.resourcesGathered).filter(([, amount]) => typeof amount == "number").map(([type, amount]) => [type, Math.round(amount)])),
		// Animals trained so far, by template (Cows kept, Pigs for slaughter).
		"animalsTrained": (this.neolithicAnimalsTrained || {})[player] || {},
		// Every unit trained so far, by template.
		"trainedTemplates": (this.neolithicTrained || {})[player] || {},
		// Rank technologies researched, and the citizen soldiers trained at a higher rank since.
		"rankTechs": Array.from(cmpTechnologyManager.GetResearchedTechs()).filter(tech => /_rank[23]_/.test(tech)),
		"rankTrained": (this.neolithicRankTrained || {})[player] || {},
		"herd": {
			"head": herd.head,
			"limit": QueryPlayerIDInterface(player, IID_EntityLimits)?.GetLimits().Cattle ?? null,
			"onHoof": Math.round(herd.onHoof),
			"milkPerSecond": Math.round(herd.milkPerSecond * 100) / 100,
			"milk": Math.round(cmpPlayer.neolithicHarnessMilk || 0)
		},
		"counts": counts,
		"usage": usage,
		"gathering": gatheringBy,
		"farmland": farmland,
		"dropsites": around,
		"drops": drops
	};
};

Trigger.prototype.NeolithicHarnessTrained = function(data)
{
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	this.neolithicAnimalsTrained ??= {};
	this.neolithicAnimalsTrained[data.owner] ??= {};
	this.neolithicRankTrained ??= {};
	this.neolithicRankTrained[data.owner] ??= {};
	const counts = this.neolithicAnimalsTrained[data.owner];
	const ranks = this.neolithicRankTrained[data.owner];
	this.neolithicTrained ??= {};
	this.neolithicTrained[data.owner] ??= {};
	const trained = this.neolithicTrained[data.owner];
	for (const entity of data.entities)
	{
		const name = cmpTemplateManager.GetCurrentTemplateName(entity);
		if (name)
			trained[name] = (trained[name] || 0) + 1;
		const cmpIdentity = Engine.QueryInterface(entity, IID_Identity);
		if (cmpIdentity?.HasClass("Animal"))
		{
			const template = cmpTemplateManager.GetCurrentTemplateName(entity);
			counts[template] = (counts[template] || 0) + 1;
		}
		// Soldiers trained above the basic rank (the rank technologies), by template.
		else if (cmpIdentity?.HasClass("Soldier") && !cmpIdentity.HasClass("Champion") && !cmpIdentity.HasClass("Hero") &&
			(cmpIdentity.GetRank() == "Advanced" || cmpIdentity.GetRank() == "Elite"))
		{
			const template = cmpTemplateManager.GetCurrentTemplateName(entity);
			ranks[template] = (ranks[template] || 0) + 1;
		}
	}
};

Trigger.prototype.NeolithicHarnessReport = function()
{
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const players = [];
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
		players.push(this.NeolithicHarnessPlayerState(player));
	const time = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
	print("[NEOLITHIC] " + JSON.stringify({ "minute": time / 60000, "players": players, "game": this.NeolithicHarnessGame() }) + "\n");
};

/**
 * The wild game of the map (Gaia animals alive that give meat): head by template and the meat they
 * carry.
 */
Trigger.prototype.NeolithicHarnessGame = function()
{
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const head = {};
	let meat = 0;
	for (const entity of Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetEntitiesByPlayer(0))
	{
		const cmpSupply = Engine.QueryInterface(entity, IID_ResourceSupply);
		if (!cmpSupply || cmpSupply.GetType().generic != "food" || !Engine.QueryInterface(entity, IID_Health) ||
			!Engine.QueryInterface(entity, IID_UnitAI))
			continue;
		const name = cmpTemplateManager.GetCurrentTemplateName(entity);
		head[name] = (head[name] || 0) + 1;
		meat += cmpSupply.GetCurrentAmount();
	}
	// Births and herd moves of the wild game since the start (WildGameManager).
	const totals = typeof IID_WildGameManager == "undefined" ? undefined :
		Engine.QueryInterface(SYSTEM_ENTITY, IID_WildGameManager)?.GetTotals();
	return { "head": head, "meat": Math.round(meat), ...totals };
};

/**
 * One "[NEOLITHIC-LAYOUT] {json}" line per player at the end: every structure as
 * [template, x, z, angle, width, depth] (its static obstruction), for tools/plot_layout.py.
 */
Trigger.prototype.NeolithicHarnessLayout = function()
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const round = value => Math.round(value * 10) / 10;
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
	{
		const structures = [];
		for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
		{
			if (!Engine.QueryInterface(entity, IID_Identity)?.HasClass("Structure"))
				continue;
			const cmpPosition = Engine.QueryInterface(entity, IID_Position);
			if (!cmpPosition?.IsInWorld())
				continue;
			const name = cmpTemplateManager.GetCurrentTemplateName(entity).replace(/^(foundation\|)?structures\//, "");
			const shape = Engine.QueryInterface(entity, IID_Footprint)?.GetShape();
			const position = cmpPosition.GetPosition2D();
			structures.push([name, round(position.x), round(position.y), round(cmpPosition.GetRotation().y * 100) / 100,
				shape?.width ?? (shape?.radius ?? 2) * 2, shape?.depth ?? (shape?.radius ?? 2) * 2]);
		}
		print("[NEOLITHIC-LAYOUT] " + JSON.stringify({ "player": player, "structures": structures }) + "\n");
	}
};

Trigger.prototype.NeolithicHarnessEnd = function()
{
	this.NeolithicHarnessReport();
	this.NeolithicHarnessLayout();
	print("[NEOLITHIC-END]\n");
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const players = [];
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
		if (QueryPlayerIDInterface(player).GetState() == "active")
			players.push(player);
	Engine.QueryInterface(SYSTEM_ENTITY, IID_EndGameManager).MarkPlayersAsWon(players, () => "Harness: time is up.", () => "");
};

Trigger.prototype.NeolithicHarnessValidate = function(data)
{
	const templates = data.templates;
	const failed = [];
	// A square grid centred on the map centre, 30 m apart, closer when the map is too small: it fits
	// inside the circle inscribed in the map, whatever the number of templates and wherever the
	// civic centres stand. An entity with a position outside the map makes the engine's unit motion
	// fail an assertion in that turn (CCmpUnitMotion_System.cpp, Move), which hangs the game, even
	// for an entity destroyed at the end of the turn.
	const half = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize() / 2;
	const columns = Math.ceil(Math.sqrt(templates.length));
	const spacing = Math.min(30, 1.2 * half / columns);
	templates.forEach((template, index) => {
		const entity = Engine.AddEntity(template);
		if (entity == INVALID_ENTITY)
		{
			failed.push(template);
			return;
		}
		Engine.QueryInterface(entity, IID_Ownership)?.SetOwner(1);
		const row = Math.floor(index / columns);
		const column = index % columns;
		Engine.QueryInterface(entity, IID_Position)?.JumpTo(
			half + spacing * (column - (columns - 1) / 2),
			half + spacing * (row - (columns - 1) / 2));
		if (!data.keep)
			Engine.DestroyEntity(entity);
	});
	const techs = Object.keys(TechnologyTemplates.GetAll()).length;
	const auras = Object.keys(AuraTemplates.GetAll()).length;
	// Research every technology of the mod for player 1, so that their modifications are applied once.
	const cmpTechnologyManager = QueryPlayerIDInterface(1, IID_TechnologyManager);
	for (const tech of data.techs || [])
		if (TechnologyTemplates.Get(tech) && !TechnologyTemplates.Get(tech).top)
			cmpTechnologyManager.ResearchTechnology(tech);
	print("[NEOLITHIC-VALIDATE] " + JSON.stringify({
		"templates": templates.length,
		"failed": failed,
		"techs": techs,
		"auras": auras,
		"researched": (data.techs || []).filter(tech => cmpTechnologyManager.IsTechnologyResearched(tech)).length
	}) + "\n");
};

/**
 * Scenario "mechanics" (player 1 should be left without AI, tools/run.py
 * --human 1): checks the mechanics that are code or easy to get wrong in data.
 * It places a Ritual enclosure, a full Longhouse, an Elder inside and one
 * outside the territory, a herd of four Cows (one slaughtered and butchered
 * by two Women, one slaughtered and left) and two Pigs (one slaughtered and
 * butchered by two Women, one slaughtered alone far from every butcher, which
 * rots), and prints what the engine computes for them (the herd after 50
 * seconds). It also places a Screened gate of player 1 with a Bowman on its
 * bank (the gate must stay closed), and one of player 2 (an
 * AI) with four Bowmen near it and two Adze-men of player 1 in sight (Petra
 * must put its Bowmen on the bank, manGates, and let them go when the threat
 * has gone).
 */
Trigger.prototype.NeolithicHarnessMechanicsSetup = function()
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centreOf = player => cmpRangeManager.GetEntitiesByPlayer(player).find(entity =>
		Engine.QueryInterface(entity, IID_Identity)?.HasClass("CivCentre"));
	const own = Engine.QueryInterface(centreOf(1), IID_Position).GetPosition2D();
	const enemy = Engine.QueryInterface(centreOf(2), IID_Position).GetPosition2D();
	const spawn = (template, x, z, owner = 1) => {
		const entity = Engine.AddEntity(template);
		Engine.QueryInterface(entity, IID_Ownership).SetOwner(owner);
		Engine.QueryInterface(entity, IID_Position).JumpTo(x, z);
		return entity;
	};
	const toward = Vector2D.sub(enemy, own).normalize();
	const side = toward.perpendicular();
	const at = (distance, across = 0) => Vector2D.add(own, Vector2D.mult(toward, distance)).add(Vector2D.mult(side, across));
	let point = at(-60);
	const enclosure = spawn("structures/lbk/ritual_enclosure", point.x, point.y);
	point = at(45);
	const longhouse = spawn("structures/lbk/longhouse_stage3", point.x, point.y);
	point = at(30);
	const elderIn = spawn("units/lbk/support_healer", point.x, point.y);
	const soldierIn = spawn("units/lbk/infantry_adze_b", point.x + 3, point.y);
	point = Vector2D.add(enemy, Vector2D.mult(toward, -20));
	const elderOut = spawn("units/lbk/support_healer", point.x, point.y);
	point = at(-25, 25);
	const cows = [0, 1, 2, 3].map(i => spawn("units/lbk/cow", point.x + 5 * i, point.y));
	const cowWomen = [0, 1].map(i => spawn("units/lbk/support_female_citizen", point.x + 2 * i, point.y - 4));
	point = at(-25, -25);
	const pigs = [0, 1].map(i => spawn("units/lbk/pig", point.x + 5 * i, point.y));
	const pigWomen = [0, 1].map(i => spawn("units/lbk/support_female_citizen", point.x + 2 * i, point.y - 4));
	// More than 64 m from both groups, so that no butcher walks on to its carcass.
	point = at(0, 100);
	const lonePig = spawn("units/lbk/pig", point.x, point.y);
	const lonePigAt = point;
	// A wild deer of Gaia killed beside it: wild carcasses rot as the herd's.
	const deer = spawn("gaia/fauna_deer", point.x + 6, point.y, 0);
	// Slaughtered at birth: cows[0] for the butchers, cows[1] left alone; pigs[0] for the butchers; the lone pig rots.
	for (const animal of [cows[0], cows[1], pigs[0], lonePig, deer])
		Engine.QueryInterface(animal, IID_Health).Kill();
	// Screened gates: player 1's with a Bowman put on its bank; player 2's, 35 m out from its centre, with
	// four of its Bowmen behind it and two Adze-men of player 1 45 m in front.
	point = at(-30, -70);
	const ownGate = spawn("structures/lbk/screened_gate", point.x, point.y);
	const bankBowman = spawn("units/lbk/infantry_bow_b", point.x, point.y - 10);
	Engine.QueryInterface(bankBowman, IID_Turretable).OccupyTurret(ownGate);
	point = Vector2D.add(enemy, Vector2D.mult(toward, -70));
	const enemyGate = spawn("structures/lbk/screened_gate", point.x, point.y, 2);
	// Bowmen of Gaia given to player 2: Petra sees them change hands and makes them workers.
	point = Vector2D.add(enemy, Vector2D.mult(toward, -60));
	const gateBowmen = [0, 1, 2, 3].map(i => spawn("units/lbk/infantry_bow_b", point.x + 3 * i, point.y, 0));
	// Passive, so that they stand in sight of the gate without starting a fight.
	point = Vector2D.add(enemy, Vector2D.mult(toward, -115));
	[0, 1].forEach(i => Engine.QueryInterface(spawn("units/lbk/infantry_adze_b", point.x + 3 * i, point.y), IID_UnitAI)
		.SwitchToStance("passive"));
	// Two Trypillia ditch pieces of player 1, turned with their ditch (front) toward the enemy, each hit by
	// one Axe-hammer warrior of player 2: one from the ditch side, one from the bank side (DitchFront).
	const ditchAngle = Math.atan2(toward.x, toward.y);
	const ditches = [-90, -140].map(across => {
		const at2 = at(20, across);
		const ditch = spawn("structures/tryp/ditch_long", at2.x, at2.y);
		Engine.QueryInterface(ditch, IID_Position).SetYRotation(ditchAngle);
		return ditch;
	});
	const ditchAttackers = ditches.map((ditch, i) => {
		const at2 = at(i == 0 ? 28 : 12, i == 0 ? -90 : -140);
		const warrior = spawn("units/tryp/infantry_axe_hammer_b", at2.x, at2.y, 2);
		Engine.QueryInterface(warrior, IID_UnitAI).Attack(ditch, false);
		return warrior;
	});
	// Centres built beside a wood: a Settlement Hall and a Founders' longhouse, each laid as a foundation
	// 25 m from the tree nearest to a point 80 m out, built by three Household Workers ordered as a player
	// orders, and finished at once 15 s later. Their builders should then go and fell the trees.
	const trees = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).ExecuteQuery(centreOf(1), 0, 220, [0], IID_ResourceSupply, false)
		.filter(entity => Engine.QueryInterface(entity, IID_ResourceSupply).GetType().generic == "wood");
	const treePosition = entity => Engine.QueryInterface(entity, IID_Position).GetPosition2D();
	const centreBuilds = ["structures/tryp/settlement_hall", "structures/lbk/civil_centre"].map((template, i) => {
		const near = at(80, i ? 60 : -60);
		const tree = trees.sort((a, b) => treePosition(a).distanceTo(near) - treePosition(b).distanceTo(near))[0];
		const site = Vector2D.add(treePosition(tree), Vector2D.sub(own, treePosition(tree)).normalize().mult(25));
		const foundation = Engine.AddEntity("foundation|" + template);
		Engine.QueryInterface(foundation, IID_Ownership).SetOwner(1);
		Engine.QueryInterface(foundation, IID_Position).JumpTo(site.x, site.y);
		Engine.QueryInterface(foundation, IID_Foundation).InitialiseConstruction(template);
		const builders = [0, 1, 2].map(k => {
			const builder = spawn("units/tryp/support_worker", site.x + 3 * k, site.y - 18);
			Engine.QueryInterface(builder, IID_UnitAI).Repair(foundation, true, false);
			return builder;
		});
		return { template, foundation, builders };
	});
	this.neolithicMechanics = { enclosure, longhouse, elderIn, soldierIn, elderOut, cows, cowWomen, pigs, pigWomen, lonePigAt, deer, ditches, ditchAttackers, centreBuilds,
		ownGate, bankBowman, enemyGate, gateBowmen };
	this.DoAfterDelay(1000, "NeolithicHarnessMechanicsButcher", {});
	this.DoAfterDelay(1500, "NeolithicHarnessMechanicsGive", {});
	for (let time = 10000; time <= 40000; time += 2000)
		this.DoAfterDelay(time, "NeolithicHarnessMechanicsGateBank", {});
	this.DoAfterDelay(5000, "NeolithicHarnessMechanicsEarly", {});
	this.DoAfterDelay(50000, "NeolithicHarnessMechanicsReport", {});
	this.DoAfterDelay(80000, "NeolithicHarnessMechanicsRot", {});
	this.DoAfterDelay(15000, "NeolithicHarnessMechanicsFinishCentres", {});
};

Trigger.prototype.NeolithicHarnessMechanicsButcher = function()
{
	const m = this.neolithicMechanics;
	// The dead entities are gone: find their carcasses by template and place.
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const carcasses = cmpRangeManager.GetEntitiesByPlayer(1).concat(cmpRangeManager.GetEntitiesByPlayer(0))
		.filter(ent => cmpTemplateManager.GetCurrentTemplateName(ent)?.startsWith("resource|"));
	const of = template => carcasses.filter(ent => cmpTemplateManager.GetCurrentTemplateName(ent) == "resource|" + template);
	const cowCarcasses = of("units/lbk/cow");
	const pigCarcasses = of("units/lbk/pig");
	m.cowCarcass = cowCarcasses[0];
	m.leftCarcass = cowCarcasses[1];
	const distance = ent => Engine.QueryInterface(ent, IID_Position).GetPosition2D().distanceTo(m.lonePigAt);
	m.lonePigCarcass = pigCarcasses.find(ent => distance(ent) < 5);
	m.pigCarcass = pigCarcasses.find(ent => ent != m.lonePigCarcass);
	m.lonePigAtDeath = m.lonePigCarcass && Engine.QueryInterface(m.lonePigCarcass, IID_ResourceSupply).GetCurrentAmount();
	m.leftCarcassAmount = m.leftCarcass && Engine.QueryInterface(m.leftCarcass, IID_ResourceSupply).GetCurrentAmount();
	// Small carcasses, so that the butchers finish within the scenario.
	for (const [carcass, women] of [[m.cowCarcass, m.cowWomen], [m.pigCarcass, m.pigWomen]])
	{
		if (!carcass)
			continue;
		Engine.QueryInterface(carcass, IID_ResourceSupply).SetAmount(20);
		for (const woman of women)
			Engine.QueryInterface(woman, IID_UnitAI).Gather(carcass, false);
	}
};

Trigger.prototype.NeolithicHarnessMechanicsGive = function()
{
	for (const bowman of this.neolithicMechanics.gateBowmen)
		Engine.QueryInterface(bowman, IID_Ownership).SetOwner(2);
};

/** The most Bowmen of player 2 seen on its gate's bank (Petra mans it while player 1's men are near). */
Trigger.prototype.NeolithicHarnessMechanicsGateBank = function()
{
	const m = this.neolithicMechanics;
	const count = Engine.QueryInterface(m.enemyGate, IID_TurretHolder)?.GetEntities().length || 0;
	m.aiGateBankMax = Math.max(m.aiGateBankMax || 0, count);
};

/**
 * The Elder in enemy territory does not live 50 seconds: read the auras early.
 */
Trigger.prototype.NeolithicHarnessMechanicsEarly = function()
{
	const m = this.neolithicMechanics;
	m.early = {
		"elderHealInTerritory": Engine.QueryInterface(m.elderIn, IID_Heal).GetHealth(),
		"elderHealOutside": Engine.QueryInterface(m.elderOut, IID_Heal).GetHealth(),
		"soldierIdleRegenInTerritory": ApplyValueModificationsToEntity("Health/IdleRegenRate", 0, m.soldierIn)
	};
};

Trigger.prototype.NeolithicHarnessMechanicsFinishCentres = function()
{
	for (const build of this.neolithicMechanics.centreBuilds)
		Engine.QueryInterface(build.foundation, IID_Foundation)?.Build(build.builders[0], 1e6);
};

/**
 * Carcasses 80 s after the deaths: whole for 60 s, then 5 food a second while nobody butchers them
 * (the lone pig: 150 food, about 50 left; the wild deer as well).
 */
Trigger.prototype.NeolithicHarnessMechanicsRot = function()
{
	const m = this.neolithicMechanics;
	const amount = entity => entity && Engine.QueryInterface(entity, IID_ResourceSupply)?.GetCurrentAmount();
	const deerCarcass = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager)
		.ExecuteQueryAroundPos(new Vector2D(m.lonePigAt.x + 6, m.lonePigAt.y), 0, 5, [0], IID_ResourceSupply, false)
		.find(entity => !Engine.QueryInterface(entity, IID_Health));
	print("[NEOLITHIC-MECHANICS] " + JSON.stringify({
		"rottingCarcassAt80s": amount(m.lonePigCarcass),
		"wildCarcassAt80s": amount(deerCarcass)
	}) + "\n");
};

Trigger.prototype.NeolithicHarnessMechanicsReport = function()
{
	const m = this.neolithicMechanics;
	const value = (path, base, entity) => ApplyValueModificationsToEntity(path, base, entity);
	const alive = entity => !!Engine.QueryInterface(entity, IID_Health);
	const target = woman => Engine.QueryInterface(woman, IID_UnitAI).order?.data?.target;
	const cmpEntityLimits = QueryPlayerIDInterface(1, IID_EntityLimits);
	print("[NEOLITHIC-MECHANICS] " + JSON.stringify({
		"cowSupply": Engine.QueryInterface(m.cows[2], IID_ResourceSupply).GetCurrentAmount(),
		"cowSupplyMax": Engine.QueryInterface(m.cows[2], IID_ResourceSupply).GetMaxAmount(),
		"cowMilk": Engine.QueryInterface(m.cows[2], IID_ResourceTrickle).GetRates(),
		"cowMilkInterval": Engine.QueryInterface(m.cows[2], IID_ResourceTrickle).GetInterval(),
		"carcasses": [!!m.cowCarcass, !!m.leftCarcass, !!m.pigCarcass],
		"leftCarcassAtDeath": m.leftCarcassAmount,
		"leftCarcassNow": m.leftCarcass && Engine.QueryInterface(m.leftCarcass, IID_ResourceSupply)?.GetCurrentAmount(),
		"leftCarcassTrickle": m.leftCarcass && !!Engine.QueryInterface(m.leftCarcass, IID_ResourceTrickle),
		"rottingCarcassAtDeath": m.lonePigAtDeath,
		"rottingCarcassNow": m.lonePigCarcass && Engine.QueryInterface(m.lonePigCarcass, IID_ResourceSupply)?.GetCurrentAmount(),
		"liveCowsKept": [m.cows[2], m.cows[3]].filter(alive).length,
		"cowButchersOnLiveCows": m.cowWomen.filter(woman => [m.cows[2], m.cows[3]].indexOf(target(woman)) != -1).length,
		"pigButchersMovedOn": !alive(m.pigs[1]) || m.pigWomen.some(woman => target(woman) == m.pigs[1]),
		"herdLimit": cmpEntityLimits.GetLimits().Cattle,
		"herdCount": cmpEntityLimits.GetCounts().Cattle,
		"population": QueryPlayerIDInterface(1).GetPopulationCount(),
		...m.early,
		"startingCows": Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetEntitiesByPlayer(1).filter(entity =>
			Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager).GetCurrentTemplateName(entity) == "units/lbk/cow").length - [m.cows[2], m.cows[3]].filter(alive).length,
		"structureHealthFactor": value("Health/Max", 1000, m.longhouse) / 1000,
		"barterBuyFlint": QueryPlayerIDInterface(1).GetBarterMultiplier().buy.metal,
		// The gate opens for the allies within its pass range, not for its Bowmen on the bank.
		"gateOpen": Engine.QueryInterface(m.ownGate, IID_Gate).opened,
		"gateAlliesOffBank": Engine.QueryInterface(m.ownGate, IID_Gate).allies.filter(ent => ent != m.bankBowman).length,
		"gateBankBowman": Engine.QueryInterface(m.bankBowman, IID_Turretable).HolderID() == m.ownGate,
		"aiGateBankMax": m.aiGateBankMax,
		"aiGateBankAfter": Engine.QueryInterface(m.enemyGate, IID_TurretHolder)?.GetEntities().length,
		// What the builders of a centre do after finishing it (they should gather nearby: Gather).
		"centreBuildersAfter": Object.fromEntries(m.centreBuilds.map(build => [build.template,
			build.builders.map(builder => Engine.QueryInterface(builder, IID_UnitAI).order?.type ?? "idle")])),
		// Health lost by the ditch hit from its ditch side and by the one hit from its bank side (about half).
		"ditchDamageFrontBack": m.ditches.map(ditch => {
			const cmpHealth = Engine.QueryInterface(ditch, IID_Health);
			return cmpHealth ? cmpHealth.GetMaxHitpoints() - cmpHealth.GetHitpoints() : null;
		})
	}) + "\n");
};

/**
 * Scenario "hunting" (player 1 without AI, tools/run.py --human 1): lanes
 * 50 m apart behind player 1's centre, each a hunter (or a pair) of
 * player 1 and a wild animal of Gaia 30 m away, ordered as a player orders;
 * every second it notes when each animal and each hunter dies, and after
 * 150 s prints those times, the meat each lane's hunters gathered, and how
 * far each animal ran from its start (the fleeing game).
 */
Trigger.prototype.NeolithicHarnessHuntingSetup = function()
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centreOf = player => cmpRangeManager.GetEntitiesByPlayer(player).find(entity =>
		Engine.QueryInterface(entity, IID_Identity)?.HasClass("CivCentre"));
	const own = Engine.QueryInterface(centreOf(1), IID_Position).GetPosition2D();
	const enemy = Engine.QueryInterface(centreOf(2), IID_Position).GetPosition2D();
	const toward = Vector2D.sub(enemy, own).normalize();
	const side = toward.perpendicular();
	const size = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize();
	const inside = point => new Vector2D(Math.max(40, Math.min(size - 40, point.x)), Math.max(40, Math.min(size - 40, point.y)));
	const spawn = (template, point, owner) => {
		const entity = Engine.AddEntity(template);
		Engine.QueryInterface(entity, IID_Ownership).SetOwner(owner);
		Engine.QueryInterface(entity, IID_Position).JumpTo(point.x, point.y);
		return entity;
	};
	const lanes = [
		["deer, bowman", ["units/lbk/infantry_bow_b"], "gaia/fauna_deer"],
		["deer, spearman", ["units/tryp/infantry_spear_b"], "gaia/fauna_deer"],
		["deer, pack dog", ["units/lbk/pack_dog"], "gaia/fauna_deer"],
		["deer, pack dog and bowman", ["units/lbk/pack_dog", "units/lbk/infantry_bow_b"], "gaia/fauna_deer"],
		["boar, pack dog", ["units/lbk/pack_dog"], "gaia/fauna_boar"],
		["boar, bowman", ["units/lbk/infantry_bow_b"], "gaia/fauna_boar"],
		["boar, spearman", ["units/tryp/infantry_spear_b"], "gaia/fauna_boar"],
		["boar, two spearmen", ["units/tryp/infantry_spear_b", "units/tryp/infantry_spear_b"], "gaia/fauna_boar"]
	];
	this.neolithicHunting = lanes.map(([name, hunters, animal], k) => {
		const base = Vector2D.add(own, Vector2D.mult(toward, -70)).add(Vector2D.mult(side, (k - (lanes.length - 1) / 2) * 50));
		const preyAt = inside(Vector2D.add(base, Vector2D.mult(toward, -30)));
		const prey = spawn(animal, preyAt, 0);
		const men = hunters.map((template, i) => spawn(template, inside(Vector2D.add(base, Vector2D.mult(side, 3 * i))), 1));
		return { name, prey, preyAt, men, "preyDied": null, "menDied": men.map(() => null), "farthest": 0 };
	});
	this.DoAfterDelay(500, "NeolithicHarnessHuntingOrder", {});
	for (let time = 1000; time <= 150000; time += 1000)
		this.DoAfterDelay(time, "NeolithicHarnessHuntingWatch", {});
	this.DoAfterDelay(150500, "NeolithicHarnessHuntingReport", {});
};

Trigger.prototype.NeolithicHarnessHuntingOrder = function()
{
	for (const lane of this.neolithicHunting)
		for (const man of lane.men)
		{
			const cmpUnitAI = Engine.QueryInterface(man, IID_UnitAI);
			// A dog cannot gather: it attacks; men gather, which kills the animal first.
			if (Engine.QueryInterface(man, IID_ResourceGatherer))
				cmpUnitAI.Gather(lane.prey, false);
			else
				cmpUnitAI.Attack(lane.prey, false);
		}
};

Trigger.prototype.NeolithicHarnessHuntingWatch = function()
{
	const time = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime() / 1000;
	const alive = entity => !!Engine.QueryInterface(entity, IID_Health)?.GetHitpoints();
	for (const lane of this.neolithicHunting)
	{
		if (lane.preyDied === null)
		{
			if (!alive(lane.prey))
				lane.preyDied = Math.round(time - 0.5);
			else
			{
				const at = Engine.QueryInterface(lane.prey, IID_Position)?.GetPosition2D();
				if (at)
					lane.farthest = Math.max(lane.farthest, Math.round(at.distanceTo(lane.preyAt)));
			}
		}
		lane.men.forEach((man, i) => {
			if (lane.menDied[i] === null && !alive(man))
				lane.menDied[i] = Math.round(time - 0.5);
		});
	}
};

Trigger.prototype.NeolithicHarnessHuntingReport = function()
{
	const meat = QueryPlayerIDInterface(1, IID_StatisticsTracker).GetStatistics().resourcesGathered;
	print("[NEOLITHIC-MECHANICS] " + JSON.stringify({
		"hunting": this.neolithicHunting.map(lane => ({
			"lane": lane.name,
			"preyDiedAt": lane.preyDied,
			"preyFarthest": lane.farthest,
			"huntersDiedAt": lane.menDied,
			"carrying": lane.men.map(man => Engine.QueryInterface(man, IID_ResourceGatherer)?.GetCarryingStatus()?.[0]?.amount ?? 0)
		})),
		"foodGathered": meat.food
	}) + "\n");
};

/**
 * Scenario "fire" (tools/run.py --scenario fire --ai none --size 512): how long soldiers take to destroy
 * buildings of each material, by fire or by their weapons. Each case is a building of Gaia (which
 * does not decay outside the players' territories: a giant map keeps them away) on cleared ground near
 * the map centre, with Gaia Women inside it or not, and
 * soldiers of player 1 ordered to attack it as a player does (no capture); one case has Gaia
 * Spearmen come at the soldiers after 10 s. Prints one "[NEOLITHIC-FIRE]" line per case: the
 * attack the soldiers chose, the seconds until the building fell (or its health left at the end).
 */
const NEOLITHIC_FIRE_CASES = [
	// [label, building, people inside, attacker, attackers, defenders, capture rather than destroy]
	["Longhouse (stage 3, thatch), empty, 5 Spearmen", "structures/lbk/longhouse_stage3", 0, "units/tryp/infantry_spear_b", 5],
	["Longhouse (stage 3), 1 inside", "structures/lbk/longhouse_stage3", 1, "units/tryp/infantry_spear_b", 5],
	["Longhouse (stage 3), 3 inside", "structures/lbk/longhouse_stage3", 3, "units/tryp/infantry_spear_b", 5],
	["Longhouse (stage 3), 5 inside", "structures/lbk/longhouse_stage3", 5, "units/tryp/infantry_spear_b", 5],
	["Longhouse (stage 1), empty, 5 Spearmen", "structures/lbk/longhouse_stage1", 0, "units/tryp/infantry_spear_b", 5],
	["Longhouse (stage 1), empty, 5 Adze-men", "structures/lbk/longhouse_stage1", 0, "units/lbk/infantry_adze_b", 5],
	["Longhouse (stage 1), empty, 5 Clubmen", "structures/lbk/longhouse_stage1", 0, "units/lbk/infantry_club_b", 5],
	["Longhouse (stage 1), empty, 5 Spearmen capturing it", "structures/lbk/longhouse_stage1", 0, "units/tryp/infantry_spear_b", 5, 0, true],
	["Trypillia House (clay), empty, 5 Spearmen", "structures/tryp/house", 0, "units/tryp/infantry_spear_b", 5],
	["Yamnaya Mat tent (thatch), empty, 5 Spearmen", "structures/yamn/mat_tent", 0, "units/tryp/infantry_spear_b", 5],
	["Yamnaya Pit-house (clay), empty, 5 Spearmen", "structures/yamn/pit_house", 0, "units/tryp/infantry_spear_b", 5],
	["Cardial Oval house (thatch), empty, 5 Spearmen", "structures/card/house", 0, "units/tryp/infantry_spear_b", 5],
	["Ditch and palisade long (timber), 10 Adze-men, bank side", "structures/lbk/ditch_long", 0, "units/lbk/infantry_adze_b", 10],
	["Ditch and palisade long (timber), 10 Clubmen, bank side", "structures/lbk/ditch_long", 0, "units/lbk/infantry_club_b", 10],
	["Hurdle palisade long (timber), 10 Adze-men", "structures/card/palisade_long", 0, "units/lbk/infantry_adze_b", 10],
	["Hurdle palisade long (timber), 10 Clubmen", "structures/card/palisade_long", 0, "units/lbk/infantry_club_b", 10],
	["Enclosure Ditch long (earth), 10 Adze-men, bank side", "structures/tryp/ditch_long", 0, "units/lbk/infantry_adze_b", 10],
	["Enclosure Ditch long (earth), 10 Clubmen, bank side", "structures/tryp/ditch_long", 0, "units/lbk/infantry_club_b", 10],
	["Longhouse (stage 1), 5 Spearmen, 5 Spearmen defend after 10 s", "structures/lbk/longhouse_stage1", 0, "units/tryp/infantry_spear_b", 5, 5]
];

Trigger.prototype.NeolithicHarnessFireSetup = function()
{
	const size = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize();
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const spawn = (template, x, z, owner) => {
		const entity = Engine.AddEntity(template);
		Engine.QueryInterface(entity, IID_Ownership).SetOwner(owner);
		Engine.QueryInterface(entity, IID_Position).JumpTo(x, z);
		return entity;
	};
	// No wild animal that could hunt the soldiers, no unit of the players' starting villages that could join in.
	for (const entity of [0, 1, 2].flatMap(player => cmpRangeManager.GetEntitiesByPlayer(player)))
		if (Engine.QueryInterface(entity, IID_Identity)?.HasClass("Unit"))
			Engine.DestroyEntity(entity);
	const columns = 6;
	const spacing = 95;
	const rows = Math.ceil(NEOLITHIC_FIRE_CASES.length / columns);
	this.neolithicFire = NEOLITHIC_FIRE_CASES.map(([label, template, inside, attacker, count, defenders, capture], index) => {
		const x = size / 2 + spacing * (index % columns - (columns - 1) / 2);
		const z = size / 2 + spacing * (Math.floor(index / columns) - (rows - 1) / 2);
		for (const entity of cmpRangeManager.ExecuteQueryAroundPos(new Vector2D(x, z), 0, 42, [0], IID_Position, false))
			Engine.DestroyEntity(entity);
		const building = spawn(template, x, z, 0);
		const cmpGarrisonHolder = Engine.QueryInterface(building, IID_GarrisonHolder);
		// Ditch pieces turned with their ditch (front, +Z) away from the attackers.
		Engine.QueryInterface(building, IID_Position).SetYRotation(0);
		for (let i = 0; i < inside; ++i)
			Engine.QueryInterface(spawn("units/lbk/support_female_citizen", x, z - 25, 0), IID_Garrisonable).Garrison(building);
		const garrisoned = cmpGarrisonHolder ? cmpGarrisonHolder.GetEntities().length : 0;
		const shape = Engine.QueryInterface(building, IID_Footprint).GetShape();
		const away = (shape.type == "circle" ? shape.radius : shape.depth / 2) + 8;
		const attackers = [];
		for (let i = 0; i < count; ++i)
		{
			const unit = spawn(attacker, x + 2.5 * (i - (count - 1) / 2), z - away, 1);
			Engine.QueryInterface(unit, IID_UnitAI).Attack(building, !!capture);
			attackers.push(unit);
		}
		const fullHealth = Engine.QueryInterface(building, IID_Health).GetMaxHitpoints();
		return { label, template, inside, garrisoned, building, attackers, "defenders": defenders || 0, fullHealth, x, z };
	});
	this.DoAfterDelay(4000, "NeolithicHarnessFireChoice", {});
	this.DoAfterDelay(10000, "NeolithicHarnessFireDefend", {});
	this.DoRepeatedly(1000, "NeolithicHarnessFireWatch", {}, 1000);
};

/** The attack type each case's soldiers chose. */
Trigger.prototype.NeolithicHarnessFireChoice = function()
{
	for (const c of this.neolithicFire)
	{
		const types = {};
		for (const unit of c.attackers)
		{
			const type = Engine.QueryInterface(unit, IID_UnitAI)?.order?.data?.attackType || "none";
			types[type] = (types[type] || 0) + 1;
		}
		c.chosen = types;
	}
};

Trigger.prototype.NeolithicHarnessFireDefend = function()
{
	for (const c of this.neolithicFire.filter(fire => fire.defenders))
		for (let i = 0; i < c.defenders; ++i)
		{
			const unit = Engine.AddEntity("units/tryp/infantry_spear_b");
			Engine.QueryInterface(unit, IID_Ownership).SetOwner(0);
			Engine.QueryInterface(unit, IID_Position).JumpTo(c.x + 3 * i, c.z + 30);
			const cmpUnitAI = Engine.QueryInterface(unit, IID_UnitAI);
			// Standing their ground once their man is dead, so that they leave the other cases alone.
			cmpUnitAI.SwitchToStance("standground");
			cmpUnitAI.Attack(c.attackers[i % c.attackers.length], false);
		}
};

Trigger.prototype.NeolithicHarnessFireWatch = function()
{
	const now = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime() / 1000;
	for (const c of this.neolithicFire)
	{
		if (c.done)
			continue;
		const cmpHealth = Engine.QueryInterface(c.building, IID_Health);
		// Soldiers promoted by the experience they gain become new entities: count player 1's units near the case.
		const alive = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).ExecuteQueryAroundPos(
			new Vector2D(c.x, c.z), 0, 45, [1], IID_UnitAI, false).length;
		const fallen = !cmpHealth || !cmpHealth.GetHitpoints() ||
			Engine.QueryInterface(c.building, IID_Ownership).GetOwner() != 0;
		if (fallen || alive == 0 || now >= this.neolithicFireEnd)
		{
			c.done = true;
			print("[NEOLITHIC-FIRE] " + JSON.stringify({
				"case": c.label,
				"health": c.fullHealth,
				"inside": c.inside,
				"garrisoned": c.garrisoned,
				"chosen": c.chosen,
				"fallenAfter": fallen ? Math.round(now - this.neolithicFireStart) : null,
				"healthLeft": fallen ? 0 : Math.round(cmpHealth.GetHitpoints()),
				"attackersAlive": alive,
				"seconds": Math.round(now - this.neolithicFireStart),
				// A player's territory here would take the building from Gaia by decay.
				"territory": Engine.QueryInterface(SYSTEM_ENTITY, IID_TerritoryManager).GetOwner(c.x, c.z)
			}) + "\n");
		}
	}
};

{
	const settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	if (settings.validate)
		cmpTrigger.DoAfterDelay(100, "NeolithicHarnessValidate", { "templates": settings.validate, "keep": settings.keep, "techs": settings.techs });
	if (settings.scenario == "mechanics")
		cmpTrigger.DoAfterDelay(500, "NeolithicHarnessMechanicsSetup", {});
	if (settings.scenario == "hunting")
		cmpTrigger.DoAfterDelay(500, "NeolithicHarnessHuntingSetup", {});
	if (settings.scenario == "fire")
	{
		cmpTrigger.neolithicFireStart = 0.5;
		cmpTrigger.neolithicFireEnd = settings.minutes * 60 - 2;
		cmpTrigger.DoAfterDelay(500, "NeolithicHarnessFireSetup", {});
	}
	cmpTrigger.RegisterTrigger("OnTrainingFinished", "NeolithicHarnessTrained", { "enabled": true });
	cmpTrigger.DoAfterDelay(200, "NeolithicHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * 60000, "NeolithicHarnessReport", {}, settings.reportEvery * 60000);
	if (settings.minutes > 0)
		cmpTrigger.DoAfterDelay(settings.minutes * 60000, "NeolithicHarnessEnd", {});
}
