# Glue Compressor
Class: `GlueCompressor` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#glue-compressor

## What it is for

An analog-modelled bus compressor (Cytomic, after an 80s console bus compressor). It makes a group sound like one
thing: drums, synths, an FX bus, the master. Few controls, stepped Attack/Release/Ratio, a Range control for
gentle parallel-like action, and a soft clipper. For a timed kick pump use Compressor instead: Live's API cannot set
or read the Glue's sidechain source.

## Controls

Names from `_sources/live12_params.json`. The read gives shown values only (no raw ranges or quantized flag).

### Compression

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Threshold` | Where compression starts. No knee control: the knee hardens as the ratio rises. | dB, shown `-10.8 dB`, `-5.00 dB` (range UNCONFIRMED) | set by the needle: 1-3 dB on a bus |
| `Ratio` | Compression ratio, stepped. | shown `2`, `4`; `10` UNCONFIRMED | `2` bus/master, `4` drums |
| `Attack` | Attack in ms, stepped. | shown `1`, `10`, `30`; `0.01`, `0.1`, `0.3`, `3` UNCONFIRMED | `10` drums, `30` master |
| `Release` | Release in seconds, stepped; A = Auto (a slow base time plus a fast one for transients). | shown `.1`, `.2`, `.4`; `.6`, `.8`, `1.2` and the Auto step's text UNCONFIRMED | `.2` drums, Auto on bus/master |
| `Range` | How much compression can happen at most. About 60-70 dB emulates the hardware; 15-40 dB is an alternative to Dry/Wet; 0 dB = none. | shown `70.0 dB` (displayed positive, though the manual writes -60 to -70) | `70.0 dB` |
| `Output` | Almost certainly the Makeup knob (the bank's only gain control besides the switch; screens show "Makeup" with these values). Mapping UNCONFIRMED. | dB, shown `0.00 dB`, `1.50 dB`, `2.00 dB` | about the needle's reduction |
| `Peak Clip In` | Almost certainly the Soft clip switch (fixed waveshaper, output max -0.5 dB, distorts). Mapping UNCONFIRMED. | `Off` / `On` | `Off` (Limiter does the ceiling) |
| `Dry/Wet` | 100 % = only compressed; 0 % = bypassed. | %, shown `100 %`, `70 %`, `50 %` | `100 %`; `50 %` for parallel drums |

### Sidechain (unfold with the title-bar triangle)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `S/C On` | External trigger on. | `Off` / `On` | `Off` |
| `S/C Gain` | Key level into the detector only. | dB, shown `0.00 dB` | `0.00 dB` |
| `S/C Mix` | Key vs own signal as trigger. | %, shown `100 %` | `100 %` |
| `S/C EQ On` | Trigger from one band only. | `Off` / `On` | `Off`; `On` with a high pass so the kick does not drive a bus |
| `S/C EQ Type` | Sidechain filter type. | shown `High pass`, `Peak`; full list UNCONFIRMED | `High pass` |
| `S/C EQ Freq` | Sidechain filter frequency. | Hz, shown `81.1 Hz`, `160 Hz` | `100 Hz` |
| `S/C EQ Q` | Q (in `read`, not in the bank map). | shown `0.71` | `0.71` |
| `S/C EQ Gain` | Gain for shelf/peak types. | dB, shown `0.00 dB`, `-2.00 dB` | `0.00 dB` |
| Sidechain listen (headphones) | Hear only the key. | name UNCONFIRMED (not in the bank map) | off |

Oversampling (2x, less aliasing, a little more CPU) is in the device title bar's context menu: not a parameter.

## Recipes by role

### drums
Glue on the drum group, parallel, in the style of Live's "Drum - Full Parallel" preset.
- `Ratio`: `4`
- `Attack`: `10`
- `Release`: `.2`
- `Threshold`: `-17.5 dB`, then until the needle shows 3-6 dB
- `Range`: `70.0 dB`
- `Output`: `+6.00 dB` (Makeup)
- `Peak Clip In`: `On`
- `Dry/Wet`: `50 %`

Why: SSC's stock drum chain and Taro's group (see Pro settings): heavy compression, makeup, mixed back at 45-80 %.
Move first: Dry/Wet, then Attack (`30` keeps more snap, `1` flattens the kick). Before it, Drum Buss is common.

### bus
Make the synths, chords or FX bus "one whole thing".
- `Ratio`: `2`
- `Attack`: `10`
- `Release`: Auto step (text UNCONFIRMED; read the shown value with `live_track` first)
- `Threshold`: until the needle shows 1-3 dB
- `Range`: `70.0 dB`
- `Output`: about the reduction
- `Dry/Wet`: `100 %`

Why: gentle 2:1 with auto release follows the material without pumping. Move first: Threshold. ALETNA ran synths at
Ratio 4 and Threshold -21.3 dB with soft clip for a more squashed, single sound.

### master
Light glue before the Limiter.
- `Ratio`: `2`
- `Attack`: `30`
- `Release`: Auto step (or `.4`)
- `Threshold`: for 1-2 dB on the loud parts only
- `Range`: `70.0 dB`
- `Output`: `+1.00 dB`
- `Peak Clip In`: `Off`
- `Dry/Wet`: `100 %`

Why: slow attack lets the kick through; the remakes' masters all sit at 0-2 dB of reduction with small makeup.
Move first: Threshold, and A/B bypassed at matched loudness. The Limiter after it sets the ceiling.

## Pro settings seen

- Drums (stock version of a parallel rack): preset "Drum - Full Parallel", Threshold -17.5 dB, Makeup 8.10 dB, Range
  70.0 dB, Soft on, Dry/Wet 50 %, later 44 %; "a couple of dB gain reduction". SSC Drum Mix 33:50–34:25
  (super-serious-coaching-ableton-tricks-mixing-drums C51)
- Drum group: Drum Buss (wet 51 %, comp off) then "Drum - Full Parallel" at Threshold -21.6, Range 70, Makeup 6.88,
  Dry/Wet 81 %, then Utility. Stones Taro T1 (als-ableton-taro-pack C15)
- Mochakk-style drum group: Glue Compressor Threshold -6.98 dB, Makeup 0.00 dB, Range 70.0 dB, Dry/Wet 100 %, then
  Dynamic Tube and Saturator. Rhodes Da Fonk 03:03 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C8)
- FX / GLITCH bus after Drum Buss: Threshold -40.0 dB, Makeup 2.06 dB, Range 70.0 dB, Dry/Wet 100 %. Durosai Ear Candy
  09:36–09:48 (durosai-ear-candy-for-minimal-house-using-cinematic-fx C26)
- Synth bus: Threshold -21.3 dB, Ratio 4, Range 70.0 dB, Dry/Wet 100 %, Soft clip on. ALETNA Beat 07:55–08:03
  (aletna-making-a-kaytranada-disclosure-inspired-beat-breakdown C34)
- Master: Glue Threshold -9.84, Makeup 1.11, then a Limiter at Ceiling -0.3. Remake Flashing Lights Master
  (als-danis-trace-uz-disla-uz-flashing-lights-ableton-remake C32); similar: Remake Stussy Desire Master
  (als-chris-stussy-desire C34) at Threshold -0.317 and no makeup; ANOTR master rack Threshold -6.35, Makeup 6,
  Range 70 (als-anotr-out-of-my-head-extended-mix-ableton-remake C35).
- "Live's Glue Compressor does a really similar job" to an LA-2A style compressor on the bass. RPM Workshop 2
  56:03–56:42 (repopulate-mars-rpm-free-production-workshop-2-lee-foss-john-summit-latmun C47)

## Pitfalls

- `Attack`, `Ratio` and `Release` show bare numbers with no unit (`"10"`, `"4"`, `".2"`). Pass that exact text as a
  string. As stored in `.als` files they are list positions (the macwhite remake notes read Attack 2, Ratio 1,
  Release 3 as positions), so a bare number is a step index or raw value, not ms or seconds. Whether Live calls them
  quantized is UNCONFIRMED: read the device with `live_track` before setting.
- The knob labelled Makeup is `Output`, the Soft switch is `Peak Clip In` (both mappings UNCONFIRMED but near certain).
- `Range` shows positive dB; 0 dB means no compression at all.
- The sidechain source is routing that Live's API does not expose for Glue Compressor (`live_audit` shows its key as
  unknown). Choose it by hand in Live, or use Compressor when the key must be set or checked by the assistant.
- Soft clip distorts and caps the output at -0.5 dB; with Oversampling on, peaks can still pass 0 dB.
- No gain-reduction readout through the API: `dj produce gr TRACK --device "Glue Compressor"`.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.21 Glue Compressor:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#glue-compressor
- `_sources/live12_params.json` (`GlueCompressor`).
- macwhite `.claude/rules/production.md` ("Glue Compressor's `S/C On` has no readable input") and
  `dj learn find "Glue Compressor"`, `dj learn find "Glue Compressor master"` (citations above).
