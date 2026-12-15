/**
 * ShoreBeds: a few gatherable beds on the shore near the civic centre at the
 * start of the game.
 *
 * On the player entity. Shortly after the game starts, it looks on rings
 * round the player's first civic centre, from MinDistance to MaxDistance,
 * for shallow water between MinDepth and MaxDepth deep (where people can
 * still walk), and puts up to Count Gaia entities of Template there, at
 * least Spacing metres apart, each where nothing else stands. No such shore
 * (a dry map) or no civic centre (nomad start): nothing. 0 A.D.'s maps place
 * no shellfish, so the Cardial find their Cockle beds this way
 * (docs/civs/cardial.md, sections 5 and 15).
 *
 * Runs once, in the simulation (every map, random or not), once the map's
 * entities exist. Deterministic: rings and angles in a fixed order.
 */
function ShoreBeds() {}

ShoreBeds.prototype.Schema =
	"<a:help>Places a few resource entities on the shore near the civic centre once, at the start of the game.</a:help>" +
	"<a:example>" +
		"<Template>gaia/shellfish/cockle_bed</Template>" +
		"<Count>4</Count>" +
		"<MinDistance>20</MinDistance>" +
		"<MaxDistance>100</MaxDistance>" +
		"<MinDepth>0.2</MinDepth>" +
		"<MaxDepth>1.2</MaxDepth>" +
		"<Spacing>10</Spacing>" +
	"</a:example>" +
	"<element name='Template' a:help='The entity to place, owned by Gaia.'>" +
		"<text/>" +
	"</element>" +
	"<element name='Count' a:help='How many to place at most.'>" +
		"<data type='positiveInteger'/>" +
	"</element>" +
	"<element name='MinDistance' a:help='Nearest search ring, in metres from the civic centre.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='MaxDistance' a:help='Farthest search ring, in metres.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='MinDepth' a:help='Least water depth at the spot.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='MaxDepth' a:help='Greatest water depth at the spot (people walk in up to 2).'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>" +
	"<element name='Spacing' a:help='Least distance between two placed entities, in metres.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>";

ShoreBeds.prototype.DELAY = 400;
ShoreBeds.prototype.RING_STEP = 3;
ShoreBeds.prototype.ANGLES = 48;

ShoreBeds.prototype.Init = function()
{
	const cmpTimer = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer);
	cmpTimer.SetTimeout(this.entity, IID_ShoreBeds, "Place", this.DELAY, null);
};

ShoreBeds.prototype.Depth = function(x, z)
{
	const cmpTerrain = Engine.QueryInterface(SYSTEM_ENTITY, IID_Terrain);
	const cmpWaterManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_WaterManager);
	const size = cmpTerrain && cmpTerrain.GetMapSize();
	if (!cmpWaterManager || !size || x < 0 || z < 0 || x >= size || z >= size)
		return -Infinity;
	return cmpWaterManager.GetWaterLevel(x, z) - cmpTerrain.GetGroundLevel(x, z);
};

ShoreBeds.prototype.Place = function()
{
	const cmpPlayer = Engine.QueryInterface(this.entity, IID_Player);
	if (!cmpPlayer)
		return;
	const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
	const centre = cmpRangeManager.GetEntitiesByPlayer(cmpPlayer.GetPlayerID()).find(ent => {
		const cmpIdentity = Engine.QueryInterface(ent, IID_Identity);
		return cmpIdentity && cmpIdentity.HasClass("CivCentre");
	});
	const cmpCentrePosition = centre && Engine.QueryInterface(centre, IID_Position);
	if (!cmpCentrePosition || !cmpCentrePosition.IsInWorld())
		return;
	const origin = cmpCentrePosition.GetPosition2D();
	const placed = [];
	const spacing = +this.template.Spacing;
	for (let r = +this.template.MinDistance; r <= +this.template.MaxDistance; r += this.RING_STEP)
		for (let k = 0; k < this.ANGLES; ++k)
		{
			if (placed.length >= +this.template.Count)
				return;
			const angle = 2 * Math.PI * k / this.ANGLES;
			const x = origin.x + r * Math.cos(angle);
			const z = origin.y + r * Math.sin(angle);
			const depth = this.Depth(x, z);
			if (depth < +this.template.MinDepth || depth > +this.template.MaxDepth ||
				placed.some(p => Math.hypot(p.x - x, p.z - z) < spacing))
				continue;
			const bed = Engine.AddEntity(this.template.Template);
			const cmpPosition = Engine.QueryInterface(bed, IID_Position);
			cmpPosition.JumpTo(x, z);
			cmpPosition.SetYRotation(angle);
			const cmpObstruction = Engine.QueryInterface(bed, IID_Obstruction);
			if (cmpObstruction && cmpObstruction.CheckFoundation("default", false) != "success")
			{
				Engine.DestroyEntity(bed);
				continue;
			}
			Engine.QueryInterface(bed, IID_Ownership)?.SetOwner(0);
			placed.push({ "x": x, "z": z });
		}
};

Engine.RegisterComponentType(IID_ShoreBeds, "ShoreBeds", ShoreBeds);
