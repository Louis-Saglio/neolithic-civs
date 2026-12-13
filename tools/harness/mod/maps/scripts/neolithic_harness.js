/**
 * Neolithic harness: every few game minutes, prints the state of each player
 * as one "[NEOLITHIC] {json}" line on stdout (phase, population, entities by
 * template, soldiers inside enemy territory, combat statistics); ends the
 * game after the set number of minutes. With "validate", it first creates
 * one entity of every listed template for player 1 and loads every
 * technology and aura and researches the mod's technologies, so that schema,
 * missing-file and modification errors of the whole mod show in one run (in a visual run they stay on the map). Settings: simulation/data/neolithic_harness.json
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
	let soldiers = 0;
	let soldiersInEnemyTerritory = 0;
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
		if (!cmpIdentity?.HasClass("Soldier"))
			continue;
		++soldiers;
		const cmpPosition = Engine.QueryInterface(entity, IID_Position);
		if (!cmpPosition?.IsInWorld())
			continue;
		const position = cmpPosition.GetPosition2D();
		const owner = cmpTerritoryManager.GetOwner(position.x, position.y);
		if (owner > 0 && owner != player && QueryPlayerIDInterface(player, IID_Diplomacy).IsEnemy(owner))
			++soldiersInEnemyTerritory;
	}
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
		"soldiersInEnemyTerritory": soldiersInEnemyTerritory,
		"trained": statistics.unitsTrained.total,
		"soldiersTrained": statistics.unitsTrained.Infantry || 0,
		// Only "trained" keeps a total; the other counters are per class ("Unit", "Structure").
		"enemyUnitsKilled": statistics.enemyUnitsKilled.Unit,
		"unitsLost": statistics.unitsLost.Unit,
		"enemyBuildingsDestroyed": statistics.enemyBuildingsDestroyed.Structure,
		"enemyBuildingsCaptured": statistics.buildingsCaptured.Structure,
		"buildingsLost": statistics.buildingsLost.Structure,
		"researched": Array.from(cmpTechnologyManager.GetResearchedTechs()).filter(tech => !tech.startsWith("phase_village")).length,
		"gathered": Object.fromEntries(Object.entries(statistics.resourcesGathered).filter(([, amount]) => typeof amount == "number").map(([type, amount]) => [type, Math.round(amount)])),
		"counts": counts
	};
};

Trigger.prototype.NeolithicHarnessReport = function()
{
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const players = [];
	for (let player = 1; player < cmpPlayerManager.GetNumPlayers(); ++player)
		players.push(this.NeolithicHarnessPlayerState(player));
	const time = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
	print("[NEOLITHIC] " + JSON.stringify({ "minute": time / 60000, "players": players }) + "\n");
};

Trigger.prototype.NeolithicHarnessEnd = function()
{
	this.NeolithicHarnessReport();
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
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centre = cmpRangeManager.GetEntitiesByPlayer(1).find(entity =>
		Engine.QueryInterface(entity, IID_Identity)?.HasClass("CivCentre"));
	const origin = Engine.QueryInterface(centre, IID_Position).GetPosition2D();
	const failed = [];
	// A grid of 8 columns, 30 m apart, starting 50 m from the civic centre towards the map centre.
	const half = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize() / 2;
	const forward = new Vector2D(half - origin.x, half - origin.y).normalize();
	const side = forward.perpendicular();
	templates.forEach((template, index) => {
		const entity = Engine.AddEntity(template);
		if (entity == INVALID_ENTITY)
		{
			failed.push(template);
			return;
		}
		Engine.QueryInterface(entity, IID_Ownership)?.SetOwner(1);
		const row = Math.floor(index / 8);
		const column = index % 8 - 3.5;
		const position = Vector2D.add(origin, Vector2D.mult(forward, 50 + 30 * row)).add(Vector2D.mult(side, 30 * column));
		Engine.QueryInterface(entity, IID_Position)?.JumpTo(position.x, position.y);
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
 * It places a Ritual enclosure, a full Longhouse with two Cows in its byre,
 * an Elder inside and one outside the territory and a Daughter hamlet, and
 * after a few seconds prints what the engine computes for them.
 */
