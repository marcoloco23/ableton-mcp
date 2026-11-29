# Compressor
Class: `Compressor2` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#compressor

## What it is for

Turning down whatever crosses the threshold. In house: sidechain pumping from the kick (bass top, pads, chords,
reverb returns), taming a vocal, and parallel punch on drums. For gluing a group or the master, Glue Compressor is
usually the better pick; this one is the precise, flexible one, and the only Live compressor whose sidechain source
Live's API exposes.

## Controls

Names are from `_sources/live12_params.json` (bank map and a read of Marc's set). The manual gives no numeric ranges
for this device; ranges below marked UNCONFIRMED are general knowledge of Live's Compressor.

### Main

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Threshold` | Level where compression starts. | dB, shown `-6.00 dB` (range UNCONFIRMED) | set by ear for the gain reduction you want |
| `Ratio` | Input:output above the threshold. 1 = no compression. | shown `1.43 : 1`; `inf : 1` seen on screen (Böhmer) | `4.00 : 1` |
| `Expansion Ratio` | Ratio used in Expand mode only. 1 : 1 = no expansion. | shown `1 : 1.15` | leave |
| `Model` | Detector mode: Peak (fast, precise, limiting), RMS (more musical, ignores very short peaks), Expand. | `RMS` shown; `Peak`, `Expand` spelling/order from the manual, UNCONFIRMED | `RMS`, `Peak` for pumping and drums |
| `Knee` | 0 dB = hard knee; higher = compression starts gradually below the threshold. | dB, shown `6.0 dB` | `6.0 dB` |
| `Attack` | Time to reach full compression after the threshold is crossed. | ms, shown `0.10 ms` (about 0.01–1000 ms, UNCONFIRMED) | see recipes |
| `Release` | Time to recover after the signal falls below the threshold. | ms, shown `127 ms` (about 1–3000 ms, UNCONFIRMED) | see recipes |
| `Auto Release On/Off` | Release follows the material; Release knob is then ignored. | `Off` / `On` | `Off` for pumping (you want the release time you set) |
| `Env Mode` | Lin: speed set only by Attack/Release. Log: heavily compressed peaks release faster, smoother. Hidden in the collapsed view. | `Log` shown; `Lin` spelling UNCONFIRMED | `Log` |
| `LookAhead` | Delays the signal so compression is not late. | `0 ms`, `1 ms`, `10 ms` (manual; `0 ms` shown) | `0 ms` (`1 ms` on drums if the transient clicks) |
| `Makeup` | Automatic output compensation when Threshold/Ratio change. Not available with an external sidechain. | `Off` / `On` (a switch, not dB) | `Off` |
| `Output` | Output gain. | dB, shown `0.00 dB` | match the bypassed level |
| `Dry/Wet` | 100 % = only compressed; 0 % = bypassed. Lower = parallel compression. | %, shown `100 %` | `100 %` |

### Sidechain (unfold the device with the title-bar triangle to see it)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `S/C On` | Uses the chosen source as the trigger instead of the compressed signal. | `Off` / `On` | `On` for pumping |
| `S/C Gain` | Level of the sidechain input into the detector. Does not change the source's level in the mix. | dB, shown `0.00 dB` | `0.00 dB`; raise if a quiet key will not reach the threshold |
| `S/C Mix` | Blend of sidechain and own signal as trigger. 100 % = only the sidechain. | %, shown `100 %` | `100 %` |
| `S/C Listen` | Hear only the sidechain input (the headphones button). | `Off` / `On` | `Off`; never leave it on |
| `S/C EQ On` | Trigger from one band only. | `Off` / `On` | `Off`; `On` to key off the kick inside a full drum bus |
| `S/C EQ Type` | Filter type of the sidechain EQ. | `High pass` shown (Glue also shows `Peak`); the full list and its order UNCONFIRMED | `Low pass` (spelling UNCONFIRMED) to pick the kick out of a drum group |
| `S/C EQ Freq` | Sidechain EQ frequency. | Hz, shown `80.0 Hz` | `100 Hz` with a low pass on a drum group |
| `S/C EQ Q` | Sidechain EQ Q. | shown `0.71` (in `read`, not in the bank map) | `0.71` |
| `S/C EQ Gain` | Gain for shelf/peak types. | dB, shown `0.00 dB` | `0.00 dB` |

### The sidechain source: routing, not a parameter

The "Audio From" choosers that pick the key (e.g. the KICK track, `Post FX`) are not device parameters, so `live_set`
cannot set them and `Track / input` is the wrong target (that is the track's own input, not the compressor's
sidechain). In Live's object model the native Compressor is a `CompressorDevice` with its own routing properties,
shaped like a track's input routing: `input_routing_type` (the source track) and `input_routing_channel` (`Pre FX`,
`Post FX`, `Post Mixer`), each settable to a value from `available_input_routing_types` /
`available_input_routing_channels` (Cycling '74 LOM reference, CompressorDevice). Through this MCP that is `live_lom`:

1. `live_lom("get", path="tracks[BASS TOP].devices[Compressor].available_input_routing_types")` to see the names.
2. `live_lom("set", path="tracks[BASS TOP].devices[Compressor].input_routing_type", value="KICK")`.
3. `live_lom("set", path="tracks[BASS TOP].devices[Compressor].input_routing_channel", value="Post FX")`.
4. `live_set` `BASS TOP / Compressor / S/C On` = `"On"`, then confirm with `live_audit` (its sidechain map shows what
   keys each Compressor).

The exact path syntax (`devices[Compressor]` by name) is UNCONFIRMED: read the track's devices with `live_lom` first
and use the position if the name does not resolve. Live's API does not expose this for Glue Compressor or plug-ins
(Kickstart). The source cannot be automated.

## Recipes by role

Release math: one beat in ms = 60000 / BPM. At 126 BPM a 1/4 is 476 ms, a 1/8 238 ms, a 1/16 119 ms.

### bass-top
The mid/top bass layer ducking under the kick, so the kick owns its first 1/16 (the sub is usually handled by
Kickstart or its own duck).
- `S/C On`: `On` (source KICK, `Post FX`, set by routing as above)
- `Model`: `Peak`
- `Ratio`: `4.00 : 1`
- `Attack`: `0.10 ms`
- `Release`: `120 ms`
- `Threshold`: `-20.0 dB`, then down until each kick takes 4-6 dB
- `Knee`: `6.0 dB`
- `Auto Release On/Off`: `Off`
- `Dry/Wet`: `100 %`

Why: fast attack clears the kick transient; a release near a 1/16 lets the bass breathe back before the off-beat.
Move first: Release (longer = more pump), then Threshold for depth. Check the dip with `dj produce meters` (it
measures the pump against the kick group).

### pad
A hard duck on a held pad or chord so it breathes with the kick (the classic pump).
- `S/C On`: `On` (source KICK)
- `Ratio`: `inf : 1`
- `Attack`: `0.01 ms`
- `Release`: `100 ms`
- `Threshold`: `-20.0 dB`
- `Knee`: `0.0 dB`
- `LookAhead`: `1 ms`
- `Dry/Wet`: `100 %`

Why: these are the Böhmer chords and Taro pad settings (see Pro settings): infinite ratio, near-zero attack, release
under a 1/8. Move first: Release by ear to the groove (63-120 ms), then Dry/Wet below 100 % if the pump is too obvious.

### vocal
Even out a vocal hook so it sits on top without riding the fader.
- `Model`: `RMS`
- `Ratio`: `3.00 : 1`
- `Attack`: `10.0 ms`
- `Release`: `80.0 ms` (or `Auto Release On/Off`: `On`)
- `Knee`: `6.0 dB`
- `Threshold`: down until the loud words take 3-6 dB
- `Output`: back up by the reduction

Why: 10 ms lets the consonants through (manual: 10-50 ms preserves dynamics). Target 2-3 dB on most of it, 4-6 dB on
the loud parts; Live's API gives no gain-reduction meter, so measure with `dj produce gr VOX --threshold ...`.

### drums
Parallel punch on a drum group or loop.
- `Model`: `Peak`
- `Ratio`: `4.00 : 1`
- `Attack`: `10.0 ms`
- `Release`: `60.0 ms`
- `Threshold`: down until 6-10 dB reduction
- `Output`: `+4.00 dB` (to taste)
- `Dry/Wet`: `40 %`

Why: heavy compression blended under the dry hits keeps the transient and lifts the room and tails. Move first:
Dry/Wet; very short release pumps (the manual's "sucking" effect), which can be the point on a top loop.

### bus
Light control on a music or FX bus; also the reverb-return duck.
- `Model`: `RMS`
- `Ratio`: `2.00 : 1`
- `Attack`: `10.0 ms`
- `Auto Release On/Off`: `On`
- `Knee`: `6.0 dB`
- `Threshold`: for 1-2 dB of reduction
- Reverb or FX return keyed from the drums: `S/C On`: `On`, `Ratio`: `2.00 : 1`, `Attack`: `2.00 ms`,
  `Release`: `50.0 ms`, `Threshold`: `-28.0 dB`, `Model`: `Peak` (Disclosure Latch, Point Blank).

Why: a bus wants control, not colour. For build FX, put the reverb before the compressor so the tail ducks too
(Chapman).

## Pro settings seen

- Mochakk-style chord/sample pump: Compressor keyed from the Drum Rack, `Post FX`, Ratio 4.49 : 1, Attack 5.00 ms,
  Release 20.0 ms, Threshold -19.2 dB, RMS, Knee 0.0 dB, LookAhead 0 ms, Dry/Wet 100 %; then Utility Gain 6.90 dB.
  Rhodes Da Fonk 05:37 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C23)
- Chords group: Compressor keyed from a "Sidechain" track, `Post FX`, Ratio inf : 1, Attack 0.01 ms, Release 63.2 ms,
  Threshold -8.31 dB, Knee 0.0 dB, LookAhead 1 ms, Dry/Wet 100 %. Böhmer Beyond Beliefs 14:57
  (production-music-live-ben-b-hmer-in-the-studio-beyond-beliefs-ableton-tutorial C23)
- Pad: infinite ratio, sidechain from the kick, Attack 0.01, Release 98.7 (stored values). Stones Taro T11
  (als-ableton-taro-pack C14)
- Reverb return keyed from the drums: `Pre FX`, Ratio 2.00 : 1, Attack 2.00 ms, Release 50.0 ms, Threshold -28.1 dB,
  Knee 6.0 dB, Peak, Dry/Wet 100 %. Point Blank Latch 08:09–08:25
  (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C12)
- Bass bus: Compressor keyed from a "SideChain" track, `Post FX`, sidechain filter 80.0 Hz Q 0.71, Ratio 12.6 : 1
  (digit UNCONFIRMED), Attack 0.39 ms, Release 95.2 ms, Threshold -25.5 dB, Dry/Wet 79 %. Disclosure Hangs 5/9/25 34:44
  (musical-streams-disclosure-new-music-hanggggsss-5-9-25-twitch-stream C45)
- Operator bass: Compressor keyed from "SC", Ratio 2.00:1, Attack 2.00 ms, Release 50.0 ms. Producer Notes You & Me
  04:05–04:10 (producer-notes-by-fran-ois-tutorial-flume-disclosure-you-me-flume-remix-ableton-live-9 C13)
- Sidechain on the bass before the EQ, then an LA-2A style compressor: Compressor from the kick, `Post FX`, RMS,
  Release 113 ms. RPM Workshop 2 56:03–56:42 (repopulate-mars-rpm-free-production-workshop-2-lee-foss-john-summit-latmun C47)
- Build FX: reverb before the compressor so the tail is sidechained too. Chapman 04:49–05:24
  (dojo-music-how-i-build-tension-before-the-drop-max-chapman C7)
- Master reference chain: Compressor Ratio 2.00:1, Attack 2.00 ms, Release 50.0 ms, Knee 6.0 dB, Peak, Makeup on,
  Dry/Wet 100 %. Dennis Quin SL 04:38–04:48 (super-serious-coaching-sounds-like-dennis-quin C1)

## Pitfalls

- The sidechain source is routing, not a parameter: `live_set` cannot reach it and it cannot be automated (see above).
  `S/C On` alone, with no source chosen, keys the compressor from nothing useful.
- `Makeup` is a switch (`"On"`), not a dB value, and it does nothing with an external sidechain. Use `Output`.
- `S/C Gain` changes only what the detector hears, never the key's level in the mix.
- `S/C Listen` left `On` replaces the track's output with the key signal.
- `Expansion Ratio` only matters with `Model` = Expand; `Ratio` is the one that compresses.
- `Auto Release On/Off` = `On` ignores `Release`; turn it off for a timed pump.
- A ghost-kick key track: keep its fader at `-inf dB` and tap `Post FX` (before the mixer). Whether the track's mute
  also silences a `Pre FX`/`Post FX` tap is UNCONFIRMED; the fader method is safe.
- `LookAhead` adds latency (Live compensates it); `10 ms` softens attacks audibly.
- No gain-reduction readout through the API: use `dj produce gr` or `dj produce meters`, not guesses.
- Pass shown text (`"4.00 : 1"`, `"0.10 ms"`). A bare number is the raw value.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.9 Compressor:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#compressor
- Cycling '74 Live Object Model, CompressorDevice: https://docs.cycling74.com/apiref/lom/compressordevice/
- `_sources/live12_params.json` (`Compressor2`).
- macwhite `.claude/rules/production.md` (Compressor's input readable, Glue's not; sidechain not automatable) and
  `dj learn find "Compressor"`, `dj learn find "Ableton Compressor sidechain"` (citations above).
