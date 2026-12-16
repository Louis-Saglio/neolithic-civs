/**
 * Neolithic harness, units: scripted fights and the comeback test
 * (docs/DEVELOPER_GUIDE.md, "Running games"). Settings: the "units" entry of
 * simulation/data/neolithic_harness.json (written by tools/run.py from
 * --fights FILE or --comeback).
 *
 * Fights: each fight spawns side "a" for player 1 and side "b" for player 2
 * (lists of [template, count]) facing each other "distance" metres apart, on
 * a grid round the map centre, far from the villages. Both sides walk and
 * fight towards the other ("mode": "attack"), or only side a does while side b
 * stays where it is ("mode": "raid": idle workers caught in the open). Every
 * second the harness counts the living; a fight ends when a side is gone or at
 * "seconds", and prints one "[NEOLITHIC-FIGHT] {json}" line: the survivors and
 * their health on each side, the time, and side b's losses per minute. A
 * promoted unit is followed to its new entity.
 * Run without AI (--ai none) so that nobody else gives orders.
 *
 * Comeback: at "minute", the player (0: every player) loses every soldier,
 * champion and dog and half of its workers, and its stores are set to
 * 300 food and 300 wood; the templates in "disable" are taken from player
 * "disablePlayer" (to compare a rebuild without club soldiers). The
 * ordinary report lines then show the recovery.
 */
Trigger.prototype.NeolithicUnitsFightsSetup = function(data)
{
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const centre = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize() / 2;
	const spawn = (template, x, z, owner) => {
		const entity = Engine.AddEntity(template);
		Engine.QueryInterface(entity, IID_Ownership).SetOwner(owner);
		Engine.QueryInterface(entity, IID_Position).JumpTo(x, z);
		return entity;
	};
	// Rows of eight, 2.5 m apart, the side's front towards the enemy.
	const place = (side, x, z, owner, facing) => {
		const entities = [];
		for (const [template, count] of side)
		{
			if (!cmpTemplateManager.TemplateExists(template))
			{
				print("[NEOLITHIC-FIGHT] " + JSON.stringify({ "error": "no template " + template }) + "\n");
				continue;
			}
			for (let k = 0; k < count; ++k)
			{
				const n = entities.length;
				entities.push(spawn(template, x - facing * 2.5 * Math.floor(n / 8), z + 2.5 * (n % 8 - 3.5), owner));
			}
		}
		return entities;
	};
	this.neolithicFights = data.fights.map((fight, i) => {
		const x = centre + ((i % 4) - 1.5) * 130;
		const z = centre + (Math.floor(i / 4) % 3 - 1) * 150;
		const distance = fight.distance || 40;
		const a = place(fight.a, x - distance / 2, z, 1, 1);
		const b = place(fight.b, x + distance / 2, z, 2, -1);
		return {
			"name": fight.name, "mode": fight.mode || "attack", "seconds": fight.seconds || 180,
			"a": a, "b": b, "x": x, "z": z, "distance": distance, "start": 0, "done": false,
			"health": (entities => entities.reduce((sum, entity) => sum + (Engine.QueryInterface(entity, IID_Health)?.GetMaxHitpoints() || 0), 0)),
			"cost": this.NeolithicUnitsCost(a.concat([])), "costB": this.NeolithicUnitsCost(b)
		};
	});
	this.DoAfterDelay(500, "NeolithicUnitsFightsStart", {});
};

/** A promotion replaces the unit by a new entity: follow it. */
Trigger.prototype.NeolithicUnitsRenamed = function(data)
{
	for (const fight of this.neolithicFights || [])
		for (const side of [fight.a, fight.b])
		{
			const i = side.indexOf(data.entity);
			if (i != -1)
				side[i] = data.newentity;
		}
};

Trigger.prototype.NeolithicUnitsCost = function(entities)
{
	let sum = 0;
	for (const entity of entities)
	{
		const costs = Engine.QueryInterface(entity, IID_Cost)?.GetResourceCosts() || {};
		for (const type in costs)
			sum += costs[type];
	}
	return sum;
};

