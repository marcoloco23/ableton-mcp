# Auto Filter
Class: `AutoFilter2` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.2 Auto Filter; the page shows no anchor id)

## What it is for

Auto Filter is Live's moving filter: ten filter types, four analog-modelled circuits, input drive, an envelope
follower, an LFO, and a sidechain input with its own EQ. In house it does five jobs: the low-pass or high-pass sweep
into a drop, the slow LFO that keeps a stab or pad breathing, a rhythmic filter gate on chords, an envelope-opened
bass, and the one-knob DJ filter on a group in a breakdown. Most pro sessions in the lessons show the older
**Auto Filter Legacy** (circuits "Clean/OSR/MS2/SMP/PRD", a 0-30 LFO amount); see Pitfalls before copying their numbers.

## Controls

API names are Live's, confirmed from `_sources/live12_params.json` (`banks` and `read`). Menu items are listed in
index order, as Live reported them. Ranges the manual does not give and the read does not show are UNCONFIRMED.

### Filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter Type` | The filter shape. | `Low-pass`, `High-pass`, `Band-pass`, `Notch`, `Morph`, `DJ`, `Comb`, `Resampling`, `Notch+LP`, `Vowel` | `Low-pass` |
| `Frequency` | Cutoff. Greyed out in `DJ` (use `Control`) and `Vowel` (use `Pitch`). In `Resampling` it sets the resampling rate. | raw 0..1; shows Hz/kHz, seen `632 Hz` .. `20.0 kHz`; lower end UNCONFIRMED | per recipe |
| `Resonance` | Emphasis at the cutoff. Greyed out in `Resampling`. | raw 0..1; shows `0.0 %` .. (seen `15 %`); top UNCONFIRMED (presumably `100 %`) | `20 %` |
| `Filter Slope` | Slope for Low-pass, High-pass, Band-pass, Notch, Notch+LP. | `12dB`, `24dB` | `24dB` |
| `Morph Slope` | Slope for the `Morph` type. | `6dB`, `12dB`, `24dB`, `48dB` | `24dB` |
| `Filter Morph` | Morph type: low-pass (low) → band-pass (mid) → high-pass (high). Comb: peaks (low) → notches (high). Notch+LP: where the notch sits relative to the cutoff (at 100 % on it). Vowel: normalises formant gain. | raw 0..1; shows `0.0 %` .. | `0.0 %` |
| `Control` | The `DJ` type's one knob. Above 0: highs pass (high-pass side). Below 0: lows pass (low-pass side). Resonance gets a small boost near 0 and grows toward ±100 %. | bipolar %, raw 0..1; seen `0.0 %`; which raw gives 0 % UNCONFIRMED | `0.0 %` |
| `Pitch` | `Vowel` type: shifts the formants in semitones (replaces Frequency). | raw = st, `-36 st` .. `36 st` | `0 st` |
| `Formant` | `Vowel` type: position in the a-e-i-o-u spectrum. | raw 0..1; shows % | `0.0 %` |
| `Circuit` | Analog model. Applies only to Low-pass, High-pass, Band-pass, Notch and Morph. SVF clean (distorts only with Drive), DFM feeds back its distortion, MS2 Sallen-Key with soft clipping that limits resonance, PRD ladder with no resonance limiting. | `SVF`, `DFM`, `MS2`, `PRD` | `SVF` |
| `Drive` | Input drive before the filter. 0 % leaves the sound unaltered. | raw 0..1; shows `0.0 %` .. | `0.0 %` |

