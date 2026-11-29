# Spectral Resonator
Class: `Transmute` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#spectral-resonator

## What it is for

Puts tuned resonances on a sound's spectrum: from short metallic ring to long washed tones. Tuned to one internal
pitch, or played by MIDI from another track (up to 16 voices), so a drum loop, a noise or a field recording plays
the track's chords. In house: tonal ear candy from resampled sounds, drum loops in key with the bass, a pad made out
of audio, a vocoder-like vocal, a pitched reverb on a return.

## Controls

The 8 names in Live's bank map are confirmed; the rest are the manual's labels with the API name UNCONFIRMED (no
`read` for this class). The `.als` XML names some of them differently (`MidiPitch_Transpose`,
`PartialFrequencies_FrequencyHz`, `Global_DryWet`); those are file names, not API names.

### Pitch and frequency

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Pitch mode Internal / MIDI (name UNCONFIRMED) | Internal: one fixed pitch. MIDI: tuned by notes from another track. | | `Internal` |
| `Hz/Note Mode` | Internal mode: Freq knob in Hz or as a note. | values UNCONFIRMED | Note |
| Freq (name UNCONFIRMED) | Internal pitch. With Use Current Scale on it becomes SD Shift (scale degrees). | Hz or note; screen `110 Hz` | the track's root |
| `Transpose` | MIDI mode: transposes incoming notes. With the scale on: SD Shift. | ±48 st; ±28 scale degrees (manual) | `0` |
| Use Current Scale (name UNCONFIRMED) | Follows the clip's scale (Live 12 scale awareness). | on/off | on, with the clip scale set to the key |
| `Stretch` | Spacing of the harmonics; below 0 compresses, above 0 expands; 100 % = odd harmonics only (square-like). | % (range UNCONFIRMED) | `0.0 %` |
| `Shift` | Transposes the input's spectrum, not the resonator. | ±48 st (manual) | `0.0 st` |
| `Decay` | How long the resonances last. | ms; screen `222 ms` (range UNCONFIRMED) | see recipes |
| HF Damp / LF Damp (names UNCONFIRMED) | Damping of high / low partials, relative to the pitch. | | default |
| Harmonics (name UNCONFIRMED) | Number of partials: more = brighter and more CPU; split between voices. | screen `256` | `256` |
| Quantize (name UNCONFIRMED) | Each harmonic snapped to the scale (chromatic if none). | on/off | on for in-key texture |

### MIDI mode

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| External Source, Tapping Point (routing, UNCONFIRMED in the API) | Which MIDI track drives it, before or after its MIDI effects. | a routing chooser, not a parameter | |
| Mono/Poly (name UNCONFIRMED) | Single voice or chords. | | `Poly` for chords |
| Polyphony (name UNCONFIRMED) | Voices. | 2-16 (manual) | `4` |
| MIDI Gate (name UNCONFIRMED) | On: resonates only while notes play. Off: also responds to audio without notes. Always on in Poly. | on/off | |
| Glide (name UNCONFIRMED) | Slide between notes, Mono only. | ms | |
| PB (name UNCONFIRMED) | Pitch-bend range. Also takes MPE. | 0-24 st (manual) | |

### Modulation and global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Mod mode (name UNCONFIRMED) | None, Chorus (triangle on each partial), Wander (random saws), Granular (random decaying blips; Mod Rate sets density). | manual names | `None` |
| Mod Rate / Pch. Mod (names UNCONFIRMED) | Modulation rate; pitch-modulation range in st (bipolar except Granular). | screen Mod Rate `10 %` | low |
| `Unison` | Detuned copies of the partials. | screen `2` (max UNCONFIRMED) | `1` |
| Uni. Amt (name UNCONFIRMED) | Detune between unison voices. | screen `10 %` | `10 %` |
| `Send Gain` | The manual's Input Send: gain into the processing; a limiter stops clipping (LED shows it). | dB, screen `0.00 dB` | `0.00 dB` |
| `Dry Wet` | Dry vs processed. Note: no slash in this API name. | % | see recipes |

## Recipes by role

