# Arpeggiator
Class: `MidiArpeggiator` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#arpeggiator

## What it is for

Arpeggiator turns held notes (a chord or one note) into a rhythmic pattern. It sits in front of an instrument on a MIDI
track. In house it does four jobs: a 16th arp that glues the harmony, a rhythmic chord stab from a held chord (Chord
Trigger style), an octave-bouncing bass or top line from one note, and a riser that speeds up into a drop. It only plays
while notes are held, unless `Hold On` is on.

## Controls

All names below are from `_sources/live12_params.json` (`banks` and `read`), so they are the names Live's API uses.
Note Live's spelling: `Tranpose Mode` and `Tranpose Key` have no "s".

### Pattern

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Style` | Order the held notes are played in (see Styles below). | Menu, quantized, raw 0..17: `Up`, `Down`, `UpDown`, `DownUp`, `Up & Down`, `Down & Up`, `Converge`, `Diverge`, `Con & Diverge`, `Pinky Up`, `Pinky UpDown`, `Thumb Up`, `Thumb UpDown`, `Play Order`, `Chord Trigger`, `Random`, `Random Other`, `Random Once` (confirmed, index order) | `Up` |
| `Offset` | Pattern Offset: rotates the pattern so it starts on a later note. 1 = the second note plays first, the first plays last. | raw -8..8, not quantized, shown `0` | `0` |
| `Hold On` | Keeps the pattern playing after the keys are released, until a new key is pressed. Notes added while held join the pattern; a note played again leaves it. | `Off`, `On` | `Off` (clips hold their own notes) |
| `Use Current Scale` | Title-bar toggle. Transposition follows the clip's scale; `Tranpose Mode` and `Tranpose Key` are then deactivated. | `Off`, `On` | `Off` |

### Rhythm

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Sync On` | On: `Synced Rate` (beat divisions). Off: `Free Rate` (milliseconds). | `Off`, `On` | `On` |
| `Synced Rate` | Step length when synced. | raw 0..13, NOT quantized; raw 0 shows `1/128`. See the rate table. | `1/16` |
| `Free Rate` | Step length in ms when `Sync On` is Off. | raw 0..1 (not ms), shown e.g. `20.0 ms`. Full range UNCONFIRMED; factory presets use 20 ms and 200 ms, a checked lesson shows 446 ms. | `125 ms` (one 16th at 120 BPM) |
| `Gate` | Note length as a % of the step. Above 100 % notes overlap (legato). | raw 1..200, shown `50 %` | `50 %` |
| `Groove` | Swing on the pattern. Its depth follows the Global Groove Amount (Groove Pool / control bar). | Menu, quantized: `Straight`, `Swing 8`, `Swing 16`, `Swing 32` (confirmed) | `Swing 16` |
| `Retrigger Mode` | When the pattern restarts from its first note. | Menu, quantized: `Off`, `Note` (on each new note), `Beat` (every `Ret. Interval`) (confirmed) | `Beat` |
| `Ret. Interval` | Restart interval for `Retrigger Mode` = `Beat`. | raw 0..14, NOT quantized; raw 6 shows `3/4`; `1`, `9/8`, `2` also seen. See the interval table. | `1` |
| `Repeats` | How many times the pattern plays before it stops (until retriggered). | raw 0..16, not quantized; raw 0 shows `∞` | `∞` |

