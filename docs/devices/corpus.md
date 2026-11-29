# Corpus
Class: `Corpus` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#corpus

## What it is for
A physically modelled resonant body (made with Applied Acoustics Systems) that the input "strikes": Beam, Marimba,
String, Membrane, Plate, Pipe or Tube. Two resonators (left and right), an LFO on their pitch, a band-pass filter,
and a MIDI sidechain that can tune the resonance to notes. In house: making percussion tonal (congas, rims and
shakers that ring at a pitch), adding a metallic or wooden body to drums, a little moving high end on a part,
and (in one remake) extra weight on a sub.

## Controls

Names are in Live 12's bank map (`banks` in `_sources/live12_params.json`) unless marked. No `read` exists for Corpus,
so display formats and ranges are UNCONFIRMED unless the manual gives them. (names) = in that file's `names` list,
Live 12's own remote-script parameter-name table. Read with `live_track` first.

### Resonator
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Resonance Type` | Body model | Beam, Marimba, String, Membrane, Plate, Pipe, Tube (manual order; API item text and index order UNCONFIRMED) | Membrane (drums), String (tonal) |
| `Resonator Quality` | Overtones computed: Eco (cheap) .. High (rich); unused on Pipe/Tube | Eco .. High (middle item UNCONFIRMED) | High |
| `Decay` | Internal damping = ring time | UNCONFIRMED | short (~30 % of range) |
| `Material` (names) | Low = low partials ring longer (wood, nylon); high = highs ring longer (glass, metal). Not on Pipe/Tube | UNCONFIRMED | middle |
| `Radius` | Pipe/Tube only, replaces Material: bigger = longer, brighter sustain | UNCONFIRMED | |
| `Brightness` | Level of higher partials ("Bright"); not on Pipe/Tube | UNCONFIRMED | middle |
| `Inharmonics` (names) | - compresses partials, + stretches them (more metallic); not on Pipe/Tube | UNCONFIRMED | `0` |
| `Opening` | Pipe only: closed (0 %) to open (100 %) | 0..100 % (manual) | |
| `Ratio` | Membrane/Plate only: x/y proportion | UNCONFIRMED | |
| `Hit` | Strike position: 0 % centre, higher = toward the edge; not on Pipe/Tube | % (manual) | `20 %` |
| `Listening L`, `Listening R` | Where each resonator is "heard" (manual: Pos. L / Pos. R); 0 % centre | % (manual) | different L/R for width |
| `Tune` (names) | Resonance frequency in Hz (when MIDI Frequency is off) | Hz | the track key's root |
| `Transpose`, `Fine` | Coarse / fine offset of the MIDI-tuned pitch (MIDI Frequency on) | st / cents | `0` |
| `Spread` | Detunes L vs R resonator; 0 % = same pitch | % | `0 %` (bass), small for width |
| `Width` | Stereo width of the two resonators (0 % mono, 100 % split) **or** the filter bandwidth: the bank puts it under "Filter & Mix", so which one is UNCONFIRMED | % | read it |

### LFO (modulates resonance frequency)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO On` | LFO on/off | Off / On | Off |
| `LFO Wave` | sine, square, triangle, saw up, saw down, two noise types (manual; spelling UNCONFIRMED) | | sine |
| `LFO Amount` | Depth on the resonant frequency | UNCONFIRMED | small |
| `LFO Sync` | Hz vs tempo-synced switch (UNCONFIRMED which of `LFO Sync` / `LFO Synced` (names) is the switch and which the rate) | | |
| `LFO Freq` | Rate in Hz | Hz | |
| `LFO Stereo Mode` | Phase or Spin | Phase / Spin (manual) | Phase |
| `Phase` | L/R LFO phase offset; 180 = opposite | 0..360 (manual) | `180` |
| `Spin` (names), `Offset` (names) | Spin: L/R rate detune (Hz mode only); Offset: start point (synced mode only) | | |

