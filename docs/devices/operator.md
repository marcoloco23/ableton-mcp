# Operator
Class: `Operator` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#operator

## What it is for
Four oscillators (A, B, C, D) that can frequency-modulate each other, plus a filter, an LFO, a pitch envelope
and a waveshaper. The Algorithm decides which oscillators are heard (carriers) and which only change the tone
of others (modulators). In house: sub bass, FM bass tops, short saw stabs, bells and plucks, simple pads,
noise risers, cowbells and FM percussion. Kolter's advice for bass: "learn Operator".

How FM works here, in one line: a modulator's **Level** sets how bright the carrier gets; the **Coarse ratio**
between them sets which harmonics appear (whole numbers = harmonic, Fine offsets = inharmonic/metallic).

## Controls

Values below come from Live (`read` in `_sources/live12_params.json`) unless marked. Oscillators B, C and D have the
same parameters as A with their letter (`B Coarse`, `Osc-B Level`, `Be Decay` ...).

### Global
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Algorithm` | How A-D connect (who modulates whom) | `Alg. 1` .. `Alg. 11` (quantized menu) | `Alg. 1` (stack) or `Alg. 11` (all heard) |
| `Volume` | Output level | shown dB, raw 0..1 | `-6.0 dB` |
| `Transpose` | Global transpose, also moves held notes | -48..48 st | `0 st` |
| `PB Range` | Pitch-bend range | 0..24 st | `+5 st` (shown) |
| `Panorama` | Pan | raw -1..1, shown `C` | `C` |
| `Pan < Key` | Low notes left, high notes right | 0..100 | `0` |
| `Pan < Rnd` | Random pan per note | 0..100 | `0` |
| `Tone` | High-frequency content; less = less aliasing | 0..100 % (raw 0..1) | `70 %` |
| `Time` | Scales every envelope's rates (not Beat/Sync repeat times) | -100..100 % | `0 %` |
| `Time < Key` | Envelopes run faster on higher notes | -100..100 % | `0 %` |
| `Spread` | Two detuned voices per note, hard L/R (CPU heavy) | 0..100 % | `0 %` (bass), `20 %` (pads) |
| `Glide On` | Polyphonic glide | `Off` / `On` | `Off` |
| `Glide Time` | Glide time; does nothing unless `Glide On` is `On` | shown ms, raw 0..1 | `50.0 ms` |
| Voices | Max polyphony, up to 32; at 1 overlapping notes play legato | (name UNCONFIRMED) | 6-12 for chords, 1 for mono bass |
| Retrigger (global R) | Retrigger a repeated note instead of a new voice | (name UNCONFIRMED) | |
| Antialias / Interpolation | Quality switches; off saves CPU | (names UNCONFIRMED) | leave on |
| MIDI routing (Vel, Key, AT, PB, MW to two targets each) | Global display matrix | (names UNCONFIRMED) | |

Algorithms: the manual only draws them. Well established: **Alg. 1** is the stack D → C → B → A, only A is heard
(the default). **Alg. 11** is all four side by side, all heard, no FM (additive). The nine in between mix
stacks and parallel carriers; their exact shapes are UNCONFIRMED here, so look at the icon in Live before using one.

### Oscillators (A shown; B, C, D the same)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Osc-A On` | Oscillator on/off (off saves no CPU, per the manual) | `Off` / `On` | `On` |
| `Osc-A Level` | Output level. On a modulator: FM depth (brightness), not loudness | shown dB, raw 0..1 | carrier `0.0 dB`, modulator `-12 dB` |
| `Osc-A Wave` | Waveform | `Sine`, `Sine 4 Bit`, `Sine 8 Bit`, `Saw 3`, `Saw 4`, `Saw 6`, `Saw 8`, `Saw 16`, `Saw 32`, `Saw 64`, `Saw D`, `Square 3`, `Square 4`, `Square 6`, `Square 8`, `Square 16`, `Square 32`, `Square 64`, `Square D`, `Triangle`, `Noise Looped`, `Noise White`, `User` | `Sine` |
| `A Coarse` | Frequency ratio in whole numbers (harmonic) | raw 0..48, shown `1`; raw 0 is likely `0.5` (UNCONFIRMED) | `1` |
| `A Fine` | Fractional ratio offset (inharmonic / detune) | 0..1000 | `0` |
| `A Fix On ` | Fixed frequency, ignores note pitch (drums). **The API name ends in a space** | `Off` / `On` | `Off` |
| `A Fix Freq` | Fixed frequency | shown Hz, raw 0..1 | `100 Hz` |
| `A Fix Freq Mul` | Multiplier for the fixed frequency (Freq x Multi = Hz) | raw 0..5, shown `1` | `1` |
| `A Freq<Vel` | Velocity changes oscillator pitch | -100..100 | `0` |
| `A Quantize` | Makes `A Freq<Vel` jump in whole ratios | `Off` / `On` | `On` |
| `Osc-A Feedb` | Self-modulation; only works on an oscillator nothing modulates | 0..100 % | `0 %` |
| `Osc-A Phase` | Start phase (one full cycle over the range) | 0..100 % | `0 %` |
| `Osc-A Retrig` | Restart the wave at the same phase each note | `Off` / `On` | `On` (sub, tight bass) |
| `Osc-A Lev < Vel` | Velocity to level; on a modulator = velocity to brightness | -100..100 % | `0 %` |
| `Osc-A Lev < Key` | Note pitch to level, centred on C3 | -100..100 % | `0 %` |
| `Osc-A < Pe` | Pitch envelope reaches this oscillator | `Off` / `On` | `On` (default) |
| `Osc-A < LFO` | LFO (Dest. A) reaches this oscillator's pitch | `Off` / `On` | **`Off` unless you want vibrato** (default `On`) |
| Repeat, 16/32/64 partials, harmonics editor | User waveform tools | (names UNCONFIRMED; editor is not a parameter) | |

