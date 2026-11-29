# Vocoder
Class: `Vocoder` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#vocoder

## What it is for
Imposes the amplitude contour of one signal (the **modulator**, on the track where Vocoder sits) on the spectrum of
another (the **carrier**), through two matched band-pass filter banks. Carriers: internal Noise, an External track,
the Modulator itself, or a Pitch Tracking oscillator. In house: the Disclosure-style vocoder that plays the chords
with a vocal's rhythm, drums or claps "playing" a pad, a noise-carrier sweep (Josh Butler), and a formant shifter
for vocal chops. Not in Intro/Lite editions.

## Controls

Names are in Live 12's bank map (`banks` in `_sources/live12_params.json`) unless marked. No `read` exists for this
class: display formats are UNCONFIRMED unless the manual or a lesson frame shows them. Read with `live_track` first.

### Carrier and routing
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Carrier chooser | Noise, External, Modulator, Pitch Tracking (manual) | (name UNCONFIRMED; may not be an automatable parameter) | External |
| Audio From (track + tap point) | External carrier source; manual: choose Post FX | routing, not a device parameter (UNCONFIRMED how to set via MCP) | the chord synth track, Post FX |
| `Ext. In Gain` (names) | Gain of the external carrier input | dB | |
| `Noise Rate` | Noise carrier: X axis, downsampling | UNCONFIRMED | |
| `Noise Crackle` | Noise carrier: Y axis, density | UNCONFIRMED | |
| `Upper Pitch Detection`, `Lower Pitch Detection` | Pitch Tracking: limits of the tracked range | Hz | around the singer's range |
| `Oscillator Pitch` | Pitch Tracking: coarse tune of the oscillator | st | `0` |
| `Oscillator Waveform` | Pitch Tracking: saw or one of three pulses (manual; item text UNCONFIRMED) | | saw |
| `Enhance` | Normalizes carrier spectrum/dynamics: brighter, more intelligible | Off / On | On |

### Filter bank
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Bands | Number of bands; more = more accurate, more CPU | (name UNCONFIRMED; a frame shows `20`) | `20` |
| `Lower Filter Band`, `Upper Filter Band` | Range the bands cover | Hz (frame: `80 Hz` .. `12.0 kHz`) | `80 Hz`, `12.0 kHz` |
| `Filter Width` | Band width ("BW"); 100 % is the most accurate | % (frame: `100 %`) | `100 %` |
| `Precise/Retro` | Precise: equal bands; Retro: narrower, louder high bands | Precise / Retro | Precise |
| `Gate Threshold` | Bands below this are silent (cuts noise between words) | dB | low |
| `Formant Shift` | Shifts the carrier's filter bank up/down; changes apparent voice gender | frame: `0.00` | `0.00` |

