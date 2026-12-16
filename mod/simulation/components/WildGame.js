/**
 * Wild game that breeds up to a limit in each area, and herds that move
 * across the map.
 *
 * WildGame, on a wild animal's template, says how its species lives: how
 * many head the range of a herd holds (Cap head within Range metres), how
 * fast it breeds below that limit (BirthRate: births per head and
 * settlement), and, with Migration, how far its herds move. Only live
 * animals of Gaia carry it (a carcass is another entity, without it).
 *
 * WildGameManager, a system component, settles the whole map once a minute
 * (SETTLE_INTERVAL) rather than with a timer per animal. A herd is the
 * animals of one species linked by chains of neighbours within Range.
 * - Births: each animal counts the live animals of its species within
 *   Range (itself included). With at least MIN_HERD of them and fewer than
 *   Cap, it gives birth with the chance BirthRate * (1 - count / Cap), so
 *   that a herd grows like a population under a carrying capacity: fast
 *   while it is small, not at all at the limit. The young (an animal of the
 *   same template) appears next to its parent, where the parent's footprint
 *   finds free and passable ground for it. A herd hunted down to one animal
 *   breeds no more. The map as a whole holds at most CEILING times the
 *   species' head at the first settlement: herds that hunters scatter into
 *   several cannot fill the map.
 * - Cohesion: 0 A.D.'s animals roam at random, so a herd spreads out over a
 *   game; an animal at rest farther than a third of Range from the middle
 *   of its herd walks back towards it.
 * - Migration: every MIGRATE_EVERY settlements, each herd of a migrating
 *   species walks Distance metres in its species' heading, keeping its
 *   shape. The heading turns by up to a quarter turn each time and turns
 *   back from the edges of the map, so that herds wander across it.
 * Only animals at rest are sent walking (a fleeing or fighting animal is
 * left to what it does).
 *
 * Deterministic: it reads the simulation state on the simulation timer, and
 * its random draws (randFloat) go through Math.random, which the engine
 * replaces by the simulation's own generator.
 */
function WildGame() {}

WildGame.prototype.Schema =
	"<a:help>How a species of wild game breeds and moves (WildGameManager settles it).</a:help>" +
	"<a:example>" +
		"<Cap>8</Cap>" +
		"<Range>60</Range>" +
		"<BirthRate>0.1</BirthRate>" +
		"<Migration><Distance>150</Distance></Migration>" +
	"</a:example>" +
	"<element name='Cap' a:help='Head of the species that the range of a herd holds: no birth at or above it.'>" +
		"<data type='positiveInteger'/>" +
	"</element>" +
	"<element name='Range' a:help='Radius of a herd&apos;s range, in metres.'>" +
		"<ref name='positiveDecimal'/>" +
	"</element>" +
	"<element name='BirthRate' a:help='Births per head and settlement (a minute) in a small herd.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<optional>" +
		"<element name='Migration' a:help='The herds of the species move across the map.'>" +
			"<element name='Distance' a:help='Metres walked by a herd at each move.'>" +
				"<ref name='positiveDecimal'/>" +
			"</element>" +
		"</element>" +
	"</optional>";

WildGame.prototype.Init = function()
{
};

WildGame.prototype.GetCap = function()
{
	return +this.template.Cap;
};

WildGame.prototype.GetRange = function()
{
	return +this.template.Range;
};

WildGame.prototype.GetBirthRate = function()
{
	return +this.template.BirthRate;
};

/** Metres a herd walks at each move, or 0 for a species that stays where it is. */
WildGame.prototype.GetMigrationDistance = function()
{
	return this.template.Migration ? +this.template.Migration.Distance : 0;
};

Engine.RegisterComponentType(IID_WildGame, "WildGame", WildGame);


function WildGameManager() {}

WildGameManager.prototype.Schema = "<a:component type='system'/><empty/>";

