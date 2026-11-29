# Meld
Class: `InstrumentMeld` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#meld

## What it is for
Two independent "macro oscillator" engines (A and B), each with its own oscillator type, two macro knobs, filter,
amp and modulation envelopes, two LFOs and a modulation matrix, mixed into one voice. Scale-aware oscillators and
filters can follow Live's key. In house: moving chord stabs and pads (Swarm oscillators, the Chord oscillator),
subs and bass tops (Sub, Basic Shapes), and textures (Rain, Crackle, Noise Loop, Bubble) that stay in key.

## Controls

Only eight Meld parameter names are confirmed (Live 12's bank map). They show the API naming pattern:
`MeldVoice_Engine<A|B>_<Section>_<Param>`. Everything else below is named as the manual names it, with
"(name UNCONFIRMED)". Read Meld with `live_track` to get the real names before setting anything else.

### Confirmed (bank "Main")
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `MeldVoice_EngineA_Oscillator_OscillatorType` | Engine A oscillator type | menu, see list below (API item text UNCONFIRMED) | `Basic Shapes` |
| `MeldVoice_EngineA_Oscillator_Macro1` | Engine A macro 1 (meaning depends on type) | UNCONFIRMED | |
| `MeldVoice_EngineA_Oscillator_Macro2` | Engine A macro 2 | UNCONFIRMED | |
| `MeldVoice_EngineA_Filter_Frequency` | Engine A filter cutoff / centre | Hz (UNCONFIRMED format) | |
| `MeldVoice_EngineB_Oscillator_OscillatorType` | Engine B oscillator type | as A | |
| `MeldVoice_EngineB_Oscillator_Macro1` | Engine B macro 1 | UNCONFIRMED | |
| `MeldVoice_EngineB_Oscillator_Macro2` | Engine B macro 2 | UNCONFIRMED | |
| `MeldVoice_EngineB_Filter_Frequency` | Engine B filter cutoff | Hz | |

### Oscillator types and what Macro 1 / Macro 2 do (manual)
The manual says 24 types; its own list has 25 (Chord was likely added in a 12.x update). Menu order and API
spelling are UNCONFIRMED. (♭♯) = scale aware.

| Type | Macro 1 | Macro 2 | House use |
|---|---|---|---|
| Basic Shapes | Shape (sine > tri > saw > square) | Tone (pulse width) | bass, simple leads |
| Dual Basic Shapes (♭♯) | Shape | Detune (adds a detuned copy) | fat bass top, leads |
| Noisy Shapes | Shape | Rough (noise distortion) | gritty stabs |
| Square Sync | Freq 1 | Freq 2 | sync leads |
| Square 5th | 5th Amt (morph to a fifth above) | P Width | organ-ish stabs |
| Sub | Tone (sine to square) | Aux (adds a lower subharmonic sine) | sub bass |
| Swarm Sine / Triangle / Saw / Square (♭♯) | Motion | Spacing (fades into more complex chords) | pads, chord stabs |
| Harmonic Fm | Amount | Ratio | FM bass/bells |
| Fold Fm | Amount | Shape | aggressive tops |
| Squelch | Amount | Feedback | acid-ish |
| Simple Fm | Amount | Ratio | bells, plucks |
| Chip (♭♯) | Tone | Rate | blips |
| Shepard's Pi | Rate (below 50 falls, above 50 rises, 50 still) | Width (octaves) | endless risers |
| Tarp | Decay | Tone | percussive tones |
| Extratone | Pitch | Env Amount | kicks/zaps |
| Noise Loop | Rate | Fade | textures |
| Filtered Noise | Freq | Width | hats, air |
| Bitgrunge | Freq | Mult (sub-octaves; max = none) | lo-fi bass |
| Crackle | Density | Intensity | vinyl-like texture |
| Rain | Tone (tonal, follows notes) | Rate | in-key texture |
| Bubble | Density | Spread | ear candy |
| Chord | Shape (intervals) | Inversion | one-finger chords; follows the set scale if Use Current Scale is on |

### Per engine (names UNCONFIRMED)
| Control (manual name) | What it does | Range / values |
|---|---|---|
| Engine on/off | Off also turns off that engine's filter | Off / On |
| Octaves, Semitones, Cents | Engine pitch; semitones become scale degrees with Use Current Scale | |
| Filter on/off, Filter Type | 17 types: SVF 12dB, SVF 24dB (L-B-H-N morph macro), MS2 low-pass / high-pass, OSR band-pass, LP Crunch 12dB, LP Switched Res, Filther, Eq Peak, Eq Notch, Phaser, Redux, Vowel, Comb +, Comb -, Plate Resonator (♭♯), Membrane Resonator (♭♯) (manual; spelling UNCONFIRMED) | |
| Filter macros | Usually Q and Drive; change with type | |
| Amp envelope / Mod envelope | Attack, Decay, Sustain, Release, slopes; loop modes Trigger, Loop, AD Loop; mod env adds Initial, Peak, Final | |
| Link Envelopes | Links A and B envelopes | |
| LFO 1 | Types Basic Shapes, Ramp, Wander, Alternate, Euclid, Pulsate; Hz or synced; FX1/FX2 shapers | |
| LFO 2 | Sine, Tri, Saw Up, Saw Down, Rectangle, Random S&H | |
| Matrix | Sources (envs, LFOs, Velocity, Pitch, Random, PB, Press, MW, MPE) to any target | |
| Settings | Osc Key Tracking (off = always C3), Phase Reset, Phase Spread, Oscillator / Filter Scale Awareness, Glide Porta / Gliss + Glide Time | |
| Mix | Volume, Pan, Tone Filter (+ cuts lows, - cuts highs), Limit (per voice) | |

### Global (names UNCONFIRMED)
| Control | What it does |
|---|---|
| Mono / Poly | Mono with Legato; Poly 2-12 voices |
| Spread | Range of the Spread mod source; does nothing unless Spread is routed in the matrix |
| Stacked Voices | Duplicates both engines per note (heavy CPU) |
| Mixer Drive | Per-voice saturation after the mix, before the limiter |
| Volume | Output |
| Use Current Scale | Follow Live's Scale Mode; transpositions in scale degrees |

Hints from a saved set (Ableton's Taro pack, read from the .als, not the API): `EngineA Volume`, `EngineB TransposeOctaves`,
`EngineB Filter_Frequency`, `FilterType`, `Drive`, `MonoLegato`, `EngineA GlideTime`, `GlideMode`. The API names are
probably these with the `MeldVoice_` prefix pattern; UNCONFIRMED.

## Recipes by role
Values for macros are positions (the display format is UNCONFIRMED); read the device, then set shown text.

### stab
Harvey Jones (Ableton blog) chord: Swarm Square through a 12 dB band-pass moved by a smoothed random LFO at 1/16,
then Auto Pan as a 1/16 volume chopper:
- `MeldVoice_EngineA_Oscillator_OscillatorType`: `Swarm Square`
- `MeldVoice_EngineA_Oscillator_Macro1` (Motion): ~30 % of range
- `MeldVoice_EngineA_Oscillator_Macro2` (Spacing): ~0 % (plain chord from your MIDI)
- Filter Type (name UNCONFIRMED): SVF 12dB at band-pass (L-B-H-N macro to B)
- `MeldVoice_EngineA_Filter_Frequency`: `1.20 kHz`
- LFO 1 (name UNCONFIRMED): random-type, synced `1/16`, smooth on, routed to Engine A filter frequency in the matrix
- Amp envelope: Attack ~1 ms, Decay ~300 ms, Sustain low
- After Meld: Auto Pan-Tremolo, Phase `0°` (or `360°`), rate `1/16` (a volume modulator)
Why: the random filter step on each 16th makes a static chord move "more controlled" when smoothed. Move the
filter frequency first, then the LFO depth.

### pad
- `MeldVoice_EngineA_Oscillator_OscillatorType`: `Swarm Saw`
- `MeldVoice_EngineA_Oscillator_Macro1` (Motion): ~40 %
- `MeldVoice_EngineB_Oscillator_OscillatorType`: `Basic Shapes`, one octave up (Octaves `+1`, name UNCONFIRMED)
- Engine B Volume (name UNCONFIRMED): about 24 dB below Engine A
- `MeldVoice_EngineB_Filter_Frequency`: `676 Hz`
- Amp envelope Attack ~400 ms, Release ~1.5 s
- Mixer Drive: low
Why: the Taro pack's layering (B an octave up, 24 dB down, filtered at 676 Hz) adds air without a second part.
Move Motion first. Follow with an EQ low shelf and a fast compressor if it jumps (Taro: low shelf 33.7 Hz -1.12 dB,
Compressor ratio 4.41, 9 dB makeup).

### bass-top
Taro-pack sub, mono legato with glide:
- `MeldVoice_EngineA_Oscillator_OscillatorType`: `Sub`
- `MeldVoice_EngineA_Oscillator_Macro1` (Tone): ~0 % (pure sine); raise toward square for a bass top
- `MeldVoice_EngineA_Oscillator_Macro2` (Aux): ~0 %
- Engine B: off
- Mono / Poly: Mono, Legato on
- Glide: Porta, Glide Time short (Taro: `0.43`, a raw .als value; whether glide is active there is UNCONFIRMED)
- Phase Reset: on
Why: one sine voice with legato gives slides between overlapping notes (Taro: G0 notes 1.5 beats long with an
overlapping F0). Program overlaps only where you want the slide. Raise Tone first for a top layer, not the sub.

### texture
In-key rain or crackle bed:
- `MeldVoice_EngineA_Oscillator_OscillatorType`: `Rain`
- `MeldVoice_EngineA_Oscillator_Macro1` (Tone): ~60 % (tonal, follows the notes)
- `MeldVoice_EngineA_Oscillator_Macro2` (Rate): ~40 %
- Use Current Scale: on, Oscillator Scale Awareness: on
- Filter: SVF 12dB high-pass around `400 Hz`
Why: a tonal noise that sits in the track's key under the pads. Hold one long chord note. Try `Crackle` for vinyl
dust instead. Move Rate first.

### build
- `MeldVoice_EngineA_Oscillator_OscillatorType`: `Shepard's Pi`
- `MeldVoice_EngineA_Oscillator_Macro1` (Rate): above the 50 midpoint (rising), automate higher toward the drop
- `MeldVoice_EngineA_Oscillator_Macro2` (Width): ~50 %
Why: a Shepard tone rises forever without leaving the register: tension without a pitch target. Rate exactly at 50 = no movement.

## Pro settings seen
- Web Stab Keys Pad C29 (web-stab-keys-pad C29 Harvey Jones, Ableton blog, 26.03.2024: Meld Swarm Square, 12 dB band-pass, random LFO at 1/16, Smooth on, moves the chord's band-pass)
- Web Stab Keys Pad C30 (web-stab-keys-pad C30 Harvey Jones: Auto Pan at phase 0 or 360° becomes a volume modulator; at 1/16 at the end of the Meld chord's chain)
- Stones Taro T13 (als-ableton-taro-pack C10 Engine B an octave up, 24 dB quieter, filtered at 676 Hz; then EQ low shelf 33.7 Hz -1.12 dB and a Compressor ratio 4.41, 9.08 dB makeup)
- Stones Taro T13 bar 5 (als-ableton-taro-pack C9 the sub is a Meld patch on G0 notes 1.5 beats long, F0 overlaps, mono legato on, glide time 0.43, glide active UNCONFIRMED)

## Pitfalls
- Only eight names are confirmed. Everything else: read with `live_track` first; never guess a `MeldVoice_...` name.
- Macro 1 and Macro 2 change meaning with the oscillator type. Set the type first, then the macros.
- Turning an engine off also turns off its filter.
- Spread does nothing unless routed to a target in the matrix.
- Stacked Voices duplicates both engines per note: heavy CPU, and widens the low end. Keep it off on bass.
- Osc Key Tracking off makes every note play C3 (or the scale root): useful for drones/drums, confusing otherwise.
- Use Current Scale changes semitone transposes into scale degrees: an "Octaves/Semitones" value means something
  else once it is on.
- Glide (Porta / Gliss) is only audible with Glide Time above zero; in Mono, only overlapping notes glide.
- Some filter types (Comb, Plate/Membrane resonators, Phaser) can ring loud: turn on Limit in the Mix section.

## Sources
- Live 12 Reference Manual, Meld: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#meld
  (oscillator macros #oscillator-macros, filters #filters-1, global #global-controls-1)
- `_sources/live12_params.json` → `InstrumentMeld` (`banks` only, 8 names)
- `dj learn find Meld`, `"Ableton Meld"` (macwhite repo), citations above
