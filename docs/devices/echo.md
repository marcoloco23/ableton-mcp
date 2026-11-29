# Echo
Class: `Echo` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#echo (29.14 Echo)

## What it is for

Echo is Live's character delay: two delay lines, a filter on the repeats, an LFO and envelope follower, a small
reverb that can sit before, after or inside the feedback loop, and tape-style imperfections (Noise, Wobble, Repitch).
Ducking pulls the repeats down while the dry sound plays, so the echo answers the phrase instead of smearing it.
In house it is the dub-throw device: vocal chops, stabs and chord hits that echo into the gaps, filtered so the
repeats stay out of the kick and the hats. The Kolter/Djoko sessions use it on nearly every stab and phrase.
For a clean, precise delay (arps, plucks with a band-passed tail) Delay is lighter; Echo is for colour and space.

## Controls

The API names below are Live's. Several differ from the panel label: the panel's "Input" is `Input Gain`, "Stereo"
is `Stereo Width`, "Reverb" is `Reverb Level`, the reverb "Decay" is `Reverb Decay`, the "Ø" button is `FB Invert`,
and Dry/Wet has **no slash**: `Dry Wet`. Ranges the manual does not give and the JSON read does not hold are UNCONFIRMED.

### Delay lines

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Channel Mode` | Stereo, Ping Pong or Mid/Side. In Mid/Side the L/R controls act on mid and side. | Stereo, Ping Pong, Mid/Side (manual; read shows `Stereo`; index order and the exact spelling "Mid/Side" UNCONFIRMED) | `Stereo` |
| `L Sync` | Left line synced to tempo (On) or in ms (Off). | Off, On | `On` |
| `L Sync Mode` | Which synced grid the left time uses. | Notes, Triplet, Dotted, 16th (manual; read shows `Dotted`; order and spelling UNCONFIRMED) | `Notes` |
| `L Synced` | Left time as a note value, used in Notes / Triplet / Dotted modes. | note values; read shows `1/8`; full list UNCONFIRMED | `1/8` |
| `L 16th` | Left time as a count of 16ths, used in 16th mode. | read shows `3 ` (with a trailing space); range UNCONFIRMED | `3 ` |
| `L Time` | Left time in ms when `L Sync` is Off. | read shows `375 ms`; range UNCONFIRMED | `375 ms` |
| `L Offset` | Shortens or lengthens the left time by a fraction, for swing. | read shows `0.0 %`; range UNCONFIRMED | `0.0 %` |
| `R Sync`, `R Sync Mode`, `R Synced`, `R 16th`, `R Time`, `R Offset` | Same for the right line (Side line in Mid/Side). | as left | as left |
| `Link` | Stereo Link: a change to one side's time, Sync or Sync Mode applies to both. Offsets stay separate. | Off, On | `On` |
| `Feedback` | How much of each line's output goes back into its input. | read shows `50 %`; range UNCONFIRMED | `40 %` |
| `FB Invert` | The "Ø" button: inverts the feedback signal. Hollow tone. | Off, On | `Off` |
| `Input Gain` | Gain into the device (the panel's Input knob). | read shows `0.0 dB`; range UNCONFIRMED | `0.0 dB` |
| `Clip Dry` | Not described in the manual. Most likely the "D" button next to Input, which the manual says applies distortion to the dry signal (mapping UNCONFIRMED). | Off, On | `Off` |

### Echo tab: filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter On` | Enables the high-pass and low-pass on the repeats. | Off, On | `On` |
| `HP Freq` | High-pass cutoff. | read shows `50.0 Hz`; range UNCONFIRMED | `200 Hz` |
| `HP Res` | High-pass resonance. | read shows `0.00 `; range UNCONFIRMED | `0.10` |
| `LP Freq` | Low-pass cutoff. | read shows `5.00 kHz`; range UNCONFIRMED | `5.00 kHz` |
| `LP Res` | Low-pass resonance. | read shows `0.00 `; range UNCONFIRMED | `0.10` |

