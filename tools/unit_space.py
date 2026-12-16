#!/usr/bin/env python3
"""Static analysis of the playable civilisations' units: what each is worth, from the templates alone.

    tools/unit_space.py                    # every table
    tools/unit_space.py --civs lbk,tryp    # these civilisations only
    tools/unit_space.py --check FIGHTS     # compare the fight model with scripted fights (run.py --fights output)

No game is played. Each unit becomes a vector of numbers derived from its merged template (cost,
health against each damage type, damage per second, range, speed, gathering rates), and:

1. Dominance, within a role (fighters, workers): a unit beaten by another unit on every dimension
   for its cost is dominated; one that leads on a single dimension is a niche; one that leads on
   many is suspect.
2. The fight matrix: M[i][j] is the outcome of a fight between i and j at equal cost (and at equal
   population, for the end of a game), from a first-order model (below). From it:
   - the army mix no opponent can exploit (the equilibrium of the zero-sum game, by multiplicative
     weights): a unit that never enters it is useless in fights, one that takes most of it is too
     strong;
   - the transitive share of the matrix: how much of it is one scale of strength (A > B > C) rather
     than counters (rock-paper-scissors). M is antisymmetric; its transitive part is r_i - r_j with
     r the row means (Balduzzi et al. 2019, "Open-ended Learning in Symmetric Zero-sum Games",
     arXiv:1901.08106, theorem 1);
   - per pair of civilisations, the value of the game between their armies.

Fight model (first order; pathing, crowding and the AI are ignored, check it against scripted fights
with --check before trusting a number): a side of n units with health h (after resistance: health /
0.9^resistance per damage type, weighted by the enemy's damage mix) and damage per second d against
the enemy fights by Lanchester's square law, strength n^2 h d. When one side shoots and the other must
walk to it, the walker first takes (range gap / walk speed) seconds of arrows. A unit with a ranged
attack only keeps CONTACT_RANGED of its damage once in melee (it steps back to shoot); a unit held by
dogs keeps HELD of it. Arrows on dogs hit SMALL_TARGET as often. The result is ln(strength ratio).

Computation is O(units^2) for the matrix and O(units^2 * dimensions) for dominance: about 60 units.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_assets


REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "mod/simulation/templates"
CIVS = ("lbk", "tryp", "yamn", "card")
DAMAGE = ("Hack", "Pierce", "Crush")
RESOURCES = ("food", "wood", "stone", "metal")
WORK = {  # gathering dimensions: name -> rate paths (the best one counts)
    "grain": ("food.grain",),
    "meat": ("food.meat",),
    "fruit": ("food.fruit",),
    "wood": ("wood.tree",),
    "stone": ("stone.rock",),
    "flint": ("metal.ore",),
}
CONTACT_RANGED = 0.3  # damage a ranged-only unit keeps once the enemy is in melee contact
HELD = 0.4  # damage a unit keeps while dogs hold it (bites fail 40 % of the time)
SMALL_TARGET = 0.7  # share of arrows that hit a dog
BUDGET = 1000.0  # resources per side in the equal-cost fights
POP = 20  # population per side in the equal-population fights


def num(entity, path, default=0.0):
    node = entity.find(path)
    try:
        return float(node.text) if node is not None and node.text and node.text.strip() else default
    except ValueError:
        return default


def classes(entity):
    return set(" ".join(entity.findtext(p) or "" for p in ("Identity/Classes", "Identity/VisibleClasses")).split())


def attack(entity, kind):
    """(damage by type, repeat seconds, max range, status names) of an attack, or None."""
    node = entity.find(f"Attack/{kind}")
    if node is None:
        return None
    damage = {d: num(node, f"Damage/{d}") for d in DAMAGE}
    statuses = [s.tag for s in node.findall("ApplyStatus/*")]
    return damage, num(node, "RepeatTime", 1000) / 1000, num(node, "MaxRange"), statuses


class Unit:
    def __init__(self, files, civ, stem):
        self.civ, self.stem, self.name = civ, stem, f"{civ}/{stem}"
        e = check_assets.template(files, f"units/{civ}/{stem}")
        self.classes = classes(e)
        self.cost = {r: num(e, f"Cost/Resources/{r}") for r in RESOURCES}
        self.price = sum(self.cost.values())
        self.pop = num(e, "Cost/Population", 1) or 1
        self.health = num(e, "Health/Max")
        self.resist = {d: num(e, f"Resistance/Entity/Damage/{d}") for d in DAMAGE}
        self.speed = num(e, "UnitMotion/WalkSpeed")
        self.melee = attack(e, "Melee")
        self.ranged = attack(e, "Ranged")
        self.range = self.ranged[2] if self.ranged else 0.0
        self.holds = any("Held" in a[3] for a in (self.melee, self.ranged) if a)
        self.dog = "Dog" in self.classes
        self.rates = {}
        for work, subtypes in WORK.items():
            self.rates[work] = max(num(e, f"ResourceGatherer/Rates/{s}") for s in subtypes)
        if self.rates and e.find("ResourceGatherer/BaseSpeed") is not None:
            base = num(e, "ResourceGatherer/BaseSpeed", 1)
            self.rates = {k: v * base for k, v in self.rates.items()}
        self.build = num(e, "Builder/Rate") if e.find("Builder") is not None else 0.0
        self.fighter = bool(self.melee or self.ranged) and ("Soldier" in self.classes or self.dog)

    def dps(self, target, kind):
        a = self.melee if kind == "melee" else self.ranged
        if not a:
            return 0.0
        damage, repeat, _, _ = a
        hit = SMALL_TARGET if kind == "ranged" and target.dog else 1.0
        return hit * sum(damage[d] * 0.9 ** target.resist[d] for d in DAMAGE) / repeat

    def ehp(self, attacker):
        """Health against the attacker's damage mix (by its main attack)."""
        a = attacker.ranged or attacker.melee
        if not a:
            return self.health
        damage = a[0]
        total = sum(damage.values()) or 1
        return self.health / sum(damage[d] / total * 0.9 ** self.resist[d] for d in DAMAGE)


