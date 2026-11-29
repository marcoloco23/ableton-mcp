# Auto Pan-Tremolo
Class: `AutoPan2` · audio effect · Live 12
Also: Auto Pan
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#auto-pan-tremolo (29.3 Auto Pan-Tremolo)

## What it is for

LFO movement of a sound's stereo position (Panning mode) or its level (Tremolo mode). Live 12 renamed Auto Pan to
Auto Pan-Tremolo; the older device appears as "Auto Pan Legacy" (class `AutoPan`, different parameter names) in older
sets and in most pro screenshots. In house: slow width on hats, rides, shakers and stabs (Ben Rau, Kolter), and, in
Tremolo mode, a rhythmic gate or chop on pads and chords, or a sidechain-like pump with a ramp wave.

## Controls

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Mode` | Panning (two LFOs move it between left and right) or Tremolo (one LFO on level). | Panning, Tremolo (read shows `Panning`) | `Panning` |
| `LFO Amount` | Modulation depth. Shared between modes. | read shows `50 %` | per recipe |
| `LFO Wave` | Sine, Triangle, Shark Tooth, Saw Up, Saw Down, Square, Random, Wander, S&H. | manual list; read shows `Sine`; order UNCONFIRMED | `Sine` |
| `LFO Invert` | Flips the LFO. With a ramp wave: Off = gating, On = ducking (manual). | Off, On | `Off` |
| `LFO Mode` | Rate (Hz), Time (ms), Synced, Dotted, Triplet, 16th. | manual list; read shows `Rate`; spelling/order of the rest UNCONFIRMED | `Rate` |
| `LFO Freq` | Rate in Hz (Rate mode). | read shows `1.00 Hz` | `1.00 Hz` |
| `LFO Time` | Period in Time mode. | 100 ms to 200 s (manual); read shows `1.00 s` | |
| `LFO Synced` | Rate in Synced / Dotted / Triplet modes. | read shows `1`; display of other values UNCONFIRMED | |
| `LFO 16th` | Rate in 16th mode, as a count of sixteenths. | read shows `16  / 16` (two spaces before the slash) | |
| `LFO Phase` | Phase mode: L/R LFO offset; 180° fully opposite. | read shows `180°` | `180°` |
| `LFO Spin` | Spin mode: L/R rates drift apart. | read shows `0.0 %` | `0.0 %` |
| `LFO Stereo Mode` | Phase or Spin. Random/Wander/S&H allow only Phase. | Phase, Spin (read shows `Phase`) | `Phase` |
| `LFO Offset` | Phase Offset: shifts the LFO start against the beat (synced modes); stereo width for Random/Wander/S&H. | read shows `0.0°` | `0.0°` |
| `LFO Morph` | Probably Shape in Panning mode: pushes the wave to its limits, sharper side changes (mapping UNCONFIRMED). | read shows `0.0 %` | `0.0 %` |
| `Tremolo Morph` | Probably Shape in Tremolo mode: rounded peaks (+) or angular (-); extremes make ramps for gates and pumps (mapping UNCONFIRMED). | read shows `0.0 %` | `0.0 %` |
| `LFO Attack` | Time to full modulation after a transient: keeps hits centred / punchy. | read shows `0.00 ms` | `0.00 ms` |
| `Dyn LFO Mod` | Input level speeds up (+) or slows down (-) the LFO. | read shows `0.0 %` | `0.0 %` |
| `Harmonic` | Tremolo: highs and lows (split at 600 Hz) move in alternation. | Off, On | `Off` |
| `Vintage` | Tremolo: non-linear curve, warmth and grit. | Off, On | `Off` |

## Recipes by role

### drums
Width on a hat, ride or shaker (Ben Rau). Why: a slow pan moves the top of the groove without touching the kick.
- `Mode`: `Panning`
- `LFO Amount`: `35 %` (ride 40 %)
- `LFO Mode`: `Rate` · `LFO Freq`: `1.00 Hz`
- `LFO Phase`: `180°`
- `LFO Morph`: `30 %` (his Shape 31 %, mapping UNCONFIRMED)
Move first: `LFO Amount`. Try `LFO Mode` synced for movement locked to the bar.

### stab
A slow drift on a stab after its echo (Kolter). Why: at 0.13 Hz the stab and its repeats wander across the field
over two bars, so the same hit never sits in one spot.
- `Mode`: `Panning`
- `LFO Amount`: `77 %`
- `LFO Wave`: `Sine`
- `LFO Mode`: `Rate` · `LFO Freq`: `0.13 Hz`
- `LFO Phase`: `180°`
Move first: `LFO Amount`.

### chord-chop
Tremolo as a 16th gate on a held chord. Why: a square-wave tremolo turns a sustained chord into a rhythmic chop
that locks to the groove.
- `Mode`: `Tremolo`
- `LFO Wave`: `Square`
- `LFO Amount`: `100 %`
- `LFO Mode`: `16th` · `LFO 16th`: `2  / 16` (a cycle of two sixteenths: one on, one off; spacing copied from the read, UNCONFIRMED that it matches)
- `LFO Offset`: `0.0°` (move to shift the chop onto the off-16ths)
- `LFO Attack`: `0.00 ms`
Move first: `LFO Offset` (which 16ths sound), then `Tremolo Morph` to soften the edges.

### pad
Tremolo as a pump on a pad, in place of a sidechain. Why: a ramp that rises each beat ducks the pad on the kick and
swells it back (manual: ramp with Invert on = ducking).
- `Mode`: `Tremolo`
- `LFO Wave`: `Saw Down` · `LFO Invert`: `On`
- `LFO Amount`: `80 %`
- `LFO Mode`: `16th` · `LFO 16th`: `4  / 16` (one beat; spacing UNCONFIRMED)
- `LFO Offset`: `0.0°` (move until the dip lands on the kick)
Move first: `LFO Offset` against the kick, then `LFO Amount`.

### texture
A gentle tremolo with Harmonic on, on keys or a pad. Why: highs and lows alternating at a slow rate give a Rhodes-like
shimmer.
- `Mode`: `Tremolo`
- `Harmonic`: `On`
- `LFO Wave`: `Sine` · `LFO Mode`: `Rate` · `LFO Freq`: `3.00 Hz`
- `LFO Amount`: `40 %`
Move first: `LFO Freq`.

### build
A synced pan or tremolo that speeds up into the drop. Why: faster movement raises tension; off on the downbeat.
- `Mode`: `Panning` (or `Tremolo`)
- `LFO Wave`: `Saw Up` · `LFO Amount`: `100 %`
- `LFO Mode`: `Synced`; automate `LFO Synced` from a slow value to a fast one over the last 8 bars (display values UNCONFIRMED)
- on the drop: `LFO Amount` to `0.0 %`
Move first: where the speed-up starts.

## Pro settings seen

- On a stab after the Echo: Amount 77.0 %, Rate 0.13 Hz, Phase 180°, Shape 0.00 %, sine; track pan 1R. Kolter Scratch Minimal 1:03:02–1:03:11 (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C33)
- On a 606 hat, left to right for width: Amount 34.9 %, Rate 1.00 Hz, Phase 180°, Shape 31.0 %. Grouse Breakdown 14:18–14:34 (dojo-music-ben-rau-signed-this-track-full-breakdown C24)
- On a ride (off, it sits dead centre): Amount 40.5 %, Rate 1.00 Hz, Phase 180°, Shape 33.3 %. Grouse Breakdown 23:31–24:01 (dojo-music-ben-rau-signed-this-track-full-breakdown C38)
- Auto Pan Legacy on a chord sample: Amount 16.7 %, Rate 1/16, Phase 360°, Offset 240°. Kolter HK 16:01–16:41 (kolter-track-breakdown-h-k-first-summer C19)
- Shakers "in my auto pan" for movement: Legacy, Amount 33.3 %, Rate 1.00 Hz, Phase 180°. Ferra Black LTF 13:46–13:59 (ferra-black-how-we-made-our-new-track-for-franky-rizardo-s-ltf-records C20)
- Strings: chorus to widen, auto pan side to side, then a delay. DOJO Boring 13:56–14:11 (dojo-music-stop-your-tracks-from-getting-boring C28)
- Full amount on a synced 1/4 with a saw shape, as a transition effect. Zdrewe Transitions 05:37 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C36)

## Pitfalls

- Legacy vs Live 12: pro settings are mostly Auto Pan Legacy (Amount, Rate, Phase, Shape, Offset). In Auto Pan-Tremolo
  they are `LFO Amount`, `LFO Freq`/`LFO Synced`, `LFO Phase`, `LFO Morph` or `Tremolo Morph` (UNCONFIRMED), `LFO Offset`.
  A set may contain either class; read the device first.
- `LFO 16th` shows as `16  / 16` with two spaces. `live_set` ignores spaces and case when it matches shown text, so
  `"16 / 16"` works.
- `LFO Synced` read shows `1`: whether that is a bar or something else is UNCONFIRMED; check by ear.
- `LFO Amount` and the rate are shared by both modes: switching `Mode` keeps them.
- `LFO Spin` acts only with `LFO Stereo Mode` `Spin`, `LFO Phase` only with `Phase`. Whether either does anything in
  Tremolo mode (one LFO, per the manual) is UNCONFIRMED.
- Panning on a mono club system becomes a level wobble, not movement; keep amounts moderate on important parts and
  never pan the kick or sub.
- `LFO Attack` longer than 0 ms keeps the transients centred (or, in Tremolo, unchopped); a gate recipe needs it at `0.00 ms`.

## Sources

- Live 12 Reference Manual, 29.3 Auto Pan-Tremolo: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#auto-pan-tremolo
- Parameter names, read values: `_sources/live12_params.json` → `AutoPan2` (banks and read); `AutoPan` (Legacy, banks only).
- Pro settings: `dj learn find "Auto Pan"` (macwhite repo, 29.11.2026).
