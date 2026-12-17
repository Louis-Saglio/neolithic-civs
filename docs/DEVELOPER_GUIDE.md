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
    data/civs/               lbk.json, tryp.json, yamn.json, card.json; copies of 0 A.D.'s civs with SelectableInGameSetup false
    data/resources/metal.json  Flint: the `metal` resource renamed, with its subtypes
    data/resources/food.json   0 A.D.'s food with the subtype `shellfish` (Cardial Cockle beds)
    data/technologies/       <code>_*.json, phase_*_<code>.json, pair_<code>_*.json, civbonuses/
    data/auras/              structures/, units/, teambonuses/ (<code>_*)
    templates/template_core_*.xml  parents shared by the civilisations (livestock, soldiers, champions, healer, dogs)
    templates/mixins/neolithic_*.xml  layers over vanilla parents (soldier, champion)
    templates/mixins/material_*.xml  the material layer of every structure (section Fire and materials)
    templates/template_unit_{infantry,champion,hero}.xml  0 A.D.'s, with the soldiers' torch (section Fire and materials)
    templates/structures/<code>/, units/<code>/, special/players/<code>.xml, special/rallypoints/<code>.xml
    components/              new simulation components (TerritoryAura, HerdLimit, UnitAI_KeptAnimals, Auras_Range, UpgradeSteps, PhaseLimit, StartingShip, ShoreBeds, FireFighting, WildGame) and changes to 0 A.D.'s (`<Component>_<change>.js`)
    ai/petra/                Petra's files that change, and neolithic.js
  maps/random/rmgen-common/player_neolithic.js   starting animals per civilisation
  maps/scenarios/sandbox_<code>.xml, .pmp      the sandbox maps (tools/make_demo_maps.py)
  art/                       actors, meshes, textures, variants (Woikos models and stand-ins)
  gui/common/resources/      Flint and shellfish subtype icons
  gui/reference/structree/   structure tree fix: each technology of a wall set once
  gui/reference/tips/        loading-screen and "Tips and Tricks" tips: tipfiles.json and texts/ (the mod's own tips)
    (art/textures/ui/tips/   their images)
  gui/text/quotes.txt        the loading screen's quotes: archaeologists' sentences from the dossiers' sources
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
| `tools/matrix.py` | Plays every ordered pair of civilisations headless in parallel on several maps and seeds, and scores each game (section Running games). |
| `tools/unit_space.py [--civs ...]` | Weighs the playable civilisations' units from their merged templates, without a game (section Weighing units). |
| `tools/lint.sh` | ESLint with 0 A.D.'s configuration, ruff, shellcheck, and `check_assets.py`. |
| `tools/check_assets.py` | Every cursor, icon and actor that templates, resources, technologies and auras name exists in the mod or in 0 A.D.'s `public` mod; every prop point an actor attaches to on one of the mod's static meshes exists in the mesh (garrison flags, smoke and embers of ruins), and likewise on the mod's own binary models with the variant files the actor names (the mantles); every piece of a wall set, its fort included, has a `WallPiece`; every playable civilisation has its rally point flag and the music tracks its `Music` list names; every file that the mod's actors and variants name exists; every unit actor of Linear Pottery, Cucuteni–Trypillia, Yamnaya and Cardial (`ANIMATED_CIVS`) has an animation for each action its template allows (gather and approach per resource subtype, carry, attack per type, build, heal, promotion, treasure, walk, run, death); every building of these civilisations has at most ten research buttons, the number 0 A.D.'s research panel draws (a technology that supersedes another of the list shares its button; the panel drops the rest silently); no technology or aura joins classes with `+` in an `affects` (0 A.D. splits it on spaces only, so such a modification changes nothing); every loading-screen tip names only the mod's own text and image (512 x 512). |
| `tools/build_cursors.py [--sheet out.png]` | Draws the gather and return cursors of Stone and Flint in 0 A.D.'s style (its arrow, the mod's resource icon as the picture), replacing 0 A.D.'s by path, and copies 0 A.D.'s fish cursor for shellfish; `--sheet` lays them beside 0 A.D.'s cursors. Rerun after the resource icons change. |
| `tools/make_icons.py` | Writes the GUI definitions of the Flint subtypes' icons, draws the civilisations' emblems and their backgrounds. |
| `tools/import_woikos_art.py` | Copies the Woikos models (pen and work camp of other civilisations, LBK people) with their props, meshes and textures; gives the people a mining animation for every stone and Flint subtype. |
| `tools/make_demo_maps.py [civ...]` | Writes the sandbox maps (`mod/maps/scenarios/sandbox_<code>.xml` and `.pmp`, keyword `demo`): one of every building and every unit of a civilisation (house versions and wall sets aside) for player 1, with 100 000 of each resource and no victory condition, on a flat map with a lake to the north, a forest, mines, game and fish in the civilisation's landscape. `--preview CIV SHOT` makes the map's preview (`art/textures/ui/session/icons/mappreview/sandbox_<code>.png`) from a 1600 x 900 screenshot of the game. Rerun after a building or unit is added or removed. |
| `tools/build_music.py [civ...]` | Generates the civilisations' music from `tools/music_tracks.json` and levels it to 0 A.D.'s (section Music). |
| `tools/hide_vanilla_civs.py` | Writes the copies of 0 A.D.'s civ files with `SelectableInGameSetup: false`. |
| `tools/build_skins.py [name...]` | Re-dyes 0 A.D.'s citizen textures into the clothes of the playable civilisations (linen, flax, hide, fur, paint), their mantles and the ochre faces. |
| `tools/build_actors.py` | Writes the actors and variants of the people of the playable civilisations: one actor per unit and rank, its looks drawn at random for each person, an animation and a tool for every action; the heads; the dugout and its crew. |
| `tools/build_fauna.py` | Scales and recolours 0 A.D.'s animals into the herd dog and the small livestock of the first farmers. |
| `tools/build_animations.py` | Makes new animations by editing the keyframes of 0 A.D.'s (reaping with the sickle). |
| `tools/pyrogenesis_files.py` | Reads and writes the engine's `.pmd` meshes and `.psa` animations (used by the tools above). |
| `tools/build_art.py [model...]` | Runs the Blender model scripts of `tools/blender/` headless into `mod/art` (section Art). |
| `tools/make_tip_images.py [name...]` | Makes the loading-screen tip images: one in-game screenshot per tip, from scenes of the mod's own entities (section Loading-screen tips). |
| `tools/art-preview/preview.py` | Shows actors, rows of units or units at work (`--scene`) in a game window and screenshots them (section Art). |
| `tools/make_portraits.py [name...]` | Renders the portraits (Linear Pottery technologies, units and structures; Trypillia and Yamnaya technologies, people and vehicles; Trypillia structures) with Blender (section Art, Portraits). |
| `tools/render_lineup.py OUT.png --variety CIV` | Renders rows of units as the game's camera sees them with Blender, each person's looks drawn at random as the engine does (section Art, Previewing). |
| `tools/make_trypillia_art.py` | Writes the Cucuteni–Trypillia axe props, rally flag, emblem and minimap frame. |
| `tools/make_yamnaya_art.py` | Writes the Yamnaya Mounted herder (0 A.D.'s horse, a rider in hide). |
| `tools/blender/card_dugouts.py` | The Cardial canoes after La Marmotta's Canoes 1, 2 and 3 (Long dugout, Fishing canoe, Trade canoe): the trunk of `dugout.py` (`Hull`, `build_hull`) at their proportions, ribs left in the trunk, sharing its texture; the actors and crews come from `tools/build_actors.py`. |
| `tools/build_paddling.py` | Mirrors 0 A.D.'s Han fisherman's kneeling paddling (rest and stroke) into right-side animations, so that a dugout's two paddlers paddle on alternate sides (the bow one on the left with vanilla's animations, the stern one on the right); the paddle is `paddle_row` (`lbk_tools.py`), held like vanilla's. When the boat fishes, the bow paddler casts vanilla's fisherman's net (gear is not reported: a hypothesis). |
| `tools/build_bow.py` | Skins the self-bow of `lbk_tools.bow_parts` to 0 A.D.'s four-bone bow skeleton and moves 0 A.D.'s bow shot to it (`.pmd`/`.psa`), so that the string is drawn and the limbs bend as the archer shoots, as vanilla bows do; the actor comes from `tools/build_actors.py`. Rerun after the bow's model changes. |
| `tools/build_vehicles.py` | Models the Yamnaya wagons (skinned meshes and animations written as `.pmd`/`.psa`) and the Cucuteni–Trypillia ox sledge, their texture and actors (section Art, Vehicles). |

`npm install` once provides ESLint and 0 A.D.'s plugins; ruff and shellcheck
come from the system.

### Running games

`tools/run.py` gives each run its own HOME under `$TMPDIR/neolithic-run`, so
the user's 0 A.D. settings are never touched. The harness mod
(`tools/harness/mod`) adds a trigger script through the autostart arguments;
it prints one `[NEOLITHIC] {json}` line per report (per player: phase,
population, soldiers and soldiers in enemy territory, kills, losses (also
by class, `unitsLostBy`, and the price of the units lost and killed), razed
and captured buildings, gathered resources, a count of entities by template,
and under `usage` what the units other than citizen soldiers and animals do:
their order states, the resource they last carried, the units inside a
holder that moves; under `gathering` the units of every kind gathering, by
the resource subtype they last carried; under `dropsites` the resource supplies within 40 m of
each dropsite other than a centre, under `drops` the dropsite nearest to
each unit gathering that takes what it carries, and under `farmland` the
built fields, their ground and how far they lie from the nearest own centre;
for the whole map, under `game`, the wild game alive by template, the meat
it carries and the births and herd moves of `WildGameManager`) and ends the
game after `--minutes`. The run exits non-zero on any engine
error or warning, or a crash. An engine error dialog (a failed assertion)
hangs a headless game: the run kills it a few seconds after the error and
lists the assertion first among the errors; `--timeout` kills a game that
prints nothing for that many seconds (the engine prints every turn, so a slow
game on a loaded machine is not killed), and such a game is not scored.

Headless runs share game slots across the whole machine, whatever batch,
worktree or shell starts them: a run waits for a free slot (a `flock`ed file
in `$XDG_RUNTIME_DIR/neolithic-slots`, released by the kernel when the run
ends, even by a crash), then, while free memory is under 2 GB and other games
run, waits again. A game takes about one core, so more games than cores only
make each slower and push memory into swap; the default is the number of cores
minus two. `NEOLITHIC_SLOTS` and `NEOLITHIC_MIN_FREE_MB` change the two limits
(fewer slots while playing on the same machine, for instance). Visual runs
take no slot.

```sh
tools/run.py                                          # Petra vs Petra, 30 min, mainland
tools/run.py --map random/alpine_lakes --seed 3
tools/run.py --civ tryp,lbk                           # one civilisation per player, in turn
tools/run.py --validate --minutes 1                   # create every template, research every technology
tools/run.py --scenario mechanics --human 1 --minutes 1
tools/run.py --scenario hunting --human 1 --minutes 3
tools/run.py --scenario fire --ai none --size 512 --minutes 10
tools/run.py --visual --reveal --speed 2 --camera 6   # watch it; the camera tours villages and fights
tools/run.py --ai none --fights fights.json --minutes 4   # scripted fights
tools/run.py --comeback 15:1                          # player 1 loses its army at minute 15
```

`--fights FILE` (with `--ai none`, so that nobody else gives orders) reads a
JSON list of fights, each `{"name", "a": [[template, count], ...], "b": ...,
"distance", "seconds", "mode"}`: side a for player 1 and side b for player 2
are placed facing each other on a grid round the map centre and attack
(`"mode": "raid"`: only side a attacks; side b stands idle, as workers caught
in the open). A `[NEOLITHIC-FIGHT] {json}` line per fight gives the
survivors and health left on each side, the time, the cost of each side and
side b's losses per minute; a promoted unit is followed to its new entity
(`tools/harness/mod/maps/scripts/neolithic_harness_units.js`). `--comeback
MINUTE:PLAYER[:TEMPLATE...]` kills the player's (0: every player's)
soldiers, champions and dogs and half its workers at that minute, sets its
stores to 300 food and 300 wood and disables the listed templates for
player 1, for comparing rebuilds; a
`[NEOLITHIC-COMEBACK] {json}` line marks it.

### Weighing units

`tools/unit_space.py` turns each unit of the playable civilisations (heroes,
ships and ranks other than basic left out) into numbers read from its merged
template, and prints Markdown tables:

- **Dominance within a role**: fighters on health against hack and pierce
  and damage per second, per 100 resources, range, speed, and health times
  damage per population; workers on each gathering rate and the build rate
  per 100 resources. A unit is listed with the units of its civilisation that
  are at least as good on every dimension (dominated) and the dimensions where
  it leads (its niche).
- **Fights**: a matrix of every fighter against every other at equal cost
  (1000 resources a side) and at equal population (20), from Lanchester's
  square law on health after resistance and damage per second, with the
  shorter reach taking missiles while it walks the range gap, a ranged-only
  unit keeping 30 % of its damage in contact, dogs' holds and smaller targets.
  From it: the share of the matrix that is one scale of strength rather than
  counters (its transitive part, r_i − r_j with r the row means), the army
  mix no opponent can exploit (the zero-sum game's equilibrium, by
  multiplicative weights), and the value of that game between each pair of
  civilisations' armies.

The fight model is first order: no pathing, crowding or AI. `--check
FIGHTS LOG...` compares it with scripted fights: a `--fights` list and the
stdout of its runs; it agreed with the engine's winner in 78 of 108 decided
fights of the wave-1 counter and champion lists, which include fights
the engine itself splits between seats. Every computation is in O(units²)
(about 60 units) and takes a few seconds.

