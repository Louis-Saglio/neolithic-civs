# Developer guide

How the mod is laid out, how to run and test it, and how to change it
safely. Back to the [README](../README.md). The design rules behind it are in
[DESIGN.md](DESIGN.md) (sections "AI" and "Code" are binding).

## Principles

- **A mod, not a fork.** Data and JavaScript only; the C++ engine stays as
  released. A mechanic that needs the engine is left out or replaced by the
  closest variant that does not, written in the civilisation's design.
- **Override by path.** A file of `mod/` replaces the 0 A.D. file at the same
  path; a new file adds to it. Overridden 0 A.D. files are copies of 0.28.0
  with each change marked `NEOLITHIC`, so that a diff against the release
  shows every change.
- **The AI is fixed in the AI.** Units, buildings, classes and values follow
  the design; where Petra plays them badly, the mod's copy of Petra changes.
- **Game facts from the source.** Template values, component behaviour and the
  AI are checked in the 0 A.D. 0.28.0 source, not from memory.

## Layout

```
mod/                         the mod, as 0 A.D. loads it (name `neolithic`)
  mod.json                   name, version, dependency on 0ad=0.28.0
  simulation/
    data/civs/               lbk.json; copies of 0 A.D.'s civs with SelectableInGameSetup false
    data/resources/metal.json  Flint: the `metal` resource renamed, with its subtypes
    data/technologies/       lbk_*.json, phase_*_lbk.json, civbonuses/
    data/auras/              structures/, units/, teambonuses/ (lbk_*)
    templates/structures/lbk/, units/lbk/, special/players/lbk.xml, special/rallypoints/lbk.xml
    components/              new simulation components (TerritoryAura)
    ai/petra/                Petra's files that change, and neolithic.js
  maps/random/rmgen-common/player_neolithic.js   starting animals per civilisation
  art/                       actors, meshes, textures, variants (Woikos models and stand-ins)
  gui/common/resources/      Flint subtype icons
  gui/reference/structree/   structure tree fix: each technology of a wall set once
tools/                       development tools (below)
  harness/mod/               test-only mod: reports and ends headless games
docs/                        design, civilisation designs, research dossiers, guides
```

Template names follow 0 A.D.: `structures/<civ>/<role>`,
`units/<civ>/<role>_<rank>`; technologies and auras are prefixed with the
civilisation code (`lbk_`).

## Tools

| Command | What it does |
|---|---|
| `tools/install.sh` | Links `mod/` into the user mod folder as `neolithic`. |
| `tools/play.sh [--quick]` | Starts 0 A.D. with the mod (`--quick`: autostart against Petra). |
| `tools/run.py` | Runs a game headless (or `--visual`) with the harness and reports; `--help` lists the options. |
| `tools/lint.sh` | ESLint with 0 A.D.'s configuration, ruff, shellcheck, and `check_assets.py`. |
| `tools/check_assets.py` | Every cursor, icon and actor that templates, resources, technologies and auras name exists in the mod or in 0 A.D.'s `public` mod; every playable civilisation has its rally point flag; every gathering unit actor has the animations of every resource subtype. |
| `tools/build_cursors.py` | Tints 0 A.D.'s stone cursors into the Flint gather and return cursors. |
| `tools/make_icons.py` | Draws the Flint resource icons, the emblem and its background. |
| `tools/import_woikos_art.py` | Copies the Woikos models (longhouse, granary, palisade, pen, work camp, LBK people) with their props, meshes and textures; gives the people a mining animation for every stone and Flint subtype. |
| `tools/build_meshes.py` | Scales the longhouse and its foundation frame into its stages and buildings; repeats the palisade into the ditch pieces. |
| `tools/hide_vanilla_civs.py` | Writes the copies of 0 A.D.'s civ files with `SelectableInGameSetup: false`. |

`npm install` once provides ESLint and 0 A.D.'s plugins; ruff and shellcheck
come from the system.

### Running games

`tools/run.py` gives each run its own HOME under `$TMPDIR/neolithic-run`, so
the user's 0 A.D. settings are never touched. The harness mod
(`tools/harness/mod`) adds a trigger script through the autostart arguments;
it prints one `[NEOLITHIC] {json}` line per report (per player: phase,
population, soldiers and soldiers in enemy territory, kills, losses, razed
and captured buildings, gathered resources, a count of entities by template)
and ends the game after `--minutes`. The run exits non-zero on any engine
error or warning, or a crash.

```sh
tools/run.py                                          # Petra vs Petra, 30 min, mainland
tools/run.py --map random/alpine_lakes --seed 3
tools/run.py --validate --minutes 1                   # create every template, research every technology
tools/run.py --scenario mechanics --human 1 --minutes 1
tools/run.py --visual --reveal --speed 2 --camera 6   # watch it; the camera tours villages and fights
```

`--validate` creates one entity of every template of the mod and researches
every technology of the mod for player 1 at the start: a schema error, a
missing file or a bad modification shows in one run. `--scenario mechanics`
places a Ritual enclosure, a full Longhouse with two Cows in its byre and
Elders inside and outside the territory, and prints what the engine computes
(trickle, heal rates, regeneration, structure health, barter price).
`--camera N` (visual) moves the camera every N seconds to player 1's
village, the largest fight between players, player 2's village, and prints a
`[CAMERA] {json}` line at each move, for screenshots.

