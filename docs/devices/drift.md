# Drift
Class: `Drift` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#drift (31.3 Drift)

## What it is for

A light, two-oscillator subtractive synth with an analog feel: a "Drift" control detunes each voice slightly,
two low-pass filter types, a high-pass, two envelopes (Env 2 can cycle like an LFO), one LFO, a three-slot mod
matrix. Very low CPU, MPE-capable. Good for house stabs, chord keys, plucks, warm pads and the mid layer of a bass.
Live's own "Chord Key Stabs" rack is built on it.

Names below are from `Drift.banks` (confirmed). There is no `read` entry: **no shown value format is confirmed**.
Read the device with `live_track` once and copy its formats before setting values.

## Controls

### Oscillators and mixer

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Osc 1 Wave` | Osc 1 waveform | Sine, Triangle, Shark Tooth, Saturated, Saw, Pulse, Rectangle (manual; API spelling and order UNCONFIRMED) | Saw |
| `Osc 1 Shape` | changes harmonics, like pulse width; acts differently per wave | % | 0-40 % |
| `Osc 1 Oct` | Osc 1 octave | octaves | 0 |
| `Osc 1 Shape Mod Amt` | amount of the Shape mod source; can move Shape even at Shape 0 | -100 to 100 % | 0 % |
| Osc 1 Shape Mod Source (name UNCONFIRMED) | Env 1, Env 2/Cyc, LFO, Key, Velocity, Modwheel, Pressure, Slide | | |
| `Osc 2 Wave` | Osc 2 waveform | Sine, Triangle, Saturated, Saw, Rectangle (manual) | Saw |
| `Osc 2 Oct` | Osc 2 octave | octaves | 0 or -1 |
| `Osc 2 Detune` | Osc 2 tuning (the manual says semitones; shown format UNCONFIRMED) | | small offset for width |
| `Osc 1 Gain`, `Osc 2 Gain` | oscillator levels into the filter. Above -6.0 dB the first saturation stage engages, above 0.0 dB the second | dB | -6.0 dB |
| `Noise Gain` | white noise level | dB | off / low |
| Osc 1 / Osc 2 / Noise on switches, filter-processing arrows, R (retrigger) (names UNCONFIRMED) | arrows off = that source bypasses the filter; R resets oscillator phase each note | | R on for plucks and bass |
| `Pitch Mod Amt 1`, `Pitch Mod Amt 2` | two pitch mod slots for both oscillators (sources: names UNCONFIRMED). LFO in Ratio mode on pitch gives FM | -100 to 100 % | 0 % |

### Filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LP Type` | Type I (12 dB/oct, DFM-1, more drive) or Type II (24 dB/oct, MS2, soft-clipped resonance) | items UNCONFIRMED | II for clean bass, I for grit |
| `LP Freq` | low-pass cutoff | Hz | |
| `LP Res` | low-pass resonance | | |
| `HP Freq` | high-pass cutoff | Hz | low |
| Key (name UNCONFIRMED) | cutoff follows the note | 0.00-1.00 | 0.50 |
| `LP Mod Src 1`, `LP Mod Src 2` | cutoff mod sources: Env 1, Env 2 / Cyc, LFO, Key, Velocity, Modwheel, Pressure, Slide | menu (API items UNCONFIRMED) | Env 2, Velocity |
| `LP Mod Amt 1`, `LP Mod Amt 2` | their amounts | -100 to 100 % | |

### Envelopes, LFO, mod matrix

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Env 1 Attack`, `Env 1 Decay`, `Env 1 Sustain`, `Env 1 Release` | amplitude envelope | times, level | |
| `Env 2 Attack`, `Env 2 Decay`, `Env 2 Sustain`, `Env 2 Release` | mod envelope (not on amplitude); route it as a source | | |
| Env 2 / Cycling switch (name UNCONFIRMED; `Cyc Env Mode` may be it or the time mode) | turns Env 2 into a cycling envelope that restarts each note | | |
| `Cyc Env Tilt`, `Cyc Env Hold`, `Cyc Env Rate` | cycling envelope midpoint, time at top, rate | | |
| `Cyc Env Mode` | most likely the time mode Rate / Ratio / Time / Sync (UNCONFIRMED) | | |
| `LFO Wave` | Sine, Triangle, Saw Up, Saw Down, Square, Sample & Hold, Wander, Linear Envelope, Exponential Envelope (manual) | | Sine |
| `LFO Mode` | most likely the time mode Rate / Ratio / Time / Sync (UNCONFIRMED) | | Sync |
| `LFO Freq` | LFO rate (whether the synced rate is this parameter or another: UNCONFIRMED) | | |
| `LFO Amount` | LFO depth | | |
| `LFO Mod Amt` | amount of the LFO's own mod source | | |
| LFO R (retrigger) (name UNCONFIRMED) | phase reset per note | | |
| Mod slots 1-3 source / destination / amount (names UNCONFIRMED) | sources as above; destinations Osc 1 Gain, Osc 1 Shape, Osc 2 Gain, Osc 2 Detune, Noise Gain, LP Frequency, LP Resonance, HP Frequency, LFO Rate, Cyc Env Rate, Main Volume | -100 to 100 % | |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Voice Mode` | Poly (1 voice/note), Mono (4 voices on one note, by Thickness), Stereo (2 panned voices/note), Unison (4 detuned voices/note) | items UNCONFIRMED | Poly |
| `Voice Count` | max voices; polyphony depends on mode (32 voices: Poly 32 notes, Stereo 16, Unison 8) | | 8-16 |
| Mono Thickness / Stereo Spread / Unison Strength (names UNCONFIRMED) | the active mode's amount | | |
| Legato (name UNCONFIRMED) | Mono only: new notes do not restart envelopes | | |
| `Glide Time` | slide time between overlapping (legato) notes | | 0 |
| `Drift` | per-voice random pitch and cutoff offsets; more = more out of tune | % | 10-30 % |
| `Transpose` | global pitch | -48 to 48 st | 0 |
| `Vel > Vol` | velocity to volume | | 30-50 % |
| `Volume` | output | dB | |
| Note PB, PB Range (names UNCONFIRMED) | per-note pitch bend on/off, bend range | | |

