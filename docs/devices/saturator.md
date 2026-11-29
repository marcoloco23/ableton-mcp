# Saturator
Class: `Saturator` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.34 Saturator; the page shows no anchor id)

## What it is for

Saturator is Live's waveshaping distortion: eight curves from gentle analog clipping to wavefolding, a Color filter
pair that decides which frequencies get saturated, a free Waveshaper curve, and an output clipper. In house it is
mostly used gently: a few dB of Analog Clip on a bass so it reads on small speakers, Soft Sine on the drum group for
glue and density, Sinoid Fold on a stab for bite, blended back with Dry/Wet. The pros in the lessons run it on
nearly every group and on the master chain, usually with Output pulled down to match the level. For heavier,
multi-stage or modulated distortion use Roar; for transient-friendly drum crunch Drum Buss.

## Controls

Names are confirmed in `_sources/live12_params.json` (`banks` and `read`). The read holds shown values only, no raw
ranges or quantized flags, so ranges are UNCONFIRMED unless the manual gives them.

### Shaper

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Type` | The curve. Analog Clip: linear below the clip point, smoother than Digital Clip. Soft Sine: soft saturation. Bass Shaper: like Analog Clip with a smoother spectrum on lows, for 808s and bass lines. Medium Curve, Hard Curve: other characters (manual gives no detail). Sinoid Fold: wavefolding, folds back as the input gets louder. Digital Clip: hard clip at the threshold. Waveshaper: the free curve (WS controls). | `Analog Clip`, `Soft Sine`, `Bass Shaper`, `Medium Curve`, `Hard Curve`, `Sinoid Fold`, `Digital Clip`, `Waveshaper` (manual order; the same order appears in Live's binary; read confirms `Analog Clip`, `Medium Curve`, `Sinoid Fold`, `Soft Sine`; index order UNCONFIRMED) | `Analog Clip` |
| `Drive` | Gain into the shaper. | dB; seen `-22 dB`, `0.0 dB`, `8.0 dB`, and up to 19.4 dB in a lesson; range UNCONFIRMED | `3.0 dB` |
| `Threshold` | Bass Shaper only: 0 to -50 dB; per the manual low values soft-clip, high values hard-clip (which end "low" means is UNCONFIRMED). | `0 dB` .. `-50 dB` (manual); seen `-50 dB` | leave |
| `Post Clip Mode` | Clipper after the shaper. With a clip mode on, the output never exceeds the Output level; Soft Clip also applies the Analog Clip curve to the output. | `No Clip`, `Soft Clip`, `Hard Clip` (read shows `No Clip`, `Soft Clip`; `Hard Clip` from the manual and Live's binary; order UNCONFIRMED) | `No Clip` |
| `Output` | Output attenuation. Pull down by roughly what Drive adds. | dB; seen `-5.5 dB`, `0.0 dB`; range UNCONFIRMED | `-3.0 dB` |
| `Dry/Wet` | Dry/processed balance. 100 % on a return. | `0.0 %` .. `100 %` | `100 %` |
| `Pre Dc Filter` | Context menu "Pre-DC Filter": removes DC offset at the input. | `Off`, `On` (seen `Off`) | `Off` (On for Waveshaper or folded sounds) |

### Color (frequency-dependent saturation)

An EQ curve is applied before the shaper and inverted after it, so the tone is kept but the saturation changes by band.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Color On` | Turns the two color filters on. | `Off`, `On` (seen `On`) | `On` |
| `Color Amt Low` | Panel "Amt Lo": more (+) or less (-) saturation on the lows. Negative keeps the bass out of the distortion. | % bipolar; seen `-30 %`, `0.0 %`, `30 %`; range UNCONFIRMED | `0.0 %` |
| `Color Amt Hi` | Panel "Amt Hi": more (+) or less (-) saturation in the second filter's range. | % bipolar; seen `-30 %`, `-20 %`, `0.0 %` | `0.0 %` |
| `Color Freq` | Centre of the second color filter. | Hz/kHz; seen `284 Hz`, `1.00 kHz` | `1.00 kHz` |
| `Color Width` | Width of the second color filter's range. | %; seen `30 %` | `30 %` |

Older Saturator panels (in the lessons) label these "Base" (≈ `Color Amt Low`), "Freq", "Width", "Depth"
(≈ `Color Amt Hi`); the mapping is by position, UNCONFIRMED.

