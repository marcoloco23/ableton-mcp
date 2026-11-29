# Chorus-Ensemble
Class: `Chorus2` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#chorus-ensemble (29.8 Chorus-Ensemble)

## What it is for

A two-delay-line chorus (Chorus), a thicker three-line chorus (Ensemble) and a pitch vibrato (Vibrato). In house it
widens and softens chord samples, keys and pads (the Mochakk "Da Fonk" remake runs a full-amount, very slow chorus on
the sample), and adds a light detune to a synth "very, very lightly" (Disclosure). A high-pass keeps the bass mono.

## Controls

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Mode` | Chorus (2 lines), Ensemble (3 lines, richer), Vibrato (pitch only, no dry layering). | Chorus, Ensemble, Vibrato (manual; read shows `Chorus`; order UNCONFIRMED) | `Chorus` |
| `Rate` | Modulation rate in Hz. | read shows `0.90 Hz`; range UNCONFIRMED | `0.50 Hz` |
| `Amount` | Modulation depth on the delay times. | read shows `50 %` | `50 %` |
| `Feedback` | Output fed back; more = harsher, more harmonics. Disabled in Vibrato. | read shows `0.0 %` | `0.0 %` |
| `FB Invert` | Inverts feedback: hollow sound at high feedback. | Off, On | `Off` |
| `Delay Time` | Chorus mode: Auto (scales with Amount) or a fixed time (stable, less phasing; good for bass). | read shows `20 ms`; list UNCONFIRMED | Auto (text UNCONFIRMED) |
| `Delay Taps` | Chorus mode: one or two taps. | read shows `2` | `2` |
| `Offset` | Vibrato mode: L/R phase offset; 180° fully out of phase. | read shows `0.0°` | `0.0°` |
| `Shape` | Vibrato mode: sine (0 %) to triangle (100 %). | read shows `0.0 %` | `0.0 %` |
| `HP On` | High-pass: no modulation below `HP Freq`. | Off, On | `On` |
| `HP Freq` | High-pass frequency. | 20.0 Hz to 2.00 kHz (manual); read shows `50.0 Hz` | `200 Hz` |
| `Width` | Chorus/Ensemble: wet width, 0 % mono, 100 % equal mid/side, 200 % twice as loud in the sides. | 0 % to 200 % (manual) | `100 %` |
| `Warmth` | Slight distortion and filtering. | read shows `0.0 %` | `0.0 %` |
| `Output` | Gain on the processed signal. | read shows `0.0 dB` | `0.0 dB` |
| `Dry/Wet` | Dry/wet. Disabled in Vibrato. | read shows `50 %` | `30 %` |

## Recipes by role

### chord-chop
Mochakk-style, as on the "Da Fonk" remake's sample: full depth at a very slow rate. Why: a slow, deep chorus makes a
chopped chord sample swim and widen without audible wobble.
- `Mode`: `Chorus`
- `Rate`: `0.10 Hz`
- `Amount`: `100 %`
- `Width`: `100 %`
- `Feedback`: `0.0 %` · `Warmth`: `0.0 %` · `Output`: `0.0 dB`
- `HP On`: `On` · `HP Freq`: `150 Hz`
- `Dry/Wet`: `30 %`
Move first: `Dry/Wet` (the remake moved it between 50 % and 27 %).

### pad
Ensemble for a thick, string-machine pad. Why: three evenly phased lines give a smooth, wide bed.
- `Mode`: `Ensemble`
- `Rate`: `0.60 Hz`
- `Amount`: `60 %`
- `Width`: `130 %`
- `HP On`: `On` · `HP Freq`: `250 Hz`
- `Dry/Wet`: `40 %`
Move first: `Width`, then `Rate`.

### stab
A light chorus on a synth stab for width (Ben Rau: chorus "for width" as part of making a preset your own). Why: a
little width keeps the stab big next to a mono kick and bass.
- `Mode`: `Chorus`
- `Rate`: `0.80 Hz` · `Amount`: `35 %`
- `HP On`: `On` · `HP Freq`: `300 Hz`
- `Dry/Wet`: `20 %`
Move first: `Dry/Wet`.

### bass-top
Only on a bass layer's top, with the low end out of the modulation. Why: a fixed delay time keeps a bass chorus stable
(manual); the high-pass keeps the sub mono. Kolter tried chorus on a bass layer and it "didn't need" it: try it off first.
- `Mode`: `Chorus`
- `Delay Time`: a fixed value, start `10 ms` (list UNCONFIRMED)
- `Amount`: `25 %` · `Rate`: `0.50 Hz`
- `HP On`: `On` · `HP Freq`: `400 Hz`
- `Dry/Wet`: `25 %`
Move first: `HP Freq` (raise until the low end stops moving).

### vocal
"Very, very lightly": a touch of ensemble detune pushes a vocal out to the sides (Disclosure).
- `Mode`: `Ensemble` · `Rate`: `0.40 Hz` · `Amount`: `30 %`
- `HP On`: `On` · `HP Freq`: `300 Hz`
- `Dry/Wet`: `12 %`
Move first: `Dry/Wet`.

### lead
Vibrato for a wobbly, tape-like lead or organ. Why: pitch modulation with no dry layer.
- `Mode`: `Vibrato`
- `Rate`: `5.00 Hz` · `Amount`: `15 %`
- `Shape`: `0.0 %` · `Offset`: `0.0°`
Move first: `Amount` (Dry/Wet does nothing in this mode).

## Pro settings seen

- Mochakk "Da Fonk" remake, the sample's Chorus-Ensemble: Classic mode (Live 12's `Chorus`), Rate 0.10 Hz, Amount 100 %, Width 100 %, Feedback 0.0 %, Warmth 0.0 %, Output 0.0 dB, high-pass off; Dry/Wet moved between 50 % and 27 %. Rhodes Da Fonk 07:45–07:56 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C33)
- Same remake's chain: EQ Eight → Overdrive → Phaser-Flanger → Chorus-Ensemble → Auto Filter → Compressor (keyed from the Drum Rack) → Utility. Rhodes Da Fonk 05:37 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C23)
- On a synth: Utility gain down, EQ, Chorus-Ensemble for width, EchoBoy, Erosion. Grouse Breakdown 41:10–41:55 (dojo-music-ben-rau-signed-this-track-full-breakdown C62)
- Ensemble "very, very lightly": detunes a bit and pushes things to the sides. Disclosure Ultimatum 1:36:56–1:37:15 (disclosure-disclosure-ultimatum-breakdown-breakbeat-twitch-production-part2 C61)
- Keep a sine synth mono, its built-in chorus off, until his own chorus. Disclosure Logic Template 1:29:49–1:30:05 (music-production-streams-disclosure-built-a-logic-template-for-you-guys C104)
- A bass layer: chorus and phaser tried, not needed. Kolter Plastic 25:53–27:13 (kolter-track-breakdown-kolter-plastic-jam C30)

## Pitfalls

- Pro screenshots show a "Classic" mode; Live 12 reads `Chorus`. Use `Chorus`.
- `Dry/Wet` and `Feedback` are disabled in `Vibrato`.
- `Delay Time` and `Delay Taps` act only in Chorus mode; `Offset` and `Shape` only in Vibrato.
- Chorus is a comb filter when summed to mono: check stabs and pads in mono, keep `HP On` with the sub below the cut.
- `Feedback` above about 90 % with `FB Invert` bursts into oscillation (a manual tip; a trap if unintended).

## Sources

- Live 12 Reference Manual, 29.8 Chorus-Ensemble: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#chorus-ensemble
- Parameter names, read values: `_sources/live12_params.json` → `Chorus2` (banks and read).
- Pro settings: `dj learn find Chorus-Ensemble` (macwhite repo, 29.11.2026).
