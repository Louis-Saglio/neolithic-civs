# Changelog

## Unreleased

### Added

- Linear Pottery, the first playable civilisation: Founders' longhouse,
  Longhouses that grow in three stages (housing, byre, grain loft and
  trainer), Daughter hamlets, Cattle pen with cows from Phase 1, ditch and
  palisade with Screened gates, Great longhouse, Ritual enclosure as wonder;
  Women, Herd dog, Adze-men, Bowmen, Elders, Exchange carriers, Dugout canoe,
  three champions and three heroes; its technologies, bonuses and team bonus.
  Two cows replace the starting chickens on random maps.
- Flint, the resource that takes the place of metal, with its own icons and
  cursors.
- An AI that plays Linear Pottery: 0 A.D.'s Petra with the changes the
  civilisation needs (no Barracks, growing houses, cattle, flint hamlets,
  ditches, the dog as scout).

### Changed

- Longhouses modelled anew at the scale of the units (Blender scripts in
  `tools/blender/`): the three stages of the Longhouse, the Founders'
  longhouse, the Daughter hamlet and the Great longhouse, each with its
  foundation and a burnt ruin left when it is destroyed. The Founders'
  longhouse is a full longhouse beside its yard (storage pits, oven,
  woodstack, flint, a small pen), 27 × 33 m instead of 14 × 46 m; the
  Daughter hamlet has a palisaded yard (20 × 22 m).
- 0 A.D.'s own civilisations are hidden from game setup and from random
  civilisation choice; scenario maps that use them still load.

### Fixed

- Rally points of Linear Pottery: the flag model was missing (an error on
  every rally point).
- Women, Bowmen and Adze-men mining Flint, chert, obsidian, radiolarite or
  ruins now play the mining animation.
- The structure tree lists the Ditch and palisade technologies once, not
  once per wall piece.
- Foundations match their building: each longhouse gets a frame of its own
  length, and Storage pits, Carpentry yard and Timber-lined well a small
  foundation instead of 0 A.D.'s farmstead or storehouse one.