/** Milliseconds between two settlements of the whole map. */
WildGameManager.prototype.SETTLE_INTERVAL = 60000;
/** Live animals of a species within its Range needed for a birth. */
WildGameManager.prototype.MIN_HERD = 2;
/** Most head of a species on the map, as a multiple of its head at the first settlement. */
WildGameManager.prototype.CEILING = 1.5;
/** Settlements between two moves of the migrating herds. */
WildGameManager.prototype.MIGRATE_EVERY = 3;
/** Metres kept from the edges of the map by migrating herds and by the young. */
WildGameManager.prototype.EDGE = 24;

WildGameManager.prototype.Init = function()
{
	this.settlements = 0;
	// Species (template name) -> heading of its herds, in radians.
	this.headings = {};
	// Species -> most head the map holds (CEILING times the head at the first settlement).
	this.ceilings = {};
	// Totals since the start, for reports.
	this.born = 0;
	this.moves = 0;
};

WildGameManager.prototype.OnInitGame = function()
{
	this.timer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).SetInterval(
		SYSTEM_ENTITY, IID_WildGameManager, "Settle", this.SETTLE_INTERVAL, this.SETTLE_INTERVAL, null);
};

/** Live wild animals of Gaia by species, each as { entity, position, game }. */
WildGameManager.prototype.GetSpecies = function()
{
	const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
	const species = new Map();
	for (const entity of Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetEntitiesByPlayer(0))
	{
		const game = Engine.QueryInterface(entity, IID_WildGame);
		if (!game)
			continue;
		const cmpPosition = Engine.QueryInterface(entity, IID_Position);
		const cmpHealth = Engine.QueryInterface(entity, IID_Health);
		if (!cmpPosition?.IsInWorld() || !cmpHealth || cmpHealth.GetHitpoints() <= 0)
			continue;
		const template = cmpTemplateManager.GetCurrentTemplateName(entity);
		if (!species.has(template))
			species.set(template, []);
		species.get(template).push({ "entity": entity, "position": cmpPosition.GetPosition2D(), "game": game });
	}
	return species;
};

/** Herds: arrays of animals linked by chains of neighbours within the species' Range. */
WildGameManager.prototype.GetHerds = function(animals)
{
	const range2 = animals[0].game.GetRange() * animals[0].game.GetRange();
	const taken = new Array(animals.length).fill(false);
	const herds = [];
	for (let i = 0; i < animals.length; ++i)
	{
		if (taken[i])
			continue;
		taken[i] = true;
		const herd = [animals[i]];
		for (let k = 0; k < herd.length; ++k)
			for (let j = 0; j < animals.length; ++j)
				if (!taken[j] && herd[k].position.distanceToSquared(animals[j].position) <= range2)
				{
					taken[j] = true;
					herd.push(animals[j]);
				}
		herds.push(herd);
	}
	return herds;
};

/** Whether a point lies inside the map, EDGE metres from its edge. */
WildGameManager.prototype.InsideMap = function(point)
{
	const size = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain).GetMapSize();
	if (Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager).GetLosCircular())
		return point.distanceTo(new Vector2D(size / 2, size / 2)) < size / 2 - this.EDGE;
	return point.x > this.EDGE && point.y > this.EDGE && point.x < size - this.EDGE && point.y < size - this.EDGE;
};

/** Whether an animal is at rest (idle, roaming or grazing), so that it may be sent walking. */
WildGameManager.prototype.AtRest = function(animal)
{
	return !!Engine.QueryInterface(animal.entity, IID_UnitAI)?.GetCurrentState()?.startsWith("INDIVIDUAL.IDLE");
};

WildGameManager.prototype.Walk = function(animal, goal)
{
	if (!this.InsideMap(goal))
		return;
	Engine.QueryInterface(animal.entity, IID_UnitAI).Walk(goal.x, goal.y, false);
	++this.moves;
};

WildGameManager.prototype.Settle = function()
{
	++this.settlements;
	for (const [template, animals] of this.GetSpecies())
	{
		this.ceilings[template] ??= Math.ceil(this.CEILING * animals.length);
		this.Breed(template, animals);
		const herds = this.GetHerds(animals);
		if (this.settlements % this.MIGRATE_EVERY == 0 && animals[0].game.GetMigrationDistance())
			this.Migrate(template, herds);
		else
			this.Gather(herds);
	}
};

