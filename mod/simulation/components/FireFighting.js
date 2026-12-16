/**
 * FireFighting: the people inside a building fight a fire set to it.
 *
 * Each person garrisoned in the building (class Human: workers, soldiers, heroes; not
 * animals) adds PerOccupant to its Fire resistance (Resistance_Fire.js), so that an empty
 * building burns and a garrisoned one holds. 0 A.D.'s resistance divides damage by 0.9 to the
 * power of the resistance: with 5 a person, one person inside lets 59 % of the fire through,
 * three 21 %, five 7 %.
 */
function FireFighting() {}

FireFighting.prototype.Schema =
	"<a:help>Each person inside the entity adds to its Fire resistance.</a:help>" +
	"<a:example>" +
		"<PerOccupant>5</PerOccupant>" +
	"</a:example>" +
	"<element name='PerOccupant' a:help='Fire resistance added by each person (class Human) garrisoned inside.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>";

FireFighting.prototype.Init = function()
{
};

/** @return {number} - The people inside fighting the fire. */
FireFighting.prototype.GetFighters = function()
{
	const cmpGarrisonHolder = Engine.QueryInterface(this.entity, IID_GarrisonHolder);
	if (!cmpGarrisonHolder)
		return 0;
	return cmpGarrisonHolder.GetEntities().filter(entity =>
		Engine.QueryInterface(entity, IID_Identity)?.HasClass("Human")).length;
};

/** @return {number} - The Fire resistance the people inside add. */
FireFighting.prototype.GetResistance = function()
{
	const fighters = this.GetFighters();
	return fighters && fighters * ApplyValueModificationsToEntity("FireFighting/PerOccupant", +this.template.PerOccupant, this.entity);
};

Engine.RegisterComponentType(IID_FireFighting, "FireFighting", FireFighting);
