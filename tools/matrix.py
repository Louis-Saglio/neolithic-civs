#!/usr/bin/env python3
"""Play every ordered pair of civilisations headless, in parallel, and score them.

Each game is a `tools/run.py` run (Petra against Petra) from a snapshot of
the working copy taken at the start, so the mod can be edited while a batch
runs. Games are played on every map with every seed, for each ordered pair
(mirrors included), and scored from the last report line of each player:

    strength = population + kills / 2 + 10 * (razed + captured buildings)
               + 25 * (phase - 1)

A player that is defeated loses. Otherwise the game's advantage is
(strength1 - strength2) / (strength1 + strength2); player 1 wins above
+0.15, player 2 below -0.15, else it is a draw.

    tools/matrix.py --civs lbk,tryp,yamn --maps mainland,alpine_lakes --seeds 1,2
    tools/matrix.py --summary OUT            # the tables of a finished batch again

--jobs caps the games this batch runs at once; the machine-wide limit is the
game slots of tools/run.py, shared by every batch and run, so several batches
can be started together without overloading the machine. A game killed before
its end (hung, or an engine error dialog) is not scored.

OUT/<pair>/<map>-seed<N>/ holds each run's report.jsonl, stdout.log and
errors.txt; OUT/results.json the scores; the tables are printed at the end.
"""

import argparse
import itertools
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
PHASES = {"village": 1, "town": 2, "city": 3}
WIN = 0.15


def strength(player):
    return (
        player["population"]
        + player["enemyUnitsKilled"] / 2
        + 10 * (player["enemyBuildingsDestroyed"] + player["enemyBuildingsCaptured"])
        + 25 * (PHASES.get(player["phase"], 1) - 1)
    )


def score(report):
    """Scores of a finished game from its report.jsonl (None when it has no report)."""
    lines = [line for line in report.read_text().splitlines() if line.strip()] if report.exists() else []
    if not lines:
        return None
    last = json.loads(lines[-1])
    p1, p2 = last["players"][:2]
    s1, s2 = strength(p1), strength(p2)
    defeated = [p["state"] == "defeated" for p in (p1, p2)]
    if defeated[0] != defeated[1]:
        advantage = -1.0 if defeated[0] else 1.0
    else:
        advantage = (s1 - s2) / (s1 + s2) if s1 + s2 else 0.0
    return {
        "minute": last["minute"],
        "advantage": round(advantage, 3),
        "winner": 1 if advantage > WIN else 2 if advantage < -WIN else 0,
        "players": [
            {
                "civ": p["civ"],
                "strength": round(strength(p), 1),
                "state": p["state"],
                "phase": p["phase"],
                "population": p["population"],
                "kills": p["enemyUnitsKilled"],
                "razed": p["enemyBuildingsDestroyed"] + p["enemyBuildingsCaptured"],
            }
            for p in (p1, p2)
        ],
    }


def snapshot(out):
    """A copy of the mod and tools, so that edits during the batch do not leak into it."""
    snap = out / "snapshot"
    shutil.rmtree(snap, ignore_errors=True)
    snap.mkdir(parents=True)
    shutil.copytree(REPO / "mod", snap / "mod", symlinks=True)
    shutil.copytree(REPO / "tools", snap / "tools", symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    return snap


def play(snap, out, pair, game_map, seed, minutes):
    run_dir = out / "+".join(pair) / f"{game_map}-seed{seed}"
    run_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(out / "tmp"))
    cmd = [
        sys.executable,
        str(snap / "tools/run.py"),
        "--civ",
        ",".join(pair),
        "--map",
        f"random/{game_map}",
        "--seed",
        str(seed),
        "--minutes",
        str(minutes),
        "--quiet",
        "--out",
        str(run_dir),
    ]
    with (run_dir / "run.txt").open("w") as log:
        code = subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=False).returncode
    errors = (
        [line for line in (run_dir / "errors.txt").read_text().splitlines() if line.strip()]
        if (run_dir / "errors.txt").exists()
        else ["no errors.txt"]
    )
    result = {"pair": list(pair), "map": game_map, "seed": seed, "exit": code, "errors": len(errors)}
    # A game killed before its end (a hang, an engine error dialog) has a partial report: no score.
    killed = any(line.startswith(("TIMEOUT", "ENGINE ERROR DIALOG")) for line in errors)
    result.update((not killed and score(run_dir / "report.jsonl")) or {"winner": None})
    print(
        f"{'+'.join(pair):10} {game_map:16} seed {seed:2}: exit {code} errors {len(errors)} "
        f"advantage {result.get('advantage')} winner {result.get('winner')}",
        flush=True,
    )
    return result


