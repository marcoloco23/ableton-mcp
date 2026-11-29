# Analog
Class: `UltraAnalog` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#analog

## What it is for
A modelled two-oscillator subtractive synth (made with Applied Acoustics Systems): two oscillators and a noise
source, two multimode filters, two amps, an envelope per filter and per amp, two LFOs, vibrato, unison and glide.
No wavetables, no aliasing. In house: warm basslines and subs (Palms Trax-style two-layer bass), Juno-like pads,
saw/pulse leads, simple arps, filtered stabs, LFO-driven risers. Its routing is simple to see, which is why
producers use it to explain synthesis.

## Controls

Names in plain backticks are in Live 12's bank map (`banks` in `_sources/live12_params.json`). No `read` exists for
Analog yet, so **ranges and display formats are from the manual or from lesson screenshots, not from the API**.
Names marked (names) are in that file's `names` list: Live 12's own remote-script parameter-name table, names
only. Check a range or display with `live_track` before relying on it.

### Oscillators (OSC1 shown; OSC2 the same)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `OSC1 On/Off` (names) | Oscillator on/off | Off / On | On |
| `OSC1 Shape` | Waveform | sine, sawtooth, rectangular, white noise (manual; exact item spelling UNCONFIRMED) | saw |
| `OSC1 Octave` | Octave transpose | whole octaves (range UNCONFIRMED) | `0` |
| `OSC1 Semi` | Semitone transpose | semitones (range UNCONFIRMED) | `0 st` |
| `OSC1 Detune` (names), `OSC2 Detune` | Fine tune in cents | up to ±300 cents (manual); a lesson frame shows `0.11` | `0.00` |
| `OSC1 Level` | Oscillator level | dB (lesson frames show `0.0 dB`) | `0.0 dB` |
| `OSC1 Balance` | Send to Filter 1 vs Filter 2 (the F1/F2 slider) | top = F1 only, centre = both (format UNCONFIRMED) | all to F1 |
| `OSC1 PW` (names) | Pulse width, rectangular only; 100 % = square | % | |
| `O1 PW < LFO` (names) | LFO to pulse width (needs that LFO on) | | |
| `OSC1 Mode` (names) | Sub or Sync | Sub / Sync (manual) | Sub |
| `O1 Sub/Sync` (names) | Sub level (octave below; square on saw/rect, sine on sine) or sync ratio | % | |
| `O1 Keytrack` (names) | Key scaling; 100 % = normal tuning, 0 % = fixed pitch | % | 100 % |
| `OSC1 < LFO` (names) | LFO to pitch (vibrato) | | 0 |
| `PEG1 Amount`, `PEG1 Time` (names) | Pitch envelope: start pitch and glide time to final pitch | | |

