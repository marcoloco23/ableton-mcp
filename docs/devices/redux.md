# Redux
Class: `Redux2` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.30 Redux; the page shows no anchor id)

## What it is for

Redux is Live's bit-crusher and downsampler: it lowers the sample rate (adding aliasing and inharmonic tones) and the
bit depth (adding noise and distortion). In house it is used almost hidden: Kolter puts a Redux on bass or lead at a
few percent dry/wet so the part gains a fuzzy top and reads on difficult systems ("a tiny little 2 % or 1 %"). At
higher amounts it gives lo-fi chords for a dub route, or a crushed build. For gentle harmonics prefer Erosion or
Saturator; Redux is grittier.

## Controls

Names confirmed in `_sources/live12_params.json` (`banks` only; no `read`, so shown units and ranges are UNCONFIRMED
except where lessons show a display).

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Sample Rate` | Rate the signal is downsampled to. Lower = more aliasing and inharmonic tones. | Hz/kHz; lessons show `40.0 kHz` (as loaded) to `6.21 kHz`; range UNCONFIRMED | `40.0 kHz` |
| `Jitter` | Noise on the downsampler's clock: noisier, wider stereo image. | %; lessons show `0.0 %` | `0.0 %` |
| `Pre-Filter On` | Filters before downsampling: less bandwidth; with Jitter also narrows the stereo width. | Off, On (items UNCONFIRMED) | `On` |
| `Post-Filter On` | Low-pass after downsampling, to reduce the imaging (aliased tones). | Off, On (items UNCONFIRMED) | `Off` |
| `Post-Filter` | Post filter frequency, in octaves above or below half the sample rate. | octaves; lessons show `0.00`; range UNCONFIRMED | `0.00` |
| `Bit Depth` | Output bit depth. Lower = more noise and distortion, less dynamic range. | lessons show `16`; range UNCONFIRMED | `16` |
| `Quantizer Shape` | Panel "Shape": curve of the quantiser; higher values resolve quiet parts more finely. | %; lessons show `0.0 %` | `0.0 %` |
| `DC Shift` | Offset before quantisation: changes the distortion, especially at low bit depth, adding volume and crunch. | UNCONFIRMED | off / `0` |
| `Dry/Wet` | Dry/processed balance. 100 % on a return. | `0 %` .. `100 %` | per recipe |

## Recipes by role

### bass-top
Late in the bass chain, before the sidechain compressor if the grit should duck too (Kolter Plastic). Why: a few
percent of a downsampled copy adds a fuzzy top that makes the bass audible on small systems without sounding distorted.
- `Sample Rate`: `6.20 kHz`
- `Bit Depth`: `16`
- `Jitter`: `0.0 %`
- `Dry/Wet`: `8 %`
Move first: `Dry/Wet` (Kolter: "a tiny little 2 % or 1 %" in the whole mix), then `Sample Rate`.

### lead
After the lead's EQ (Kolter Gangster: "a cosmic feel"). Why: the aliasing adds high-frequency content the synth lacks.
- `Sample Rate`: `7.10 kHz`
- `Bit Depth`: `16`
- `Dry/Wet`: `7 %`
Move first: `Dry/Wet`.

### dub-throw
On a sampled chord pitched down, before a band-pass Auto Filter and an Echo (the Attack dub route). Why: bit reduction
makes the chord lo-fi and dusty, so the echoes sound like an old sampler.
- `Bit Depth`: `6`
- `Sample Rate`: `20.0 kHz`
- `Quantizer Shape`: `0.0 %`
- `Dry/Wet`: `100 %`
Move first: `Bit Depth` (6 is heavy, 8-10 subtler), then `Dry/Wet`.

### texture
On a resampled bounce or percussion loop (Ableton's ear-candy tutorial turns the rate down "for a bit more brightness").
Why: downsampling adds bright inharmonic tones; jitter spreads them.
- `Sample Rate`: `10.0 kHz`
- `Jitter`: `20 %`
- `Pre-Filter On`: `Off`
- `Post-Filter On`: `Off`
- `Dry/Wet`: `40 %`
Move first: `Sample Rate`, then `Jitter`.

### build
On a group or riser over the last bars before a drop. Why: falling sample rate crushes the part progressively; restoring
it on the drop sounds like the sound "opens".
- `Sample Rate`: automate `40.0 kHz` → `3.00 kHz` over 8 bars, back to `40.0 kHz` on the drop
- `Post-Filter On`: `On` · `Post-Filter`: `0.00` (keeps the aliasing from getting shrill)
- `Dry/Wet`: `100 %` (or `50 %` for a blend)
Move first: the end value of `Sample Rate`.

## Pro settings seen

- "Always" grit on the bass with Erosion or Redux; here Redux Rate 6.21 kHz, Bits 16, Dry/Wet 7.8 %, "a tiny little 2 % or 1 %" in the mix. Kolter Plastic 11:41–12:19 (kolter-track-breakdown-kolter-plastic-jam C17)
- After the Redux, a bass boost (EQ Eight 36.7 Hz +3.35 dB, Q 0.64) and an Amp; the Amp after Redux "takes it to the next level". Kolter Plastic 12:19–12:54 (kolter-track-breakdown-kolter-plastic-jam C18, C19)
- The sidechain compressor comes after Redux and Amp, so the grit ducks too ("can be your choice"). Kolter Plastic 12:55–13:30 (kolter-track-breakdown-kolter-plastic-jam C20)
- Lead: EQ Eight low cut → Redux Rate 7.11 kHz, Bits 16, Dry/Wet 7.0 %: "a cosmic feel". Kolter Gangster 30:32–30:46 (kolter-track-breakdown-kolter-gangster-boogie C51)
- Chord stem: Drum Buss, Redux "which you hear when the filter opens", then a low cut. DOJO TouchMe 19:09–19:34 (dojo-music-i-turned-a-classic-rui-da-silva-s-touch-me-into-a-modern C31)
- Dub route: chord pitched down 7, Redux bit reduction 6, band-pass Auto Filter around 450, Echo dotted 1/8. Web Stab Keys Pad C36 (Aykan Esen, Attack Magazine, 29.03.2021; web-stab-keys-pad C36)
- A DJ "deck control" rack whose macro opens a Redux "a little" together with an Auto Filter. PML Fade 2 Grey 12:42–13:11 (production-music-live-fade-2-grey-washout-effect-for-djing-and-dynamic C26)
- Redux loaded at Rate 40.0 kHz, Bits 16, Jitter 0.0 %, Shape 0.0 %, Filter 0.00 on Main, switched off. Disclosure Strous Remix 1:32:51 (chris-lake-remixing-disclosure-s-next-tune-with-guy-and-marco-strous-part2 C7)

## Pitfalls

- **No read exists**: units and ranges are UNCONFIRMED. Read the device with `live_track` first and pass values as the
  display shows them; a bare number is raw and its scale is unknown.
- **Legacy Redux** (class `Redux`, older sets) has other names: `Bit On`, `Bit Depth`, `Sample Mode`, `Sample Hard`.
- At `Sample Rate` `40.0 kHz` and `Bit Depth` `16` Redux does almost nothing; a loaded Redux is not "on" until you move them.
- **Jitter widens the stereo image**: keep `0.0 %` on bass. `Pre-Filter On` with Jitter narrows it again.
- **DC Shift adds level** at low bit depth; match `Dry/Wet` and level after.
- **Order matters**: gain after Redux (Amp, Saturator) amplifies its grit; a sidechain compressor before Redux leaves the grit un-ducked.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.30 Redux: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, classes `Redux2` (`banks` Main) and `Redux` (Legacy names). Live 12 binary strings
  (`/tmp/devguide/tools/live_strings.txt`) list the same names after "Redux": `Sample Rate`, `Jitter`, `Quantizer Shape`,
  `Pre-Filter On`, `Post-Filter On`, `Post-Filter`.
- `dj learn find` (macwhite repo, 29.11.2026): "Redux"; citations inline above.
