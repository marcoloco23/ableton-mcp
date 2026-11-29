# Beat Repeat
Class: `BeatRepeat` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#beat-repeat (29.5 Beat Repeat)

## What it is for

Captures a slice of the incoming audio on a tempo grid and repeats it: stutters, rolls, fills and glitches. Interval
and Offset say when it captures, Grid how big each slice is, Gate how long the repeats last, Chance how often it fires.
In house: drum rolls and fills at the end of a phrase, stutter builds into a drop, glitchy vocal chops (Zdrewe freezes
a Beat Repeat vocal into a riser), and a DJ-style repeat on a rack macro.

## Controls

Names from Live's bank map; no read from Marc's set, so display formats come from the manual and the lessons.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Interval` | How often it captures new material. | 1/32 to 4 Bars (manual) | `1 Bar` |
| `Offset` | Shifts the capture point forward, in sixteenths (Interval 1 Bar, Offset 8/16 = beat 3). | lessons show `0`; range UNCONFIRMED | `12/16` |
| `Chance` | Likelihood that a repeat happens. 100 % always, 0 % never. | 0 % to 100 % | `100 %` |
| `Gate` | Total length of the repeats, in sixteenths (4/16 = one beat). | lessons show `7/16`; range UNCONFIRMED | `4/16` |
| `Repeat` | Repeats immediately, ignoring Interval/Offset/Chance/Gate, until switched off. | Off, On | `Off` |
| `Grid` | Size of each repeated slice. Large = rhythmic loops, small = artifacts. | lessons show `1/16`; range UNCONFIRMED | `1/16` |
| `Block Triplets` | The "No Triplets" button: binary grid only. | Off, On | `On` |
| `Variation` | Random change of the grid size. 0 = fixed. | lessons show `0` | `0` |
| `Variation Type` | When variations happen: Trigger, 1/4, 1/8, 1/16, Auto. | manual; order/spelling UNCONFIRMED | `Trigger` |
| `Pitch` | Pitches the repeats down by resampling (stretches them). | lessons show `0 st` | `0 st` |
| `Pitch Decay` | Each repeat lower than the last. | lessons show `0.00 %` | `0.00 %` |
| `Filter On` | Band filter on the repeats. | Off, On | `Off` |
| `Filter Freq` | Centre frequency. | lessons show `1.00 kHz` | `1.00 kHz` |
| `Filter Width` | Bandwidth. | lessons show `4.00` | `4.00` |
| `Mix Type` | Mix (original + repeats), Insert (original muted while repeating), Gate (repeats only; for a return). | Mix, Insert, Gate (manual; order UNCONFIRMED) | `Insert` |
| `Volume` | Level of the repeats. | lessons show `-inf dB` (macro-mapped) | `0.0 dB` |
| `Decay` | Repeats fade out gradually. | lessons show `0.00 %` | `0.00 %` |

## Recipes by role

### drums
A fill on the last beat of every bar of a drum group, then thinned with Chance (or switched on only for the fill bars).
Why: a one-beat 1/16 roll on beat 4 is the classic house drum fill.
- `Interval`: `1 Bar` · `Offset`: `12/16`
- `Gate`: `4/16`
- `Grid`: `1/16` · `Block Triplets`: `On` · `Variation`: `0`
- `Chance`: `100 %`
- `Mix Type`: `Insert`
- `Decay`: `20 %`
Move first: `Grid` (`1/32` for a tighter roll). For one fill every 8 bars, automate the device on for that bar only.

### build
A stutter into the drop: the slice shrinks over the last bars. Why: halving the grid each bar (1/4 → 1/8 → 1/16 →
1/32) is the classic snare-roll build; Pitch Decay adds a falling zip.
- `Repeat`: automate `On` for the last 4 bars, `Off` on the downbeat
- `Grid`: automate `1/4` → `1/8` → `1/16` → `1/32`, one step per bar
- `Mix Type`: `Insert`
- `Filter On`: `On` · `Filter Freq`: automate `500 Hz` → `5.00 kHz` (display format UNCONFIRMED)
- `Pitch Decay`: `0.00 %` (try `20 %` on the last bar)
Move first: the `Grid` steps.

### vocal
Glitchy vocal chops, or a riser: Beat Repeat with a delay after it, frozen and flattened (Zdrewe). Why: random grids on
a vocal make stutters that are bounced to audio and arranged.
- `Interval`: `1/4` · `Offset`: `0`
- `Grid`: `1/16` · `Variation`: `3` · `Variation Type`: `Auto` (display of `Variation` values UNCONFIRMED)
- `Chance`: `60 %`
- `Gate`: `4/16`
- `Mix Type`: `Insert`
- then an Echo or Delay after it; bounce or Freeze and Flatten to keep a take you like
Move first: `Chance`, then `Variation`.

### dub-throw
A repeat on a rack macro, DJ-style (PML): Beat Repeat in a parallel chain whose `Volume` rides from `-inf dB`.
Why: a dry chain plays on, the repeat chain fades in only when the macro is up.
- Audio Effect Rack, two chains: dry, and Beat Repeat (Zdrewe groups it with Cmd+G and duplicates the chain)
- `Mix Type`: `Gate`
- `Interval`: `1/4` · `Grid`: `1/16` · `Gate`: `7/16`
- `Volume`: macro-mapped, `-inf dB` at 0
Move first: the macro.

## Pro settings seen

- Rack with a "Repeat" macro: Compressor, Beat Repeat (Interval 1/4, Offset 0, Grid 1/16, No Trpl, Variation 0, Trigger, Mix, Chance 100 %, Gate 7/16, Pitch 0 st, Pitch Decay 0.00 %, Volume -inf dB with a mapping dot, Decay 0.00 %, Filter off at 1.00 kHz / 4.00), Redux, Auto Filter. PML Fade 2 Grey 13:25–13:32 (production-music-live-fade-2-grey-washout-effect-for-djing-and-dynamic C27)
- Back to Gate mode, group the device (Cmd+G), duplicate the chain, delete Beat Repeat from the copy: one dry chain, one Beat Repeat chain. Zdrewe Transitions 02:07–02:20 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C10)
- On a rising melody, before his changes: Interval 1 Bar, Offset 0, Grid 1/16, Variation 0, Chance 100 %, Gate 7/16, Mix. Zdrewe Transitions 01:26–01:40 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C7)
- Beat Repeat on vocals with a delay, frozen and flattened into a riser. Zdrewe Transitions 03:38–03:57 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C16)
- Into each drop the trumpet stab repeats on every beat for two or three bars while an Auto Filter opens to 19.9 kHz (written as MIDI, transferable as a Beat Repeat build). Remake Supernova Close My Eyes T25, T26 bars 34–36, 80–83 (als-supernova-when-i-close-my-eyes C24)

## Pitfalls

- `Chance` below 100 % and any `Variation` are random: every playback and every export differs. For a part that must
  render the same twice, keep `Chance` at `100 %`, `Variation` at `0`, or bounce the result to audio.
- `Repeat` On bypasses Interval, Offset, Chance and Gate: it repeats until switched off. Automate it, do not leave it on.
- `Mix Type` `Mix` adds repeats on top of the original (doubling, louder); `Insert` replaces it while repeating;
  `Gate` passes only repeats (use on a return or a parallel chain).
- Beat Repeat captures from the song position: the same settings land differently if the clip starts off the grid.
  It needs the transport running.
- `Pitch` lengthens the slices to pitch them down, which blurs the rhythm at larger values.
- Menu items (`Interval`, `Grid`, `Gate`, `Mix Type`, `Variation Type`) have no read from Marc's set: pass the shown
  text ("1/16", "1 Bar") and read the device back with `live_track`.

## Sources

- Live 12 Reference Manual, 29.5 Beat Repeat: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#beat-repeat
- Parameter names: `_sources/live12_params.json` → `BeatRepeat` (banks only).
- Pro settings: `dj learn find "Beat Repeat"` (macwhite repo, 29.11.2026).
