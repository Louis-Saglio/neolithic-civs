/**
 * NEOLITHIC: TemplateParser (gui/reference/common/) adds the technologies and
 * upgrades of every piece of a wall set to the wall set. When all the pieces
 * research the same technologies, as the Linear Pottery Ditch and palisade
 * does, the structure tree showed each of them once per piece. Keep one of each.
 * This directory loads after gui/reference/common/, where the class is defined.
 */
{
	const getEntity = TemplateParser.prototype.getEntity;

	const unique = list => list.filter((item, index) =>
		list.findIndex(other => uneval(other) == uneval(item)) == index);

	TemplateParser.prototype.getEntity = function(templateName, civCode)
	{
		const parsed = getEntity.call(this, templateName, civCode);
		if (parsed?.wallset)
		{
			if (parsed.production?.techs)
				parsed.production.techs = unique(parsed.production.techs);
			if (parsed.upgrades)
				parsed.upgrades = unique(parsed.upgrades);
		}
		return parsed;
	};
}
