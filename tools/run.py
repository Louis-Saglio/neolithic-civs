#!/usr/bin/env python3
"""Run a game of the mod headless (or in a window) and report what happened.

Each run gets its own HOME under the scratch directory, with the working
copy's mod/ linked in as `neolithic` plus the test harness mod
(tools/harness/mod), which prints the state of each player as
`[NEOLITHIC] {json}` lines every few game minutes and ends the game after
--minutes.

    tools/run.py                                   # Petra against Petra, Linear Pottery, 30 minutes
    tools/run.py --map random/mainland --seed 3 --minutes 10
    tools/run.py --visual --reveal --speed 2       # watch it (AI against AI, observer)
    tools/run.py --visual --reveal --camera 6      # the camera tours the villages and fights
    tools/run.py --civ athen --minutes 2           # a vanilla civilisation (hidden in game setup)
    tools/run.py --civ tryp,lbk                    # one civilisation per player, in order
    tools/run.py --validate --minutes 1            # create one entity of every template of the mod first
    tools/run.py --scenario mechanics --human 1 --minutes 1   # check the new code and key mechanics
    tools/run.py --scenario hunting --human 1 --minutes 3     # hunters, dogs and spearmen against wild game
    tools/run.py --ai none --fights fights.json --minutes 4   # scripted fights, no AI
    tools/run.py --comeback 15:1 --civ lbk                    # player 1 loses its army at minute 15
    tools/run.py --scenario fire --ai none --size 512 --minutes 10  # time to burn or break buildings by material

The JSON lines go to OUT/report.jsonl and the engine's output to
OUT/stdout.log; errors and warnings of the engine log are printed at the end
and make the exit code non-zero, as does an engine crash.
"""

import argparse
import contextlib
import fcntl
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
SCRATCH = Path(os.environ.get("TMPDIR", "/tmp")) / "neolithic-run"
# Headless games share these slots machine-wide, whatever campaign or worktree starts them:
# a game takes about one core, so more games than cores only slow each one down, and their
# memory then spills into swap. Not under TMPDIR, which matrix.py sets per run.
SLOTS_DIR = Path(
    os.environ.get("NEOLITHIC_SLOTS_DIR")
    or Path(os.environ.get("XDG_RUNTIME_DIR") or f"/tmp/neolithic-{os.getuid()}") / "neolithic-slots"
)
SLOTS = int(os.environ.get("NEOLITHIC_SLOTS") or max(1, (os.cpu_count() or 2) - 2))
MIN_FREE_MB = int(os.environ.get("NEOLITHIC_MIN_FREE_MB") or 2048)


def available_mb():
    with open("/proc/meminfo") as meminfo:
        for line in meminfo:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    return MIN_FREE_MB


def slots_held():
    """How many slots are locked now (a lock that cannot be taken at once is held)."""
    held = 0
    for i in range(SLOTS):
        with open(SLOTS_DIR / f"slot-{i}", "a") as slot:
            try:
                fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                held += 1
    return held


def take_slot():
    """Wait for a free slot and keep it until this process ends (the kernel drops the lock even
    after a crash), then wait while memory is short and other games run."""
    SLOTS_DIR.mkdir(parents=True, exist_ok=True)
    told = False
    while True:
        for i in range(SLOTS):
            slot = open(SLOTS_DIR / f"slot-{i}", "a")  # noqa: SIM115 (held for the whole run)
            try:
                fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                slot.close()
                continue
            while available_mb() < MIN_FREE_MB and slots_held() > 1:
                if not told:
                    print(f"run: under {MIN_FREE_MB} MB of free memory, waiting", file=sys.stderr, flush=True)
                    told = True
                time.sleep(5)
            return slot
        if not told:
            print(f"run: all {SLOTS} game slots taken, waiting", file=sys.stderr, flush=True)
            told = True
        time.sleep(3)