### Filter, mix, sidechain
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter On/Off` | Band-pass on the processed signal | Off / On | Off |
| `Mid Freq` | Band-pass centre | Hz | |
| `Bleed` | Mixes unprocessed signal into the resonance (restores highs); off on Pipe/Tube | % | `0 %` |
| `Gain` | Processed level; a built-in limiter engages when too hot (LED) | dB | `0 dB` |
| `Dry Wet` | Mix. **Spelled without a slash.** Turning it down does not cut ringing resonances, it stops new input | 0..100 % | `30 %` (insert) |
| `MIDI Frequency` | Tune the resonance from incoming MIDI notes (sidechain) | Off / On | Off |
| `MIDI Mode` | Last or Low note priority (manual; item text UNCONFIRMED) | | Last |
| `Note Off` | MIDI note offs mute the resonance (manual: "Off Decay" switch; mapping inferred, UNCONFIRMED) | Off / On | Off |
| `Off Decay` | How much a note off mutes: 0 % ignore, 100 % cut | % | |
| MIDI From (track, tapping point) | Which MIDI track tunes it | routing, not a parameter (UNCONFIRMED) | |
| PB Range | Pitch-bend range of the MIDI tuning | (name UNCONFIRMED) | |

## Recipes by role

### drums
Tonal conga / percussion (Ableton's Taro pack, Attack Magazine's Joy Orbison-style percussion):
- `Resonance Type`: Membrane
- `Tune` (names): the track's root, e.g. `110 Hz` for A (or `MIDI Frequency` On from a MIDI track playing the root)
- `Decay`: short (~30 % of range)
- `Hit`: `20 %`
- `Brightness`: middle
- `Dry Wet`: `40 %`
Then (Taro): EQ Eight with two narrow +13 dB boosts an octave apart (781 Hz and 1.56 kHz there) and a low shelf cut
at 194 Hz; or (Attack): EQ bringing out the highs before Corpus, then Reverb "Drum Room", Saturator "Medium Curve",
a Compressor with a long release. Why: the drum's rhythm stays, its pitch now belongs to the track. Move `Decay`
first (ring vs. tick), then `Dry Wet`.

### bass-top
A remaker's "SUB POWER" rack on a Serum sub: Utility at -10 dB, Corpus preset "Kick Tight" fully wet, a Limiter
with gain, then Kickstart 2.
- Corpus preset: "Kick Tight" (Live's Corpus presets)
- `Dry Wet`: `100 %`
- Put a Utility before it (`Gain` `-10 dB`) and a Limiter after
Why: a tight membrane resonance adds body/punch to a plain sine. It is a remaker's guess at Cloonee's sound, and
fully wet on a sub can shift the pitch: check the sub's fundamental on a spectrum after it, keep `Spread` `0 %`.
Move `Decay` first.

### texture
Kolter clicked Corpus on by accident and kept it: "a bit of movement in the high end".
- `Resonance Type`: Plate
- `Decay`: short
- `Brightness`: high
- `LFO On`: On
- `LFO Amount`: small (~15 % of range)
- `LFO Stereo Mode`: Phase, `Phase`: `180`
- `Listening L`: `20 %`, `Listening R`: `60 %`
- `Bleed`: `30 %`
- `Dry Wet`: `15 %`
Why: a little modulated metallic resonance makes a static loop shimmer without changing its groove. Low `Dry Wet`
is the point; move it first.

## Pro settings seen
- Stones Taro T7 (als-ableton-taro-pack C19 the conga is made tonal: Corpus 40 % wet, then EQ two narrow +13 dB boosts an octave apart (781 Hz, 1.56 kHz) and a 194 Hz low-shelf cut; then Utility Bass Mono 308 Hz, Compressor, Phaser 40 %, Delay 27 %)
- Web Our Sound Texture C12 (web-our-sound-texture C12 Attack Magazine, 02.02.2020: Joy Orbison-style percussion at 132 BPM, swing 50 %: conga loop sliced, EQ for highs, Live's Corpus, Reverb "Drum Room", Saturator "Medium Curve", Compressor with a long release)
- Remake Cloonee Free Your Mind T17 (als-cloonee-prospa-free-your-mind C8 sub rack "SUB POWER": Utility -10 dB, Corpus "Kick Tight" fully wet (raw Decay 0.492, Frequency 0.19), Limiter, Kickstart 2; remaker's guess)
- Kolter Dive 1 22:24–23:00 (lessons-in-live-kolter-track-breakdown-ableton-and-interview-dive-in-live-part1 C26 Corpus, clicked by accident, adds "a bit of movement in the high end")

## Pitfalls
- `Dry Wet` has no slash (unlike Resonators' `Dry/Wet`).
- Many controls do nothing on some bodies: Material, Brightness, Inharmonics, Hit, Listening and Bleed are unused on
  Pipe and Tube; Opening is Pipe only; Ratio is Membrane/Plate only; Radius is Pipe/Tube only.
- With `MIDI Frequency` off, pitch comes from `Tune` (Hz); with it on, from MIDI plus `Transpose`/`Fine`. Setting
  `Transpose` while MIDI Frequency is off does nothing. The MIDI From routing is not a device parameter.
- Resonances can get loud fast; Corpus's internal limiter then squashes them (LED by Gain). Lower `Gain`, not the fader.
- Lowering `Dry Wet` does not stop a resonance already ringing.
- `Spread` and different `Listening L`/`R` widen the result: keep both neutral on anything with low end.
- `Resonator Quality` High costs more CPU; Eco is fine while sketching.
- `Width` is ambiguous in the API (stereo width or filter bandwidth). Read it with `live_track` and check what moves.

## Sources
- Live 12 Reference Manual, Corpus: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#corpus
- `_sources/live12_params.json` → `Corpus` (`banks` only)
- Live 12 remote-script parameter-name table (`names` in `live12_params.json`)
- `dj learn find Corpus`, `"Ableton Corpus"` (macwhite repo), citations above