### Noise
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Noise On/Off` | Noise on/off | Off / On | Off |
| `Noise Level` | Noise level | dB | `-12 dB` when used |
| `Noise Color` | Noise's own -6 dB/oct low-pass; higher = brighter | Hz (a lesson frame shows `682 Hz`) | |
| `Noise Balance` (names) | Send to F1 vs F2 | | |

### Filters (F1 shown; F2 the same unless noted)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `F1 On/Off` | Filter on/off | Off / On | On |
| `F1 Type` | Filter type | 2nd/4th order low-pass, band-pass, notch, high-pass, formant (manual). Lesson frames show `LP24`, `LP12`; other spellings UNCONFIRMED | `LP24` |
| `F1 Freq` | Cutoff | Hz (frames show `290`, `22.0k`; API text UNCONFIRMED) | `800 Hz` |
| `F1 Resonance` | Resonance; in formant mode cycles vowels | % (frames show `0 %`) | `20 %` |
| `F1 Freq < Env` | Filter envelope to cutoff | number (a frame shows `4.00`) | `2.00` |
| `F1 Freq < LFO` | LFO to cutoff | number | `0.00` |
| `F1 Res < LFO` | LFO to resonance | number (Dilby automates `0.7` to about `2`) | `0.00` |
| Drive | Saturation after the filter: Off, three Sym, Asym modes (manual) | (name UNCONFIRMED) | Off |
| To F2 | How much of F1's output feeds F2 (F1 only) | (name UNCONFIRMED) | |
| Follow | F2 cutoff follows F1; F2's knob becomes an offset (F2 only) | (name UNCONFIRMED) | |
| `F2 Type`, `F2 Freq`, `F2 Resonance`, `F2 Freq < Env`, `F2 Freq < LFO`, `F2 Res < LFO`, `F2 On/Off` | Filter 2 | as F1 | |

### Envelopes (filter `FEG1`/`FEG2`, amp `AEG1`/`AEG2`)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `FEG1 Attack` / `AEG1 Attack` | Attack | ms (frame: `5 ms`) | `1 ms` |
| `FEG1 Decay` / `AEG1 Decay` | Decay | ms (frame: `626 ms`) | `400 ms` |
| `FEG1 Sustain` / `AEG1 Sustain` | Sustain level | 0..1 shown as a number (frame: `0.50`) | `0.50` |
| `FEG1 Rel` / `AEG1 Rel` | Release (note the API spells "Rel") | ms (frame: `250 ms`) | `200 ms` |
| `AEG1 S Time` (names) | Sustain level falls while held; lower = faster | | max (off) |
| `AEG1 A < Vel`, `AEG1 < Vel` (names) | Velocity to attack time / to envelope level | | |
| Slope, Legato, Free, Loop (Off, AD-R, ADR-R, ADS-R) | Envelope shape and loop modes (manual); Free = trigger mode | (names UNCONFIRMED) | Off |

### Amps
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `AMP1 On/Off` (names) | Amp on/off | Off / On | On |
| `AMP1 Level` | Amp level | dB (default patch shows `-18 dB`) | `-12 dB` |
| `AMP1 Pan` | Pan | | centre |
| `AMP1 < LFO` (names) | LFO to level (tremolo) | | 0 |

### LFOs
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO1 On/Off` (names) | LFO on/off; LFO mod amounts elsewhere are disabled while it is off | Off / On | Off |
| `LFO1 Shape` | Wave | sine, triangle, rectangle, two noise types (stepped, smooth) (manual; spelling UNCONFIRMED) | sine |
| `LFO1 Speed` | Rate in Hz | Hz (frame: `0.9 Hz`) | |
| `LFO1 Sync` (names), `LFO1 SncRate` (names) | Hz vs tempo switch, and the synced rate | | |
| `LFO1 PW`, `LFO1 Delay`, `LFO1 Fade In`, `LFO1 Phase` (names) | Width (tri/rect), delay, attack, offset | | |

