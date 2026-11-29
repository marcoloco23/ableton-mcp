# Random
Class: `MidiRandom` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#random

## What it is for

Random changes the PITCH of some incoming notes at random (not their velocity). Use it for occasional octave jumps in
an arp or bass top, random in-key blips for texture, or, in `Alt` mode, a round-robin that alternates between two drum
pads or samples. With Use Current Scale on, the random notes stay in the clip's scale.

## Controls

Names from the bank map (`_sources/live12_params.json`). Menu item names are from the manual; exact spelling and index
order UNCONFIRMED except where noted.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Chance` | How likely an incoming note's pitch is changed. Think of it as dry/wet for randomness. In `Alt` mode: 100 % always steps to the next note of the cycle, 0 % always plays the incoming note. | 0 %..100 % | `20 %` |
| `Choices` | Number of possible random pitches. | 1..24 | `1` |
| `Interval` | Distance between those pitches (semitones, or scale degrees with Use Current Scale). `Choices` x `Interval` = the total spread. Choices 1, Interval 12 = "octave or not". | range UNCONFIRMED (presets use 1..12; Live's files call it `Scale`) | `12` |
| `Mode` | `Random`: any order. `Alt`: steps through the pitches in a fixed round-robin. | manual names Random, Alt (Live's files store it as `Alternate` on/off) | `Random` |
| `Sign` | Direction of the random pitches: `Add` (above), `Sub` (below), `Bi` (both). | manual order Add, Sub, Bi; index 1 = Sub is consistent with Live's "Low Oct" preset | `Add` |
| Use Current Scale (name UNCONFIRMED for Random; it is `Use Current Scale` on Arpeggiator and Pitch) | Title-bar toggle: random pitches stay in the clip's scale; `Interval` then counts scale degrees. | `Off`, `On` | `On` for melodic parts |

LEDs show `+` (pitch above), `0` (unchanged), `-` (below).

## Recipes by role

### arp
After an Arpeggiator:
- `Chance`: `15 %`
- `Choices`: `1`
- `Interval`: `12`
- `Mode`: `Random`
- `Sign`: `Add`

Why: about one step in seven jumps an octave up: the arp stops sounding looped without leaving the chord. Raise
`Chance` to 30 % for more lift.

### bass-top
- `Chance`: `12 %`
- `Choices`: `1`
- `Interval`: `12`
- `Mode`: `Random`
- `Sign`: `Sub`

Why: an occasional note drops an octave, a played-bass feel. Live's "Low Oct" preset is the same at Chance 65 %; that
is too much for a house bassline. Keep it off the sub layer (octave jumps down there move the low end).

### lead
- `Chance`: `25 %`
- `Choices`: `3`
- `Interval`: `2`
- `Mode`: `Random`
- `Sign`: `Bi`
- Use Current Scale: `On`

Why: neighbouring scale notes around a repeated riff note, so a one-note hook gets small melodic turns. Print the
take you like (record the output) once it says something.

### drums
Round-robin between two neighbouring pads of a Drum Rack (left / right hand):
- `Chance`: `100 %`
- `Choices`: `2`
- `Interval`: `1`
- `Mode`: `Alt`
- `Sign`: `Add`

Why: in Alt mode each repeated note alternates, so the same 16th shaker note plays pad A, pad B, A, B: two samples
instead of one machine-gun sample. The manual's example: Choices 2, Interval 2 alternates C3 and D3. Put the second
sample on the pad one semitone above.

### texture
- `Chance`: `60 %`
- `Choices`: `7`
- `Interval`: `1`
- `Mode`: `Random`
- `Sign`: `Bi`
- Use Current Scale: `On`

Why: a held or repeated note becomes random in-key blips over about an octave: ear candy for a break. Follow with a
delay.

## Pro settings seen

- Josh Baker's 16th hat ("just a 99 closed heart" as captioned, a track named 909CLOSED on screen) with "Random, another MIDI effect, which gives random velocities";
  no Random device on screen. In Live that job is the Velocity device's `Random`, not this device: transferable
  only as "randomise the hat's velocity". Baker Wonky Banger 40:20–40:43 (syntho-josh-baker-makes-a-wonky-house-banger C67)
- A random-pan hat (Simpler's Ran>Pan 41 %), another kind of randomness on the same groove. Steawko 90s 10:25
  (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C3)
- The manual's fact as filed: Chance sets how likely an incoming note's pitch changes. Web Music Layer C21
  (web-music-layer C21)
- Live 12 factory presets (Core Library/Devices/MIDI Effects/Random, stored values): "Low Oct" = Chance 65 %,
  Choices 1, Interval 12, Sign index 1 (Sub); "Fifth" = Chance 80 %, Choices 2, Interval 5, Sign index 1;
  "Blue" = Chance 10 %, Choices 1, Interval 1, Sign index 0 (Add); "Chaos" = Chance 93 %, Choices 12, Interval 1,
  Sign index 2 (Bi).

## Pitfalls

- Random changes pitch. In front of a Drum Rack, a changed pitch plays a DIFFERENT PAD (kick note becomes a clap).
  That is the round-robin trick, and also how a kick pattern turns into chaos by mistake.
- In front of a Simpler in Classic mode it transposes the sample (pitched up/down hits). In One-Shot or Slice mode a
  different pitch is a different slice.
- `Choices` x `Interval` sets the spread: Choices 12, Interval 12 is twelve octaves; most notes will be out of range.
- Without Use Current Scale, random semitones leave the key. Turn it on for anything melodic.
- It re-rolls every loop: nothing repeats. To keep a good result, record the MIDI output to a new track.
- In `Alt` mode `Chance` behaves differently (100 % = always advance the cycle), so a low Chance in Alt mostly plays
  the incoming note.

## Sources

- `_sources/live12_params.json`, class `MidiRandom` (banks).
- Live 12 Reference Manual, Live MIDI Effect Reference, Random:
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#random
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Random/*.adv` (stored values read 29.11.2026).
- Checked lessons (`dj learn find Random`), cited above.
