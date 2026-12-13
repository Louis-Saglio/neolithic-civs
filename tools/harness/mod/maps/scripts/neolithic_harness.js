/**
 * Neolithic harness: every few game minutes, prints the state of each player
 * as one "[NEOLITHIC] {json}" line on stdout (phase, population, entities by
 * template, soldiers inside enemy territory, combat statistics); ends the
 * game after the set number of minutes. Settings:
 * simulation/data/neolithic_harness.json (written by tools/run.py).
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

{
	const settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json");
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	cmpTrigger.DoAfterDelay(200, "NeolithicHarnessReport", {});
	cmpTrigger.DoRepeatedly(settings.reportEvery * 60000, "NeolithicHarnessReport", {}, settings.reportEvery * 60000);
	if (settings.minutes > 0)
		cmpTrigger.DoAfterDelay(settings.minutes * 60000, "NeolithicHarnessEnd", {});
}
