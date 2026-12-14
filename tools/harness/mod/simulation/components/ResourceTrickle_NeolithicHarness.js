/**
 * Neolithic harness: counts, per player, the food that live kept animals
 * (class "Kept", e.g. milk from Cows) give through their ResourceTrickle, for
 * the herd figures of the reports. Loaded after ResourceTrickle.js (name order).
 */
{
	const baseTrickle = ResourceTrickle.prototype.Trickle;

	ResourceTrickle.prototype.Trickle = function(data, lateness)
	{
		baseTrickle.call(this, data, lateness);
		if (!Engine.QueryInterface(this.entity, IID_Identity)?.HasClass("Kept"))
			return;
		const cmpPlayer = QueryOwnerInterface(this.entity);
		if (cmpPlayer)
			cmpPlayer.neolithicHarnessMilk = (cmpPlayer.neolithicHarnessMilk || 0) + (this.rates.food || 0);
	};

	Engine.ReRegisterComponentType(IID_ResourceTrickle, "ResourceTrickle", ResourceTrickle);
}
