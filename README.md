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

Screenshots are published as they are, with any player names the game shows, and once added they are final:
they are not removed.

## Layout

```text
<galaxy>/<system-id>/<screen-type>-<n>.<ext>
corpus.json
```

- `<galaxy>`: `hyades`, `eissentam`, `isdoraijung`, `odyalutai`.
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
`test` and `train`; `train` only for crops and for galaxy maps that show another system, which the recognizer learns
from but the reading pipeline is not tested on; empty for screen types the scanner does not read. `setups` holds each setup (platform, resolution, HUD scale,
game version, and the visor's `dateFormat` once known, such as `M/D/YYYY`) and `contributors` the galaxies each contributor's screenshots come from and when and how they gave permission.

| Setup | Contributor | Screenshots |
| --- | --- | ---: |
| `pc-2560x1440` | agtdarkshadow04 | 874 |
| `pc-1920x1080` | fulgre | 135 |
| `pc-1920x1200` | animalcracker | 100 |
| `xbox-1920x1080` | animalcracker | 70 |

All use the default HUD scale. The game versions vary; the HUD and its values are the same across them.

## `expected.json`

Each system's folder holds an `expected.json`: what the scanner must read from each screenshot, and the system's
record. A screenshot lists only the fields its screen type is a source of (the app's `docs/PLAN.md` §4), as the
screenshot shows them. `python3 tools/check_expected.py` checks every file (CI runs it).

- `system`: the record, filled from the system's own screenshots by the plan's precedence. The name is the
  current one (after any rename): the newest name any screenshot shows whole, from the galaxy map when the
  discoveries page shows only an older name or scrolls the new one. It is left out when no screenshot shows the
  current name whole.
- `status` (in `system`): `abandoned` or `uncharted`, left out for a normal system. An Abandoned system's map
  shows the race as "Korvax (Abandoned)" (`dominantLifeform` is the race), an Uncharted system's has no Race or
  Conflict row. Both show the sell and buy percentages but no economy, wealth or conflict, so those are absent.
- `screenshots`: one entry for every screenshot the corpus test uses (`use` includes `test`), by file name:
  - the fields read from it, in the values below;
  - `selected` (galaxy maps only): `current` (Current Location) or `visited` (Visited);
  - `unreadable`: fields the screen should show but that are cut off or overlapped here; the scanner must leave
    them empty, not guess;
  - `note`: why a value differs from the record (an old name, a scrolling header), for people only.
- **Galaxy maps:** a map counts for a system only when its panel shows that system, as "(Current Location)" or
  "(Visited)". A map that shows another system has no entry, and its `use` in `corpus.json` is `["train"]`.

| Field | Value |
| --- | --- |
| `name`, `region`, `discoverer` | Text exactly as shown |
| `galaxy` | The galaxy's name without "Galaxy" (`Hyades`) |
| `portalAddress` | 12 hex digits, planet index first, as captured (`10C5F3545C3E`) |
| `coordinates` | The booster's `XXXX:YYYY:ZZZZ:SSSS`, without its letter prefix |
| `stellarClass` | As shown (`G0f`, `M1pf`) |
| `dominantLifeform` | `Gek`, `Korvax`, `Vy'keen` or `None` (the guide's "The Vy'keen" is `Vy'keen`) |
| `economy`, `wealth`, `conflict` | The galaxy map's words (`Mining`, `Flourishing`, `Stable`) |
| `sellPercent`, `buyPercent` | Numbers (`43.1`, `-15.0`) |
| `water`, `dissonant` | `true` when the galaxy map's distance line shows Water or Dissonant, `false` when it is readable without |
| `coreDistanceLy` | The light-years under the galaxy map's galaxy, an integer, from the system's own map. Approximate: it follows the map's view |
| `planets`, `moons`, `planetNames`, `moonNames` | From the discoveries page |
| `discoveredAt` | The visor's date and time as ISO 8601 without a time zone (`2026-06-18T02:55`), read in the setup's `dateFormat` (`corpus.json`) |

