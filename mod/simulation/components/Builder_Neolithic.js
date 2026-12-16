/**
 * A builder helps only on the foundations it could have laid itself.
 *
 * In 0 A.D. any unit with a Builder component helps build any foundation of
 * its side (Builder.CanRepair). In the mod a soldier works only at the trade of
 * his weapon: the axe-men's Builder lists their civilisation's defences only
 * (docs/civs/cores.md, "Soldiers"). Here a foundation is built only by units
 * whose Builder list holds its template, or a wall set whose pieces include it
 * (WallSet/Templates, the fort of the set aside). Repairing a finished building stays open to every
 * builder.
 *
 * Loaded after Builder.js: component scripts load in name order.
 */
{
	/** Templates a Builder list allows, by the list's string (the same list for every unit of a template). */
	const allowedCache = new Map();

	Builder.prototype.GetBuildableTemplates = function()
	{
		const list = this.GetEntitiesList();
		const key = list.join(" ");
		let allowed = allowedCache.get(key);
		if (allowed)
			return allowed;
		allowed = new Set(list);
		const cmpTemplateManager = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager);
		for (const name of list)
		{
			const pieces = cmpTemplateManager.GetTemplate(name)?.WallSet?.Templates;
			for (const piece in pieces)
				if (piece != "Fort")
					allowed.add(pieces[piece]);
		}
		allowedCache.set(key, allowed);
		return allowed;
	};

	const baseCanRepair = Builder.prototype.CanRepair;
	Builder.prototype.CanRepair = function(target)
	{
		if (!baseCanRepair.call(this, target))
			return false;
		if (!QueryMiragedInterface(target, IID_Foundation))
			return true;
		const name = Engine.QueryInterface(SYSTEM_ENTITY, IID_TemplateManager).GetCurrentTemplateName(target);
		return !name || this.GetBuildableTemplates().has(name.replace(/^.*\|/, ""));
	};

	Engine.ReRegisterComponentType(IID_Builder, "Builder", Builder);
}
