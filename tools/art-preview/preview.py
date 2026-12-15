#!/usr/bin/env python3
"""Show the mod's models and units in 0 A.D. and save screenshots.

    tools/art-preview/preview.py longhouse                # all shots of the longhouse
    tools/art-preview/preview.py longhouse --shots front  # one shot
    tools/art-preview/preview.py --actor structures/neolithic/pen.xml --shots overview
    tools/art-preview/preview.py --row units/neolithic/lbk/adze_male.xml "units/lbk/cow|"   # a row
    tools/art-preview/preview.py --scene work             # real units at work (scenes.py)
    tools/art-preview/preview.py --scene-file village.json  # a scene written by another script

Visual runs share the screen: wrap the command in the screen lock if other
agents or people use it (`flock <lock file> tools/art-preview/preview.py ...`).

What it does:

1. builds an isolated HOME under the scratch directory with two mods: a
   copy of this repository's mod (so that files can be edited while the game
   runs) and the `neolithic-art-preview` mod of this directory (a flat map,
   a camera director);
2. writes the scene (actor, vanilla units for scale, camera shots) as JSON;
3. starts `pyrogenesis` in a window, waits for the director's `[ARTPREVIEW]
   shot <name>` lines and screenshots the window with `grim` (Wayland /
   Hyprland) after each one;
4. stops the game and reports errors from the engine's `interestinglog.html`.

The engine ignores `$HOME` when XDG_*_HOME variables are set, so those are
unset for the game (same trick as tools/bench).
"""

import argparse
import contextlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes  # noqa: E402  (people at work: scenes.py)


REPO = HERE.parent.parent
SCRATCH = Path(os.environ.get("TMPDIR", "/tmp")) / "neolithic-art-preview"
MAP_CENTRE = 256.0  # metres; the map is 128 tiles of 4 m

# Vanilla unit giving the human scale (about 1.7 m tall), owned by the same player.
SCALE_UNIT = "units/brit/support_female_citizen"

# Camera shots. `look_at` is (x, z, height) in the *model's* frame: x to the right, z along
# the long axis (negative z is the front, with the door, in Blender's +Y terms: see docs/ART.md),
# height above the ground. `yaw` is in degrees: for "relative" shots it is added to the yaw
# that looks at the model's front from outside (0 = facing the front, 180 = from behind);
# otherwise it is the world yaw (0 = looking towards +Z, like the game's default camera).
SHOTS = {
    "overview": {"yaw": 0, "pitch": 35, "zoom": 70},
    "front": {"relative": True, "yaw": 0, "pitch": 22, "zoom": 38, "look_at": (0, -12, 2.5)},
    "back": {"relative": True, "yaw": 180, "pitch": 22, "zoom": 38, "look_at": (0, 12, 2.5)},
    "side": {"relative": True, "yaw": 90, "pitch": 18, "zoom": 48, "look_at": (0, 0, 2.5)},
    "corner": {"relative": True, "yaw": 35, "pitch": 28, "zoom": 45, "look_at": (0, -4, 2)},
    "top": {"yaw": 0, "pitch": 80, "zoom": 60, "look_at": (0, 0, 0)},
    # Rows of people (--row): the camera looks along +Z at figures facing it; `zoom` is the row's width times 1.2.
    # People are about 3.85 m tall in the game's units (2.24 times life size). The camera pivot stays on the
    # ground, so these shots look at a ground point beyond the row, on the line of sight through the chests.
    "row": {"yaw": 0, "pitch": 15, "zoom": 24, "look_at": (0, 9.5, 0)},
    "row_close": {"yaw": 0, "pitch": 15, "zoom": 19, "look_at": (0, 9.5, 0)},
    "portrait": {"yaw": 0, "pitch": 15, "zoom": 15, "look_at": (0, 9.5, 0)},
    "row_back": {"yaw": 180, "pitch": 15, "zoom": 19, "look_at": (0, -9.5, 0)},
    "bust": {"yaw": 0, "pitch": 10, "zoom": 23, "look_at": (0, 18.7, 0)},
}

