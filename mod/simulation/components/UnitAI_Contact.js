/**
 * A unit with a melee and a ranged attack changes weapon during a fight
 * (Attack_Neolithic.js, Attack.GetContactAttackType): 0 A.D.'s UnitAI keeps
 * the attack type chosen when the order was given. Here the range checks and
 * moves of an attack order take the weapon that fits the distance now, and the
 * order keeps it, so that a champion archer whose target reaches him draws his
 * dagger, and shoots again once it steps away.
 *
 * Loaded after UnitAI.js and before UnitAI_Fields.js, which builds the state
 * machine again and registers the component: component scripts load in name
 * order.
 */
{
	UnitAI.prototype.ContactAttackType = function(target, type)
	{
		if (type != "Melee" && type != "Ranged")
			return type;
		const better = Engine.QueryInterface(this.entity, IID_Attack)?.GetContactAttackType(target);
		if (!better || better == type)
			return type;
		if (this.order?.data?.target == target && this.order.data.attackType == type)
			this.order.data.attackType = better;
		return better;
	};

	const baseCheckTargetAttackRange = UnitAI.prototype.CheckTargetAttackRange;
	UnitAI.prototype.CheckTargetAttackRange = function(target, type)
	{
		return baseCheckTargetAttackRange.call(this, target, this.ContactAttackType(target, type));
	};

	const baseMoveToTargetAttackRange = UnitAI.prototype.MoveToTargetAttackRange;
	UnitAI.prototype.MoveToTargetAttackRange = function(target, type)
	{
		return baseMoveToTargetAttackRange.call(this, target, this.ContactAttackType(target, type));
	};

	Engine.ReRegisterComponentType(IID_UnitAI, "UnitAI", UnitAI);
}