Checks before a change is done: `tools/lint.sh`, `tools/run.py --validate`,
and a few 30-minute games on different maps and seeds, all with 0 errors and
0 warnings, where both AIs reach Phase 3 and attack.

### Pitfalls

- A double hyphen inside an XML comment makes the file invalid
  (`check_assets.py` catches it).
- A template that fails its schema spawns nothing, silently in game; the log
  has the error (`--validate` catches it).
- A resource subtype without its `action-gather-<subtype>` cursor, or a
  resource without `action-return-<code>`, crashes the game when hovered.
- Editing files under `mod/` while a visual game runs from the working copy
  triggers 0 A.D.'s hotload, which can crash the game.
- The simulation must stay deterministic: random numbers from the
  simulation's RNG, time from the simulation timer, never `Math.random` or
  the wall clock.

## New code

### Starting animals (`maps/random/rmgen-common/player_neolithic.js`)

0 A.D.'s random-map player base places chickens beside every civic centre.
The file wraps `placePlayerBaseStartingAnimal`: a civ file with
`"StartingAnimal": { "Template", "Count" }` gets those animals, owned by the
player, instead of the chickens. Files of a map library load in name order,
so it runs after `player.js`. Maps that choose another animal keep it.

### TerritoryAura (`simulation/components/TerritoryAura.js`)

0 A.D.'s auras reach a range or the whole map. TerritoryAura applies the
modifications of ordinary aura files to the owner's matching entities inside
the owner's territory, checked every `Interval` ms, and removes them from
entities that leave. The Ritual enclosure uses it.

### Flint

Flint is the engine resource `metal` with the display name "Flint", so the
GUI, the barter, the AI and every vanilla mine work unchanged. Its subtypes
(`ore` shown as Flint, `chert`, `obsidian`, `radiolarite`, `ruins`) each need
a GUI icon (`gui/common/resources/metal_<subtype>.xml`), a gather cursor, and
`gather_<subtype>` and `approach_<subtype>` variants in every unit actor that
gathers (the engine plays the animation named after the subtype).

### Hidden civilisations

0 A.D.'s civ files are copied with `SelectableInGameSetup: false` rather than
removed: game setup and random civilisation choice skip them, and maps and
replays that use them still load. Rerun `tools/hide_vanilla_civs.py` after a
0 A.D. update.

## The AI

The mod ships a modified Petra under `mod/simulation/ai/petra/`, which replaces
0 A.D.'s files by path, so "Petra" in game setup plays the mod. Only the
changed files are in the mod: `_petrabot.js`, `attackManager.js`,
`headquarters.js`, `queueplanTraining.js`, `worker.js` (0.28.0 copies, each
change marked `NEOLITHIC`), and `neolithic.js`, which holds the
civilisation-specific code:

- **Roles.** Petra asks for buildings by vanilla template name
  (`structures/{civ}/house`); `ROLES` maps them to each civilisation's own.
- **Per-civilisation facts** (`CIVS`): house upgrades with their cost and
  phase, the classes of soldier trainers, the cattle template, the flint camp,
  the ditch pieces and their lengths.
- **Attacks without Barracks.** `soldierTrainerCount` replaces Petra's count
  of Barracks; it counts from the population at which Petra would build its
  first Barracks, so that the civic centre does not trigger rushes earlier
  than for other civilisations.
- **Training.** A batch is spread over the free trainers one unit each
  (`queueplanTraining.js`), since the houses have no batch discount.
- **NeolithicManager**, called each turn after Petra's headquarters: house
  upgrades (after the phase research, keeping a wood reserve), cattle (a pen
  early, cows up to the garrison slots, led into pens and byres; `worker.js`
  hunters skip kept cattle), the dog (hunts near the base, else scouts a
  widening circle), flint camps beside secondary centres, and the Phase 2
  ditch (a straight ditch with a Screened gate toward the nearest enemy
  centre, on free ground from Petra's obstruction map). Its state is
  serialised with Petra's.
- **Strategy.** Secondary centres are planted by flint (`headquarters.js`),
  and Phase 2 starts at 70 % of Petra's usual population (`adjustConfig`).

Petra's own defence garrisons Bowmen in attacked Screened gates, since gates
shoot arrows per garrisoned Archer.

To update Petra to a new 0 A.D. release: copy the new release's versions of
the five files and reapply each `NEOLITHIC` block.

## Adding a civilisation

1. Design it in `docs/civs/<civ>.md` from its dossier in `docs/research/`.
2. Add `mod/simulation/data/civs/<code>.json` (with `StartingAnimal` if it
   should not start with chickens), `special/players/<code>.xml`,
   `special/rallypoints/<code>.xml`, and its templates, technologies and
   auras, each template deriving from the vanilla parent the design names.
3. Art: reuse or add actors under `mod/art/`; icons from 0 A.D. where none
   exist. `tools/check_assets.py` lists what is missing.
4. AI: add the civilisation to `ROLES` and `CIVS` in
   `mod/simulation/ai/petra/neolithic.js`.
5. Run `tools/lint.sh`, `tools/run.py --validate --civ <code>`, then
   30-minute games on several maps (`tools/run.py --civ <code>`).
