# Jeb's GA Checklist: cockpit panel data

Public data for the 3D cockpit view in Jeb's GA Checklist (Orchestr Aerospace). The app downloads these files on
demand (they are not part of the app bundle) and builds a simplified cockpit from primitive shapes, then highlights
the control each checklist step refers to.

- `manifest.json`: version + panel list with SHA-256 of each file (the app verifies the hash after download).
- `panels/<id>.json`: one simplified panel layout per aircraft family (schema below).
- `tools/gen_panels.py`: generator for all layouts (edit there, then run `python3 tools/gen_panels.py panels` and
  `python3 tools/make_manifest.py`).

CDN: `https://cdn.jsdelivr.net/gh/wonmor/ga-checklist-data@main/manifest.json` and
`https://cdn.jsdelivr.net/gh/wonmor/ga-checklist-data@main/panels/<id>.json`.

Panels: `c172s` (four-seat high-wing trainer, analogue), `c182t` (four-seat high-wing, two-screen glass),
`c152` (two-seat high-wing trainer), `pa28` (four-seat low-wing trainer), `pa28r` (low-wing retractable),
`pa44` (light twin), `sr2x` (composite low-wing glass panel with side sticks).

Layouts are drawn from public panel photos for reference only, with no copied textures, photos or third-party
models. Simplified and approximate: not a substitute for the real aircraft, its placards or its approved POH/AFM.
Not affiliated with or endorsed by any aircraft manufacturer. Model and type names are used only to describe
which aircraft a layout is meant for.

## Panel schema
Units metres. x right, y up, panel face plane z = 0, the pilot looks along -z (things nearer the pilot have
positive z). x = 0 is the cabin centreline; the left-seat pilot sits near x = -0.32.
- `boards[]`: `{id, x, y, w, h, z, tilt (degrees about x), color}` flat panels (main, glareshield, pedestal, console).
- `controls[]`: `{id, kind, label, x, y, z, w, h, d}` centre + size. `id` = control id used by checklist items.
  `kind`: gauge, screen, switch, knob, lever, handle, yoke, stick, pedal, wheel, button, light, placard.
  Optional `color` (black/red/blue/white), `group: ["L","R"]` + `dx` (twin pair drawn twice, centres x -/+ dx/2),
  `parent` (a highlight region drawn on top of that screen, e.g. the airspeed tape on the PFD).

Licence: the JSON data in this repository is CC BY 4.0, Orchestr Aerospace Inc.
