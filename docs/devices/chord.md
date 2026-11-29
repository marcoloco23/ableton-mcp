# Chord
Class: `MidiChord` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#chord

## What it is for

Chord adds up to six notes to every incoming note, each at a fixed interval. One played note becomes a chord. In house
this is the classic one-finger chord: a minor 7 or minor 9 stab played as a bass-like line, so the whole chord moves in
parallel (the Detroit / deep house sound). It also stacks octaves and fifths for leads and bass tops.

## Controls

Names in the bank map: `Shift1`..`Shift6` and `Velocity1`..`Velocity6` (no space, as Live spells them). Other names
below are the names in Live's own preset files; their API names are UNCONFIRMED until read with `live_track`.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Shift1`..`Shift6` | Interval of each added note from the incoming note. `0` = off (no note added). Order does not matter. The same interval on two Shifts: the second is deactivated. | -36..+36 st, shown like `+3 st` | see voicings |
| `Velocity1`..`Velocity6` | Velocity of each added note relative to the incoming note (shown when the Velocity toggle is on). | 1 %..200 %; 100 % = same as the incoming note | `100 %` |
| Chance 1..6 (name UNCONFIRMED; preset files: `Chance1`..`Chance6`) | Probability each added note plays (shown when the Chance toggle is on). | 0 %..100 % | `100 %` |
| Velocity / Chance toggle (name UNCONFIRMED) | Which of the two the sliders under the Shifts show. | Velocity, Chance | Velocity |
| Strum (name UNCONFIRMED; preset files: `Strum`) | Delay between the chord's notes. Positive: original note first, then Shift1..6; negative: reversed. | up to 400 ms (manual) | `0 ms` |
| Tension (name UNCONFIRMED; preset files: `StrumTension`) | Strum speed curve: positive starts slow and speeds up; negative the opposite. | bipolar, range UNCONFIRMED | `0` |
| Crescendo (name UNCONFIRMED; preset files: `StrumCrescendo`) | Velocity ramp over the strummed notes: positive up, negative down. | bipolar, range UNCONFIRMED | `0` |
| Use Current Scale (name UNCONFIRMED for Chord; it is `Use Current Scale` on Arpeggiator and Pitch) | Title-bar toggle: Shifts count scale degrees of the clip's scale instead of semitones. Live stores separate scale-degree shifts (`ShiftScaleDegrees1`..`6` in preset files). | `Off`, `On` | `Off` |
| Learn (title bar, name UNCONFIRMED) | Hold a chord on a controller: the first key is the root, the others fill the Shifts in order. | toggle | `Off` |

The bank map's "Main" bank holds `Shift1`..`Shift5`, `Velocity5`, `Shift6`, `Velocity6`; the "Shift %" bank holds
`Velocity1`..`Velocity6`.

### House voicings (incoming note = root)

Semitone values; set the unused Shifts to `0 st`. The ones marked "Live preset" are stored values read from Live 12's
own Core Library presets.

| Chord | Shift1 | Shift2 | Shift3 | Shift4 | Shift5 | Notes from C |
|---|---|---|---|---|---|---|
| Minor triad (Live preset "Minor Triad") | `+3 st` | `+7 st` | | | | C Eb G |
| Minor 7 (Live preset "Minor 7 Chord"; also Kolter, below) | `+3 st` | `+7 st` | `+10 st` | | | C Eb G Bb |
| Minor 9 (close) | `+3 st` | `+7 st` | `+10 st` | `+14 st` | | C Eb G Bb D |
| Minor 9, no 5th (lighter stab) | `+3 st` | `+10 st` | `+14 st` | | | C Eb Bb D |
| Minor 11 (full) | `+3 st` | `+7 st` | `+10 st` | `+14 st` | `+17 st` | C Eb G Bb D F |
| Minor 11 stab, open (the deep-house "11th") | `+7 st` | `+10 st` | `+15 st` | `+17 st` | | C G Bb Eb' F' |
| Stacked fourths (Live preset "Stacked Fourths": dub / Detroit chord) | `-5 st` | `+5 st` | `+10 st` | `+15 st` | | G, C F Bb Eb |
| Minor + sub octave (Live preset "House for to go") | `+3 st` | `+7 st` | `-12 st` | | | C, C Eb G |
| Major 7 (Live preset "Major 7 Chord") | `+4 st` | `+7 st` | `+11 st` | | | C E G B |
| Major 9 | `+4 st` | `+7 st` | `+11 st` | `+14 st` | | C E G B D |
| Octave stack | `+12 st` | `-12 st` | | | | C, C, C' |
| Octave + fifth (Live preset "Stacked Fifths" goes further: -7, +7, +14, +21) | `+7 st` | `+12 st` | | | | C G C' |

