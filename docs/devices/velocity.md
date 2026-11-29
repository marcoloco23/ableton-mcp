# Velocity
Class: `MidiVelocity` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#velocity

## What it is for

Velocity remaps, limits, fixes or randomises the velocity (1-127) of incoming notes. In house it humanises 16th hats
(small random velocity changes), evens out played-in stabs (compress the range), or fixes everything to one level for
a machine-like part. It changes only MIDI velocity: what you hear depends on how the instrument maps velocity (Simpler
`Vel` to volume, a synth's velocity to filter).

## Controls

Names from the bank map (`_sources/live12_params.json`). Menu items are from the manual; their exact spelling and index
order are UNCONFIRMED except where noted.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Range` | Width of the input window (X axis), counted up from `Lowest`. | 0..127 (UNCONFIRMED exact min) | `127` |
| `Lowest` | Bottom of the input window. | 0..127 (UNCONFIRMED exact min) | `1` |
| `Out Hi` | Output velocity for the top of the window. In `Fixed` mode: the velocity of every note. | 1..127 | `127` |
| `Out Low` | Output velocity for the bottom of the window. Set it above `Out Hi` to invert. | 1..127 | `1` |
| `Mode` | What happens to velocities outside the input window: `Clip` (clamped into it), `Gate` (notes removed), `Fixed` (all notes get `Out Hi`). | menu, manual names. Index: `Fixed` = 2 (Live's "Fix 32/64/96/127" presets store 2); `Clip` = 0, `Gate` = 1 by the manual's order (UNCONFIRMED) | `Clip` |
| `Random` | Random up/down offset per note, within the output range. | 0..64 (UNCONFIRMED max; Live's "Total Random" preset uses 64) | `0` |
| `Drive` | Pushes the curve toward the extremes: positive = most notes loud, negative = most notes soft. | bipolar; shown like `0.00` (lesson); raw range UNCONFIRMED (presets store -0.51..0.56) | `0.00` |
| `Compand` | Positive expands toward the extremes, negative compresses toward the middle. | bipolar; shown like `0.00`; raw range UNCONFIRMED (presets store -0.44..0.71) | `0.00` |
| Operation (name UNCONFIRMED; preset files: `Operation`) | What is processed: Note On velocity, Note Off (release) velocity, or both. | manual: Velocity, Rel. Vel., Both. `Both` = index 2 (Live's presets store 2 and a lesson shows "Operation Both") | `Velocity` |

Inactive window: with `Lowest` 0/1, `Range` 127, `Out Low` 1 (or 0) and `Out Hi` 127 the device passes notes through
unchanged.

## Recipes by role

### drums
Humanise 16th closed hats (keeps the clip's accents):
- `Mode`: `Clip`
- `Out Hi`: `112`
- `Out Low`: `72`
- `Random`: `16`
- `Drive`: `0.00`
- `Compand`: `0.00`

Why: squeezes the clip's velocities into 72-112 and wobbles each hit by up to 16, so a drawn 16th line breathes like
played hats while the programmed off-beat accents still stand out. Then set the Simpler's velocity-to-volume to taste
(the Steawko SKIPPY HAT uses `Vol<Vel` 35 %). Move `Random` first: 8 is subtle, 25 is loose.

Kolter-style fixed hat with random (from his "Random Velocity" preset):
- `Mode`: `Fixed`
- `Out Hi`: `90`
- `Out Low`: `1`
- `Range`: `127`
- `Lowest`: `1`
- `Random`: `23`
- `Drive`: `0.00`
- `Compand`: `0.00`

Why: every note starts at 90 and gets a random offset, so the clip's velocities do not matter at all; even a flat
127 hat line comes out varied. Whether `Fixed` + `Random` spreads both below and above `Out Hi` (67-113) or only
below (67-90) is UNCONFIRMED: check with a MIDI monitor or by ear.

### stab
- `Mode`: `Clip`
- `Out Hi`: `80`
- `Out Low`: `45`
- `Compand`: `-0.41`
- `Drive`: `-0.03`

Why: Live's "Compression II" preset values: played-in stabs come out even (45-80), so a velocity-sensitive synth
does not jump in brightness from hit to hit. Raise `Out Hi` if they lose bite.

### chord-chop
- `Mode`: `Fixed`
- `Out Hi`: `100`
- `Random`: `10`

Why: chops cut from one chord should hit alike; a little random keeps a velocity-to-filter synth from sounding
looped.

### bass-top
- `Mode`: `Clip`
- `Out Hi`: `127`
- `Out Low`: `90`
- `Drive`: `0.50`

Why: keeps a velocity-sensitive bass (one that "buzzes" on high velocities, as in the Disclosure lesson below) mostly
in its bright range with a few softer notes. Lower `Drive` for more dynamics.

### texture
- `Mode`: `Clip`
- `Out Hi`: `100`
- `Out Low`: `20`
- `Random`: `40`

Why: a wide random range on a shaker or noise loop, so it shimmers instead of ticking. Pair with Note Echo or Random.

## Pro settings seen

- Kolter's "Random Velocity" (a saved Velocity preset in his PRESETS) in front of a TyrellN6 pluck: Random 23,
  Out Hi 90, Out Low 1, Range 127, Lowest 1, Operation Both, Mode Fixed, Drive 0.00, Comp. 0.00. Kolter Scratch
  Minimal 1:18:19 (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C40)
- The same preset on the SKIPPY HAT Simpler ("CH 909 Various 20"); the device type is not named on screen, the
  controls match Live's Velocity. Steawko 90s 10:25
  (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C2)
- The SKIPPY HAT Simpler: Ran>Pan 41 %, Volume -12.0 dB, Vol<Vel 35 %. Steawko 90s 10:25
  (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C3)
- A hat on the one at a lower velocity (about 60) "maybe" gives a little swing (written in the clip). Kolter Gangster
  03:27–03:41 (kolter-track-breakdown-kolter-gangster-boogie C6)
- Kick four on the floor at v127 with one ghost on the "&" of 4 every second bar at v97 (written). Remake LP Rhythm How
  Ya Feelin T2 bars 21–187 (als-l-p-rhythm-how-ya-feelin-extended-mix-ableton-remake C3)
- Cowbell pattern with only slight velocity changes, all around 95. Baker Street Wisdom 15:06–15:12
  (syntho-josh-baker-street-wisdom-full-track-breakdown C46)
- Velocity on the bass sets the timbre, not the level: high notes "buzz", low ones stay dead (Ample bass,
  transferable). Disclosure Streets 25:02–25:23 (disclosure-disclosure-doja-cat-streets-disclosure-remix-twitch C15)
- Live 12 factory presets (Core Library/Devices/MIDI Effects/Velocity, stored values): "Add some Random" = Random 30,
  Out 1-127; "Compression II" = Out 45-80, Compand -0.41; "Forte" = Drive 0.56, Out 12-127; "Fix 96" = Fixed, Out Hi 96.

## Pitfalls

- The instrument decides what velocity does. A Simpler with velocity-to-volume at 0 % ignores this device; a Drum Rack
  pad sample may switch velocity layers instead of getting quieter (see the ANOTR remake lesson in
  `dj learn find Velocity`).
- `Fixed` mode throws away the clip's accents (ghosts, off-beat pushes). Use `Clip` mode if the pattern's dynamics
  matter.
- `Gate` mode deletes notes outside the window: a narrowed `Range` silently drops ghost notes.
- `Random` is re-rolled on every note and every loop. It cannot be printed or repeated exactly; for a fixed groove,
  write the velocities in the clip.
- Operation set to Rel. Vel. only changes Note Off velocity: no audible change on most instruments.
- `Drive` and `Compand` show small numbers (`0.00`); pass shown text, not a guessed raw value.
- Live's Random MIDI effect changes PITCH, not velocity. Random velocity is this device's `Random` knob.

## Sources

- `_sources/live12_params.json`, class `MidiVelocity` (banks).
- Live 12 Reference Manual, Live MIDI Effect Reference, Velocity:
  https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/#velocity
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Velocity/*.adv` (stored values read 29.11.2026).
- Checked lessons (`dj learn find Velocity`, `dj learn find "Velocity MIDI effect"`), cited above.
