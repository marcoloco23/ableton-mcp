# Shifter
Class: `Shifter` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#shifter

## What it is for

Pitch shifting, frequency shifting and ring modulation in one device, with a delay, an LFO and an envelope follower.
In house: pitch-shifted drum echoes, subtle phasing on a loop (Freq mode, a few Hz), odd risers and section-marker
FX, octave layers on a vocal, tremolo (Ring mode under 20 Hz). It replaces Live 11's Frequency Shifter.

## Controls

Only the 8 names in Live's bank map are confirmed (`_sources/live12_params.json` has no `read` for Shifter). Every
other control below is named as the manual labels it, with the API name UNCONFIRMED: read the device with
`live_track` before setting one.

### Mode and tuning

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Mode` | Pitch (semitones/cents), Freq (shift all frequencies by Hz), Ring (Hz added to and subtracted from the input). | manual names `Pitch`, `Freq`, `Ring`; shown spelling and index order UNCONFIRMED | `Pitch` |
| `Pitch Coarse` | Coarse amount: semitones in Pitch mode, Hz in Freq/Ring. | range UNCONFIRMED | `0` |
| `Pitch Fine` | Fine amount: cents in Pitch mode, Hz in Freq/Ring. | range UNCONFIRMED | `0` |
| Window (name UNCONFIRMED) | Pitch mode window size: longer for lows, shorter for highs. | | default |
| Wide (name UNCONFIRMED) | Inverts the spread for the right channel (stereo); does nothing at 0 spread. | on/off | off |
| Drive (name UNCONFIRMED) | Distortion, Ring mode only. | on/off + amount | off |
| `Dry/Wet` | Dry vs processed. | % | see recipes |

### Delay

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Delay on, time, Hz/sync mode (names UNCONFIRMED) | A delay on the shifted signal, free or beat-synced. | | off |
| Delay Feedback (name UNCONFIRMED) | Output fed back to the delay input; with pitch shift each repeat climbs or falls further. | % | `0 %` |
| Tone (name UNCONFIRMED) | Cuts highs in the delay's feedback path. | | |

### LFO and envelope

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO Wave` | LFO shape. | manual: Sine, Triangle, Triangle Analog, Triangle 8, Triangle 16, Saw Up, Saw Down, Rectangle, Random, Random S&H (API spelling and order UNCONFIRMED) | `Sine` |
| `LFO Sync` | Rate in Hz or synced to tempo (switch). | values UNCONFIRMED | |
| `LFO Synced` | The synced rate (beat divisions). Likely a menu whose raw value is an index (UNCONFIRMED); pass the shown text, e.g. `"1/16"`. | | |
| `LFO Amt St` | LFO amount (by its name, in semitones; the Hz version for Freq/Ring mode is UNCONFIRMED). | | `0` |
| LFO Rate in Hz, Duty Cycle, Phase / Spin / Width, Offset (names UNCONFIRMED) | Free rate; L/R phase offset (180° = opposite), Spin detunes L/R rates, Width for random shapes. | | |
| Env Fol on, Attack, Release, Amount (names UNCONFIRMED) | Input level as a modulation source; Amount in st (Pitch) or Hz (Freq/Ring). | | off |
| Pitch Mode Internal/MIDI, Glide, PB (names UNCONFIRMED) | In MIDI mode, pitch/frequency from an external MIDI track; Glide in ms; pitch-bend range 0-24 st. | | Internal |

## Recipes by role

### texture
Slow phasing on a loop or pad (manual tip).
- `Mode`: `Freq`
- `Pitch Coarse`: `0` Hz
- `Pitch Fine`: about `1.5 Hz` (no more than 2 Hz)
- `Dry/Wet`: `50 %`

Why: the dry and the shifted copy beat against each other; 50 % gives the strongest phasing. Move first: Fine.
Tremolo variant: `Mode` `Ring`, a frequency under 20 Hz, Wide on with a small spread for stereo movement.

### drums
Glitchy pitched echoes on a duplicate of the drum track (manual tip).
- Duplicate the drum track, Shifter after the Drum Rack
- `Mode`: `Pitch`
- `Pitch Coarse`: `+7` st (higher = metallic, crisp; lower = drawn-out)
- Delay on, synced `1/8`, feedback `30 %` (names UNCONFIRMED)
- `Dry/Wet`: `100 %`, then the duplicate's level well under the main drums