### Oscillator envelopes (`Ae` = A, `Be`, `Ce`, `De`)
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Ae Attack` | Initial to Peak (linear) | shown ms, raw 0..1 | `1.00 ms` |
| `Ae Decay` | Peak to Sustain (exponential) | shown ms/s, raw 0..1 | `300 ms` |
| `Ae Sustain` | Held level | shown dB, raw 0..1 | `0.0 dB` |
| `Ae Release` | To silence after note off | shown ms, raw 0..1 | `60.0 ms` |
| `Ae Init` | Start level | shown dB | `-inf dB` |
| `Ae Peak` | Level at end of attack | shown dB | `0.0 dB` |
| `Ae Mode` | Loop mode | `None`, `Loop`, `Beat`, `Sync`, `Trigger` | `None` |
| `Ae Loop` | Loop time (Loop mode) | shown ms | `100 ms` |
| `Ae Retrig` | Repeat time in Beat/Sync mode. **Raw is an index 0..14, not quantized** | shown `1/16` etc. | `1/16` |
| `Ae R < Vel` | Velocity scales the envelope rates (Time < Vel) | -100..100 % | `0 %` |

`Trigger` ignores note off (one-shot drums). `Sync` quantizes repeats to the 16th grid but only while the transport
runs; stopped, it acts like `Beat`.

### LFO
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO On` | LFO on/off (off saves CPU) | `Off` / `On` | `Off` |
| `LFO Type` | Wave | `Sine`, `Square`, `Triangle`, `SwUp`, `SwDown`, `S&H`, `Noise` | `Sine` |
| `LFO Range` | Low = 50 s .. 30 Hz, High = 8 Hz .. 12 kHz, Sync = tempo | `Low`, `High`, `Sync` (the manual says "Hi") | `Sync` |
| `LFO Rate` | Rate in Low/High | raw 0..127, shown like `100.00` | |
| `LFO Sync` | Rate in Sync. **Raw is an index 0..14, not quantized** | shown `1/16` etc. | `1/8` |
| `LFO Amt` | Overall LFO depth; scales A and B amounts | 0..100 % (raw 0..1) | `10 %` |
| `LFO Amt A` | Depth to Dest. A (oscillator pitch + filter) | -100..100 % | `100 %` |
| `Filt < LFO` | LFO (Dest. A) reaches filter cutoff | `Off` / `On` | `Off` |
| `LFO Dst B` | Second target | `Off`, `OSC Volume A`, `OSC Volume B`, `OSC Volume C`, `OSC Volume D`, `OSC Crossfade A/C`, `OSC Crossfade B/D`, `OSC Feedback`, `OSC Fixed Frequency`, `FM Drive`, `Filter Freq`, `Filter Q (Legacy)`, `Filter Res`, `Filter Morph`, `Filter Drive`, `Filter Envelope Amount`, `Shaper Drive`, `LFO Rate`, `LFO Amount`, `Aux Envelope Amount`, `Volume`, `Panorama`, `Tone`, `Time` | `Off` |
| `LFO Amt B` | Depth to Dest. B | -100..100 % | `100 %` |
| `LFO R < K` | Rate follows note pitch (100 % = an oscillator) | 0..100 % (raw 0..1) | `0.0 %` |
| `LFO < Vel` | Velocity to LFO amount | -100..100 % (raw -1..1) | `0.0 %` |
| `LFO Retrigger` | Restart phase each note | `Off` / `On` | `On` |
| `LFO < Pe` | Pitch envelope reaches LFO rate | `Off` / `On` | |
| `Le Attack` `Le Decay` `Le Sustain` `Le Release` `Le Init` `Le Peak` `Le End` `Le Mode` `Le Loop` `Le Retrig` `Le R < Vel` | LFO's own envelope (fades LFO depth in/out) | as the oscillator envelopes | `Le Attack` `400 ms` for a delayed vibrato |