### Waveshaper (active only with `Type` `Waveshaper`)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `WS Drive` | How much the curve parameters act. 0 %: none. 100 %: full. | % (seen `100 %`) | `100 %` |
| `WS Curve` | Adds mostly third-order harmonics. | % (seen `5.0 %`) | `5.0 %` |
| `WS Depth` | Amplitude of a sine superimposed on the curve. 0 % no influence. | % (seen `0.0 %`) | `0.0 %` |
| `WS Linearity` | Panel "Lin": with Curve and Depth, changes the curve's linear part. | % (seen `50 %`) | `50 %` |
| `WS Damp` | Flattens signals near zero: an ultra-fast noise gate. | % (seen `0.0 %`) | `0.0 %` |
| `WS Period` | Density of the superimposed sine's ripples. | % (seen `0.0 %`) | `0.0 %` |

Hi-Quality (context menu, less aliasing, a little more CPU) is not in the parameter list: name UNCONFIRMED, presumably
not settable with `live_set`.

## Recipes by role

Saturator adds level. Match `Output` so the A/B is at the same loudness; louder always sounds "better" for a second.

### bass-top
On a mid bass or the bass layer over a sub (or a full bass after its EQ). Why: clipped harmonics put the bass on phone
and club-mid speakers; Djoko ends a bass in exactly this after two compressors.
- `Type`: `Analog Clip`
- `Drive`: `3.0 dB`
- `Color On`: `On`
- `Color Amt Low`: `0.0 %` (`-20 %` on a full-range bass to keep the sub clean)
- `Color Freq`: `1.00 kHz` · `Color Width`: `30 %` · `Color Amt Hi`: `0.0 %`
- `Post Clip Mode`: `No Clip`
- `Output`: `-3.0 dB`
- `Dry/Wet`: `100 %`
- For an 808-style or sub-heavy bass: `Type` `Bass Shaper`, `Drive` `6.0 dB`, `Threshold` `-25 dB`, `Output` `-5.0 dB`.
Move first: `Drive` (stop when the bass gets fuzzy), then `Output` to match level.

### drums
On the drum group. Why: soft saturation on the group thickens the drums and rounds the peaks together; the Mochakk
"Da Fonk" remake runs Glue → Dynamic Tube → Saturator like this.
- `Type`: `Soft Sine`
- `Drive`: `4.0 dB`
- `Color On`: `On` · `Color Freq`: `1.00 kHz` · `Color Width`: `30 %`
- `Post Clip Mode`: `No Clip`
- `Output`: `-4.9 dB`
- `Dry/Wet`: `78 %`
Move first: `Dry/Wet` (density), then `Drive`. Listen to the kick's tail: if it shortens, back off.

### bus
On a percussion, hats or music group that should sound denser and slightly crushed. Why: Analog Clip with the output
compensated is the plain "glue by distortion" move; the Attack lo-fi house beat uses 11 dB on a crunchy drum group.
- `Type`: `Analog Clip`
- `Drive`: `6.0 dB`
- `Color On`: `On` · `Color Freq`: `5.00 kHz` · `Color Width`: `30 %` · `Color Amt Hi`: `20 %` (hats bus: saturate the top)
- `Post Clip Mode`: `Soft Clip`
- `Output`: `-6.0 dB`
- `Dry/Wet`: `70 %`
Move first: `Drive`, then `Dry/Wet`. On a group with the kick set `Color Amt Hi` back to `0.0 %`.