def contact_dps(u, v):
    """Damage per second of u on v once they are in contact."""
    best = u.dps(v, "melee")
    if u.ranged and not u.melee:
        best = u.dps(v, "ranged") * (CONTACT_RANGED if (v.melee and not v.ranged) else 1.0)
    elif u.ranged:
        best = max(best, u.dps(v, "ranged") * (1.0 if v.ranged else CONTACT_RANGED))
    if v.holds and u.ranged and not u.dog:
        best *= HELD
    return best


def fight(a, b, na, nb):
    """ln(strength of a / strength of b) for na units of a against nb of b."""
    # Approach: the side with the shorter reach walks to the other under its missiles.
    ra, rb = a.range or 2.0, b.range or 2.0
    if ra != rb:
        shooter, walker, ns, nw = (a, b, na, nb) if ra > rb else (b, a, nb, na)
        seconds = abs(ra - rb) / max(walker.speed, 0.1)
        losses = ns * shooter.dps(walker, "ranged") * seconds / walker.ehp(shooter)
        nw = max(nw - losses, 0.0)
        na, nb = (ns, nw) if shooter is a else (nw, ns)
    sa = na**2 * a.ehp(b) * contact_dps(a, b)
    sb = nb**2 * b.ehp(a) * contact_dps(b, a)
    if sa <= 0 and sb <= 0:
        return 0.0
    return math.log(max(sa, 1e-9) / max(sb, 1e-9))


def matrix(units, by):
    n = len(units)
    m = np.zeros((n, n))
    for i, a in enumerate(units):
        for j, b in enumerate(units):
            if i < j:
                if by == "cost":
                    na, nb = BUDGET / max(a.price, 1), BUDGET / max(b.price, 1)
                else:
                    na, nb = POP / a.pop, POP / b.pop
                m[i, j] = fight(a, b, na, nb)
                m[j, i] = -m[i, j]
    return m


def equilibrium(payoff, rounds=20000):
    """Mixed strategies (rows, columns) of the zero-sum game payoff[i][j] (row's gain), by
    multiplicative weights; returns (row mix, column mix, value)."""
    p = np.tanh(payoff)
    rows, cols = np.ones(p.shape[0]), np.ones(p.shape[1])
    avg_r, avg_c = np.zeros_like(rows), np.zeros_like(cols)
    eta = math.sqrt(8 * math.log(max(p.shape)) / rounds)
    for _ in range(rounds):
        x, y = rows / rows.sum(), cols / cols.sum()
        avg_r += x
        avg_c += y
        rows *= np.exp(eta * (p @ y))
        cols *= np.exp(-eta * (x @ p))
        rows /= rows.max()
        cols /= cols.max()
    x, y = avg_r / rounds, avg_c / rounds
    return x, y, float(x @ p @ y)


def transitive_share(m):
    r = m.mean(axis=1)
    grad = r[:, None] - r[None, :]
    total = (m**2).sum()
    return float((grad**2).sum() / total) if total else 1.0


def dominance(units, dims):
    """Per unit: the units that dominate it, and the dimensions where it leads its role."""
    vectors = np.array([[f(u) for f in dims.values()] for u in units])
    out = {}
    for i, u in enumerate(units):
        better = [
            units[j].name
            for j in range(len(units))
            if j != i and (vectors[j] >= vectors[i]).all() and (vectors[j] > vectors[i]).any()
        ]
        leads = [d for k, d in enumerate(dims) if vectors[i, k] > 0 and vectors[i, k] >= vectors[:, k].max() - 1e-9]
        out[u.name] = (better, leads)
    return out


def load(files, civs):
    units = []
    for civ in civs:
        for path in sorted((TEMPLATES / "units" / civ).glob("*.xml")):
            stem = path.stem
            if stem.endswith(("_a", "_e")) or "_house" in stem or stem.startswith(("hero_", "ship_")):
                continue
            units.append(Unit(files, civ, stem))
    return units


def per100(value, unit):
    return 100 * value / max(unit.price, 1)


