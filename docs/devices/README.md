# Device guides: how to use Live 12's stock devices

One file per device: what it is for, every control by the name Live's API gives it, starting values by role, and the
traps. `live_device_guide(device, role=None)` returns a file (or one role's recipe from it); `live_device_guide()`
lists the devices covered. Written 29.11.2026, after a session where Arpeggiator and Erosion were set by guesswork:
"if you don't have basic understanding of plugins and how to use them it's not going to work" (Marc).

## Where the facts come from

- **Parameter names**: `_sources/live12_params.json`. Two sources, both from Live 12 itself:
  - `banks`: Live 12's own control-surface bank map (`MIDI Remote Scripts/ableton/v3/control_surface/default_bank_definitions.pyc`
    in the app bundle). Every name there is a name the API uses. It holds the main controls, not all of them.
  - `read`: parameters read from Marc's open set through this MCP (`live_track`, November 2026), with the raw range,
    whether Live calls the parameter quantized, its menu items, and a value Live showed.
  - `names`: further names from Live 12's remote-script name table (`_Generic/device_parameters.pyc`), names only.
  A control name in none of them is marked UNCONFIRMED in the guide. Read a device with `live_track` before relying on one.
- **What a control does**: the Live 12 Reference Manual, cited by chapter URL in each file.
- **Pro settings**: the project's checked lessons (`dj learn find <device>`, run from the macwhite repo), each with its
  source and time stamp. These are on-screen settings from producers' sessions, not rules.

## How to set a control (all devices)

- Pass the value **as Live shows it**, as a string: `"180 ms"`, `"1/16"`, `"-6 dB"`, `"Swing 16"`, `"On"`.
  A bare number is Live's raw value (often 0..1), which is rarely what the display says. 29.11.2026: Erosion
  `Filter Width` given as the number `0.3` became `0.82` on the display; `"0.30"` set it right.
- Some menus are **not quantized** in Live's API: their raw value is an index and only the display says what it means
  (Arpeggiator `Synced Rate` raw 0..13 shows `1/128`..; `Ret. Interval` 0..14; Simpler `L Sync Rate` 0..21,
  `Ve Retrig` 0..14). `live_set` matches the shown text (ignoring spaces and case) against every step of such
  a parameter (since 29.11.2026), so `"1/16"` works, and a fraction that is no step is refused with the steps. Before
  that fix, `"1/16"` became `1/128` and `"2"` became `3/4`.
- Live's own spelling wins: the Arpeggiator's `Tranpose Mode` and `Tranpose Key` are missing an "s" in the API.
- Menu items are listed in index order: the first item is the parameter's min (usually 0).

## The template

```
# <Device as Live names it>
Class: `<class_name>` · <instrument | MIDI effect | audio effect> · Live 12
Also: <other names it answers to, optional>
Manual: <chapter URL>

## What it is for
## Controls            (grouped by section: | API name | What it does | Range / values | Start at |)
## Recipes by role     (### <role> per role that makes sense for this device; bullets of `Param`: `shown value`)
## Pro settings seen   (from dj learn find, each with its citation)
## Pitfalls
## Sources
```

Roles, as `### <role>` headings: `stab`, `pad`, `chord-chop`, `arp`, `lead`, `bass-top`, `dub-throw`, `texture`, `build`
(plus `drums`, `vocal`, `bus`, `master` where a device is for those). `live_device_guide(device, role)` returns the
section under that heading.

## Coverage

Thorough: Simpler, Sampler, Drum Rack, Arpeggiator, Random, Velocity, Chord, Note Length, Scale, Pitch, Note Echo,
Auto Filter, EQ Eight, Saturator, Roar. The rest are shorter: the controls that matter and the recipes.
