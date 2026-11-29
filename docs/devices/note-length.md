# Note Length
Class: `MidiNoteLength` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#note-length

## What it is for

Note Length sets the length of every incoming note, whatever the clip says, or triggers notes from Note Off (the moment
a note ends) instead of Note On. In house: make every stab the same short length (tight chords from loosely played
MIDI), give hats and crashes a fixed length (the note length is the sound's length on a Simpler with a gate envelope),
or latch a drone. Note-off triggering moves each note to where it ended: a delayed "answer" part from the same clip.

## Controls

Names from the bank map (`_sources/live12_params.json`). Others UNCONFIRMED as noted.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Trigger Source` | Note On (normal) or Note Off: the output note starts where the input note ended. | manual: Note On, Note Off (item spelling UNCONFIRMED) | Note On |
| `Sync On` | Length in beat divisions (`Synced Length`) or milliseconds. | `Off`, `On` (spelling as on Arpeggiator, UNCONFIRMED here) | `On` |
| `Synced Length` | Length when synced. | beat divisions; Live's "16th Notes" preset stores index 5. Full list and whether it is an index-valued non-quantized parameter: UNCONFIRMED. Use shown text and read back. | `1/16` |
| Time length in ms (name UNCONFIRMED; preset files: `TimeLength`) | Length when `Sync On` is Off. | ms; Live presets use 10 ms and 10000 ms ("Ten Milliseconds", "Ten Seconds") | `100 ms` |
| `Gate` | Multiplies the length: 100 % = the set length, 200 % double, 50 % half. | % (range UNCONFIRMED; manual names 50 % and 200 %) | `100 %` |
| `Release Velocity` | Note Off mode only: output velocity as a balance between the input's Note On (0 %) and Note Off velocity. | 0 %..100 % (UNCONFIRMED exact) | `0 %` (Live's files call it `Balance`; most keyboards send no release velocity) |
| `Decay Time` | Note Off mode only: time for the input velocity to fall to zero from Note On; the value at Note Off is the output velocity. | ms; Live's default stores 60000 ms | `60000 ms` (no decay) |
| `Decay Key Scale` | Note Off mode only (manual: Key Scale): positive makes notes below C3 longer and above C3 shorter; negative inverts. | bipolar, range UNCONFIRMED | `0` |
| `Latch` | Note On mode: each note holds until the next Note On. Note Off mode: notes trigger when all keys are released. Turns `Gate` and the length off. | `Off`, `On` | `Off` |

## Recipes by role

### stab
- `Trigger Source`: Note On
- `Sync On`: `Off`
- Time length (name UNCONFIRMED): `66.6 ms`
- `Gate`: `100 %`

Why: these are the stored values of Note Length in Live's own "Chord Key Stabs" rack (after its Chord devices): every
stab is the same short blip, however long the clip note. Raise to 100-150 ms for a fuller stab; the synth's amp
release then sets the tail.

### chord-chop
- `Sync On`: `On`
- `Synced Length`: `1/16`
- `Gate`: `75 %`

Why: every chop just under a 16th, so swung chops never overlap and the gaps stay clean. `Gate` is the fine control.

### drums
Short, uniform hats or a choked crash:
- `Sync On`: `On`
- `Synced Length`: `1/16`
- `Gate`: `50 %`

Why: on a Simpler or Drum Rack pad whose envelope follows the note (gate / sustain), a 32nd-long hat is tight and a
held one is open; one device makes a whole hat line uniform. Josh Baker shortens a crash to a 16th for an effect "that
adds a lot". Raise `Gate` to open the hats up into a break. Leave it off for hats that are played with varied lengths
on purpose (Disclosure, below).

### bass-top
- `Sync On`: `On`
- `Synced Length`: `1/16`
- `Gate`: `60 %`

Why: a staccato bass top: every note just over half a 16th, the punchy off-beat house bass. Move `Gate` between 40 %
and 90 % against the kick.

### pad
- `Latch`: `On`

Why: each note rings until the next one: a drone that changes on each new note, with no gaps from short clip notes.
Turn it off before the clip ends or the last note rings on.

### texture
- `Trigger Source`: Note Off
- `Release Velocity`: `0 %`
- `Decay Time`: `60000 ms`
- `Sync On`: `On`
- `Synced Length`: `1/16`

Why: a duplicate of a chord track, triggered on note off, plays a short blip where each chord ends: a call-and-response
pickup from the same MIDI. Put a different sound (pluck, perc) on this duplicate.

## Pro settings seen

- Josh Baker: the crash's note is shorter (length 0.0.1, a 16th) and "adds a lot to this tune" (written in the clip;
  this device does the same for a whole part). Baker Energy 45:23–45:33 (syntho-josh-baker-energy-full-track-breakdown C103)
- The length of the MIDI note is the length of the hat: held, it is super long; "you can get really rhythmic with it".
  Disclosure Who Knew 13:04–13:12 (disclosure-disclosure-who-knew-with-mick-jenkins-twitch-breakdown C36)
- 909 hats with every note's length chosen by hand, no two the same: the opposite approach, no fixed length.
  Disclosure Never Enough 08:36–09:15 (disclosure-disclosure-never-enough-twitch-breakdown C15)
- Overlapping notes smeared a part; fixed with a fixed note length (Logic Transform, transferable to this device).
  Disclosure Making Beats 1:42:50–1:43:06
  (disclosure-disclosure-making-beats-talk-breakdown-twitch-production-part2 C40)
- Live's "Chord Key Stabs" rack: a Chords MIDI rack, Note Length, Drift, EQ, Reverb. Hiroko Weight T4 bar 1
  (als-hiroko-yamamura-the-weight-of-it C14). Its Note Length (Core Library rack, stored values): Sync off, 66.6 ms,
  Gate 100 %, Trigger Note On.
- Live 12 factory presets (Core Library/Devices/MIDI Effects/Note Length): "16th Notes" = synced, index 5, Gate 100 %;
  "Note Off" = triggered on Note Off, 100 ms; "Ten Milliseconds"; "Ten Seconds".

## Pitfalls

- Note Off mode delays every note by its own length. A clip of 16th notes comes out a 16th late; long notes come out
  very late. Shorten the clip notes to control the delay.
- Note Off mode with a short `Decay Time`: long notes decay to velocity 0 before they are released and come out
  silent. Keep `Decay Time` long (default 60000 ms) unless the fade is the point.
- `Release Velocity` above 0 % on a keyboard or clip without release velocity can give very soft notes.
- `Latch` disables `Gate` and the length (and in Note Off mode also Release Velocity, Decay Time, Key Scale).
- Length only matters if the instrument's envelope follows the note (sustain stage, or Simpler/Drum Rack in gate
  mode). A one-shot sample with a long decay plays out regardless.
- `Synced Length` may be an index-valued parameter like the Arpeggiator's rates (raw 5 = 1/16 in Live's preset). Pass
  `"1/16"`, never `5` or `16`, and read it back.

## Sources

- `_sources/live12_params.json`, class `MidiNoteLength` (banks).
- Live 12 Reference Manual, Live MIDI Effect Reference, Note Length:
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#note-length
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Note Length/*.adv` and
  `Core Library/Racks/Instrument Racks/Plucked/Chord Key Stabs.adg` (stored values read 29.11.2026).
- Checked lessons (`dj learn find "Note Length"`), cited above.