# Per-model presets: actor, where the scale units stand (x, z relative to the model) and default shots.
PRESETS = {
    "pen": {
        "actor": "structures/neolithic/pen.xml",
        "units": [(0.5, -7.0), (-1.0, 1.0)],  # one outside the gate, one inside
        "shots": ["overview", "front", "corner", "top"],
        "scale": 0.45,
    },
    "forager_camp": {
        "actor": "structures/neolithic/forager_camp.xml",
        "units": [(0.0, -3.0), (-1.5, 0.6), (2.0, 4.2)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.3,
    },
    "founders_camp": {
        "actor": "structures/neolithic/founders_camp.xml",
        "units": [(0.0, -3.5), (-1.2, 0.8), (2.5, 4.0)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.34,
    },
    "work_camp": {
        "actor": "structures/neolithic/work_camp.xml",
        "units": [(0.0, -2.2), (1.4, 1.4)],
        "shots": ["overview", "corner", "front", "top"],
        "scale": 0.25,
    },
}


def _preset(
    actor: str,
    scale: float,
    units: list[tuple[float, float]],
    shots: list[str] | None = None,
    template: str | None = None,
) -> dict:
    """A building of tools/blender: its actor, its template (placed instead of the bare actor unless --bare),
    the camera distance factor (1.0 for a 30 m longhouse) and where the scale units stand."""
    return {
        "actor": f"structures/neolithic/{actor}.xml",
        "template": template,
        "scale": scale,
        "units": units,
        "shots": shots or ["overview", "corner", "front", "top"],
    }


PRESETS |= {
    "longhouse_stage1": _preset(
        "longhouse_stage1", 1.0, [(2.5, -9.0), (-6.5, 0.0)], None, "structures/lbk/longhouse_stage1"
    ),
    "longhouse_stage2": _preset(
        "longhouse_stage2", 1.0, [(2.5, -9.0), (-6.5, 0.0)], None, "structures/lbk/longhouse_stage2"
    ),
    "longhouse_stage3": _preset(
        "longhouse_stage3",
        1.0,
        [(2.5, -16.0), (-6.5, 0.0), (6.5, 8.0)],
        ["overview", "corner", "front", "back", "side", "top"],
        "structures/lbk/longhouse_stage3",
    ),
    "fndn_longhouse": _preset("fndn_longhouse", 1.0, [(2.5, -16.0), (-6.5, 0.0)]),
    "longhouse_stage3_rubble": _preset("longhouse_stage3_rubble", 1.0, [(2.5, -16.0), (-6.5, 0.0)]),
    "longhouse_founders": _preset(
        "longhouse_founders", 1.15, [(-5.0, -17.0), (3.0, -6.0), (8.0, 4.0)], None, "structures/lbk/civil_centre"
    ),
    "fndn_longhouse_founders": _preset("fndn_longhouse_founders", 1.15, [(-5.0, -17.0), (3.0, -6.0)]),
    "longhouse_founders_rubble": _preset("longhouse_founders_rubble", 1.15, [(-5.0, -17.0), (3.0, -6.0)]),
    "longhouse_hamlet": _preset(
        "longhouse_hamlet", 0.85, [(-3.0, -11.0), (4.0, 0.0)], None, "structures/lbk/daughter_hamlet"
    ),
    "longhouse_great": _preset(
        "longhouse_great", 1.6, [(3.0, -27.0), (-8.0, 0.0)], None, "structures/lbk/great_longhouse"
    ),
    "storage_pits": _preset("storage_pits", 0.55, [(1.0, -8.5), (-7.5, 2.0)], None, "structures/lbk/storage_pits"),
    "carpentry_yard": _preset("carpentry_yard", 0.55, [(1.0, -8.0), (7.5, 2.0)], None, "structures/lbk/carpentry_yard"),
    "stone_yard": _preset("stone_yard", 0.55, [(1.0, -8.0), (7.5, 2.0)], None, "structures/lbk/stone_yard"),
    "toolmaker": _preset("toolmaker", 0.6, [(1.0, -9.5), (-9.5, 2.0)], None, "structures/lbk/toolmaker"),
    "ditch_long": _preset("ditch_long", 0.9, [(0.0, -4.0), (6.0, 6.0)], None, "structures/lbk/ditch_long"),
    "ditch_post": _preset("ditch_post", 0.35, [(0.0, -5.0), (4.5, 1.0)], None, "structures/lbk/corner_post"),
    "screened_gate": _preset("screened_gate", 0.9, [(0.0, -5.0), (0.0, 6.0)], None, "structures/lbk/screened_gate"),
    "field": _preset("field", 0.75, [(0.5, -14.0), (-6.0, 0.0), (6.0, -6.0)], None, "structures/lbk/field"),
    "river_landing": _preset("river_landing", 0.6, [(0.0, -11.0), (0.0, 5.0)], None, "structures/lbk/river_landing"),
    "cattle_pen": _preset("cattle_pen", 0.6, [(1.0, -10.5), (0.0, 0.0)], None, "structures/lbk/cattle_pen"),
    "well": _preset("well", 0.45, [(1.0, -5.0), (-4.5, 1.0)], None, "structures/lbk/well"),
    "well_deep": _preset("well_deep", 0.45, [(1.0, -5.0), (-4.5, 1.0)], None, "structures/lbk/well_deep"),
    "cemetery": _preset("cemetery", 0.8, [(1.0, -12.0), (-2.0, 0.0)], None, "structures/lbk/cemetery"),
    "ritual_enclosure": _preset(
        "ritual_enclosure", 1.3, [(1.0, -21.0), (0.0, 2.5)], None, "structures/lbk/ritual_enclosure"
    ),
    "exchange_place": _preset("exchange_place", 0.8, [(1.0, -12.5), (0.0, 3.0)], None, "structures/lbk/exchange_place"),
}


def isolated_env(home: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not (k.startswith("XDG_") and k.endswith("_HOME"))}
    env["HOME"] = str(home)
    return env


def install_mods(
    home: Path,
    items: list,
    shots: list,
    mod_dir: Path,
    hold_ms: int,
    show_gui: bool,
    templates: dict[str, str] | None = None,
    extra: dict | None = None,
) -> None:
    """Fresh mods folder: a copy of the mod under test + the preview mod with this run's scene."""
    mods = home / ".local/share/0ad/mods"
    shutil.rmtree(mods, ignore_errors=True)
    mods.mkdir(parents=True)
    shutil.copytree(mod_dir, mods / "neolithic", ignore=shutil.ignore_patterns("*.blend", "__pycache__"))
    preview_mod = mods / "neolithic-art-preview"
    shutil.copytree(HERE / "mod", preview_mod)
    for name, xml in (templates or {}).items():  # templates of a scene (scenes.py)
        path = preview_mod / "simulation/templates" / f"{name}.xml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(xml)
    (preview_mod / "simulation/data").mkdir(parents=True, exist_ok=True)
    if extra and extra.get("hideTerritory"):  # no coloured territory borders on the screenshots
        (preview_mod / "simulation/data/territorymanager.xml").write_text(
            "<?xml version='1.0' encoding='utf-8'?>\n<TerritoryManager>\n  <ImpassableCost>4</ImpassableCost>\n"
            "  <BorderThickness>0.75</BorderThickness>\n  <BorderSeparation>0.85</BorderSeparation>\n"
            "  <VisibilityStatus>hidden</VisibilityStatus>\n</TerritoryManager>\n"
        )
    (preview_mod / "simulation/data/neolithic_art_preview.json").write_text(
        json.dumps({"items": items, "shots": shots, "holdMs": hold_ms, "showGui": show_gui, **(extra or {})}, indent=1)
    )


def compress(path: Path) -> None:
    """Shrink a screenshot for the repository: 1280x720, 160-colour palette (about 0.6 MB instead of 2.5)."""
    from PIL import Image

    image = Image.open(path).convert("RGB").resize((1280, 720), Image.LANCZOS)
    image.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(
        path, optimize=True
    )


def process_tree(pid: int) -> set[int]:
    """The process and its descendants: the engine re-launches itself when it restarts into the
    selected mods, so the window may belong to a child of the process we started."""
    found, todo = {pid}, [pid]
    while todo:
        pgrep = subprocess.run(["pgrep", "-P", str(todo.pop())], capture_output=True, text=True, check=False)
        children = pgrep.stdout.split()
        for child in map(int, children):
            if child not in found:
                found.add(child)
                todo.append(child)
    return found


def find_client(pid: int) -> dict | None:
    out = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, check=True).stdout
    tree = process_tree(pid)
    return next((c for c in json.loads(out) if c["pid"] in tree), None)


def is_active(pid: int) -> bool:
    """Whether the focused window is the game's."""
    out = subprocess.run(["hyprctl", "activewindow", "-j"], capture_output=True, text=True, check=False).stdout
    try:
        return json.loads(out).get("pid") in process_tree(pid)
    except json.JSONDecodeError:
        return False


def raise_window(pid: int) -> bool:
    """Bring the game's window to the front and say whether it is the focused one: `grim` captures a screen
    region, so a window of someone else in front (a browser) would end up in the screenshot."""
    for _ in range(5):
        client = find_client(pid)
        if client is None:
            return False
        win = f'window = "address:{client["address"]}"'
        for call in (f"hl.dsp.focus({{ {win} }})", "hl.dsp.window.bring_to_top()"):
            subprocess.run(["hyprctl", "dispatch", call], capture_output=True, text=True, check=False)
        time.sleep(0.4)
        out = subprocess.run(["hyprctl", "activewindow", "-j"], capture_output=True, text=True, check=False).stdout
        try:
            if json.loads(out).get("address") == client["address"]:
                return True
        except json.JSONDecodeError:
            pass
    return False


def black_band(path: Path) -> bool:
    """Whether the screenshot has a black band along its right or bottom edge: part of the window lay off
    the screen (see `free_area`)."""
    from PIL import Image

    image = Image.open(path).convert("L")
    w, h = image.size
    for box in ((w - max(4, w // 25), 0, w, h), (0, h - max(4, h // 25), w, h)):
        strip = image.crop(box)
        if sum(strip.histogram()[:3]) >= 0.99 * strip.width * strip.height:
            return True
    return False


def free_area() -> tuple[int, int, int, int]:
    """(left, top, right, bottom) of the focused monitor, in layout coordinates, less the bars, docks and
    notification columns drawn over windows (Hyprland layers on the top and overlay levels that span an
    edge). A window placed partly off the screen came out with a black band; one under the notification
    column could have a notification over it."""

    def hyprctl(what: str):
        return json.loads(subprocess.run(["hyprctl", what, "-j"], capture_output=True, text=True, check=False).stdout)

    monitors = hyprctl("monitors")
    mon = next((m for m in monitors if m.get("focused")), monitors[0])
    scale = mon.get("scale", 1.0) or 1.0
    x0, y0 = mon["x"], mon["y"]
    left, top = x0, y0
    right, bottom = x0 + round(mon["width"] / scale), y0 + round(mon["height"] / scale)
    width, height = right - left, bottom - top
    layers = hyprctl("layers")
    for level, surfaces in layers.get(mon["name"], {}).get("levels", {}).items():
        if level not in ("2", "3"):
            continue
        for s in surfaces:
            lx, ly, lw, lh = s["x"] - x0, s["y"] - y0, s["w"], s["h"]
            if lw <= 1 or lh <= 1 or (lw >= width and lh >= height):
                continue
            if lw >= width / 2 and ly == 0:
                top = max(top, y0 + lh)
            elif lw >= width / 2 and ly + lh >= height:
                bottom = min(bottom, y0 + ly)
            elif lh >= height / 2 and lx + lw >= width:
                right = min(right, x0 + lx)
            elif lh >= height / 2 and lx == 0:
                left = max(left, x0 + lw)
    return left, top, right, bottom


def away_from_cursor(width: int, height: int) -> tuple[int, int]:
    """A position for the window inside the free area of the screen (`free_area`) that leaves the mouse
    cursor outside it: an entity under the cursor is drawn highlighted (health bar, selection outline) in
    the screenshot. Without such a corner, the one farthest from the cursor."""
    try:
        left, top, right, bottom = free_area()
    except (ValueError, KeyError, StopIteration, IndexError):
        left, top, right, bottom = 0, 0, width + 80, height + 120
    xs = (left + 10, max(left + 10, right - width - 10))
    ys = (top + 10, max(top + 10, bottom - height - 10))
    corners = [(x, y) for y in ys for x in xs]
    if right - left < width or bottom - top < height:
        print(f"[preview] the window ({width} x {height}) does not fit the free screen area", file=sys.stderr)
    out = subprocess.run(["hyprctl", "cursorpos"], capture_output=True, text=True, check=False).stdout
    try:
        cx, cy = (float(v) for v in out.replace(",", " ").split()[:2])
    except ValueError:
        return corners[0]
    for x, y in corners:
        if not (x - 20 <= cx <= x + width + 20 and y - 20 <= cy <= y + height + 20):
            return x, y
    return max(corners, key=lambda c: abs(c[0] + width / 2 - cx) + abs(c[1] + height / 2 - cy))


def place_window(pid: int, width: int, height: int) -> tuple[int, int, int, int] | None:
    """Float the game's window in Hyprland at a fixed size and return its (x, y, w, h).

    A tiled window would be squeezed next to whatever is on the workspace, so
    screenshots would have an arbitrary size. Hyprland >= 0.55 dispatches
    through Lua (`hl.dsp.*`).
    """
    client = find_client(pid)
    if client is None:
        known = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, check=False).stdout
        print(
            f"[preview] no window for pid tree {sorted(process_tree(pid))}; "
            f"clients: {[(c['pid'], c['class']) for c in json.loads(known)]}",
            file=sys.stderr,
        )
        return None
    win = f'window = "address:{client["address"]}"'
    at = away_from_cursor(width, height)
    if client.get("fullscreen"):  # a window that opened fullscreen cannot be resized
        for call in (
            f'hl.dsp.window.fullscreen({{ action = "unset", {win} }})',
            f'hl.dsp.window.fullscreen({{ mode = 0, action = "set", {win} }})',
        ):
            subprocess.run(["hyprctl", "dispatch", call], capture_output=True, text=True, check=False)
        time.sleep(0.5)
    for call in (
        f'hl.dsp.window.float({{ action = "set", {win} }})',
        f"hl.dsp.window.resize({{ x = {width}, y = {height}, {win} }})",
        f"hl.dsp.window.move({{ x = {at[0]}, y = {at[1]}, {win} }})",
        f"hl.dsp.focus({{ {win} }})",
        "hl.dsp.window.bring_to_top()",
    ):
        result = subprocess.run(["hyprctl", "dispatch", call], capture_output=True, text=True, check=False)
        if "ok" not in result.stdout:
            print(
                f"[preview] hyprctl dispatch {call}: {result.stdout.strip()} {result.stderr.strip()}", file=sys.stderr
            )
    previous = last_seen = None
    for _ in range(30):  # wait until the game has re-created its viewport at the new size
        time.sleep(0.4)
        client = find_client(pid)
        geometry = (*client["at"], *client["size"]) if client else None
        if geometry == previous and client and client["floating"]:
            return geometry
        previous = geometry
        last_seen = geometry or last_seen
    print(f"[preview] window did not settle (last seen {last_seen})", file=sys.stderr)
    return last_seen


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", nargs="?", help=f"preset name: {', '.join(PRESETS)}")
    ap.add_argument("--actor", help="actor path relative to art/actors (overrides the preset)")
    ap.add_argument("--shots", help=f"comma-separated shots among {', '.join(SHOTS)}")
    ap.add_argument(
        "--scene",
        choices=sorted(scenes.SCENES),
        help="real units at work, in a fight or walking (scenes.py), instead of a static model",
    )
    ap.add_argument(
        "--scene-file",
        type=Path,
        help="a scene as JSON: items, shots, and optionally templates, players, terrain, landHeight, patches "
        "(rectangles of another terrain or height, e.g. water: mod/maps/random/neolithic_art_preview.js)",
    )
    ap.add_argument("--stations", type=int, help="only the first N stations of a --scene")
    ap.add_argument(
        "--row",
        nargs="+",
        metavar="ACTOR",
        help="line up these actors (paths under art/actors, or templates followed by a '|') facing the camera, "
        "instead of the preset's model",
    )
    ap.add_argument("--spacing", type=float, default=2.2, help="metres between the actors of a --row")
    ap.add_argument(
        "--scale",
        type=float,
        help="camera distance factor relative to a longhouse shot (small subjects: 0.05-0.3; default: the preset's)",
    )
    ap.add_argument("--units", type=int, help="how many scale units to place (default: the preset's)")
    ap.add_argument(
        "--extra",
        action="append",
        default=[],
        metavar="TEMPLATE@X,Z",
        help="more entities, offsets in metres from the model (repeatable)",
    )
    ap.add_argument(
        "--angle",
        type=float,
        default=3 * math.pi / 4,
        help="rotation of the model about the vertical axis, radians (default: the game's default placement angle)",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=SCRATCH / "shots",
        help="screenshot directory (default: under the scratch directory)",
    )
    ap.add_argument("--mod", type=Path, default=REPO / "mod", help="mod under test")
    ap.add_argument("--size", default="1600x900", help="window size")
    ap.add_argument("--civ", default="lbk", help="civilisation of the players (player colour, scenes' units)")
    ap.add_argument(
        "--hold-ms", type=int, default=1500, help="how long every shot stays up after its screenshot signal"
    )
    ap.add_argument("--show-gui", action="store_true", help="keep the game's interface in the screenshots")
    ap.add_argument("--select", type=int, help="select the entity of this item (0: the model or the row's first)")
    ap.add_argument(
        "--page",
        help="open this GUI page over the game from the second shot on, e.g. page_structree.xml (implies --show-gui)",
    )
    ap.add_argument("--bare", action="store_true", help="show the preset's actor, not its building template")
    ap.add_argument("--full-size", action="store_true", help="keep screenshots at the window's size, uncompressed")
    ap.add_argument("--timeout", type=int, default=300, help="seconds before the run is given up")
    ap.add_argument("--keep-open", action="store_true", help="do not exit after the last shot (kill the game yourself)")
    args = ap.parse_args()
    # Stopped from outside (`timeout`, `kill`): still stop the game (the `finally` below).
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))

    preset = PRESETS.get(args.model or "", {"actor": None, "units": [(1.5, 8.0)], "shots": ["overview", "corner"]})
    if args.row:
        preset = {"actor": args.row[0], "units": [], "shots": ["row", "row_close"], "scale": 1.0}
        args.angle = math.pi  # facing the camera, which looks along +Z
    actor = args.actor or preset["actor"]
    if not actor and not args.scene and not args.scene_file:
        ap.error("give a preset name, --actor, --row, --scene or --scene-file")
    name = args.model or (Path(actor).stem if actor else "scene")
    shot_names = args.shots.split(",") if args.shots else preset.get("shots", [])
    unit_spots = preset.get("units", [])[: args.units] if args.units is not None else preset.get("units", [])

    c = MAP_CENTRE
    # The engine draws a model turned by (rotation + pi): see docs/ART.md. `world` maps a
    # model-frame offset (x right, z along the model's Z axis) to a world offset.
    phi = args.angle + math.pi

    def world(x: float, z: float) -> tuple[float, float]:
        return x * math.cos(phi) + z * math.sin(phi), -x * math.sin(phi) + z * math.cos(phi)

    main_template = preset.get("template") if not args.actor and not args.bare else None
    items = [{"template": main_template or f"actor|{actor}", "x": c, "z": c, "angle": args.angle, "player": 1}]
    if args.row:
        items = [
            {
                "template": a.removesuffix("|") if a.endswith("|") else f"actor|{a}",
                "x": c + (i - (len(args.row) - 1) / 2) * args.spacing,
                "z": c,
                "angle": args.angle,
                "player": 1,
            }
            for i, a in enumerate(args.row)
        ]
    for x, z in preset.get("copies", []):
        items.append(
            {
                "template": f"actor|{actor}",
                "x": c + world(x, z)[0],
                "z": c + world(x, z)[1],
                "angle": args.angle,
                "player": 1,
            }
        )
    items += [
        {"template": SCALE_UNIT, "x": c + world(x, z)[0], "z": c + world(x, z)[1], "angle": 2.0 + i, "player": 1}
        for i, (x, z) in enumerate(unit_spots)
    ]
    for extra in args.extra:
        template, at = extra.split("@")
        x, z = (float(v) for v in at.split(","))
        items.append({"template": template, "x": c + world(x, z)[0], "z": c + world(x, z)[1], "angle": 0, "player": 1})
    shots = []
    for shot in shot_names:
        s = SHOTS[shot]
        lx, lz, ly = s.get("look_at", (0, 0, 0))
        wx, wz = world(lx, lz)
        yaw = s["yaw"] + (math.degrees(args.angle) + 180 if s.get("relative") else 0)
        k = (
            args.scale if args.scale is not None else preset.get("scale", 1.0)
        )  # small models: closer camera, look-at points scaled alike
        wx, wz = wx * k, wz * k
        zoom = s["zoom"] * k
        if args.row and shot == "row":
            zoom = max(19.0, 9.5 + 1.1 * args.spacing * len(args.row))
        shots.append(
            {"name": shot, "x": c + wx, "z": c + wz, "height": ly * k, "yaw": yaw, "pitch": s["pitch"], "zoom": zoom}
        )

    templates: dict[str, str] = {}
    players = 1
    extra: list[dict] = []
    if args.scene:
        items, shots, templates, players, *extra = scenes.SCENES[args.scene](args.stations)
        name = args.scene
    gui_extra = {k: v for k, v in (("select", args.select), ("page", args.page)) if v is not None}
    for scene_extra in extra:  # a scene's terrain and patches (scenes.lineup)
        gui_extra |= scene_extra
    if args.scene_file:
        scene = json.loads(args.scene_file.read_text())
        items, shots = scene["items"], scene["shots"]
        templates, players = scene.get("templates", {}), scene.get("players", 1)
        gui_extra |= {k: scene[k] for k in ("terrain", "landHeight", "patches", "hideTerritory") if k in scene}
        name = scene.get("name", args.scene_file.stem)
    home = SCRATCH / "home"
    install_mods(home, items, shots, args.mod, args.hold_ms, args.show_gui or bool(args.page), templates, gui_extra)
    log_dir = home / ".local/state/0ad/log"
    shutil.rmtree(log_dir, ignore_errors=True)
    args.out.mkdir(parents=True, exist_ok=True)

    xres, yres = args.size.split("x")
    cmd = [
        "stdbuf",
        "-oL",
        "pyrogenesis",
        "-autostart=random/neolithic_art_preview",
        "-autostart-seed=1",
        "-autostart-size=128",
        f"-autostart-players={players}",
        "-autostart-player=1",
        *[f"-autostart-civ={p}:{args.civ}" for p in range(1, players + 1)],
        "-autostart-victory=endless",
        "-autostart-disable-replay",
        "-autostart-visibility=revealed",
        "-mod=public",
        "-mod=neolithic",
        "-mod=neolithic-art-preview",
        "-nosound",
        "-conf=windowed:true",
        f"-xres={xres}",
        f"-yres={yres}",
        "-conf=view.zoom.min:5",
        "-conf=view.height.min:1",
        "-conf=view.rotate.x.min:5",
        "-conf=view.rotate.x.max:89",
        "-conf=hidpi:false",
        "-conf=silhouettes:false",  # else units behind a bush or a rock show as flat player colour
    ]
    print("[preview]", " ".join(cmd))
    game = subprocess.Popen(cmd, env=isolated_env(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    taken = []
    geometry = None
    deadline = time.monotonic() + args.timeout
    try:
        for line in game.stdout:
            if "ARTPREVIEW" in line or "ERROR" in line:
                print("[game]", line.rstrip())
            m = re.search(r"\[ARTPREVIEW\] shot (\w+)", line)
            if m:
                geometry = geometry or place_window(game.pid, int(xres), int(yres))
            if m and m.group(1).startswith("_"):
                continue  # a warm-up shot: no picture
            if m:
                geo = geometry
                target = args.out / f"{name}_{m.group(1)}.png"
                if geo is None:
                    print("[preview] window not found", file=sys.stderr)
                    continue
                x, y, w, h = geo
                # The screenshot is a screen region: take it only while the game's window is in front of
                # everything, as it was when the capture started and when it ended.
                for _ in range(3):
                    in_front = raise_window(game.pid)
                    if in_front:
                        subprocess.run(["grim", "-g", f"{x},{y} {w}x{h}", str(target)], check=True)
                        client = find_client(game.pid)
                        in_front = bool(client) and (*client["at"], *client["size"]) == geo and is_active(game.pid)
                    if in_front:
                        if black_band(target):
                            print(f"[preview] black band on {m.group(1)}: window off the screen", file=sys.stderr)
                        break
                else:
                    target.unlink(missing_ok=True)
                    print(
                        f"[preview] the game's window is not in front: no screenshot of {m.group(1)}", file=sys.stderr
                    )
                    continue
                if not args.full_size:
                    compress(target)
                taken.append(target)
                print(f"[preview] saved {target}")
            if "[ARTPREVIEW] done" in line and args.keep_open:
                break
            if time.monotonic() > deadline:
                print("[preview] timeout", file=sys.stderr)
                break
    finally:
        # The engine re-launches itself into the selected mods: stop the whole process tree, or the
        # re-launched game outlives this script, hangs without its parent and keeps its window on screen.
        tree = process_tree(game.pid)
        if not args.keep_open:
            for pid in tree:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGTERM)
        try:
            game.wait(timeout=20)
        except subprocess.TimeoutExpired:
            game.kill()
        if not args.keep_open:
            time.sleep(2)
            for pid in tree - {game.pid}:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGKILL)

    errors = log_dir / "interestinglog.html"
    if errors.exists():
        text = re.sub(r"<[^>]+>", "", errors.read_text(errors="replace"))
        lines = [ln for ln in text.splitlines() if ln.strip()]
        print(f"[preview] interestinglog.html: {len(lines)} lines")
        for ln in lines[:40]:
            print("   ", ln)
    return 0 if taken else 1


if __name__ == "__main__":
    sys.exit(main())
