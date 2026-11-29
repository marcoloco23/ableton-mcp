# Simpler
Class: `OriginalSimpler` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/ (31.11 Simpler)
API: https://docs.cycling74.com/apiref/lom/simplerdevice/ and https://docs.cycling74.com/apiref/lom/sample/

## What it is for
One sample, played from MIDI: a drum hit, a chord stab, a vocal phrase, a loop to chop. Three modes: **Classic**
(pitched, looped, full ADSR, polyphonic), **One-Shot** (plays the region through, mono, fades only) and **Slicing**
(the region cut into slices, one MIDI note each). In this project most drums, stabs and chops are a Simpler.

Two kinds of control: **parameters** (set with `live_set "TRACK / Simpler / <name>"`) and **device and sample
properties** that are not parameters (mode, voices, warp, warp mode, slicing style, gain). `live_simpler` sets the
sample file, region, warp, mode, fades and trigger in one call; the rest go through `live_lom`.

## Controls

### Mode, sample, region (properties, not parameters)

| API | What it does | Values | Start at |
|---|---|---|---|
| `playback_mode` (device) | Classic / One-Shot / Slicing | 0 Classic, 1 One-Shot, 2 Slicing. `live_simpler(mode="one-shot")` | Classic for pitched, One-Shot for hits, Slicing for loops |
| `sample.start_marker`, `sample.end_marker` | The region Simpler plays, in sample frames | 0 .. `sample.length`-1. `live_simpler(start_ms=, end_ms=)` sets both in ms | whole file |
| `sample.warping` | Off: pitch follows the note (faster = higher). On: plays at the set's tempo whatever the note | bool. `live_simpler(warp=True)` | Off for one-shots and tuned stabs; On for loops |
| `sample.warp_mode` | As in audio clips | 0 Beats, 1 Tones, 2 Texture, 3 Re-Pitch, 4 Complex, 6 Complex Pro (no 5) | Beats for drum loops, Complex Pro for vocals and full mixes |
| `warp_as(beats)`, `warp_half()`, `warp_double()` (device functions) | "Warp as N bars", ÷2, ×2 on the region | beats as an int (4 = 1 bar) | the bar count of the loop |
| `sample.gain` | Gain before the filter; Volume is the output after it | float; `gain_display_string()` shows it | 0.0 dB |
| `voices` (device) | Polyphony; the oldest voice is stolen first | int (UI: 1 .. 32, UNCONFIRMED) | 6 (Live's default seen in lessons); 1 for a mono bass |
| `retrigger` (device) | Replaying a sustaining note cuts the earlier copy | bool | On for stabs and drums |
| `slicing_playback_mode` (device) | Slicing: Mono (one slice at a time), Poly, Thru (plays on to the region's end) | 0 Mono, 1 Poly, 2 Thru | Mono |
| `sample.slicing_style` | Slice By | 0 Transient, 1 Beat, 2 Region, 3 Manual | Transient for drum tops, Beat for chords |
| `sample.slicing_sensitivity` | Transient slicing: more slices as it rises (up to 64) | 0.0 .. 1.0 | 0.85 .. 1.0 (lessons: 85 %, 100 %) |
| `sample.slicing_beat_division` | Beat slicing | 0 1/16, 1 1/16T, 2 1/8, 3 1/8T, 4 1/4, 5 1/4T, 6 1/2, 7 1/2T, 8 1 Bar, 9 2 Bars, 10 4 Bars | 0 (1/16) for chord chops |
| `sample.slicing_region_count` | Region slicing: equal parts | int | 8 or 16 |
| `sample.slices` | Slice positions in frames (read) | list | read before playing slices |
| `crop()`, `reverse()` (device) | Crop to the region / reverse; both work on a copy | | |

### Sample region and loop (parameters)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `S Start` | Start inside the marked region, % of it | raw 0..1, shows `0.00 %` | `0.00 %` (`live_simpler` resets it when it sets a region) |
| `S Length` | Length inside the region, % of it | raw 0..1, `100 %` | `100 %` |
| `S Loop On` | Classic: loop the end part while the note is held | `Off` / `On` | Off for stabs, On for pads |
| `S Loop Length` | How much of the region loops | raw 0..1, `%` | `30 %` for a pad |
| `S Loop Fade` | Crossfade loop end into loop start (not while warped) | raw 0..1, `%` | `20 %` .. `40 %` |
| `Snap` | Markers to zero crossings (left channel) | `Off` / `On` | On |
| `Fade In` | One-Shot and Slicing: time to full level | raw 0..1, `0.10 ms` | `0.10 ms`; `2 ms` on a vocal |
| `Fade Out` | One-Shot and Slicing: fade that ends at the region's (or slice's) end; in Gate mode, the release fade | raw 0..1, `10.00 ms` | `5 ms` chops, `30 ms` vocals |
| `Trigger Mode` | One-Shot and Slicing: `Trigger` plays through however short the note; `Gate` fades out on note off | `Trigger`, `Gate` | Trigger for drums, Gate for chops |
| `Sample Selector` | Which sample in multisample mode | raw 0..127, `00` | leave |

### Pitch, glide, spread

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Transpose` | Semitones; C3 plays the sample at its own pitch | -48..48, `+7 st` | `0 st`, then tune to the key |
| `Detune` | Cents | -50..50, `0 ct` | `0 ct` |
| `Glide Mode` | `Glide` (mono slide) or `Portamento` (poly) | `Off`, `Portamento`, `Glide` | Off; Glide on a bass |
| `Glide Time` | Slide time | raw 0..1, `50.0 ms` | `50 ms` .. `120 ms` |
| `Spread` | Two detuned voices per note panned L/R (set at note on) | 0..100, `0 %` | `0 %`; `20 %` .. `40 %` on pads. Doubles CPU |
| `Pe On`, `Pe < Env`, `Pe Attack`, `Pe Decay`, `Pe Sustain`, `Pe Release` | Pitch envelope on/off, depth in st, ADSR | `Pe < Env` -48..48 st | Off/`0 st`; `+12 st` with `Pe Decay` `40 ms` for a click on a kick |
| `Pe Init`, `Pe Peak`, `Pe End`, `Pe A Slope`, `Pe D Slope`, `Pe R Slope`, `Pe Mode`, `Pe Loop`, `Pe Retrig`, `Pe R < Vel` | The rest of the pitch envelope (shapes, loop) | read in the set; ranges UNCONFIRMED | leave |

### Filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `F On` | Filter on | `Off` / `On` | On |
| `Filter Type` | | `Lowpass`, `Highpass`, `Bandpass`, `Notch`, `Morph` | Lowpass |
| `Filter Circuit - LP/HP` | Circuit for LP/HP: Clean (EQ Eight's), OSR (hard-clipped resonance), MS2 (soft clip), SMP, PRD (ladder, no resonance limit) | `Clean`, `OSR`, `MS2`, `SMP`, `PRD` | Clean; MS2 for warmth when it resonates |
| `Filter Circuit - BP/NO/Morph` | Circuit for BP, notch, morph | `Clean`, `OSR` | Clean |
| `Filter Slope` | | `12 dB`, `24 dB` | `24 dB` (more CPU) |
| `Filter Freq` | Cutoff | raw 0..1, `600 Hz`, `22.0 kHz` | `22.0 kHz` = open |
| `Filter Res` | Resonance | raw 0..1.25, `25 %` | `0.0 %` .. `25 %` |
| `Filter Drive` | Drive (LP/HP/BP, non-Clean circuits only) | 0..24, `0.00 dB` | `0.00 dB` |
| `Filter Morph` | LP → BP → HP → notch (Morph type) | raw 0..1, `0 lp/bp` | |
| `Filt < Vel` | Velocity opens the cutoff | raw 0..1, `0.0 %` | `20 %` for life on stabs |
| `Filt < Key` | Key tracking | raw 0..1, `100 %` | `100 %` |
| `Filt < LFO` | LFO to cutoff | 0..24, `0.00` (unit UNCONFIRMED) | `0.00` |
| `Fe On` | Filter envelope on | `Off` / `On` | On |
| `Fe < Env` | Envelope depth on the cutoff | -72..72, shows `0` (semitones, UNCONFIRMED) | `0`; `24` .. `36` for a pluck |
| `Fe Attack`, `Fe Decay`, `Fe Sustain`, `Fe Release` | Filter ADSR | times raw 0..1 shown in ms; Sustain `%` | `0.00 ms`, `150 ms`, `0.0 %`, `50.0 ms` |
| `Fe Init`, `Fe Peak`, `Fe End`, `Fe A/D/R Slope`, `Fe Mode`, `Fe Loop`, `Fe Retrig`, `Fe R < Vel` | Envelope shape and loop | read in the set | leave |

### Amp envelope and output

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Ve Attack` | | raw 0..1, `0.00 ms` | `0.00 ms` hits, `300 ms`+ pads |
| `Ve Decay` | | raw 0..1, `600 ms` | `600 ms` |
| `Ve Sustain` | | raw 0..1, `0.0 dB` (top) | `0.0 dB` sustained; low for a stab |
| `Ve Release` | | raw 0..1, `50.0 ms` | `50 ms`; `1.5 s` pads |
| `Ve Mode` | Envelope loop: `Loop`/`Trigger` restart after Decay (Ve Loop sets the return), `Beat`/`Sync` restart every `Ve Retrig` | `None`, `Loop`, `Beat`, `Sync`, `Trigger` | `None`; `Beat` for a rhythmic gate |
| `Ve Loop` | Loop/Trigger return time | raw 0..1, `100 ms` | |
| `Ve Retrig` | Beat/Sync restart rate | raw 0..14, NOT quantized, `1/16` | set by text, e.g. `"1/8"` |
| `Volume` | Output level after the filter | -36..36, `0.00 dB`; Live sets `-12.0 dB` on a new Simpler | `-12.0 dB`, gain-stage with the fader |
| `Vol < Vel` | Velocity to volume (the UI's Velocity > Volume) | raw 0..1, `35 %` default | `35 %` drums; `0 %` for an even chop |
| `Vol < LFO`, `Pan < LFO`, `Pitch < LFO` | LFO depth to each | raw 0..1, `%` | `0 %` |
| `Pan` | | -1..1, `C`, `25L`, `25R` | `C` |
| `Pan < Rnd` | Random pan per note | raw 0..1, `%` | `0 %`; `40 %` on a hat |

### LFO (one per voice)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `L On` | | `Off` / `On` | On (depths at 0 do nothing) |
| `L Wave` | | `Sine`, `Square`, `Triangle`, `Saw Down`, `Saw Up`, `Random` | Sine |
| `L Sync` | Free Hz or tempo | `Free`, `Sync` | Sync |
| `L Rate` | Free rate, 0.01..30 Hz | raw 0..1, `1.00 Hz` | |
| `L Sync Rate` | Synced rate | raw 0..21, NOT quantized, `1/16` | set by text, e.g. `"1/4"` |
| `L Attack` | Fade the LFO in after note on | raw 0..1, `0.10 ms` | |
| `L Retrig` | Reset phase to Offset on each note | `Off` / `On` | On for rhythmic, Off for drift |
| `L Offset` | Start phase (only with Retrig) | 0..360, `0.00°` | |
| `L R < Key` | Higher notes, faster LFO | raw 0..1, `%` | `0.0 %` |

## Recipes by role

### drums
One hit per Simpler, as most producers in the lessons do. One-Shot plays the hit through whatever the note length.
- mode: `one-shot` (`live_simpler(..., mode="one-shot")`), warp off
- `Trigger Mode`: `Trigger`
- `Fade In`: `0.10 ms`
- `Fade Out`: `0.10 ms` for a kick or clap; `90 ms` on a closed hat to shorten its tail (Da Fonk hat: `92.8 ms`)
- `Vol < Vel`: `35 %` .. `45 %`
- `Volume`: `-12.0 dB`, then level with the fader
- `Pan < Rnd`: `40 %` on a 16th hat for movement (Steawko "SKIPPY HAT": `41 %`)
Move first: Fade Out by ear on hats; Transpose to tune a kick or tom to the key.

### stab
A chord or organ stab, played as notes. Classic so it can play chords; short envelope so it stays a stab.
- mode: `classic`, warp off (pitch must follow the note)
- `Ve Attack`: `0.00 ms`
- `Ve Decay`: `250 ms`
- `Ve Sustain`: `-inf dB` (clamped to the bottom of the range if Live shows another end)
- `Ve Release`: `60 ms`
- `Filter Type`: `Lowpass`, `Filter Freq`: `5.00 kHz`, `Filter Res`: `15 %`
- `Fe < Env`: `24`, `Fe Decay`: `180 ms`, `Fe Sustain`: `0.0 %`
- `Filt < Vel`: `20 %`, `Vol < Vel`: `30 %`
- retrigger On, voices 6
Move first: Ve Decay (length of the stab), then Filter Freq. Tune with `Transpose` so the chord sits in the track key
(C3 plays it as recorded).

### chord-chop
A sustained chord sample turned into a rhythm: Mochakk's "one chord on off-16ths". Two ways.
A, Slicing by beat (each 16th is its own slice; the MIDI plays the slices):
- mode: `slicing`; `sample.slicing_style` 1 (Beat), `sample.slicing_beat_division` 0 (1/16) via `live_lom`
- `slicing_playback_mode` 0 (Mono)
- `Trigger Mode`: `Gate`, `Fade In`: `0.10 ms`, `Fade Out`: `5 ms`
- warp on, warp as the loop's bars
B, Classic gated by the notes (one note per hit, short notes):
- mode: `classic`, `Ve Attack`: `0.00 ms`, `Ve Decay`: `600 ms`, `Ve Sustain`: `0.0 dB`, `Ve Release`: `20 ms`
- notes 1/16 long on the off-16ths (beats 1.75, 2.25 ...), velocity 90..110
Or let the envelope chop a held note: `Ve Mode`: `Beat`, `Ve Retrig`: `1/8`.
Move first: Fade Out / Ve Release (how clipped the chop is).

### vocal
A phrase or word, played once per note.
- `live_simpler(..., start_ms=, end_ms=, mode="one-shot")` to cut the phrase
- `Trigger Mode`: `Trigger` (whole phrase) or `Gate` (the note length cuts it)
- `Fade In`: `2 ms`, `Fade Out`: `30 ms`
- warp on with `sample.warp_mode` 6 (Complex Pro) if it must follow the tempo, off if it may change pitch with the note
- `Filter Type`: `Highpass`, `Filter Freq`: `150 Hz`
Move first: the region, by ear, cut in the breaths.

### pad
A sustained sample (string, choir, synth note) stretched into a pad.
- mode: `classic`, `S Loop On`: `On`, `S Loop Length`: `40 %`, `S Loop Fade`: `30 %` (warp off: fades do not work while warped)
- `Ve Attack`: `400 ms`, `Ve Decay`: `600 ms`, `Ve Sustain`: `0.0 dB`, `Ve Release`: `1.50 s`
- `Spread`: `30 %`
- `Filter Freq`: `3.00 kHz`, `L Wave`: `Sine`, `L Sync`: `Sync`, `L Sync Rate`: `"2"` (UNCONFIRMED label for 2 bars), `Filt < LFO`: `3.00`
Move first: Ve Attack and Release to the tempo; Filter Freq to sit it under the stabs.

### bass-top
A sampled bass note (808, synth bass one-shot) played as a line.
- mode: `classic`, warp off, voices 1, retrigger On
- `Glide Mode`: `Glide`, `Glide Time`: `60 ms`
- `Ve Attack`: `0.00 ms`, `Ve Decay`: `400 ms`, `Ve Sustain`: `-12 dB`, `Ve Release`: `40 ms`
- `Filter Freq`: `1.20 kHz`, `Fe < Env`: `18`, `Fe Decay`: `120 ms`
- `Vol < Vel`: `20 %`
Move first: Transpose to the root; Ve Decay against the kick.

### texture
A field recording, vinyl crackle or noise loop under the track.
- mode: `classic`, warp on, `sample.warp_mode` 2 (Texture)
- `S Loop On`: `On`, `S Loop Fade`: `40 %`
- `Filter Type`: `Bandpass`, `Filter Freq`: `2.00 kHz`, `Filter Res`: `10 %`
- `L Sync`: `Sync`, `L Sync Rate`: `"1/4"`, `Pan < LFO`: `30 %`
- `Volume`: `-24 dB`
Move first: Volume: a texture is felt, not heard.

### build
Rising energy into a drop from the same Simpler.
- automate `Filter Freq` from `300 Hz` up to `22.0 kHz` over 8 or 16 bars
- or automate `Transpose` up (`0 st` to `+12 st`) on a held note or loop, with warp off
- or shorten the chop: automate `Fade Out` down, or switch `Ve Retrig` from `"1/8"` to `"1/16"` in `Beat` mode
Move first: where the sweep ends: fully open on the downbeat, never through the drop.

## Pro settings seen
- Chopping: load the sample, switch Classic to Slice, keep Ableton's transient cuts and only adjust Sensitivity. Slice, Slice By Transient, Sensitivity 85 %, Gate, Playback Mono, warped as 8 Bars, Vol < Vel 35 %. Kolter HK 13:42–14:45 (kolter-track-breakdown-h-k-first-summer C17)
- Drum tops chopped from loops: Slice, Transient, Sensitivity 100 %, Playback Mono, Warp as 2 Bars, Fade Out 12.2 ms, Vol < Vel 35 %, Volume -12.0 dB. Snowden Water 09:51–10:11 (super-serious-coaching-track-breakdown-danny-snowden-water-moxy-muzik C21); the clap the same way, Sensitivity 100 %, Warp as 2 Bars (C19)
- No drum loop in the drums: top loops in Slice mode, Transient, Sensitivity 100 %, Mono, Warp as 4 Bars. Snowden Digitise 07:04–07:12 (super-serious-coaching-track-breakdown-danny-snowden-digitise-locus C3)
- Closed hat one-shot: 1-Shot, Trigger, Gain 0.0 dB, Fade In 0.00 ms, Fade Out 92.8 ms. Rhodes Da Fonk 03:07 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C9)
- Clap layer turned down in its Simpler: Volume -12.0 dB, Vol < Vel 45 %, Fade Out 0.10 ms, Warp "as 1 Beat", then an EQ Eight low cut at 711 Hz. Rhodes Da Fonk 03:23 (C11)
- Random pan on a hat: Pan < Rnd 41 %, Volume -12.0 dB, Vol < Vel 35 %. Steawko 90s 10:25 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C3)
- A whole remake built from 19 Simplers at default settings (Volume -12 dB, Vol < Vel 35 %, Decay 600 ms), one sample per drum part, no Drum Rack. Remake Franky Marido Dansa (als-franky-rizardo-marido-dansa-extended-mix-ableton-remake C1)
- Kick as a Classic Simpler, warp off, Voices 6, filter open at 22.0 kHz, Volume -12.0 dB. Djoko Breakbeat 38:53 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part1 C36)
- Quoting a vocal: bits of the same vocal sliced by Transient and played from a few MIDI notes to lead into a new part. Kolter Trapped 50:15–51:05 (kolter-how-i-made-trapped-beatport-1 C44)

