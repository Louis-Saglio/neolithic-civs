/**
 * The people inside a building fight a fire set to it (FireFighting.js): their share is added
 * to the building's Fire resistance wherever 0 A.D. reads a resistance, so that the damage
 * (helpers/Attack.js, GetTotalAttackEffects) and the building's tooltip both show it.
 *
 * Loaded after Resistance.js: component scripts load in name order.
 */
{
	const baseGetResistanceOfForm = Resistance.prototype.GetResistanceOfForm;
	Resistance.prototype.GetResistanceOfForm = function(entityForm)
	{
		const ret = baseGetResistanceOfForm.call(this, entityForm);
		if (entityForm != "Entity" || ret.Damage?.Fire === undefined)
			return ret;
		const cmpFireFighting = Engine.QueryInterface(this.entity, IID_FireFighting);
		if (cmpFireFighting)
			ret.Damage.Fire += cmpFireFighting.GetResistance();
		return ret;
	};

	Engine.ReRegisterComponentType(IID_Resistance, "Resistance", Resistance);
}
