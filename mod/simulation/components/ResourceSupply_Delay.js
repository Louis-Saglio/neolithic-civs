/**
 * A Change of a resource supply may wait before it starts: carcasses rot only
 * after a while.
 *
 * 0 A.D.'s ResourceSupply runs each Change (regrowth, decay) on a timer whose
 * first tick comes one Interval after the state matches. A Change with
 * `Delay` (milliseconds) has no tick before Delay has passed since the supply
 * was created; a carcass is a new entity, created at the animal's death, so a
 * `Rotting` Change with `Delay` 60000 leaves a fresh carcass whole for a
 * minute. After that, the Change runs as in 0 A.D. (a `State` of
 * `dead notGathered` stops it while someone butchers the carcass).
 *
 * Loaded after ResourceSupply.js: component scripts load in name order.
 * Deterministic: it reads only the simulation timer.
 */
{
	const intervalSchema = "<element name='Interval' a:help='The interval in milliseconds.'>";
	if (ResourceSupply.prototype.Schema.indexOf(intervalSchema) == -1)
		error("ResourceSupply_Delay: the Change schema of ResourceSupply has changed");
	ResourceSupply.prototype.Schema = ResourceSupply.prototype.Schema.replace(intervalSchema,
		"<optional>" +
			"<element name='Delay' a:help='Milliseconds after the creation of the supply before the first change (a carcass: after the death).'>" +
				"<data type='nonNegativeInteger'/>" +
			"</element>" +
		"</optional>" +
		intervalSchema);

	const baseInit = ResourceSupply.prototype.Init;
	ResourceSupply.prototype.Init = function()
	{
		baseInit.call(this);
		if (this.template.Change)
			this.createdAt = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
	};

	ResourceSupply.prototype.StartTimer = function(changeKey)
	{
		if (this.timers[changeKey])
			return;

		const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
		const change = this.template.Change[changeKey];
		const interval = ApplyValueModificationsToEntity("ResourceSupply/Change/" + changeKey + "/Interval", +(change.Interval || 1000), this.entity);
		const wait = change.Delay ? Math.max(0, this.createdAt + +change.Delay - cmpTimer.GetTime()) : 0;
		this.timers[changeKey] = cmpTimer.SetInterval(this.entity, IID_ResourceSupply, "TimerTick", wait + interval, interval, changeKey);
	};

	Engine.ReRegisterComponentType(IID_ResourceSupply, "ResourceSupply", ResourceSupply);
}
