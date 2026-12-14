/**
 * Aura ranges that technologies and auras can change.
 *
 * 0 A.D. 0.28 reads the radius of a range aura from its aura file only
 * (Auras.GetRange), so no modification can widen it. Here the radius goes
 * through the value modifications of the path "Auras/<aura name>/Range"
 * (e.g. "Auras/structures/tryp_neighbourhood/Range", multiply 1.5), and an
 * entity whose aura range changes rebuilds its auras (Auras.Clean recreates
 * the range queries and the range overlays). Cucuteni-Trypillia uses it for
 * Figurine Sets, Ritual Vessels and the Keeper of the House Fire.
 *
 * Loaded after Auras.js: component scripts load in name order.
 */
{
	const baseGetRange = Auras.prototype.GetRange;

	Auras.prototype.GetRange = function(name)
	{
		const range = baseGetRange.call(this, name);
		if (range === undefined)
			return range;
		return ApplyValueModificationsToEntity("Auras/" + name + "/Range", range, this.entity);
	};

	Auras.prototype.OnValueModification = function(msg)
	{
		if (msg.component != "Auras" || msg.entities.indexOf(this.entity) == -1)
			return;
		const paths = this.GetAuraNames().filter(name => this.IsRangeAura(name)).map(name => "Auras/" + name + "/Range");
		if (msg.valueNames.some(value => paths.indexOf(value) != -1))
			this.Clean();
	};

	Engine.ReRegisterComponentType(IID_Auras, "Auras", Auras);
}
