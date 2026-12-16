/**
 * Neolithic harness: adds the harness trigger script to every autostarted
 * game. The engine loads every file of autostart/ in name order, so this
 * wraps the public parseCmdLineArgs.
 */
const neolithicHarnessBaseParseCmdLineArgs = parseCmdLineArgs;

parseCmdLineArgs = function(settings, cmdLineArgs)
{
	neolithicHarnessBaseParseCmdLineArgs(settings, cmdLineArgs);
	settings.triggerScripts.customScripts.add("scripts/neolithic_harness.js");
	settings.triggerScripts.customScripts.add("scripts/neolithic_harness_units.js");
	return settings;
};