### Envelope follower

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Env Amount` | Direction and depth of the input level's effect on the cutoff. | bipolar; shows `-100 %` .. (seen `-100 %`, `0.0 %`); raw 0..1; top presumably `100 %` (UNCONFIRMED) | `0.0 %` |
| `Env Attack` | How fast the envelope follows a rising level. | raw 0..1; seen `1.00 ms` | `5.00 ms` |
| `Env Hold On` | On: the envelope finishes its attack before it releases. | `Off`, `On` | `On` |
| `Env Release` | How fast it follows a falling level. | raw 0..1; seen `250 ms` | `150 ms` |
| `Env S&H On` | Quantises the envelope's movement to a beat grid. | `Off`, `On` | `Off` |
| `Env S&H` | The grid for `Env S&H On`. | raw -6..0, a stepped value Live does not call quantized; seen `1 / 16`; other steps UNCONFIRMED | `1 / 16` |

### LFO

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO Amount` | How much the LFO moves the filter. 0 % = LFO off. | raw 0..1; shows % | `0.0 %` |
| `LFO Wave` | Shape. `Spin` is greyed out for Wander and S & H. | `Sine`, `Triangle`, `Saw`, `Square`, `Ramp Up`, `Ramp Down`, `Wander`, `S & H` | `Sine` |
| `LFO Mode` | Which rate control is used. | `Rate`, `Time`, `Synced`, `Triplet`, `Dotted`, `Sixteenth` | `Rate` |
| `LFO Freq` | Rate in Hz (`LFO Mode` `Rate`). | raw 0..1; seen `1.00 Hz` | per recipe |
| `LFO Time` | Period in seconds (`LFO Mode` `Time`). | raw 0..1; seen `1.00 s` | |
| `LFO Synced` | Beat division (`LFO Mode` `Synced`; presumably also `Triplet` and `Dotted`, UNCONFIRMED). | raw 0..21, **stepped but not quantized**: 22 steps, raw is an index; seen `2`; the step list is UNCONFIRMED | per recipe |
| `LFO 16th` | Period as a count of sixteenths (`LFO Mode` `Sixteenth`). | raw 1..64, stepped, not quantized; seen `16  / 16` (two spaces); presumably raw = number of 16ths (UNCONFIRMED) | `4 / 16` |
| `LFO Stereo Mode` | Phase: L/R waveforms offset in degrees. Spin: L/R rates detuned by a percentage. | `Phase`, `Spin` | `Phase` |
| `LFO Phase` | L/R offset in Phase mode; `180°` is fully opposite. | raw 0..1; shows degrees, seen `4.0°` | `0.0°` |
| `LFO Spin` | L/R rate detune in Spin mode. | raw 0..1; shows % | `0.0 %` |
| `LFO Offset` | Shifts the waveform's start point. Works only in synced or Sixteenth modes. | raw 0..1; shows degrees | `0.0°` |
| `LFO Morph` | Reshapes the waveform. With S & H it is replaced by `LFO Smooth`. | raw 0..1; shows % | `0.0 %` |
| `LFO Smooth` | Smooths the S & H steps. | raw 0..1; shows % | `0.0 %` |
| `LFO Q Mode` | Quantises the LFO: Steps (stepped changes, count set by `LFO Steps`) or S&H (held per `LFO S&H` beat value). | `None`, `Steps`, `S&H` | `None` |
| `LFO Steps` | Step count for `Steps` mode. | raw 2..64, stepped, not quantized; seen `8 ` (trailing space) | `8` |
| `LFO S&H` | Beat grid for the `S&H` quantise mode. | raw -6..0, stepped, not quantized; seen `1 / 16` | `1 / 16` |

### Sidechain

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `S/C On` | Uses an external source for the envelope follower. The source track and its tapping point (Pre FX / Post FX / Post Mixer) are routing choices, not parameters: `live_set` cannot pick them (UNCONFIRMED how through this MCP). | `Off`, `On` | `Off` |
| `S/C Mix` | 0 % internal signal only, 100 % external only. | raw 0..1; seen `100 %` | `100 %` |
| `S/C Gain` | Trigger level of the source. Does not change its volume in the mix. | raw 0..1; seen `0.00 dB` | `0.00 dB` |
| `S/C EQ On` | Filter on the sidechain signal. | `Off`, `On` | `Off` |
| `S/C EQ Type` | Sidechain filter shape. | `Low Shelf`, `Bell`, `High Shelf`, `Low pass`, `Band pass`, `High pass` | `Low pass` (to key on a kick) |
| `S/C EQ Freq` | Sidechain filter frequency. | raw 0..1; seen `200 Hz` | `120 Hz` |
| `S/C EQ Q` | Sidechain filter bandwidth. | raw 0..1; seen `0.71 ` | `0.71` |
| `S/C EQ Gain` | Gain for the shelf and bell types. | raw 0..1; seen `0.0 dB` | `0.0 dB` |

