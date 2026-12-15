/**
 * Voices of the mod's people.
 *
 * 0 A.D. 0.28 plays a unit's voice from audio/voice/<lang>/ (Sound.PlaySoundGroup), where <lang> is
 * the template's Identity/Lang or, without one, Greek (Identity.GetLang). The units of the mod's
 * civilisations speak instead the voice of their civilisation, audio/voice/neolithic_<civ>/
 * (tools/build_voices.py), unless their template names a language.
 *
 * Loaded after Identity.js: component scripts load in name order.
 */
{
	const baseGetLang = Identity.prototype.GetLang;
	const voiced = ["lbk", "tryp", "yamn", "card"];

	Identity.prototype.GetLang = function()
	{
		if (!this.template.Lang && voiced.indexOf(this.GetCiv()) != -1)
			return "neolithic_" + this.GetCiv();
		return baseGetLang.call(this);
	};

	Engine.ReRegisterComponentType(IID_Identity, "Identity", Identity);
}