### Modulation tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO Wave` | LFO shape. | Sine, triangle, sawtooth up, sawtooth down, square, noise (manual; read shows `Sine`; exact display spellings other than `Sine` UNCONFIRMED) | `Sine` |
| `LFO Sync` | LFO synced (On) or free in Hz (Off). | Off, On | `On` |
| `LFO Synced` | Synced LFO rate. | read shows `1/4`; list UNCONFIRMED | `1/4` |
| `LFO Freq` | Free LFO rate. | read shows `2.00 Hz`; range UNCONFIRMED | `0.50 Hz` |
| `LFO Phase` | Offset between left and right LFO; 180° is fully out of phase. | read shows `90°`; range UNCONFIRMED | `90°` |
| `Dly < Mod` | Panel "Mod Delay": modulation depth on delay time. | read shows `0.0 %` | `0.0 %` |
| `LFO Mod x4` | Panel "Modulation x4": delay-time modulation x4. With short times: deep flanging. | Off, On | `Off` |
| `Flt < Mod` | Panel "Mod Filter": modulation depth on the filter. | read shows `0.0 %` | `0.0 %` |
| `Env Mix` | Blend LFO (0 %) and envelope follower (100 %). | read shows `0.0 %` | `0.0 %` |

### Character tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Gate On` | Gate at the input: mutes input below the threshold. | Off, On | `Off` |
| `Gate Thr` | Level the input must exceed to open the gate. | read shows `0.0 dB` | `-30 dB` if used |
| `Gate Release` | Time for the gate to close. | read shows `50.0 ms` | `50.0 ms` |
| `Duck On` | Ducking: lowers the wet signal while input plays. | Off, On | `On` for vocals and stabs |
| `Duck Thr` | Input level where ducking starts. | read shows `0.0 dB` | `-32 dB` |
| `Duck Release` | Time for ducking to let go after the input drops. | read shows `100 ms` | `100 ms` |
| `Noise On` | Adds vintage noise. | Off, On | `Off` |
| `Noise Amt` | Noise level. | read shows `0.0 %` | `10 %` if used |
| `Noise Mrph` | Noise type. | read shows `0.0 %` | `0.0 %` |
| `Wobble On` | Irregular delay-time modulation, like tape. | Off, On | `Off` |
| `Wobble Amt` | Wobble depth. | read shows `0.0 %` | `20 %` if used |
| `Wobble Mrph` | Wobble type. | read shows `0.0 %` | `0.0 %` |
| `Repitch` | On: changing the delay time bends pitch (hardware style). Off: crossfades old and new time. | Off, On | `On` |
| `Repitch Smoothing Time` | Not in the manual. Read shows `400 ms`; presumably the glide time of Repitch (UNCONFIRMED). | read shows `400 ms` | leave |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Reverb Level` | Amount of Echo's built-in reverb. | read shows `0.0 %`, `20 %` | `15 %` |
| `Reverb Loc` | Where the reverb sits: pre delay, post delay, or inside the feedback loop. | read shows `Post`; lessons show `Pre`; the third item's display text (feedback loop) UNCONFIRMED | `Post` |
| `Reverb Decay` | Reverb tail length (panel "Decay"). | read shows `50 %` | `50 %` |
| `Stereo Width` | Width of the wet signal: 0 % mono, above 100 % wider. | read shows `100 %`; upper limit UNCONFIRMED | `100 %` |
| `Output` | Gain on the processed signal. | read shows `0.0 dB` | `0.0 dB` |
| `Dry Wet` | Dry/wet balance. 100 % on a return. | read shows `7.1 %`, `70 %` | insert `20 %`, return `100 %` |

## Recipes by role

At 124-132 BPM a dotted 1/8 is about 340-360 ms and a 1/4 triplet about 310-320 ms: both fall between the
kick's quarter notes, so the repeats sit in the gaps. Set both sides explicitly even with `Link` On (whether the API
mirrors a left-side write to the right side is UNCONFIRMED).

### dub-throw
On a return track, fed by an automated send (one hit or the last word of a phrase up, then back to `-inf dB`).
Why: the classic dub throw; filtered repeats with tape wobble that feed into a small reverb and die away.
- `Channel Mode`: `Stereo`
- `L Sync`: `On` · `R Sync`: `On` · `Link`: `On`
- `L Sync Mode`: `Dotted` · `R Sync Mode`: `Dotted`
- `L Synced`: `1/8` · `R Synced`: `1/8`
- `Feedback`: `60 %`
- `Filter On`: `On` · `HP Freq`: `215 Hz` · `LP Freq`: `2.40 kHz`
- `Reverb Level`: `30 %` · `Reverb Loc`: `Post` · `Reverb Decay`: `40 %`
- `Wobble On`: `On` · `Wobble Amt`: `20 %`
- `Repitch`: `On`
- `Stereo Width`: `110 %`
- `Dry Wet`: `100 %`
Move first: `Feedback` (how many repeats), then `LP Freq` (darker = further away). Ride the send, not the device.

### vocal
On the vocal-chop track, as Kolter's "Analog Triplet Dub" preset. Why: triplet repeats cross the 4/4 groove, ducking
keeps the words clean and lets the echo bloom in the gaps.
- `L Sync`: `On` · `R Sync`: `On` · `Link`: `On`
- `L Sync Mode`: `Triplet` · `R Sync Mode`: `Triplet`
- `L Synced`: `1/4` · `R Synced`: `1/4`
- `Feedback`: `55 %`
- `Input Gain`: `3.0 dB`
- `Duck On`: `On` · `Duck Thr`: `-32 dB` · `Duck Release`: `100 ms`
- `Reverb Level`: `21 %` · `Reverb Loc`: `Post` · `Reverb Decay`: `50 %`
- `Stereo Width`: `91 %`
- `Repitch`: `On`
- `Dry Wet`: `17 %`
Move first: `Dry Wet` (17 % is a hint; Kolter went to 50 % on a lone phrase), then `Duck Thr`.

### stab
After the stab's filter, as Kolter's "Dark Fade Analog". Why: dotted eighths give the classic deep-house stab answer;
band-passing the repeats keeps them out of the kick and the hats.
- `L Sync Mode`: `Dotted` · `R Sync Mode`: `Dotted`
- `L Synced`: `1/8` · `R Synced`: `1/8`
- `Feedback`: `60 %`
- `Input Gain`: `3.0 dB`
- `Filter On`: `On` · `HP Freq`: `75.4 Hz` · `LP Freq`: `2.69 kHz`
- `Reverb Level`: `16 %` · `Reverb Loc`: `Post` · `Reverb Decay`: `50 %`
- `Stereo Width`: `100 %`
- `Output`: `-1.0 dB`
- `Dry Wet`: `33 %`
Move first: `LP Freq` (brightness of the tail), then `Dry Wet`. Raise `HP Freq` to 200 Hz if the low mids get thick.

### chord-chop
On a chord or organ chop, like the "Dub Syndicate" preset seen on Azara's and Kolter's returns, but pulled back for
an insert. Why: two-sixteenth repeats with a slight right-side offset make a chop roll and swing.
- `L Sync Mode`: `16th` · `R Sync Mode`: `16th`
- `L 16th`: `2` · `R 16th`: `2` (the read shows these values with a trailing space, e.g. `3 `; see Pitfalls)
- `R Offset`: `3.1 %`
- `Feedback`: `54 %`
- `Input Gain`: `2.5 dB`
- `Filter On`: `On` · `HP Freq`: `215 Hz` · `LP Freq`: `6.29 kHz`
- `Reverb Level`: `38 %` · `Reverb Loc`: `Pre` · `Reverb Decay`: `30 %`
- `Dry Wet`: `25 %`
Move first: `Feedback`, then `R Offset` (more offset = more swing between the sides).

### texture
A short modulated Echo for a flanged, tape-worn bed under pads or noise. Why: the manual notes short delay times with
Modulation x4 give deep flanging; noise and wobble add age.
- `L Sync`: `Off` · `R Sync`: `Off`
- `L Time`: `8.00 ms` · `R Time`: `11.0 ms` (display format of short ms values UNCONFIRMED)
- `Feedback`: `50 %`
- `LFO Sync`: `Off` · `LFO Freq`: `0.20 Hz`
- `Dly < Mod`: `30 %` · `LFO Mod x4`: `On`
- `Noise On`: `On` · `Noise Amt`: `10 %`
- `Wobble On`: `On` · `Wobble Amt`: `30 %`
- `Dry Wet`: `40 %`
Move first: `Dly < Mod` (depth), then `Feedback` (resonance of the flange).

### build
Automate into a drop, on the part that builds (or on a return). Why: rising feedback and an opening filter make the
repeats pile up and brighten; cut them at the drop.
- start: `Feedback`: `40 %` · `LP Freq`: `1.50 kHz` · `Dry Wet`: `20 %`
- end of the build (8 bars later): `Feedback`: `85 %` · `LP Freq`: `8.00 kHz` · `Dry Wet`: `50 %`
- `L Sync Mode`: `16th` · `L 16th`: `2` (or move `L Synced` 1/4 → 1/8 → 1/16 per phrase with `Repitch` `On` for a pitch zip)
- at the drop: `Dry Wet` back to `0.0 %` or the send to `-inf dB` on the downbeat
Move first: how high `Feedback` goes; listen for runaway near the top (range UNCONFIRMED).

## Pro settings seen

- "DJOKO ECHO" on a pluck: Left 1/16 (offset -2.6 %), Right 1/16 (3.6 %), Sync Notes, Input 3.0 dB, Feedback 63 %, HP 193 Hz, LP 11.0 kHz, Ping Pong, Dry/Wet 21 %. Djoko Breakbeat 1:02:38 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C2)
- "Analog Triplet Dub" on vocal chops: L/R 1/4 Triplet, Feedback 55 %, Input 3.0 dB, Ducking on (-32 dB, 100 ms), Gate off, Reverb 21 % Post, Stereo 91 %, Decay 50 %, Repitch, Dry/Wet 17 %. Steawko 90s 29:57 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C13)
- Same preset kept on a lone phrase: Input 10 dB, Feedback 71 % then 62 %, band-passed 161 Hz-1.44 kHz (UNCONFIRMED), Reverb 28 % Post, Stereo 75 %, Dry/Wet 50 %. Steawko 90s 2:07:42–2:09:00 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part3 C12)
- "Dark Fade Analog" on a stab after the Auto Filter: L/R 1/8 Dotted, Feedback 60 %, Input 3.0 dB, HP 75.4 Hz, LP 2.69 kHz, Reverb 16 % Post, Output -1.0 dB, Dry/Wet 33 %. Steawko 90s 54:49 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C24)
- Both presets live in the browser under Audio Effects › Delay & Loop › Echo › Vintage Delay. Steawko 90s 29:35 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C28)
- "Dub Syndicate" on a vocal: L/R 2 in 16th mode (offsets 0.0 / 3.1 %), Input 2.5 dB, Feedback 75 %, HP 215 Hz, LP 6.29 kHz, Reverb 38 % Pre, Decay 30 %, Dry/Wet 38 %. Steawko 90s 2:00:20 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part3 C26)
- Return "C ECHO" with two Echoes: Dub Syndicate (as above, Feedback 54 %, D and Ø lit, Dry/Wet 46 %), then 1/8 Dotted, Feedback 74 %, Ducking and Wobble on (45 %), Repitch. Azara Quest 27:58–28:22 (az-studios-how-i-released-my-3rd-ep-on-c-cille-records C25)
- "Long Tape" last in a vocal-shot chain: L/R 1/4, Feedback 76 %, HP 215 Hz, LP 2.39 kHz, Reverb 75 % Post, Decay 37 %, Stereo 125 %, Dry/Wet 48 %. Djoko Breakbeat 1:47:50–1:48:32 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C39)
- "Analog Collapse" as a ping-pong delay: L/R 1/4 Dotted, Ping Pong, Input 15 dB, Feedback 32 %, HP 238 Hz, LP 1.33 kHz, Reverb 48 %, Stereo 135 %, Dry/Wet 25 %. Silva Hypa 04:19–04:22 (beatport-silva-bumpa-breaks-down-his-track-hypa-with-specialist-moss C22)
- Echo used to carry one sound into the next as a transition: 1/8 Dotted both sides, Input 0.0 dB, Reverb 0.0 %, Stereo 100 %, Output 1.6 dB. Durosai Ear Candy 04:33–04:48 (durosai-ear-candy-for-minimal-house-using-cinematic-fx C11)
- Echo on a crash at 43 % wet, as an insert (the set has no returns). Stones Taro T14, T15 (als-ableton-taro-pack C18)
- Tape echo on a send for a cowbell (UAD Galaxy, transferable: a little delay gives a dry percussion hit room). Baker Street Wisdom 14:44–15:02 (syntho-josh-baker-street-wisdom-full-track-breakdown C45)

## Pitfalls

- `Dry Wet` has no slash, unlike Delay's and Reverb's `Dry/Wet`. `Input Gain`, `Stereo Width`, `Reverb Level` and
  `Reverb Decay` are not the panel labels.
- Four controls set one side's time: `L Sync` (on/off), `L Sync Mode` (grid), `L Synced` (note value, used in Notes,
  Triplet and Dotted modes) and `L 16th` (count, used in 16th mode). Setting `L Synced` to `1/8` while `L Sync Mode`
  is `16th` changes nothing you hear (inferred from the manual's note that mode changes are audible only with Sync on;
  which value each mode reads is UNCONFIRMED). Set the mode first.
- The read shows `L 16th` and `R 16th` as `3 ` with a trailing space. `live_set` ignores spaces and case when it
  matches shown text, so `"3"` works.
- `Gate On` at the read's `Gate Thr` of `0.0 dB` lets almost nothing in: the input must exceed 0 dBFS to open it.
  Set `Gate Thr` before switching the gate on. Likewise `Duck On` at `Duck Thr` `0.0 dB` does nothing.
- The menu parameters (`Channel Mode`, `L Sync Mode`, `Reverb Loc`, `LFO Wave`) have their item lists from the manual,
  not a read: the index order and exact display text are UNCONFIRMED. Pass the shown text, never an index.
- `Repitch` On plus automating the delay time gives pitch zips (wanted in builds, unwanted elsewhere). Off crossfades.
- High `Feedback` with `Reverb Loc` inside the feedback loop and `FB Invert` can build up; the maximum is UNCONFIRMED.
  Watch the meter when automating it.
- `Stereo Width` above 100 % widens the wet signal; check mono on stabs and vocals (club systems often sum low and mid
  content). Keep `HP Freq` well above the sub so no repeat smears the kick and bass.
- Echo switches itself off about eight seconds after its input goes silent (CPU saving), unless `Noise On` and
  `Gate On` are both on. A long frozen-looking tail is not a fault; a device that seems "off" in silence is normal.
- On a return, set `Dry Wet` to `100 %` or the dry signal is doubled.

## Sources

- Live 12 Reference Manual, 29.14 Echo: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#echo
- Parameter names, read values: `_sources/live12_params.json` → `Echo` (banks and read).
- Pro settings: `dj learn find Echo`, `"Echo Analog Triplet Dub"`, `"Dark Fade Analog Echo stab"`, `"Ableton Echo"` (macwhite repo, 29.11.2026).
