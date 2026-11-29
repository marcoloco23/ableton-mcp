# Hybrid Reverb
Class: `Hybrid` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#hybrid-reverb (29.23 Hybrid Reverb)

## What it is for

Two reverbs in one: a convolution engine (recorded spaces and odd impulse responses) and an algorithmic engine
(Dark Hall, Quartz, Shimmer, Tides, Prism), run alone, in series or in parallel, then a 4-band EQ, a Vintage
degrader and Bass Mono. In house it sits pads back in the mix inside a rack at about a third wet (Ben Rau), and adds
short "ghost" ambience to drums (Prism, or a small room IR). It costs much more CPU than Reverb; use Reverb when a
plain room or plate will do.

## Controls

Only the names in Live's bank map are confirmed (no read from Marc's set). The rest are UNCONFIRMED.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Send Gain` | Gain into the reverb engines; the dry signal is untouched. | UNCONFIRMED | `0.0 dB` |
| `Predelay` | Time before the reverb starts. Natural: 1 ms to 25 ms. | UNCONFIRMED | `10.0 ms` |
| `Predelay Sync` | Predelay in ms or in beats. | UNCONFIRMED items | ms |
| `Predelay FB` | Feedback of the predelay (echoes into the reverb). | UNCONFIRMED | `0 %` |
| `Routing` | Serial (convolution into algorithm), Parallel, Algorithm only, Convolution only. | Serial, Parallel, Algorithm, Convolution (manual; spelling/order UNCONFIRMED) | `Algorithm` |
| `Blend` | Balance of convolution and algorithm in Serial/Parallel (manual writes 100/0 … 0/100). No effect in the single-engine modes. | display format UNCONFIRMED | |
| `Algo Type` | Algorithm: Dark Hall, Quartz, Shimmer, Tides, Prism. | manual order; index order UNCONFIRMED | `Dark Hall` |
| `Decay` | Algorithm tail time (to -60 dB). | UNCONFIRMED | per recipe |
| `Size` | Algorithm room size. | UNCONFIRMED | |
| `DH Shape` | Dark Hall Shape: small/resonant to large/diffuse. | UNCONFIRMED | |
| `DH BassMult` | Dark Hall low-end decay multiplier. | UNCONFIRMED | |
| `DH Bass X` | Dark Hall low-end crossover. | UNCONFIRMED | |
| `Pr Low Mult` | Prism low-end decay multiplier. | UNCONFIRMED | |
| `Width` | Panel "Stereo": wet width, 0 % mono, above 100 % wider. | UNCONFIRMED max | `100 %` |
| `Vintage` | Degrades like old digital reverbs (lower sample rate/bit depth). Manual names Subtle, Old, Older, Extreme. | items/off state UNCONFIRMED | off |
| `EQ Pre Algo` | EQ before the algorithm instead of after both engines. | Off, On | `Off` |
| `EQ Lo Type`, `EQ Lo Freq`, `EQ Low Gain` | Low band: pass filter (6 to 96 dB/oct) or shelf. | UNCONFIRMED items | high-pass ~`200 Hz` |
| `EQ Hi Type`, `EQ Hi Freq`, `EQ Hi Gain` | High band: pass filter or shelf. | UNCONFIRMED items | |
| `EQ Peak 1 Freq/Q/Gain`, `EQ Peak 2 Freq/Q/Gain` | Two peak bands. | UNCONFIRMED | |
| `Dry/Wet` | Dry/wet. 100 % on a return. | | insert `25 %` |
| Freeze, Freeze In (name UNCONFIRMED) | Freeze: infinite decay, input ignored. Freeze In: adds input to the frozen tail (it builds up). | | |
| Bass Mono (name UNCONFIRMED) | Mono below 180 Hz on the output. | | On |
| Damping, Mod, Diffusion, Pitch, Shimmer, Lo Damp, Distance, Wave, Tide, Rate, High Mult, X over; convolution Attack/Decay/Size (names UNCONFIRMED) | Per-algorithm and IR controls (see the manual). | | |

The impulse response (category and file) is picked in the device's menus; whether the API exposes it is UNCONFIRMED.

## Recipes by role

### pad
Inside an Audio Effect Rack or on the pad's own track (Ben Rau). Why: about a third wet, you hear the pad and its
space clearly; a high-pass on the reverb keeps the low mids clean.
- `Routing`: `Algorithm` · `Algo Type`: `Dark Hall`
- `Predelay`: `20.0 ms`
- `Decay`: `3.50 s` (display format UNCONFIRMED)
- `EQ Lo Type`: high-pass (item text UNCONFIRMED) · `EQ Lo Freq`: `250 Hz`
- Bass Mono: On
- `Dry/Wet`: `33 %`
Move first: `Dry/Wet`, then `Decay`.

### drums
On hats, snare or even the kick, as inserts (Ableton's Taro pack: kick 23 %, hats 31 % and 50 %, snare 31 %). Why:
a short, bright "ghost" reverb adds depth without a tail; Prism is made for short decays on transients (manual).
- `Routing`: `Algorithm` · `Algo Type`: `Prism`
- `Decay`: `0.80 s` (format UNCONFIRMED)
- `Size`: small (about a third of the range)
- `EQ Lo Type`: high-pass · `EQ Lo Freq`: `300 Hz` (on a kick: keep the sub dry with Bass Mono on, as Taro does with a Utility Bass Mono at 84.2 Hz after)
- `Dry/Wet`: `25 %` (hats 31 %)
Move first: `Dry/Wet`, then `Decay`.

### texture
Shimmer with low diffusion as a dub-like echo, or Freeze In for a building drone. Why: the manual notes Shimmer's
Diffusion below 10 % gives dub-like delays ("very fun on drums"); Freeze In piles the input onto a held tail.
- `Routing`: `Algorithm` · `Algo Type`: `Shimmer`
- Diffusion (name UNCONFIRMED): `8 %`
- Shimmer (name UNCONFIRMED): `30 %` · Pitch (name UNCONFIRMED): `12 st`
- `Decay`: `5.00 s`
- `Dry/Wet`: `40 %`
Move first: Shimmer amount.

### build
Freeze In on the last bars of a build. Why: each new hit adds to a frozen wash that grows to the drop.
- `Algo Type`: `Dark Hall` · `Decay`: `6.00 s`
- automate Freeze On and Freeze In On over the last 2 bars, both Off on the drop
- `Dry/Wet`: `50 %` rising to `80 %`
Move first: when Freeze In starts.

## Pro settings seen

- Hybrid Reverb at 33 % dry/wet inside an Audio Effect Rack on a group, so the reverb doesn't outdo the sample. Grouse Breakdown 10:33–11:10 (dojo-music-ben-rau-signed-this-track-full-breakdown C19)
- On the pad, Hybrid Reverb sits it back in the mix (with a little EchoBoy). Grouse Breakdown 46:03–46:28 (dojo-music-ben-rau-signed-this-track-full-breakdown C69)
- Kick chain: Simpler → Hybrid Reverb on the kick at 23 % wet (algorithm decay 1.81, .als value) → Utility Bass Mono 84.2 Hz → Drum Buss Boom 48 Hz. Stones Taro T2 (als-ableton-taro-pack C16)
- Every reverb is an insert: Hybrid Reverb on kick (23 %), hat racks (31 % and 50 %), snare (31 %, after a Delay at 31.7 % filtered at 550 Hz). Stones Taro T14, T15 (als-ableton-taro-pack C18)
- Freeze holds the reverb; Freeze In adds the input to the frozen reverb so it builds up. Web Music Layer C26 (web-music-layer C26)

## Pitfalls

- CPU: the convolution engine and long algorithm decays are heavy. Several instances on hats and pads add up; Reverb is
  much cheaper.
- `Blend` does nothing when `Routing` is `Algorithm` or `Convolution`.
- `Decay` and `Size` in the bank map are the algorithm's. The convolution engine's Attack/Decay/Size have other,
  UNCONFIRMED API names; read the device with `live_track` before setting them.
- Freeze ignores input; Freeze In on top keeps adding it and the level rises. Watch the meter.
- `Width` above 100 % widens the wet signal; Bass Mono (below 180 Hz) keeps a kick or bass reverb mono-safe.
- The algorithm parameters change with `Algo Type`; a parameter set for Dark Hall may do nothing in Prism.
- On a return, `Dry/Wet` must be `100 %`; `Send Gain` only scales what enters the engines.

## Sources

- Live 12 Reference Manual, 29.23 Hybrid Reverb: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#hybrid-reverb
- Parameter names: `_sources/live12_params.json` → `Hybrid` (banks only).
- Pro settings: `dj learn find "Hybrid Reverb"` (macwhite repo, 29.11.2026).
