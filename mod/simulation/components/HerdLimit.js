/**
 * HerdLimit: an entity limit that follows the player's population.
 *
 * On the player entity, next to EntityLimits. Every Interval milliseconds it
 * sets the limit of Category to one head per PopulationPerHead population
 * (rounded down), and never less than Min. 0 A.D.'s EntityLimits only knows
 * fixed limits and integer steps per owned entity of a class; a share of the
 * population is out of its reach.
 *
 * The category must be listed in the player's EntityLimits/Limits (that
 * component only counts the categories it lists) and must have no
 * LimitChangers: this component overwrites the limit. A limit that falls
 * under the count kills nothing; it only refuses new units.
 *
 * Technologies change "HerdLimit/PopulationPerHead" with a modification that
 * has no "affects" (it then reaches the player entity).
 *
 * Deterministic: it reads only the simulation state, on the simulation timer.
 */
function HerdLimit() {}

HerdLimit.prototype.Schema =
	"<a:help>Sets an entity limit of the player from its population count.</a:help>" +
	"<a:example>" +
		"<Category>Cattle</Category>" +
		"<PopulationPerHead>5</PopulationPerHead>" +
		"<Min>2</Min>" +
		"<Interval>2000</Interval>" +
	"</a:example>" +
	"<element name='Category' a:help='EntityLimits category (TrainingRestrictions/Category of the animals).'>" +
		"<text/>" +
	"</element>" +
	"<element name='PopulationPerHead' a:help='Population needed for each head.'>" +
		"<ref name='positiveDecimal'/>" +
	"</element>" +
	"<element name='Min' a:help='Lowest limit, whatever the population.'>" +
		"<data type='nonNegativeInteger'/>" +
	"</element>" +
	"<element name='Interval' a:help='Milliseconds between two updates of the limit.'>" +
		"<data type='positiveInteger'/>" +
	"</element>";

HerdLimit.prototype.Init = function()
{
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	this.timer = cmpTimer.SetInterval(this.entity, IID_HerdLimit, "Update", 0, +this.template.Interval, null);
};

HerdLimit.prototype.GetCategory = function()
{
	return this.template.Category;
};

HerdLimit.prototype.GetPopulationPerHead = function()
{
	return ApplyValueModificationsToEntity("HerdLimit/PopulationPerHead", +this.template.PopulationPerHead, this.entity);
};

HerdLimit.prototype.ComputeLimit = function()
{
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	if (!cmpPlayer)
		return +this.template.Min;
	return Math.max(+this.template.Min, Math.floor(cmpPlayer.GetPopulationCount() / this.GetPopulationPerHead()));
};

HerdLimit.prototype.Update = function()
{
	const cmpEntityLimits = Engine.QueryInterface(this.entity, IID_EntityLimits);
	const category = this.template.Category;
	// EntityLimits has no setter in 0.28: its limits are a plain serialised map.
	// An undefined limit is a lifted one (LimitRemovers): leave it alone.
	if (!cmpEntityLimits || cmpEntityLimits.limit[category] === undefined)
		return;
	cmpEntityLimits.limit[category] = this.ComputeLimit();
};

Engine.RegisterComponentType(IID_HerdLimit, "HerdLimit", HerdLimit);
