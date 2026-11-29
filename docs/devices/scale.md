# Scale
Class: `MidiScale` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#scale

## What it is for

Scale remaps every incoming note to a note of a chosen scale (a 12x12 matrix: input note to output note). Out-of-key
notes are pulled into the key. Use it after Random, Arpeggiator transposition or a played-in idea to force everything
into the track's key, or to transpose only one register. In Live 12, Use Current Scale makes it follow the clip's
scale, so it moves with a key change set in the clip.

## Controls

Bank-map names (`_sources/live12_params.json`): `Base`, `Transpose`, `Range`, `Lowest`, `Fold`. Others UNCONFIRMED as
noted.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Base` | Root note of the scale (bottom-left of the matrix). | C..B (spelling UNCONFIRMED here; Arpeggiator's key menu uses `C♯` with the ♯ character) | the track's key |
| Scale Name (name UNCONFIRMED; preset files: `InternalScale`) | The scale. `User` = your own matrix. | Live's presets store Minor = 2, Dorian = 3, Minor Pentatonic = 12: the same order as the Arpeggiator's `Tranpose Mode` list (Chromatic, Major, Minor, Dorian, ...). Where `User` sits: UNCONFIRMED. | `Minor` |
| Use Current Scale (name UNCONFIRMED for Scale; it is `Use Current Scale` on Arpeggiator and Pitch) | Title-bar toggle: take root and scale from the clip; `Base` and Scale Name are deactivated. | `Off`, `On` | `On` |
| `Transpose` | Shifts the notes by semitones. The manual's example: +7 st takes a C major melody to G major; whether it acts before or after the mapping is UNCONFIRMED (the example reads as after). | -36..+36 st | `0 st` |
| `Lowest` | Bottom of the note range that is remapped; notes outside pass unchanged. | note, e.g. `C-2` | `C-2` |
| `Range` | Size of the remapped range above `Lowest`. Lowest C2, Range +36 = C2..B4 only. | st, e.g. `+128 st` (a lesson shows `+128 st`) | `+128 st` |
| `Fold` | User scale only: an output more than 6 semitones from its input folds to the nearer octave (C3 to A3 becomes C3 to A2). | `Off`, `On` | `Off` |

How Live's preset maps out-of-key notes (stored matrix of the "Minor" preset, root C): C# goes to C, E to D#, F# to F,
A to G#, B to A#. Out-of-scale notes are pulled DOWN to the scale note below. Minor Pentatonic: C#, D to C; E to D#;
F# to F; G#, A to G; B to A#.

### Live 12 scale awareness

Live 12 clips carry a scale (root + name, set in the clip or from the control bar's scale). Use Current Scale reads it,
so one Scale device follows the clip that is playing. All pitch-related MIDI effects have this toggle in the title bar
(manual, chapter intro). With it on in Scale, `Base` and Scale Name are greyed out.

## Recipes by role

### lead
- Use Current Scale: `On`
- `Transpose`: `0 st`
- `Lowest`: `C-2`
- `Range`: `+128 st`

Why: put it last in the MIDI chain (after Random, Arpeggiator, Pitch): whatever they generate lands in the key.

### arp
- Use Current Scale: `Off`
- `Base`: the key root, e.g. `A`
- Scale Name: `Minor Pentatonic`
- `Transpose`: `0 st`

Why: five notes only: an arp or a random line through pentatonic can not hit a wrong note, and it sounds less
"classical" than a full minor scale. Try `Dorian` for a brighter deep-house minor.

### bass-top
- Use Current Scale: `On`
- `Lowest`: `C3`
- `Range`: `+24 st`

Why: only the top layer (C3..B4) is forced into key; the bass notes below pass untouched, so deliberate out-of-scale
bass notes (see Kolter below) survive.

### build
- Use Current Scale: `On`
- `Transpose`: `0 st`, automated to `+12 st` for the last 4 bars

Why: the part jumps an octave at the end of a build; an octave keeps every note in key whatever the order of
transpose and mapping. Check other steps (+5, +7) by ear before using them.

## Pro settings seen

- A Scale effect saved as "Minor" in front of Orbhits: Base C, Transpose 0 st, Range +128 st, Lowest C-2. Steawko 90s
  1:03:14 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part2 C2)
- The project in C# major but the scale set to major pentatonic, "it tends to work better for this specific style"
  (control-bar / clip scale). Ableton Ear Candy 01:05–01:10
  (ableton-how-to-create-ear-candy-using-resampling-techniques C3)
- Riffer's scale set to minor (a Live 12 MIDI generator, related). Disclosure Miami 5 27:18–27:21
  (musical-streams-disclosure-miami-session-005-twitch-stream-part1 C21)
- Set the scale (C# minor) before writing the bass notes. DOJO Blank 14:30–14:32
  (dojo-music-blank-project-to-full-track-idea-in-20-minutes C29)
- The clip scale set to the track's key (A♭ minor). Rau Chords 00:52–00:59
  (dojo-music-how-ben-rau-writes-his-chords-melodies C4)
- Counterpoint: a guest of Kolter would not use a scale tool on basses: out-of-scale notes (a major chord's note in a
  minor key) against a held chord give "such a new feeling". Kolter Dive 1 1:36:23–1:37:01
  (lessons-in-live-kolter-track-breakdown-ableton-and-interview-dive-in-live-part2 C24)

## Pitfalls

- Notes are pulled down, not to the nearest: a chromatic run gets doubled notes (C, C, D, D#, D#, ...). For a line, it
  can sound stuck; write it in key or use a pentatonic and accept the repeats.
- Scale Name and `Base` do nothing while Use Current Scale is on.
- Use Current Scale follows the clip's scale. A clip with no scale set (or the wrong one) gives the wrong mapping.
  Check the clip's scale first.
- A User matrix with a note removed silences that note completely.
- `Fold` works only with the User scale.
- `Range` / `Lowest` limit the remap: notes outside pass through unchanged and can still be out of key.
- `Transpose` by anything but octaves can move a part out of the key the matrix describes (the manual uses +7 st
  to move C major to G major). Read the output, or use Pitch with Use Current Scale for in-key steps.

## Sources

- `_sources/live12_params.json`, class `MidiScale` (banks).
- Live 12 Reference Manual, Live MIDI Effect Reference, Scale (and the chapter intro on Use Current Scale):
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#scale
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Scale/*.adv` (stored matrices read 29.11.2026).
- Checked lessons (`dj learn find Scale`, `dj learn find "Scale MIDI effect"`), cited above.
