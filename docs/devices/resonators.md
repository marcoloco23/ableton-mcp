# Resonators
Class: `Resonator` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#resonators

## What it is for
Five parallel tuned resonators after an input filter. Anything with energy across the spectrum (hats, shakers,
noise, claps, a drum loop, a vocal) comes out ringing at the pitches you set, so the device turns rhythm into a
chord. In house: chords "played" by the hats or a noise bed, a tuned ring on claps or a send for dub throws,
transition swells ("works wonders for transitions", Zdrewe). Tune it to the track's key or it will clash.

## Controls

All names below are in Live 12's bank map (`banks` in `_sources/live12_params.json`). No `read` exists for this class:
display formats are UNCONFIRMED unless the manual gives the range. Read with `live_track` first.

### Input filter
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter On` | Input filter on/off | Off / On | On |
| `Filter Type` | Low-pass, band-pass, high-pass, notch (manual; item text UNCONFIRMED) | | high-pass |
| `Frequency` | **Input filter cutoff, not the pitch** | Hz | `300 Hz` (high-pass) |

### Global
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Mode` | A = more realistic; B = interesting with a low Resonator I note (manual; item text UNCONFIRMED) | A / B | A |
| `Decay` | Ring time after input; low notes ring longer | UNCONFIRMED | short-medium |
| `Const` | Same decay for all pitches | Off / On | Off |
| `Color` | Brightness of the result | UNCONFIRMED | middle |
| `Width` | Wet only: 0 % sums II-V to mono | % (manual) | `50 %` |
| `Output` | Level of the resonated signal (manual: "Gain") | dB | `0 dB` |
| `Dry/Wet` | Mix | 0..100 % | `30 %` on an insert, `100 %` on a return |

### Resonators
I takes left+right input, **II and IV take only the left channel, III and V only the right**.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `I On` | Resonator I on/off (off saves CPU; does not affect II-V) | Off / On | On |
| `I Note` | Root pitch for all five | C-1 .. C5 in semitones; scale degrees with scale awareness (manual) | the track's root |
| `I Tune` | Resonator I fine tune (cents) | UNCONFIRMED | `0` |
| `I Gain` | Resonator I level | UNCONFIRMED | |
| `II On` .. `V On` | On/off | Off / On | |
| `II Pitch` .. `V Pitch` | Interval from I Note | ±24 st, or ±21 scale degrees when scale aware (manual) | chord tones |
| `II Tune` .. `V Tune` | Fine tune (cents) | UNCONFIRMED | `0` |
| `II Gain` .. `V Gain` | Levels | UNCONFIRMED | |
| Scale awareness toggle | Tune in the clip scale (I in octave 2, others relative) | (name UNCONFIRMED) | |

## Recipes by role
Intervals in semitones: minor third 3, fifth 7, minor seventh 10, octave 12, ninth 14. Live names notes with
C3 = middle C (MIDI 60), so `A1` is 110 Hz and `A2` 220 Hz. The examples use A minor; shift `I Note` to your key.

### drums
Chords on hats / shaker / noise (minor 9, spread across the stereo field):
- `Filter On`: On
- `Filter Type`: high-pass
- `Frequency`: `400 Hz`
- `Mode`: A
- `I Note`: `A2`
- `II Pitch`: `3 st` (C, left)
- `III Pitch`: `7 st` (E, right)
- `IV Pitch`: `10 st` (G, left)
- `V Pitch`: `14 st` (B, right)
- `Decay`: short (~25 % of range)
- `Color`: middle
- `Width`: `60 %`
- `Dry/Wet`: `30 %`
Why: the hats keep their groove but now "play" Am9 in time. Shown format of `II Pitch` (`3 st` vs `+3 st`) is
UNCONFIRMED. Move `Decay` first (tick to pad), then `Dry/Wet`. Automate `I Note` with the chord changes, or use
two clips of automation.

### dub-throw
A tuned ring for clap / rim throws, on a return track:
- `Dry/Wet`: `100 %`
- `Filter Type`: band-pass, `Frequency`: `1.50 kHz`
- `I Note`: `A2`, `II Pitch`: `7 st`, `III Pitch`: `12 st`, `IV On`: Off, `V On`: Off
- `Decay`: medium-long
- `Const`: On
Why: root-fifth-octave rings in key under any chord. Automate the send only on the hits you want, then a Delay
or Echo after Resonators on the same return. Move `Decay` first.

### texture
A pad from a noise bed or room tone:
- Input: a quiet noise loop or vinyl crackle on the track
- `Mode`: B
- `I Note`: `A1`
- `II Pitch`: `7 st`, `III Pitch`: `12 st`, `IV Pitch`: `15 st`, `V Pitch`: `19 st`
- `Decay`: long (~80 % of range)
- `Color`: low (dark)
- `Width`: `100 %`
- `Dry/Wet`: `100 %`
Why: noise excites every resonator all the time, so it sustains like a pad. Low-cut the result at about 150 Hz so it
stays out of the bass.

### build
Transition swell (Zdrewe: "works wonders for transitions"; he warns against overusing it):
- On a drum or FX bus during the last 4-8 bars before the drop
- `I Note`: the root, the others root/fifth/octave
- automate `Dry/Wet` `0 %` to `60 %` and `Decay` short to long across the build, back to `0 %` on the downbeat
Why: the groove gradually turns into a ringing chord, then snaps back dry at the drop. Values are a start; he gives none.

## Pro settings seen
- Zdrewe Transitions 04:07–04:14 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C17 Resonators "works wonders for transitions"; he won't abuse it; no values shown)
- The other `dj learn find Resonators` hits are about Spectral Resonator (a different device, class `Transmute`; see its own guide).

## Pitfalls
- `Frequency` is the **input filter**, not the pitch. Pitch is `I Note` plus `II Pitch` .. `V Pitch`.
- Resonator I sets the root for all; II-V are relative. Changing `I Note` moves the whole chord.
- II and IV only hear the left input, III and V the right. A mono source is fine; a hard-panned source leaves some silent.
  `Width` `0 %` sums II-V to mono.
- Low notes ring longer than high ones unless `Const` is On; a low `I Note` with long `Decay` turns to mud and builds up level.
- Untuned to the track key it clashes immediately. Read the song's key (`live_overview`) first.
- `Output` is the wet level; with `Dry/Wet` at `0 %` it does nothing.
- Ringing can spike level: put a limiter or compressor after it on a return.
- Turning resonators off saves CPU; turning off I does not mute II-V.

## Sources
- Live 12 Reference Manual, Resonators: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#resonators
- `_sources/live12_params.json` → `Resonator` (`banks` only)
- `dj learn find Resonators`, `"Ableton Resonators"` (macwhite repo), citations above
