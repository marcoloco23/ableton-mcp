# Phaser-Flanger
Class: `PhaserNew` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#phaser-flanger (29.29 Phaser-Flanger)

## What it is for

One device with three modes: Phaser (moving notches from all-pass filters), Flanger (a swept comb filter from a short
modulated delay with feedback) and Doubler (stacked, time-modulated copies, like double-tracking). Two LFOs and an
envelope follower drive it; Safe Bass keeps the low end out. In house: a slow phaser on chord samples and pads
(Kolter runs one at about 80 % on a chord sample), a phaser on extra claps, and a flanger or Doubler switched on for a
drop or as a transition sweep.

## Controls

Names from Live's bank map; no read from Marc's set, so the display formats are UNCONFIRMED.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Mode` | Phaser, Flanger, Doubler. | manual items; order and spelling UNCONFIRMED | `Phaser` |
| `Notches` | Phaser: number of all-pass notches. | UNCONFIRMED (lessons show 4) | `4` |
| Center (name UNCONFIRMED) | Phaser: centre frequency of the notches. | lessons show `1.00 kHz` | `1.00 kHz` |
| Spread (name UNCONFIRMED) | Phaser: distance between notches. | lessons show `50 %` | `50 %` |
| Blend (name UNCONFIRMED) | Phaser: modulation routed to Center (0.0) or Spread (1.0). | 0.0 to 1.0 (manual) | `0.00` |
| Time (name UNCONFIRMED) | Flanger/Doubler delay time. | UNCONFIRMED | |
| `LFO Amount` | Panel "Amount": modulation depth (both LFOs). | lessons 77 % to 100 % | `80 %` |
| `LFO 1 Synced` | Main LFO rate when synced. | lessons show `2`, `4` (meaning of the number UNCONFIRMED) | |
| LFO 1 sync switch / Freq (names UNCONFIRMED) | Main LFO synced or free in Hz. | lessons show `0.09 Hz` | `0.10 Hz` |
| `LFO Wave` | Main LFO shape: Sine, Triangle (default), Saw Up, Saw Down, Rectangle, Random, Random S&H, Triangle Analog, Triangle 8, Triangle 16. | manual; order UNCONFIRMED | `Triangle` |
| `LFO Morph` | Likely the panel's Duty Cycle (squeezes the waveform; mapping UNCONFIRMED). | | `0 %` |
| `LFO Stereo Mode` | Phase or Spin: how left and right LFOs differ. | Phase, Spin | `Phase` |
| `LFO Spin` | Spin mode: detunes the L/R LFO rates. | | `0 %` |
| `LFO Blend` | Likely the panel's LFO2 Mix: 0 % main LFO only, 100 % LFO2 only (mapping UNCONFIRMED). | | `0 %` |
| `LFO 2 Sync`, `LFO 2 Synced` | LFO2 (always triangle) synced and its rate. | | |
| `Env Enabled`, `Env Amount`, `Env Attack`, `Env Release` | Envelope follower: input level modulates the effect (negative Amount inverts). | | Off |
| `Safe Freq` | Safe Bass high-pass: no effect below this frequency. | 5 Hz to 3000 Hz (manual) | `150 Hz` |
| `Feedback` | Output fed back; stronger comb and resonance. | lessons 0 % to 89 % | `30 %` |
| `FB Invert` | Inverts feedback: hollow sound. | Off, On | `Off` |
| `Warmth` | Slight distortion and filtering. | | `0 %` |
| `Output` | Gain on the processed signal. | | `0.0 dB` |
| `Dry/Wet` | Dry/wet. 100 % on a return. | | per recipe |

## Recipes by role

### chord-chop
Kolter's chord-sample phaser (H&K). Why: a slow, deep phaser keeps a looped chord moving across 16 bars without
changing its notes.
- `Mode`: `Phaser`
- `Notches`: `4` · Center `1.00 kHz` · Spread `50 %` (names UNCONFIRMED)
- `LFO Amount`: `81 %`
- `Feedback`: `30 %`
- `Safe Freq`: `150 Hz`
- `Dry/Wet`: `78 %`
Move first: `Dry/Wet` ("dialed up to 78 %"), then the LFO rate.

### pad
A very slow sweep on a pad (Kolter's pad phaser at 0.09 Hz). Why: one sweep every ten seconds or so is felt, not heard.
- `Mode`: `Phaser` · `Notches`: `4`
- LFO free at `0.09 Hz` (name UNCONFIRMED)
- `LFO Amount`: `77 %`
- `Dry/Wet`: `50 %` (Kolter had it at 100 % but switched the device off)
Move first: `Dry/Wet`.

### drums
On an extra clap layer, then a filter after it (Kolter, Fame). Why: a phaser on a layer gives the clap a moving,
metallic edge while the main clap stays clean.
- `Mode`: `Phaser`
- `LFO Amount`: `100 %` (which control Kolter set to "100 %" is UNCONFIRMED)
- `Feedback`: `40 %`
- `Safe Freq`: `300 Hz`
- `Dry/Wet`: `100 %` on the layer, automated if needed
Move first: `Feedback`.

### build
Doubler with high feedback as a transition (Zdrewe, after a trick he credits to jabeau_), or a flanger switched on for
the drop (Disclosure). Why: a synced Doubler at high feedback gives a swirling, pitched sweep into the change.
- `Mode`: `Doubler`
- `LFO 1 Synced`: `4` (as in Zdrewe's frame; what 4 means UNCONFIRMED)
- `LFO Amount`: `100 %`
- `Feedback`: `89 %`
- `Warmth`: `0 %` · `Output`: `0.0 dB`
- `Dry/Wet`: automate `0 %` → `100 %` over the last 4 bars, off on the drop
Move first: `Feedback` (watch the level: high feedback jumps in volume).

### texture
A slow flanger on the whole loop or a group ("a slow-moving flanger on the whole thing", Disclosure). Why: a comb
sweep adds movement to a static section.
- `Mode`: `Flanger`
- LFO free at `0.10 Hz`
- `LFO Amount`: `60 %` · `Feedback`: `50 %`
- `Safe Freq`: `200 Hz`
- `Dry/Wet`: `35 %`
Move first: `Dry/Wet`.

## Pro settings seen

- Chord sample chain: ping-pong Delay, Amp, Utility mono, filters, then Phaser-Flanger Phaser mode, Notches 4, Center 1.00 kHz, Spread 50 %, Amount 81 %, Feedback 30 %, Dry/Wet 78 %, then a little Auto Pan. Kolter HK 16:01–16:41 (kolter-track-breakdown-h-k-first-summer C19)
- After the pad: Phaser-Flanger (off) Phaser, Notches 4, Center 1.00 kHz, Freq 0.09 Hz, Amount 77 %, Dry/Wet 100 %. Kolter Scratch Minimal 39:17–39:54 (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C19)
- Additional claps: a Phaser "just put to 100 %" then a filter, with a Dry/Wet lane. Kolter Fame 36:50–37:04 (kolter-track-breakdown-kolter-15-seconds-of-fame C44)
- Doubler mode on a synced Rate 4, Amount 100 %, Feedback 89 %. Zdrewe Transitions 06:28 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C37)
- Before his changes: Notches 4, Center 1.00 kHz, Spread 50 %, Blend 0.00, Rate 2 synced, Amount 100 %, Feedback 0.0 %, Dry/Wet 100 %. Zdrewe Transitions 06:00–06:09 (zdrewe-how-to-avoid-boring-transitions-in-ableton-live C25)
- In the Mochakk "Da Fonk" remake chain: EQ Eight → Overdrive → Phaser-Flanger → Chorus-Ensemble → Auto Filter → Compressor. Rhodes Da Fonk 05:37 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C23)
- Flanger, chorus or phaser switched on for the drop. Disclosure Talk 05:42–05:46 (disclosure-disclosure-talk-with-khalid-twitch-breakdown C38)

## Pitfalls

- Center, Spread, Blend, Time, the LFO 1 sync switch and Freq are not in the bank map: read the device with
  `live_track` to get their API names before setting them.
- High `Feedback` can jump the level fast (manual warning), more so with `FB Invert`. Automate it with the meter in view.
- In Doubler mode, high feedback makes audible delays that continue after playback stops.
- `Env Amount` does nothing until `Env Enabled` is on.
- A phaser or flanger is a comb in mono: check the low end; `Safe Freq` keeps the bass and kick out of it.
- `LFO Morph` (Duty Cycle) does not affect the Random and Random S&H waves (manual).

## Sources

- Live 12 Reference Manual, 29.29 Phaser-Flanger: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#phaser-flanger
- Parameter names: `_sources/live12_params.json` → `PhaserNew` (banks only).
- Pro settings: `dj learn find Phaser-Flanger` (macwhite repo, 29.11.2026).
