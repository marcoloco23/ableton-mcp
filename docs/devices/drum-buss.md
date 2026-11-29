# Drum Buss
Class: `DrumBuss` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#drum-buss

## What it is for

Analog-style drum processor: a fixed compressor, three distortion types, mid-high crunch, a transient shaper and a
tuned low-end resonator ("Boom"). In house it is the fast way to give drums body and glue, and (Kolter's favourite)
to give a bass a "nice little push" with Soft drive at partial wet.

## Controls

Names from `_sources/live12_params.json` (bank map and a read). The manual gives no numeric ranges; ranges marked
UNCONFIRMED are general knowledge.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Trim` | Cuts the input before processing. | dB, shown `-6.00 dB` (max 0 dB, UNCONFIRMED) | `0.00 dB`; down if Drive gets harsh |
| `Compressor On` | Fixed compressor before the distortion: fast attack, medium release, moderate ratio, "ample makeup gain". | `Off` / `On` | `Off` on a bass or a mixed group; `On` to even out a sub (Palms Trax) |
| `Drive` | Input drive into the distortion. | %, shown `20 %` (0-100 %, UNCONFIRMED) | `20 %` |
| `Drive Type` | Soft = waveshaping, Medium = limiting, Hard = clipping with bass boost. | `Soft` shown; `Medium`, `Hard` from the manual and screens (index order UNCONFIRMED) | `Soft` |
| `Crunch` | Sine-shaped distortion on the mid-highs. | %, shown `0.0 %` | `0.0 %`, up to `17 %` on drums |
| `Damping Freq` | Low pass after the distortion, removes fizz. | Hz/kHz, shown `10.5 kHz`, `16.0 kHz`; screens `9.20 kHz` to `20.0 kHz` | `9.20 kHz` |
| `Transients` | Above 100 Hz: positive = more attack and sustain (punchy); negative = attack, less sustain (tight, less room). | shown `0.00` (about -1 .. 1, UNCONFIRMED) | `0.00` |
| `Boom Amt` | Level of the tuned low-end resonator. | %, shown `0.0 %` | `0.0 %` except on a kick |
| `Boom Freq` | Resonator frequency. | Hz, shown `50.0 Hz` (range UNCONFIRMED) | the kick's fundamental |
| `Boom Decay` | Decay of the lows; with Boom 0 % it shapes only the incoming lows. | %, shown `60 %`; screens `100 %` | `100 %` |
| `Boom Audition` | Solo the Boom result (headphone icon). | `Off` / `On` | `Off` |
| `Output` | Gain after processing. | dB, shown `-5.30 dB` | match bypass level |
| `Dry/Wet` | Processed vs dry. | %, shown `100 %` | see recipes |
| Force To Note | Tunes Boom Freq to the nearest MIDI note. | name UNCONFIRMED (not in the JSON) | |

## Recipes by role

### drums
Drum group or top-loop body and glue.
- `Drive Type`: `Soft`
- `Drive`: `20 %`
- `Crunch`: `17 %`
- `Damping Freq`: `9.20 kHz`
- `Transients`: `0.00`
- `Boom Amt`: `0.0 %`
- `Compressor On`: `Off`
- `Dry/Wet`: `67 %`
- `Output`: match the bypassed level

Why: Kolter's and Taro's group settings: modest drive mixed in, Glue Compressor after it. Move first: Dry/Wet,
then Crunch for hat/clap bite. Kick variant: Drum Buss on the kick with `Boom Amt` `45 %`, `Boom Freq` at the kick's
note (Taro: `48.0 Hz`, Boom 54 %, wet 55 %), check against the sub so the two do not stack.

### bus
FX or percussion bus glue, barely there.
- `Drive Type`: `Soft`
- `Drive`: `7.0 %`
- `Crunch`: `2.4 %`
- `Damping Freq`: `14.9 kHz`
- `Boom Amt`: `0.0 %`
- `Dry/Wet`: `100 %`

Why: Durosai's FX / GLITCH bus (Drum Buss then Glue Compressor). Snowden's template: `Drive` `20 %`, `Dry/Wet` `9.4 %`
on every drum track, "a marginal difference". Move first: Drive.

### bass-top
The Kolter "push" on the bass, or on a top layer for harmonics.
- `Drive Type`: `Soft`
- `Drive`: `20 %`
- `Crunch`: `0.0 %`
- `Damping Freq`: `9.20 kHz`
- `Boom Amt`: `0.0 %`
- `Compressor On`: `Off`
- `Dry/Wet`: `71 %`

Why: Kolter's Diva bass, word for word; lower `Damping Freq` if it gets harsh. John Summit runs `Crunch` `29 %` at
`100 %` wet with Damp open (`20.0 kHz`) for a dirtier tech-house bass. Lead variant: `Drive` `9.5 %`, `Dry/Wet` `80 %`
(Kolter Plastic).

## Pro settings seen

- Bass push: Drive 20 %, Soft, Crunch 0.0 %, Damp 9.20 kHz, Boom 0.0 %, Freq 50.0 Hz, Decay 100 %, Trim 0.00 dB,
  Transients 0.00, Dry/Wet 71 %. Kolter Remix 05:40–05:59 (dojo-music-how-to-remix-basslines-kolter C21; C15)
- Drum group: Drive 20 %, Soft, Crunch 17 %, Damp 9.20 kHz, Boom 0.0 %, Dry/Wet 67 %, after an EQ shelf cut at
  6.96 kHz -4.09 dB. Kolter Scratch Minimal 55:48–57:35
  (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C29)
- Kick: Drive 13 % Soft, Crunch 0.0 %, Damp 9.20 kHz, Boom 45 %, Freq 50.0 Hz, Decay 100 %, Dry/Wet 100 %
  (activator possibly off, UNCONFIRMED). Kolter HK 02:45–02:57 (kolter-track-breakdown-h-k-first-summer C28)
- Lead: Drive 9.5 %, Soft, Dry/Wet 80 % "for harmonics and grit". Kolter Plastic 19:07–19:20
  (kolter-track-breakdown-kolter-plastic-jam C44)
- Bass: Drive 20 %, Soft, Crunch 29 %, Damp 20.0 kHz, Comp off, Dry/Wet 100 %. Summit Tech House Pros 01:12–01:16
  (john-summit-how-to-make-tech-house-like-the-pros C17)
- Sub evened out by the compressor: Drive 20 %, Medium, Crunch 43 %, Comp on, Out -8.11 dB, Dry/Wet 100 %. Earle Palms
  Trax 09:54–10:20 (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C28)
- Drum group: Drive 0.262, Dry/Wet 0.508 (stored), compressor off, then Glue "Drum - Full Parallel" at 81 %. Stones
  Taro T1 (als-ableton-taro-pack C15); kick: Boom 48 Hz, Boom 0.54, Decay 0.406, Dry/Wet 0.547, Stones Taro T2 (C16)
- FX bus: Drive 7.1 %, Soft, Crunch 2.4 %, Damp 14.9 kHz, Boom 0.0 %, Decay 100 %, Dry/Wet 100 %. Durosai Ear Candy
  09:40 (durosai-ear-candy-for-minimal-house-using-cinematic-fx C30)
- Every drum track: Drive 20 % Soft, Damp 9.20 kHz, Dry/Wet 9.4 %. Snowden Digitise 07:32–07:42
  (super-serious-coaching-track-breakdown-danny-snowden-digitise-locus C47)

## Pitfalls

- `Compressor On` adds makeup gain: the level jumps. Compensate with `Output` and A/B at matched level.
- `Drive Type` `Hard` adds bass boost; on a bass or a full group the low end grows.
- `Boom Amt` adds a tuned sub. On anything but a kick it stacks with the bassline; tune `Boom Freq` to the kick
  (Force To Note) and check with `Boom Audition`.
- The API names differ from the panel labels: the panel's Comp is `Compressor On`, Damp is `Damping Freq`, Boom is
  `Boom Amt`, Freq is `Boom Freq`, Decay is `Boom Decay`.
- `Drive Type` is a menu; pass the word (`"Soft"`). Whether its raw value is an index Live calls quantized is
  UNCONFIRMED.
- `.als` files store Drive and Dry/Wet as 0..1 (Taro's 0.262 = 26 %); the live tools want `"26 %"`.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.12 Drum Buss:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#drum-buss
- `_sources/live12_params.json` (`DrumBuss`).
- `dj learn find "Drum Buss"`, `dj learn find "Drum Buss bass"` (citations above).
