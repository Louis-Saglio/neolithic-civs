# Common cores

What the cultures of one farming origin share, and the patterns that cross
origins. An item is in a core when every member's dossier attests it; an item
attested in all members but one is listed as *near-core*, and the member
without it does not get it (or gets it only as a marked hypothesis). The
designs keep their own names, numbers and looks for shared items: a core says
what exists, not how strong it is.

## Fertile Crescent → Europe

Members: [Çatal Höyük](catalhoyuk.md), [Linear Pottery](linear-pottery.md),
[Cardial](cardial.md), [Cucuteni–Trypillia](cucuteni-trypillia.md),
[Neolithic Orkney](orkney.md).

| Item | Notes |
|---|---|
| Barley field | the one cereal all five grew; Orkney grew barley only, the others wheats as well |
| Cattle | domestic at Çatal Höyük only from about 6500 BC, so it comes late there |
| Sheep | |
| Pottery | each culture its own style |
| Polished stone edge tool | an axe in four cultures, the shoe-last adze in Linear Pottery |
| Plant-fibre cloth | tree bast at Çatal Höyük, flax elsewhere; no spindle whorls or loom weights at Çatal Höyük or Orkney, so the shared technology does not name them |

Near-core:

| Item | Member without it |
|---|---|
| Bow | Çatal Höyük: arrow-shaped points but no bow (hypothesis there) |
| Saddle quern | Cardial: attested only at La Marmotta, an Italian Impressa site |
| Dog | Cucuteni–Trypillia and Orkney: not reported in the sources read |

Not shared: wheat (Orkney), goats (Orkney), pigs (Çatal Höyük), boats
(attested for Cardial and Orkney only), maces, obsidian, copper (Cucuteni–Trypillia
only, and native-copper ornaments at Çatal Höyük).

Shared absences: wheel, riding, sail, writing, sling (as attested equipment).

## China

Members: [Yangshao](yangshao.md), [Hemudu](hemudu.md).

| Item | Notes |
|---|---|
| Dog | Hemudu's only securely domestic animal |
| Deer hunting | the main game in both |
| Bone and antler arrowheads | the bow itself survives in neither |
| Hook and net fishing | |
| Nut gathering | hazelnut and chestnut; acorns and water chestnut |
| Storage pits | |
| Hand-built pottery | no fast wheel |
| Spindle whorls and plant-fibre cloth | |
| Polished stone axes and adzes | |

Not shared: pigs (only "possibly kept" at Hemudu, which gets few and late),
millet (Yangshao) and rice (Hemudu), pile dwellings (Hemudu), ditches and
pit-houses (Yangshao).

Shared absences: metal, wheel, draught animals, riding, sail, writing, sling.

## Americas

Members: [Mississippian](mississippian.md),
[Ancestral Puebloans](ancestral-puebloan.md).

| Item | Notes |
|---|---|
| Maize and squash fields | beans are not attested at Cahokia |
| Grinding maize on a stone slab with a hand stone | |
| Dog | the only domestic animal they share |
| Bow | the main weapon of both |
| Deer hunting | |
| Porters on foot | no pack animal, no wheel |
| Marine shell as a long-distance prestige good | |

Not shared: beans, turkeys, irrigation, roads (Puebloan); copper working,
canoes and fishing, earthen mounds, chunkey (Mississippian).

Shared absences: wheel, pack and draught animals, sling, smelted metal,
writing.

## Single-member cores

[Yamnaya](yamnaya.md) (steppe), [Māori](maori.md) (Pacific) and the
[Saharan pastoralists](saharan-pastoralists.md) (Africa) are alone in their
origin. Their cores take shape when a second culture of the same origin joins;
the designs list candidates in their section 11 (for the Pacific: taro and
yam gardens, gourds, the dog alone, the stone adze, canoes, earth ovens; for
Africa: cattle with sheep and goats, dairying, managed wild grasses, a cattle
ritual monument).

## Patterns across origins

Some mechanics recur across origins without being a core:

- **Herds with dairying** (a pen whose animals give food without being
  slaughtered): Yamnaya, Linear Pottery, Orkney, Saharan pastoralists. Each
  design damps it differently (pen counts, animals per pen, late milk
  technologies); a shared rule would make the four comparable.
- **The house that does more than house people.** Houses are also food
  dropsites in six designs (Çatal Höyük, Cardial, Cucuteni–Trypillia, Linear
  Pottery, Mississippian, and Yangshao from phase 3), and three designs have no
  barracks (Linear Pottery, Orkney, Ancestral Puebloans), their houses or
  centres training the army instead.
- **Buildings in neutral territory**: flint, obsidian or timber camps,
  forager camps, rock shelters and herd camps in seven designs.
- **Ditches and earthworks** in place of towers and stone walls in most
  designs.

Each of these is attested in its culture, but repeated across half the
civilisations they blurred the differences between them. They are reserved
for the cultures where they are the identity:

- **Houses as food dropsites**: Çatal Höyük (the house is the only
  institution), Cucuteni–Trypillia (the house as granary, later burnt) and
  Linear Pottery (the longhouse with its grain loft). The other
  civilisations have a granary or another food dropsite of their own.
- **Building in neutral territory**: Saharan pastoralists (mobility), Cardial
  (seaborne pioneers) and Çatal Höyük (obsidian expeditions). The other
  civilisations build their camps in their own territory.

## Engine questions

Points the designs rely on that need new code or checking before building.
Gameplay code is JavaScript (see [../DESIGN.md](../DESIGN.md#code)); AI
problems are solved in the AI.

- **The AI's barracks check.** Petra launches early attacks only once it owns a
  building of class `Barracks` (`ai/petra/attackManager.js`). For the
  civilisations without a barracks, the mod's copy of Petra counts whatever
  trains their soldiers.
- **Entity limits** change only with the presence of entities
  (`LimitChangers` in `components/EntityLimits.js`), not with technologies:
  a limit that grows by phase needs a small component, or a phase building.
- **A cow that gives milk and meat**, rites that consume units (feasts,
  sacrifices), technologies that remove a unit from a training list, gardens
  that wear out: new JavaScript components.
- **Shore fishing**: vanilla fish are reached by boats; land gatherers need
  fish placed within reach of the shore, or a new resource.
- **Capturable livestock**: limited to the templates of the civilisations that
  use it.
- **Houses as dropsites, house upgrades, buildings outside territory**: data
  only; how the AI uses them is checked in self-play and fixed in the AI.