## Pitfalls
- Mode, voices, retrigger, warp, warp mode, slicing style, sensitivity, beat division and gain are **properties, not
  parameters**: `live_set` cannot reach them. Use `live_simpler` (mode, warp, region, fades, trigger) or `live_lom`
  (`set` on the device or its `sample`).
- `S Start` and `S Length` are percentages **inside** the marked region. Setting both the markers and these cuts
  twice; `live_simpler` puts them back to `0.00 %` / `100 %` when it sets a region.
- Moving a region: Live refuses a start marker at or past the end marker. `live_simpler` moves the end first when
  the new region starts after the old end (fixed 29.11.2026); with `start_ms` alone past the old end, Live refuses:
  give `end_ms` too.
- `Ve Retrig` (raw 0..14) and `L Sync Rate` (raw 0..21) are stepped menus Live does not call quantized: set them by
  their shown text (`"1/8"`); a bare number is the index.
- C3 plays the sample at its own pitch; Simpler has no root-note control. Tune with `Transpose`/`Detune`. With warp
  on, the note changes pitch but not speed; with warp off, both. In Slicing mode slices sit on consecutive notes,
  the first on C1 (UNCONFIRMED in the manual; read `sample.slices` and test one note).
- `S Loop Fade` does nothing while the sample is warped (the manual: fade is unavailable when warp is on).
- `Fade In`, `Fade Out` and `Trigger Mode` act in One-Shot and Slicing; Classic uses the `Ve` envelope.
- `Filter Drive` is ignored on the Clean circuit; `Filter Circuit - LP/HP` only applies to Lowpass/Highpass.
- `Volume` starts at `-12.0 dB` on a new Simpler (seen in every lesson): a Simpler sounding quiet is usually this.
- Replacing the sample (`live_simpler(sample=...)`) keeps Simpler's settings, Volume included.
- CPU: Complex / Complex Pro warp, `24 dB` slope, stereo samples, `Spread` above 0 and many voices all cost more.
- Simpler to Sampler (title-bar menu) drops warping and slicing.

## Sources
- Live 12 Reference Manual, 31.11 Simpler: https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- Live Object Model, SimplerDevice and Sample: https://docs.cycling74.com/apiref/lom/simplerdevice/ ,
  https://docs.cycling74.com/apiref/lom/sample/
- Parameter names, ranges and menu items: `_sources/live12_params.json` (`OriginalSimpler`, read from Live 12)
- Checked lessons: `dj learn find simpler`, `dj learn find "Simpler slice"`, `dj learn find "Simpler one-shot gate"`