## Recipes by role

Shown formats are UNCONFIRMED for Drift (no `read`): the values are in the units the manual gives. Read the device
with `live_track` and copy its formats; for menus pass the item text Live lists. Items written as Env 2, LFO,
Velocity are the manual's source names.

### stab
A short chord stab with a bright attack (Live's "Chord Key Stabs" rack: Drift with the cutoff high and some resonance).
- `Osc 1 Wave`: `Saw`
- `Osc 2 Wave`: `Saw`
- `Osc 2 Detune`: `0.10 st`
- `LP Type`: `II`
- `LP Freq`: `3.86 kHz`
- `LP Res`: `48 %`
- `Env 1 Attack`: `0.00 ms`
- `Env 1 Decay`: `250 ms`
- `Env 1 Sustain`: `0 %`
- `Env 1 Release`: `150 ms`
- `LP Mod Src 1`: `Env 2`
- `LP Mod Amt 1`: `40 %`
- `Env 2 Decay`: `200 ms`
- `Env 2 Sustain`: `0 %`
- `Vel > Vol`: `40 %`
- `Drift`: `20 %`
Why: two saws, filter snap from Env 2, the Drift detune keeps repeats from sounding identical. Move `LP Freq` and
`Env 2 Decay` first. Add Echo and a short Reverb after it, as in Chord Key Stabs.

### pad
A warm, slowly moving pad.
- `Voice Mode`: `Stereo`
- `Osc 1 Wave`: `Saw`
- `Osc 2 Wave`: `Triangle`
- `Osc 2 Oct`: `-1`
- `LP Freq`: `1.20 kHz`
- `LP Res`: `10 %`
- `Env 1 Attack`: `600 ms`
- `Env 1 Sustain`: `80 %`
- `Env 1 Release`: `1.80 s`
- `LFO Wave`: `Sine`
- `LFO Mode`: `Sync`
- `LFO Freq`: `2 bars` (synced step spelling UNCONFIRMED)
- `LP Mod Src 2`: `LFO`
- `LP Mod Amt 2`: `15 %`
- `Drift`: `35 %`
Why: slow attack, wide stereo voices, filter breathing over two bars. Move `Env 1 Attack` and `LP Freq` first.

### bass-top
The plucked mid layer above a separate sub.
- `Voice Mode`: `Mono`
- `Osc 1 Wave`: `Saturated`
- `Osc 2 Oct`: `-1`
- `Osc 2 Gain`: `-12.0 dB`
- `LP Type`: `II`
- `LP Freq`: `400 Hz`
- `LP Res`: `30 %`
- `LP Mod Src 1`: `Env 2`
- `LP Mod Amt 1`: `45 %`
- `Env 2 Decay`: `180 ms`
- `Env 2 Sustain`: `0 %`
- `Env 1 Decay`: `300 ms`
- `Env 1 Sustain`: `40 %`
- `Env 1 Release`: `60.0 ms`
- `HP Freq`: `90 Hz`
- `Drift`: `5 %`
Why: Saturated "works well for bass sounds" (manual) and gives harmonics a sub lacks; the high-pass leaves the lows
to the sub; low Drift keeps it in tune with the sub. Hiroko Yamamura's riff is the dark version: cutoff `204 Hz`,
resonance high (0.748 raw), then Roar, a short Echo and Utility Bass Mono at 120 Hz. Move `LP Freq` and
`Env 2 Decay` first.

### lead
A simple mono lead with glide.
- `Voice Mode`: `Mono`
- `Osc 1 Wave`: `Pulse`
- `Osc 1 Shape`: `30 %`
- `Glide Time`: `60.0 ms`
- `LP Freq`: `2.50 kHz`
- `Pitch Mod Amt 1`: `2 %` (its source set to LFO; source name UNCONFIRMED)
Why: glide on overlapping notes (turn Legato on in the UI if notes should not restart), a touch of vibrato. Move
`Glide Time` first.

### arp
For an Arpeggiator in front: short, percussive notes.
- `Osc 1 Wave`: `Saw`
- `Env 1 Attack`: `0.00 ms`
- `Env 1 Decay`: `150 ms`
- `Env 1 Sustain`: `0 %`
- `Env 1 Release`: `80.0 ms`
- `LP Freq`: `1.50 kHz`
- `LP Mod Src 1`: `Velocity`
- `LP Mod Amt 1`: `30 %`
Why: each step is a pluck, velocity opens the filter so accents speak; turn the mixer's R (retrigger) on so every
step starts at the same phase. Move `Env 1 Decay` first.

### texture
Noise and the cycling envelope for a moving background.
- `Osc 1 Gain`: `-inf dB`
- `Osc 2 Gain`: `-inf dB`
- `Noise Gain`: `-12.0 dB`
- `LP Freq`: `2.00 kHz`
- `LP Res`: `50 %`
- `Cyc Env Rate`: `0.20 Hz` (with Env 2 switched to the cycling envelope in the UI)
- `LP Mod Src 1`: `Env 2 / Cyc`
- `LP Mod Amt 1`: `40 %`
- `HP Freq`: `300 Hz`
Why: resonant filtered noise that sweeps by itself. Move `LP Res` and `Cyc Env Rate` first.

## Pro settings seen

- Hiroko Weight T1 bar 17 (als-hiroko-yamamura-the-weight-of-it C11 the riff: a low, resonant Drift filter, Filter_Frequency 204 Hz, Filter_Resonance 0.748, then Roar (Stage2 Shaper Amount 0.325), a short Echo (Feedback 0.118), a little Reverb (DecayTime 1150 ms, MixDirect 0.165), a limiter, Utility Bass Mono on at 120 Hz, Width 0.681). Values are .als names and raw values: in the API they are `LP Freq` and `LP Res`.
- Hiroko Weight T1 bar 17 (als-hiroko-yamamura-the-weight-of-it C10 the riff is generated, not drawn: SQ Sequencer → Pitch −12 → Chord adding +1 and +6 semitones → Drift; printed to audio).
- Hiroko Weight T4 bar 1 (als-hiroko-yamamura-the-weight-of-it C14 the chord stabs come from Live's "Chord Key Stabs" rack (a Chords MIDI rack, Note Length, Drift, EQ, Reverb) driven by SQ Sequencer, plus an Echo (Feedback 0.321); Drift Filter_Frequency 3.86 kHz, Filter_Resonance 0.481; printed to audio).

No Mochakk, Kolter or Baker hit names Drift.

## Pitfalls

- **.als names are not API names.** Lessons from .als files say `Filter_Frequency`, `Filter_Resonance`; the API says
  `LP Freq`, `LP Res`. Never pass .als names to `live_set`.
- **The parameter `Drift` has the device's name.** The path is `"KEYS / Drift / Drift"`.
- **Oscillator gain drives the filter.** Above -6.0 dB the first saturation stage engages; above 0.0 dB the second. A
  "louder" oscillator also changes the tone. Use `Volume` for level.
- **Filter-processing arrows off** send that source past the filter: cutoff moves do nothing to it.
- **Mod amounts do nothing without a source** (and the reverse). Check both `LP Mod Src 1` and `LP Mod Amt 1`.
- **Shape Mod moves the shape even at `Osc 1 Shape` 0.**
- **Voice Mode changes polyphony:** at 32 voices, Unison gives only 8 notes, Stereo 16. Big chords in Unison with a
  low `Voice Count` steal notes. Mono chokes the previous note.
- **Legato and Glide work only on overlapping notes.** Glide with gaps between notes does nothing.
- **Menu parameters (`Osc 1 Wave`, `LP Type`, `Voice Mode`, `LFO Wave`, mod sources):** item spellings are from the
  manual, not a read. Read them first; pass the shown text, not an index.
- **The Global bank has an empty slot** between `Voice Mode` and `Voice Count`: a control the bank map leaves out.
- **Drift adds random detune per voice.** For a bass that must stay in tune with the sub, keep `Drift` low.
- **MPE:** with Note PB on, an MPE controller bends each note. Not an issue with a normal keyboard.

## Sources

- Live 12 Reference Manual, 31.3 Drift: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#drift
- Parameter names: `_sources/live12_params.json` → `Drift.banks` (no `read`).
- Project lessons: `dj learn find Drift`, `"Ableton Drift"`, `"Drift synth"`, `"Drift chord stab rack"` (macwhite repo,
  29.11.2026); most "drift" hits are about the word, not the device, and were left out.
