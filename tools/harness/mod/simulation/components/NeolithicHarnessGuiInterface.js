/**
 * Neolithic harness: where the camera tour of a visual run looks
 * (gui/session/neolithic_harness/Camera.js). Read-only.
 *  - "village": the civic centre of a player;
 *  - "fight": the unit in combat against another player's entity that has
 *    the most such units within 40 m, or nothing.
 */
{
	GuiInterface.prototype.NeolithicHarnessFocus = function(player, args)
	{
		const cmpRangeManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_RangeManager);
		const positionOf = entity => {
			const cmpPosition = Engine.QueryInterface(entity, IID_Position);
			return cmpPosition?.IsInWorld() ? cmpPosition.GetPosition2D() : undefined;
		};
		const ownerOf = entity => Engine.QueryInterface(entity, IID_Ownership)?.GetOwner();
		if (args.kind == "village")
		{
			const centre = cmpRangeManager.GetEntitiesByPlayer(args.owner).find(entity =>
				Engine.QueryInterface(entity, IID_Identity)?.HasClass("CivCentre") && positionOf(entity));
			return centre === undefined ? undefined : positionOf(centre);
		}
		const fighters = [];
		const cmpPlayerManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_PlayerManager);
		for (let owner = 1; owner < cmpPlayerManager.GetNumPlayers(); ++owner)
			for (const entity of cmpRangeManager.GetEntitiesByPlayer(owner))
			{
				const cmpUnitAI = Engine.QueryInterface(entity, IID_UnitAI);
				if (!cmpUnitAI || cmpUnitAI.GetCurrentState().indexOf("COMBAT") == -1)
					continue;
				const target = cmpUnitAI.GetOrders()[0]?.data?.target;
				const targetOwner = target === undefined ? undefined : ownerOf(target);
				const position = positionOf(entity);
				if (targetOwner > 0 && targetOwner != owner && position)
					fighters.push(position);
			}
		let best;
		let bestCount = 0;
		for (const position of fighters)
		{
			const count = fighters.filter(other => other.distanceToSquared(position) < 40 * 40).length;
			if (count > bestCount)
			{
				bestCount = count;
				best = position;
			}
		}
		return best && { "x": best.x, "y": best.y, "fighters": bestCount };
	};

	GuiInterface.prototype.exposedFunctions = Object.assign({}, GuiInterface.prototype.exposedFunctions, {
		"NeolithicHarnessFocus": 1
	});

	Engine.ReRegisterComponentType(IID_GuiInterface, "GuiInterface", GuiInterface);
}