### Filter and shaper
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter On` | Filter on/off (off saves CPU) | `Off` / `On` | `On` |
| `Filter Type` | Type | `Lowpass`, `Highpass`, `Bandpass`, `Notch`, `Morph` | `Lowpass` |
| `Filter Circuit - LP/HP` | Circuit for Lowpass/Highpass | `Clean`, `OSR`, `MS2`, `SMP`, `PRD` | `Clean`; `MS2` for warmth |
| `Filter Circuit - BP/NO/Morph` | Circuit for Bandpass/Notch/Morph | `Clean`, `OSR` | `Clean` |
| `Filter Slope` | Slope | `12 dB`, `24 dB` | `24 dB` |
| `Filter Freq` | Cutoff | shown Hz/kHz, raw 0..1 | `2.00 kHz` |
| `Filter Res` | Resonance (width for BP/Notch) | shown %, raw 0..1.25 | `20 %` |
| `Filter Morph` | LP > BP > HP > Notch > LP (Morph type only) | shown like `0 lp/bp` | |
| `Filter Drive` | Input gain before filter; non-Clean circuits, LP/HP/BP only | 0..24 dB | `0.00 dB` |
| `Filt < Vel` | Velocity to cutoff | -100..100 % | `40 %` |
| `Filt < Key` | Key tracking; 100 % doubles cutoff per octave, centre C3 | -200..200 % | `100 %` |
| `Fe Amount` | Filter envelope depth; 100 % = about 9 octaves | -100..100 % | `40 %` |
| `Fe Attack` `Fe Decay` `Fe Sustain` `Fe Release` | Filter envelope | shown ms / %, raw 0..1 | `0.00 ms`, `180 ms`, `0.0 %`, `50.0 ms` |
| `Fe Init` `Fe Peak` `Fe End` | Filter envelope levels | 0..100 % | `0.0 %`, `100 %`, `0.0 %` |
| `Fe A Slope` `Fe D Slope` `Fe R Slope` | Segment curves | -100..100 % (raw -1..1) | `0.0 %`, `100 %`, `100 %` |
| `Fe Mode` `Fe Loop` `Fe Retrig` `Fe R < Vel` | Filter envelope looping | as oscillator envelopes (`Fe Retrig` raw index 0..14) | `None` |
| `Shaper Type` | Waveshaper after the filter | `Off`, `Soft`, `Hard`, `Sine`, `4Bit` | `Off` |
| `Shaper Drive` | Level into the shaper | -12..12 dB | `4.00 dB` |
| `Shaper Mix` | Shaper dry/wet (0 % bypasses it) | 0..100 % | `100 %` |

### Pitch envelope
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Pe On` | Pitch envelope on/off | `Off` / `On` | `Off` |
| `Pe Amount` | Overall depth; 100 % = levels exactly, -100 % inverts | shown %, **raw -1..1** | `100 %` |
| `Pe Amt A` | Depth to oscillators/LFO switched on with `Osc-x < Pe` | shown %, **raw -100..100** | `100 %` |
| `Pe Init` `Pe Peak` `Pe Sustain` `Pe End` | Pitch levels | -48..48 st | `+12 st`, `+12 st`, `0 st`, `0 st` |
| `Pe Attack` `Pe Decay` `Pe Release` | Times | shown ms, raw 0..1 | `0.00 ms`, `400 ms`, `50.0 ms` |
| `Pe A Slope` `Pe D Slope` `Pe R Slope` | Segment curves | -100..100 % (raw -1..1) | `0.0 %`, `100 %`, `100 %` |
| `Pe Mode` `Pe Loop` `Pe Retrig` `Pe R < Vel` | Looping | as oscillator envelopes | `None` |
| `Pe Dst B` | Second target | same list as `LFO Dst B` | `Off` |
| `Pe Amt B` | Depth to Dest. B | -100..100 % | `100 %` |