### texture
Ear candy from a resampled sound (Ableton's own recipe).
- Internal mode, `Hz/Note Mode`: note, Use Current Scale on, clip scale = the track's key
- Quantize: on
- `Unison`: `2`
- Mod mode: `Granular`, Mod Rate `10 %`
- `Decay`: `222 ms`
- Harmonics: `256`
- `Dry Wet`: `100 %`
- Then record automation on SD Shift (Freq knob in scale mode), moved freely

Why: Granular blips quantized to the scale give in-key sparkle from any noise; moving SD Shift plays it.
Move first: Decay (short = percussive, long = tone), then Dry Wet if it should keep the source.

### pad
A pad made from audio, played by chords.
- MIDI mode, Poly, source = a MIDI track holding the chord (no instrument needed on it)
- `Transpose`: `+12` st
- `Decay`: `2.00 s` (by ear; long = sustained)
- Mod mode: `Chorus`
- `Unison`: `2`
- `Dry Wet`: `53 %`

Why: Taro's pad: a recorded audio file through Auto Filter, Spectral Resonator (Transpose 12, Freq 110 Hz, Dry/Wet
0.532), Utility, Delay, with a separate "source midi" track. Move first: Decay, then Dry Wet.

### drums
A drum loop in key with the bass (manual tip).
- Duplicate the drum track; Spectral Resonator on the copy, MIDI mode, source = the bass MIDI track
- Mono, `Decay`: `150 ms`
- Mod mode: `None`
- `Dry Wet`: `100 %` on the copy, its fader well under the main drums

Why: the hits ring at the bass notes, so the groove gets tone without masking the kick. Move first: Decay.

### vocal
Vocoder-like vocal: the voice plays the chords.
- On the vocal track, MIDI mode, Poly, source = the chord MIDI track
- `Decay`: `300 ms`
- `Dry Wet`: `60 %`

Why: the manual's vocoder tip; less dry = more synthetic. Move first: Dry Wet.

### dub-throw
A pitched reverb on a return (manual tip).
- On a return: Internal mode, Freq low (e.g. `55 Hz`, the key's root)
- `Unison`: `4`, Uni. Amt `40 %`
- Mod mode: `Wander`, low Mod Rate and Pch. Mod
- `Decay`: `3.00 s` (the "reverb" length)
- `Dry Wet`: `100 %` (return)

Why: unison plus wander smears the partials into a tuned wash; throw a send on the last word or snare.

## Pro settings seen

- Quantize on, Note mode, Unison 2, Granular; also shown: Decay 222 ms, Harmonics 256, Mod Rate 10 %, Uni. Amt 10 %,
  Input Send 0.00 dB, Stretch 0.0 %, Shift 0.0 st, Dry/Wet 100 %, Mode Internal. Ableton Ear Candy 01:15–01:26
  (ableton-how-to-create-ear-candy-using-resampling-techniques C4)
- Scale Awareness on, scale = the project's key. Ableton Ear Candy 00:51–01:05 (same source, C2)
- SD Shift recorded as automation by moving it "randomly up and down", -6 sd at the moment shown. Ableton Ear Candy
  02:02–02:27 (same source, C7)
- Pad: Transmute "Spectral Resonator", Transpose 12, Frequency 110 Hz, Dry/Wet 0.532 (stored); source MIDI track holds
  F3 and G3 through MIDI Chord. Stones Taro T12, T11 bar 1 (als-ableton-taro-pack C11)
- Manual summary: MIDI mode tuned from any MIDI track; Decay sets how long resonances last; Granular modulates the
  partials' levels at random. Web Music Layer C27 (web-music-layer C27)

## Pitfalls

- The API name is `Dry Wet` (no slash); `Dry/Wet` will miss.
- Most controls are not in the confirmed list; read the device with `live_track` before setting them.
- MIDI mode needs a source track chosen in the device (routing, not a parameter; whether the API exposes it is
  UNCONFIRMED). In Poly, MIDI Gate is always on: no notes, no sound.
- `Transpose` works on incoming MIDI (MIDI mode); the Internal pitch is the Freq control. `Shift` moves the input,
  not the resonator.
- Harmonics and Polyphony cost CPU; harmonics are shared between voices, so 16 voices sound thinner per voice.
- Spectral (FFT) processing usually adds latency, which Live compensates; how much for this device is UNCONFIRMED.
- With scale awareness on and no clip scale set, it follows the chromatic scale.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.36 Spectral Resonator:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#spectral-resonator
- `_sources/live12_params.json` (`Transmute`, bank map only).
- `dj learn find "Spectral Resonator"` (citations above).
