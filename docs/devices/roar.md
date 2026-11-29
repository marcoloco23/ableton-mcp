# Roar
Class: `Roar` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.33 Roar; the page shows no anchor id)

## What it is for

Roar is Live 12's multi-stage saturation and colouring device: up to three gain stages (each a shaper plus a filter),
seven ways to route them (single, serial, parallel, multiband, mid/side, feedback, delay), a modulation matrix (two
LFOs, an envelope follower, noise), a feedback path with its own filter, and a compressor on the output. In house it
covers what Saturator cannot: a bass that is saturated only in its mids (Multi Band), a stab or riff made wider
(Mid Side, as on Mau P's 303 line), drums crunched without losing the kick's weight (Tone with Color Compensation), and
feedback or delay textures for builds. Use Saturator for one simple curve; reach for Roar when the job needs bands,
movement or feedback.

## Controls

Only eight names are confirmed for this device (Live's bank map, `_sources/live12_params.json`): `Drive`,
`Shaper 1 Type`, `Shaper 1 Amt`, `Shaper 1 Bias`, `Flt 1 Freq`, `Comp Amt`, `Output`, `Dry/Wet`. Every other name
below is the manual's label and is **(name UNCONFIRMED)**; read the device with `live_track` and use the names it
lists. Where Live's binary holds a likely short name, it is given as "binary: ..." (still UNCONFIRMED).
No `read` exists for Roar, so no shown units or ranges are confirmed.

### Input and routing

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Drive` | Input level into the gain stages: overall more or less distortion. | unit UNCONFIRMED (presumably dB) | `0.0 dB` |
| Tone Amount (name UNCONFIRMED) | Tilt before the stages: + boosts highs and cuts lows, - the reverse. | bipolar; range UNCONFIRMED | `0` |
| Tone Frequency (name UNCONFIRMED) | Shelf frequency of the tone tilt. | Hz; range UNCONFIRMED | `500 Hz` |
| Color Compensation (name UNCONFIRMED) | Applies the mirrored Tone filter after the stages: the tone stays, only the saturation balance changes. | Off, On | `On` |
| Routing Mode (`Routing` appears in Live's remote-script name table, not in the JSON: UNCONFIRMED) | How the stages connect. Single: one stage. Serial: stage 1 then 2. Parallel: two stages side by side. Multi Band: Low/Mid/High bands, one stage each. Mid Side: centre and sides processed separately. Feedback: input and its feedback path processed separately. Delay: stage 2 processes stage 1's delayed signal (single slapbacks, more with feedback). | `Single`, `Serial`, `Parallel`, `Multi Band`, `Mid Side`, `Feedback`, `Delay` (manual order; display spellings UNCONFIRMED) | `Single` |
| Blend (name UNCONFIRMED) | Serial: stage 1 alone → stages 1+2. Parallel: stage 1 → stage 2. Not in Single or Multi Band; the manual does not say what it does in Mid Side, Feedback or Delay. | % | `50 %` |
| Low / High crossover (binary: `Low Mid X-Over`, `Mid High X-Over`, UNCONFIRMED) | Multi Band split points. | Hz | `200 Hz` / `2.50 kHz` |

### Gain stage (per stage; stage 1 confirmed names)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Stage on (name UNCONFIRMED) | Turns a stage on. | Off, On | stage 1 `On` |
| `Shaper 1 Type` | The curve. Soft Sine: smooth, warm. Digital Clip: hard, harsh highs. Bit Crusher: quantisation like Redux. Diode Clipper: smooth clipping, softer highs. Tube Preamp: soft tube saturation that keeps transients. Half Wave Rectifier: asymmetric, drum crunch. Full Wave Rectifier: up an octave, harmonic depth. Polynomial: sine to complex, metallic. Fractal: many high harmonics. Tri Fold: triangular folding, harsher than Fractal. Noise Injection: stereo noise then smooth distortion, grit. Shards: breaks the signal up rhythmically. | `Soft Sine`, `Digital Clip`, `Bit Crusher`, `Diode Clipper`, `Tube Preamp`, `Half Wave Rectifier`, `Full Wave Rectifier`, `Polynomial`, `Fractal`, `Tri Fold`, `Noise Injection`, `Shards` (manual order; the binary also holds short forms `Digital`, `Bit Crush`, `Diode`, `Half Rect`, `Full Rect`, so the shown items may be short; UNCONFIRMED) | `Soft Sine` |
| `Shaper 1 Amt` | Saturation amount (also by dragging the curve). | unit UNCONFIRMED (presumably %) | `25 %` |
| `Shaper 1 Bias` | Offsets the signal: asymmetric distortion, even harmonics. Extreme values can silence the signal. | unit UNCONFIRMED | `0 %` |
| Shaper Level (name UNCONFIRMED) | Level compensation as the curve changes. | | leave |
| `Flt 1 Freq` | Stage filter cutoff. | Hz; range UNCONFIRMED | per recipe |
| Filter Pre (name UNCONFIRMED) | Puts the filter before the shaper (shape what gets distorted) instead of after (shape the result). | Off, On | `Off` |
| Filter Type (name UNCONFIRMED) | Stage filter shape. Morph: LP → BP → HP. Comb: notches, flanger-like when modulated. Resampling: sample-rate artifacts. Dispersion: shifts frequencies in time, metallic or spring-like. | `LP`, `BP`, `HP`, `Notch`, `Peak`, `Morph`, `Comb`, `Resampling`, `Dispersion` (manual order) | `LP` |
| Resonance (name UNCONFIRMED) | Filter resonance (all types except Resampling). | % | `20 %` |
| Filter Peak Gain (name UNCONFIRMED) | Boost/cut of the Peak type. | dB | `0 dB` |
| Morph (name UNCONFIRMED) | Shape of the Morph type. | % | `0 %` |
| Stage 2 and 3 controls | Same set. Names presumably `Shaper 2 Type`, `Shaper 2 Amt`, `Flt 2 Freq` and so on (pattern of the confirmed names; UNCONFIRMED). | | |

### Feedback

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Feedback Mode (binary: `FB Time Mode`, UNCONFIRMED) | Feedback delay time unit. | `Time`, `Synced`, `Triplet`, `Dotted`, `Note` (manual order) | `Synced` |
| Feedback time (binary: `FB Time`, UNCONFIRMED) | Feedback delay time (or note pitch in Note mode, binary `FB Note`). | | `1/8` |
| Feedback Amount (name UNCONFIRMED) | How much output returns to the input. A compressor in the loop holds loud signals back. | % | `0 %` |
| Feedback Invert (name UNCONFIRMED) | Inverts the feedback's phase. | Off, On | `Off` |
| Feedback Gate (binary: `Fb Gate On`, UNCONFIRMED) | On: feedback fades out when the input stops. Off: it can run on. | Off, On | `On` |
| Feedback Filter Frequency / Width (binary: `FB Freq`, `Feedback Filter Bandwidth`, UNCONFIRMED) | Band-pass on the feedback path. | Hz / width | `1.00 kHz` |

### Modulation

Sources: LFO 1, LFO 2 (Sine, Triangle, Square, Up, Down; modes Free, Synced, Triplet, Dotted, Sixteenth; Morph and
Smooth), Env (Attack, Release, Hold, Threshold, Gain, Frequency, Width, input listen), Noise (Simplex, Wander, S & H,
Brown). The Matrix tab connects sources (columns) to targets (rows); Global Modulation Amount (binary
`Global Mod Amt`) scales it all. All modulation names are UNCONFIRMED; the matrix is easier to set by hand, then read back.

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Comp Amt` | Compression on the output and the feedback signal. | unit UNCONFIRMED (presumably %) | `0 %` (`30 %` with feedback) |
| Compressor sidechain HP (binary: `Comp Hp On`, UNCONFIRMED) | High-passes what the compressor listens to, so lows cause less gain reduction. | Off, On | `On` on bass and drums |
| `Output` | Wet output level, before a hard clipper and Dry/Wet. | unit UNCONFIRMED (presumably dB) | `0.0 dB` |
| `Dry/Wet` | Dry/wet balance. | `0 %` .. `100 %` | per recipe |

## Recipes by role

Values for unconfirmed controls are given by their manual label. Read the device once (`live_track`) to get the real
names and display formats, then set. Shown units for `Drive`, `Shaper 1 Amt`, `Comp Amt` and `Output` are UNCONFIRMED:
if a set fails, `live_set`'s error shows the current display.

### bass-top
On a mid bass, or a full bass with the sub kept clean by Multi Band. Why: saturating only the mids gives the bass
growl on small speakers while the sub stays mono and clean; Tube Preamp keeps the attack.
- Routing Mode: `Multi Band` (name UNCONFIRMED); Low crossover `150 Hz`, High crossover `3.00 kHz`
- Low band stage: off (or `Soft Sine` at a very low amount)
- Mid band (stage driven): `Shaper ... Type` `Tube Preamp`, `Shaper ... Amt` `35 %` (which stage number serves the mid band UNCONFIRMED)
- `Drive`: `3.0 dB`
- Comp sidechain HP: `On`
- `Output`: `-3.0 dB`
- `Dry/Wet`: `100 %`
- Single-stage version: Routing `Single`, `Shaper 1 Type` `Tube Preamp`, `Shaper 1 Amt` `30 %`, `Flt 1 Freq` `4.00 kHz` (LP after the shaper), `Dry/Wet` `50 %`.
Move first: the mid stage's amount, then the low crossover (higher = more of the bass stays clean).

### drums
On a drum group or a percussion loop. Why: the manual's own tip: negative Tone with Color Compensation saturates the
drums' upper range without weakening the kick's low end; Half Wave Rectifier adds crunch.
- Routing Mode: `Single`
- Tone Amount: negative, about `-30 %` (name and unit UNCONFIRMED) · Color Compensation: `On`
- `Shaper 1 Type`: `Half Wave Rectifier` (or `Soft Sine` for glue only)
- `Shaper 1 Amt`: `20 %`
- `Drive`: `2.0 dB`
- `Comp Amt`: `20 %` · Comp sidechain HP: `On`
- `Output`: `-2.0 dB`
- `Dry/Wet`: `40 %`
Move first: `Dry/Wet` (parallel amount), then `Shaper 1 Amt`. Check the kick's thump with the device on and off.

### texture
On a return, or on a noise or pad layer. Why: the Feedback routing with a filtered, compressed loop turns a short sound
into a resonant, evolving tail; Noise Injection adds grit.
- Routing Mode: `Feedback`
- `Shaper 1 Type`: `Noise Injection`
- `Shaper 1 Amt`: `30 %`
- Feedback Mode: `Synced` · time `1/8` (names UNCONFIRMED)
- Feedback Amount: `40 %` · Feedback Gate: `On`
- Feedback Filter Frequency: `1.20 kHz`
- `Comp Amt`: `40 %`
- `Dry/Wet`: `30 %` (`100 %` on a return)
Move first: Feedback Amount (how long it rings), then the feedback filter frequency.

### build
On a riser, a stab or a group through the last 8 bars of a build. Why: automating drive and blend makes a part grow
harsher and denser toward the drop; the compressor keeps the level from running away.
- Routing Mode: `Serial` · Blend: automate `0 %` → `100 %` (name UNCONFIRMED)
- `Shaper 1 Type`: `Soft Sine` · `Shaper 1 Amt`: `20 %`
- Stage 2 type: `Fractal` (bright) or `Shards` (broken-up) · amount `40 %` (names UNCONFIRMED)
- `Drive`: automate `0.0 dB` → `9.0 dB`
- `Comp Amt`: `50 %`
- `Output`: `-4.0 dB`
- `Dry/Wet`: automate `20 %` → `80 %`, back to `0 %` (or bypass) on the drop
Move first: the end values of `Drive` and `Dry/Wet`.

### stab
On a stab or riff that should sound wider without getting louder in the centre (Mau P's 303 line, per We Rave You).
Why: Mid Side saturates the sides differently from the centre, so the part spreads while its core stays put.
- Routing Mode: `Mid Side`
- Stage for the sides: `Soft Sine`, amount `40 %`; centre stage: off or `10 %` (which stage is mid vs side UNCONFIRMED)
- `Drive`: `2.0 dB`
- `Dry/Wet`: `50 %`
Move first: the side stage's amount; check mono (Utility width 0 %) that the stab does not thin out.

## Pro settings seen

- A riff: low, resonant Drift filter → Roar → short Echo → a little Reverb → limiter → Utility Bass Mono at 120 Hz. Roar's "Stage2 Shaper Amount" raw 0.325 (raw .als value, not a display). Hiroko Weight T1 bar 17 (als-hiroko-yamamura-the-weight-of-it C11)
- Mau P's 303-style bassline: in a basic chain Roar makes the sound a little wider (on which sound UNCONFIRMED; values not given). Web Bass C41 (We Rave You, 24.9.2026; web-bass C41)
- Roar summarised: up to three stages, seven routings (Single, Serial, Parallel, Multi Band, Mid Side, Feedback, Delay); Soft Sine "smooth, warm saturation", Tube Preamp soft analog saturation; a compressor in the feedback loop. Web Our Sound Texture C26 (Ableton, Live 12 manual; web-our-sound-texture C26)

## Pitfalls

- **Most names are unconfirmed**. Only `Drive`, `Shaper 1 Type`, `Shaper 1 Amt`, `Shaper 1 Bias`, `Flt 1 Freq`,
  `Comp Amt`, `Output`, `Dry/Wet` are known. Read the device with `live_track` before setting anything else, and
  do not guess a name: a miss lists the real ones.
- **`Shaper 1 Type` items may be short** (Live's binary holds `Digital`, `Bit Crush`, `Diode`, `Half Rect`,
  `Full Rect` next to the long names). If `live_set` rejects a long name, its error lists the items: use those.
- **Stage controls do nothing while the stage is off**, and with Routing `Single` only stage 1 plays. Blend does nothing
  in Single or Multi Band. Resonance does nothing in the Resampling filter type.
- **Extreme `Shaper 1 Bias` can silence the signal** (manual).
- **Feedback can run on**: with Feedback Gate off the loop keeps sounding after the input stops. Keep Gate on unless you
  want a tail, and keep `Comp Amt` up when feedback is high.
- **Mid Side and Multi Band on a bass**: Mid Side processing adds side content; keep the bass's lows mono (a Utility Bass
  Mono after it, as in the Hiroko chain).
- **Level**: drive and multiple stages add a lot of gain; `Output` feeds a hard clipper before Dry/Wet, so a hot Output
  clips. Match level before judging.
- Raw `.als` values in the lessons (0.325) are raw, not displays; do not pass them as numbers.
- CPU and latency: three stages with modulation cost more than Saturator; whether Roar oversamples or adds latency is UNCONFIRMED.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.33 Roar: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, class `Roar` (`banks` Main only; no `read`).
- `/tmp/devguide/params_by_class.json` (Live's remote-script name table: adds `Routing`), Live 12 binary strings
  (`/tmp/devguide/tools/live_strings.txt`: shaper short names, `Low Mid X-Over`, `Mid High X-Over`, `FB Time Mode`,
  `FB Time`, `FB Note`, `FB Freq`, `Fb Gate On`, `Global Mod Amt`, `Comp Hp On`), 29.11.2026; all UNCONFIRMED as parameter names.
- `dj learn find` (macwhite repo, 29.11.2026): "Roar"; citations inline above.
