# Design

A mod of [0 A.D.](https://play0ad.com) 0.28 that adds civilisations drawn from
Neolithic cultures of the whole world. They are played against each other, with
the mechanics of 0 A.D.; what changes is the content: units, buildings,
technologies and looks, each taken from what is known of the culture.

This document records the general design. Each culture is researched first in
[research/](research/), and its civilisation is designed from that dossier.

## Premise

The game stays close to 0 A.D.: buildings that each have a role (training units,
receiving resources, housing, defending), workers, soldiers who also work at the
trade of their weapon, champions, melee and ranged soldiers, three phases. A
player who knows 0 A.D. finds their way at once. Where the mod departs from
0 A.D.'s armies and economy, section "Armies, work and technologies" says how
and why.

The new civilisations play against each other only. The vanilla civilisations
are hidden from the game setup. Installing the mod next to the vanilla game and
mixing both may work, but it is not a goal and nothing is balanced for it.

## Which cultures

A culture becomes a civilisation when it fits these criteria:

- **Technique**: a production economy (farming, herding, or both), and no
  metallurgy beyond copper.
- **Social scale**: no state and no writing. Scale is judged by how society was
  organised rather than by headcount: very large sites without a state
  (Çatal Höyük, the Trypillia mega-sites) fit; chiefdoms fit; societies that
  archaeologists debate as early states (Liangzhu, Shimao, the Olmecs, Caral)
  are left out for now.

Time and place are open: the whole world and the whole Neolithic. Cultures that
never met, sometimes thousands of years apart, play against each other, as
0 A.D. sets Britons against the Han. The Neolithic is reached at different dates
in different places (North America's Mississippian culture is roughly a
thousand years after Christ), so what makes two cultures comparable is their
level of development, not their date.

Well documented cultures come first. Later, cultures known from few remains may
be reconstructed by reasoned hypothesis, as thought experiments.

## Fidelity

- **Each culture is researched on its own.** One culture's finds are not
  applied to another: Ötzi's clothing describes an Alpine man of the Copper Age,
  not a Yangtze rice farmer. Where nothing is known, reasonable hypotheses are
  welcome; the dossier says which is which, the game does not.
- **No anachronism inside a civilisation.** Nothing in a civilisation may lack
  sense for its culture (the counter-example is Age of Empires II giving Goths a
  cannon). A civilisation is one culture within its own time window, not a
  lineage over millennia. The three phases are the growth of the settlement
  within that window (Phase 3 is the culture at its height), not the passage of
  time, and their content comes from the culture's dossier, not from a shared
  menu. Copper exists only for cultures that had it.
- **Debated is not absent.** What is debated in the literature (Yamnaya riding,
  for instance) may enter a civilisation, marked as debated in its design; what
  the sources show absent, or give good reason to think absent, is what stays
  out. A debated element leaves if later work shows it did not exist.
- **Unfound is not absent.** Gear that leaves few traces (wood, cord, hide)
  may enter a civilisation whose culture plausibly had it, marked as a
  hypothesis in its design, even when no find attests it. Its absence weighs
  as evidence where comparable perishable things were preserved and it was
  not: wetland sites that kept bows and arrow shafts but no spear-thrower,
  for instance.
- **The same standard for every culture**, wherever and whenever it lived:
  historical fidelity, no more and no less.
- **Looks are the main difference** from 0 A.D. and the main work: every unit
  and building looks like what archaeology shows for its culture.

## Differentiation

Civilisations are more specialised than in 0 A.D., where they differ too little.

- **Common roles, culture-specific forms.** The roles the mechanics need stay
  (civic centre, housing, dropsites, fields, livestock, military training,
  worship, defence, wonder), so the player finds their way. Each culture fills
  them its own way and may merge roles into one building, split one, or lack
  one when it makes up for it elsewhere.
- **Layered common cores.** A thin core shared by all; a core shared by the
  cultures of one origin; then what is unique to a culture. Shared units and
  buildings often carry notable differences per civilisation, and many units
  and buildings exist in only one civilisation or a few. The natural origins
  are the independent centres of farming, whose daughter cultures shared crops,
  animals and building habits:

  | Origin | Shared basis |
  |---|---|
  | Fertile Crescent → Europe | wheat and barley; sheep, goats, cattle, pigs |
  | China | millet in the north, rice in the south; pigs, dogs |
  | Africa | cattle herding before farming, later sorghum |
  | Americas (several centres) | maize, beans, squash; no draught animal |
  | New Guinea → Pacific | taro, banana, yam; seafaring (in New Zealand, the sweet potato, kūmara) |

## Mechanics that change

- **No cavalry.** Nobody rode in the Neolithic. An exception may be argued for
  the Yamnaya (ox-drawn wagons; their riding is disputed) and for other
  cultures that used animals to move.
- **No metal resource.** Flint takes its place, and 0 A.D.'s metal mines on
  the maps are flint mines: outcrops of chalk or limestone with bands of
  flint nodules, a worked face and knapping debris. Copper is debated: at
  most for the cultures that had it.

## Armies, work and technologies

0 A.D.'s citizen-soldier gathers everything and fights, so armies come down
to massing one interchangeable unit, half melee and half ranged. The mod
keeps the farmer who fights, which is the faithful picture of a Neolithic
village (no state, no standing army: at Talheim and Schletz-Asparn ordinary
villagers killed with the adzes they worked wood with), but ties each
soldier's work to his tool, and makes the choices that follow (boom or
arm, which weapon, which resource) the substance of a game. All values are
set in play; what follows are the directions they serve.

