/**
 * DitchFront: a defence with a ditch on one side takes less damage from
 * attackers standing on that side.
 *
 * The ditch pieces of the mod lie with their ditch at the front of the entity
 * (local +Z, the direction (sin a, cos a) for a rotation a) and the bank or
 * palisade behind it. An attack on the piece whose attacker stands in front
 * of the line through the piece (on the ditch side) has its effects multiplied
 * by Multiplier: the attackers work from the bottom or the far lip of the
 * ditch. Attacks from behind, or along the line, are unchanged.
 *
 * This file also wraps 0 A.D.'s AttackHelper.HandleAttackEffects
 * (helpers/Attack.js), through which every attack effect passes, with the
 * attacker's id. Deterministic: it reads positions only.
 */
function DitchFront() {}

DitchFront.prototype.Schema =
	"<a:help>Multiplies the effects of attacks coming from the front (the ditch side) of the entity.</a:help>" +
	"<a:example>" +
		"<Multiplier>0.5</Multiplier>" +
	"</a:example>" +
	"<element name='Multiplier' a:help='Factor on attacks from the front.'>" +
		"<ref name='nonNegativeDecimal'/>" +
	"</element>";

DitchFront.prototype.Init = function()
{
};

/**
 * @param {number} attacker - The entity id of the attacker.
 * @return {number} - The factor on an attack of this attacker.
 */
DitchFront.prototype.GetMultiplier = function(attacker)
{
	const cmpPosition = Engine.QueryInterface(this.entity, IID_Position);
	const cmpAttackerPosition = Engine.QueryInterface(attacker, IID_Position);
	if (!cmpPosition?.IsInWorld() || !cmpAttackerPosition?.IsInWorld())
		return 1;
	const angle = cmpPosition.GetRotation().y;
	const offset = Vector2D.sub(cmpAttackerPosition.GetPosition2D(), cmpPosition.GetPosition2D());
	const front = offset.x * Math.sin(angle) + offset.y * Math.cos(angle);
	return front > 0 ? ApplyValueModificationsToEntity("DitchFront/Multiplier", +this.template.Multiplier, this.entity) : 1;
};

Engine.RegisterComponentType(IID_DitchFront, "DitchFront", DitchFront);

{
	const helper = Object.getPrototypeOf(AttackHelper);
	const baseHandleAttackEffects = helper.HandleAttackEffects;
	helper.HandleAttackEffects = function(target, data, bonusMultiplier = 1)
	{
		const cmpDitchFront = data.attacker && Engine.QueryInterface(target, IID_DitchFront);
		if (cmpDitchFront)
			bonusMultiplier *= cmpDitchFront.GetMultiplier(data.attacker);
		return baseHandleAttackEffects.call(this, target, data, bonusMultiplier);
	};
}