`--validate` creates one entity of every template of the mod and researches
every technology of the mod for player 1 at the start: a schema error, a
missing file or a bad modification shows in one run. `--scenario mechanics`
places a Ritual enclosure, a full Longhouse, Elders inside and outside the
territory, a herd of Cows and Pigs, some slaughtered and butchered, one Pig
and a wild deer slaughtered far from any butcher, two Trypillia ditch pieces
attacked from either side, and two centres built beside a wood, and prints
what the engine computes (a Cow's growth and milk, carcasses, carcasses
rotting 80 s after the deaths, whether
butchers walk on to live Cows or to the next Pig, the herd limit, heal rates,
regeneration, structure health, barter price, the damage each ditch piece
took, what the builders of the centres do once they are finished).
`--scenario fire` (with `--ai none`, on a giant map so that no player's
territory reaches the buildings) places Gaia buildings of each material on
cleared ground at the map centre, some with Women inside, and orders
soldiers of player 1 to attack them as a player does; it prints one
`[NEOLITHIC-FIRE]` line per case with the attack the soldiers chose and the
seconds the building lasted (the table of `docs/civs/cores.md`, "Materials
and fire"). Each report line also gives
each player's herd: head, limit, food on the hoof, milk per second and milk
given so far.
`--scenario hunting` sets lanes of hunters of player 1 against a wild animal
each (a Bowman, a Spearman, a Pack dog, a dog and a Bowman against a deer; a
Pack dog, a Bowman, one and two Spearmen against a boar) and prints, after 150 s, when
each animal and each hunter died and how far each animal ran.
`--camera N` (visual) moves the camera every N seconds to player 1's
village, the largest fight between players, player 2's village, and prints a
`[CAMERA] {json}` line at each move, for screenshots.

`tools/matrix.py` plays every ordered pair of the given civilisations
(mirrors included) on every map and seed, from a copy of `mod/` and `tools/`
taken at the start, with one `tools/run.py` per game in parallel (`--jobs`,
default all cores but two). Each game is scored from the last report line:
a player's strength is its population, plus half its kills, plus 10 per
enemy building razed or captured, plus 25 per phase above the first; a
defeated player loses, otherwise player 1 wins when
(strength 1 − strength 2) / (strength 1 + strength 2) is above 0.15 and
player 2 when it is below −0.15. It prints a table per ordered pair and a
table of points per civilisation (win 1, draw 0.5, both seats), and exits
non-zero when a game had an error, a warning or no report.

```sh
tools/matrix.py --civs lbk,tryp,yamn --maps mainland,alpine_lakes,lorraine_plain --seeds 1,2
tools/matrix.py --pairs yamn+lbk,lbk+yamn --seeds 1,2,3,4 --out OUT
tools/matrix.py --summary OUT                         # the tables of a finished batch
```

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
- An entity with a `UnitMotion` placed outside the map, even for the one turn
  before it is destroyed, fails an assertion in the engine's unit motion
  (`CCmpUnitMotion_System.cpp`, `Move`) that freezes the game. Code that
  places entities with `JumpTo` keeps them inside the map (the
  `--validate` grid is centred on the map and sized to fit it); walking
  units cannot leave it, as the pathfinder keeps them inside.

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

### Aura ranges (`simulation/components/Auras_Range.js`)

0 A.D. 0.28 reads the radius of a range aura from its aura file only, so no
technology can widen it. `Auras_Range.js` (loaded after `Auras.js`, in name
order) passes the radius through the value modifications of the path
`Auras/<aura name>/Range`, for instance
`{"value": "Auras/structures/tryp_remembered_house/Range", "multiply": 1.5}`,
and rebuilds the auras of an entity whose aura range changes, so that range
queries and range overlays follow. Cucuteni–Trypillia's *Ritual Vessels*
and Keeper of the House Fire use it.

### Field workers (`simulation/components/UnitAI_Fields.js`)

A worker who comes to a field (class `Field`) walks to a point drawn at
random inside it (2 m from its edges), and every 8 to 16 s of work walks up to
7 m to another point inside it, instead of standing at the edge nearest the
dropsite with all the others. 0 A.D.'s gathering timer keeps running during
these walks (a point inside the field is in gathering range), so nothing is
lost: grain gathered in 12-minute mirror games (4 seeds per civilisation)
moved by -5 % to +2 %, within the noise. The file changes the `APPROACHING`
and `GATHERING` states of 0 A.D.'s UnitAI and builds its state machine again;
the walk shows the walking animation (0 A.D. plays it only over `idle`).

### Ditch side (`simulation/components/DitchFront.js`)

The ditch pieces of Linear Pottery, Cucuteni–Trypillia and the Yamnaya have
their ditch at the front of the entity (local +Z, the direction
(sin a, cos a) for a rotation a; the bank or palisade behind). `DitchFront`
(`Multiplier` 0.5 on the pieces) multiplies every attack on the piece whose
attacker stands in front of the line through it: attackers on the ditch side
do half damage. The file wraps 0 A.D.'s `AttackHelper.HandleAttackEffects`
(`helpers/Attack.js`), through which every attack passes with its attacker.
The wall tool turns pieces by the direction of the drag, so the player
chooses the side; Petra lays its ditch with the front toward the enemy
(`buildDitch`). The mechanics scenario hits two Trypillia pieces, one from
each side, and reports the health each lost (`ditchDamageFrontBack`).

### Fire and materials (`templates/mixins/material_*.xml`, `components/Attack_Fire.js`, `UnitAI_Fire.js`, `FireFighting.js`, `Resistance_Fire.js`, `StatusEffectsReceiver_Flames.js`)

The rules and numbers are in `docs/civs/cores.md`, "Materials and fire".

- **Materials.** Every structure of the playable civilisations takes a
  material as the first layer of its parent (`parent="material_thatch|template_structure_civic_house"`;
  0 A.D. looks for a layer in `templates/mixins/`): its resistances, its
  visible class (`Timber`, `Thatch`, `Clay`, `Earth`, `Stone`), a
  `FireFighting` component on the three that burn, and on earth and stone
  a block of the status Burning. A child template (Two-storey House, Deep
  box well) inherits its parent's.
- **The torch.** The mod's copies of 0 A.D.'s `template_unit_infantry.xml`,
  `template_unit_champion.xml` and `template_unit_hero.xml` add an attack
  `Fire` (Fire damage and the status Burning of 0 A.D.'s
  `status_effects/burning.json`, restricted to `Structure` and not
  `Field`), so every soldier has it without a change to the units' own
  templates. 0 A.D.'s Attack component knows a fixed list of attack types
  (private to `Attack.js`); `Attack_Fire.js` replaces `GetAttackTypes` with
  the list plus `Fire`. The attack plays the animation `attack_fire`
  (`tools/build_actors.py`: the builder's crouch with a flame in the hand).
- **Which attack against a structure.** 0 A.D. picks an attack by type
  order and preferred classes. `Attack_Fire.js` wraps
  `GetBestAttackAgainst`: against a structure, when capture is not chosen,
  the attack with the most damage a second after the structure's
  resistance (its status damage included) wins, which follows the material
  and the people inside.
- **Undisturbed.** `Attack_Fire.js` wraps `AttackHelper.HandleAttackEffects`
  to note when a unit loses health (`lastHurt` on its Attack component,
  serialised with it) and skips a Fire attack in the 3 s after.
  `UnitAI_Fire.js` changes the `Attacked` handler of
  `INDIVIDUAL.COMBAT.ATTACKING`: a unit setting fire responds to a unit that
  hurts it (by its stance), as 0 A.D. does for a unit capturing, even when
  its order was forced.
- **Fighting the fire.** `FireFighting` (`PerOccupant`, modifiable as
  `FireFighting/PerOccupant`) counts the garrisoned units of class `Human`;
  `Resistance_Fire.js` wraps `Resistance.GetResistanceOfForm` to add their
  share to the Fire resistance, so the damage and the building's tooltip
  both follow the garrison. A JavaScript rule rather than 0 A.D.'s
  stackable garrison auras (`ram_garrison`): an aura would have to be on
  every unit template, which units replace or disable (`<Auras disable=""/>`).
- **Flames.** `StatusEffectsReceiver_Flames.js` shows a few
  `particle/flame_large.xml` along the roof of a structure (at 70 % of its
  footprint height) while it has the status
  Burning: local entities (`Engine.AddLocalEntity`), outside the
  simulation's state, kept in a map of the file (after a saved game is
  loaded, a building burning shows its flames again at the next spark).

### Carcasses (`templates/template_unit_fauna_hunt.xml`, `template_unit_fauna_herd.xml`, `components/ResourceSupply_Delay.js`)

Every animal's carcass, wild or kept, stays whole for a minute after the
death, then rots 5 food a second while nobody butchers it, until it is gone
(0 A.D. destroys a supply that reaches 0), so that carcasses do not lie
about. The mod's copies of 0 A.D.'s two fauna templates that hold the meat
supply add a `Change` named `Rotting`: `State` `dead notGathered`, `Value`
-5, `Interval` 1000, `Delay` 60000. `ResourceSupply_Delay.js` adds the
optional `Delay` to 0 A.D.'s ResourceSupply: no tick of that Change before
`Delay` milliseconds have passed since the supply was created, which for a
carcass (a new entity) is the death.

### Holding bites and two weapons (`simulation/components/Attack_Neolithic.js`, `UnitAI_Contact.js`, `data/status_effects/held.json`)

A dog's bite applies the status `Held` (the attack's `ApplyStatus`): its
modifier multiplies `UnitMotion/WalkSpeed` by 0.001 for 1.2 s (the engine
rejects a walk speed of 0), and `Attack.GetAttackTypes` leaves the ranged
attack out while it lasts, so that a held unit can neither walk nor shoot
and can still strike in melee. Every unit resists it with a `BlockChance`
of 0.4 (`Resistance/Entity/ApplyStatus/Held` in the mod's
`template_unit.xml`). A unit with a melee and a ranged attack (the
champion archers) strikes in melee a target within its melee range plus
2 m and shoots at the others (`Attack.GetContactAttackType`, used by
`GetBestAttackAgainst`); `UnitAI_Contact.js` switches the weapon of an
attack order under way at each range check, since 0 A.D. keeps the attack
type chosen when the order is given.

### Builders' lists (`simulation/components/Builder_Neolithic.js`)

