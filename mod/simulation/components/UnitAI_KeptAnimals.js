/**
 * Kept animals are slaughtered on an explicit order only.
 *
 * A gatherer who finishes a carcass, or who has just built a dropsite, looks
 * for the next supply nearby (UnitAI.FindNearbyResource); for meat, another
 * animal of the same template. That empties a flock of sheep in vanilla, and
 * would eat a dairy herd here: a live animal of class "Kept" (a cow that
 * grows and gives milk) is never picked that way. Carcasses keep the class
 * but have no Health, so butchers still go from one carcass to the next, and
 * slaughter animals (no "Kept" class) still go one after the other.
 *
 * Loaded after UnitAI.js: component scripts load in name order.
 */
{
	const baseFindNearbyResource = UnitAI.prototype.FindNearbyResource;
	const isLiveKeptAnimal = ent =>
		!!Engine.QueryInterface(ent, IID_Health) &&
		!!Engine.QueryInterface(ent, IID_Identity)?.HasClass("Kept");

	UnitAI.prototype.FindNearbyResource = function(position, filter)
	{
		return baseFindNearbyResource.call(this, position, (ent, type, template) =>
			filter(ent, type, template) && !isLiveKeptAnimal(ent));
	};

	Engine.ReRegisterComponentType(IID_UnitAI, "UnitAI", UnitAI);
}