### Envelope and voicing
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Envelope Depth` | How much of the modulator's envelope is applied: 0 % none, 100 % classic, 200 % only peaks | 0..200 % (manual) | `100 %` |
| `Attack Time` | Response to rising level; very fast keeps transients but may distort | ms (frame: `1.00 ms`) | `2.00 ms` |
| `Release Time` | Response to falling level | ms (frame: `98.5 ms`) | `100 ms` |
| `Unvoiced Level` | Noise for unpitched parts ("s", "f") | UNCONFIRMED | some |
| `Unvoiced Sensitivity` | Detection: 0 % never, 100 % always on | % (manual) | `50 %` |
| `Unvoiced Speed` | Fast / Slow switching voiced/unvoiced | Fast / Slow (manual) | Fast |
| `Mono/Stereo` | Mono; Stereo (mono modulator, stereo carrier); L/R (both stereo) (manual) | | Stereo |
| `Output` | Output level (manual: "Level") | dB | `0 dB` |
| `Dry/Wet` | Mix | 0..100 % | `100 %` |

(names) = in the `names` list of `live12_params.json`: Live 12's own remote-script parameter-name table.

## Recipes by role

### vocal
Disclosure's vocoder chords: the vocal (modulator) on the Vocoder track, the chord synth (carrier) on another track,
played legato:
- Carrier chooser: External; Audio From: the chord synth track, Post FX
- carrier synth: bright and harmonically rich (a saw pad, e.g. Analog or Wavetable); the synth track itself muted or
  sent to no output so only the vocoded sound is heard
- `Enhance`: On
- `Lower Filter Band`: `80 Hz`
- `Upper Filter Band`: `12.0 kHz`
- `Filter Width`: `100 %`
- `Envelope Depth`: `100 %`
- `Attack Time`: `2.00 ms`
- `Release Time`: `100 ms`
- `Unvoiced Level`: raise until "s" sounds come back
- `Dry/Wet`: `100 %`
After it: a hard compressor (Disclosure treats the vocoder as a synth: "no peaks and troughs", the vocal carries the
feel) and some echo. Why: the carrier must be bright, or the vocoder cannot pass the highs and the words vanish
(Kolter Dive 3). Move `Unvoiced Level` and `Release Time` first.

### build
Josh Butler's noise-carrier sweep ("turns the sweep into more of a white noise"):
- Carrier chooser: Noise
- Bands: `20`
- `Lower Filter Band`: `80 Hz`, `Upper Filter Band`: `12.0 kHz`
- `Filter Width`: `100 %`
- `Envelope Depth`: `81.2 %`
- `Attack Time`: `1.00 ms`
- `Release Time`: `98.5 ms`
- `Formant Shift`: `0.00`
- `Mono/Stereo`: Stereo
- `Dry/Wet`: `68.5 %`
Then, as in his chain, an Echo: 1/2 dotted both sides, Feedback 77 %, HP 188 Hz, LP 8.24 kHz, Dry/Wet 44 %.
Why: the sweep keeps its shape but turns to breathy noise. He hedges: "not something I do all the time". Move `Dry/Wet` first.

### drums
Drums or claps play a pad (Disclosure: Howard played the vocoder while the vocals and the claps went into it):
- Vocoder on the drum or clap track (modulator)
- Carrier chooser: External; Audio From: a sustained pad / chord track, Post FX
- `Envelope Depth`: `120 %`
- `Attack Time`: `1.00 ms`
- `Release Time`: `60 ms`
- `Gate Threshold`: raised until the gaps between hits are silent
- `Dry/Wet`: `40 %`
Why: the pad sounds only on the hits, in the drums' groove. Short `Release Time` keeps it tight; move it first.

### chord-chop
Formant shifter for vocal chops (manual recipe):
- Carrier chooser: Modulator
- `Envelope Depth`: `100 %`
- `Enhance`: On
- `Formant Shift`: small moves up or down, by ear
Why: changes the character (gender, size) of a chopped vocal without changing its pitch. Small values; big ones sound robotic.

## Pro settings seen
- Butler/THEOS 06:21–06:46 (dojo-music-josh-butler-theos-kick-bassline C27 noise carrier on a sweep: Carrier Noise, Bands 20, Range 80 Hz – 12.0 kHz, BW 100 %, Depth 81.2 %, Attack 1.00 ms, Release 98.5 ms, Formant 0.00, Dry/Wet 68.5 %, Stereo)
- Butler/THEOS 06:48–06:50 (dojo-music-josh-butler-theos-kick-bassline C28 "with some echo" after it: Echo 1/2 Dotted L and R, Feedback 77 %, Reverb 0.0 %, HP 188 Hz, LP 8.24 kHz, Stereo, Dry/Wet 44 %)
- Kolter Dive 3 42:53–43:42 (lessons-in-live-dive-in-live-w-kolter-part1 C25 a vocoder always needs a carrier, and a bright one; a filtered carrier makes the voice unintelligible; Carrier on screen: External; speaker UNCONFIRMED)
- Disclosure Mali Mali 3:20:34–3:20:48 (disclosure-disclosure-howard-is-here-mali-mali-breakdown-twitch-part4 C50 the vocoder plays the same chords as the Poly 6, legato; Logic EVOC 20, transferable)
- Disclosure Mali Mali 3:23:54–3:24:09 (disclosure-disclosure-howard-is-here-mali-mali-breakdown-twitch-part4 C56 compress the vocoder really hard, like a synth: the vocal carries the feel; Logic compressor, transferable)
- Disclosure Ultimatum 1:39:36–1:39:44 (disclosure-disclosure-ultimatum-breakdown-breakbeat-twitch-production-part2 C67 vocals and claps both sent into the vocoder while Howard played it)
- Disclosure Looking For Love 48:15–48:24 (disclosure-disclosure-looking-for-love-production-breakdown C73 a separate "B section vocoder" harmony for the middle eight)
- Kolter Dive 3 1:58:56–1:59:28 (lessons-in-live-dive-in-live-w-kolter-part2 C54 the track is about 80 % Ableton stock devices, including the vocoders)

## Pitfalls
- Vocoder goes on the **modulator** track (vocal/drums), not on the synth. The carrier arrives via Audio From.
- The Carrier chooser, Bands and the Audio From routing may not be automatable device parameters; `live_set` may not
  reach them (UNCONFIRMED). If not, ask Marc to set them, or use `live_lom`.
- A dark or filtered carrier = unintelligible words. Use a bright saw-based carrier and `Enhance` On.
- With External carrier, nothing sounds unless the carrier track is actually playing notes at that moment.
- The carrier track is usually still audible on its own: mute its output or route it to "Sends Only" so you hear only the vocoder.
- Pitch Tracking is monophonic and unpredictable on chords or drums; it holds the last clear pitch.
- Very short `Attack Time` / `Release Time` can distort. More bands cost CPU.
- `Envelope Depth` above 100 % keeps only the peaks; at 200 % quiet syllables vanish.
- Output level swings a lot with the carrier; put a compressor after it.

## Sources
- Live 12 Reference Manual, Vocoder: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#vocoder
  (tips: #vocoder-tips, singing synthesizer, formant shifter)
- `_sources/live12_params.json` → `Vocoder` (`banks` only)
- Live 12 remote-script parameter-name table (`names` in `live12_params.json`)
- `dj learn find Vocoder`, `"Ableton Vocoder"` (macwhite repo), citations above