Minor 9 and minor 11 are general harmony, not presets. The Rau chords in the lessons below are minor 9 in this close
voicing (G#2 B2 D#3 F#3 A#3 = root +3 +7 +10 +14).

## Recipes by role

### stab
- `Shift1`: `+3 st`
- `Shift2`: `+7 st`
- `Shift3`: `+10 st`
- `Shift4`: `+14 st`
- `Shift5`: `0 st`
- `Shift6`: `0 st`
- `Velocity1`: `85 %`
- `Velocity2`: `80 %`
- `Velocity3`: `90 %`
- `Velocity4`: `100 %`

Why: one note per stab gives a parallel minor 9, the classic deep-house stab; the inner notes slightly softer so the
root and the 9th speak. Follow with Note Length (short) or a short amp envelope. Try `Shift4` `0 st` for a plain
minor 7 if it gets muddy below C3.

### chord-chop
- `Shift1`: `+7 st`
- `Shift2`: `+10 st`
- `Shift3`: `+15 st`
- `Shift4`: `+17 st`
- `Shift5`: `0 st`
- `Shift6`: `0 st`

Why: the open 11th has no third in the low register, so it stays clear when chopped in fast 16ths and moved around in
parallel. Write the rhythm as short root notes in the clip.

### pad
- `Shift1`: `+7 st`
- `Shift2`: `+12 st`
- `Shift3`: `+15 st`
- `Shift4`: `+22 st`
- Strum (name UNCONFIRMED): `30 ms`

Why: a wide minor 7 voicing over two octaves with a slight strum, so a held note opens like a played pad. Move Strum
first; 0 ms for a static pad.

### lead
- `Shift1`: `+12 st`
- `Shift2`: `+7 st`
- `Velocity1`: `70 %`
- `Velocity2`: `60 %`

Why: an octave and a fifth under the played line, softer, thickens a mono lead without a second synth.

### bass-top
- `Shift1`: `+12 st`
- `Velocity1`: `80 %`
- `Shift2`: `0 st`

Why: doubles a bassline an octave up for definition on small speakers; send this track's instrument through a high
pass so the octave does not double the sub.

### arp
- `Shift1`: `+3 st`
- `Shift2`: `+7 st`
- `Shift3`: `+10 st`

Why: Chord before Arpeggiator: one note in, a minor 7 arpeggiated out. The arp then follows a one-note bass-like clip.

## Pro settings seen

- Kolter-style: one played note gives a minor 7. Chord "Minor 7th": Shift 1 +3 st, Shift 2 +7 st, Shift 3 +10 st.
  Kolter Dive 2 19:12–19:23 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part1 C15)
- Stock-only track: the "Fifth Chord" preset (Shift 2 = +7 st) as a quick way to chords; the browser also lists "Add
  Fifth" and "Stacked Fifths". DOJO Stock 06:10–06:40 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C11)
- Ben Rau's "deep, melancholic" two-chord loop is two minor 9 chords (A♭m9, E♭m9), about three 16ths long, high
  velocities (written as notes, not with Chord; same voicing as the Minor 9 row). Rau Chords 01:24–01:32
  (dojo-music-how-ben-rau-writes-his-chords-melodies C7)
- MIDI Chord with `Shift2` = -5 on held F3 and G3 (adds C3 and D3), feeding a pad. Stones Taro T12, T11 bar 1
  (als-ableton-taro-pack C11)
- Live's "Chord Key Stabs" rack (a Chord rack, Note Length, Drift, EQ, Reverb) driven by SQ Sequencer, plus an Echo.
  Hiroko Weight T4 bar 1 (als-hiroko-yamamura-the-weight-of-it C14). Its stored state in Live 12's Core Library
  (Racks/Instrument Racks/Plucked/Chord Key Stabs.adg): a "Chord" macro picks one of six Chord devices; voicings
  +3 +7 +10 -2 -12, +3 +7 +14 -2 -9, +8 +12 +15 +5 -7 +7 (the one on), +19 +15 +10 +7 -5, -9 -12 +3 +7 -2; then
  Note Length free at 66.6 ms.
- Short swung stabs (Pigments, Logic): 1/16 swing quantise, one chord struck twice per bar. Disclosure Zombie Rum
  42:18 (musical-streams-disclosure-making-uk-garage-new-id-zombie-rum-twitch-stream C26)

## Pitfalls

- `Shift` = `0 st` means no note, not "the root again". The root always plays.
- Two Shifts on the same interval: the second is deactivated, silently.
- Parallel chords leave the key: a minor 7 on every note of a minor scale gives chords outside the key on some degrees.
  That is the sound of house stabs; if it clashes, turn on Use Current Scale (diatonic chords) or change the bass notes.
- With Use Current Scale on, the Shift values count scale degrees and live in separate parameters (`ShiftScaleDegrees`
  in Live's files). Setting `Shift1` in semitones may then do nothing audible. Read the device after switching.
- Low roots: a minor 9 below about C2 is mud. Play the root line around C3 and leave the low end to the bass.
- `Velocity1..6` are relative (%), not absolute velocities. 200 % on a note already at 100 clips at 127.
- Strum delays notes, so the chord's top lands late; on a tight stab keep Strum `0 ms`.
- Polyphony: every incoming note now plays up to 7 voices. Check the synth's voice count (stolen voices click).

## Sources

- `_sources/live12_params.json`, class `MidiChord` (banks).
- Live 12 Reference Manual, Live MIDI Effect Reference, Chord:
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#chord
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Chord/*.adv` and
  `Core Library/Racks/Instrument Racks/Plucked/Chord Key Stabs.adg` (stored values read 29.11.2026).
- Checked lessons (`dj learn find Chord`), cited above.