A foundation is built only by units whose Builder list holds its template,
or a wall set whose pieces include it (the set's fort aside). In 0 A.D.
every builder helps on every foundation of its side; in the mod the
axe-men's lists hold only their defences ([cores.md](civs/cores.md#soldiers)).
Repairing a finished building stays open to every builder.

### Fields

A field's ground is its static obstruction (`Obstruction/Static`), not its
footprint: fields may overlap by the difference (0 A.D.'s 28 m field has a
22 m obstruction), so the ground a worker needs is the obstruction's area
divided by `ResourceSupply/MaxGatherers`. The fields hold one worker (two on
the Trypillia Ploughed field), each on several hundred square metres, so a
village of farmers spreads far from its centre; the numbers are in each
civilisation's design. 0 A.D.'s `DiminishingReturns` d gives each of n
gatherers (1 − dⁿ) / (1 − d) / n of his rate (`ResourceSupply.js`,
`GetDiminishingReturns`, from two gatherers on): below 1 it is a loss per
extra gatherer, above 1 a gain, so the Ploughed field's 1.3 gives two workers
+15 % each and one alone nothing more.

### Wild game (`simulation/components/WildGame.js`, `template_unit_fauna_hunt*.xml`, `gaia/fauna_*.xml`)

0 A.D.'s wild animals neither breed nor move far: hunting ran out early. The
mod's copy of `template_unit_fauna_hunt.xml` gives every huntable animal a
`WildGame` component (Cap, Range, BirthRate, optional Migration/Distance) and
the copies of some `gaia/fauna_*` templates and of the elephant templates
change it per species (the infant elephant has none). `WildGameManager`, a
system component, settles the map once a minute: births where a herd's range
holds fewer than its limit, up to one and a half times each species' head at
the start over the whole map; stragglers walking back to their herd; and
every three minutes the migrating herds walking on together. Its file
comment gives the rules. Only live animals of Gaia carry the component:
carcasses and every player's animals are other templates.

The skittish animals (deer, horses, gazelles, rabbits) run three and a half
times their walk and flee 40 m beyond their attacker
(`template_unit_fauna_hunt_skittish.xml`): a deer runs as fast as a Bowman,
so that a man hunting it chases after every blow, and a dog, faster,
catches it. Their vision stays 0, as in 0 A.D.: with a sight of 20 m
(fleeing whoever comes near), a Bowman alone killed no deer in 150 s of the
hunting scenario. The boar is big game that fights back
(`gaia/fauna_boar.xml`).

### Upgrade steps (`simulation/components/UpgradeSteps.js`)

0 A.D.'s `Upgrade` component swaps the entity for its upgraded template when
the time is up; while it runs it can only switch the actor to one variant
(its `Variant` element). `UpgradeSteps` shows the progress instead: on each
`UpgradeProgressUpdate` (posted by `Upgrade` every 250 ms while it runs, and
once on a cancel) it selects the variant `upgrade_<n>` of the actor, n from 1
to `Steps` as the progress grows, and `upgrade_none` when no upgrade runs. It
sets them under the key `upgrade` of the visual actor's selections
(`SetVariant`), so the animation and the garrison flag keep their own. The
Longhouse stages 1 and 2 use it with three steps (section Art, Buildings).

### Phase limits (`simulation/components/PhaseLimit.js`)

0 A.D.'s entity limits change only with owned entities of a class
(`LimitChangers`), never with a technology. `PhaseLimit`, a component of the
player entity, sets the `EntityLimits` limit of `Category` every `Interval`
ms from the phase reached: `Limits` lists the limit in the village, town and
city phases. As with `HerdLimit`, the category is listed in the player's
`EntityLimits/Limits` and has no `LimitChangers`. The Cardial Pioneer camp
uses it (1, 2 and 3 camps).

### Starting boat (`simulation/components/StartingShip.js`)

A component of the player entity that puts one boat (`Template`) afloat near
the player's first civic centre 300 ms into the game: the first spot on rings
from `MinDistance` to `MaxDistance` m (every 4 m, 24 angles) where the water is
`MinDepth` deep there and 4 m around it. No water or no civic centre (a nomad
start): no boat. It works on every map, random or scenario, since it runs in
the simulation once the map's entities exist; a random-map hook would run
before some maps dig their water. The Cardial start with a Fishing canoe.

### Shore beds (`simulation/components/ShoreBeds.js`, `food.shellfish`)

A component of the player entity that puts up to `Count` Gaia entities
(`Template`) in the shallows near the first civic centre 400 ms into the
game: on rings from `MinDistance` to `MaxDistance` m (every 3 m, 48 angles),
where the water is `MinDepth` to `MaxDepth` deep (people walk in up to 2 m),
`Spacing` m apart, each where its obstruction fits (`CheckFoundation`). The
Cardial get four Cockle beds (`gaia/shellfish/cockle_bed`), the fruit bush's
supply with the mod's food subtype `shellfish`
(`simulation/data/resources/food.json`); only units with a
`food.shellfish` rate gather it, so the other civilisations' workers leave
it alone. The subtype has its GUI icon (`gui/common/resources/`), its cursor
(0 A.D.'s fish cursor, `tools/build_cursors.py`) and the `gather_shellfish`
and `approach_shellfish` variants of the people who gather it
(`shellfish=True` in `tools/build_actors.py`).

### Livestock (`templates/template_core_cow.xml`, `template_core_pig.xml`, `components/HerdLimit.js`, `components/UnitAI_KeptAnimals.js`)

Shared by every civilisation that keeps animals: each one has a **kept
animal** and a **slaughter animal**, derived from the core parents and
changed only where its design says so.

- **Kept animal** (`template_core_cow`): born carrying 150 food, it grows to
  300 while alive (`ResourceSupply/Initial` and a `Change` with `State`
  `alive`, 2 food every 8 s), and gives 2 food every 5 s to its owner wherever
  it stands (`ResourceTrickle` on the unit; no building, no garrison). Its
  carcass keeps the amount reached, and neither grows nor gives (the corpse
  has no Health and no ResourceTrickle); it rots as every carcass
  (section Carcasses). Classes `Cattle` and `Kept`;
  training category `Cattle`. A bonus to growth changes
  `ResourceSupply/Change/Growth/Value` (+1 is +50 %), never the `Interval`:
  a running timer keeps its interval. A bonus to milk changes
  `ResourceTrickle/Rates/food`.
- **Slaughter animal** (`template_core_pig`, and the Yamnaya Sheep): its
  carcass rots as every carcass. 60 food, 30 s, 150 meat at
  once, no growth, no milk.
- **HerdLimit** (component of the player entity): every `Interval` ms, sets
  the `EntityLimits` limit of `Category` to the population divided by
  `PopulationPerHead`, rounded down, at least `Min`. The category must be
  listed in the player's `EntityLimits/Limits` (with any value: it is
  overwritten) and have no `LimitChangers`. A lower limit refuses new
  animals and kills none. A technology changes
  `HerdLimit/PopulationPerHead` with a modification without `affects`.
  The training button shows the count and the limit. A second kept animal
  can have a limit of its own instead: another training category with an
  ordinary `EntityLimits` limit and `LimitChangers` (the Yamnaya Horse: 6,
  +6 per Wagon camp).
- **UnitAI_KeptAnimals**: a gatherer who finishes a carcass looks for the
  next one of the same template within 64 m (`UnitAI.FindNearbyResource`),
  which would be the next live Cow. Live entities of class `Kept` are never
  picked that way: they are slaughtered on an explicit order only.
  Carcasses and slaughter animals keep vanilla's behaviour.

A civilisation adds to its player template:

```xml
<EntityLimits><Limits><Cattle>2</Cattle></Limits></EntityLimits>
<HerdLimit>
  <Category>Cattle</Category>
  <PopulationPerHead>5</PopulationPerHead>
  <Min>2</Min>
  <Interval>2000</Interval>
</HerdLimit>
```

### Flint

Flint is the engine resource `metal` with the display name "Flint", so the
GUI, the barter, the AI and every vanilla mine work unchanged. The vanilla
metal mines that maps place (`gaia/ore/*`) keep their templates; their
actors are replaced by path with flint mines (`art/actors/geology/`, section
Art, Flint mines), `template_gaia_ore.xml` is a copy named "Flint Mine", and
their portrait `gaia/geology_metal.png` is the mod's. Its subtypes
(`ore` shown as Flint, and `ruins`) each need
a GUI icon (`gui/common/resources/metal_<subtype>.xml`), a gather cursor
(`tools/build_cursors.py`: the Flint icon in the colour of the stone), and
`gather_<subtype>` and `approach_<subtype>` variants in every unit actor that
gathers (the engine plays the animation named after the subtype).

### Hidden civilisations

0 A.D.'s civ files are copied with `SelectableInGameSetup: false` rather than
removed: game setup and random civilisation choice skip them, and maps and
replays that use them still load. Rerun `tools/hide_vanilla_civs.py` after a
0 A.D. update.

### Loading-screen tips (`gui/reference/tips/`, `art/textures/ui/tips/`)

0 A.D. shows a tip on the loading screen and on the main menu's "Tips and
Tricks" page. Both use `TipDisplay` (`gui/reference/tips/sections/`), which
reads `gui/reference/tips/tipfiles.json`: categories with their weight on the
loading screen (`loadingScreenOccurrence_SP`, `_MP`), each listing tips as a
text file under `gui/reference/tips/texts/` and one or more images under
`art/textures/ui/tips/`. The loading screen picks a category by weight, then a
tip of it at random.

The mod replaces `tipfiles.json` alone, by path: the loader stays 0 A.D.'s,
so no JavaScript copy has to follow its releases, and the list names only the
mod's own texts and images. 0 A.D.'s 78 tip texts and their images stay in
`public.zip` (a mod cannot remove a file) and nothing reaches them. Overriding
every vanilla text instead would leave those files in place all the same. Two
sets of vanilla tips are left out on purpose: the interface tips (control
groups, formations, barter...) because the mod shows only its own tips, and the
multiplayer category (lobby etiquette), because the mod is not meant for the
lobby. Both come back by listing the vanilla files in `tipfiles.json`.

The categories are "The mod" (what every civilisation shares) and one per
civilisation, so that a civilisation's mechanics are not shown more often than
the common ones. Text files are `neolithic_<name>.txt` and images
`neolithic_<name>.png`: the prefix keeps them apart from 0 A.D.'s. A text file
is a title in capitals, then one line per bullet (two or three short lines, in
the tone of 0 A.D.'s). Every number in a tip is checked against the templates,
technologies and the civilisation's design.

An image is 512 x 512 pixels, as 0 A.D.'s: the picture is the top 512 x 384
(the frame is 4:3), the rest is transparent. They are screenshots of the game,
made by `tools/make_tip_images.py`: its `SCENES` give, for each tip of the same
name, the entities laid round a station of one map (people, buildings, animals,
orders to gather, heal or fight, and orders given in a shot without a picture
before it: an animal killed, then left) and the camera. It starts the art preview once
per category, under the screen lock (`flock <lock> tools/make_tip_images.py`),
and writes the PNGs. Scenes show the models of the day: run it again after a
building or unit gets new art, and look at every image before committing.

To add a tip: write its text file, list it in `tipfiles.json` under a category,
add a scene of the same name to `make_tip_images.py` and run it for that name.
`tools/check_assets.py` fails on a tip that names a text or an image that is
not the mod's, an image of another size or with a transparent picture, a title
not in capitals, and a text that no tip lists. To see a tip in game, start any
game (the loading screen) or run `tools/art-preview/preview.py ... --page
page_tips.xml`.

Over the progress bar, the loading screen shows one quote drawn from
`gui/text/quotes.txt` (`gui/loading/QuoteDisplay.js`, one quote per line).
0 A.D.'s file holds quotes of ancient authors (Aeschylus, Caesar...); the mod
replaces it by path with sentences of the archaeologists whose work the
research dossiers cite, each from a source the dossier read and with its
author and title: `“quote” \n— attribution`, `\[` for a bracket (the GUI's
text tags). `tools/check_assets.py` fails when the file is missing or a line
lacks its attribution.

## Art

Models are Blender Python scripts, exported as COLLADA meshes and PNG
textures into `mod/art`, where hand-written or generated actor XML picks them
up. Nothing is modelled by hand: a model is a script, a rebuild is one command.
The pipeline comes from Woikos (same author, MIT).

```
tools/blender/<model>.py  ──blender -b──▶  mod/art/meshes/.../<model>.dae, textures/skins/.../<model>.png
tools/blender/neolithic_art/               shared kit: mesh builder, painters, atlas, COLLADA writer
tools/build_art.py [model...]             rebuilds every script that ends with main(MODEL) or main(STRUCTURE)
tools/blender/render_preview.py            renders one mesh with Cycles beside 3.8 m figures, without the game
tools/art-preview/preview.py              shows it in 0 A.D. and takes screenshots
```

Blender (4.1 or later) runs with a minimal `PATH`: with a Python virtualenv
first on `PATH`, it loads that interpreter's standard library and fails with
`No module named 'math'`. Builds are seeded, so a rebuild without a change
leaves `git status` clean.

### What is borrowed from 0 A.D.

What the four civilisations, their shared cores and their map resources
still take from 0 A.D. 0.28, and why. A borrowed item stays when it existed
in the period and looks right, or when it is generic interface; anything
anachronistic or out of the look is the mod's own.

| Item | Borrowed | Why |
|---|---|---|
| People's bodies, heads, skeletons, animations | 0 A.D.'s citizens, re-dressed | every animation keeps working (People and animals) |
| Mantles | cut from 0 A.D.'s body meshes (`tools/build_mantles.py`) | they move with the body's bones |
| Horse (`units/yamn/horse`, the Mounted herder's mount) and its portrait | 0 A.D.'s brown horse | an untacked horse; horses are among the Yamnaya livestock (research dossier §5, §8) |
| Sheep, goats, cattle, pigs, dogs | the mod's (`fauna/neolithic/`, `tools/build_fauna.py`) on 0 A.D.'s meshes | 0 A.D.'s pigs are pale modern breeds, its cattle a black-and-white dairy breed and a zebu |
| Goats' coats | 0 A.D.'s (grey, brown, black, white) on the mod's smaller goat | unimproved coats of the period's colours |
| Wagon oxen, wagon skeleton and animations | 0 A.D.'s ox and Germanic wagon, re-modelled | Vehicles |
| Wild animals, trees, bushes, terrain, water | 0 A.D.'s | the same species and ground as in the period; map content |
| Rally point pole and its animation | 0 A.D.'s waypoint pole with a hide banner painted with the civilisation's emblem (`tools/make_icons.py`) | 0 A.D.'s banners showed Celtic knots, a triskele, an Iberian bull |
| Minimap frame, cursors' shapes, interface | 0 A.D.'s generic ones (cursors re-drawn: `tools/build_cursors.py`) | generic interface |
| Particles (smoke, fire, dust), building collapse, decay | 0 A.D.'s | generic effects |
| Arrows and darts in flight | 0 A.D.'s projectiles | too small to show a flint point at game zoom |
| Sounds of actions (footsteps, weapons, impacts, gathering, animals, alarms, selection, building complete) | 0 A.D.'s | no language and no period in them |
| Voices | the mod's (`tools/build_voices.py`): lines from the language sheets in `docs/sound/`, synthesised | 0 A.D.'s spoke Greek (Voices) |
| Dog barks | 0 A.D.'s `voice/global/` | a dog |
| Music in a game | the mod's (`tools/build_music.py`, Music) | 0 A.D.'s were Celtic and Mediterranean pieces, on instruments of later millennia |
| Music of the menus | 0 A.D.'s | shared with 0 A.D.'s civilisations |
| Loading-screen quotes and tips | the mod's (Loading-screen tips) | 0 A.D.'s quoted ancient authors |
| Abstract ditch cores (`template_core_ditch_*`, `template_core_causeway`) | 0 A.D.'s wall icons, foundations and stone-wall ruins | never placed: every civilisation's pieces override them with the mod's |

`tools/check_assets.py` fails on a mod template or actor that reaches a
missing file, but not on one that reaches 0 A.D.'s: a new borrowed item is a
choice to add to this table.

### Conventions

- **Axes.** Blender X = width, Y = length, Z = up, 1 unit = 1 m, ground at
  z = 0. The COLLADA writer exports `Y_UP`: Blender's Y is the game's Z.
- **Front.** Buildings are authored with the front at +Y; `neolithic_art.model`
  turns them by π, since the engine draws every model turned by π
  (`CCmpPosition`), so the front faces the entity's heading.
- **One mesh, one material, one atlas** per model, at most 65 535 vertices.
  Texture alpha is the player-colour mask (0 = tinted by the owner's colour).
  `*_norm.png` is a tangent-space normal map; `specTex` is `null_black.dds`.
- **Props** (hand-held tools, ornaments) are modelled in the prop frame of the
  vanilla skeleton: Blender Z is the long axis (grip at the origin), X where a
  blade points, Y the thickness. They are written in metres and scaled by
  2.24 (`UNITS_PER_METRE`, a 1.72 m person is 3.85 mesh units).
- **Which way a blade points** depends on the animation that moves the hand.
  In the right hand, 0 A.D.'s idle and walk animations hang the haft with the
  frame's -Y toward the ground, and its one-handed axe swings move the head
  toward -Y at the blow (0 A.D.'s weapon axes have their blade there); +X
  leads only in the felling swing (left hand) and the mining swing. So the
  tools held at rest and swung in fights (adzes, the axe-hammers, the
  miner's pick, the builder's beetle) are written turned a quarter about the
  haft (`leading` in `tools/blender/lbk_tools.py`; the Woikos axe-hammer as
  `axe_hammer_held.dae` by `tools/make_trypillia_art.py`), and the felling
  and mining variants hold copies with the blade at +X (`adze_fell`,
  `adze_heavy_fell`, `adze_flat_fell`, `pick_mine`). A new hafted tool is
  checked with `tools/art-preview/preview.py --scene hafted` (and
  `hafted_derived`): each unit at rest, striking a unit, striking a building
  and felling or mining, close up.

### Buildings

Each Linear Pottery building is a script `tools/blender/lbk_<name>.py`
that declares a `Structure` (`neolithic_art/structures.py`): the meshes it
builds (the building, its foundation, its ruin), the ground decals it paints
and the actors that assemble them, all generated. The parts shared by the
buildings are in `neolithic_art/lbk_parts.py` (the longhouse in sections,
storage pits, woodstacks, fences, shelters, foundations, ruins) and
`neolithic_art/lbk_ground.py` (decals); `neolithic_art/lbk_site.py` builds the
building site of a Longhouse section. Scripts: `lbk_longhouses.py`,
`lbk_yards.py` (Storage pits, Carpentry yard, Stone yard, Toolmaker's yard,
Exchange place), `lbk_pen_wells.py`, `lbk_sacred.py` (Cemetery, Ritual enclosure),
`lbk_defences.py` (Ditch and palisade, Corner post, Screened gate),
`lbk_field_landing.py` (Emmer field, River landing).

- **Scale.** 0 A.D.'s people are about 3.8 m tall in mesh units, 2.2 times a
  real person. Heights of buildings are 1.5 to 2 times the real ones,
  footprints close to the vanilla building of the same role, house lengths
  are kept; things people handle (doors, pots, fences, logs, querns) are
  scaled like the people, by about 2.2. Work yards rise to 8–10 m (a
  shelter and one tall feature each: the sheaf rack, the split trunk and
  the plank rack, the lifting tripod, the haft rack, the goods poles), the Founders' longhouse
  to 14 m with poles of 15–16 m at its yard gate.
- **One atlas for every building** (`lbk_structures.png`,
  `neolithic_art/lbk_atlas.py`, 2048 px): thatch, daub, planks, posts,
  wattle, hides, pottery, flint, shell, grain and the charred wood of ruins,
  one palette for the village. The materials are kept apart in value (aged
  grey-brown thatch, pale daub, dark timber, ground decals darker than the
  daub) so that buildings separate from their ground on every biome. The
  player colour is on a broad painted band of the daub walls, a band of the
  painted gables and the paint of the hides (door curtains, covers,
  banners, the hide on the back gable of the houses).
- **Ambient occlusion.** Each finished building has its own
  `<mesh>_ao.png`, baked with Cycles over a ground plane on a second UV set
  (`neolithic_art/ao.py`); the actor passes it as `aoTex` with
  `player_trans_ao_norm_spec.xml`, which darkens the ambient light under
  eaves, at wall feet and between stacked things. Bakes are cached by a hash
  of the mesh, its unwrap and the texture written
  (`neolithic_art/ao_cache.json`): an unchanged mesh is not baked again.
  The map is floored at 0.35: the shader multiplies the ambient light by
  it, and a dark daub under a deep eave would otherwise turn black. Only
  the baked mesh and the ground occlude during a bake (a structure script
  builds all its meshes in one scene at the same origin).
- **Decals** are painted in the model frame and turned by π like the
  meshes, so that pits and ash fall under what the mesh puts there.
- **Prop points** are empty `prop-<name>` nodes of the COLLADA file
  (`MeshBuilder.prop_point`): `smoke` above the hearth, `garrisoned` for the
  garrison flag, `smoke` and `embers` on ruins; a building or ruin whose
  script places none gets them from `structures.main` (a corner of the front,
  the centre of the heap). The converter turns these
  nodes from `Y_UP` to Z-up like the mesh, their rotation included, so the
  writer gives each node the opposite turn: a prop stands upright.
- **Destruction.** A building dies with 0 A.D.'s
  `structures/destruction_<size>.xml` (dust and smoke), then its template's
  `Health/SpawnEntityOnDeath` places `rubble/rubble_lbk_<name>`: the burnt
  ruin (charred stumps, the collapsed roof, fallen rafters, fired daub),
  smoking, on scorched earth (a decal sized from the ruin's mesh,
  `structures.main`), which sinks after a while like 0 A.D.'s rubble.
- **Foundations** show the plan staked out with cord, the post pits dug, some
  posts standing and timber stacked beside.

| Building | Footprint (template) | Model |
|---|---|---|
| Longhouse, stages 1 to 3 | 12 × 32 m from stage 1 | 28 m of walls in three sections (byre 8, living 11, loft 9 m), roof 11 m wide, ridge 10 m; in stages 1 and 2 the ground of the sections to come is the household's yard (`lbk_parts._yard`: a clay oven, a sealed pit, firewood, a small wattle pen, the middle clear before the door; the Hofplatz of dossier 3.1), smoke rising from the thatch over the living section (dossier 3.2: how smoke left the house is unknown); while an upgrade runs, the section it adds is a building site in three steps (`neolithic_art/lbk_site.py`, `UpgradeSteps.js`): the frame of posts, plates and purlins with poles and planks stacked and the clay pits dug; the rafters and the walls half up (boards or wattle), reed bundles and a ladder; the lower half of the roof thatched and the walls closed. It is built in the next stage's geometry, so that the finished stage reads as the site completed |
| Founders' longhouse | 27 × 33 m | a full longhouse (29 m), wider and taller than the others (ridge 14 m), beside its yard: storage pits, oven, woodstack and trunks, flint and adze rock, a small pen; two poles of 15–16 m with painted hides and shell strings at the yard gate, smoke from the oven |
| Daughter hamlet | 20 × 22 m | a longhouse of two sections (18 m) beside a palisaded yard with flint |
| Great longhouse | 16 × 54 m | 48 m of walls, ridge 13 m, a porch on doubled posts before the door, painted hides either side of it, a large hearth |
| Storage pits | 16 × 16 m | beehive pits (sealed under clay domes, open, covered with a hide), a tall rack of sheaves drying, stooks, big jars, a thatched shelter with jars, sacks and a quern |
| Carpentry yard | 15 × 15 m | an oak trunk of 11.6 m on cribs, split open along its top with wedges, half-trunks, planks stood on end against a frame, a smoking charring fire, split billets and bark, a shelter: wood only |
| Stone yard | 15 × 15 m | a tripod of poles 9 m high lifting a sandstone quern block on a cord, a heap of flint nodules 2.5 m high (black broken nodules and pale cortex over loam), a stacked heap of dark green adze-rock blocks, buff quern blanks and finished querns, a seat with hammerstones, the carriers' pack frame and baskets, a shelter; loam, black spalls and grey pecking grit on the decal; the ruin keeps the stone heaps under the charred poles |
| Toolmaker's yard | 18 × 18 m | knapping floor and a pale heap of knapping waste, grinding slabs, large amphibolite blanks, hafts seasoning on a tall rack, a hide in a frame, a shelter |
| Exchange place | 24 × 24 m | open ground: two tall poles hung with shell strings and painted hides, racks of beads and hides, goods laid out on hides, boards, stacked pots, a hide in a frame, two shelters, a hearth |
| Stock pen | 18 × 18 m | wattle fence round a yard of 15 m, a hurdle gate, a thatched shelter, hay rack, trough |
| Timber-lined well, Deep box well | 8 × 8 m | a box of oak planks with notched corners, a lifting frame, bark buckets; the deep well heavier, under a roof raised on tall posts |
| Cemetery | 24 × 22 m | flat graves cut in the grass in rows (dark fills edged with pale spoil, some red with ochre), tall marker posts with a bowl or a string of shells, a grave being dug with its spoil heap, a timber shelter |
| Ritual enclosure | circle of 20 m | two rings of connected long pits (dark, elongated, their ends overlapping) with the low heap of each pit's spoil beside it, cut by a causeway; feasting fires, smashed pottery, bones, querns |
| Ditch and palisade | 39, 26, 14 × 12 m | weathered split oak stakes 6.4 m high, touching, bound by withies; behind them a bank of the ditch's spoil 2.5 m high, where the turret points stand (template Z −1.4 and −2.5: negative Z is the bank's side); the V-ditch on the outer side (decal) and a low spoil heap on its lip; the ditch stops 1.6 m short of each end, so that joints are causeways |
| Corner post | 12 × 12 m | a closed ring of stakes as tall as the wall round an earth platform, a post of 10.5 m with a hide in the owner's colour |
| Screened gate | 39 × 12 m | the palisade turned outwards on both sides of a 12 m passage into wings 7 m long (crab-claw, with their own obstructions `WingLeft`/`WingRight`), the gate posts at their tips; two wattle hurdles, a skinned prop at the `leaves` point (section Art, Gate leaves) |
| Emmer field | 28 × 28 m | one of five looks drawn at random for each field (the actor's first group, by the entity's actor seed; the placement preview shows the one the field gets): emmer with strips of peas, lentils and blue-flowered flax and a low fence; einkorn in rows across with a strip of peas and a fallow corner of weeds; peas and lentils on dark manured soil among stumps, with an emmer strip and brushwood; flax beside einkorn behind a wattle fence; emmer half reaped, the stubble set with stooks. Crops are alpha-tested cards swaying in the wind, with their own texture and actors (`field_crop*`, `neolithic_art/lbk_crop.py`), every card vertex with the normal straight up (both faces take the same light at any rotation) and the lower half of the cereal strips solid (no see-through at a distance); each look has its own decal (soil tone, furrows along or across) |
| River landing | 22 × 22 m | a log jetty of 6 × 14 m on posts towards the water (the front: the engine checks that a dock's front is in water), a dugout moored to it, a pole with a painted hide, a dugout being hollowed by fire on the bank, a fish rack, a net drying, paddles |

The Yamnaya buildings follow the same pipeline with an atlas of their own
(`Structure(..., atlas=yamn_atlas)`; `yamn_structures.png`,
`neolithic_art/yamn_atlas.py`): the steppe palette of golden reed mats painted
in red, white and black bands (the wagon tilts' mat, painted by
`tools/build_vehicles.py`), dark hides and fleeces, grey-olive reed thatch,
steppe sod, black earth, pale limestone dry-stone and stelae, red ochre, copper
and malachite. The player colour is on the plain band of the painted mats and
on the painted hides (door curtains, standards). Their parts (the mat tent, the
pit-house, earth banks, standards with ox skulls, mat screens and awnings, the
wagon at rest from the vehicle's own model, dry-stone walls, heaps) are in
`neolithic_art/yamn_parts.py`; their decals are trodden black earth with tufts
and wagon ruts. Scripts: `yamn_dwellings.py` (Mat tent, Pit-house),
`yamn_camps.py` (Valley camp, Wagon camp), `yamn_grounds.py` (Feasting ground,
Smith's hearth, Exchange ground), `yamn_monuments.py` (Carved stela, Walled
central place), `yamn_kurgans.py` (Kurgan, Great kurgan). Their actors are
under `actors/structures/neolithic/yamn/`, their ruins `rubble/rubble_yamn_<name>`.

| Yamnaya building | Footprint (template) | Model |
|---|---|---|
| Valley camp | circle, radius 16 m | four mat tents (the largest 10.8 m across and 9.2 m high) and two small pit-houses round a hearth, a painted mat screen, a standard of 14 m with two ox skulls and a painted hide, an unyoked ox wagon, a woodpile, a heap of flint, a hide rack, a short wattle fence |
| Wagon camp | circle, radius 20 m | five wagons in a ring (four with mat tilts, one loaded), two tents behind them and one inside, a hearth, a standard, a painted mat screen, a hide rack, fodder; ruts at the way in |
| Mat tent | circle, radius 5 m | a round tent 8.4 m across and 6.4 m high: a wall of plain mats, a broad band of painted mat, hides over the crown, poles out of the smoke hole, cords to pegs, a door with a painted hide rolled up over it |
| Pit-house | 12 × 14 m | a turf bank round a sunken floor of 9 × 10 m, a reed roof from the bank to a ridge of 7.6 m with sods on its lower courses, a plank front gable with a painted door hide and steps down |
| Feasting ground | 22 × 22 m | two hearths with spits and joints of beef, mats round them, a heap of cattle bones and skulls, an awning of painted mats over the guests' seats, two standards with skulls, a rack, a woodpile, pots |
| Smith's hearth | 16 × 16 m | a clay pit furnace with a crucible, an anvil stone with hammerstones and an axe, open two-piece moulds and finished axes on a mat, a heap of malachite and an ore mortar, charcoal, a hide awning and a painted windbreak, a small store tent |
| Exchange ground | 33 × 29 m | three wagons along a wet ford with ruts, three awnings over goods laid on mats (hides, fleeces, pots, copper axes, flint, ore), stacked loads, two tents, two standards, hide racks |
| Walled central place | 30 × 30 m | an earth platform (the hill shelf) ringed by a dry-stone wall 4.2 m high with a gate under ox skulls, two houses on dry-stone footings under reed roofs, a hearth, a standard |
| Carved stela | circle, radius 2.5 m | a limestone slab 5.6 m high carved in relief (face, necklace, arms, belt, an axe and a mace), ochre in the carving, in a cairn with an offering pot |
| Kurgan, Great kurgan | circles, radius 13.5 and 25 m | mounds of sods ringed by fieldstones and a ditch, the great one with smaller mounds at its foot; the ruin is the mound cut open by a trench, the grave's roof burnt |

Cucuteni–Trypillia's buildings are the scripts `tools/blender/tryp_houses.py`
(House, Two-storey House, Burnt House Mound), `tryp_halls.py` (Settlement
Hall, Neighbourhood Hall, Plaza Hall, Great Assembly House), `tryp_yards.py`
(Potters' Kiln, Work Camp, Cattle Pen, River Landing, Field, Ploughed field) and
`tryp_defences.py` (Enclosure Ditch, ditch end, Causeway), on an atlas of
their own (`neolithic_art/tryp_atlas.py`, `tryp_structures.png`), laid out
like Linear Pottery's so that `lbk_parts` works on it: white lime plaster
painted with red-ochre and black lines and triangles (a red plinth, beam
marks, a frieze of triangles under the eaves; the owner's colour on a band
under the frieze and at the foot of the painted gables), golden reed thatch,
a ridge sealed with red clay, the clay platform (fired edge, red floor),
painted pottery, burnt daub; their decals are the darker black earth of the
forest-steppe. A village of Trypillia thus reads apart from one of Linear
Pottery by its white walls, red ridges and platforms against grey timber and
grey-brown thatch. The parts of the house (platform, painted walls and gables,
door, round window, horn finials, two storeys, the burnt heap) are in
`neolithic_art/tryp_parts.py`; every hall is a `TrypHouse` writ large, as the
archaeology reads the assembly houses. Their actors are under
`actors/structures/neolithic/tryp/`, their ruins `rubble/rubble_tryp_<name>`.

| Trypillia building | Footprint (template) | Model |
|---|---|---|
| House | 8 × 19 m | walls of 16.6 × 6.8 m, 5 m high on a clay platform 0.6 m high that runs on before the door as a threshold, ridge 8.8 m; a door ajar in a red frame at the front gable, the round window in the back gable, two windows a side framed in red; one House in two has cattle-horn finials on its gable (a prop at `horns`, variants `horned`, `plain`); jars by the door, a woodstack |
| Two-storey House | 8 × 19 m | a cabin of oak boards between posts under a clay floor whose joists show, a painted daub upper storey, horn finials, a ladder to the upper floor; ridge 11.6 m |
| Burnt House Mound | 8 × 19 m | the platform under a heap of fired daub 2.4 m high (orange, black, glassy), charred stumps, cattle skulls and bowls of the later rites on it, smoke |
| Settlement Hall | 28 × 32 m | a hall of 13 × 11 m at ground level (horned gables) at the back of the west half, before it a walled court (`court`: plastered walls 2.4 m high, a red band on top) with three grinding troughs, storage jars and a loom; on the east its yard: storage jars, an oven, timber stacks, flint and sandstone, a shelter with racks of painted pots, a small pen, a pole of 14 m with a painted hide |
| Neighbourhood Hall | 12 × 26 m | a roofed bay of 8.6 m at the back, at ground level, and a walled court before it (walls 2.6 m, doors at the ends of the long walls) with three fire platforms on its axis (`fire_platform`, one cross-shaped), clay benches, jars and a binocular vessel |
| Plaza Hall | 16 × 34 m | a hall of 12 × 26 m at ground level, the smoke of three fires along its ridge, whose roof runs on over an open porch of 5 m on red-plastered posts, its gable painted and horned; benches and jars under it, two poles with hides |
| Great Assembly House | 22 × 60 m | a hall of 19 × 36 m (ridge 17.9 m) on a platform 0.55 m high, horn finials of 4 m, and a walled court of 19 × 20 m before it (walls 3.2 m), entered through a red clay door frame over a stepped threshold in its end wall; in the court four fire platforms of unequal size (two cross-shaped) and a long low podium of small vessels; two poles of 18 m at the entrance |
| Potters' Kiln | 20 × 20 m | a long dome of fired clay over three flues (9 × 6 m, 4.6 m high), fire in its three stoke-holes, the firing pit (decal); a drying shelter with racks of painted pots, pots stacked to dry, clay, firewood, wasters |
| Work Camp | 9 × 9 m | a lean-to, a timber stack and split logs, sandstone blocks and a grinding trough, a heap of grey Volhynian flint, a seat |
| Cattle Pen | 13 × 13 m | a wattle fence round a yard of 11 m with a gap for a gate, a thatched byre against a painted daub wall, hay, a trough |
| River Landing | 22 × 22 m | two rows of mooring posts out into the water (the front), two dugouts afloat, two pulled up on the bank, a fish rack, a net, a shelter, a pole with a painted hide |
| Field | 28 × 28 m | emmer and einkorn (barley has no card texture of its own: einkorn stands for it) on two plots, a plot of peas, a strip of flax: Linear Pottery's crop cards (`lbk_crop.Plot`) laid out as `tryp/field_crop`; dung heaped at the edge, no fence. One of five looks drawn at random for each field (`FIELD_LOOKS`, `neolithic_art/field_looks.py`): this one, barley with a strip of bitter vetch, peas on dark manured soil beside emmer behind a wattle fence, emmer half reaped with stooks, stubble burnt after the harvest beside standing einkorn |
| Ploughed field | 56 × 28 m | three long strips (emmer, barley shown with einkorn's cards, peas) furrowed along the field's length, bare headlands at both ends where the oxen turn, a wooden ard and its yoke left on a headland, dung heaped at the edge, sheaves and a painted jar; no fence |
| Enclosure Ditch | 39, 27, 15 × 10 m | the ditch 4 m wide on the outer side (decal, stopping 1.4 m short of the ends), a bank of black earth grown with turf 2.4 m high on the inner side; ruin: the bank slumped |
| Causeway | 27 × 10 m | an undug strip of 8 m between two lines of segmented pits (Maidanetske), the bank's ends rounded, a post with cattle horns either side |
| Ditch end | 8 × 10 m | a short bank with rounded ends |

The Cardial buildings are the scripts `tools/blender/card_dwellings.py`
(Hamlet, Pioneer camp, Oval house, Platform hut), `card_yards.py` (Work camp,
Clay pits, Bowyer's shelter, Knapping workshop, Storage pits, Exchange
ground), `card_hills.py` (Hurdle fold, Rock shelter, Cave sanctuary, Lookout
post), `card_shore.py` (Canoe landing, Hoed plot and its crop, the Cockle bed)
and `card_defences.py` (Hurdle palisade pieces, post and gate with its skinned
hurdles, Gathering Ditches), on an atlas of their own
(`neolithic_art/card_atlas.py`, `card_structures.png`) laid out like Linear
Pottery's so that `lbk_parts` works on it. Its palette is that of a
Mediterranean coast, kept apart in value: roofs of reed bleached silver-grey,
the lightest thing in the village; walls of dark red earth daub on a footing
of pale limestone fieldstones; trodden red earth on the decals, darker than
the roofs and lighter than the walls; pale bedded limestone for the caves and
shelters, painted with red figures; cockle shells, sand, wrack. The owner's
colour is on a band of the daub walls edged by rows of white shell-edge
impressions (the motif of the pots) and on the painted hides (door curtains,
poles). A Cardial village thus reads apart at a glance: low oval huts with
round silver roofs, no long timber house (Linear Pottery), no white painted
wall (Trypillia), no mat tent or wagon (Yamnaya). The parts (the oval hut and
its ruin and footing, the dugout, hurdles, bedded rock, vessels, coiled
baskets, reed shades and sheds, goods mats, poles, fish racks) are in
`neolithic_art/card_parts.py`. Their actors are under
`actors/structures/neolithic/card/`, their ruins `rubble/rubble_card_<name>`.

| Cardial building | Footprint (template) | Model |
|---|---|---|
| Hamlet | 27 × 33 m | four oval huts round a hearth (the largest 9 × 11 m, 11 m high), a pole of 14.5 m with a painted hide and strings of shells, three storage pits, pots and coiled baskets, a fish rack, a woodstack, a shell midden; house pits and dumps on the decal |
| Pioneer camp | 12 × 14 m | one oval hut, the 10 m dugout that brought its people pulled up beside it, a hearth, pots; clay pits reused as dumps on the decal |
| Oval house | circle, radius 5 m | an oval hut of 7 × 9 m, 8 m to the top of its roof: a footing of fieldstones, red daub walls with the owner's band, a reed roof round a short ridge rolled and bound, crossed poles at its ends, a door frame with a hide curtain half drawn, a threshold stone; house pits on the decal |
| Platform hut | 10 × 16 m | a deck of split boards on Y-forked piles 0.75 m off the ground; a gabled daub hut on its back half, the open work space in front (a hearth on a clay bed, pots, baskets, a net drying), a notched-log ladder |
| Work camp | 9 × 9 m | an oak log split with wedges and a maul, split boards drying on a tall rack, beach flint, a shed |
| Clay pits | 18 × 18 m | pits of grey clay with their spoil, pots drying on boards under a reed shade, an open firing heap smouldering, worked clay, cockle shells, firewood |
| Bowyer's shelter | 15 × 15 m | a shed walled with hurdles, yew staves seasoning against a pole 8 m high, bundles of arrow shafts, a hide frame, a hearth |
| Knapping workshop | 16 × 16 m | heaps of beach flint, island obsidian and jasper, a mat with antler punches, knapping seats, a polishing slab, a rack of adze hafts, a shed |
| Storage pits | 12 × 12 m | four pits (sealed with clay, covered with a hide, open), big jars and coiled baskets under a shed, sheaves |
| Exchange ground | 24 × 24 m | mats of shells, obsidian, jasper, flint and pots under two reed shades, a trade canoe pulled up with baskets of shells, a pole, a midden, a hearth; sand on the decal |
| Hurdle fold | 18 × 18 m | a ring of hurdle panels round a trodden yard, a hurdle gate swung open, a reed shade over hay, a trough, a milk jar |
| Rock shelter | 13 × 13 m | an overhang of bedded limestone (9 m high) with scrub on it, its mouth closed by hurdles, a hearth, hay and pots; a dung floor on the decal |
| Cave sanctuary | 24 × 22 m | a limestone hill 13 m high, a cave mouth in its face, the face either side painted with large red double-Y figures, zigzags and a sun; a hearth, pots, red ochre, two standing stones |
| Lookout post | 12 × 12 m | a platform on four leaning poles 8 m up over a mound of earth and stones, a hurdle breastwork, a ladder, a painted hide |
| Canoe landing | 22 × 22 m | two rows of mooring posts out into the water (the front), two mushroom-headed bollards, Canoe 1 and Canoe 2 afloat, a trunk being hollowed by fire on the beach, a canoe pulled up, paddles, a fish rack, a net under a shade, a pole |
| Hoed plot | 24 × 24 m | five small beds hoed each its own way (emmer, naked wheat, einkorn for barley, peas and lentils, flax: Linear Pottery's crop cards, `card/field_crop`), paths between, stones cleared to heaps at the edges, digging sticks |
| Hurdle palisade | 15, 10, 5 × 3 m | hurdles of pale withies 4.4 m high between posts of 5.8 m, braced inside every other post |
| Palisade post, gate | 5 × 5 m; 15 × 3 m | a ring of hurdles round a post of 8.4 m with a painted hide; two posts of 7.4 m and a lintel with a hide over a passage of 10 m, two hurdle leaves (`card/palisade_gate_leaves`, skinned like the Screened gate's) |
| Gathering Ditches | circle, radius 20 m | two concentric ditches (decal) with banks of red earth inside them, cut by three causeways; in the middle a great hearth, three lesser ones, mats of pots and shells, baskets; two poles of 13.5 m at the way in |
| Cockle bed (Gaia) | — | a low bank of sand in the shallows, strewn with oversized cockle valves and a heap of shells, a few stones and tufts of wrack |

`tools/blender/render_preview.py --script tools/blender/lbk_longhouses.py
--mesh longhouse_stage3 --out shot.png` renders a mesh with Cycles on the CPU
(no game, no screen); several meshes separated by commas are drawn together
(`--mesh longhouse_stage1,longhouse_site_byre_2`: a house and its building site). `tools/art-preview/preview.py <building>` places the
building's real template (owned, so with the player colour; `--bare` shows
the actor alone) next to vanilla women.

### Flint mines

`tools/blender/flint_mines.py` redraws 0 A.D.'s metal mines as flint mines:
outcrops of bedded rock, each bed set back from the one below, black flint
nodules standing out of the bed joints (in relief and painted in bands at
the same heights), a worked face cut flat on one or two sides where the
bands show fresh, nodules heaped at its foot, a heap of spoil, and a ground
decal of spoil and knapping debris. Three small meshes (about 8 m across,
3 to 4 m high, for `template_gaia_ore`) and two large ones (about 15 m
across and 5 to 6 m high, for `template_gaia_ore_large`) share one atlas
layout, painted in four host rocks: white chalk (temperate, alpine), buff
limestone (Mediterranean, Aegean, desert, Sahara), ochre limestone
(savanna, badlands, India, tropics) and grey limestone (polar, where white
would vanish in the snow); `ROCK_OF_BIOME` maps 0 A.D.'s actor names to
them. Every mesh has its baked ambient occlusion. The script writes the
actor of every template of `gaia/ore/` in 0 A.D.'s `public.zip` (33 actors,
the size of the template's parent, the rock of its biome) over 0 A.D.'s by
path; `tools/check_assets.py` fails on a map entity holding flint whose
actor is not one of them. The stone quarries stay 0 A.D.'s: grey rock
beside white or buff beds with black bands. `tools/build_art.py flint_mines`
rebuilds them (`main(GEOLOGY)`).

### People and animals

People are 0 A.D.'s skeletal citizens re-dressed, so every vanilla animation
keeps working: textures from `tools/build_skins.py`, heads, worn ornaments and
hand-held tools (`tools/blender/lbk_tools.py`, one atlas) put together by
`tools/build_actors.py` for the playable civilisations, whose docstring has the
table of looks. The engine picks an actor's variant by the name of what the
unit does (`gather_<subtype>`, `approach_<subtype>`, `carry_<type>`,
`attack_<type>`, `build`, `heal`, `death`...); each such variant gives the
animation and replaces what the hands hold.

Looks are judged from the game's camera, where faces do not show:

- Classes differ by garment and colour mass: the value of the clothes (pale
  linen or flax, mid hides, dark furs), bare or covered arms and chests, long
  or short tunics, hair mass, and gear that sticks out (a quiver, a dart bag,
  a pack, a long weapon). Small ornaments do not tell classes apart.
- Inside a class, each person is drawn at random: the engine picks one variant
  of every group of an actor for each new entity, weighted by `frequency`, and
  passes the names picked on to the props. An actor has a group of garments
  (3 to 6 textures that differ in value, hue and pattern, not only in shade),
  groups of options (a pouch, a brow band, a necklace: one variant with the
  props, one empty, weighted), and a head prop with its own groups: hair meshes
  (0 A.D.'s heads that share the Celtic faces' layout), faces and hair colours
  (`<color>` with the `objectcolor` material).
- Ranks add a mantle worn on the body (below), short at the advanced rank and
  long at the elite, by culture, from what the dossiers give for outer
  garments (section 4): Linear Pottery a hide or fleece wrap over the
  shoulders, then a long open fur wrap; Cucuteni–Trypillia a woven strip over
  one shoulder, then a broad fringed shawl over both (what the figurines
  show); Yamnaya a hair-on hide wrap, then a long open fur wrap with a heavy
  collar; the Cardial a goat hide over one shoulder, then a goat-skin mantle
  laced down the front. The elite also wear a fur cap rimmed with pale
  fleece, which shows from above.
- Champions and heroes have an actor of their own each, heroes a mantle in the
  owner's colour and one large sign.

Garments are painted on 0 A.D.'s layouts (`m_tunic_short` and `m_tunic_long`
share one, `m_pants` another, `f_dress` a third) by where each texel lies on
the body (below): bands round the body at a height, pottery spirals, copper
plates, body lines, fur at a hem are functions of the texel's bind-pose
position, so they need no hand-made mask. Garments and mantles are 256 × 256
PNGs, about 145 of them; the engine caches them as DXT5 with mipmaps (0 A.D.'s
`art/textures/textures.xml`), about 13 MB of video memory in all.

Mantles are worn on the body (`tools/build_mantles.py`): the faces of 0
A.D.'s long-tunic man (or of its woman) inside a shape (a wrap, a sash, a shawl...),
refined, pushed out along their normals (more at the collar and, for long
wraps, below the waist), with the body's own bone weights, so that they move
as the body does and never cross it; nothing hangs free behind. Their
textures (`body_mantles` in `tools/build_skins.py`) take the edge of the shape
for the hem, painted in the owner's colour. Champions, heroes and elders wear
the same shapes with hides and furs of their own (Cucuteni–Trypillia: shawls
and a sash, no fur). They are props at the `root` point. A prop
plays the animation of its parent's state from its own variants, chosen by
the parent's variant names, so each mantle actor
(`units/neolithic/lbk/capes/<wearer>.xml`) repeats its wearer's variants
without their props (`variants/neolithic/biped/cape/`): a prop at a point the
mantle's mesh lacks is an engine error, and one it has (0 A.D.'s cape meshes carried
`weapon_R`) would be drawn twice. The mantles have no prop point at all; the
javelin and dart throwers, who throw with 0 A.D.'s own variant
(`biped/attack_ranged_javelinist.xml`, javelins in hand), give their mantle
the throw without them (`cape/attack_ranged_javelin.xml`).

Clothes and coats are painted by where each texel lies on the body:
`tools/texture_maps.py` rasterises a mesh's triangles into its texture and
gives each texel its bind-pose position and bone (an ochre stripe across the
chest, a cow's darker fore-quarters, a band at a cape's hem).

The engine loads a `.psa` animation or a `.pmd` mesh directly when no
`.dae` of the same name exists. A `.psa` stores each bone's transform in model
space, frame by frame (`CSkeletonAnimDef::BuildBoneMatrices` uses a key
alone), so:

- a smaller animal is a vanilla mesh and its animations with every position
  multiplied by one factor (`tools/build_fauna.py`); walk and run speeds are
  divided by it;
- a new pose turns a limb's bones about its joint in every frame
  (`tools/build_animations.py`, bone names from `art/skeletons/biped.xml`).

Both write only the derived files; the sources stay in `public.zip`.

A held weapon of another civilisation swings with the variant
`attack_melee_held`, which leaves the body's weapon in the hand (the Linear
Pottery attack variants put their own tool there). A ranged attack variant
empties the right hand only, as 0 A.D.'s archers do: the bow stays at
`weapon_bow`.

### Voices

0 A.D. plays a unit's voice from `audio/voice/<lang>/civ/`, the language of
its template's `Identity/Lang`, Greek without one (`Identity.GetLang`).
`simulation/components/Identity_Lang.js` gives a unit of the playable
civilisations the language `neolithic_<civ>` instead, unless its template
names one. What each civilisation says is in its language sheet in
[sound/](sound/README.md) (reconstructed Proto-Indo-European for the Yamnaya,
Pre-Basque for the Cardial, invented languages for Linear Pottery and
Cucuteni–Trypillia), with the lines in IPA. `tools/build_voices.py` has
every line spoken by xAI's text-to-speech API in each voice the sheet names
and writes every sound group the units play (`civ_male_attack`...) as
`audio/voice/neolithic_<civ>/civ/`; how is described in
[sound/README.md](sound/README.md#synthesis). It needs `XAI_API_KEY` for
lines not yet in its cache, `tools/.voice-cache/` (not committed); rerun it
after a sheet changes or a template plays a new group.
`tools/check_assets.py` fails on a group or clip that is missing.

### Music

A civilisation's `Music` list in `simulation/data/civs/<civ>.json` names the
tracks 0 A.D. plays for it, by type (`peace`, `battle`, `victory`, `defeat`),
as paths under `audio/music/`. Each playable civilisation has seven or eight, in
`audio/music/neolithic/<civ>/`, planned in `tools/music_tracks.json` (when it
plays, title, length, the description and lyrics given to the music model,
seed) on the ground described in [sound/music.md](sound/music.md).
`tools/build_music.py` generates the tracks missing from its cache,
`tools/.music-cache/` (not committed), with ACE Music v1 Flash run through
audio.cpp (`--cli` and `--model`, or `AUDIOCPP_CLI` and `ACE_MUSIC_MODEL`),
then trims, fades and levels them to 0 A.D.'s music (-14.3 LUFS) and
rewrites the `Music` lists. A changed description, lyric, length or seed
gives a new take: listen to it before committing.

### Vehicles

`tools/build_vehicles.py` writes the engine's binary files directly, since the
Blender pipeline exports static meshes only. The Yamnaya wagons are built with
the `MeshBuilder` of `tools/blender/neolithic_art` and skinned to the
skeleton of 0 A.D.'s Germanic wagon: each part follows one bone (body, pole,
four wheels). Their animations are the Germanic wagon's with each bone moved
to its new place, so the wheels turn about their own hubs. The oxen are the
mod's cattle at two prop points (`ox_left`, `ox_right`) and play the wagon's
walk, idle and death. The Trypillia ox sledge is a static mesh with the same
oxen. Sizes are real sizes times 2.3: wheels 80 cm across, a gauge of 1.6 m,
a bed of 1 × 2.4 m. The Shelter wagon is the Ox wagon with whole hides and
wattle hurdles between tall stakes (shaped as skins tied by their legs, so
that they do not read as boards);
it shoots through `BuildingAI`, and the attack its `UnitAI` plays is the
wagon at rest (`attack_ranged` on the idle animation). The Work sledge is the
Ox sledge with another load.

### Gate leaves

The hurdles of the Screened gate are a skinned model that
`tools/blender/lbk_defences.py` writes after its static meshes
(`meshes/skeletal/neolithic/screened_gate_leaves.pmd`): two leaves of wattle,
each bound to one bone at its hinge by a wing, and three `.psa` animations
(`animation/neolithic/gate/`): `Idle` (closed), `gate_opening` and
`gate_closing`, an eased swing of 86° in 1.5 s, out against the wings. The
gate's `Gate` component plays `gate_opening` and `gate_closing` once
(`SelectAnimation`) and the engine plays the animation of that name on every
prop, so the leaves are a prop of the gate at its `leaves` point and hold the
last frame. `neolithic_art/engine_mesh.py` turns `MeshBuilder` faces into the
engine's arrays, for these leaves and for `tools/build_vehicles.py`.

### Previewing

`tools/art-preview/preview.py` copies `mod/` into an isolated HOME next to the
`neolithic-art-preview` mod (a flat map and a camera director), starts the game
in a window, screenshots each shot with `grim` and prints the engine's errors.
The copy lets files change while the game runs.

```sh
tools/art-preview/preview.py --row units/britons/citizen_female.xml units/neolithic/lbk/adze_male.xml
tools/art-preview/preview.py --row "units/lbk/infantry_adze_b|" "units/lbk/cow|"   # templates, with a '|'
tools/art-preview/preview.py --scene work_woman  # real units at work (tools/art-preview/scenes.py)
tools/art-preview/preview.py --scene new_units   # the second army: fighting, mining (also new_vehicles)
tools/art-preview/preview.py --scene hafted      # hafted tools at rest, striking a unit and a building, felling, mining
tools/art-preview/preview.py --scene variety_lbk # a row of 12 of every class, then the ranks (variety_tryp, variety_yamn)
tools/art-preview/preview.py --scene classes     # two of every class of each civilisation beside 0 A.D.'s units
tools/art-preview/preview.py --scene battle_tryp_yamn   # two armies closing in (also battle_lbk_yamn)
tools/art-preview/preview.py --scene village_yamn_steppe   # every building and the people of a civilisation, 0 A.D.'s women and a Longhouse (village_<civ>_<temperate|steppe|mediterranean>)
tools/art-preview/preview.py longhouse_stage3 --shots corner
tools/art-preview/preview.py --scene longhouse_upgrade   # two Longhouses upgrading: before, each step of the site, after
tools/art-preview/preview.py --scene fields      # twelve fields side by side and 0 A.D.'s (also fields_steppe)
tools/art-preview/preview.py --row "structures/lbk/storage_pits|" --show-gui --select 0   # selection panel
tools/art-preview/preview.py --scene-file village.json   # a scene written by a script (below)
```

A scene file is JSON: `items` (template, x, z, angle, player, optional `tag`),
`shots` (camera, `settle` time, `orders` given to tagged items), and
optionally `templates` (name → XML), `players`, `terrain`, `landHeight` and
`patches`: rectangles of another terrain or ground height (below the water
level, about 3 m under a `landHeight` of 3, they make a shore for docks).
`hideTerritory: true` hides the coloured territory borders. The preview takes
a screenshot only while the game's window is the focused one, as it was when the
screenshot started and when it ended (the screenshot is a region of the screen,
and a window of someone else in front would be in it). It places the window
inside the part of the screen that bars, docks and notification columns leave
free (Hyprland's layers): a window partly off the screen came out with a black
band, one under the notification column with a notification over it. It keeps
the mouse cursor outside the window where it can; the director clears the
hover highlight of entities.
Tagged items come first in the list: the director finds them by their index,
and some vanilla entities (walls) create others when placed. Walls in neutral
territory decay to Gaia and throw off the men on them: put a civic centre in
scenes that man walls.

Without the game (when the screen is busy), `tools/render_lineup.py` renders
the same line-ups with Blender from the game's camera angle; each person's
variants are drawn at random as the engine draws them
(`tools/blender/actor_lib.py`, `rng`). The game stays the reference for
lighting and texture filtering.

The first run after a texture change can show placeholder textures (the engine
converts PNGs in the background): run it twice. The camera pivot stays on the
ground; the scenes and the row shots (`portrait`, `bust`, `row_close`) put it
beyond the people, on the line of sight through their chests. The game's unit
silhouettes are turned off, so units behind a bush or a rock keep their colours.
A scene lays a foundation with a `construct` command, as a player does: a
foundation placed by the map has no final template and the engine fails to
draw its construction preview.

### Portraits

`tools/make_portraits.py` renders the mod's icons with Blender
(Cycles on the CPU) and lays each render on the dark backdrop of 0 A.D.'s
portraits, at the game's sizes, under `mod/art/textures/ui/session/portraits/`:

| Kind | Source | Output |
|---|---|---|
| Technologies | a small modelled scene per technology, `tools/blender/tech_icons.py`; a scene of another civilisation is registered as `<civ>/<name>` (`yamn/plank_wheels`) | `technologies/<civ>/<name>.png`, 128 px; the technology (`<civ>_<name>.json` or `<name>_<civ>.json`) gets `icon` `<civ>/<name>.png` |
| Units | the actor of `units/lbk/<template>`: people as busts, each at its own moment of an animation and angle (`BUSTS` in `tools/blender/portrait_scenes.py`), animals and the dugout whole | `units/lbk/<template>.png`, 256 px |
| Structures | the actor of `structures/lbk/<template>`, and of `structures/tryp/<template>` (`STRUCTURE_CIVS` in `tools/blender/portrait_scenes.py`: civilisations whose buildings are all modelled), three-quarter view from the front left | `structures/<civ>/<template>.png`, 256 px |
| Units of other civilisations | the actor of each template of `EXTRA` in `tools/blender/portrait_scenes.py`, framed as its entry says: vehicles (the Yamnaya wagons, the Trypillia sledges) from behind with the team beyond, people as busts (`BUSTS`, keyed by `<civ>/<template>` or by template), animals and riders whole | `units/<civ>/<template>.png` (without the rank suffix `_b`), 256 px |
| Structures of other civilisations | the actor of each template of `EXTRA_STRUCTURES` in `tools/blender/portrait_scenes.py`, in the view of the Linear Pottery structures; or a modelled scene registered with `structure(name, civ)` in `tools/blender/tech_icons.py` (the Yamnaya Great kurgan and Exchange ground), lit like the technology icons | `structures/<civ>/<template>.png`, 256 px |
| Map resources | a scene registered with `gaia_portrait(name)` in `tools/blender/tech_icons.py`: the flint mine (the actor of `gaia/ore/temperate_small`) | `gaia/<name>.png`, 256 px, over 0 A.D.'s portrait of the same path |
| Village phase | the scene `neolithic/phase_village` (a hearth lit in a clearing, badge I), shared by the mod's civilisations | `technologies/neolithic/phase_village.png`, set by hand in `phase_village.json` |
| Resources | a scene registered with `resource_icon(name)` in `tools/blender/tech_icons.py`: Stone (fieldstones and a grinding slab), Flint (`metal`: a knapped core, a nodule in its cortex, blades), Population (a Linear Pottery man and woman, head and shoulders) | `../icons/resources/<name>.png` 64 px and `<name>_small.png` 16 px, transparent |

```sh
tools/make_portraits.py                                  # everything (about two minutes)
tools/make_portraits.py flint_sickles units/lbk/cow.png  # a technology scene, a portrait
tools/make_portraits.py --keep /tmp/renders               # also keep the transparent renders
```

- **Technology scenes** model what the technology is about (an adze, flint
  sickle blades, a quern, a beehive pit, Spondylus shells, a ditch section) in
  metres, from the shapes and materials of `tools/blender/icon_lib.py`: one
  palette, one backdrop, one light rig (a warm key from the upper left, a cool
  rim, a soft fill) and a camera that frames whatever the scene holds, so that
  the icons stay consistent. Herds and people are the game's own actors.
  Technology icons are lit and graded harder than the portraits, to stand
  beside 0 A.D.'s painted icons (`TECH_*` in `tools/blender/render_icons.py`:
  a stronger key, less fill, a warm back light, a contrast look, colours
  raised by a fifth), and their subject fills the frame: a scene turns the
  camera about its axis (`roll`) so that a long subject lies on the diagonal,
  and leaves a background surface (a hide, the loam) out of the fit with
  `nofit` so that it runs out of the frame.
- **Badges.** A scene's `badge` draws a mark in the top left corner: a
  Roman numeral on a bronze plaque for the phases (`"II"`), the game's rank
  chevrons for the rank technologies (`"rank2"`: two silver, `"rank3"`:
  three gold, as over the units). The rank technology scenes are generated
  from `RANK_ICONS` in `tools/blender/tech_icons.py`: two soldiers of the
  type in the clothes of the rank (the `_a` or `_e` actor).
- `tools/make_portraits.py --sheet sheet.png` writes a contact sheet of every
  technology icon at 48 px (`--sheet-size`), each row under a row of 0 A.D.'s
  icons, the size at which the game shows them.
- **Unit and structure portraits** follow the template's `VisualActor` through
  its parents (`tools/blender/portrait_scenes.py`): a new model gives a new
  portrait on the next run. `tools/blender/actor_lib.py` reads actors as the
  engine does (variants, props at their prop points, `.pmd` and COLLADA meshes,
  skinning by a frame of a `.psa`, player colour from the texture alpha;
  textures load channel-packed, since Blender's default premultiplied alpha
  blackens the colour of texels of alpha 0, the player-coloured ones).
  A template that shows its parent's actor (the house-trained Woman) keeps
  the parent's icon, so do the ditch lengths; the ranks have actors of their
  own, hence portraits of their own. An actor named by `{phenotype}` is shown
  in the template's first phenotype; a unit both female and male (the
  Trypillia Household Worker) shows a couple, as 0 A.D.'s citizens do, the
  woman in front on the left (`couple`, `COUPLE_PLACES`).
- After rendering, every template and technology with a portrait gets its
  `Identity/Icon` or `icon` pointed at it (`--icons-only` does only that); the
  ditch lengths and the wall set show the medium ditch.
- Rerun after a model changes; renders are seeded, so unchanged scenes give
  unchanged files.
- To check them in the game: `tools/art-preview/preview.py --row
  "structures/lbk/storage_pits|" --show-gui --select 0` shows the selection
  panel (the portrait and the technology buttons), and `--page
  page_structree.xml --shots row,row_close` the structure tree from the second
  shot on.

## The AI

The mod ships a modified Petra under `mod/simulation/ai/petra/`, which replaces
0 A.D.'s files by path, so "Petra" in game setup plays the mod. Only the
changed files are in the mod: `_petrabot.js`, `attackManager.js`,
`entityExtend.js`, `headquarters.js`, `navalManager.js`,
`queueplanTraining.js`, `worker.js` (0.28.0 copies, each change marked
`NEOLITHIC`), `neolithic.js`, which holds the civilisation-specific code,
`neolithicHerders.js`, which it calls for a herding civilisation without
fields and for mobile dropsites, `neolithicUnits.js`, which trains and leads
the units with a mechanic of their own, `neolithicLand.js`, fields and wild
game, and `neolithicFire.js` (fire, below):

- **Roles.** Petra asks for buildings by vanilla template name
  (`structures/{civ}/house`); `ROLES` maps them to each civilisation's own.
- **Per-civilisation facts** (`CIVS`): house upgrades with their cost, phase
  and technology, the technologies researched as soon as the phase allows,
  the classes of soldier trainers, the kept animal and the class of its
  trainers, the herd technologies, houses burnt into mounds, the ditch pieces and their lengths; flags for a civic centre that is
  the market and for houses that are food dropsites.
- **Phases from the roles.** Petra reads the list of phases from the template
  `structures/{civ}/civil_centre` at init; `installNeolithicRoles` reads it
  again through `ROLES`, for a civilisation whose centre has another name.
- **Attacks without Barracks.** `soldierTrainerCount` replaces Petra's count
  of Barracks; it counts from the population at which Petra would build its
  first Barracks, so that the civic centre does not trigger rushes earlier
  than for other civilisations; a civilisation whose houses train soldiers
  slowly counts `houseSoldiersPerTrainer` houses as one trainer.
- **Training.** A batch is spread over the free trainers one unit each
  (`queueplanTraining.js`), since the houses have no batch discount. Where
  houses train a slower version of a soldier (`houseSoldiers`), Petra
  never chooses that version itself (`findBestTrainableUnit`); a batch of the
  ordinary soldier goes first to idle trainers, then one unit to each idle
  house as the house version, then to the trainers again. When
  two citizen soldiers fit a request, the second-best is trained whenever
  the best outnumbers it more than twice (`variedSoldier`), so that Dart
  Throwers serve beside Bowmen; the champions that fit a request are
  trained in turn, so that every champion of a design serves. Petra values a soldier by strength for its
  cost; a club soldier (a citizen soldier who gathers every resource: the
  Clubman, the Staff herder) is chosen only while the village rebuilds
  after a defeat, while there is neither stone nor flint for the other
  soldiers, or while the club soldiers are fewer than two plus an eighth of
  the citizen soldiers (`clubsAsNeeded`, `neolithicArmy.js`).
  This rule counts a soldier at every rank, in its
  house versions and in the plans waiting in Petra's queues
  (`rankFamilyCount`): after a rank technology the trainers list the higher
  rank, and a batch is planned before any of it is trained. A house ordered to upgrade in the last minute is given no unit to
  train, and a house that trains is not upgraded: the engine refuses both
  orders.
- **Soldiers' work** (`neolithicArmy.js`; [cores.md](civs/cores.md#soldiers)).
  A soldier whose only rate is meat is a hunter; Petra sends only units
  whose Builder list holds a House or a Field (workers and club soldiers)
  to foundations, fields and dropsites (`isGeneralBuilder`), since the
  engine keeps the axe-men to their defences. The soldier trained as part
  of the workforce is one whose weapon has work (`workingSoldierClass`):
  an archer or dart thrower while the wild game within reach (alive, out of
  enemy territory, within 160 m of an own food dropsite, not the last pair
  of a herd) could keep one more hunter at work, at one hunter for two
  animals (`huntingRoom`), before an axe-man when food is needed before
  wood; an axe-man while wood is short (gathered below the rate Petra
  wants); a club soldier while the village rebuilds. When no soldier would
  work, a worker is trained instead, unless the soldiers (citizen soldiers
  and champions, in plans or not) are fewer than a fifth of the
  population or than 0.8 of the enemies' soldiers (`guardTarget`). Under
  attack, or while a rush is prepared, Petra chooses its soldier as
  vanilla does. Before, the soldiers trained as workforce that could only
  hunt stood idle: 20 to 70 per player at minutes 20 to 30 in
  `tools/matrix.py`; with workers only, the Cardial, whose Phase 1
  soldiers only hunt, were overrun by the first rushes in a quarter of
  their games, hence the guard. The village rebuilds when its
  population falls below 65 % of the highest it reached (once that was 30
  or more), for at most five minutes (`isRebuilding`). The share of
  workers among the workforce is 0.75 at peace, 0.55 when an enemy army
  is in the territory, a rush is being prepared or the village rebuilds,
  and 0.9 while more than six soldiers stand idle
  (`neolithicSupportRatio`).
- **Hunters** (`worker.js`, `neolithicArmy.js`). A soldier whose only work
  is hunting looks for game 260 m round itself (Petra: 158 m), in neutral
  land too, up to 160 m from an own food dropsite (Petra: 84 m for game
  that flees, and only in own territory). A hunter without game waits
  where it stands, a guard at home that Petra's defence enlists.
- **Promotion** (`promoteSoldiers`, `neolithicArmy.js`). Once a rank
  technology is researched, Petra pays the promotion of soldiers that do
  not work (idle, or gathered in an attack plan out of combat), at most
  four every five turns, while 300 of every resource stays beyond the
  price.
- **Guard dogs** (`manageGuardDogs`, `neolithicUnits.js`). Herd dogs are
  kept at home by phase (`guardDogs` of each civilisation in `CIVS`), two
  more for three enemy dogs seen; every guard attacks an enemy dog within
  90 m of the civic centre, and an idle guard comes back near it. The
  other Herd dogs scout and hunt (`manageDogs`).
- **Rank technologies** ([cores.md](civs/cores.md#rank-technologies)).
  Petra's research choice reads attack, armour and gather modifications and
  ignores a swap of training lists, so `researchRankTechs` researches a
  rank technology once the army holds 12 soldiers of the type it upgrades
  (every rank and house version, read from the technology's
  `Trainer/Entities/_string` tokens), the largest type first, outside a
  phase-up. A training plan queued for the lower rank finds no trainer
  afterwards and would block its queue: it follows the unit's promotion to
  the first template a building trains (`followPromotion`,
  `queueplanTraining.js`). `houseSoldiers` lists the house version of every
  rank.
- **Transports.** A fishing boat that carries people and is trained as a
  transport (no worker role) counts as a transport ship
  (`navalManager.js`): the Dugout canoe, the only boat of the mod's
  civilisations, carries armies and settlers across water. On a map that
  needs no fleet, Petra builds no dock at all, even by a lake full of fish;
  for the mod's civilisations one landing is built by each sea with fish
  that a base touches, from Phase 2 (the canoe) and Petra's population for
  a dock, and Petra's own fleet upkeep then trains its fishing canoes
  (`buildFishingDock`).
- **Attacks that never end.** Two started attacks keep Petra from preparing
  another; an attack worn down to a straggler or two that never reaches its
  target held that slot for the rest of the game, so that no soldier was
  trained any more while the stores filled (tens of thousands of food and
  flint in 50-minute games). A started attack of fewer than five units for a
  minute is ended (`attackManager.js`, `SPENT_ATTACK`).
- **Village layouts** (`neolithicLayout.js`). Petra places a building where
  a heat map of nearby buildings scores best, every building turned 3π/4.
  For a civilisation listed in `LAYOUTS`, a building of a listed role is
  given the next free slot of a plan drawn round the first civic centre
  instead (the slot is free when the building's rectangle and 2 m round it
  are free ground of a base's territory; a slot the engine refused is left
  out for five minutes), and Petra's placement takes over when no slot is
  free. Cucuteni–Trypillia: Houses on rings of radius 36, 72 and 100 m, their
  long axes radial and their doors towards the centre, with six radial
  streets left open, one running straight away from the nearest enemy
  centre, each ring filled from the side away from the enemy; Neighbourhood
  Halls in the ring corridor between the first two rings (radius 54 m), one
  in the middle of each sector between two streets, their long axes along
  the corridor, so that their aura (50 m) reaches the houses of both rings
  (rings of 44 and 90 m with fields on belts between them cost
  about a tenth of the population at 25 minutes in `tools/matrix.py`; the
  closer rings without field belts keep the economy of Petra's own
  placement; a corridor 19 m wide between the ends of the houses takes no
  22 m field). Linear Pottery: Longhouses
  side by side at a pitch of 18 m in wards of four, rows of wards 46 m
  apart, all parallel to the Founders' longhouse, nearest slots first.
  Sources and reasons: the dossiers (Trypillia 3.1 and 3.3, Linear Pottery
  3.1–3.2).
  `tools/run.py` writes every structure at the end of a game to
  `OUT/layout.jsonl`, which `tools/plot_layout.py` draws from above.
- **NeolithicManager**, called each turn after Petra's headquarters: house
  upgrades (after the phase research, keeping a wood reserve), livestock
  (kept animals planned one at a time in the herd queue, `corral`, up to the
  herd limit, at the trainers of the player's own civilisation; the queue
  weighs a quarter of the field queue in Phase 1, where workers repay their
  price faster, and as much as the field queue later; food piled up beyond
  400 more than an animal's price trains one directly, except while the
  phase research waits for its resources (such an order bypasses Petra's
  accounts and spent the food saved for the phase); live `Kept` animals
  are not slaughtered, since `worker.js` hunters skip them, except that a
  full herd has one grown animal at a time marked for slaughter every 40 s
  so that a young one takes its place (Cattle only: a Horse has a limit
  of its own); the herd technologies once the herd
  is large enough; a pen at population 20, after which Petra's own corral
  logic trains Pigs that its gatherers slaughter, and for Cattle trained in
  pens (the Cardial Goats in Hurdle folds too) a second and third pen while the pens are busy and the herd far
  under its limit), the dog (hunts near the base, else scouts a widening
  circle), and the ditch, from a surplus: by default in Phase 3 a straight
  ditch with a Screened gate toward the nearest enemy centre, on free ground
  from Petra's obstruction map; for a `CIVS` entry with `ditch.ring`, a ring
  round the village instead (`buildDitchRing`: arcs of four sides with an
  opening between two arcs, one opening in two holding the gate piece when
  it is as long as a side's piece, the ditch outward, a side on obstructed
  ground left open; Linear Pottery in Phase 3, 30 m past the houses;
  Cucuteni–Trypillia from Phase 2 and ten Houses, at 120 m; the Yamnaya
  round their Central place once *Fortification ditches* is researched),
  ordered once when the stores hold a third more than its price. Its
  foundations are given to the main base so that Petra's builders finish
  them. For every civilisation also: Healers
  from Phase 2 (one per 15 soldiers, at most 6), which stand by the main
  centre and guard a soldier of the largest attack under way; a hero once
  one is available, the village holds 50 people and the stores hold its
  price and 300 more of each resource, the heroes of the design in turn,
  one alive at a time, who then join Petra's armies (Petra itself trains a
  hero only for its third attack and later, which seldom came in a game of
  normal length); the monument
  (Petra's wonder role) in the last phase once the stores hold half its
  price in every resource, since Petra's own rule waits for the population
  cap; the phase research given the income first while it runs. For Linear
  Pottery also: Timber-lined wells from Phase 2, one per six fields, in the
  middle of a group of fields no well serves, deepened in Phase 3; the fire,
  territory, weapon and clothing technologies and the first stone and flint
  tiers from Phase 2 (`keyTechs`). For
  Cucuteni–Trypillia also: idle Cattle led to graze beside the fields (the
  manure aura), a first field from population 15 (every House is a food
  dropsite, so Petra's own trigger for fields comes late), no field cap
  (the Settlement Hall is the market), *Upper Floors* and *Crucible Casting*
  researched as soon as possible, the flint, house fire, axe, clothing,
  arrowhead and spear technologies as their phase and population come
  (`keyTechs`), one side of the *Manuring* / *Ox-drawn Ard* pair drawn at
  random for the game (`exclusiveTechs`, `leftOut`: otherwise Petra took
  whichever side its herd or key technologies reached first), and in Phase 3
  three Houses burnt into mounds, each the House with the most neighbours.
  For the Cardial also: Pioneer camps from Phase 1
  (`plantPioneers`, a `CIVS` entry's `pioneers`: one camp once the population
  reaches 35, plus 15 for each camp standing, up to the player's limit of
  the category, by wood and then by flint, at the spot Petra's search for a
  new base chooses; Petra's own expansion waits for Phase 2; in Phase 1 only
  once Petra has decided to research Phase 2, which it does not while a
  centre waits in its queue; in Phase 2 none once Petra has the workers
  for Phase 3 and has not yet decided it, and a camp still waiting in the
  queue is dropped then), camps upgraded into Hamlets in Phase
  2 (as a house upgrade, its cost in stone and flint), Household women
  trained in idle Oval houses after *Family farms* (`houseWorkers`: one to
  each idle house, the rest of the batch at the Hamlet; Petra picks one
  template per batch and trained them at the Hamlet only), Cattle beside the
  Goats up to their own limit (`moreKept`), up to three food-gathering
  Household women sent to each Cockle bed in own territory (`shellfish`:
  Petra's gatherers look near their dropsites and fields first and left the
  beds on the shore alone), the clothing, arrowhead, weapon and hut-fire
  technologies as soon as their phase comes (`keyTechs`; Petra researches
  armour and attack technologies only at random in Phase 3), no rush (`noRushes`: Petra's one
  to three small attacks before Phase 2 go for the enemy's centre, and the
  light Cardial army lost more than it killed and stayed in Phase 1 four
  minutes longer), and the Phase 3 enclosure line built with the
  Hurdle palisade. Its state is serialised with Petra's.
- **Herders** (`neolithicHerders.js`, for a `CIVS` entry with `herd`,
  `wagons`, `wagonCamp`, `kurgans`, `keyTechs`): Stock pens in proportion to
  the food gatherers (one per four) and to the population (one per 12), at
  most three per phase reached; Sheep trained directly at the pens for
  slaughter, one standing per two food gatherers and at least one per pen
  (Petra sends gatherers to food only where there is food to gather, so a
  flock sized on the gatherers alone shrinks with them; more standing
  animals hold food the village needs for workers); the Sheep the food
  gatherers need now (one per three, at least two) are paid from the
  stores, the rest of the flock only from food that no queue has set aside
  (orders given directly bypass Petra's accounts), in batches of up to five
  when 400 such food is there, else one or two; kept animals through the herd queue as
  above (once horses are kept, a Horse for two head of Cattle, or whenever
  the cattle herd is full, up to the Horses' own limit; each animal's limit
  is the entity limit of its training category), young ones
  driven to the Wagon camp; Petra's cut of support workers for
  civilisations without fields does not apply (Herders gather meat better
  than soldiers); Ox wagons trained for the wood, stone and flint gatherers,
  each parked at the richest resource cluster no dropsite serves and
  registered with its base as a dropsite until the cluster is exhausted; the
  Wagon camp placed on rings around the main centre (own territory only,
  which Petra's expansion cannot place: `headquarters.js` skips such a colony
  and the `WagonCamp` phase requirement); Kurgans up to the number each phase
  wants; the Smith's hearth (Petra's forge) from population 20 in Phase 1,
  since it holds the wood and flint technologies and Petra's own rule waits
  for a Market (`earlyForge`); the technologies Petra does not value; the phase research gets the
  income first while it runs.
- **Specialist units** (`neolithicUnits.js`, for a `CIVS` entry with
  `miners`, `packDogs`, `shelterWagons`, `riders`): each kind is kept at a
  number per phase, trained in Petra's queues with a role of its own, and
  left out of Petra's choice of unit (`isHouseSoldier` also covers them),
  so that Petra's workers and armies never take them. Petra's defence still
  enlists any unit near a fight and leaves it out of every plan afterwards,
  where the next attack plan took it (Pack dogs went to war and were
  replaced over and over): each turn such a unit leaves the attack plans in
  preparation and returns to its role (`reclaimSpecialists`). Flint miners mine
  the nearest flint a dropsite serves (60 m), else stone so served, else
  the nearest flint or stone in the territory. Petra plans a dropsite where
  its own workers walk too far and does not count the miners, so while no
  flint is served a flint dropsite is planned, at most every 30 s, at the
  place and with the building Petra itself would choose for flint
  (`findBestDropsiteAndLocation`: the Linear Pottery Stone yard, the
  Trypillia Work camp), when that place scores at least what Petra accepts
  in its own fallback (25). Three idle Pack dogs raid
  the nearest enemy worker, herd animal or archer that at most two enemy
  soldiers guard, at most one raid in 45 s, escorted by up to two idle melee
  soldiers (Spearmen first, the nearest to the village; role
  `neolithicEscort`, plan -2, out of Petra's workers, armies and plans):
  the faster dogs catch and hold the prey, the escorts kill it, and they
  come back to work when the dogs are back or after 90 s; the other dogs
  hunt wild game within 150 m of the main centre; a dog under a third of
  its health comes home. Shelter wagons each take Archers from the workers (role
  `neolithicSheltered`; garrison type `trade`, which Petra's garrison
  manager keeps inside when it takes charge of an attacked holder; an
  Archer released from a broken wagon drops that type only while he still
  holds it, since Petra's defence may already be sending him into a
  building with the type `protection`, and a unit inside without a type
  makes the garrison manager warn) and
  stand by the largest group of own herd animals away from the centre;
  the first follows the largest attack under way; Archers put out go back
  to work. Mounted herders: the first rides toward each enemy centre in
  turn and stops 70 m short, the others stay with the largest herd. A
  `wagons` entry with a `class` (Cucuteni–Trypillia's Work sledge, class
  `Sledge`) parks that vehicle as the Ox wagons are parked, once its
  technology is researched.
- **Fields and game** (`neolithicLand.js`). A field holds one worker, and
  Petra kept one or two field foundations at a time, enough when a field held
  five: its farmers waited for fields. While the food gatherers who can farm
  outnumber the places on fields and foundations, up to three more fields are
  planned at a time (`provisionFields`); Petra's cap of one or two fields on a
  small starting land (until a market) is scaled to the workers a field
  holds. A `CIVS` entry's `largeField` makes the field role the Ploughed field
  once its technology is researched. A long field (one side at least 1.5
  times the other) is laid round the food dropsites, nearest the main
  centre first, at the nearest of distances 16 to 80 m where its rectangle
  and 1 m round it are free ground of a base, its long side along the
  circle round the dropsite or across it (`longFieldSpot`,
  `neolithicLayout.js`); with no such place, the plan builds the ordinary
  field. Petra's own placement needs a free disc of the half-diagonal
  (31 m for the 50 x 22 m Ploughed field) and turns every building 3π/4:
  it seldom found room among the fields, then marked the field
  unbuildable, and no field at all was built for 90 s. A food dropsite (the farmstead role) is
  planned among the fields that lie more than 50 m from every food dropsite,
  once three of them are within 45 m of one another (`outlyingFarmsteads`;
  Petra itself builds a single farmstead), so that the stores follow the
  fields outward. Petra's hunters, gatherers and dogs leave the last two head
  of a herd alone, so that it breeds again (`isBreedingPair`); a hunter that
  the engine moves on to one of them is stopped and given other game. A hunting camp
  (the farmstead role) is planned by the richest herd within 260 m of a
  centre, in own territory and more than 70 m from every food dropsite, once
  it holds 600 meat (twice that for a herd that moves away), while two
  hunters are out, at most every two minutes (`manageHunting`).
- **Strategy.** Secondary centres are planted by flint (`headquarters.js`),
  and Phase 2 starts at 70 % of Petra's usual population (`adjustConfig`); a
  `CIVS` entry's `phasePopulation` replaces the factors of the Phase 2
  population and the Phase 3 workers (Cucuteni–Trypillia: 0.55 and 1).
  Phase 3 is also decided once the workers reach 70 % of that number while
  the stores already hold 1.5 times its price (`phaseUpWhenRich`): soldiers
  that only hunt count as workers only while they hunt, and villages
  holding the price and the required buildings waited for the count.
  Petra serves its phase research first from the moment it decides to
  phase up, so an early phase-up starves the soldiers through the
  opponent's first attacks. Petra stops
  training workers in Phase 1 once it reaches its Phase 2 population; a
  civilisation that phases up earlier keeps training up to the 70 % mark
  (`boomPhase1`) while the phase waits for its buildings and resources.
  Animals in the training queues of pens and byres do not count against
  Petra's limit of 15 units in training (`trainMoreWorkers`), which a few
  pens of Sheep would otherwise fill.
  `keyTechs` lists the technologies Petra's research choice leaves out
  (meat, herd and house technologies, among others); a milk technology
  there may wait for a number of head of Cattle, below which it does not
  repay its price. Each is researched once the player owns a building that
  researches it, so that a plan never waits in the queue for a researcher
  (a ditch technology before any ditch).

The Screened gate holds no garrison, so Petra's own defence (which garrisons
ranged units in attacked buildings) leaves it alone. `manGates`
(`neolithicUnits.js`) puts the nearest working ranged infantry (within 100 m)
on the free turret points of a gate while enemy units are within 60 m of it
(role `neolithicGate`, plan -2: out of Petra's armies), and sends them back to
work 20 s after the last enemy has gone or when the gate is lost.

**Fire** (`neolithicFire.js`). Petra chooses per building whether its
soldiers capture or destroy (`allowCapture`, `entityExtend.js`); a building
that burns (fire resistance under 50) with nobody inside is destroyed rather
than captured, and the soldier's attack choice (`Attack_Fire.js`) then sets
it on fire. Civic centres are still captured. Against fires on its own
buildings, `fightFires` reads Petra's `Attacked` events of type `Fire` or
`Burning` and sends the nearest workers (support units within 60 m, at most
5, not in a plan) into the building with garrison type `emergency`, which
Petra's garrison manager keeps inside while an enemy unit is near; Petra's
defence already sends soldiers against units attacking its buildings in its
territory. `getMaxStrength` leaves the torch out of a unit's strength.

To update Petra to a new 0 A.D. release: copy the new release's versions of
the seven files and reapply each `NEOLITHIC` block.

## Adding a civilisation

1. Design it in `docs/civs/<civ>.md` from its dossier in `docs/research/`.
2. Add `mod/simulation/data/civs/<code>.json` (with `StartingAnimal` if it
   should not start with chickens), `special/players/<code>.xml`,
   `special/rallypoints/<code>.xml`, and its templates, technologies and
   auras, each template deriving from the vanilla parent the design names.
3. Art: reuse or add actors under `mod/art/`; icons from 0 A.D. where none
   exist. `tools/check_assets.py` lists what is missing. The tools that
   name the civilisations one by one: `CIVS` in `tools/build_actors.py` (its
   people, with clothes in `tools/build_skins.py`), `tools/make_icons.py`
   (emblem, banner, minimap background), a language sheet in `docs/sound/`
   and `SHEET` in `tools/build_voices.py`, its tracks in
   `tools/music_tracks.json` (section Music), with `voiced` in
   `simulation/components/Identity_Lang.js`, `EXTRA` in
   `tools/blender/portrait_scenes.py` (portraits), and `ANIMATED_CIVS` in
   `tools/check_assets.py` (animations and the ten research buttons).
4. AI: add the civilisation to `ROLES` and `CIVS` in
   `mod/simulation/ai/petra/neolithic.js` (the keys are listed above `CIVS`).
5. Run `tools/lint.sh`, `tools/run.py --validate --civ <code>`, then
   30-minute games on several maps (`tools/run.py --civ <code>`).