def dominance_table(units, dims):
    print("| unit | cost | dominated by | leads on |\n|---|---|---|---|")
    for name, (better, leads) in dominance(units, dims).items():
        u = next(x for x in units if x.name == name)
        beaten = ", ".join(b.split("/")[1] for b in better) or "-"
        print(f"| {u.stem} | {u.price:.0f} | {beaten} | {', '.join(leads) or '-'} |")
    print()


def report(units):
    fighters = [u for u in units if u.fighter]
    workers = [u for u in units if any(u.rates.values()) or u.build]
    print("## Fighters: dominance at equal cost (per 100 resources) and per population\n")
    dims = {
        "health vs hack /100": lambda u: per100(u.health / 0.9 ** u.resist["Hack"], u),
        "health vs pierce /100": lambda u: per100(u.health / 0.9 ** u.resist["Pierce"], u),
        "melee dps /100": lambda u: per100(u.dps(u, "melee") if u.melee else 0, u),
        "ranged dps /100": lambda u: per100(u.dps(u, "ranged") if u.ranged else 0, u),
        "range": lambda u: u.range,
        "speed": lambda u: u.speed,
        "health x dps /pop": lambda u: u.health * max(u.dps(u, "melee"), u.dps(u, "ranged")) / u.pop,
    }
    for civ in CIVS:
        own = [u for u in fighters if u.civ == civ]
        if not own:
            continue
        print(f"### {civ}\n")
        dominance_table(own, dims)
    print("## Workers: dominance of gathering and building per 100 resources\n")
    wdims = {k: (lambda u, k=k: per100(u.rates[k], u)) for k in WORK}
    wdims["build"] = lambda u: per100(u.build, u)
    for civ in CIVS:
        own = [u for u in workers if u.civ == civ]
        if not own:
            continue
        print(f"### {civ}\n")
        dominance_table(own, wdims)

    for by in ("cost", "population"):
        m = matrix(fighters, by)
        x, _, _ = equilibrium(m)
        print(f"## Fights at equal {by}\n")
        print(f"Transitive share of the matrix: {transitive_share(m):.0%} (the rest is counters)\n")
        order = np.argsort(-x)
        print("Unexploitable army over every civilisation's units (share of the mix):\n")
        print("| unit | share | mean outcome |\n|---|---|---|")
        for i in order:
            if x[i] >= 0.01:
                print(f"| {fighters[i].name} | {x[i]:.0%} | {np.tanh(m[i]).mean():+.2f} |")
        unused = [fighters[i].name for i in order if x[i] < 0.01]
        print(f"\nNever in it: {', '.join(unused)}\n")
        civs = [c for c in CIVS if any(u.civ == c for u in fighters)]
        print("Value of the game, row civilisation's army against the column's (+1 always wins):\n")
        print("| | " + " | ".join(civs) + " |\n|---|" + "---|" * len(civs))
        for a in civs:
            cells = []
            for b in civs:
                ia = [i for i, u in enumerate(fighters) if u.civ == a]
                ib = [i for i, u in enumerate(fighters) if u.civ == b]
                cells.append(f"{equilibrium(m[np.ix_(ia, ib)], 5000)[2]:+.2f}")
            print(f"| {a} | " + " | ".join(cells) + " |")
        print()


def check(files, fights_file, logs):
    """Model against scripted fights: the fight list given to run.py --fights and the
    [NEOLITHIC-FIGHT] lines of its runs (several runs of one list: every result is listed)."""
    fights = {f["name"]: f for f in json.loads(Path(fights_file).read_text())}
    cache = {}

    def unit(template):
        civ, stem = template.split("/")[1:]
        if (civ, stem) not in cache:
            cache[civ, stem] = Unit(files, civ, stem)
        return cache[civ, stem]

    results = {}
    for log in logs:
        for line in Path(log).read_text(errors="replace").splitlines():
            if line.startswith("[NEOLITHIC-FIGHT] {"):
                r = json.loads(line.split("[NEOLITHIC-FIGHT] ", 1)[1])
                if r.get("name") in fights:
                    results.setdefault(r["name"], []).append(r["winner"])
    agree = total = 0
    print("| fight | engine winners | model ln(a/b) |\n|---|---|---|")
    for name, winners in results.items():
        f = fights[name]
        if len(f["a"]) != 1 or len(f["b"]) != 1:
            continue
        (ta, na), (tb, nb) = f["a"][0], f["b"][0]
        value = fight(unit(ta), unit(tb), na, nb)
        predicted = "a" if value > 0 else "b"
        agree += sum(w == predicted for w in winners)
        total += sum(w in ("a", "b") for w in winners)
        print(f"| {name} | {' '.join(winners)} | {value:+.2f} |")
    print(f"\nThe model names the engine's winner in {agree} of {total} decided fights.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--civs", default=",".join(CIVS))
    parser.add_argument(
        "--check", nargs="+", metavar=("FIGHTS", "LOG"), help="a run.py --fights list and the stdout logs of its runs"
    )
    args = parser.parse_args()
    files = check_assets.Files()
    if args.check:
        check(files, args.check[0], args.check[1:])
        return 0
    report(load(files, args.civs.split(",")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