### Workers and soldiers

- **Workers** gather every resource and build. Fields, mines and most
  buildings are theirs. In some civilisations they carry a club and defend
  themselves weakly (they lose to any soldier), in others they do not fight.
  The interface does not call anyone a citizen: the word belongs to cities
  and states.
- **A basic soldier works only at the trade of his weapon**, at a rate close
  to a worker's, a little lower for the time spent on war. Fields stay
  civilian, so a player chooses between booming with workers, at the risk of
  a raid, and arming early. The usual pairs:

  | Weapon | Work |
  |---|---|
  | Adze, axe | felling trees; building defences (palisades, ditches, towers) |
  | Bow, javelin | hunting game that flees, with dogs |
  | Spear | hunting big game that fights back |
  | Club | every resource, badly (fields especially): the unit a player falls back on to rebuild after losing an army |

  Mining stays with workers and, where a design has one, a specialist miner.
- **Ranks**: each rank lowers gathering (0 A.D.'s ranks already take 30 %
  each) and raises fighting, so a veteran drifts from work towards war.
  Rank technologies sit in the building that trains the soldier. Once
  researched, new recruits come at that rank, and soldiers already trained
  can be promoted one by one for a price: a player promotes his fighters and
  leaves his woodcutters as they are.
- **Champions** do not work. They come at the culture's height, as a warrior
  class appears in large villages and chiefdoms, and stand to basic soldiers
  roughly as 0 A.D.'s do (clearly stronger, not overwhelming). Their form
  comes from the dossier, and civilisations differ in this balance: Linear
  Pottery has strong basic soldiers (quality) and weaker champions,
  Cucuteni–Trypillia cheap basic soldiers (numbers) and weaker champions;
  both are strongest early and win by not letting the game reach its end, as
  some Age of Empires II civilisations do. The Yamnaya, with chiefs'
  retinues, have the strongest champions.

### Combat without bonuses

Counters tend to come from speed, range, health, reach and damage types,
rather than from damage multipliers against classes.

- **Archers**: arrows hit hard (armour was rare), with a minimum range and no
  melee attack: a basic archer owns one weapon and has no time to change
  it. A champion archer can afford a dagger and fights in melee too. The AI
  steps its ranged units back while they shoot.
- **Spearmen** are the best basic melee fighters: reach (in the engine, melee
  range sets how many ranks strike at once), damage and health. The spear is
  the natural weapon of war, and a hunting weapon.
