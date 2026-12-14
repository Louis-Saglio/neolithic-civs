/**
 * Walks the camera through the shots listed in neolithic_art_preview.json and
 * prints one "[ARTPREVIEW] shot <name>" line when a shot is steady, which
 * tells preview.py to take its screenshot. The game then exits after the
 * last shot.
 *
 * A shot is {"name", "x", "z", "yaw", "pitch", "zoom", "height"}: the camera
 * pivots around the ground point (x, z) raised by `height` metres, `zoom`
 * metres away, looking down `pitch` degrees; `yaw` is in degrees.
 *
 * A shot may carry `orders`, given when the shot starts, to show units at work:
 * {"unit": tag, "type": "gather|attack|repair|walk|construct|upgrade", "target": tag | undefined,
 *  "x": .., "z": .., "template": ..}, where tags are the `tag` fields of the scene's items
 * (entity ids follow the items' order, from 150), and `settle` (ms) replacing
 * the default wait before the screenshot; `until` ({"tag", "progress"}) holds the
 * screenshot until the tagged entity's upgrade has gone that far (1: finished).
 *
 * The scene may also carry `select` (an item index: that entity is selected,
 * so that the selection panel shows it) and `page` (a GUI page opened over the
 * game when the second shot starts, e.g. the structure tree).
 */
var g_NeolithicArtPreview = {
	"params": undefined,
	"start": undefined,
	"shot": -1,
	"shotStart": 0,
	"reported": false,
	"reportedAt": 0,
	"ordered": -1,
	"ids": undefined,
	"warmupMs": 4000,
	"settleMs": 2500,
	"holdMs": 1500,

	"tick": function()
	{
		const now = Date.now();
		if (this.start === undefined)
		{
			this.params = Engine.ReadJSONFile("simulation/data/neolithic_art_preview.json");
			this.holdMs = this.params.holdMs ?? this.holdMs;
			this.start = now;
			Engine.CameraMoveTo(this.params.items[0].x, this.params.items[0].z);
			return;
		}
		if (now - this.start < this.warmupMs)
			return;
		if (this.shot < 0)
		{
			if (g_ShowGUI && !this.params.showGui)
				toggleGUI();
			if (this.params.select !== undefined)
			{
				g_Selection.reset();
				g_Selection.addList([150 + this.params.select]);
			}
			this.shot = 0;
			this.shotStart = now;
		}

		// The engine believes the mouse is at the middle of the window: nothing is highlighted under it.
		g_Selection.setHighlightList([]);

		const shots = this.params.shots;
		const shot = shots[this.shot];
		if (this.ordered != this.shot)
		{
			this.ordered = this.shot;
			this.giveOrders(shot);
		}
		this.apply(shot);
		if (!this.reported && now - this.shotStart > (shot.settle ?? this.settleMs) && !this.waiting(shot))
		{
			print("[ARTPREVIEW] shot " + shot.name + "\n");
			this.reportUpgrades();
			this.reported = true;
			this.reportedAt = now;
		}
		// The hold is counted from the report, so that a long settle (people at work) still leaves the
		// screenshot its time before the next shot moves the camera.
		if (this.reported && now - this.reportedAt > this.holdMs)
		{
			++this.shot;
			this.reported = false;
			this.shotStart = now;
			// The page opens from the second shot on, once the window has its final size.
			if (this.params.page && this.shot == 1)
				pageLoop(this.params.page, { "civ": g_Players[1].civ });
			if (this.shot >= shots.length)
			{
				print("[ARTPREVIEW] done\n");
				Engine.Exit(0);
			}
		}
	},

	/** Entity ids of the items, by tag: the map script places them in order from id 150. */
	"idOf": function(tag)
	{
		if (!this.ids)
		{
			this.ids = {};
			this.params.items.forEach((item, i) => {
				if (item.tag)
					this.ids[item.tag] = 150 + i;
			});
		}
		return this.ids[tag];
	},

	/**
	 * A shot with `until` ({"tag", "progress"}) waits until the tagged entity's upgrade has reached that
	 * progress (0 to 1; an entity that is gone has finished, it was replaced by its upgraded template).
	 */
	"waiting": function(shot)
	{
		if (!shot.until)
			return false;
		const state = Engine.GuiInterfaceCall("GetEntityState", this.idOf(shot.until.tag));
		if (!state)
			return false;
		const progress = state.upgrade && state.upgrade.isUpgrading ? state.upgrade.progress : 0;
		return progress < shot.until.progress;
	},

	/** Prints the progress of every tagged entity that is upgrading (the upgrade scenes time their shots on it). */
	"reportUpgrades": function()
	{
		for (const item of this.params.items)
		{
			if (!item.tag)
				continue;
			const state = Engine.GuiInterfaceCall("GetEntityState", this.idOf(item.tag));
			if (state && state.upgrade && state.upgrade.isUpgrading)
				print("[ARTPREVIEW] upgrade " + item.tag + " " + state.upgrade.progress.toFixed(2) + "\n");
		}
	},

	"giveOrders": function(shot)
	{
		for (const order of shot.orders || [])
		{
			const cmd = { "type": order.type, "entities": [this.idOf(order.unit)], "queued": false };
			if (order.type == "walk")
			{
				cmd.x = order.x;
				cmd.z = order.z;
			}
			else if (order.type == "upgrade")
				// Starts the upgrade of the item `unit` into `template` (paid by player 1).
				cmd.template = order.template;
			else if (order.type == "construct")
			{
				// Lays a foundation of `template` (paid by player 1) and sends the unit to build it.
				Object.assign(cmd, {
					"template": order.template, "x": order.x, "z": order.z, "angle": order.angle ?? 0, "actorSeed": 1,
					"autorepair": true, "autocontinue": false
				});
			}
			else
			{
				cmd.target = this.idOf(order.target);
				if (order.type == "attack")
					cmd.allowCapture = false;
			}
			Engine.PostNetworkCommand(cmd);
			print("[ARTPREVIEW] order " + JSON.stringify(cmd) + "\n");
		}
	},

	"yawSign": 1,

	/**
	 * SetCameraData takes the camera *position*, not its pivot: put the camera
	 * `zoom` metres from the target, along the viewing direction. The sign of
	 * the yaw is checked once against the engine's own idea of the pivot.
	 */
	"apply": function(shot)
	{
		const pitch = shot.pitch * Math.PI / 180;
		const yaw = shot.yaw * Math.PI / 180;
		const y = shot.height ?? 0;
		const place = sign => {
			const forward = [sign * Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
			Engine.SetCameraData(shot.x - forward[0] * shot.zoom, y - forward[1] * shot.zoom, shot.z - forward[2] * shot.zoom,
				pitch, yaw, shot.zoom);
		};
		place(this.yawSign);
		const pivot = Engine.GetCameraPivot();
		if (Math.hypot(pivot.x - shot.x, pivot.z - shot.z) > 1)
		{
			this.yawSign = -this.yawSign;
			place(this.yawSign);
		}
	}
};