WildGameManager.prototype.Breed = function(template, animals)
{
	const game = animals[0].game;
	const range2 = game.GetRange() * game.GetRange();
	const cap = game.GetCap();
	const rate = game.GetBirthRate();
	let room = this.ceilings[template] - animals.length;
	if (!rate || room <= 0)
		return;
	// Counted before any birth of this settlement, so that the order of the animals does not matter.
	const counts = animals.map(animal => animals.reduce((count, other) =>
		count + (animal.position.distanceToSquared(other.position) <= range2 ? 1 : 0), 0));
	animals.forEach((animal, i) => {
		if (room <= 0 || counts[i] < this.MIN_HERD || counts[i] >= cap ||
			randFloat(0, 1) >= rate * (1 - counts[i] / cap))
			return;
		if (this.SpawnYoung(template, animal.entity))
		{
			++this.born;
			--room;
		}
	});
};

/** A young animal next to its parent, where there is room; false when there is none. */
WildGameManager.prototype.SpawnYoung = function(template, parent)
{
	const young = Engine.AddEntity(template);
	if (young == INVALID_ENTITY)
		return false;
	const point = Engine.QueryInterface(parent, IID_Footprint)?.PickSpawnPoint(young);
	// An entity that moves must never stand outside the map, even for a turn (CCmpUnitMotion_System.cpp).
	if (!point || point.y == -1 || !this.InsideMap(new Vector2D(point.x, point.z)))
	{
		Engine.DestroyEntity(young);
		return false;
	}
	const cmpPosition = Engine.QueryInterface(young, IID_Position);
	cmpPosition.JumpTo(point.x, point.z);
	cmpPosition.SetYRotation(randFloat(-Math.PI, Math.PI));
	Engine.QueryInterface(young, IID_Ownership)?.SetOwner(0);
	return true;
};

WildGameManager.prototype.HerdCentre = function(herd)
{
	const centre = new Vector2D(0, 0);
	for (const animal of herd)
		centre.add(animal.position);
	return centre.div(herd.length);
};

/** Animals at rest that strayed from the middle of their herd walk back towards it. */
WildGameManager.prototype.Gather = function(herds)
{
	for (const herd of herds)
	{
		if (herd.length < 2)
			continue;
		const centre = this.HerdCentre(herd);
		const reach = herd[0].game.GetRange() / 3;
		for (const animal of herd)
			if (animal.position.distanceTo(centre) > reach && this.AtRest(animal))
				this.Walk(animal, Vector2D.add(centre, Vector2D.sub(animal.position, centre).normalize().mult(reach / 3)));
	}
};

WildGameManager.prototype.Migrate = function(template, herds)
{
	const distance = herds[0][0].game.GetMigrationDistance();
	let heading = (this.headings[template] ?? randFloat(-Math.PI, Math.PI)) + randFloat(-Math.PI / 4, Math.PI / 4);
	for (const herd of herds)
	{
		const centre = this.HerdCentre(herd);
		// Away from the edges: turn back, then a little aside, until the herd's goal is inside the map.
		let step = new Vector2D(distance * Math.sin(heading), distance * Math.cos(heading));
		for (let turn = 0; turn < 8 && !this.InsideMap(Vector2D.add(centre, step)); ++turn)
		{
			heading += turn ? Math.PI / 4 : Math.PI;
			step = new Vector2D(distance * Math.sin(heading), distance * Math.cos(heading));
		}
		if (!this.InsideMap(Vector2D.add(centre, step)))
			continue;
		// The herd closes up on the way: each animal keeps a third of its offset from the middle.
		for (const animal of herd)
			if (this.AtRest(animal))
				this.Walk(animal, Vector2D.add(centre, step).add(Vector2D.sub(animal.position, centre).mult(1 / 3)));
	}
	this.headings[template] = heading;
};

/** For reports: births and walks ordered since the start, settlements made. */
WildGameManager.prototype.GetTotals = function()
{
	return { "born": this.born, "moves": this.moves, "settlements": this.settlements };
};

Engine.RegisterSystemComponentType(IID_WildGameManager, "WildGameManager", WildGameManager);