### stab
On a chord stab, after the synth, before chorus and reverb (Kolter's stab chain). Why: wavefolding adds bright upper
harmonics so the stab bites; the dry/wet decides how much.
- `Type`: `Sinoid Fold`
- `Drive`: `6.0 dB`
- `Post Clip Mode`: `No Clip`
- `Pre Dc Filter`: `On`
- `Output`: `-2.0 dB`
- `Dry/Wet`: `25 %`
Move first: `Dry/Wet` (Kolter pulled it from 62 % to 25 %), then `Drive`.

### pad
On a pad or atmosphere. Why: gentle saturation makes a digital pad warmer and fuller; reducing the top's saturation
keeps it soft behind the stabs.
- `Type`: `Soft Sine`
- `Drive`: `4.0 dB`
- `Color On`: `On` · `Color Freq`: `3.00 kHz` · `Color Width`: `30 %` · `Color Amt Hi`: `-20 %`
- `Post Clip Mode`: `No Clip`
- `Output`: `-3.0 dB`
- `Dry/Wet`: `30 %`
Move first: `Dry/Wet`, then `Drive`.

## Pro settings seen

- Bass ends in two compressors then a Saturator: Drive 3.00 dB, Analog Clip, Color on (Base 0.00, Freq 1.00 kHz, Width 30 %, Depth 0.00), Soft Clip Off, Output -3.00 dB, Dry/Wet 100 %. Djoko Breakbeat 1:22:50 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C45)
- Mochakk remake drums group: Glue → Dynamic Tube → Saturator Drive 4.00 dB, Soft Sine, Color, Freq 1.00 kHz, Width 30 %, Soft Clip Off, Output -4.86 dB, Dry/Wet 77.8 %. Rhodes Da Fonk 03:03 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C8)
- Stab: Chorus → Saturator preset "A Bit Warmer" (Drive 6.19 dB, Sinoid Fold, Soft Clip off) → Reverb → Chorus; Dry/Wet 61.9 % then pulled to 24.6 %. Kolter Dive 2 18:31–18:56 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C14)
- Preset "Warmer" (Sinoid Fold, DC on, Freq 461 Hz, Width 9.4 %, Depth -9.26, Dry/Wet 100 %) on three percussion tracks, Drive and Output per track: 9.14 dB / -13.1 dB on a drum loop, 19.4 dB / -21.1 dB on noise. Djoko Breakbeat 32:31–58:09 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part1 C9)
- Summit: Drive 4.00 dB, Analog Clip, Color lit, Soft Clip Off, Output -2.00 dB, Dry/Wet 100 %. Summit Shiver 07:44 (variety-john-summit-shiver-featuring-hayla-behind-the-song C61)
- Summit hats bus: Saturator "Warm Up Highs" (drive 3.43, output -3, dry/wet 0.714, Color on at 5.17 kHz, depth 5.33) after a gentle compressor. Summit Tech House Project T3 (als-john-summit-professional-tech-house C30)
- Summit clap bus: "Mid-Range Phattener" (drive 8, output -7, Type 2, dry/wet 0.651, Color on at 1 kHz, depth 12). Summit Tech House Project T10 (als-john-summit-professional-tech-house C32)
- Summit master chain: EQ Eight → Saturator (Type 0, drive 4, output -2) → Compressor 2:1 → Limiter. Summit Tech House Project Master (als-john-summit-professional-tech-house C39)
- A drum-group clipper rack "TMA Clip" (a Saturator, Type 5, all drives 0, macro 24). Remake Supernova Close My Eyes T7 (als-supernova-when-i-close-my-eyes C33)
- Drive up about 3 dB "because the sounds are quite filtered", to bring out upper harmonics: 3.43 dB, Analog Clip, Soft Clip on. ALETNA Beat 08:39–08:48 (aletna-making-a-kaytranada-disclosure-inspired-beat-breakdown C38)
- Lo-fi drum group: Analog Clip, Drive 11 dB, Output pulled back to compensate. Web Our Sound Texture C22 (Attack Magazine, 06.03.2020; web-our-sound-texture C22)
- Soft-clip saturation "often underused": raising it (50 %) gave bite to some notes where pulling the clip down left artifacts (Logic's Soft-Clip, transferable). RUZE Samples 09:40–10:02 (dojo-music-how-ruze-process-their-samples C29)
- Saturation adds drive and removes shiny treble: grit and bite on hats. Web Hats Percussion C21 (Computer Music, MusicRadar, 04.08.2014; web-hats-percussion C21)

## Pitfalls

- **Type indexes changed between versions**. Bass Shaper sits third in Live 12's list; older sets' .als "Type 2",
  "Type 5" (the Summit and Supernova notes) may mean a different curve than index 2 or 5 today. Set `Type` by name.
- **Ranges are not in the read**: Drive, Output and Color values are unknown as raw numbers. Pass every value as text
  (`"4.0 dB"`, `"-20 %"`, `"1.00 kHz"`); a bare number is a raw value and could be anything.
- **Controls that do nothing until another is set**: the `WS ...` six only with `Type` `Waveshaper` (and `WS Drive`
  above 0 %); `Threshold` only with `Bass Shaper`; the `Color ...` controls only with `Color On` `On`.
- **Saturation raises level and brings back low end**: match `Output`, and put an EQ Eight after it if the lows grow
  (SSC Drum Mix cuts again after saturation).
- **Sinoid Fold and Waveshaper can add DC offset**: turn `Pre Dc Filter` `On`, and check the meter for a quiet signal
  that still shows level.
- **Soft Clip changes the sound** (it adds an Analog Clip curve on the output), it is not only a safety limiter.
- **Aliasing**: high Drive on bright material makes inharmonic fizz. The context menu's Hi-Quality reduces it (not
  reachable as a parameter; UNCONFIRMED).

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.34 Saturator (with 29.34.0.1 Waveshaper Controls and 29.34.0.2 Context Menu Options): https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, class `Saturator` (`banks`: Main, Waveshaper, Output; `read`: shown values).
- Live 12 binary strings (`/tmp/devguide/tools/live_strings.txt`, 29.11.2026): the curve names in the order
  Analog Clip … Waveshaper, and `Post Clip Mode` with `No Clip`, `Hard Clip`.
- `dj learn find` (macwhite repo, 29.11.2026): "Saturator", "Saturator drive"; citations inline above.
