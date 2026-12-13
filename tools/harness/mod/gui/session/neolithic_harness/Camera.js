/**
 * Neolithic harness: in a visual run with "camera" set (seconds), moves the
 * camera in turn to player 1's village, player 2's village and the largest
 * fight between players, and prints "[CAMERA] {json}" at each move, so that
 * screenshots can be taken of each.
 */
var g_NeolithicHarnessCamera = {
	"stops": [
		{ "kind": "village", "owner": 1 },
		{ "kind": "fight" },
		{ "kind": "village", "owner": 2 },
		{ "kind": "fight" }
	],
	"settings": undefined,
	"next": 0,
	"lastStop": 0,

	"onTick": function()
	{
		if (this.settings === undefined)
			this.settings = Engine.ReadJSONFile("simulation/data/neolithic_harness.json") || {};
		if (!this.settings.camera)
			return;
		const now = Date.now();
		if (now - this.lastStop < this.settings.camera * 1000)
			return;
		this.lastStop = now;
		const stop = this.stops[this.next];
		this.next = (this.next + 1) % this.stops.length;
		const focus = Engine.GuiInterfaceCall("NeolithicHarnessFocus", stop);
		if (!focus)
			return;
		Engine.CameraMoveTo(focus.x, focus.y);
		const time = Math.round(GetSimState().timeElapsed / 1000);
		print("[CAMERA] " + JSON.stringify(Object.assign({ "time": time }, stop, focus)) + "\n");
	}
};