Trigger.prototype.NeolithicHarnessMechanicsSetup = function()
{
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centreOf = player => cmpRangeManager.GetEntitiesByPlayer(player).find(entity =>
		Engine.QueryInterface(entity, IID_Identity)?.HasClass("CivCentre"));
	const own = Engine.QueryInterface(centreOf(1), IID_Position).GetPosition2D();
	const enemy = Engine.QueryInterface(centreOf(2), IID_Position).GetPosition2D();
	const spawn = (template, x, z) => {
		const entity = Engine.AddEntity(template);
		Engine.QueryInterface(entity, IID_Ownership).SetOwner(1);
		Engine.QueryInterface(entity, IID_Position).JumpTo(x, z);
		return entity;
	};
	const toward = Vector2D.sub(enemy, own).normalize();
	const at = distance => Vector2D.add(own, Vector2D.mult(toward, distance));
	let point = at(-60);
	const enclosure = spawn("structures/lbk/ritual_enclosure", point.x, point.y);
	point = at(45);
	const longhouse = spawn("structures/lbk/longhouse_stage3", point.x, point.y);
	const cows = [0, 1].map(() => spawn("units/lbk/cow", point.x + 8, point.y));
	const garrisoned = cows.map(cow => Engine.QueryInterface(cow, IID_Garrisonable).Garrison(longhouse));
	point = at(30);
	const elderIn = spawn("units/lbk/support_healer", point.x, point.y);
	const soldierIn = spawn("units/lbk/infantry_adze_b", point.x + 3, point.y);
	point = Vector2D.add(enemy, Vector2D.mult(toward, -20));
	const elderOut = spawn("units/lbk/support_healer", point.x, point.y);
	this.neolithicMechanics = { enclosure, longhouse, cows, garrisoned, elderIn, soldierIn, elderOut };
	this.DoAfterDelay(5000, "NeolithicHarnessMechanicsReport", {});
};

Trigger.prototype.NeolithicHarnessMechanicsReport = function()
{
	const m = this.neolithicMechanics;
	const value = (path, base, entity) => ApplyValueModificationsToEntity(path, base, entity);
	print("[NEOLITHIC-MECHANICS] " + JSON.stringify({
		"cowsGarrisonedInByre": m.garrisoned,
		"byreTrickle": Engine.QueryInterface(m.longhouse, IID_ResourceTrickle).GetRates(),
		"elderHealInTerritory": Engine.QueryInterface(m.elderIn, IID_Heal).GetHealth(),
		"elderHealOutside": Engine.QueryInterface(m.elderOut, IID_Heal).GetHealth(),
		"soldierIdleRegenInTerritory": value("Health/IdleRegenRate", 0, m.soldierIn),
		"startingCows": Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetEntitiesByPlayer(1).filter(entity =>
			Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager).GetCurrentTemplateName(entity) == "units/lbk/cow").length - m.cows.length,
		"structureHealthFactor": value("Health/Max", 1000, m.longhouse) / 1000,
		"barterBuyFlint": QueryPlayerIDInterface(1).GetBarterMultiplier().buy.metal
	}) + "\n");
};

{
	const settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	if (settings.validate)
		cmpTrigger.DoAfterDelay(100, "NeolithicHarnessValidate", { "templates": settings.validate, "keep": settings.keep, "techs": settings.techs });
	if (settings.scenario == "mechanics")
		cmpTrigger.DoAfterDelay(500, "NeolithicHarnessMechanicsSetup", {});
	cmpTrigger.DoAfterDelay(200, "NeolithicHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * 60000, "NeolithicHarnessReport", {}, settings.reportEvery * 60000);
	if (settings.minutes > 0)
		cmpTrigger.DoAfterDelay(settings.minutes * 60000, "NeolithicHarnessEnd", {});
}
