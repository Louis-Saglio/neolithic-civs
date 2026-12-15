/**
 * PhaseLimit: an entity limit that grows with the phases.
 *
 * On the player entity, next to EntityLimits. Every Interval milliseconds it
 * sets the limit of Category to the number of Limits (a list of three, for
 * the village, town and city phases) of the phase the player has reached.
 * 0 A.D.'s EntityLimits only knows fixed limits and steps per owned entity of
 * a class (LimitChangers); a technology cannot change a limit. The Cardial
 * Pioneer camp uses it: one camp in the village phase, two in the town phase,
 * three in the city phase.
 *
 * The category must be listed in the player's EntityLimits/Limits (that
 * component only counts the categories it lists) and must have no
 * LimitChangers: this component overwrites the limit. A limit never falls,
 * since phases are not lost.
 *
 * Deterministic: it reads only the simulation state, on the simulation timer.
 */
function PhaseLimit() {}

PhaseLimit.prototype.Schema =
	"<a:help>Sets an entity limit of the player from the phase reached.</a:help>" +
	"<a:example>" +
		"<Category>PioneerCamp</Category>" +
		"<Limits>1 2 3</Limits>" +
		"<Interval>2000</Interval>" +
	"</a:example>" +
	"<element name='Category' a:help='EntityLimits category (BuildRestrictions/Category of the buildings).'>" +
		"<text/>" +
	"</element>" +
	"<element name='Limits' a:help='Limit in the village, town and city phases.'>" +
		"<text/>" +
	"</element>" +
	"<element name='Interval' a:help='Milliseconds between two updates of the limit.'>" +
		"<data type='positiveInteger'/>" +
	"</element>";

PhaseLimit.prototype.PHASES = ["phase_town", "phase_city"];

PhaseLimit.prototype.Init = function()
{
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	this.timer = cmpTimer.SetInterval(this.entity, IID_PhaseLimit, "Update", 0, +this.template.Interval, null);
};

/** The index of the phase reached: 0 village, 1 town, 2 city. */
PhaseLimit.prototype.PhaseIndex = function()
{
	const cmpTechnologyManager = Engine.QueryInterface(this.entity, IID_TechnologyManager);
	if (!cmpTechnologyManager)
		return 0;
	let index = 0;
	for (let i = 0; i < this.PHASES.length; ++i)
		if (cmpTechnologyManager.IsTechnologyResearched(this.PHASES[i]))
			index = i + 1;
	return index;
};

PhaseLimit.prototype.ComputeLimit = function()
{
	const limits = this.template.Limits.split(/\s+/).filter(s => s.length).map(Number);
	return limits[Math.min(this.PhaseIndex(), limits.length - 1)];
};

PhaseLimit.prototype.Update = function()
{
	const cmpEntityLimits = Engine.QueryInterface(this.entity, IID_EntityLimits);
	const category = this.template.Category;
	// EntityLimits has no setter in 0.28: its limits are a plain serialised map.
	// An undefined limit is a lifted one (LimitRemovers): leave it alone.
	if (!cmpEntityLimits || cmpEntityLimits.limit[category] === undefined)
		return;
	cmpEntityLimits.limit[category] = this.ComputeLimit();
};

Engine.RegisterComponentType(IID_PhaseLimit, "PhaseLimit", PhaseLimit);
