# Delay
Class: `Delay` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#delay (29.11 Delay)

## What it is for

Delay is Live's clean stereo delay: two delay lines with separate feedback, a band-pass filter on the repeats,
an LFO on delay time and filter, Ping Pong, Freeze and three ways of handling time changes (Repitch, Fade, Jump).
It is lighter and more exact than Echo. In house it is the ping-pong delay on stabs, plucks and arps with a narrow
band-pass so only the mids repeat (Kolter's "Nice Delay"), the small top-end delay on a bass, and, with short unsynced
times and LFO, a chorus. Use Echo when you want ducking, a built-in reverb or tape character.

## Controls

Synced times are counts of sixteenth notes: `3` is a dotted eighth, `4` a quarter, `6` a dotted quarter.

### Time

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `L Sync` | Left line synced to tempo (On) or in ms (Off). | Off, On | `On` |
| `L 16th` | Left synced time in sixteenths (the numbered buttons). | read shows `3`; the panel buttons are 1, 2, 3, 4, 5, 6, 8, 16 (from the device panel, UNCONFIRMED in the JSON) | `3` |
| `L Time` | Left time in ms when `L Sync` is Off. | 1.00 ms to 5.00 s (manual) | `375 ms` |
| `L Offset` | Shifts the synced time earlier (negative) or later (positive) by a fraction of the step, for swing. | read shows `-33 %` and `0.0 %`; the limits are UNCONFIRMED (at least -33 %) | `0.0 %` |
| `R Sync`, `R 16th`, `R Time`, `R Offset` | Same for the right line. | as left; read shows `R 16th` `4` | as left |
| `Link` | Stereo Link: one side's time settings apply to both. Offsets stay per side. | Off, On | `On` |
| `Smoothing` | What happens when the time changes during playback: Repitch (pitch bends, tape-like, the default), Fade (crossfade, granular), Jump (instant, can click). | Repitch, Fade, Jump (manual; read shows `Repitch`; index order UNCONFIRMED) | `Repitch` |
| `Ping Pong` | Repeats bounce between left and right. | Off, On | `On` |
| `Feedback` | How much of each line goes back into its own input (the two loops are separate). | read shows `40 %`, `8.2 %`; maximum UNCONFIRMED | `30 %` |
| `Freeze` | Loops the buffer endlessly; new input is ignored while on. | Off, On | `Off` |
| `L Sync Enum`, `R Sync Enum` | In Live's bank map in place of `L Sync`/`R Sync`; the read from Marc's set shows `L Sync`/`R Sync`. Use the read names; whether the Enum names also resolve is UNCONFIRMED. | | |

### Filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Filter On` | Band-pass filter before the delay. | Off, On | `On` |
| `Filter Freq` | Centre frequency of the band. | read shows `1.00 kHz`, `1.34 kHz`; range UNCONFIRMED | `1.50 kHz` |
| `Filter Width` | Bandwidth: lower is narrower. | read shows `4.00 ` and `4.25 ` (trailing space); manual tips use 2.50 and 8.50; range UNCONFIRMED | `4.00` |

### LFO

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `LFO > Delay` | LFO depth on delay time. | read shows `0.0 %` | `0.0 %` |
| `LFO > Filter` | LFO depth on filter frequency. | read shows `0.0 %` | `0.0 %` |
| `LFO Mode` | How the LFO rate is set. | Rate, Time, Synced, Triplet, Dotted, Sixteenth (manual; read shows `Rate`; display spelling of the others UNCONFIRMED) | `Rate` |
| `LFO Freq` | Rate in Hz (Rate mode). The bank map calls it `Mod LFO Freq`; the read shows `LFO Freq`. | read shows `0.50 Hz`, `3.50 Hz` | `0.50 Hz` |
| `LFO Time` | Period in Time mode. | read shows `1.00 s` | |
| `LFO Synced` | Rate in Synced / Triplet / Dotted modes. | read shows `2`; what the number means UNCONFIRMED | |
| `LFO 16th` | Rate in Sixteenth mode. | read shows `16  / 16` (two spaces before the slash) | |
| `LFO Wave` | LFO shape. | Sine, Triangle, Ramp Up, Ramp Down, Square, S&H, Wander (manual; read shows `Triangle`) | `Triangle` |
| `LFO Morph` | Reshapes the waveform. | read shows `0.0 %` | `0.0 %` |

### Output

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Dry/Wet` | Dry/wet balance. 100 % on a return. | read shows `100 %`, `17 %` | insert `20 %`, return `100 %` |

Context menu (not parameters): Hi-Quality (better interpolation in Repitch and Fade) and Dry/Wet Equal-Loudness.

## Recipes by role

### stab
Ping-pong dotted eighths on a chord stab, filtered to the mids (Kolter, Dilby). Why: the repeat lands off the beat
and moves side to side without touching the kick or the hats.
- `L Sync`: `On` · `R Sync`: `On` · `Link`: `On`
- `L 16th`: `3` · `R 16th`: `3`
- `Ping Pong`: `On`
- `Smoothing`: `Repitch`
- `Feedback`: `34 %`
- `Filter On`: `On` · `Filter Freq`: `2.40 kHz` · `Filter Width`: `3.60`
- `Dry/Wet`: `23 %`
Move first: `Dry/Wet`, then `Filter Freq` (lower = darker, further back).

### arp
Kolter's "Nice Delay" on a pluck or arp: sixteenth-pair repeats with a tiny push-pull between the sides. Why: an
eighth-note echo thickens a 16th arp without blurring it; the narrow band keeps it behind the dry notes.
- `L Sync`: `On` · `R Sync`: `On` · `Link`: `On`
- `L 16th`: `2` · `R 16th`: `2`
- `L Offset`: `-0.2 %` · `R Offset`: `0.2 %`
- `Smoothing`: `Fade`
- `Ping Pong`: `On`
- `Filter On`: `On` · `Filter Freq`: `2.30 kHz` · `Filter Width`: `2.85`
- `LFO Mode`: `Rate` · `LFO Freq`: `2.00 Hz` · `LFO > Delay`: `0.0 %` · `LFO > Filter`: `0.0 %`
- `Feedback`: `21 %`
- `Dry/Wet`: `17 %`
Move first: `Feedback` (more repeats only if the arp has gaps), then `Filter Width`.

### vocal
A short, light delay that "delays the sound a little bit" (Silva on a main vocal). Why: eighth-note repeats at low
feedback give the vocal space without a wash.
- `L 16th`: `2` · `R 16th`: `2`
- `Smoothing`: `Repitch`
- `Ping Pong`: `Off`
- `Feedback`: `29 %`
- `Filter On`: `On` · `Filter Freq`: `1.80 kHz` · `Filter Width`: `4.00`
- `Dry/Wet`: `20 %`
Move first: `Dry/Wet`; then try `L 16th` `3` for a dotted feel.

### dub-throw
On a return, fed by an automated send; Freeze holds the last repeat into a gap. Why: dotted-eighth ping-pong
repeats, band-passed, then frozen and faded is a quick dub throw with no extra device.
- `L 16th`: `3` · `R 16th`: `3` · `Link`: `On`
- `Ping Pong`: `On`
- `Feedback`: `55 %`
- `Filter On`: `On` · `Filter Freq`: `1.20 kHz` · `Filter Width`: `4.00`
- `Dry/Wet`: `100 %`
- for a hold: automate `Freeze` `On` on the bar after the throw, `Off` at the next phrase
Move first: `Feedback`, then `Filter Freq`.

### bass-top
A delay on a bass that only repeats the top end (Disclosure's rule: nothing "down here in the mud" is delayed;
Kolter on a bassline). Why: the band-pass removes the sub from the repeats; ping pong adds width above the mono low end.
- `L 16th`: `2` · `R 16th`: `2`
- `Smoothing`: `Repitch`
- `Ping Pong`: `On`
- `Feedback`: `12 %`
- `Filter On`: `On` · `Filter Freq`: `915 Hz` · `Filter Width`: `6.32`
- `Dry/Wet`: `12 %`
Move first: `Dry/Wet` (keep it low), then raise `Filter Freq` if the low mids smear.

### texture
The manual's chorus tip: short unsynced times and LFO on delay time, for a wide pad or chord bed. Why: a modulated
12/30 ms pair thickens like a chorus with no repeats.
- `Link`: `Off` · `L Sync`: `Off` · `R Sync`: `Off`
- `L Time`: `12.0 ms` · `R Time`: `30.0 ms`
- `Feedback`: `0.0 %`
- `Filter On`: `On` · `Filter Freq`: `2.56 kHz` · `Filter Width`: `8.50`
- `LFO Wave`: `Triangle` · `LFO Mode`: `Rate` · `LFO Freq`: `0.65 Hz`
- `LFO > Delay`: `58 %` · `LFO > Filter`: `0.0 %`
- `Smoothing`: `Repitch`
- `Ping Pong`: `On`
- `Dry/Wet`: `55 %` (manual: 45 % to 65 %)
Move first: `LFO > Delay` (depth), then `Dry/Wet`.

### build
The manual's glitch tip, automated in over the last bars of a build. Why: S&H on time and filter with Fade
smoothing turns a loop into stepping, granular repeats.
- `Link`: `On` · `L 16th`: `6`
- `Feedback`: `50 %`
- `Filter On`: `On` · `Filter Freq`: `2.86 kHz` · `Filter Width`: `2.50`
- `LFO Wave`: `S&H` · `LFO Mode`: `Rate` · `LFO Freq`: `0.93 Hz`
- `LFO > Delay`: `66 %` · `LFO > Filter`: `19 %`
- `Smoothing`: `Fade`
- `Ping Pong`: `Off`
- `Dry/Wet`: automate `0.0 %` → `65 %` over the build, back to `0.0 %` on the drop
Move first: `LFO Freq` (how often it steps).

## Pro settings seen

- "Nice Delay" on a stab: Sync, step 2 both sides (-0.2 % / 0.2 %), Fade, Ping Pong, Filter 1.61 kHz, Width 6.09, Mod Rate 2.00 Hz, Feedback 21 %, Dry/Wet 25 %, with a Dry/Wet lane open. Djoko Breakbeat 1:42:10 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C34)
- "Nice Delay" on a vocal shot: Filter 2.32 kHz Width 2.85, Feedback 21 %, Dry/Wet 17 %, then Filter 1.73 kHz Width 3.97, Feedback 29 %, Dry/Wet 23 %. Djoko Breakbeat 1:47:50–1:48:32 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C39)
- Same preset on an Operator pluck (step 2, Fade, Ping Pong, Filter 2.32 kHz, Feedback 21 %, Dry/Wet 17 %). Djoko Breakbeat 1:00:51 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C42)
- A ping-pong delay on high frequencies only: Sync, 3 sixteenths both sides, Feedback 35-36 % (UNCONFIRMED), Filter 3.91 kHz, Ping Pong, Dry/Wet 24 %. Kolter Plastic 19:21–19:28 (kolter-track-breakdown-kolter-plastic-jam C45)
- On a chord sample: Sync, step 2 both sides, Feedback 50 %, Filter 1.06 kHz Width 2.40, Ping Pong, Dry/Wet 39 %. Kolter HK 16:01–16:41 (kolter-track-breakdown-h-k-first-summer C19)
- On a bassline: Sync 2/2 (note value UNCONFIRMED), Feedback 12 %, Filter 915 Hz Width 6.32, Repitch, Ping Pong, Dry/Wet 12 %. Kolter Remix 07:49–08:00 (dojo-music-how-to-remix-basslines-kolter C29)
- "A bit of a ping pong delay": Sync 3 both sides, Feedback 34 %, Repitch, Ping Pong, Filter 2.41 kHz Width 3.63, Dry/Wet 23 %. Dilby Transitions 09:10–09:36 (dilby-create-transition-effects-for-your-tracks-white-noise C25)
- On a main vocal: Repitch, 2 and 2, Feedback 29 %, Dry/Wet 20 %, before an Echo. Silva Bumpa 36:30–36:33 (musicradar-tech-silva-bumpa-delivers-a-uk-garage-masterclass-as-he-breaks C78)
- In a DJ-washout rack: Simple Delay synced 2/2, Feedback 57 %, Dry/Wet 0.0 % with the macro at 0 (rides up on the macro). PML Fade 2 Grey 03:29 (production-music-live-fade-2-grey-washout-effect-for-djing-and-dynamic C37)
- Chorus from a delay ("Simple Chorus"): short unsynced times (0.012 / 0.0298 s), no feedback, ping pong, time modulation; then a synced "Sloppy Delay" with feedback 0.279, filter 567 Hz, bandwidth 3.15, 45 % wet. Values are .als XML, not shown units. Eluize EMDR T9 (als-eluize-emdr-fin-mix C17)
- Delay on a bass, top end only (Tape Delay, transferable): 1/8, Low Cut 20 Hz, High Cut 4700 Hz, Feedback 1 %, Wet 9 %. Disclosure F For You 28:37–28:49 (disclosure-disclosure-f-for-you-breakdown-twitch-production-tutorial C55)
- Delays as inserts on conga, shaker and pad, and before a snare's reverb (Dry/Wet 31.7 %, filtered at 550 Hz). Stones Taro T14, T15 (als-ableton-taro-pack C18)

## Pitfalls

- `L 16th` is a menu of button values, not a free number. Per the caller's read of Marc's set, raw 2 shows `3`
  (raw = shown - 1). That rule can only hold up to `6`: the buttons are 1, 2, 3, 4, 5, 6, 8, 16, so `8` and `16` are
  probably raw 6 and 7 (UNCONFIRMED). Always pass the shown text (`"3"`), never a bare number.
- `L Sync` must be On for `L 16th` to count; with it Off, `L Time` rules. The read shows `L Time` `1.52 ms` on a synced
  Delay: a stale ms value is harmless while synced, but switching `L Sync` Off then plays a 1.5 ms delay (a comb filter).
- With `Link` On the right side follows the left in the panel, but the read still showed `R 16th` `4` while `L 16th`
  was `3` and Link On. Set both sides; read back with `live_track`.
- Bank map vs read: `L Sync Enum`/`R Sync Enum` and `Mod LFO Freq` are in Live's bank map, the set shows `L Sync`,
  `R Sync` and `LFO Freq`. Use the read names.
- `Filter Width` and `LFO 16th` show with trailing spaces or double spaces (`4.00 `, `16  / 16`). `live_set`
  ignores spaces and case when it matches shown text, so `"4.00"` and `"16 / 16"` work.
- `Smoothing` `Jump` clicks when the time is changed while repeats are still sounding. Automate time only in Repitch
  (pitch zip) or Fade (smear).
- `Freeze` ignores all new input until switched off: a frozen delay left On swallows the next phrase.
- Feedback is per channel; with `Ping Pong` Off a mono source stays centred. High `Feedback` near the maximum
  (UNCONFIRMED) builds up; watch the meter.
- `Filter On` Off lets the sub repeat. On a bass, kick or full loop, keep the filter on or follow with a high-pass.
- On a return, `Dry/Wet` must be `100 %` or the dry signal doubles.

## Sources

- Live 12 Reference Manual, 29.11 Delay (incl. 29.11.1 context menu and 29.11.2 tips): https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#delay
- Parameter names, read values: `_sources/live12_params.json` → `Delay` (banks and read).
- Pro settings: `dj learn find Delay`, `"Ableton Delay ping pong"`, `"Dark Fade Analog Echo stab"` (macwhite repo, 29.11.2026).