### Global
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Volume` | Output | dB (Juno pad frame: `-20 dB`) | `-12 dB` |
| `Unison On/Off` | Unison stack | Off / On | Off |
| `Unison Detune` | Detune between stacked voices | (frame shows `45.31`; format UNCONFIRMED) | |
| `Unison Delay` (names) | Lag before each stacked voice | | |
| Unison Voices | 2 or 4 (manual) | (name UNCONFIRMED) | 2 |
| `Vib On/Off` | Vibrato on/off | Off / On | Off |
| `Vib Amount` | Vibrato depth | % (frame: `70 %`) | |
| `Vib Speed` (names) | Vibrato rate | Hz (frame: `5.3 Hz`) | |
| `Glide On/Off`, `Glide Time`, `Glide Mode`, `Glide Legato` (names) | Glide; Mode Const / Prop | | Off |
| `Voices` (names) | Polyphony; Priority High / Low / Last (manual) | | |
| `PB Range`, `Key Stretch`, `Key Error` (names) | Pitch bend, stretch tuning, random tuning error | | |
| Quick Routing | Four buttons: parallel, split, F1 only, serial (manual) | not a parameter (UNCONFIRMED) | |

## Recipes by role

### bass-top
Palms Trax-style: two Analog chains in one Instrument Rack, main bass and sub (Julien Earle). Main bass:
- `OSC1 Shape`: saw
- `OSC1 Octave`: `-1`
- `OSC2 Shape`: rectangular
- `OSC2 Octave`: `-1`
- `OSC2 Detune`: `0.08`
- `F1 Type`: `LP24`
- `F1 Freq`: `500 Hz`
- `F1 Resonance`: `25 %`
- `F1 Freq < Env`: `2.50`
- `FEG1 Attack`: `1 ms`
- `FEG1 Decay`: `250 ms`
- `FEG1 Sustain`: `0.20`
- `AEG1 Attack`: `1 ms`
- `AEG1 Sustain`: `0.80`
- `AEG1 Rel`: `60 ms`
Why: the filter envelope gives each note a "wow" at the start that cuts through; the slight OSC2 detune adds width
inside the rack without stereo. Move `F1 Freq` and `F1 Freq < Env` first. The sub chain: one sine, `F1 Type` `LP12`,
`F1 Freq` `200 Hz`, `AEG1 Rel` `40 ms`. Values are mine; the lesson shows only the two-chain layout.

### pad
Djoko's "JUNO PAD" (values from the frame):
- `OSC1 Level`: `0.0 dB`
- `OSC1 Octave`: `0`
- `OSC2 Level`: `0.0 dB`
- `OSC2 Octave`: `-1`
- `OSC2 Detune`: `0.11`
- `Noise On/Off`: On, `Noise Level`: `0.0 dB`, `Noise Color`: `682 Hz`
- `F1 Type`: `LP24`
- `F1 Freq`: `290 Hz`
- `F1 Resonance`: `0 %`
- `F2 Type`: `LP12`, `F2 Freq`: `22.0 kHz`
- `FEG1 Attack`: `5 ms`, `FEG1 Decay`: `626 ms`, `FEG1 Sustain`: `0.50`, `FEG1 Rel`: `250 ms`
- `F1 Freq < Env`: `4.00`
- `AMP1 Level`: `-18 dB`, `AMP2 Level`: `-18 dB`
- `Volume`: `-20 dB`
- `Vib On/Off`: On, `Vib Amount`: `70 %`
- `Unison On/Off`: On
Why: octave-down detuned second oscillator plus vibrato and unison is the Juno ensemble trick. Move `F1 Freq` first;
slow `AEG1 Attack` (`300 ms`) if it should swell rather than pluck.

### lead
Palms Trax-style lead (Julien Earle): saw plus pulse an octave down, no filter:
- `OSC1 Shape`: saw, `OSC1 Octave`: `0`, `OSC1 Level`: `0.0 dB`
- `OSC2 Shape`: rectangular, `OSC2 Octave`: `-1`, `OSC2 Level`: `0.0 dB`
- `F1 On/Off`: Off
- `Glide On/Off` (names): On
Why: the octave-down pulse fattens the saw without muddying it. If it is too bright in the mix, turn the filter on
at `LP12` `4.00 kHz` rather than lowering level.

### arp
Point Blank's Disclosure "Latch" arp, built from the default patch (Osc1 saw, `F1 Type` `LP24` at `22.0 kHz`,
`F1 Resonance` `0 %`, `AMP1 Level` `-18 dB`). Then:
- `F1 Freq`: `1.50 kHz`
- `F1 Freq < Env`: `3.00`
- `FEG1 Decay`: `180 ms`
- `FEG1 Sustain`: `0.00`
- `AEG1 Decay`: `250 ms`
- `AEG1 Sustain`: `0.30`
- `AEG1 Rel`: `120 ms`
Why: a short filter envelope makes each arp note pluck; the amp sustain keeps fast arps from gating. Values after
the default are mine. Put an Arpeggiator before it (see `arpeggiator.md`).

### stab
- `OSC1 Shape`: saw, `OSC2 Shape`: saw, `OSC2 Detune`: `0.10`
- `F1 Type`: `LP24`, `F1 Freq`: `700 Hz`, `F1 Resonance`: `30 %`
- `F1 Freq < Env`: `4.00`
- `FEG1 Attack`: `1 ms`, `FEG1 Decay`: `200 ms`, `FEG1 Sustain`: `0.00`
- `AEG1 Attack`: `1 ms`, `AEG1 Decay`: `300 ms`, `AEG1 Sustain`: `0.00`, `AEG1 Rel`: `80 ms`
Why: classic filtered saw chord stab; play chords. Move `FEG1 Decay` first (snap), then `F1 Resonance`.

### build
Dilby's pitch/noise riser: LFO 1 on Filter 1 resonance, amount automated up:
- `LFO1 On/Off` (names): On
- `LFO1 Speed`: `0.9 Hz`
- `F1 Freq < LFO`: `0.00`
- `F1 Res < LFO`: automate `0.70` rising to about `2.00` over the build
- `Noise On/Off`: On (for a noise riser) and automate `F1 Freq` up
Why: the resonance wobble speeds the ear up without changing tempo. Any synth works; Analog's interface just shows it clearly (Dilby).

## Pro settings seen
- Earle Palms Trax 08:07–08:17 (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C23 bass = two Analog layers, main and sub, in one rack, chains 0.0 dB and -0.2 dB)
- Earle Palms Trax 02:02–02:10 (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C4 lead: Osc1 saw Octave 0 0.0 dB; Osc2 pulse Octave -1 0.0 dB; no filter lit)
- Djoko Breakbeat 1:14:51–1:15:10 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C8 JUNO PAD: Osc2 Octave -1 Detune 0.11; Noise Color 682 Hz; Fil1 LP24 290 Hz Reso 0 %; Fil2 LP12 22.0k Follow; FEG A 5 ms D 626 ms S 0.50 R 250 ms Env 4.00; Amp1/2 -18 dB; Volume -20 dB; Vib 70 % 5.3 Hz; Uni on Detune 45.31; Gli 50 %)
- Point Blank Latch 21:54–22:17 (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C34 arp built from the default patch: Osc1 saw, Fil1 LP24 22.0k, Reso 0 %, Amp1 -18 dB)
- Dilby Transitions 19:21–19:38 (dilby-create-transition-effects-for-your-tracks-white-noise C55 LFO1 on, F1 Res < LFO 0.7 rising to about 2, Freq Mod LFO1 0.00, LFO1 Rate 0.9 Hz)
- Dilby Transitions 17:50–17:59 (dilby-create-transition-effects-for-your-tracks-white-noise C50 any synth works for the pitch riser; Analog is just simple to show)
- Butler Analog 00:15–00:20 (dojo-music-sound-design-with-ableton-s-analog-josh-butler C2 Analog's Global tab has Quick Routing diagrams to change routing)
- Point Blank Latch 07:43–07:59 (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C10 one of Disclosure's sounds made in Analog; values not legible)

## Pitfalls
- No `read` exists for this class yet: the display formats above come from lesson screenshots. Read the device
  with `live_track` first and pass values the way it shows them.
- The API spells release `Rel` (`AEG1 Rel`, `FEG1 Rel`), not "Release".
- Menus (`OSC1 Shape`, `F1 Type`, `LFO1 Shape`) take the shown item text. Their exact spellings are UNCONFIRMED;
  a miss lists what exists.
- LFO modulation amounts (`F1 Freq < LFO`, pitch, PW) do nothing while that LFO is off.
- `OSC1 PW` (names) only matters on the rectangular shape. The sub oscillator is disabled on white noise.
- `OSC1 Balance` / `OSC2 Balance`: if an oscillator is sent to Filter 2 while F2 or AMP2 is off, it goes silent.
  Use the Quick Routing buttons in Live (or check `AMP2 On/Off`) when an oscillator "disappears".
- F2 `Follow` on: F2's `F2 Freq` becomes an offset from F1, not an absolute cutoff.
- Unison and many voices cost CPU (modelled oscillators). Freeze or bounce dense pads.
- Unison and detune widen the sound but are not mono-safe in the sub range; keep the sub chain plain.

## Sources
- Live 12 Reference Manual, Analog: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#analog
- `_sources/live12_params.json` → `UltraAnalog` (`banks` only)
- Live 12 remote-script parameter-name table (`names` in `live12_params.json`, marked (names)), read 29.11.2026
- `dj learn find Analog`, `"Ableton Analog"` (macwhite repo), citations above
