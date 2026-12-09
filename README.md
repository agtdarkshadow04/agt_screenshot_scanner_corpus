# AGT Screenshot Scanner corpus

No Man's Sky screenshots that test and train
[AGT Screenshot Scanner](https://github.com/agtdarkshadow04/agt_screenshot_scanner) (its `docs/PLAN.md` §10).

## Licence

The contributors captured these screenshots themselves and dedicate their own rights in them to the public domain
under [CC0 1.0 Universal](LICENSE); `corpus.json` records each contributor's permission and its date, and the
maintainer keeps the messages that gave it. The game's interface, artwork, fonts and text that the screenshots show
remain Hello Games' (No Man's Sky): CC0 does not cover them. Contributors' gamertags and in-game names appear in
some screens.

The screenshots carry no metadata beyond what an image needs (colour profile, gamma, resolution): capture IDs,
timestamps, comments, Exif and XMP were removed without changing a pixel. Strip new screenshots the same way
before committing them: `python3 -I tools/strip_metadata.py <file>...`.

A contributor can ask for their screenshots to be removed: they are deleted here and kept out of every model
trained afterwards. Copies others made and this repository's history still hold them.

## Layout

```text
<galaxy>/<system-id>/<screen-type>-<n>.<ext>
corpus.json
```

- `<galaxy>`: `hyades`, `eissentam`, `isdoraijung`.
- `<system-id>`: the system's name as the contributor's file named it, in lower case with hyphens. It is an
  identifier only: the name the game shows goes in the system's `expected.json`.
- `<screen-type>`: one of the types below. `<n>` counts the screenshots of that type in the system, from 1, in
  the order they were taken.

| Screen type | What it shows | For systems |
| --- | --- | --- |
| `exploration-guide` | Log → Exploration Guide: the system's star class, planets, lifeform, conflict and economy | Fallback (region, star class, lifeform) |
| `photo-mode` | Photo mode, with the portal glyphs and the galaxy name at the bottom left | Required, or `signal-booster` |
| `signal-booster` | A signal booster with the system's coordinates (they convert exactly to the glyphs) | Required, or `photo-mode` |
| `discoveries` | Discoveries → Visited Systems: the system's name, its planets and moons | Required |
| `analysis-visor` | The analysis visor pointed at the system (or a space station) | Recommended (discoverer and date) |
| `galaxy-map` | The galaxy map with one system selected: its name, region, star class, economy and conflict | Required |
| `trade-terminal` | A space station trade terminal or contraband agent ("System – …") | Not read; kept for later |
| `system-view` | The space station's system view ("THE … SYSTEM") | Not read; kept for later |

## `corpus.json`

One entry per screenshot: `path`, `originalName` (the contributor's file name), `galaxy`, `system`,
`screenType`, `contributor`, `setup`, `width`, `height`, `crop` (a part of a screen, not a whole capture) and `use`:
`test` and `train`; `train` only for crops, which the recognizer learns from but the reading pipeline is not tested
on; empty for screen types the scanner does not read. `setups` holds each setup (platform, resolution, HUD scale,
game version) and `contributors` when and how each contributor gave permission.

| Setup | Contributor | Screenshots |
| --- | --- | ---: |
| `pc-2560x1440` | agtdarkshadow04 | 874 |
| `pc-1920x1080` | fulgre | 135 |
| `pc-1920x1200` | animalcracker | 100 |
| `xbox-1920x1080` | animalcracker | 70 |

All use the default HUD scale. The game versions vary; the HUD and its values are the same across them.

Still to come: each system's `expected.json` (the values the scanner must read from each screenshot).