### Output

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Soft Clip On` | Panel "Clip": soft clipping on the output; its LED flashes when it clips. | `Off`, `On` | `Off` |
| `Output` | Level of the processed signal; pull down after Drive. | raw 0..1; seen `0.0 dB` | `0.0 dB` |
| `Dry/Wet` | Dry/processed balance. | raw 0..1; `0.0 %` .. `100 %` | `100 %` |

## Recipes by role

A filter LFO in Rate mode drifts against the bar; in Synced or Sixteenth mode it locks to the groove. At 126 BPM one
bar is about 1.9 s, so `0.25 Hz` is roughly one cycle per two bars. LFO amounts below are for this device (%); the
lessons' Legacy amounts (0-30 scale) are not the same number.

### build
On the part that builds, or on a group feeding it. Why: the low-pass opening into the drop is the oldest build in house;
it works because the drop returns the top end all at once.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `SVF`
- `Resonance`: `25 %`
- `Frequency`: automate `250 Hz` at the build's first bar → `20.0 kHz` on the drop's downbeat (8 or 16 bars)
- `Dry/Wet`: `100 %`
- Variant, high-pass build: `Filter Type` `High-pass`, `Frequency` `30.0 Hz` → `500 Hz` over 8 bars, back to `30.0 Hz` on the drop.
Move first: `Resonance` (whistle at the top of the sweep), then the curve of the automation (slow start, fast end).

### stab
After the stab's synth or sampler, before its Echo. Why: a slow LFO on a resonant cutoff makes a repeated stab breathe
without anyone touching it; the Kolter/Djoko stabs all run this way.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `SVF`
- `Frequency`: `2.50 kHz`
- `Resonance`: `45 %`
- `LFO Mode`: `Rate`
- `LFO Wave`: `Sine`
- `LFO Freq`: `0.20 Hz`
- `LFO Amount`: `15 %`
- `Dry/Wet`: `100 %`
- Darker, Djoko-style: `Filter Type` `Band-pass`, `Filter Slope` `12dB`, `Frequency` `850 Hz`, `Resonance` `48 %`, `LFO Freq` `0.39 Hz`.
Move first: `Frequency` (how bright the stab sits), then `LFO Amount`.

### chord-chop
On a sustained chord to make it rhythmic. Why: a square LFO on a low-pass gates the chord's top in time with the groove;
with an offset it can land on the off-beats.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `MS2`
- `Frequency`: `400 Hz`
- `Resonance`: `30 %`
- `LFO Mode`: `Sixteenth`
- `LFO 16th`: `2 / 16` (an eighth; display format UNCONFIRMED, read back after setting)
- `LFO Wave`: `Square`
- `LFO Amount`: `60 %`
- `LFO Offset`: `0.0°` (try `180°` to put the open half on the off-beat)
- `Dry/Wet`: `100 %`
Move first: `LFO Amount` (how deep the chop), then `LFO Offset` against the kick. For a pumping chop keyed by the kick
use the envelope instead: `S/C On` `On`, `S/C EQ On` `On`, `S/C EQ Type` `Low pass`, `S/C EQ Freq` `120 Hz`,
`Env Amount` `-60 %`, `Env Release` `150 ms` (the kick as source must be picked in Live's sidechain chooser).

### pad
On a sustained pad. Why: a slow, stereo-offset LFO keeps a long pad moving and wide, and the low cutoff keeps it under the stabs.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `12dB`
- `Circuit`: `MS2`
- `Frequency`: `2.00 kHz`
- `Resonance`: `15 %`
- `LFO Mode`: `Rate`
- `LFO Wave`: `Sine` (or `Wander` for less regular movement)
- `LFO Freq`: `0.10 Hz`
- `LFO Amount`: `12 %`
- `LFO Stereo Mode`: `Phase`
- `LFO Phase`: `90°`
- `Dry/Wet`: `100 %`
Move first: `Frequency`, then `LFO Phase` (more = wider, but check mono).

### dub-throw
On a return after the Echo (or before it), fed by a send. Why: band-passing the repeats keeps them out of the kick and
the hats, and a slow LFO lets each repeat sound a little different, like a dub desk.
- `Filter Type`: `Band-pass`
- `Filter Slope`: `12dB`
- `Circuit`: `SVF`
- `Frequency`: `450 Hz` (up to `1.20 kHz` for a brighter throw)
- `Resonance`: `30 %`
- `LFO Mode`: `Rate`
- `LFO Wave`: `Sine`
- `LFO Freq`: `0.25 Hz`
- `LFO Amount`: `20 %`
- `Dry/Wet`: `100 %`
Move first: `Frequency` (where the repeats sit), then `Resonance`. Ride the send, not the filter.

### bass-top
On a mid bass or the top layer over a sub. Why: the envelope opens the cutoff on each note, so the bass bites on the attack
and closes into the groove; a little drive adds harmonics small speakers can play.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `DFM`
- `Frequency`: `400 Hz`
- `Resonance`: `35 %`
- `Drive`: `15 %`
- `Env Amount`: `40 %`
- `Env Attack`: `1.00 ms`
- `Env Release`: `120 ms`
- `Output`: `-2.0 dB`
- `Dry/Wet`: `100 %`
Move first: `Env Amount` (how much it barks), then `Frequency`. Keep `LFO Amount` at `0.0 %` and `LFO Phase` at `0.0°` on bass (mono).

### drums
On a hat, shaker or percussion loop. Why: a synced LFO on a high cutoff makes a static hat loop open and close per beat;
Baker's PERC chain is a Simpler hat into exactly this.
- `Filter Type`: `Low-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `SVF`
- `Frequency`: `7.30 kHz`
- `Resonance`: `50 %`
- `LFO Mode`: `Synced`
- `LFO Synced`: `1/4` (display text UNCONFIRMED; read back after setting)
- `LFO Wave`: `Sine`
- `LFO Amount`: `20 %`
- `Dry/Wet`: `100 %`
Move first: `Frequency` (how dull the hat gets at the bottom of the cycle), then `LFO Amount`.