## Recipes by role

### bass-top
Two layers. The sub carries the low end; the FM top gives the bass its voice on small speakers. Put them on two
tracks (or two chains) so each can be EQ'd and sidechained on its own.

Sub layer (clean sine, mono, consistent phase so it sits with the kick):
- `Algorithm`: `Alg. 11`
- `Osc-A Wave`: `Sine`
- `Osc-A Level`: `0.0 dB`
- `Osc-B Level`, `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Osc-A Retrig`: `On`
- `Ae Attack`: `1.00 ms`
- `Ae Decay`: `600 ms`
- `Ae Sustain`: `-3.0 dB`
- `Ae Release`: `40.0 ms`
- `Filter On`: `Off`
- `Spread`: `0 %`
- `Osc-A < LFO`: `Off`
Why: a pure sine with retriggered phase is the most predictable sub. Move `Ae Release` first by ear: short enough
that notes don't smear into the next kick.

FM top (deep-house FM bass, Attack Magazine's "B Coarse 2, level down"):
- `Algorithm`: `Alg. 1`
- `Osc-A Wave`: `Sine`
- `A Coarse`: `1`
- `Osc-B Wave`: `Sine`
- `B Coarse`: `2`
- `Osc-B Level`: `-12 dB`
- `Be Decay`: `300 ms`
- `Be Sustain`: `-24 dB`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Attack`: `1.00 ms`
- `Ae Decay`: `400 ms`
- `Ae Sustain`: `-6.0 dB`
- `Ae Release`: `60.0 ms`
- `Osc-B Lev < Vel`: `50 %`
- `Filter Type`: `Lowpass`
- `Filter Freq`: `2.00 kHz`
- `Shaper Type`: `Soft`
- `Shaper Drive`: `4.00 dB`
Why: B's short envelope puts the bite at the start of each note, then the tone settles. Move `Osc-B Level` first
(brightness), then `Be Decay` (how long the bite lasts). High-pass this layer around 100 Hz if a separate sub runs.

Kolter-style two-operator bass (his words: pick the algorithm where two operators are the sound, one square, one sine):
- `Algorithm`: `Alg. 11`
- `Osc-A Wave`: `Sine`
- `Osc-B Wave`: `Square 8`
- `Osc-B Level`: `-12 dB`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
Why: sine for weight, a mellow square (8 harmonics) for presence. The square's level and harmonics number are a
start, not his values (not shown). Also try his "Guitar Bass" preset (Operator > Bass > Guitar Bass.adv).

### stab
Kolter's saw stab ("saw 64 has a lot of harmonics; played as a chord and made shorter it already sounds good"):
- `Algorithm`: `Alg. 11`
- `Osc-A Wave`: `Saw 64`
- `Ae Attack`: `0.00 ms`
- `Ae Decay`: `311 ms`
- `Ae Sustain`: `-inf dB`
- `Ae Release`: `50.0 ms`
- `Osc-B Wave`: `Saw 64`
- `Osc-B Level`: `-6.0 dB`
- `B Fine`: `5`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Filter Type`: `Lowpass`
- `Filter Freq`: `3.50 kHz`
- `Filter Res`: `20 %`
- `Fe Amount`: `30 %`
- `Fe Decay`: `180 ms`
Why: a bright saw, shortened, then a second detuned saw (Kolter: "add a second oscillator and detune it a little";
amount not given, `B Fine` `5` is a start). Move `Ae Decay` first (stab length against the groove), then `Filter Freq`.

### lead
FM pluck/bell lead (general FM practice, not from a lesson):
- `Algorithm`: `Alg. 1`
- `Osc-A Wave`: `Sine`
- `A Coarse`: `1`
- `Osc-B Wave`: `Sine`
- `B Coarse`: `3`
- `Osc-B Level`: `-10 dB`
- `Be Decay`: `400 ms`
- `Be Sustain`: `-inf dB`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Decay`: `800 ms`
- `Ae Sustain`: `-12 dB`
- `Ae Release`: `200 ms`
- `Spread`: `15 %`
- `Glide On`: `On`
- `Glide Time`: `50.0 ms`
Why: ratio 3 gives a hollow, woody pluck that cuts without much level. `B Fine` `500` (ratio 3.5) turns it into a
bell. Move `Osc-B Level` first.

### pad
Julien Earle's "really simple FM pad" (Palms Trax-style italo): two sines, B slightly detuned, a band-pass, an LFO on
the filter and on B's volume:
- `Algorithm`: `Alg. 11`
- `Osc-A Wave`: `Sine`
- `A Coarse`: `1`
- `Osc-A Level`: `-12 dB`
- `Osc-B Wave`: `Sine`
- `B Coarse`: `1`
- `B Fine`: `5`
- `Osc-B Level`: `-17 dB`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Attack`: `400 ms`
- `Ae Release`: `1.20 s`
- `Be Attack`: `400 ms`
- `Be Release`: `1.20 s`
- `Filter Type`: `Bandpass`
- `Filter Slope`: `24 dB`
- `Filter Freq`: `1.12 kHz`
- `Filter Res`: `20 %`
- `LFO On`: `On`
- `LFO Rate`: `52.41`
- `LFO Amt`: `52 %`
- `Filt < LFO`: `On`
- `Osc-A < LFO`, `Osc-B < LFO`: `Off`
- `LFO Dst B`: `OSC Volume B`
- `Spread`: `20 %`
Why: the two near-unison sines beat slowly; the LFO moves filter and level ("you can hear that movement now").
Whether he used Alg. 11 is not shown; the attack/release and Spread are mine. Move `LFO Rate` first.

### texture
Rhythmic filtered-noise bed under the groove:
- `Algorithm`: `Alg. 11`
- `Osc-A Wave`: `Noise White`
- `Osc-A Level`: `-12 dB`
- `Osc-B Level`, `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Mode`: `Sync`
- `Ae Retrig`: `1/16`
- `Ae Attack`: `0.00 ms`
- `Ae Decay`: `60.0 ms`
- `Ae Sustain`: `-inf dB`
- `Filter Type`: `Bandpass`
- `Filter Freq`: `6.00 kHz`
- `Filter Res`: `40 %`
- `LFO On`: `On`
- `LFO Type`: `S&H`
- `LFO Range`: `Sync`
- `LFO Sync`: `1/16`
- `Filt < LFO`: `On`
- `Osc-A < LFO`: `Off`
- `LFO Amt`: `30 %`
Why: one held note becomes a 16th-note shaker whose colour changes every step (the manual's own tip: LFO noise is
the key to hats). `Sync` mode only syncs while the transport plays. Move `Ae Decay` first (tick vs. hiss).

### build
Cr2's "second method" white-noise riser in Operator, plus a pitch rise:
- `Osc-A Wave`: `Noise White`
- `Osc-B Level`, `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Attack`: `0.00 ms`
- `Ae Sustain`: `0.0 dB`
- `Filter Type`: `Highpass`
- `Filter Freq`: automate `200 Hz` to `8.00 kHz` over the 8 or 16 bars of the build
- `Filter Res`: `30 %`
Why: a rising high-pass on noise is the plainest riser; automate it (and `Volume`) with `live_automate`. For a tonal
riser use `Osc-A Wave` `Saw 16`, `Pe On` `On`, `Pe Init` `-12 st`, `Pe Peak` `0 st`, `Pe Attack` set to the build length.

### drums
FM cowbell / perc in Fixed mode (Point Blank shows Disclosure's "Shout Cowbell" is an Operator; its values were not
legible, these are classic two-square cowbell values):
- `Algorithm`: `Alg. 11`
- `A Fix On `: `On`
- `A Fix Freq`: `540 Hz`
- `Osc-A Wave`: `Square 8`
- `B Fix On `: `On`
- `B Fix Freq`: `800 Hz`
- `Osc-B Wave`: `Square 8`
- `Osc-B Level`: `0.0 dB`
- `Osc-C Level`, `Osc-D Level`: `-inf dB`
- `Ae Mode`, `Be Mode`: `Trigger`
- `Ae Decay`, `Be Decay`: `200 ms`
- `Ae Sustain`, `Be Sustain`: `-inf dB`
- `Filter Type`: `Bandpass`
- `Filter Freq`: `1.00 kHz`
Why: fixed frequencies give the same pitch on any key; Trigger makes the length independent of the note. Whether
`A Fix Freq` alone reaches 800 Hz at `A Fix Freq Mul` `1` is UNCONFIRMED; read it back after setting.

## Pro settings seen
- Kolter Dive 2 31:14–31:18 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C29 asked for a bass-plugin tip: "learn Operator")
- Kolter Dive 2 11:28–11:44 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C1 bass: the algorithm where two operators are the sound, one square, one sine; which algorithm not shown)
- Kolter Dive 2 18:08–18:29 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C13 stab: Wave Sw64, Attack 0.00 ms, Decay 311 ms, Sustain -inf dB, Release 50.0 ms, played as a chord)
- Kolter Dive 2 20:21–20:30 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C17 add a second oscillator and detune it a little; amount not given)
- Kolter Dive 3 1:45:18–1:45:51 (lessons-in-live-dive-in-live-w-kolter-part2 C40 the bass on "Get Sexy" is the Operator preset "Guitar Bass": "That's it.")
- Web Bass C17 (web-bass C17 Attack, 18.7.2014: raw FM deep-house bass, B Coarse 2, B Level about -12 dB)
- Earle Palms Trax 03:38–04:09 (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C12 FM pad: A Coarse 1 -12 dB; B Coarse 1 Fine 5 -17 dB; LFO Rate 52.41, Amount 52 %; filter 1.12 kHz, Res 20 %, 24; LFO on filter and on B's volume)
- Djoko Breakbeat 54:42 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part1 C38 TEXTURE BASS: A Level -12 dB, B-D -inf dB, Sine, Attack 0.00 ms, Decay 600 ms, Release 50.0 ms, Sustain 0.0 dB, Filter 18.5 kHz Res 20 %, LFO off; may be defaults)
- Disclosure Strous Remix 3:18:53 (chris-lake-remixing-disclosure-s-next-tune-with-guy-and-marco-strous-part3 C7 a Pitch device at -36 st before Operator; envelope panel Attack 15.7 ms, Initial +48 st, Peak +24 st, Sustain 0 st; Glide Time 50.0 ms; Tone 12 %; some digits UNCONFIRMED)
- Cr2 Transitions 05:36–05:56 (sample-tools-by-cr2-transitions-for-deep-house-in-ableton-prod-cast-video C18 riser: set an oscillator's wave to white noise)
- Snowden Digitise 04:07–04:13 (super-serious-coaching-track-breakdown-danny-snowden-digitise-locus C11 bassline = TB-303 layered with an Operator playing the same clip)
- Point Blank Latch 07:43–07:59 (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C10 a cowbell made in Operator, "Shout Cowbell", then a Reverb)
- Producer Notes You & Me 04:05–04:10 (producer-notes-by-fran-ois-tutorial-flume-disclosure-you-me-flume-remix-ableton-live-9 C13 Operator bass into a Compressor keyed from "SC": Ratio 2.00:1, Attack 2.00 ms, Release 50.0 ms)
- Producer Notes You & Me 07:45–08:19 (producer-notes-by-fran-ois-tutorial-flume-disclosure-you-me-flume-remix-ableton-live-9 C23 a Rhodes-like part from two Operators plus a Sampler, Ping Pong Delay, sidechained Compressor)

## Pitfalls
- **`A Fix On `, `B Fix On `, `C Fix On `, `D Fix On ` end in a space** in Live's API. `live_set` trims names, so
  `"SYNTH / Operator / A Fix On"` finds it; a raw LOM lookup by name needs the space.
- **The LFO detunes everything by default.** `Osc-A < LFO` .. `Osc-D < LFO` read `On` and `LFO Amt A` `100 %`. Turning
  `LFO On` for a filter wobble also wobbles every oscillator's pitch. Switch the `Osc-x < LFO` you don't want to `Off`.
- Same for the pitch envelope: `Osc-x < Pe` default `On`; nothing happens until `Pe On` is `On`.
- `Ae Retrig` .. `De Retrig`, `Fe Retrig`, `Le Retrig`, `Pe Retrig` and `LFO Sync` are index menus (raw 0..14) that Live
  calls **not quantized**. Pass the shown text (`"1/16"`); a bare number picks a step by index.
- Levels, times, `Filter Freq`, `Glide Time`, `Tone`, `LFO Amt` are raw 0..1 with a dB/ms/Hz/% display. Always pass the
  shown text. `Pe Amount` is raw -1..1 but `Pe Amt A` is raw -100..100, both shown in %: a bare `50` means different things.
- `Filter Res` raw goes to 1.25 (shown up to 125 %, UNCONFIRMED). High resonance on a 24 dB MS2/PRD filter screams.
- Two circuit parameters: `Filter Circuit - LP/HP` only matters for Lowpass/Highpass, `Filter Circuit - BP/NO/Morph`
  for the others. `Filter Drive` does nothing on `Clean` or on Notch/Morph. `Filter Morph` only works with `Morph`.
- `Osc-x Feedb` does nothing on an oscillator that another one modulates.
- A modulator's `Level` is timbre, not volume. To make a sound quieter, use `Volume` or the carrier's level.
- `Glide Time` does nothing while `Glide On` is `Off`. `LFO Range` items are `Low` / `High` / `Sync` (the manual says "Hi").
- `Sync` envelope mode only syncs while the transport runs.
- `Spread` is CPU-heavy and puts two voices hard left/right: keep it `0 %` on anything under ~150 Hz (mono low end).
- `Ae Attack` `0.00 ms` on a sine can click; use `1.00 ms` to `2.00 ms` on subs.
- Turning an oscillator off does not save CPU (manual). Turning off the filter, LFO and pitch envelope does.
- Key tracking (`Filt < Key`, `Osc-x Lev < Key`) is centred on C3.
- Aliasing: bright waves (`Saw 32`, `Saw 64`) and high FM levels on high notes fold back. Lower `Tone` or use fewer harmonics.
- `A Coarse` raw 0..48: shown `1` at raw 1; raw 0 is probably `0.5` (UNCONFIRMED). Pass shown text.

## Sources
- Live 12 Reference Manual, Operator: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#operator
  (complete parameter list: #the-complete-parameter-list; LFO ranges, envelope modes, filter circuits, CPU notes)
- `_sources/live12_params.json` → `Operator` (`banks` + `read`, 194 parameters with ranges and menu items)
- `dj learn find Operator`, `"Ableton Operator"`, `"Operator FM"` (macwhite repo), citations above
