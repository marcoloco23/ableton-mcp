# Wavetable
Class: `InstrumentVector` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#wavetable (31.13 Wavetable)

## What it is for

Two wavetable oscillators (each with an effect: FM, Classic, Modern), a sub oscillator, two filters (Serial, Parallel
or Split), three envelopes, two LFOs and a drag-and-drop mod matrix, plus unison modes. It does house basses (a
square or saw two octaves down), pads (Kolter: "great for pads", unison Shimmer on), stabs and moving textures.

Parameter names are from `InstrumentVector.banks` and `read` (read from Marc's set, so the shown formats below are
confirmed). Several important settings are **not device parameters** but Live Object Model properties of the
Wavetable device (see "Settings outside the parameters").

## Controls

### Oscillators 1 and 2 (`Osc 2 …` the same)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Osc 1 On` | oscillator on/off | `Off`, `On` | On |
| `Osc 1 Transp` | coarse tune ("Semi") | shown `7 st` | `0 st`; `-24 st` for a bass played around C3 |
| `Osc 1 Detune` | fine tune | shown `0 ct` | `0 ct` |
| `Osc 1 Pos` | position in the wavetable (e.g. Basic Shapes: sine at 0 %, square at 100 %, saw around 68-70 % in the sessions seen) | shown `0.0 %` | |
| `Osc 1 Effect 1`, `Osc 1 Effect 2` | the two controls of the osc effect: FM = Amt, Tune (±50 % = one octave, ±100 % = two); Classic = PW, Sync; Modern = Warp, Fold. Values stay when the effect type changes | shown `0.0 %` | `0.0 %` |
| `Osc 1 Pan` | pan | shown `C` | `C` |
| `Osc 1 Gain` | level | shown `-6.0 dB` | `-6.0 dB` |

Wavetable category and table, effect type, linear/polar view and Raw mode: see "Settings outside the parameters".
A WAV or AIFF dropped on the display becomes a wavetable.

### Sub oscillator

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Sub On` | sub on/off | shown `On` | Off unless the patch is the only bass |
| `Sub Gain` | level | shown `-10 dB` | |
| `Sub Tone` | 0 % = pure sine; up adds harmonics | shown `20 %` | `0 %` for a clean sub |
| `Sub Transpose` | the Octave switch: down one or two octaves. Shown `0`; the other items (likely `-1`, `-2`) UNCONFIRMED | | `0` |

### Filters 1 and 2 (`Flt 2 …` the same)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Flt 1 On` | filter on/off | shown `On` | |
| `Flt 1 Type` | Lowpass, Highpass, Bandpass, Notch, Morph (manual; shown `Lowpass`, `Highpass`; other spellings UNCONFIRMED) | | `Lowpass` |
| `Flt 1 Slope` | 12 or 24 dB. **Shown as `12` / `24`, no unit** | | `24` |
| `Flt 1 LP/HP` | the **circuit** for low/high-pass: Clean, OSR, MS2, SMP, PRD (shown `Clean`) | | `Clean` |
| `Flt 1 BP/NO/MO` | the circuit for band-pass, notch, morph: Clean, OSR (shown `Clean`) | | `Clean` |
| `Flt 1 Freq` | cutoff | shown `100 Hz` | |
| `Flt 1 Res` | resonance | shown `36 %` | |
| `Flt 1 Drive` | drive into the filter; only LP/HP/BP with a non-Clean circuit | shown `0.00 dB` | |
| `Flt 1 Morph` | Morph type only: LP → BP → HP → notch → LP | shown `0 lp/bp` | |

Routing (Serial, Parallel, Split): see "Settings outside the parameters". Split: Osc 1 → Filter 1, Osc 2 → Filter 2,
sub split between them; a filter that is off lets its oscillator through.

