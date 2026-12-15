/**
 * StartingShip: a boat afloat near the civic centre at the start of the game.
 *
 * On the player entity. Shortly after the game starts, it looks for water at
 * least MinDepth deep (and as deep a few metres around, so that a small boat
 * can move) on rings round the player's first civic centre, from MinDistance
 * to MaxDistance, and puts one Template there, owned by the player. With no
 * such water (a dry map) or no civic centre (nomad start), nothing happens.
 * The Cardial start with a Fishing canoe (docs/civs/cardial.md, section 3).
 *
 * Runs once, in the simulation (so on every map, random or not), after the
 * map's entities exist. Deterministic: rings and angles in a fixed order.
 */
function StartingShip() {}

StartingShip.prototype.Schema =
	"<a:help>Places a boat on water near the civic centre once, at the start of the game.</a:help>" +
	"<a:example>" +
		"<Template>units/card/ship_fishing</Template>" +
		"<MinDistance>16</MinDistance>" +
		"<MaxDistance>80</MaxDistance>" +
		"<MinDepth>2</MinDepth>" +
	"</a:example>" +
	"<element name='Template' a:help='The boat to place.'>" +
		"<text/>" +
	"</element>" +
	"<element name='MinDistance' a:help='Nearest search ring, in metres from the civic centre.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='MaxDistance' a:help='Farthest search ring, in metres.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='MinDepth' a:help='Water depth needed at the spot and around it.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>";

StartingShip.prototype.DELAY = 300;
StartingShip.prototype.RING_STEP = 4;
StartingShip.prototype.ANGLES = 24;
StartingShip.prototype.SPREAD = 4;

StartingShip.prototype.Init = function()
{
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	cmpTimer.SetTimeout(this.entity, IID_StartingShip, "Place", this.DELAY, null);
};

StartingShip.prototype.Depth = function(x, z)
{
	const cmpTerrain = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain);
	const cmpWaterManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_WaterManager);
	const size = cmpTerrain && cmpTerrain.GetMapSize();
	if (!cmpWaterManager || !size || x < 0 || z < 0 || x >= size || z >= size)
		return 0;
	return cmpWaterManager.GetWaterLevel(x, z) - cmpTerrain.GetGroundLevel(x, z);
};

/** Water deep enough at (x, z) and at SPREAD metres in the four directions. */
StartingShip.prototype.Afloat = function(x, z)
{
	const depth = +this.template.MinDepth;
	const d = this.SPREAD;
	return [[0, 0], [d, 0], [-d, 0], [0, d], [0, -d]].every(([dx, dz]) => this.Depth(x + dx, z + dz) >= depth);
};

StartingShip.prototype.Place = function()
{
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	if (!cmpPlayer)
		return;
	const playerID = cmpPlayer.GetPlayerID();
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centre = cmpRangeManager.GetEntitiesByPlayer(playerID).find(ent => {
		const cmpIdentity = Engine.QueryInterface(ent, IID_Identity);
		return cmpIdentity && cmpIdentity.HasClass("CivCentre");
	});
	const cmpCentrePosition = centre && Engine.QueryInterface(centre, IID_Position);
	if (!cmpCentrePosition || !cmpCentrePosition.IsInWorld())
		return;
	const origin = cmpCentrePosition.GetPosition2D();
	for (let r = +this.template.MinDistance; r <= +this.template.MaxDistance; r += this.RING_STEP)
		for (let k = 0; k < this.ANGLES; ++k)
		{
			const angle = 2 * Math.PI * k / this.ANGLES;
			const x = origin.x + r * Math.cos(angle);
			const z = origin.y + r * Math.sin(angle);
			if (!this.Afloat(x, z))
				continue;
			const ship = Engine.AddEntity(this.template.Template);
			const cmpPosition = Engine.QueryInterface(ship, IID_Position);
			cmpPosition.JumpTo(x, z);
			cmpPosition.SetYRotation(angle);
			Engine.QueryInterface(ship, IID_Ownership)?.SetOwner(playerID);
			return;
		}
};

Engine.RegisterComponentType(IID_StartingShip, "StartingShip", StartingShip);