### Transposition

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Transp. Steps` | How many times the pattern is repeated transposed. 0 = no transposition. Distance +12 st with Steps 2: C3 pattern, then C4, then C5. | raw 0..8, not quantized | `0` |
| `Transp. Dist.` | Size of each transposition step: semitones, or scale degrees when a scale is used. Negative goes down. | raw -24..24, shown `+12 st` | `+12 st` |
| `Tranpose Mode` | Scale for the transposition (the manual calls it Scale). `Chromatic` = plain semitones. | Menu, quantized, raw 0..35: `Chromatic`, `Major`, `Minor`, `Dorian`, `Mixolydian`, `Lydian`, `Phrygian`, `Locrian`, `Whole Tone`, `Half-whole Dim.`, `Whole-half Dim.`, `Minor Blues`, `Minor Pentatonic`, `Major Pentatonic`, `Harmonic Minor`, `Harmonic Major`, `Dorian #4`, `Phrygian Dominant`, `Melodic Minor`, `Lydian Augmented`, `Lydian Dominant`, `Super Locrian`, `8-Tone Spanish`, `Bhairav`, `Hungarian Minor`, `Hirajoshi`, `In-Sen`, `Iwato`, `Kumoi`, `Pelog Selisir`, `Pelog Tembung`, `Messiaen 3`, `Messiaen 4`, `Messiaen 5`, `Messiaen 6`, `Messiaen 7` (confirmed) | `Chromatic` |
| `Tranpose Key` | Root of that scale (the manual calls it Root). | Menu, quantized: `C`, `C♯`, `D`, `D♯`, `E`, `F`, `F♯`, `G`, `G♯`, `A`, `A♯`, `B` (confirmed; Live uses the ♯ character) | the track's key |

