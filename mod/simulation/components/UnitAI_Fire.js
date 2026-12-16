/**
 * A unit setting fire to a building (attack type Fire, Attack_Fire.js) responds to any unit that
 * hurts it, as 0 A.D. does for a unit capturing, even when its order was forced: hurt, it would set
 * no fire anyway. It responds by its stance (0 A.D.'s RespondToTargetedEntities: a passive unit
 * flees); once the attacker is dealt with, it goes back to the fire.
 *
 * Loaded after UnitAI.js: component scripts load in name order. It changes the state
 * INDIVIDUAL.COMBAT.ATTACKING of the unit's state machine and builds the machine again.
 */
{
	const attacking = UnitAI.prototype.UnitFsmSpec.INDIVIDUAL.COMBAT.ATTACKING;
	const baseAttacked = attacking.Attacked;
	attacking.Attacked = function(msg)
	{
		const attacker = msg.data.attacker;
		if (this.order.data.attackType == "Fire" && this.order.data.target != attacker &&
		    Engine.QueryInterface(attacker, IID_Identity)?.HasClass("Unit"))
		{
			const type = this.GetBestAttackAgainst(attacker, false);
			if (type && type != "Fire" && this.RespondToTargetedEntities([attacker]))
				return;
		}
		baseAttacked.call(this, msg);
	};

	UnitAI.prototype.UnitFsm = new FSM(UnitAI.prototype.UnitFsmSpec);
	Engine.ReRegisterComponentType(IID_UnitAI, "UnitAI", UnitAI);
}