- **Adze- and axe-men** fight less well than spearmen and cost more: the
  blade is ground stone (Linear Pottery's amphibolite came from Bohemia) or
  flint, as each dossier says. Their blade cuts timber, palisades included.
- **Maces** are prestige weapons of champions; **clubs** are the poor man's
  weapon (club soldiers, armed workers).
- **Dogs** have no armour and little health. A bite does little damage but
  holds: the bitten unit can neither move nor shoot, though it can still
  strike in melee. Each bite may fail, so one dog lets go in time while a
  pack holds for good. Melee beats dogs, dogs beat archers. A raid dog is
  fast and fragile; a guard dog is slower, sturdier, goes for dogs first and
  guards herds. A dog raid kills only as fast as the few soldiers that come
  with it, which leaves the defender time to answer; workers shelter in
  houses.
- **Hunting dogs** catch and hold game that flees; big game kills dogs and is
  hunted by spearmen.

### Damage, materials and fire

Damage types follow the tool: hack (adzes, axes, daggers), pierce (arrows,
spears, javelins), crush (clubs, maces), and fire. Buildings resist by
material, roughly:

| Material | Hack | Pierce | Crush | Fire |
|---|---|---|---|---|
| Timber (palisades, plank walls) | low | very high | medium | medium |
| Wattle and daub, thatch | medium | very high | medium | low |
| Earth (ditches, banks) | high | total | high | total |
| Stone | very high | total | high | total |

People wear little armour; clothing adds a little.

Any soldier can set fire to a building, slowly and only while undisturbed: an
empty building burns, a village whose defenders come running does not. Units
inside a building fight the fire, each adding to its resistance, so a
garrisoned house holds. Civilisations differ by how they built (thatch burns,
heavy timber and clay much less, stone not at all). Capture works as in
0 A.D.

### Fields and space

Fields stay an endless source of food, so late games never run dry, but they
cost space: each worker needs a good deal of ground, a field holds one
worker (or a few), and a growing village farms ever farther from its centre,
where it is harder to defend and the walk to a farmstead is longer.
Civilisations differ in their fields: small hoed plots where no plough is
known (Linear Pottery), large ploughed fields where the ard is (the
Cucuteni–Trypillia *Ox-drawn Ard*).

### Hunting

Wild animals breed up to a limit in each area, so hunting lasts all game
without beating fields. Some species stay where they are, others move
across the map. Hunting is the work of soldiers and takes them far from the
village, which invites hunting camps and raids on them.

### Technologies

Each technology starts from what can change a game, then takes its name from
the dossier (the existing names and icons stay; their effects change).

- **Gathering**: one technology per resource and phase in every
  civilisation, under each culture's names. Priced so that a player buys the
  one of his main resource first, they give a reason to reach the next phase
  and a choice of which resource to improve.
- **Soldiers**: rank technologies in the training building, one line per
  soldier type, so that a player who invested in one weapon tends to keep
  it; weapon technologies in the craft building, per weapon (arrowheads for
  bows, points for spears); clothing for everyone.
- **Defences**: health and strength go to buildings meant to be attacked
  (palisades, ditches, towers). Ordinary buildings get fire resistance
  (daub, clay floors) rather than health.
- **Avoided in general**: discounts on a unit's cost, which give nothing
  until many units are made and make a player delay the unit; health or
  capture points of ordinary buildings. Shorter training or building times
  are fine.
- **Exclusive pairs** where the archaeology of a culture offers two ways.

## Art

The [Woikos](https://github.com/Louis-Saglio/woikos) Blender pipeline and some
of its models (people, pen, work camp) are reused. Buildings are modelled for
their civilisation from its archaeology and at the scale of the units: taller
than life like the units, footprints near the vanilla building of the same
role, house lengths kept (numbers: docs/DEVELOPER_GUIDE.md, section Art).

## AI

Petra, 0 A.D.'s AI, reads buildings and units by class (civic centre, house,
field, dropsite) rather than by name. Where it plays a civilisation badly, the
fix goes into the AI (a modified copy of Petra shipped with the mod), not into
the game: no unit, building, class or value is shaped to suit the AI.

## Code

The project is a mod of 0 A.D., not a fork: it changes data and JavaScript
only, and leaves the C++ engine as released. New gameplay code is written in
JavaScript, as 0 A.D.'s own simulation components and technologies are (a cow
that gives milk and meat, feasts and sacrifices that consume units, gardens
that wear out). A mechanic that would need a change to the engine is left out.

