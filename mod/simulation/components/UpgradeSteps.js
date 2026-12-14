/**
 * UpgradeSteps: shows an upgrade's progress on the entity's actor.
 *
 * 0 A.D.'s Upgrade component can switch the actor to one variant while it
 * upgrades (its `Variant` element, through SelectAnimation); the new entity then
 * appears at once. A Linear Pottery Longhouse grows by a section at each upgrade,
 * and the section is built in steps: while the upgrade runs, this component
 * selects the variant `upgrade_<n>` of the actor, n from 1 to Steps by progress
 * (a building site that fills up), and `upgrade_none` when no upgrade runs (on
 * cancel). The actor holds the variants in a group of its own, under the key
 * "upgrade" of the visual actor's selections (CCmpVisualActor::SetVariant), so
 * that no animation, garrison or other variant is disturbed.
 *
 * It listens to UpgradeProgressUpdate, which Upgrade posts to its entity every
 * 250 ms while it upgrades and once when it is cancelled.
 *
 * Deterministic: it reads only the simulation state.
 */
function UpgradeSteps() {}

UpgradeSteps.prototype.Schema =
	"<a:help>Shows an upgrade's progress on the actor: selects the variant upgrade_1 to upgrade_N while it runs.</a:help>" +
	"<a:example>" +
		"<Steps>3</Steps>" +
	"</a:example>" +
	"<element name='Steps' a:help='Number of variants upgrade_1 to upgrade_N, shown in turn as the upgrade progresses.'>" +
		"<data type='positiveInteger'/>" +
	"</element>";

UpgradeSteps.prototype.Init = function()
{
	this.step = 0;
};

UpgradeSteps.prototype.GetStep = function()
{
	return this.step;
};

/** The step of an upgrade at `progress` (0 to 1): 1 from the start, Steps at the end. */
UpgradeSteps.prototype.StepOf = function(progress)
{
	const steps = +this.template.Steps;
	return Math.min(steps, 1 + Math.floor(progress * steps));
};

UpgradeSteps.prototype.OnUpgradeProgressUpdate = function()
{
	const cmpUpgrade = Engine.QueryInterface(this.entity, IID_Upgrade);
	const step = cmpUpgrade && cmpUpgrade.IsUpgrading() ? this.StepOf(cmpUpgrade.GetProgress()) : 0;
	if (step == this.step)
		return;
	this.step = step;
	const cmpVisual = Engine.QueryInterface(this.entity, IID_Visual);
	if (cmpVisual)
		cmpVisual.SetVariant("upgrade", step ? "upgrade_" + step : "upgrade_none");
};

Engine.RegisterComponentType(IID_UpgradeSteps, "UpgradeSteps", UpgradeSteps);