Trigger.prototype.NeolithicUnitsFightsStart = function()
{
	const time = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
	for (const fight of this.neolithicFights)
	{
		fight.start = time;
		fight.maxHealthA = fight.health(fight.a);
		fight.maxHealthB = fight.health(fight.b);
		const order = (entities, x) => {
			for (const entity of entities)
				Engine.QueryInterface(entity, IID_UnitAI)?.WalkAndFight(x, fight.z, { "attack": ["Unit"] }, false);
		};
		order(fight.a, fight.x + fight.distance / 2 + 20);
		if (fight.mode == "attack")
			order(fight.b, fight.x - fight.distance / 2 - 20);
	}
	this.DoRepeatedly(1000, "NeolithicUnitsFightsTick", {}, 1000);
};

Trigger.prototype.NeolithicUnitsFightsTick = function()
{
	const time = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
	const alive = entities => entities.filter(entity => !!Engine.QueryInterface(entity, IID_Health));
	const health = entities => alive(entities).reduce((sum, entity) => sum + Engine.QueryInterface(entity, IID_Health).GetHitpoints(), 0);
	for (const fight of this.neolithicFights)
	{
		if (fight.done)
			continue;
		const a = alive(fight.a);
		const b = alive(fight.b);
		const seconds = (time - fight.start) / 1000;
		if (a.length && b.length && seconds < fight.seconds)
			continue;
		fight.done = true;
		const lostB = fight.b.length - b.length;
		print("[NEOLITHIC-FIGHT] " + JSON.stringify({
			"name": fight.name,
			"seconds": Math.round(seconds),
			"winner": !b.length && a.length ? "a" : !a.length && b.length ? "b" : "none",
			"a": [a.length, fight.a.length], "b": [b.length, fight.b.length],
			"healthA": Math.round(100 * health(fight.a) / fight.maxHealthA),
			"healthB": Math.round(100 * health(fight.b) / fight.maxHealthB),
			"costA": fight.cost, "costB": fight.costB,
			"lostBPerMinute": Math.round(10 * lostB / Math.max(seconds, 1) * 60) / 10
		}) + "\n");
	}
};

Trigger.prototype.NeolithicUnitsComeback = function(data)
{
	const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
	const players = data.player ? [data.player] : [...Array(cmpPlayerManager.GetNumPlayers()).keys()].slice(1);
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	for (const player of players)
	{
		let workers = 0;
		const lost = { "soldiers": 0, "workers": 0 };
		for (const entity of cmpRangeManager.GetEntitiesByPlayer(player))
		{
			const cmpIdentity = Engine.QueryInterface(entity, IID_Identity);
			if (!cmpIdentity || !Engine.QueryInterface(entity, IID_UnitAI))
				continue;
			if (cmpIdentity.HasClass("Soldier") || cmpIdentity.HasClass("Dog"))
			{
				Engine.QueryInterface(entity, IID_Health)?.Kill();
				++lost.soldiers;
			}
			else if (cmpIdentity.HasClass("Support") && cmpIdentity.HasClass("Worker") && workers++ % 2 == 0)
			{
				Engine.QueryInterface(entity, IID_Health)?.Kill();
				++lost.workers;
			}
		}
		const cmpPlayer = QueryPlayerIDInterface(player);
		cmpPlayer.SetResourceCounts({ "food": 300, "wood": 300, "stone": 0, "metal": 0 });
		if (player == data.disablePlayer)
			for (const template of data.disable)
				cmpPlayer.AddDisabledTemplate(template);
		print("[NEOLITHIC-COMEBACK] " + JSON.stringify({ "player": player, "lost": lost,
			"disabled": player == data.disablePlayer ? data.disable : [] }) + "\n");
	}
};

{
	const settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json").units;
	const cmpTrigger = Engine.QueryInterface(SYSTEM_ENTITY, IID_Trigger);
	if (settings?.fights)
	{
		cmpTrigger.DoAfterDelay(300, "NeolithicUnitsFightsSetup", { "fights": settings.fights });
		cmpTrigger.RegisterTrigger("OnEntityRenamed", "NeolithicUnitsRenamed", { "enabled": true });
	}
	if (settings?.comeback)
		cmpTrigger.DoAfterDelay(settings.comeback.minute * 60000, "NeolithicUnitsComeback", settings.comeback);
}
