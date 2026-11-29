# Spectral Time
Class: `Spectral` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#spectral-time

## What it is for

A spectral freezer and a spectral delay in one device, used alone or in series (freezer into delay by default).
In house: hold a chord or vocal syllable as a pad, freeze the last beat before a drop, smeared metallic echoes on a
return, rising frequency-shifted delay throws.

## Controls

The 8 names in Live's bank map are confirmed; the rest are the manual's labels with the API name UNCONFIRMED (no
`read` for this class).

### Freezer

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Freezer On (name UNCONFIRMED) | Switches the freezer section. | on/off | |
| `Frozen` | The Freeze button. Must be on for any freeze, in Manual and Retrigger mode. | `Off` / `On` (shown spelling UNCONFIRMED) | `Off` |
| Manual / Retrigger (name UNCONFIRMED) | Manual: freeze when Freeze is pressed. Retrigger: freeze at onsets or at intervals. | | `Manual` |
| Onsets / Sync (name UNCONFIRMED) | Retrigger source: each detected transient, or every Interval. | | |
| Sensitivity (name UNCONFIRMED) | Onset detection, 100 % = most sensitive. | 0-100 % (manual) | `50 %` |
| Interval (name UNCONFIRMED) | Sync spacing, in ms or beats (time-unit buttons). | | `1/4` |
| Fade shape Crossfade / Envelope (name UNCONFIRMED) | Crossfade: new freeze fades in as old fades out (X-Fade, % of the interval). Envelope: Fade In/Out in ms, up to 8 freezes stacked. | | `Crossfade` |
| Fade In, Fade Out, X-Fade (names UNCONFIRMED) | Fade times. | ms / % | |

### Delay

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Delay On (name UNCONFIRMED) | Switches the delay section. | on/off | |
| Delay Mode (name UNCONFIRMED) | Unit of `Delay Time`. | manual: Time (ms), Notes, 16th, 16th Triplet, 16th Dotted (API spelling/order UNCONFIRMED) | `16th` |
| `Delay Time` | Delay time in the chosen unit. | per mode | `3` (16ths) |
| `Delay Feedback` | Output back into the delay. | % | `40 %` |
| `Delay Frequency Shift` | Each repeat shifted up or down by this many Hz. | Hz | `0 Hz` |
| `Delay Tilt` | Positive: highs delayed more than lows; negative: lows more. | | `0` |
| `Delay Spray` | Random delay times per frequency within the range. | | `0` |
| `Delay Mask` | Limits Tilt/Spray to highs (positive) or lows (negative). | | `0` |
| Stereo (name UNCONFIRMED) | Width of Tilt and Spray. | | |
| Delay Dry/Wet (name UNCONFIRMED) | Dry/wet of the delay section only. | % | |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Dry Wet` | Global dry/wet (no slash). Which of the two dry/wets this API name is (global or delay section) is UNCONFIRMED; the bank lists only one. | % | `100 %` on a return |
| Input Send (name UNCONFIRMED) | Input gain. | dB | |
| Frz > Dly / Dly > Frz (name UNCONFIRMED) | Section order. | | `Frz > Dly` |
| Resolution (name UNCONFIRMED) | FFT resolution: lower = less latency, less fidelity. | | default; lower while tracking |
| Zero Dry Signal Latency | Context menu, not a parameter: dry signal without latency. | | off |

## Recipes by role

### texture
Hold a chord or a vocal syllable as a pad bed.
- Freezer On, Retrigger, Sync, Interval `1 bar` (by ear), Crossfade, X-Fade high
- Delay Off
- `Frozen`: `On`
- `Dry Wet`: `100 %` (on a duplicate or a return, faded under the original)

Why: each interval refreezes the current spectrum with a crossfade, so the bed follows the chords slowly.
Move first: Interval, then the bed's level on its Utility.

### build
Freeze the sound for the last beat or bar before the drop.
- Freezer On, Manual, Fade In `10 ms`, Fade Out `200 ms`
- `Dry Wet`: `100 %`
- Automate `Frozen`: `Off` to `On` at the last bar of the build, back `Off` on the downbeat of the drop

Why: the music stops moving but keeps its colour, then the drop hits. Move first: where the freeze starts (one beat
vs one bar).

### dub-throw
Smeared, rising echoes on a return.
- Freezer Off, Delay On, Delay Mode `16th`
- `Delay Time`: `3` (a dotted 1/8)
- `Delay Feedback`: `45 %`
- `Delay Tilt`: positive (highs trail the lows)
- `Delay Spray`: low
- `Delay Frequency Shift`: `+20 Hz` (each repeat rises; `0 Hz` for straight echoes)
- `Dry Wet`: `100 %` (return)

Why: a spectral delay smears instead of repeating cleanly; the shift makes throws climb. Move first: Feedback
and Frequency Shift. Throw sends for one word or one clap.

### vocal
Onset freezes for a stuttering, held vocal.
- Freezer On, Retrigger, Onsets, Sensitivity `60 %`, Envelope fade, Fade Out `300 ms`
- `Frozen`: `On`
- `Dry Wet`: `50 %`

Why: every new syllable is caught and held for a moment under the dry vocal. Move first: Sensitivity.

## Pro settings seen

- No on-screen settings for this device in the knowledge base yet. The only checked note is the manual's: Onsets mode
  freezes after a detected transient, Sync mode at regular intervals set by Interval; the Freeze button must be on in
  both. Web Music Layer C28 (web-music-layer C28)

## Pitfalls

- `Frozen` does nothing unless the Freezer section is on; the freezer does nothing until `Frozen` is on, in both modes.
- Two dry/wets: the delay section's affects only the delay; `Dry Wet` (no slash) is the bank's, and which one it is
  is UNCONFIRMED. Read the device first.
- `Delay Time`'s unit depends on Delay Mode: `3` means 3 sixteenths in 16th mode, 3 ms in Time mode.
- Resolution sets latency: high values add delay Live must compensate; lower it when monitoring live input, or use
  Zero Dry Signal Latency from the context menu.
- CPU: spectral processing is heavy; freeze or resample once the part works.
- Envelope mode stacks up to 8 freezes: long fade-outs with fast onsets build up level.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.37 Spectral Time:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#spectral-time
- `_sources/live12_params.json` (`Spectral`, bank map only).
- `dj learn find "Spectral Time"` (citation above).
