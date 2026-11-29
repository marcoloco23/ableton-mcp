# Gate
Class: `Gate` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#gate

## What it is for

Passing only what is louder than the threshold. In house: tightening claps, kick tails and reverb tails, chopping
noise out of ad-libs, and above all the sidechain chord chop: a held pad or chord opened and closed by a hidden
trigger track, so a sustained sound plays a rhythm.

## Controls

Names from the bank map in `_sources/live12_params.json`. There is no `read` for Gate: shown formats below come from
the on-screen pro settings, ranges from the manual where it gives them, else UNCONFIRMED.

### Gate

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Threshold` | Level that opens the gate. | dB, e.g. `-36.2 dB` (range UNCONFIRMED) | just under the hits you want through |
| `Return` | Hysteresis: gap between opening and closing level; more = less chatter. | dB, e.g. `3.00 dB` | `3.00 dB` |
| `FlipMode` | Reverse: passes only what is below the threshold. | `Off` / `On` (spelling UNCONFIRMED) | `Off` |
| `LookAhead` | Delays the signal so the gate opens on time. | manual: 0, 1 and 10 ms; screens show `1.5 ms` (exact steps UNCONFIRMED) | `1.5 ms` / `1 ms` |
| `Attack` | Time from closed to open. Very short clicks; long softens the attack. | ms, e.g. `3.50 ms` | `0.50 ms` chops, `3.50 ms` drums |
| `Hold` | Time the gate stays open after the signal drops below. | ms, e.g. `10.0 ms` | see recipes |
| `Release` | Time to close after Hold. | ms, e.g. `15.0 ms` | see recipes |
| `Floor` | Attenuation when closed. `-inf dB` = mute, `0.00 dB` = no effect. | `-inf dB` .. `0.00 dB` (manual) | `-inf dB` chops, `-20.0 dB` for a gentle tighten |

### Sidechain (unfold with the title-bar triangle)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `S/C On` | Gate is opened by another track's signal. | `Off` / `On` | `On` for chord-chop |
| `S/C Gain` | Key level into the detector only (never heard). | dB | `0.00 dB` |
| `S/C Mix` | Key vs own signal as trigger; 100 % = key only. | % | `100 %` |
| `S/C Listen` | Hear only the key (display shows it green). | `Off` / `On` | `Off` |
| `S/C EQ On` | Trigger from one band of the key. | `Off` / `On` | `Off` |
| `S/C EQ Type` | Filter type. | list UNCONFIRMED | |
| `S/C EQ Freq` | Filter frequency. | Hz | |
| `S/C EQ Gain` | Gain for shelf/peak types. | dB | |
| `S/C EQ Q` | Q. | name UNCONFIRMED (in Compressor's read, not in Gate's bank map) | |

The sidechain source (the "Audio From" choosers) is routing, not a parameter. Live's object model documents settable
input routing only for the native Compressor (`CompressorDevice`); whether Gate exposes `input_routing_type` is
UNCONFIRMED. Try `live_lom("get", path="tracks[CHORDS].devices[Gate].input_routing_type")`; if Live has no such
property, Marc picks the source in the Gate's sidechain panel by hand.

## Recipes by role

### chord-chop
A held chord or pad chopped by a trigger track (the Disclosure "Sines Gated" trick).
1. Make a trigger track: a MIDI track with a short clicky sound (a Simpler with a rim or a short noise hit), playing
   the chop rhythm in 16ths. Its fader at `-inf dB`; the gate keys from it `Post FX` (before the fader).
2. On the chord track, Gate with:
- `S/C On`: `On` (source: the trigger track, `Post FX`)
- `Threshold`: `-30.0 dB`
- `Return`: `3.00 dB`
- `Attack`: `0.50 ms`
- `Hold`: `40.0 ms`
- `Release`: `30.0 ms`
- `Floor`: `-inf dB`
- `LookAhead`: `1 ms`

Why: every trigger hit opens the chord for a fixed shape, so note length is set by Hold + Release, not by the
trigger. Move first: Hold (longer = fatter stabs), then the trigger pattern. A compressor after it adds "stabbiness"
(Disclosure Streets). `Floor` at `-18.0 dB` keeps a ghost of the pad between chops.

### drums
Tighten a clap or a kick tail.
- `Threshold`: just under the hit's peak, e.g. `-36.0 dB`
- `Return`: `3.00 dB`
- `Attack`: `3.50 ms`
- `Hold`: `10.0 ms`
- `Release`: `15.0 ms`
- `Floor`: `-40.0 dB`
- `LookAhead`: `1.5 ms`

Why: Josh Baker's kick gate and Silva's ad-lib gate use exactly these times. Move first: Release; too short clicks.

### vocal
Choppy ad-libs, noise gone between words.
- `Threshold`: `-36.2 dB`
- `Return`: `3.00 dB`
- `Attack`: `3.50 ms`
- `Hold`: `10.0 ms`
- `Release`: `15.0 ms`
- `Floor`: `-40.0 dB`
- `LookAhead`: `1.5 ms`

Why: Silva Bumpa's ad-lib setting; raise Threshold for more chop. Put Utility/EQ before it, effects after.

### texture
Cut a long reverb or delay tail into a hard shape (a big clap reverb "chopped off with a gate").
- Gate after the reverb on the same track
- `Threshold`: `-30.0 dB`
- `Hold`: `80.0 ms`
- `Release`: `40.0 ms`
- `Floor`: `-inf dB`

Why: the tail follows the hit, then stops dead, the 80s gated-reverb shape. Move first: Hold for the tail length.

## Pro settings seen

- Ad-libs: Gate Threshold -36.2 dB, Return 3.00 dB, Attack 3.50 ms, Hold 10.0 ms, Release 15.0 ms, Floor -40.0 dB,
  Lookahead 1.5 ms; chain Utility, Gate, Bubbles, OTT. Silva Hypa 04:05–04:10
  (beatport-silva-bumpa-breaks-down-his-track-hypa-with-specialist-moss C20)
- Kick: Live's Gate last in the KICK chain (switched off in both frames), Threshold -49.3 dB, Return 3.00 dB,
  Lookahead 1.5 ms, Attack 3.50 ms, Hold 10.0 ms, Release 15.0 ms, Floor -40.0 dB. Baker Energy 08:42–09:02
  (syntho-josh-baker-energy-full-track-breakdown C20)
- Drop chords as one synth opened and closed by a trigger track ("Gate trig") through a noise gate (Logic's, transferable).
  Disclosure Streets 20:12–20:52 (disclosure-disclosure-doja-cat-streets-disclosure-remix-twitch C34); a compressor
  after it for "stabbiness", Disclosure Streets 22:03–22:07 (C57)
- A rim, "just a transient", sent to "this Ableton gate plugin" so the gate takes the track's swing. Rufus Fire Desire
  04:22–04:36 (tape-notes-podcast-fire-desire-ableton-session-breakdown-r-f-s-du-sol C13)
- Claps "really really tight" with a noise gate. Disclosure Expressing 08:10–08:16
  (music-production-streams-disclosure-expressing-what-matters-breakdown C15)
- A long, full clap reverb tail "that can later be chopped off with a gate". Web Clap Snare C23 (web-clap-snare C23)

## Pitfalls

- The sidechain source cannot be set through `live_set`; see above. `S/C On` with no source keys from nothing.
- A trigger track with its mute on may stop feeding the key (UNCONFIRMED); fader at `-inf dB` with a `Post FX` tap is
  the safe silent trigger.
- `Floor` at `-inf dB` plus a very short `Attack`/`Release` clicks on sustained sounds; give Release 15 ms or more.
- `Return` too small chatters on sounds near the threshold.
- `FlipMode` reverses everything: a gate that passes nothing loud.
- The manual lists Lookahead as 0, 1, 10 ms but the screens show 1.5 ms: read the device with `live_track` and pass a
  shown step.
- Pass shown text (`"-36.2 dB"`, `"10.0 ms"`); a bare number is raw.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.20 Gate:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#gate
- Cycling '74 Live Object Model, CompressorDevice (the only device class documented with sidechain routing):
  https://docs.cycling74.com/apiref/lom/compressordevice/
- `_sources/live12_params.json` (`Gate`).
- `dj learn find "Gate"`, `dj learn find "Ableton Gate chop"` (citations above).
