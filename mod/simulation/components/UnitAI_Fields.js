/**
 * Field workers spread over the field and move about it while they work.
 *
 * In 0 A.D., a gatherer walks to the nearest edge of a field and stays there,
 * so that every worker of a field stands in a knot at the corner nearest the
 * dropsite. Here a worker who comes to a field (class Field) walks to a point
 * drawn at random inside it, and every 8 to 16 seconds of work walks a few
 * metres to another point inside it, as reapers and hoers move along a crop.
 *
 * Nothing is lost by it: 0 A.D.'s gathering timer (ResourceGatherer) keeps
 * running while the worker walks, since a point inside the field is always in
 * gathering range. The walk is shown with the walking animation, the work
 * with the gathering one.
 *
 * Loaded after UnitAI.js: component scripts load in name order. It changes
 * states of the unit's state machine (UnitFsmSpec) and builds the machine
 * again. Deterministic: random draws come from the simulation's generator.
 */
{
	const spec = UnitAI.prototype.UnitFsmSpec.INDIVIDUAL.GATHER;
	const approaching = spec.APPROACHING;
	const gathering = spec.GATHERING;

	/** Margin kept from the edges of the field, in metres. */
	const MARGIN = 2;
	/** Longest step between two working places, in metres. */
	const STEP = 7;

	const isField = target => !!Engine.QueryInterface(target, IID_Identity)?.HasClass("Field") &&
		!!Engine.QueryInterface(target, IID_Footprint);

	/**
	 * A point inside the field: anywhere, or within STEP of `near`.
	 * @return {Vector2D|undefined}
	 */
	UnitAI.prototype.FieldSpot = function(field, near)
	{
		const cmpPosition = Engine.QueryInterface(field, IID_Position);
		const shape = Engine.QueryInterface(field, IID_Footprint)?.GetShape();
		if (!cmpPosition?.IsInWorld() || !shape)
			return undefined;
		const halfWidth = Math.max(0, (shape.type == "square" ? shape.width : shape.radius * 1.4) / 2 - MARGIN);
		const halfDepth = Math.max(0, (shape.type == "square" ? shape.depth : shape.radius * 1.4) / 2 - MARGIN);
		const angle = cmpPosition.GetRotation().y;
		const centre = cmpPosition.GetPosition2D();
		// Local axes of the entity: width along (cos a, -sin a), depth along (sin a, cos a).
		const across = new Vector2D(Math.cos(angle), -Math.sin(angle));
		const along = new Vector2D(Math.sin(angle), Math.cos(angle));
		let x = randFloat(-halfWidth, halfWidth);
		let z = randFloat(-halfDepth, halfDepth);
		if (near)
		{
			const offset = Vector2D.sub(near, centre);
			x = Math.max(-halfWidth, Math.min(halfWidth, offset.dot(across) + randFloat(-STEP, STEP)));
			z = Math.max(-halfDepth, Math.min(halfDepth, offset.dot(along) + randFloat(-STEP, STEP)));
		}
		return Vector2D.add(centre, Vector2D.mult(across, x)).add(Vector2D.mult(along, z));
	};

	const baseApproachingEnter = approaching.enter;
	approaching.enter = function()
	{
		if (baseApproachingEnter.call(this))
			return true;
		const spot = isField(this.order.data.target) && this.FieldSpot(this.order.data.target);
		if (spot && this.MoveToPointRange(spot.x, spot.y, 0, 1))
			this.fieldSpot = { "x": spot.x, "z": spot.y };
		return false;
	};

	const baseApproachingMovementUpdate = approaching.MovementUpdate;
	approaching.MovementUpdate = function(msg)
	{
		if (!this.fieldSpot)
		{
			baseApproachingMovementUpdate.call(this, msg);
			return;
		}
		if (msg.likelySuccess || this.CheckPointRangeExplicit(this.fieldSpot.x, this.fieldSpot.z, 0, 1.5))
			this.SetNextState("GATHERING");
		else if (msg.likelyFailure)
			this.SetNextState(this.CheckRange(this.order.data, IID_ResourceGatherer) ? "GATHERING" : "FINDINGNEWTARGET");
	};

	const baseApproachingLeave = approaching.leave;
	approaching.leave = function()
	{
		delete this.fieldSpot;
		baseApproachingLeave.call(this);
	};

	UnitAI.prototype.FieldNextStep = function()
	{
		this.StartTimer(randIntInclusive(8000, 16000));
	};

	const baseGatheringEnter = gathering.enter;
	gathering.enter = function()
	{
		if (baseGatheringEnter.call(this))
			return true;
		if (isField(this.order.data.target))
			this.FieldNextStep();
		return false;
	};

	gathering.Timer = function()
	{
		const cmpPosition = Engine.QueryInterface(this.entity, IID_Position);
		const spot = cmpPosition?.IsInWorld() && this.FieldSpot(this.order.data.target, cmpPosition.GetPosition2D());
		// The walking animation only replaces idle: leave the gathering one first.
		Engine.QueryInterface(this.entity, IID_Visual)?.SelectAnimation("idle", false, 1);
		if (spot && this.MoveToPointRange(spot.x, spot.y, 0, 1))
			this.fieldWalking = true;
		else
			this.FieldStepDone();
	};

	gathering.MovementUpdate = function(msg)
	{
		if (this.fieldWalking && (msg.likelySuccess || msg.likelyFailure))
			this.FieldStepDone();
	};

	UnitAI.prototype.FieldStepDone = function()
	{
		if (this.fieldWalking)
			this.StopMoving();
		delete this.fieldWalking;
		const type = this.order?.data?.type;
		if (type)
			Engine.QueryInterface(this.entity, IID_Visual)?.SelectAnimation("gather_" + type.specific, false, 1);
		this.FieldNextStep();
	};

	const baseGatheringLeave = gathering.leave;
	gathering.leave = function()
	{
		this.StopTimer();
		if (this.fieldWalking)
			this.StopMoving();
		delete this.fieldWalking;
		baseGatheringLeave.call(this);
	};

	UnitAI.prototype.UnitFsm = new FSM(UnitAI.prototype.UnitFsmSpec);
	Engine.ReRegisterComponentType(IID_UnitAI, "UnitAI", UnitAI);
}
