# Civilisation designs

One design per culture, built from its research dossier in
[../research/](../research/). This page holds what the designs share: the
roles, the common cores, the resources and the format of a design. The general
design is in [../DESIGN.md](../DESIGN.md).

## Scale

For orientation, a vanilla 0 A.D. civilisation has about 22 buildable
structures, 25 to 31 trainable entities and 80 to 90 technologies. A design
here tends to have somewhat fewer technologies (about 40 to 60) and as many
units and buildings as its culture justifies: a culture with little evidence
gets fewer distinct pieces rather than invented ones.

## Resources

| Resource | Engine code | Use |
|---|---|---|
| Food | `food` | units, fields, livestock |
| Wood | `wood` | buildings, bows, canoes |
| Stone | `stone` | monuments, stone buildings, querns, polished axes |
| Flint | `metal` (shown as "Flint") | weapons, elite units, advanced technologies |

Flint keeps the engine code `metal`, so 0 A.D.'s AI and interface work
unchanged. Its supplies have one subtype, `ore` (shown as Flint): a stone
that a civilisation's design needs apart (obsidian, chert) becomes a subtype
when that civilisation is built, with its own mines on the maps. Copper is not a resource: a culture
that had it gets it as technologies and units of its own.

## Roles

Each role exists because a mechanic needs it, and maps to a vanilla 0 A.D.
class so that the AI can read it. A culture fills a role its own way; it may
merge roles into one building, split one into several, or lack one and make up
for it elsewhere (each design says how).

| Role | Vanilla class | Usual content |
|---|---|---|
| Centre | `CivCentre` | trains workers and basic soldiers, receives every resource, roots territory |
| Housing | `House` | population |
| Food dropsite | `DropsiteFood` | |
| Wood, stone and flint dropsite | `DropsiteWood DropsiteStone DropsiteMetal` | |
| Crops | `Field` | the culture's own crops |
| Livestock | `Corral` | the culture's own animals |
| Military training | `Barracks` | basic soldiers, rank technologies |
| Craft | `Forge` | weapon and tool technologies |
| Worship | `Temple` | healers, rites |
| Exchange | `Market` | traders, barter |
| Defence | `Tower`, palisade, ditch | |
| Elite | `Fortress` | champions, heroes |
| Water | `Dock` | canoes, for cultures on water |
| Monument | `Wonder` | |

Units follow 0 A.D.'s roles, changed as [../DESIGN.md](../DESIGN.md) section
"Armies, work and technologies" sets out: workers, basic soldiers who work
only at the trade of their weapon (melee and ranged), champions who do not
work, heroes, healers, traders, boats, dogs, trainable domestic animals. There
is no cavalry and there are no siege engines: buildings fall to fire, to
blades on timber and to capture.

Each design lists its units and buildings with the vanilla template each one
derives from (`template_unit_infantry_melee_spearman`,
`template_structure_military_barracks`...) and its differences from it, so the
designs translate directly into templates.

## Phases

Three phases, as in 0 A.D.: the settlement grows within the culture's own
window, and phase 3 is the culture at its height. Each culture names its
phases and fills them from its dossier.

## Common cores

The cultures of one farming origin share part of their content. A core holds
only what every member had (by its dossier): a member that lacks an item does
not get it, and the core shrinks rather than spreads.

| Core | Members |
|---|---|
| Fertile Crescent → Europe | Çatal Höyük, Linear Pottery, Cardial, Cucuteni–Trypillia, Neolithic Orkney |
| Steppe | Yamnaya (with herding borrowed from the farmers' core) |
| China | Yangshao, Hemudu |
| Americas | Mississippian, Ancestral Puebloans |
| Pacific | Māori |
| Africa | Saharan pastoralists |

The content of each core is set in [cores.md](cores.md).

## Format of a design

A design is written in English, in `docs/civs/<culture>.md`, with these
sections:

1. **Identity**: how the civilisation plays and feels, in a paragraph; its
   strengths and weaknesses.
2. **Phases**: name and content of each phase.
3. **Start**: starting units and buildings.
4. **Buildings**: table with name, role and vanilla parent, phase, what it
   trains or researches, what sets it apart, and its basis (dossier section, or
   *hypothesis*).
5. **Units**: table with name, role and vanilla parent, weapon, phase, where it
   is trained, what sets it apart, basis.
6. **Technologies**: by building and phase, each with its effect and basis.
7. **Civilisation bonuses**: two to four, each from a trait of the culture.
8. **Heroes**: who they are (an archetype, or a known individual from a
   burial) and their effect.
9. **Wonder**.
10. **Missing roles**: roles the culture does not fill, and how it makes up for
    them.
11. **Common core**: what it takes from its core and what it adds or lacks.
12. **Anachronism check**: the dossier's absent technologies, each confirmed
    absent from the design.
13. **Hypotheses**: every element of the design that is not attested, with its
    reasoning.
14. **Art notes**: looks of each unit and building, from the dossier;
    existing models that can be reused.
15. **Open questions**.
