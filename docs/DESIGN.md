# Design

A mod of [0 A.D.](https://play0ad.com) 0.28 that adds civilisations drawn from
Neolithic cultures of the whole world. They are played against each other, with
the mechanics of 0 A.D.; what changes is the content: units, buildings,
technologies and looks, each taken from what is known of the culture.

This document records the general design. Each culture is researched first in
[research/](research/), and its civilisation is designed from that dossier.

## Premise

The game stays close to 0 A.D.: buildings that each have a role (training units,
receiving resources, housing, defending), citizen-soldiers who both gather and
fight, support units that do not fight (or fight badly), champions, melee and
ranged soldiers, three phases. A player who knows 0 A.D. finds their way at once.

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
