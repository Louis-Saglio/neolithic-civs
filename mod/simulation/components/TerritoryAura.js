/**
 * TerritoryAura: an aura over the owner's territory.
 *
 * Every Interval milliseconds, the owner's entities that match an aura's
 * "affects" classes and stand inside the owner's territory get the aura's
 * modifications; entities that left the territory (or changed owner) lose
 * them. The auras are ordinary files of simulation/data/auras/, of which only
 * "affects" and "modifications" are read.
 *
 * Used by the Linear Pottery Ritual enclosure, whose effect is "an aura over
 * the player's territory" (docs/civs/linear-pottery.md, section 9): 0 A.D.'s
 * auras reach a range or the whole map, not a territory.
 *
 * Deterministic: it reads only the simulation state, on the simulation timer.
 */
function TerritoryAura() {}

TerritoryAura.prototype.Schema =
	"<a:help>Applies auras to the owner's entities inside the owner's territory.</a:help>" +
	"<a:example>" +
		"<Auras datatype='tokens'>structures/lbk_enclosure_elders</Auras>" +
		"<Interval>1000</Interval>" +
	"</a:example>" +
	"<element name='Auras' a:help='Auras (simulation/data/auras) applied in the territory.'>" +
		"<attribute name='datatype'>" +
			"<value>tokens</value>" +
		"</attribute>" +
		"<text/>" +
	"</element>" +
	"<element name='Interval' a:help='Milliseconds between two checks of who stands in the territory.'>" +
		"<data type='positiveInteger'/>" +
	"</element>";

TerritoryAura.prototype.Init = function()
{
	// Entities that carry the modifications, by aura name.
	this.affected = {};
	for (const name of this.GetAuraNames())
		this.affected[name] = [];
	this.timer = undefined;
};

TerritoryAura.prototype.GetAuraNames = function()
{
	return this.template.Auras._string.split(/\s+/).filter(name => name);
};

TerritoryAura.prototype.ModifierID = function(name)
{
	return "TerritoryAura/" + this.entity + "/" + name;
};

TerritoryAura.prototype.OnOwnershipChanged = function(msg)
{
	this.Clear();
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	if (this.timer !== undefined)
	{
		cmpTimer.CancelTimer(this.timer);
		this.timer = undefined;
	}
	if (msg.to > 0)
		this.timer = cmpTimer.SetInterval(this.entity, IID_TerritoryAura, "Tick", 0, +this.template.Interval, null);
};

TerritoryAura.prototype.Clear = function()
{
	const cmpModifiersManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager);
	for (const name in this.affected)
	{
		for (const entity of this.affected[name])
			cmpModifiersManager.RemoveAllModifiers(this.ModifierID(name), entity);
		this.affected[name] = [];
	}
};

TerritoryAura.prototype.Tick = function()
{
	const owner = Engine.QueryInterface(this.entity, IID_Ownership)?.GetOwner();
	if (!(owner > 0))
		return;
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const cmpTerritoryManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TerritoryManager);
	const cmpModifiersManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_ModifiersManager);
	const inTerritory = cmpRangeManager.GetEntitiesByPlayer(owner).filter(entity => {
		const cmpPosition = Engine.QueryInterface(entity, IID_Position);
		if (!cmpPosition?.IsInWorld())
			return false;
		const position = cmpPosition.GetPosition2D();
		return cmpTerritoryManager.GetOwner(position.x, position.y) == owner;
	});
	for (const name of this.GetAuraNames())
	{
		const aura = AuraTemplates.Get(name);
		const id = this.ModifierID(name);
		const targets = inTerritory.filter(entity => {
			const cmpIdentity = Engine.QueryInterface(entity, IID_Identity);
			return cmpIdentity && MatchesClassList(cmpIdentity.GetClassesList(), aura.affects);
		});
		for (const entity of this.affected[name])
			if (targets.indexOf(entity) == -1)
				cmpModifiersManager.RemoveAllModifiers(id, entity);
		const derived = DeriveModificationsFromTech({ "modifications": aura.modifications, "affects": aura.affects });
		for (const entity of targets)
			if (this.affected[name].indexOf(entity) == -1)
				cmpModifiersManager.AddModifiers(id, derived, entity);
		this.affected[name] = targets;
	}
};

Engine.RegisterComponentType(IID_TerritoryAura, "TerritoryAura", TerritoryAura);
