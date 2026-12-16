/**
 * Flames on a burning building: while a structure has the status Burning (Attack_Fire.js), a few
 * flames stand along its roof, so that a player sees which of his buildings burns.
 *
 * The flames are local entities (Engine.AddLocalEntity of the particle actor): they are seen only,
 * are not part of the simulation's state and do not affect it, so they are kept in a map of this
 * file rather than in the component. After a saved game is loaded, a building burning at the time
 * shows its flames again at the next spark.
 *
 * Loaded after StatusEffectsReceiver.js: component scripts load in name order.
 */
{
	const FLAME = "actor|particle/flame_large.xml";
	/** Square metres of footprint per flame, and the most flames on one building. */
	const AREA_PER_FLAME = 80;
	const MOST_FLAMES = 5;
	/** Height of the flames, as a share of the obstruction's height. */
	const ROOF = 0.7;

	/** Entity id of a burning structure → the ids of its flames. */
	const flames = new Map();

	const removeFlames = entity => {
		for (const flame of flames.get(entity) || [])
			Engine.DestroyEntity(flame);
		flames.delete(entity);
	};

	const addFlames = entity => {
		const cmpPosition = Engine.QueryInterface(entity, IID_Position);
		const shape = Engine.QueryInterface(entity, IID_Footprint)?.GetShape();
		if (!cmpPosition?.IsInWorld() || !shape)
			return;
		const centre = cmpPosition.GetPosition2D();
		const angle = cmpPosition.GetRotation().y;
		// Along the longer side of the footprint (width along (cos a, -sin a), depth along (sin a, cos a)).
		const width = shape.type == "circle" ? 2 * shape.radius : shape.width;
		const depth = shape.type == "circle" ? 2 * shape.radius : shape.depth;
		const count = Math.max(1, Math.min(MOST_FLAMES, Math.round(width * depth / AREA_PER_FLAME)));
		const along = width >= depth ? new Vector2D(Math.cos(angle), -Math.sin(angle)) : new Vector2D(Math.sin(angle), Math.cos(angle));
		const length = Math.max(width, depth) * 0.7;
		const ids = [];
		for (let i = 0; i < count; ++i)
		{
			const offset = count == 1 ? 0 : length * (i / (count - 1) - 0.5);
			const point = Vector2D.add(centre, Vector2D.mult(along, offset));
			const flame = Engine.AddLocalEntity(FLAME);
			if (flame == INVALID_ENTITY)
				continue;
			const cmpFlamePosition = Engine.QueryInterface(flame, IID_Position);
			cmpFlamePosition.JumpTo(point.x, point.y);
			// On the roof: a flame on the ground stands inside a closed house.
			cmpFlamePosition.SetHeightOffset(ROOF * (shape.height || 0));
			ids.push(flame);
		}
		flames.set(entity, ids);
	};

	/** Shows the flames while the structure burns, removes them when it no longer does. */
	StatusEffectsReceiver.prototype.UpdateFlames = function()
	{
		if (!Engine.QueryInterface(this.entity, IID_Identity)?.HasClass("Structure"))
			return;
		const burning = Object.keys(this.activeStatusEffects).some(code => this.activeStatusEffects[code].baseCode == "Burning");
		if (burning && !flames.has(this.entity))
			addFlames(this.entity);
		else if (!burning && flames.has(this.entity))
			removeFlames(this.entity);
	};

	const baseAddStatus = StatusEffectsReceiver.prototype.AddStatus;
	StatusEffectsReceiver.prototype.AddStatus = function(baseCode, data, attacker, attackerOwner)
	{
		baseAddStatus.call(this, baseCode, data, attacker, attackerOwner);
		if (baseCode == "Burning")
			this.UpdateFlames();
	};

	const baseRemoveStatus = StatusEffectsReceiver.prototype.RemoveStatus;
	StatusEffectsReceiver.prototype.RemoveStatus = function(statusCode)
	{
		baseRemoveStatus.call(this, statusCode);
		this.UpdateFlames();
	};

	StatusEffectsReceiver.prototype.OnOwnershipChanged = function(msg)
	{
		if (msg.to == INVALID_PLAYER)
			removeFlames(this.entity);
	};

	Engine.ReRegisterComponentType(IID_StatusEffectsReceiver, "StatusEffectsReceiver", StatusEffectsReceiver);
}
