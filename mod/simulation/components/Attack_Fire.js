/**
 * Fire: soldiers set fire to buildings.
 *
 * Soldiers carry an attack of the type "Fire" (templates/template_unit_infantry.xml,
 * template_unit_champion.xml, template_unit_hero.xml): Fire damage and the status Burning,
 * against structures only. This file makes 0 A.D.'s Attack component know the type and
 * adds three rules:
 *
 * - Against a structure, a unit uses whichever of its attacks other than capture hurts that
 *   structure most (damage a second after the structure's resistance, its status included):
 *   an adze cuts a palisade, a torch burns a thatched house. 0 A.D. chooses by the order of
 *   the types and their preferred classes, which cannot follow the material of the target.
 * - Fire spreads only while the one who sets it is left in peace: a unit hurt in the last
 *   CALM_TIME milliseconds sets no fire (it still strikes with its other attacks).
 * - (UnitAI_Fire.js) a unit setting fire turns on whoever hurts it.
 *
 * The garrison that fights the fire is Resistance_Fire.js.
 *
 * Loaded after Attack.js: component scripts load in name order. Deterministic: it reads
 * templates, positions and the simulation's timer only.
 */
{
	/** Milliseconds after being hurt during which a unit sets no fire. */
	const CALM_TIME = 3000;

	/**
	 * 0 A.D.'s list of attack types (g_AttackTypes, private to Attack.js), with Fire. The
	 * function is 0 A.D.'s GetAttackTypes with that list.
	 */
	const types = ["Melee", "Ranged", "Capture", "Fire"];
	Attack.prototype.GetAttackTypes = function(wantedTypes)
	{
		const own = types.filter(type => !!this.template[type]);
		if (!wantedTypes)
			return own;

		const wantedTypesReal = wantedTypes.filter(wtype => wtype.indexOf("!") != 0);
		return own.filter(type => wantedTypes.indexOf("!" + type) == -1 &&
		      (!wantedTypesReal || !wantedTypesReal.length || wantedTypesReal.indexOf(type) != -1));
	};

	/**
	 * Damage a second of an attack type against a target, its resistance and the damage of the
	 * statuses it applies included.
	 * @param {string} type - The attack type.
	 * @param {number} target - The entity id of the target.
	 * @return {number}
	 */
	Attack.prototype.GetDamageRateAgainst = function(type, target)
	{
		const effects = this.GetAttackEffectsData(type);
		if (!effects)
			return 0;
		const cmpResistance = Engine.QueryInterface(target, IID_Resistance);
		const bonus = effects.Bonuses ? AttackHelper.GetAttackBonus(this.entity, target, type, effects.Bonuses) : 1;
		let rate = 0;
		if (effects.Damage)
			rate += AttackHelper.GetTotalAttackEffects(target, effects, "Damage", bonus, cmpResistance) * 1000 / this.GetRepeatTime(type);
		for (const status in effects.ApplyStatus || {})
		{
			const data = effects.ApplyStatus[status];
			if (data.Damage && data.Interval)
				rate += AttackHelper.GetTotalAttackEffects(target, data, "Damage", 1, cmpResistance) * 1000 / data.Interval;
		}
		return rate;
	};

	const baseGetBestAttackAgainst = Attack.prototype.GetBestAttackAgainst;
	Attack.prototype.GetBestAttackAgainst = function(target, allowCapture)
	{
		const best = baseGetBestAttackAgainst.call(this, target, allowCapture);
		if (!best || best == "Capture" || best == "Slaughter" ||
		    !Engine.QueryInterface(target, IID_Identity)?.HasClass("Structure"))
			return best;
		let chosen = best;
		let chosenRate = this.GetDamageRateAgainst(best, target);
		for (const type of this.GetAttackTypes())
		{
			if (type == "Capture" || type == best || !this.CanAttack(target, [type]))
				continue;
			const rate = this.GetDamageRateAgainst(type, target);
			if (rate > chosenRate)
			{
				chosen = type;
				chosenRate = rate;
			}
		}
		return chosen;
	};

	/** Whether the unit was hurt in the last CALM_TIME milliseconds. */
	Attack.prototype.IsDisturbed = function()
	{
		return this.lastHurt !== undefined &&
			Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime() - this.lastHurt < CALM_TIME;
	};

	const basePerformAttack = Attack.prototype.PerformAttack;
	Attack.prototype.PerformAttack = function(type, target)
	{
		if (type == "Fire" && this.IsDisturbed())
			return;
		basePerformAttack.call(this, type, target);
	};

	Engine.ReRegisterComponentType(IID_Attack, "Attack", Attack);

	// Every attack effect passes through AttackHelper.HandleAttackEffects (helpers/Attack.js): a
	// unit that loses health there was hurt.
	const helper = Object.getPrototypeOf(AttackHelper);
	const baseHandleAttackEffects = helper.HandleAttackEffects;
	helper.HandleAttackEffects = function(target, data, bonusMultiplier = 1)
	{
		const cmpHealth = Engine.QueryInterface(target, IID_Health);
		const before = cmpHealth?.GetHitpoints();
		const handled = baseHandleAttackEffects.call(this, target, data, bonusMultiplier);
		if (handled && cmpHealth && cmpHealth.GetHitpoints() < before)
		{
			const cmpAttack = Engine.QueryInterface(target, IID_Attack);
			if (cmpAttack && Engine.QueryInterface(target, IID_UnitAI))
				cmpAttack.lastHurt = Engine.QueryInterface(SYSTEM_ENTITY, IID_Timer).GetTime();
		}
		return handled;
	};
}