Why: movement behind the groove without touching the main drums. Move first: Coarse, then the duplicate's fader.

### build
A riser that sounds "a bit different": frequency shift on noise or a pad, automated up.
- `Mode`: `Freq`
- `Pitch Coarse`: lane from `0` Hz up over 8 bars (end value by ear; Snowden used about 70 Hz in Ring mode)
- `Dry/Wet`: `100 %`

Why: frequency shifting is inharmonic, so it gets "even weirder" as it rises; works on "anything: a vocal, a pad".
Section-marker variant: a 2-bar noise through Shifter's "Phasing" preset at each section start (Hiroko).

### vocal
Octave layer or doubled vocal.
- `Mode`: `Pitch`
- `Pitch Coarse`: `-12` st (or `+12`)
- `Dry/Wet`: `30 %`
- Window: longer for a low shift (name UNCONFIRMED)

Why: adds weight or air under the original without a second track. Move first: Dry/Wet. For a whammy move,
Kolter's preset "Whammy Nudge" (Audio Effects > Pitch & Modulation > Shifter).

### dub-throw
Shifted echoes on a return: every repeat climbs.
- Shifter on a return, `Mode` `Pitch`, `Pitch Coarse` `+5` st or `+7` st
- Delay on, synced `3/16` or `1/4`, feedback `40 %` (names UNCONFIRMED)
- `Dry/Wet`: `100 %` (on a return)

Why: with the delay inside the shifter, each repeat goes through the shift again (UNCONFIRMED: the manual says
feedback returns output to the delay input but does not say it passes the shifter again; check by ear). Throw a
send for one beat.

## Pro settings seen

- On a drum sub-group: Mode Freq, Coarse 0.00 Hz, Fine 93.3 Hz, Wide, Tone 22.0 kHz, Delay 1/4, Feedback 0.0 %, LFO
  Tri, Rate 0.50 Hz, Amount 0.00 Hz, Attack 6.00 ms, Release 200 ms, Dry/Wet 100 %. Disclosure Strous Remix 4:13:32
  (chris-lake-remixing-disclosure-s-next-tune-with-guy-and-marco-strous-part3 C20)
- Shifter preset "Whammy Nudge" at Audio Effects > Pitch & Modulation > Shifter. Kolter Scratch Minimal 37:28
  (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C52)
- A 2-bar noise pitched -3 st through Shifter "Phasing" marks section starts at bars 17, 34, 113. Hiroko Weight T6
  bar 17 (als-hiroko-yamamura-the-weight-of-it C28)
- Riser through Live's older Frequency Shifter (transferable to Shifter's Ring mode): Ring, Frequency 71.3 Hz, Fine
  15.4 Hz, LFO Amount 26.5 Hz, Rate 6.37 Hz, Phase 122°, Dry/Wet 100 %. Snowden Water 21:29–21:57
  (super-serious-coaching-track-breakdown-danny-snowden-water-moxy-muzik C51)
- The frequency-shifter riser "could be done with anything: a vocal, a pad sound". Dilby Transitions 23:34–23:43
  (dilby-create-transition-effects-for-your-tracks-white-noise C65)
- "A little bit of ring shifter" (amount not given). Disclosure LA Session 13 3:33:46
  (musical-streams-disclosure-l-a-session-13-grammys-oh-and-making-ambient-part4 C29)

## Pitfalls

- Only `Mode`, `Pitch Coarse`, `Pitch Fine`, `LFO Wave`, `LFO Sync`, `LFO Synced`, `LFO Amt St` and `Dry/Wet` are
  confirmed names. Read the device before touching delay, envelope, Wide or Drive.
- The unit of `Pitch Coarse` / `Pitch Fine` changes with `Mode` (st/cents vs Hz). Set `Mode` first, then the amount
  in the shown unit.
- `LFO Synced` is probably an index-valued menu like the Arpeggiator's `Synced Rate`: pass `"1/16"`, never a bare
  number (UNCONFIRMED).
- Freq and Ring mode are inharmonic: on bass or kick they detune the low end. Keep them on tops, FX and returns.
- Drive only works in Ring mode; Wide does nothing with zero spread.
- Pitch mode adds latency (window) and smears transients; Live compensates the latency.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.35 Shifter:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#shifter
- `_sources/live12_params.json` (`Shifter`, bank map only).
- `dj learn find "Shifter"` (citations above).
