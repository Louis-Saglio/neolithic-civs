/**
 * Neolithic harness: every few game minutes, prints the state of each player
 * as one "[NEOLITHIC] {json}" line on stdout (phase, population, entities by
 * template, soldiers inside enemy territory, combat statistics); ends the
 * game after the set number of minutes. With "validate", it first creates
 * one entity of every listed template for player 1 and loads every
 * technology and aura, so that schema and missing-file errors of the whole
 * mod show in one run (in a visual run they stay on the map). Settings: simulation/data/neolithic_harness.json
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
		if (!template || template.startsWith("foundation|"))
			continue;
		const name = template.replace(/^.*\|/, "");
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
		"enemyUnitsKilled": statistics.enemyUnitsKilled.total,
		"unitsLost": statistics.unitsLost.total,
		"enemyBuildingsDestroyed": statistics.enemyBuildingsDestroyed.total,
		"enemyBuildingsCaptured": statistics.buildingsCaptured.total,
		"buildingsLost": statistics.buildingsLost.total,
		"researched": Array.from(cmpTechnologyManager.GetResearchedTechs()).filter(tech => !tech.startsWith("phase_village")).length,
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
	print("[NEOLITHIC-VALIDATE] " + JSON.stringify({ "templates": templates.length, "failed": failed, "techs": techs, "auras": auras }) + "\n");
};

{
	const settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	if (settings.validate)
		cmpTrigger.DoAfterDelay(100, "NeolithicHarnessValidate", { "templates": settings.validate, "keep": settings.keep });
	cmpTrigger.DoAfterDelay(200, "NeolithicHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * 60000, "NeolithicHarnessReport", {}, settings.reportEvery * 60000);
	if (settings.minutes > 0)
		cmpTrigger.DoAfterDelay(settings.minutes * 60000, "NeolithicHarnessEnd", {});
}