def isolated_env(home):
    """The engine honours XDG_*_HOME before HOME: drop them so a run stays in its HOME."""
    env = {k: v for k, v in os.environ.items() if not (k.startswith("XDG_") and k.endswith("_HOME"))}
    env["HOME"] = str(home)
    return env


def prepare_home(home, args):
    shutil.rmtree(home, ignore_errors=True)
    mods = home / ".local/share/0ad/mods"
    mods.mkdir(parents=True)
    (mods / "neolithic").symlink_to(REPO / "mod")
    shutil.copytree(REPO / "tools/harness/mod", mods / "neolithic-harness")
    settings = {"minutes": args.minutes, "reportEvery": args.report_every}
    if args.camera:
        settings["camera"] = args.camera
    if args.scenario:
        settings["scenario"] = args.scenario
    if args.fights:
        settings["units"] = {"fights": json.loads(args.fights.read_text())}
    if args.comeback:
        minute, player, *disable = args.comeback.split(":")
        settings["units"] = {
            "comeback": {
                "minute": float(minute),
                "player": int(player),
                "disablePlayer": 1,
                "disable": disable,
            }
        }
    if args.validate:
        settings["validate"] = mod_templates()
        settings["techs"] = mod_techs()
        settings["keep"] = args.visual
    (mods / "neolithic-harness/simulation/data/neolithic_harness.json").write_text(json.dumps(settings))


def mod_templates():
    """Every entity template of the mod, by template name (abstract and player templates excluded)."""
    root = REPO / "mod/simulation/templates"
    names = sorted(str(path.relative_to(root).with_suffix("")) for path in root.rglob("*.xml"))
    return [name for name in names if not name.startswith(("special/", "template_", "mixins/"))]


def mod_techs():
    """Every technology of the mod, by name."""
    root = REPO / "mod/simulation/data/technologies"
    return sorted(str(path.relative_to(root).with_suffix("")) for path in root.rglob("*.json"))


def build_command(args):
    cmd = [
        "stdbuf",
        "-oL",
        "pyrogenesis",
        f"-autostart={args.map}",
        f"-autostart-seed={args.seed}",
        f"-autostart-aiseed={args.seed}",
        f"-autostart-size={args.size}",
        f"-autostart-players={args.players}",
        "-mod=public",
        "-mod=neolithic",
        "-mod=neolithic-harness",
    ]
    if args.biome:
        cmd.append(f"-autostart-biome={args.biome}")
    civs = args.civ.split(",")
    for player in range(1, args.players + 1):
        cmd.append(f"-autostart-civ={player}:{civs[(player - 1) % len(civs)]}")
        if player != args.human and args.ai != "none":
            cmd += [f"-autostart-ai={player}:{args.ai}", f"-autostart-aidiff={player}:{args.difficulty}"]
    if args.visual:
        # Sound stays on (muted): the session GUI assumes music exists.
        if args.reveal:
            cmd.append("-autostart-visibility=revealed")
        cmd += [
            f"-autostart-player={args.human or -1}",
            "-conf=sound.mastergain:0",
            "-conf=windowed:true",
            "-xres=1600",
            "-yres=900",
            f"-autostart-speed={args.speed}",
        ]
    else:
        cmd += ["-autostart-nonvisual", "-autostart-player=-1", "-autostart-disable-replay"]
    return cmd


# Houses by stage, for the summary line: Linear Pottery's longhouse stages; Trypillia's
# House, Two-storey House and Burnt House Mound.
HOUSES = {
    "lbk": [f"structures/lbk/longhouse_stage{stage}" for stage in (1, 2, 3)],
    "tryp": ["structures/tryp/house", "structures/tryp/house_two_storey", "structures/tryp/burnt_mound"],
}