### Envelopes

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Amp Attack`, `Amp Decay`, `Amp Release` | amp envelope times | shown `0.00 ms`, `2.00 s`, `450 ms` | |
| `Amp Sustain` | amp sustain level (multiplicative) | shown `-inf dB` | |
| `Amp A Slope`, `Amp D Slope`, `Amp R Slope` | segment curves | shown `0.0 %`, `50 %` | |
| `Amp Loop Mode` | None (hold sustain), Trigger (all segments once, ignores note length), Loop (loops the whole envelope) | shown `None` | `None` |
| `Env 2 Attack`, `Env 2 Decay`, `Env 2 Sustain`, `Env 2 Release` | mod envelope 2 (does nothing until routed in the matrix) | shown `0.00 ms`, `550 ms`, `0.0 %`, `60.0 ms` | |
| `Env 2 Initial`, `Env 2 Peak`, `Env 2 Final` | start, peak and end values | shown `0.0 %`, `100 %`, `0.0 %` | |
| `Env 2 A Slope`, `Env 2 D Slope`, `Env 2 R Slope` | curves | | |
| `Env 2 Loop Mode` | None, Trigger, Loop | shown `Trigger` | |
| `Env 3 …` | same set as Env 2 | | |

### LFOs (`LFO 2 …` the same)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO 1 Wave` | Sine, Triangle, Saw, Square, Random (manual; shown `Sine`) | | `Sine` |
| `LFO 1 Morph` | the Shape slider: reshapes the chosen wave | shown `0.0 %` | |
| `LFO 1 Sync` | **the free/synced switch**, shown `Free` (the other item UNCONFIRMED) | | |
| `LFO 1 Synced` | **the synced rate**, shown `1/8` | | |
| `LFO 1 Freq` | free rate | shown `1.00 Hz` | |
| `LFO 1 Amount` | depth (multiplicative) | shown `100 %` | |
| `LFO 1 Offset` | start phase (not modulatable) | shown `0.0°` | |
| `LFO 1 Attack` | fade-in after note on | shown `0.00 ms` | |
| `LFO 1 Retrig On` | restart phase on each note | shown `On` | |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Transpose` | global pitch | shown `0 st` | |
| `Volume` | output (multiplicative) | shown `-4.6 dB` | `-9.0 dB` (seen in pro sessions) |
| `Glide` | glide time; Mono only | shown `0.00 ms` | |
| `Unison Amount` | unison intensity; meaning depends on the unison mode | shown `0.0 %` | `30 %` |
| `Time` | scales all modulator times: negative faster, positive slower | shown `0.0 %` | `0.0 %` |
| `Global Mod Amount` | overall amount of all matrix modulation (multiplicative; the manual's "Amount") | shown `100 %` | `100 %` |

### Settings outside the parameters (Live Object Model, `live_lom`)

These do not appear among Wavetable's parameters in Marc's set. They are properties of the Wavetable device in the
Live Object Model (Max LOM reference, WavetableDevice). Set them with `live_lom` on the device path, e.g.
`tracks[PAD].devices[Wavetable].unison_mode` = `2`.

| LOM property | Values |
|---|---|
| `unison_mode` | 0 None, 1 Classic, 2 Shimmer, 3 Noise, 4 Phase Sync, 5 Position Spread, 6 Random Note |
| `unison_voice_count` | number of unison voices (range not documented) |
| `mono_poly` | 0 Mono, 1 Poly |
| `poly_voices` | polyphony (value list not documented: read it first) |
| `filter_routing` | 0 Serial, 1 Parallel, 2 Split |
| `oscillator_1_effect_mode`, `oscillator_2_effect_mode` | 0 None, 1 FM, 2 Classic, 3 Modern |
| `oscillator_wavetable_categories` | list of category names (read only) |
| `oscillator_1_wavetable_category`, `oscillator_2_wavetable_category` | the category, as an index into that list (type not documented) |
| `oscillator_1_wavetables`, `oscillator_2_wavetables` | the tables in the current category (read only) |
| `oscillator_1_wavetable_index`, `oscillator_2_wavetable_index` | the table, as an index into that list |
| matrix: `get_modulation_value(target, source)`, `set_modulation_value(target, source, …)`, `add_parameter_to_modulation_matrix(param)`, `visible_modulation_target_names` | the mod matrix; `set_modulation_value`'s amount argument is not shown in the reference (UNCONFIRMED) |

Unison modes (manual): Classic = even detune, alternating pan; Shimmer = random pitch jitter, a reverb-like shimmer;
Noise = faster jitter, breathy; Phase Sync = Classic with phases synced at note start (sweeping phaser); Position
Spread = voices spread over the table; Random Note = positions and detune randomised per note.

## Recipes by role

### pad
Kolter's setting: Wavetable "a bit boring" with unison off, so Shimmer on; a longer attack.
- `unison_mode` (LOM): `2` (Shimmer)
- `unison_voice_count` (LOM): `3`
- `Unison Amount`: `30 %`
- `poly_voices` (LOM): 8 voices (read the value list first)
- `Volume`: `-9.0 dB`
- `Osc 1 Pos`: `40.0 %`
- `Amp Attack`: `400 ms`
- `Amp Sustain`: `-3.0 dB`
- `Amp Release`: `1.50 s`
- `Flt 1 Type`: `Lowpass`
- `Flt 1 Freq`: `1.20 kHz`
- `Flt 1 Res`: `15 %`
Why: Shimmer adds movement and width, the attack keeps it behind the drums. Fade it in by automating `Amp Attack`
from long to short, not the fader (Eluize EMDR). Move `Amp Attack` and `Flt 1 Freq` first.

### bass-top
Danny Snowden's plucky saw layer, "that might go well with a sub".
- `Osc 1 Pos`: `70.0 %` (Basic Shapes, saw)
- `Osc 1 Transp`: `-24 st`
- `Flt 1 LP/HP`: `Clean`
- `Flt 1 Slope`: `12`
- `Flt 1 Freq`: `238 Hz`
- `Flt 1 Res`: `70 %`
- `Env 2 Attack`: `0.00 ms`
- `Env 2 Decay`: `228 ms`
- `Env 2 Sustain`: `0.0 %`
- `Env 2 Release`: `333 ms`
- `Sub On`: `Off`
Why: the filter envelope plucks a low saw; Env 2 must be routed to `Flt 1 Freq` in the matrix (check it is). The moody
"tech" variant: `Osc 1 Pos` `100.0 %` (square), `Flt 1 Freq` `74.9 Hz`, `Flt 1 Res` `29 %`. Move `Flt 1 Freq` and
`Env 2 Decay` first.

### stab
A short, bright chord hit.
- `Osc 1 Pos`: `70.0 %`
- `Osc 2 On`: `On`
- `Osc 2 Detune`: `8 ct`
- `Amp Attack`: `0.00 ms`
- `Amp Decay`: `300 ms`
- `Amp Sustain`: `-inf dB`
- `Amp Release`: `150 ms`
- `Flt 1 Freq`: `2.00 kHz`
- `Flt 1 Res`: `25 %`
- `Env 2 Decay`: `200 ms`
- `Env 2 Sustain`: `0.0 %`
- `unison_mode` (LOM): `1` (Classic)
- `Unison Amount`: `20 %`
Why: decays to nothing, the filter snaps on the hit (Env 2 → `Flt 1 Freq` in the matrix), slight detune for width.
Move `Amp Decay` and `Flt 1 Freq` first.

### lead
- `mono_poly` (LOM): `0` (Mono)
- `Glide`: `60.0 ms`
- `Osc 1 Pos`: `100.0 %`
- `oscillator_1_effect_mode` (LOM): `2` (Classic)
- `Osc 1 Effect 1`: `30.0 %` (PW)
- `Flt 1 Freq`: `3.00 kHz`
- `LFO 1 Attack`: `300 ms`
Why: mono glide, pulse width for a hollow tone; route LFO 1 to pitch lightly in the matrix for late vibrato. Move
`Glide` first.

### arp
For an Arpeggiator in front.
- `Amp Attack`: `0.00 ms`
- `Amp Decay`: `180 ms`
- `Amp Sustain`: `-inf dB`
- `Amp Release`: `80.0 ms`
- `Flt 1 Freq`: `1.50 kHz`
- `LFO 1 Sync`: synced (item text UNCONFIRMED; the other item is `Free`)
- `LFO 1 Synced`: `1/16`
Why: short plucks; LFO 1 on `Osc 1 Pos` (matrix) at 1/16 moves the timbre step by step. Move `Amp Decay` first.

### texture
- `unison_mode` (LOM): `3` (Noise)
- `unison_voice_count` (LOM): `4`
- `Unison Amount`: `50 %`
- `Osc 1 Pos`: `50.0 %`
- `LFO 1 Freq`: `0.10 Hz`
- `Flt 1 Type`: `Bandpass`
- `Flt 1 Freq`: `1.50 kHz`
- `Volume`: `-18.0 dB`
Why: breathy unison and a very slow LFO on `Osc 1 Pos` (matrix) make a moving bed. Move the level first.

## Pro settings seen

- Kolter Dive 2 30:08–30:18 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C27 Wavetable with unison off is "a bit boring"; turn Shimmer on: Unison Shimmer, Voices 3, Amount 30 %, Poly 8, Volume −9.0 dB).
- Kolter Dive 2 30:00–30:04 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C26 Wavetable is great for pads, and pads usually have a longer attack; the attack value is not given, the Amp envelope still read A 1.00 ms before he spoke).
- Eluize EMDR T3 bars 49–56, 105–107 (als-eluize-emdr-fin-mix C14 the pad fades in by its attack, not its fader: the amp attack is automated from 9.35 at bar 49 down to 0.35 at 55.3.66, and from 4.6 at bar 105 to 0.296 at 106.3; notes A2, B2, C3 held about 8 beats in a 32-beat loop; preset "Replicant Sunset"). Values are .als values, unit UNCONFIRMED.
- SSC Wavetable 01:28–01:48 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C1 dropped in, Wavetable gives a sine (Basics / Basic Shapes, position 0.0 %); first move: "minus 24" so C3 plays a low bass; Filter 1 Clean 12 at 20.5 kHz).
- SSC Wavetable 08:53 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C14 the looping line: Osc 1 position 68 % (saw), Semi -24 st; Filter 1 Clean 12, 171 Hz, Res 42 %; Amp A 0.00 ms, D 600 ms, S -6.0 dB, R 94.1 ms; Volume -9.0 dB).
- SSC Wavetable 17:19–17:36 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C31 a plucky mid-range saw layer "that might go well with a sub": Osc 1 70 %, Semi -24 st; Filter 1 238 Hz, Res 70 %; Env 2 A 0.00 ms, D 228 ms, S 0.0 %, R 333 ms; EQ Eight band 1 35.9 Hz).
- SSC Wavetable 21:13–21:27 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C35 a moodier, more pumping tech bass: Osc 1 square (100 %), Semi -24 st; Filter 1 74.9 Hz, Res 29 %; Env 2 A 0.00 ms, D 228 ms, S 0.0 %, R 333 ms; EQ Eight band 1 10.0 Hz).
- SSC Wavetable 27:20–27:27 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C48 random tables on oscillator 2: Basics / Sync Digital, position 95 %, Semi -24 st, effect None; Filter 1 88.3 Hz, Res 43 %; Env 2 D 375 ms, R 30.8 ms). And at 28:29 (C52) Collection / Amber at 23 %.
- SSC Wavetable 07:12–07:18 (super-serious-coaching-super-serious-coaching-wavetable-w-danny-snowden C12 the bass chain: Wavetable → EQ Eight → Drum Buss (Drive 20 %, Soft, Damp 9.20 kHz, Dry/Wet 9.4 %) → CLA Vocals → Kickstart 2 (1/4, sync, mix 100 %); patch Filter 1 390 Hz, Res 42 %, Filter 2 off, Env 2 D 294 ms, R 600 ms).

## Pitfalls

- **Unison mode and voices, Poly/Mono, polyphony, filter routing, osc effect type and the wavetable choice are not
  parameters.** `live_set` cannot reach them; use `live_lom` on the device's LOM properties (integers). Read them back.
- **`Unison Amount` does nothing with unison mode None.**
- **Env 2, Env 3 and the LFOs do nothing until routed in the matrix**, and `Global Mod Amount` at `0 %` silences all
  matrix modulation. Whether the init patch routes Env 2 anywhere: UNCONFIRMED; read the matrix
  (`visible_modulation_target_names`, `get_modulation_value`).
- **`LFO 1 Sync` is the switch, `LFO 1 Synced` the rate.** Easy to swap.
- **`Flt 1 LP/HP` is the circuit, not the type.** The type is `Flt 1 Type`.
- **`Flt 1 Slope` shows `12` / `24` with no unit**; pass exactly that.
- **Drive appears only with a non-Clean circuit** (and LP/HP/BP).
- **`Time` scales every modulator time** (envelopes and LFOs). A non-zero `Time` changes every envelope at once.
- **`Amp Sustain`, `Volume`, `LFO Amount` and `Unison Amount` are multiplicative** (manual): modulation scales them.
- **.als names are not API names:** `Voice_Modulators_AmpEnvelope_Times_Attack` in a lesson is `Amp Attack` here.
- **Osc tuning is relative to `Transpose`.** Marc's set showed `Osc 1 Transp` `7 st` and `Osc 2 Transp` `19 st`: a
  preset's interval, not a default. Read before assuming 0.
- **Sub follows the played note and `Transpose`**, not the oscillators' `Transp`.
- **CPU:** unison voices multiply the load. Hi-Quality mode (context menu, off by default since 11.1) costs up to 25 %
  more; older presets may load with it on.

## Sources

- Live 12 Reference Manual, 31.13 Wavetable: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#wavetable
  (31.13.2 Oscillators, 31.13.3 Sub Oscillator, 31.13.4 Filters, 31.13.5 Matrix Tab, 31.13.6 Mod Sources Tab,
  31.13.8 Global and Unison Controls, 31.13.9 Hi-Quality Mode).
- Max Live Object Model, WavetableDevice: https://docs.cycling74.com/apiref/lom/wavetabledevice/
- Parameter names and shown values: `_sources/live12_params.json` → `InstrumentVector.banks` and `.read`.
- Project lessons: `dj learn find Wavetable`, `"Wavetable unison"`, `"Wavetable pad"`, `"Wavetable bass Sub"` (macwhite
  repo, 29.11.2026).
