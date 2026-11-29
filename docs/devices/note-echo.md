# Note Echo
Class: `MxDeviceMidiEffect` · MIDI effect (Max for Live, ships with Live 12 Suite) · Live 12
Manual: https://www.ableton.com/en/live-manual/12/max-for-live-devices/#note-echo

## What it is for

Note Echo is a MIDI delay: it repeats each incoming note as new MIDI notes at a set interval, each echo softer, and can
transpose every repeat. Unlike an audio delay, each echo re-triggers the instrument (envelopes, filter, sample start),
so echoes stay crisp and can climb in pitch. In house it is a hat and percussion groove maker (one closed hat becomes a
skipping pattern; Josh Baker's current favourite), a MIDI dub echo on stabs, and a rising-echo texture.

## Controls

Note Echo is a Max for Live device: it is not in `_sources/live12_params.json`. The names below are the Max parameter
names stored in Live 12's own Note Echo presets (Core Library/Devices/MIDI Effects/Note Echo/*.adv). Max for Live
devices usually expose these names to the API, but every name here is UNCONFIRMED until read with `live_track`. The
panel labels (manual, lessons) differ from them.

| API name (UNCONFIRMED) | Panel label | What it does | Range / values | Start at |
|---|---|---|---|---|
| `Delay Mode` | Sync switch | Synced (16th-note switches) or free (ms). | 2 states; stored 0 or 1. Which is Sync is UNCONFIRMED (the preset "Karplus Shimmer", 17 ms, stores 0, so 0 is probably ms). | Sync |
| `Beat Division` | Delay Time numbered switches | Delay in 16th notes when synced: "4" = four 16ths = one beat. | numbered switches (count UNCONFIRMED; lessons show "1" and "3" lit). Every Live preset stores raw 1; whether raw 1 is the switch "1" is UNCONFIRMED. | `2` (an 8th) |
| `Beat Offset Percentage` | Delay Time % field | Shortens or stretches the synced delay by a fraction: drum-machine swing on the echoes. | %, bipolar (presets store -3.1 % and +3.7 %); range UNCONFIRMED | `0.00 %` |
| `Ms Delay` | Delay Time slider (Sync off) | Delay in ms. | ms (presets use 17..301 ms); range UNCONFIRMED | `113 ms` |
| `Thru/Mute` | Input Thru / Mute | Thru: the played note and its echoes. Mute: only the echoes. | 2 states; Live's presets store 0 and lessons show Thru lit, so 0 is probably Thru (UNCONFIRMED) | Thru |
| `Pitch` | Pitch | Transposition added on every repeat. | st (presets use -5..+7; a lesson shows +12 st); range UNCONFIRMED | `0 st` |
| `Feed Delay` | Delay (lessons read it as "Feed Delay") | How much velocity goes into the echo: the echo level. | 0..100 % | `40 %` |
| `Feedback` | Fback / Feedback | How much of the echo feeds back: number of repeats. | 0..100 % | `40 %` |
| MPE toggle, Press, Slide, Note PB (names UNCONFIRMED; not in Live's preset files) | MPE, Press, Slide, Note PB | Echo MPE data with the notes; the sliders set its feedback per dimension. | toggle; % | Off |

## Recipes by role

### drums
Skippy closed hat from a simple pattern (Baker-style):
- `Delay Mode`: Sync
- `Beat Division`: `1` (one 16th)
- `Beat Offset Percentage`: `0.00 %`
- `Thru/Mute`: Thru
- `Pitch`: `0 st`
- `Feed Delay`: `42 %`
- `Feedback`: `50 %`

Why: every hat gets quieter 16th repeats, so four 8th-note hats turn into a rolling, decaying 16th groove. The Simpler
needs velocity-to-volume for the decay to be heard. Move `Feedback` first (fewer repeats = tighter), then
`Beat Division` `3` for a dotted, skipping feel.

### chord-chop
Off-beat stabs from on-beat notes:
- `Delay Mode`: Sync
- `Beat Division`: `2`
- `Thru/Mute`: Mute
- `Feed Delay`: `90 %`
- `Feedback`: `0 %`

Why: the played note is muted and one echo lands an 8th later: a clip of quarter notes plays the off-beats. Raise
`Feedback` to 20 % for a ghost repeat after each stab.

### dub-throw
- `Delay Mode`: Sync
- `Beat Division`: `3` (a dotted 8th)
- `Thru/Mute`: Thru
- `Pitch`: `0 st`
- `Feed Delay`: `55 %`
- `Feedback`: `45 %`

Why: a MIDI dub echo on a stab: each repeat re-fires the synth's envelope, so the tail stays punchy, unlike an audio
delay's smeared repeats. Automate `Feed Delay` up for the throw and back to 0 %; follow with an audio delay or reverb
for space.

### texture
- `Delay Mode`: Sync
- `Beat Division`: `3`
- `Pitch`: `+7 st`
- `Feed Delay`: `65 %`
- `Feedback`: `30 %`

Why: every repeat a fifth higher: one pluck note becomes a short rising figure (Live's "Fifth Stage" preset uses
Pitch +7 with free 193 ms timing). Use `+12 st` for octave sparkles (as on Baker's loop hat), `-2 st` for a falling
flutter.

### arp
- `Delay Mode`: Sync
- `Beat Division`: `3`
- `Pitch`: `+3 st`
- `Feed Delay`: `50 %`
- `Feedback`: `40 %`

Why: after an Arpeggiator, stacked minor-third echoes thicken the line into a chordal cascade. Add a Scale device
after it to keep the climb in key.

## Pro settings seen

- Josh Baker starts his hats with a closed hat and Note Echo, "a MIDI effect he really likes at the moment": Delay Time
  1 lit, Sync lit, 0.00 %, Input Thru lit, Pitch 0 st, Feed Delay 41.7 %, Feedback 50.0 %, before a Simpler hat. Baker
  Wonky Banger 27:40–28:17 (syntho-josh-baker-makes-a-wonky-house-banger C42)
- Baker's loop hat chain: Note Echo, Simpler "++JR.LOOP 4", Neutron 3, EQ Eight, two LFOs, PhaseMistress. Note Echo:
  Delay Time 3 lit, Sync lit, 0.00 %, Input Thru, Pitch +12 st; Feed Delay and Feedback moved by the LFOs (47-53 %).
  Baker Wonky Banger 38:42–39:16 (syntho-josh-baker-makes-a-wonky-house-banger C63)
- Live 12 factory presets (stored values): "Fifth Stage" = free 193 ms, Pitch +7, Feed Delay 64.6 %, Feedback 9.4 %;
  "Drift and Fall" = free 256 ms, Pitch -2, Feed Delay 26.8 %, Feedback 48.0 %; "Karplus Shimmer" = free 17 ms,
  Feed Delay 88.2 %, Feedback 91.3 % (a pitched buzz); "Keep It Major" = synced, offset -3.1 %, Pitch -5,
  Feed Delay 50.4 %, Feedback 57.5 %.

## Pitfalls

- All parameter names and value spellings are UNCONFIRMED: read the device with `live_track` before setting it, and
  use the names it returns.
- The echoes are real notes: a poly synth plays more voices (CPU, voice stealing); a mono synth cuts the previous
  note on each echo.
- The echo gets softer only in velocity. If the instrument ignores velocity (Simpler velocity-to-volume at 0 %),
  every echo is as loud as the original.
- `Pitch` with high `Feedback` climbs (or falls) out of the instrument's range or out of MIDI range; in front of a
  Drum Rack every repeat hits a different pad.
- `Ms Delay` does nothing while synced; `Beat Division` and the % offset do nothing when free.
- Mute mode with no echoes (`Feed Delay` 0 %) is silence.
- MPE echo only with the MPE toggle on; most stock synths in house sets ignore it.

## Sources

- Live 12 Reference Manual, Max for Live Devices, Note Echo:
  https://www.ableton.com/en/live-manual/12/max-for-live-devices/#note-echo
- Live 12 Suite factory presets: `Core Library/Devices/MIDI Effects/Note Echo/*.adv` (Max parameter names and stored
  values read 29.11.2026). The device file itself (`Builtin/Devices/MIDI Effects/Note Echo/.../Note Echo.amxd`) is
  encrypted, so its parameter list could not be read.
- Checked lessons (`dj learn find "Note Echo"`), cited above.