def summarise(state):
    """One line per report: minute, then per player phase, population, soldiers and fights."""
    parts = [f"min {state['minute']:5.1f}"]
    for p in state["players"]:
        houses = [p["counts"].get(template, 0) for template in HOUSES.get(p["civ"], [])]
        parts.append(
            f"P{p['player']} {p['civ']} {p['state'][:3]} {p['phase']:7} pop {p['population']:3}/{p['popLimit']:3} "
            f"sold {p['soldiers']:3} (in enemy land {p['soldiersInEnemyTerritory']:2}) "
            f"houses {'/'.join(map(str, houses))} "
            + (f"herd {p['herd']['head']}/{p['herd']['limit']} " if p.get("herd", {}).get("limit") is not None else "")
            + f"kills {p['enemyUnitsKilled']:3} razed {p['enemyBuildingsDestroyed']:2}"
        )
    return " | ".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--map", default="random/mainland", help="map path under maps/, e.g. random/alpine_lakes")
    parser.add_argument("--biome", help="random-map biome, e.g. generic/temperate (default: the map's choice)")
    parser.add_argument("--minutes", type=float, default=30, help="game minutes before the harness ends the game")
    parser.add_argument("--report-every", type=float, default=1, help="game minutes between two reports")
    parser.add_argument("--players", type=int, default=2)
    parser.add_argument(
        "--civ", default="lbk", help="civilisation of every player, or a comma list (one per player, in turn)"
    )
    parser.add_argument("--ai", default="petra", help="AI of the players not played by hand (none: no AI)")
    parser.add_argument("--difficulty", type=int, default=3, help="AI difficulty (0 sandbox .. 5 very hard)")
    parser.add_argument("--human", type=int, default=0, help="visual: this player is played by hand (0: none)")
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--visual", action="store_true")
    parser.add_argument("--speed", type=float, default=1, help="visual: game speed (capped at 2 for a player)")
    parser.add_argument("--reveal", action="store_true", help="visual: the whole map is revealed")
    parser.add_argument(
        "--camera", type=float, default=0, help="visual: seconds between camera moves (villages and fights)"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=600,
        help="seconds without any output from the game before it is killed (a hang)",
    )
    parser.add_argument("--out", type=Path, help="output directory (default: scratch)")
    parser.add_argument("--quiet", action="store_true", help="print only the final summary")
    parser.add_argument("--validate", action="store_true", help="first create one entity of every template of the mod")
    parser.add_argument(
        "--scenario",
        choices=["mechanics", "hunting", "fire"],
        help="test scenario of the harness: mechanics or hunting (hunters against wild game), with --human 1; "
        "fire (time to burn or break buildings), with --ai none",
    )
    parser.add_argument(
        "--fights",
        type=Path,
        help="JSON list of scripted fights (sides a and b of [template, count]; use with --ai none)",
    )
    parser.add_argument(
        "--comeback",
        help="MINUTE:PLAYER[:TEMPLATE...]: the player (0: every player) loses its army and half its workers and "
        "keeps 300 food and 300 wood; player 1 loses the listed templates",
    )
    args = parser.parse_args()

    tag = f"{args.map.replace('/', '_')}-{args.civ.replace(',', '+')}-p{args.players}-s{args.size}-seed{args.seed}"
    home = SCRATCH / tag
    out = args.out or home / "out"
    prepare_home(home, args)
    out.mkdir(parents=True, exist_ok=True)
    report = (out / "report.jsonl").open("w")
    (out / "layout.jsonl").unlink(missing_ok=True)
    log = (out / "stdout.log").open("w", buffering=1)

    slot = None if args.visual else take_slot()  # noqa: F841 (the lock lasts as long as the process)
    started = time.monotonic()
    turns = 0
    # An engine error dialog (a failed assertion) hangs the game: the engine forks to show it
    # with xmessage, waits for the fork, then asks on stdin. The run kills the game's process
    # group (the fork included, which holds the output pipe) a few seconds after the error, or
    # at once when the prompt is out; stdin is a pipe nobody writes to. SIGKILL, because
    # answering "exit" aborts with a core dump. The watchdog kills a game silent for --timeout
    # seconds: the engine prints a line every turn, so silence means a hang, while a game that is
    # only slow (a loaded machine) goes on.
    dialog = []
    timed_out = threading.Event()
    last_output = [time.monotonic()]
    with subprocess.Popen(
        build_command(args),
        env=isolated_env(home),
        cwd=home,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    ) as proc:
        assert proc.stdout is not None

        def kill(reason):
            if proc.poll() is None:
                if reason == "timeout":
                    timed_out.set()
                print(f"run: {reason}, game killed", file=sys.stderr, flush=True)
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)

        def watch():
            while proc.poll() is None:
                if time.monotonic() - last_output[0] > args.timeout:
                    kill("timeout")
                    return
                time.sleep(5)

        watchdog = threading.Thread(target=watch, daemon=True)
        watchdog.start()
        try:
            for line in proc.stdout:
                last_output[0] = time.monotonic()
                if line.startswith("Turn "):
                    turns += 1
                    continue
                log.write(line)
                if line.startswith("Assertion failed") and not dialog:
                    dialog.append(line.strip())
                    # The prompt follows the call stack; kill anyway if it never comes.
                    grace = threading.Timer(5, kill, ["engine error dialog"])
                    grace.daemon = True
                    grace.start()
                elif dialog and len(dialog) < 2 and line.startswith("Location: "):
                    dialog.append(line.strip())
                if "Launch (D)ebugger, or (E)xit?" in line:
                    if not dialog:
                        dialog.append("engine error dialog")
                    kill("engine error dialog")
                    break
                if line.startswith(
                    (
                        "[NEOLITHIC-VALIDATE] ",
                        "[NEOLITHIC-MECHANICS] ",
                        "[NEOLITHIC-FIGHT] ",
                        "[NEOLITHIC-COMEBACK] ",
                        "[NEOLITHIC-FIRE] ",
                        "[CAMERA] ",
                    )
                ):
                    print(line.rstrip(), flush=True)
                if line.startswith("[NEOLITHIC-LAYOUT] "):
                    with open(out / "layout.jsonl", "a") as layout:
                        layout.write(line[len("[NEOLITHIC-LAYOUT] ") :])
                if line.startswith("[NEOLITHIC] "):
                    payload = line[len("[NEOLITHIC] ") :]
                    report.write(payload)
                    report.flush()
                    if not args.quiet:
                        print(summarise(json.loads(payload)), flush=True)
                # A visual game stays open on its summary screen once over: close it.
                if args.visual and line.startswith("[NEOLITHIC-END]"):
                    time.sleep(2)
                    proc.terminate()
                    proc.wait()
                    proc.returncode = 0
                    break
        except BaseException:
            # Ctrl-C or a crash of this script: the game runs in its own session, stop it too.
            kill("interrupted")
            raise
    elapsed = time.monotonic() - started

    errors = []
    interesting = home / ".local/state/0ad/log/interestinglog.html"
    if interesting.exists():
        text = interesting.read_text(errors="replace")
        entries = re.findall(r"(?:ERROR|WARNING)[^\n]*(?:\n(?!<p)[^\n]*)*", text)
        errors = [re.sub(r"<[^>]+>", "", entry).strip() for entry in entries]
    if dialog:
        errors.insert(0, "ENGINE ERROR DIALOG (game hung, killed): " + " ".join(dialog))
    if timed_out.is_set():
        errors.insert(0, f"TIMEOUT: no output for {args.timeout:.0f} s, game killed")
    (out / "errors.txt").write_text("\n".join(errors) + ("\n" if errors else ""))
    print(
        f"run: {turns} turns in {elapsed:.0f}s, exit {proc.returncode}, "
        f"{len(errors)} errors/warnings, report {out / 'report.jsonl'}"
    )
    for error in errors[:40]:
        print("  " + error[:600])
    failed = errors or timed_out.is_set() or proc.returncode not in (0, None)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