## Development

One civilisation at a time: build one, play it, then add the next. Before
building the first, many cultures, deliberately very different, are researched
and designed, to learn early what the mod can and cannot do.

## Initial selection

| Culture | Origin | Window |
|---|---|---|
| [Çatal Höyük](research/catalhoyuk.md) | Fertile Crescent → Europe | 7100–5950 BC |
| [Linear Pottery (LBK)](research/linear-pottery.md) | Fertile Crescent → Europe | 5500–4900 BC |
| [Cardial](research/cardial.md) | Fertile Crescent → Europe | 5600–5000 BC |
| [Cucuteni–Trypillia](research/cucuteni-trypillia.md) | Fertile Crescent → Europe | 4000–3600 BC (mega-site phase) |
| [Neolithic Orkney](research/orkney.md) | Fertile Crescent → Europe | 3300–2500 BC |
| [Yamnaya](research/yamnaya.md) | steppe, herding borrowed from farmers | 3300–2600 BC |
| [Yangshao](research/yangshao.md) | China | 4800–3500 BC |
| [Hemudu](research/hemudu.md) | China | 5000–4500 BC |
| [Mississippian (Cahokia)](research/mississippian.md) | Americas | AD 1050–1350 |
| [Ancestral Puebloans (Chaco)](research/ancestral-puebloan.md) | Americas | AD 850–1150 |
| [Māori](research/maori.md) | New Guinea → Pacific | AD 1500–1769 |
| [Saharan pastoralists](research/saharan-pastoralists.md) | Africa | 5200–2500 BC |

Each window is the one its dossier adopts, with the reasons there. A culture
that fails the criteria on research leaves the list.

## Borderline cases

The dossiers raised four borderline cases. All four cultures stay, on these
readings:

- **Hemudu: a mixed wetland economy.** Rice was still being domesticated
  (about 39 % domesticated-type spikelet bases at Tianluoshan), and part of the
  literature reads Hemudu as a nut-gathering economy rather than a farming one.
  Rice was cultivated nonetheless, which is a production economy, however
  small. The civilisation plays that mix: fields exist, gathering and fishing
  weigh more than elsewhere.
- **Cahokia: a complex chiefdom.** That is the majority reading; a minority
  argue for a state. The civilisation has ranked elites and great collective
  works, and no state machinery (administration, taxation, standing army).
- **Yamnaya: arsenical copper counts as copper.** The arsenic comes with the
  ores, and no tin bronze is reported. Metal stays modest (daggers, awls, axes,
  a mace) and is never called bronze in the game.
- **Māori: no livestock.** The dog was the only domestic animal; kūmara
  horticulture, limited to the North Island and the north of the South Island,
  is the production economy. The civilisation lacks the livestock role and
  makes up for it with hunting, birding and fishing. It is a North Island
  horticultural chiefdom, not the whole of New Zealand.

## Proposals under discussion

Suggestions not settled yet:

- Fill the roles of cavalry (raiding, hunting, scouting) with light runners
  (javelins, slings) and dogs.
- Megalithic and monumental wonders (Göbekli Tepe, Stonehenge, Newgrange,
  Carnac, Rapa Nui).
- Heroes as archetypes (chief, shaman) or as famous dead known from burials.
- Dugout canoes for fishing and transport.
- Linear Pottery as the first civilisation built, since Woikos' art covers it.
- Measuring balance with AI self-play: a win matrix of every civilisation
  against every other.
- More resources: **textile** from sheep and goats (wool, goat hair) and
  flax, which would give sheep and goats a role of their own beside the kept
  cow and the slaughter pig; **prestige goods** (rare shells, rare stones) as
  a currency of exchange between civilisations.
- Removing territory; the starting building could then be a small house and
  a store instead of a civic centre.
- Fire that lasts: a building set on fire keeps burning, and losing health,
  until someone comes to put it out. Raiders could set fire and flee, and the
  attacked player would have a chance to save the building if he gets there
  in time.
