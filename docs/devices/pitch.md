# Pitch
Class: `MidiPitcher` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#pitch

## What it is for

Pitch transposes incoming notes, in semitones or (Live 12, Use Current Scale) in scale degrees, and can block, fold or
limit notes outside a range. In house: an octave layer from a copy of the bass or chord MIDI, a key change of a whole
part without editing the clip, keeping a generated line inside one register, or moving a pattern to another pad of a
Drum Rack.

## Controls

All names below were read from Marc's set (`read` in `_sources/live12_params.json`); `Pitch`, `Range`, `Lowest` are
also in the bank map. Raw ranges were not recorded; ranges are from the manual. Mode item names are from the manual
(spelling of `Block` confirmed by a shown value; `Fold`, `Limit` and the index order UNCONFIRMED).

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Pitch` | Transposition in semitones. | ±128 st (manual), shown `+12 st` | `0 st` |
| `Pitch Scale Degrees` | Transposition in scale degrees when `Use Current Scale` is On. | ±30 sd (manual), shown `0 sd` | `0 sd` |
| `Use Current Scale` | Title-bar toggle: transpose by degrees of the clip's scale (in key). | `Off`, `On` | `Off` |
| `Step Width` | Distance of the Step Up / Step Down buttons. | 1..48 st (manual), shown `12 st` | `12 st` |
| `Step Width Scale Degrees` | Same, in scale degrees. | 1..30 sd (manual), shown `7 sd` | `7 sd` |
| Step Up / Step Down (names UNCONFIRMED) | Buttons that add / subtract `Step Width` to `Pitch`; mappable. | buttons | |
| `Lowest` | Bottom of the allowed note range. | note, shown `C-2` | `C-2` |
| `Range` | Size of the allowed range above `Lowest`. | st, shown `+127 st` | `+127 st` |
| `Mode` | What happens to notes outside the range: `Block` (dropped, the LED flashes), `Fold` (transposed into the range), `Limit` (clamped to the lowest / highest note). | shown `Block` (default; Live's files store 0 for it) | `Block` |

Live 12 factory presets: "+ 12", "+ 24", "- 12" (Core Library/Devices/MIDI Effects/Pitch): plain octave shifts, full
range, Block.

## Recipes by role

### bass-top
On a duplicate of the bass track (same MIDI, different sound):
- `Pitch`: `+12 st`
- `Mode`: `Block`

Why: an octave-up copy of the bassline for a top / mid layer that small speakers hear. Following the original MIDI,
it can never drift out of step with the bass.

### stab
- `Use Current Scale`: `On`
- `Pitch Scale Degrees`: `+2 sd`

Why: a copy of a stab line moved up two scale degrees gives a parallel third (major or minor as the key dictates):
in-key harmony from one MIDI clip. Try `+4 sd` (a fifth in most scales).

### lead
- `Lowest`: `C3`
- `Range`: `+24 st`
- `Mode`: `Fold`

Why: generated or played notes outside C3..B4 fold back inside, so a random or arp-driven lead stays in one register
and out of the bass's way.

### build
- `Pitch`: `0 st`, automated to `+12 st` on the last bar of the build
- `Mode`: `Block`

Why: the whole part jumps an octave at the end of the build without a second clip. Automate it in whole-semitone steps
on bar lines.

### drums
- `Pitch`: `+1 st`

Why: in front of a Drum Rack, the pattern moves to the next pad up: swap which sample plays a hat pattern (closed to
open, one shaker to another) without editing the clip. Automate it for an A/B between two pads.

### texture
- `Use Current Scale`: `On`
- `Step Width Scale Degrees`: `7 sd`
- `Pitch Scale Degrees`: `+7 sd`

Why: one in-key octave up (7 degrees in a 7-note scale) on a duplicate of a pluck, under a long reverb: a shimmer
layer.

## Pro settings seen

- Pitch MIDI effect settings in a set: `Pitch` +12 st, `Pitch Scale Degrees` 0 sd, `Lowest` C-2, `Range` +127 st,
  `Mode` Block, `Use Current Scale` Off, `Step Width` 12 st, `Step Width Scale Degrees` 7 sd (read from Marc's set,
  `_sources/live12_params.json`).
- A percussion line on two pitches: the sample's own pitch at v100 on the "&" of 1 and 3, seven semitones lower on the
  "&" of 2 and 4 (written in the clip; a Pitch device on a copy gives the same lower voice). Remake Franky Marido Dansa
  T11 bars 1–152 (als-franky-rizardo-marido-dansa-extended-mix-ableton-remake C9)
- A saw layer pitched down 7 semitones to match the reference (synth oscillator, transferable as an interval).
  Rios Dom Dolla 05:40–05:53 (santi-rios-what-every-producer-can-learn-from-dom-dolla C20)
- A vocal sample pitched up until "lesson nice" sounds like "listen" (sample pitch, not this device). Kolter Talkin
  17:37–18:00 (kolter-track-breakdown-kolter-who-you-talkin-to-beatport-nr-1 C37)

## Pitfalls

- With `Use Current Scale` On, `Pitch` (semitones) and `Pitch Scale Degrees` are different parameters. Set the one
  that is active; the other does nothing.
- Scale-degree transposition needs the clip's scale to be set right; otherwise the "in-key" result is in the wrong
  key.
- In front of a Drum Rack, `Pitch` changes WHICH PAD plays, not the tuning. To tune a drum, use the pad's sampler.
- `Block` with a narrowed `Range` drops notes silently; watch the LED, or use `Fold` / `Limit`.
- `Limit` piles all out-of-range notes onto one note (the lowest or highest): chords collapse into unisons.
- `Pitch` +12 on a sub-bass copy puts two lows in one octave: high-pass the copy's instrument.
- Notes pushed past MIDI 0..127 are lost.

## Sources

- `_sources/live12_params.json`, class `MidiPitcher` (banks + read).
- Live 12 Reference Manual, Live MIDI Effect Reference, Pitch (and the chapter intro on Use Current Scale):
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#pitch
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Pitch/*.adv` (stored values read 29.11.2026).
- Checked lessons (`dj learn find Pitch`), cited above.
