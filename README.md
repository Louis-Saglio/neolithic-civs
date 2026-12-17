# Neolithic civilisations for 0 A.D.

A mod of [0 A.D.](https://play0ad.com) 0.28 that adds civilisations drawn from
Neolithic cultures of the whole world (Çatal Höyük, Linear Pottery, Yangshao,
Cahokia, Māori, and more), played against each other with 0 A.D.'s mechanics.
Each civilisation's units, buildings, technologies and looks come from what
archaeology knows of its culture.

Playable civilisations, against a human or against 0 A.D.'s AI:
**Linear Pottery** (central Europe, 5500–4900 BC), **Cucuteni–Trypillia**
(the forest-steppe between the Carpathians and the Dnieper, 4000–3600 BC),
house-builders of the largest settlements of their time, the **Yamnaya**
(Pontic–Caspian steppe, 3300–2600 BC), herders without fields who live from
their herds and wagons, and the **Cardial** (western Mediterranean,
5600–5000 BC), farmers who spread along the coasts by canoe. The others are
at the research and design stage. The buildings, people, livestock, voices,
music and tips are the mod's own (the Cardial canoes still show Linear Pottery's
dugout); the horse, wild animals and generic interface and sounds are 0 A.D.'s
(`docs/DEVELOPER_GUIDE.md`, "What is borrowed from 0 A.D.").

## Quick start

With 0 A.D. 0.28 installed:

```sh
tools/install.sh        # link mod/ into 0 A.D.'s user mod folder
tools/play.sh           # start 0 A.D. with the mod; Single player > Matches
tools/play.sh --quick   # straight into Linear Pottery against the AI
```

## Documentation

- [User guide](docs/USER_GUIDE.md): installing, starting a game, playing
  each civilisation.
- [Developer guide](docs/DEVELOPER_GUIDE.md): layout of the mod, tools,
  tests, the new code and the AI.
- [Changelog](CHANGELOG.md).
- [docs/DESIGN.md](docs/DESIGN.md): the general design;
  [docs/civs/](docs/civs/): one design per civilisation;
  [docs/research/](docs/research/): one research dossier per culture.

## License

[MIT](LICENSE). The music was generated with
[ACE Music](https://acemusic.ai) (`docs/sound/music.md`).