### Velocity

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Velocity On` | Turns on the velocity slope below. | `Off`, `On` | `Off` |
| `Velocity Decay` | Time to glide from the played velocity to `Velocity Target`. | raw 0..1 (not seconds), shown `1.00 s`. Range UNCONFIRMED; factory presets use 51 ms to 1.92 s. | `1.00 s` |
| `Velocity Target` | Velocity the slope ends at. Long Decay + Target 0 = a fade-out. | raw 0..127 | `64` |
| `Vel. Retrigger` | Restarts the velocity slope each time the pattern retriggers. With `Retrigger Mode` = `Beat` this gives a repeating accent shape. | `Off`, `On` | `Off` |

### Styles, musically

The order of the notes of a held chord, for example C3 E3 G3 (lowest to highest). Up, Down, Converge, Diverge, Play
Order, Chord Trigger and the three Random styles are described in the manual. The exact sequences of the end-note
handling (UpDown versus Up & Down) and of Pinky and Thumb are general arpeggiator conventions, UNCONFIRMED for Live:
check the pattern in the device's display.

| Style | Plays | Use |
|---|---|---|
| `Up` | low to high, repeat | The default 16th arp. Bright, rising, simple. |
| `Down` | high to low, repeat | Same notes, falling: darker, tension. |
| `UpDown` | up then down, probably without repeating the top and bottom note (UNCONFIRMED) | Smooth wave; good on pads and plucks. |
| `DownUp` | down then up | As UpDown from the top. |
| `Up & Down` | up then down, probably repeating the end notes (UNCONFIRMED) | Longer cycle, the turnaround notes land twice. |
| `Down & Up` | down then up, ends repeated (UNCONFIRMED) | Live's preset "Housier Than Thou" uses it. |
| `Converge` | outside in: lowest, highest, 2nd lowest, 2nd highest... | Wide leaps; a "bouncing" figure from a wide chord. |
| `Diverge` | inside out | Starts in the middle register, opens up. |
| `Con & Diverge` | converge then diverge | Long, symmetrical cycle. |
| `Pinky Up` | the top note alternates with the others going up (UNCONFIRMED) | A top-note pedal: keeps a melody note ringing on every other step. |
| `Pinky UpDown` | as Pinky Up, others going up and down (UNCONFIRMED) | Live's preset "Bach 16th" uses it. |
| `Thumb Up` | the bottom note alternates with the others going up (UNCONFIRMED) | A low pedal: disco / Italo bass-and-chord feel from one hand. |
| `Thumb UpDown` | as Thumb Up, others up and down (UNCONFIRMED) | |
| `Play Order` | in the order the notes were played | Write the melody order into the chord; only audible with 2+ notes. |
| `Chord Trigger` | the whole chord as a block, repeated at the rate | Rhythmic chord stabs and chops from one held chord. |
| `Random` | a new random note every step | Busy, never repeats a pattern. |
| `Random Other` | random, but no note repeats until all were used | Random that still covers the whole chord. |
| `Random Once` | one random pattern, repeated until the input changes | A "found" riff that loops: generative but stable. Change the chord to get a new one. |

### Synced Rate: raw index to shown value

Live calls `Synced Rate` not quantized, so the raw value is an index. Raw 0 = `1/128` is confirmed (read from Live). The
rest of the order is a best reading, UNCONFIRMED as a whole, but backed by Live 12's own factory presets: "Bach 16th"
and "C Major Walk 16th Grooved" store index 6, "Descending Chords 12th" index 7, "Classic UpDown 8th" index 8. The
strings `1/128`, `1/96`, `1/48`, `1/24`, `1/12`, `1/6`, `1/3` sit together in the Live 12 binary next to the
Arpeggiator's parameter names. A checked lesson shows raw 6 on a 16th cowbell pattern. The manual does not list the
rates. Set it by shown text (`"1/16"`), never by number, and read it back.

| raw | shown | musically |
|---|---|---|
| 0 | `1/128` (confirmed) | 128th, a buzz / roll |
| 1 | `1/96` | 64th triplet |
| 2 | `1/64` | 64th |
| 3 | `1/48` | 32nd triplet |
| 4 | `1/32` | 32nd: rolls, risers |
| 5 | `1/24` | 16th triplet |
| 6 | `1/16` (strongly supported) | 16th: the house default |
| 7 | `1/12` (strongly supported) | 8th triplet: shuffle / rolling 12/8 feel |
| 8 | `1/8` (strongly supported; `1/8` was also seen shown) | 8th |
| 9 | `1/6` | quarter triplet |
| 10 | `1/4` | quarter |
| 11 | `1/3` | half-note triplet |
| 12 | `1/2` | half note |
| 13 | `1` (shown text `1` or `1/1`: UNCONFIRMED) | one bar |

### Ret. Interval: raw index to shown value

Also not quantized: the raw value is an index. Confirmed: raw 6 shows `3/4`; `1`, `9/8` and `2` exist. The fractions
`3/16`, `3/8`, `3/4`, `7/8`, `9/8`, `5/4` are stored together in the Live 12 binary. Live's factory presets store 8 as
the default, and `1` was read as a shown value. An ascending list that fits all of this (UNCONFIRMED except raw 6;
unit probably bars, UNCONFIRMED):

| raw | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11..14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| shown | `1/16`? | `1/8`? | `3/16`? | `1/4`? | `3/8`? | `1/2`? | `3/4` | `7/8`? | `1`? | `9/8`? | `5/4`? | unknown, `2` is among them |

Use shown text and read back. Odd intervals (`3/4`, `7/8`, `9/8`, `5/4`) restart the pattern across the bar line: a
built-in polyrhythm.

## Recipes by role

Values are a start. Move `Synced Rate` and `Gate` first by ear, then `Style`.

### arp
- `Style`: `Up`
- `Sync On`: `On`
- `Synced Rate`: `1/16`
- `Gate`: `50 %`
- `Groove`: `Swing 16`
- `Retrigger Mode`: `Beat`
- `Ret. Interval`: `1`
- `Transp. Steps`: `1`
- `Transp. Dist.`: `+12 st`
- `Repeats`: `∞`

Why: a held 3-4 note chord becomes a two-octave 16th line that restarts every bar, so it stays locked to the groove
when the chord changes. Try `UpDown` or `Random Once` next; drop `Transp. Steps` to `0` if it gets too busy.

### stab
- `Style`: `Chord Trigger`
- `Synced Rate`: `1/8`
- `Gate`: `30 %`
- `Groove`: `Swing 16`
- `Retrigger Mode`: `Note`
- `Repeats`: `∞`
- `Transp. Steps`: `0`

Why: one long held chord in the clip becomes short 8th-note chord hits; the clip then only holds harmony and length.
Shorten `Gate` for a drier stab. `Offset` does nothing here: a block chord is one step.

### chord-chop
- `Style`: `Chord Trigger`
- `Synced Rate`: `1/16`
- `Gate`: `40 %`
- `Groove`: `Swing 16`
- `Repeats`: `3`
- `Retrigger Mode`: `Beat`
- `Ret. Interval`: `3/4`

Why: three 16th chord hits, a gap, then a restart every 3/4 bar, so the chop lands somewhere new each bar (a 3-against-4
garage / Mochakk-style push). Try `Repeats` `2` and `Ret. Interval` `1` for a steadier chop. Live's factory "Bouncy
Chords" preset is a variant: Chord Trigger, 16ths, Swing 16, Gate 84 %, Retrigger Beat, Steps 2, Dist +12 st.

### lead
- `Style`: `Up`
- `Synced Rate`: `1/16`
- `Gate`: `110 %`
- `Groove`: `Straight`
- `Retrigger Mode`: `Note`
- `Offset`: `0`
- `Transp. Steps`: `0`

Why: Gate over 100 % makes the steps overlap, so a mono synth with glide slides between them: a liquid, legato
riff from two or three held notes. Move `Offset` (`1`, `2`) to change which note lands on the downbeat.

### bass-top
- `Style`: `Up`
- `Synced Rate`: `1/16`
- `Gate`: `40 %`
- `Groove`: `Swing 16`
- `Transp. Steps`: `1`
- `Transp. Dist.`: `+12 st`
- `Retrigger Mode`: `Beat`
- `Ret. Interval`: `1`

Why: one held bass note becomes root / octave / root / octave: the disco-house octave bounce. Put it on a layer above
the sub, not on the sub itself. Try `1/8` for a slower bounce.

### build
- `Style`: `Up`
- `Sync On`: `On`
- `Synced Rate`: `1/8`, automated to `1/16`, then `1/32` for the last 2 bars
- `Gate`: `50 %`
- `Velocity On`: `On`
- `Velocity Decay`: `1.00 s`
- `Velocity Target`: `127`
- `Transp. Steps`: `2`
- `Transp. Dist.`: `+12 st`

Why: the "gets quicker and quicker" riser. Automate `Synced Rate` in steps on bar lines (it is an index, so its
automation jumps between divisions). For a smooth speed-up use `Sync On` `Off` and automate `Free Rate` down in ms, as
in the Snowden session below.

### drums
- `Style`: `Up`
- `Synced Rate`: `1/16`
- `Gate`: `20 %`
- `Retrigger Mode`: `Beat`
- `Ret. Interval`: `1`

Why: a held percussion note (cowbell, rim) becomes a tight 16th roll; write short notes or gaps in the clip to cut it.
This is the Eluize cowbell setting below. Add a second, quieter note a fifth below in the clip and use `Random Other`
for a two-tone percussion line.

## Pro settings seen

- Snowden-style riser, in front of Serum: `Style` Up, `Groove` Straight, Free (`Sync On` Off), `Free Rate` 446 ms,
  automated (last digit UNCONFIRMED), `Gate` 60 %, `Retrigger Mode` Off, `Repeats` ∞, `Transp. Dist.` +12 st,
  `Transp. Steps` 0, Key C, `Velocity On` Off, Decay 1.00 s, Target 64. He describes the arp sound that "gets quicker
  and quicker". Snowden Water 15:00–15:08 (super-serious-coaching-track-breakdown-danny-snowden-water-moxy-muzik C37)
- Percussion arp: a cowbell clip of mostly F2 through Arpeggiator with `Synced Rate` raw 6 and `Gate` 20, into
  Simpler, then Channel EQ, Saturator, EQ low cut 59.9 Hz, at -17.0 dB, entering at bar 89. Eluize EMDR T26 bar 89
  (als-eluize-emdr-fin-mix C2)
- Arp in front of a pad (Logic's arp, transferable): rate 1/16, up, then a long release and reverb, so the pad keeps
  "slight movement" instead of being "a stagnant pad". In Live: `Style` Up, `Synced Rate` 1/16, `Gate` 100 % or more.
  Lorenzo Appetite 09:41–10:31 (beatport-chris-lorenzo-breaks-down-his-top-track-of-the-year-appetite C38)
- Logic's arp, transferable: rate 1/16 triplet, note order up/down, "maybe just up". In Live: `Synced Rate` `1/24`,
  `Style` `UpDown` or `Up`. Disclosure Remix Song 1:38:44
  (musical-streams-disclosure-making-a-song-for-you-to-remix-twitch-stream-part2 C29)
- Logic's arp, transferable: 1/16, note order up and down, on a chime preset. Disclosure 129bpm 04:42–05:07
  (disclosure-disclosure-making-129bpm-shizzz-twitch-production-tutorial-part1 C5)
- The manual's facts as filed: Gate in % of Rate; the style names; Distance / Steps / Repeats; Groove, Pattern Offset,
  velocity Decay to Target. Web Music Layer C16–C19 (web-music-layer C16, C17, C18, C19)
- Live 12 factory presets (Core Library/Devices/MIDI Effects/Arpeggiator, read from the app bundle 29.11.2026, raw
  stored values): "Housier Than Thou" = Down & Up, 16ths, Gate 92 %, Steps 3, Distance +7 st (rising fifths);
  "Ubiquitous" = Diverge, 16ths, Gate 50 %, Retrigger Beat, Steps 2, Distance +12 st; "Bach 16th" = Pinky UpDown,
  16ths, Offset -1, Steps 1, Distance 0; "Classic UpDown 8th" = UpDown, 8ths, Gate 50 %.

## Pitfalls

- `Synced Rate` and `Ret. Interval` are menus whose raw value is an index, but Live calls them not quantized. A bare
  number sets the index (6 is `1/16`, not a 6th of anything). Always pass the shown text and read it back.
- `Free Rate` and `Velocity Decay` are raw 0..1. A bare `200` will not mean 200 ms. Pass `"200 ms"` / `"1.00 s"`.
- `Free Rate` does nothing while `Sync On` is On; `Synced Rate` does nothing while it is Off.
- `Ret. Interval` does nothing unless `Retrigger Mode` is `Beat`.
- `Velocity Decay`, `Velocity Target` and `Vel. Retrigger` do nothing until `Velocity On` is On (the lesson above shows
  them greyed).
- `Transp. Dist.` does nothing while `Transp. Steps` is `0`.
- `Tranpose Mode` / `Tranpose Key`: Live's API spelling, no "s". The key items use `♯` (U+266F), not `#`.
- With `Use Current Scale` On, `Tranpose Mode` and `Tranpose Key` are deactivated and `Transp. Dist.` counts scale
  degrees of the clip's scale.
- `Groove` swing scales with the Global Groove Amount. At 0 % global amount, `Swing 16` does nothing.
- `Repeats` other than `∞` stops the pattern after that many cycles; with `Retrigger Mode` `Off` it never comes back
  while the notes are held.
- `Gate` above 100 % on a polyphonic synth stacks voices instead of gliding; use a mono patch with glide for legato.
- `Chord Trigger` with a 1-note input is just a repeated note.
- A Hold left on keeps notes ringing after the clip stops; turn `Hold On` off for clip-driven parts.

## Sources

- `_sources/live12_params.json`, class `MidiArpeggiator` (banks + read from Marc's set, Nov 2026).
- Live 12 Reference Manual, Live MIDI Effect Reference, Arpeggiator:
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#arpeggiator
- Live 12 Suite factory presets: `Ableton Live 12 Suite.app/Contents/App-Resources/Core Library/Devices/MIDI Effects/Arpeggiator/*.adv`
  (stored values read 29.11.2026), and strings in the Live 12 binary for the rate and interval lists.
- Checked lessons (`dj learn find Arpeggiator`), cited above.