### texture
On a noise layer, a resampled loop, or a percussion bounce. Why: a driven band-pass turns a full sound into a thin,
nasal ear-candy layer; drive puts back the level the narrow band takes away (Ableton's own ear-candy tutorial).
- `Filter Type`: `Band-pass`
- `Filter Slope`: `24dB`
- `Circuit`: `SVF`
- `Frequency`: `2.20 kHz`
- `Resonance`: `19 %`
- `Drive`: `75 %`
- `Output`: `-6.0 dB`
- `Dry/Wet`: `100 %`
- Variant: `Filter Type` `Comb` with `Filter Morph` `30 %` and a slow `LFO Freq` `0.15 Hz` at `LFO Amount` `25 %` for a flanged, metallic bed.
Move first: `Frequency`, then `Drive` against `Output`.

### bus
On a group (drums, music) for a breakdown or a transition. Why: the DJ type is one bipolar knob, low-pass one way and
high-pass the other, like a DJ mixer's filter; Disclosure treat a filter on the group exactly this way.
- `Filter Type`: `DJ`
- `Control`: `0.0 %` (neutral), automated to `-60 %` (lows only) in the breakdown or `50 %` (highs only) for a thin lift
- `Resonance`: `20 %`
- `Dry/Wet`: `100 %`
Move first: how far `Control` goes, then `Resonance`. Check the neutral point leaves the sound untouched (A/B the device on/off).

## Pro settings seen

Most sessions show Auto Filter Legacy (the pre-12 device: "Clean" circuit, LFO Amount on a 0-30 scale). Cutoffs,
resonance, slopes and rates carry over; LFO amounts do not.

- Stab switched to a 12 dB band-pass at 844 Hz, Res 48 %, LFO Amount 20.2, Rate 0.39 Hz; the "LFO Frequency" lane opened for automation. Djoko Breakbeat 1:35:52–1:35:56 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C29)
- STAB chain: 24 dB low-pass, Clean, Freq 1.25 kHz, Res 41 %, LFO Amount 14.8, Rate 0.64 Hz, sine, then Echo "Tweezy Tape". Djoko Breakbeat 1:33:38 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C27)
- STAB: 24 dB low-pass at 3.37 kHz, Res 51 %, LFO Amount 15.0, Rate 0.20 Hz, sine. Steawko 90s 54:49 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C23)
- Hat (Simpler "3112R HH") → Auto Filter: low-pass, 24, Clean, 7.31 kHz, Res 50 %, LFO Amount 17.1, Rate 1/4 synced, Offset 5.71°. Baker Street Wisdom 13:34 (syntho-josh-baker-street-wisdom-full-track-breakdown C39)
- Mochakk remake: low-pass at 3.88 kHz, Res 3.0 %, 24, LFO Amount 30.0 at 1/2 with a ramp shape (name UNCONFIRMED). Rhodes Da Fonk 07:40–08:00 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C32)
- An off-beat-hating fix: LFO at 1/2 on a 24 dB low-pass at 19.9 kHz, Res 17 %, Amount 30.0, Offset 223°, so the filter dips on the unwanted beat-one shaker. Disclosure No Cap 26:25–27:14 (disclosure-disclosure-no-cap-production-breakdown-part1 C15)
- Low-pass LFO changing once a bar, Res 64 %, Amount 4.6 %, Mode Synced, Freq about 491 Hz (UNCONFIRMED). DOJO Beatport 14:46–14:56 (dojo-music-the-4-techniques-behind-my-1-beatport-track C45)
- Piano "punch": 24 dB low-pass at about 455 Hz, Res about 52 % (UNCONFIRMED digits). DOJO Beatport 10:01–10:15 (dojo-music-the-4-techniques-behind-my-1-beatport-track C31)
- Rhodes under a 24 dB low-pass at 513 Hz, Res 29 %. Rau Chords 00:20–00:50 (dojo-music-how-ben-rau-writes-his-chords-melodies C3)
- Band-pass at 2.22 kHz, Drive 77 %, Res 19 %, 24, SVF: "probably very quiet, so drive it". Ableton Ear Candy 04:11–04:30 (ableton-how-to-create-ear-candy-using-resampling-techniques C15)
- Dub route: chord pitched down through Redux, Auto Filter band-pass around 450, slope 12, slow LFO about 10, then Echo at dotted 1/8. Web Stab Keys Pad C36 (Aykan Esen, Attack Magazine, 29.03.2021; web-stab-keys-pad C36)
- Dub delay return: Auto Filter as a high-pass at 280 Hz, very low resonance, LFO amount 22 at 0.25 Hz. Web Stab Keys Pad C35 (Adam Douglas, Attack Magazine, 09.03.2021; web-stab-keys-pad C35)
- Vocal thinned with a high-pass Auto Filter, Q 0.22 ("isn't the greatest sound of filter"). Chris Lake Vocal Riser 10:03–10:40 (musicradar-tech-chris-lake-in-the-studio-explaining-how-to-create-vocal C19)
- An Auto Filter there only to be automated through the breakdown (Frequency lane up to 20.0 kHz). DOJO Stock 10:14–10:20 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C21)
- Noise riser: low-pass, Clean, 24, Freq and Res both automated (8.93 kHz, 40 % at one point). Dilby Transitions 15:08 (dilby-create-transition-effects-for-your-tracks-white-noise C76)
- Bass chain order: Operator → Drum Buss → Compressor → EQ Eight → Auto Filter. Summit Tech House Pros 01:12–01:22 (john-summit-how-to-make-tech-house-like-the-pros C22)
- On Main: Auto Filter at 128 Hz, 24, Res 29 %, SVF, Dry/Wet 100 % (a high-pass, by the curve). Disclosure Strous Remix 1:32:51 (chris-lake-remixing-disclosure-s-next-tune-with-guy-and-marco-strous-part2 C7)
- Baker's lead Auto Filter presets: MS2, 12 dB, Freq 3.67 kHz, Res 93 %, Drive 8.00 dB, Envelope -36.3, LFO 0.85 Hz with Quantize 0.5; and a band-pass "BP Spreader" at 1.11 kHz, Drive 24 dB, LFO 1/4, Phase 180°. Baker Twenty Minutes 14:02–14:21 (syntho-making-a-track-in-20-minutes-josh-baker C33)