def tables(results):
    """Per ordered pair: wins of player 1 / draws / wins of player 2 and the mean advantage;
    per civilisation: its share of points (win 1, draw 0.5) against each other civilisation."""
    lines = []
    pairs = sorted({tuple(r["pair"]) for r in results})
    civs = sorted({c for p in pairs for c in p})
    lines.append("| P1 | P2 | games | P1 wins | draws | P2 wins | mean advantage P1 | errors |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for pair in pairs:
        rs = [r for r in results if tuple(r["pair"]) == pair and r.get("winner") is not None]
        wins = [sum(r["winner"] == w for r in rs) for w in (1, 0, 2)]
        mean = sum(r["advantage"] for r in rs) / len(rs) if rs else 0
        errors = sum(r["errors"] for r in results if tuple(r["pair"]) == pair)
        lines.append(
            f"| {pair[0]} | {pair[1]} | {len(rs)} | {wins[0]} | {wins[1]} | {wins[2]} | {mean:+.2f} | {errors} |"
        )
    lines.append("")
    lines.append("Points of the row civilisation against the column one (win 1, draw 0.5), both seats:")
    lines.append("")
    lines.append("| | " + " | ".join(civs) + " |")
    lines.append("|---|" + "---|" * len(civs))
    for a in civs:
        cells = []
        for b in civs:
            points = games = 0
            for r in results:
                if r.get("winner") is None:
                    continue
                for seat, other in ((0, 1), (1, 0)):
                    if r["pair"][seat] == a and r["pair"][other] == b:
                        games += 1
                        points += 0.5 if r["winner"] == 0 else 1 if r["winner"] == seat + 1 else 0
            cells.append(f"{points:g}/{games}" if games else "")
        lines.append(f"| {a} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--civs", default="lbk,tryp,yamn", help="civilisations; every ordered pair is played")
    parser.add_argument("--pairs", help="only these ordered pairs, e.g. yamn+lbk,lbk+yamn")
    parser.add_argument("--maps", default="mainland,alpine_lakes,lorraine_plain", help="random maps")
    parser.add_argument("--seeds", default="1,2", help="seeds, each played on every map")
    parser.add_argument("--minutes", type=float, default=30)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    parser.add_argument("--out", type=Path, default=Path(os.environ.get("TMPDIR", "/tmp")) / "neolithic-matrix")
    parser.add_argument("--summary", type=Path, help="print the tables of a finished batch and exit")
    args = parser.parse_args()

    if args.summary:
        print(tables(json.loads((args.summary / "results.json").read_text())))
        return 0
    civs = args.civs.split(",")
    pairs = (
        [tuple(p.split("+")) for p in args.pairs.split(",")] if args.pairs else list(itertools.product(civs, repeat=2))
    )
    games = [(p, m, int(s)) for p in pairs for m in args.maps.split(",") for s in args.seeds.split(",")]
    args.out.mkdir(parents=True, exist_ok=True)
    snap = snapshot(args.out)
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda g: play(snap, args.out, *g, args.minutes), games))
    (args.out / "results.json").write_text(json.dumps(results, indent=1))
    print(tables(results))
    failed = [r for r in results if r["exit"] or r["errors"] or r.get("winner") is None]
    print(f"{len(results)} games, {len(failed)} with errors, warnings or no report")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
