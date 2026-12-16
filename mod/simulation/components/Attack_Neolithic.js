/**
 * Attacks of the mod's units (docs/DEVELOPER_GUIDE.md, "Holding bites and two weapons").
 *
 * Held: a dog's bite applies the status Held (data/status_effects/held.json),
 * whose modifier stops the bitten unit's walk. Here it also takes the ranged
 * attack away while it lasts, so that a held archer cannot shoot; melee stays.
 *
 * Two weapons: 0 A.D. chooses between the attacks of a unit by its preferred
 * classes and the order of the attack types, never by distance
 * (Attack.GetBestAttackAgainst). A unit with both a melee and a ranged attack
 * (the champion archers and their dagger) strikes in melee a target in contact
 * (within its melee range and CONTACT_MARGIN metres) and shoots at the others;
 * UnitAI_Contact.js switches an attack order already under way.
 *
 * Loaded after Attack.js: component scripts load in name order.
 */
{
	/** Metres beyond the melee range within which a target counts as in contact. */
	const CONTACT_MARGIN = 2;

	Attack.prototype.IsHeld = function()
	{
		const statuses = Engine.QueryInterface(this.entity, IID_StatusEffectsReceiver)?.GetActiveStatuses();
		for (const code in statuses)
			if (statuses[code].baseCode == "Held")
				return true;
		return false;
	};

	const baseGetAttackTypes = Attack.prototype.GetAttackTypes;
	Attack.prototype.GetAttackTypes = function(wantedTypes)
	{
		const types = baseGetAttackTypes.call(this, wantedTypes);
		return this.template.Ranged && this.IsHeld() ? types.filter(type => type != "Ranged") : types;
	};

	/**
	 * For a unit with a melee and a ranged attack: "Melee" against a target in
	 * contact, else "Ranged" (or "Melee" while held). Undefined for other units.
	 */
	Attack.prototype.GetContactAttackType = function(target)
	{
		if (!this.template.Melee || !this.template.Ranged || Engine.QueryInterface(target, IID_Formation))
			return undefined;
		const canShoot = this.CanAttack(target, ["Ranged"]);
		if (!this.CanAttack(target, ["Melee"]))
			return canShoot ? "Ranged" : undefined;
		const inContact = Engine.QueryInterface(SYSTEM_ENTITY, IID_ObstructionManager).IsInTargetRange(
			this.entity, target, 0, this.GetRange("Melee").max + CONTACT_MARGIN, false);
		return inContact || !canShoot ? "Melee" : "Ranged";
	};

	const baseGetBestAttackAgainst = Attack.prototype.GetBestAttackAgainst;
	Attack.prototype.GetBestAttackAgainst = function(target, allowCapture)
	{
		const best = baseGetBestAttackAgainst.call(this, target, allowCapture);
		if (best != "Melee" && best != "Ranged")
			return best;
		return this.GetContactAttackType(target) || best;
	};

	Engine.ReRegisterComponentType(IID_Attack, "Attack", Attack);
}