## Pitfalls

- **Legacy vs Live 12**: sets made before the new Auto Filter load **Auto Filter Legacy**, class `AutoFilter`, with
  different names (`LFO Frequency`, `LFO Sync`, `Filter Circuit - LP/HP`, `Env. Modulation`, `Morph`, `Slope`). Read the
  device with `live_track` first; this guide's names apply only to `AutoFilter2`.
- **Stepped values that are not quantized**: `LFO Synced` (raw 0..21), `LFO 16th` (1..64), `LFO Steps` (2..64),
  `LFO S&H` and `Env S&H` (-6..0) are raw indexes. Pass the text exactly as Live shows it (`"1 / 16"`, `"16 / 16"`;
  spaces and case are ignored by `live_set`). A fraction that matches no step (`"1/7"`) is refused with the list
  of steps; other text that matches no step falls back to a search on its first number, so read the value back. A bare number is the raw index: `LFO Synced` `5` is the sixth step, not "5".
- **Which rate control is live** depends on `LFO Mode`: `LFO Freq` (Rate), `LFO Time` (Time), `LFO Synced` (Synced,
  presumably Triplet and Dotted), `LFO 16th` (Sixteenth). Setting the wrong one changes nothing. Set the mode first.
- **Controls that do nothing until another is set**: `LFO*` until `LFO Amount` > 0 %; `Env Attack`/`Env Release`
  until `Env Amount` ≠ 0 %; `Control` only in `DJ`; `Pitch` and `Formant` only in `Vowel`; `Filter Morph` only in
  Morph, Comb, Notch+LP and Vowel; `Circuit` only for Low-pass, High-pass, Band-pass, Notch and Morph; `Filter Slope`
  vs `Morph Slope` by type; `LFO Offset` only in synced or Sixteenth modes; `LFO Spin` only in Spin stereo mode;
  `LFO Steps` / `LFO S&H` only with the matching `LFO Q Mode`; the `S/C EQ` controls only with `S/C EQ On`.
- **Bipolar parameters on a 0..1 raw scale**: `Env Amount` and `Control`. A bare `0` is very likely `-100 %`, not
  neutral (UNCONFIRMED where raw 0.5 lands). Always pass `"0.0 %"`, `"-60 %"`.
- **Frequency, Resonance, Drive, Output are raw 0..1**. `"800 Hz"` works; the bare number `800` is out of range and
  `0.8` is some unknown frequency.
- Live's spellings: `Low-pass` with a hyphen, `S & H` with spaces in `LFO Wave`, `S&H` without spaces in `LFO Q Mode`,
  and `Low pass` / `High pass` (lower case, no hyphen) in `S/C EQ Type`.
- **Drive and resonance raise the level**; PRD has no resonance limiting and can whistle loud. Pull `Output` down
  and A/B at matched level.
- **Stereo LFO on bass**: `LFO Phase` or `LFO Spin` other than 0 makes the left and right cutoffs differ: the bass goes
  stereo and loses weight in mono. Keep them at 0 on anything below about 150 Hz.
- The sidechain source track and tapping point are choosers in the device, not parameters; `S/C On` alone does not
  pick the kick.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.2 Auto Filter: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, class `AutoFilter2` (`banks`: Main, LFO, Envelope, Quantization; `read`: every
  parameter with raw range, quantized flag and menu items) and class `AutoFilter` (Legacy names).
- `dj learn find` (macwhite repo, 29.11.2026): "Auto Filter", "Auto Filter LFO", "Auto Filter sweep"; citations inline above.
- MCP `AbletonMCP_Remote_Script/handlers/params.py` (how `live_set` matches shown text: whitespace and case ignored, step scan then bisection).
