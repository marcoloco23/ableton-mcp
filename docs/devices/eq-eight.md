# EQ Eight
Class: `Eq8` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.15 EQ Eight; the page shows no anchor id)

## What it is for

EQ Eight is Live's eight-band parametric EQ: per band a low cut, shelf, bell, notch or high cut, with a spectrum
analyser behind the curve. It is the cleaning tool on almost every track in the lessons: a low cut on everything
that is not kick or bass, a narrow cut on one resonance, a small shelf for air, and a gentle tilt on groups and the
master. It can also run as two independent curves, left/right or mid/side, which is how a master gets a mono low end
or a pad gets wider highs without touching its centre. For tone shaping with character use Saturator or Roar after
it; EQ Eight itself is clean.

## Controls

Every band has five parameters, named `<band> <param> <curve>`: band 1-8, curve `A` or `B`. Example: `1 Frequency A`,
`3 Gain B`. Curve A is the only curve in Stereo mode; in L/R and M/S modes A and B are the two curves
(presumably A = left or mid, B = right or side; UNCONFIRMED). All names below are confirmed in
`_sources/live12_params.json`, for every band and both curves.

### Per band (shown for band 1; bands 2-8 are the same)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `1 Filter On A` | Band on/off. Off bands cost no CPU (manual). | `Off`, `On` | per recipe |
| `1 Filter Type A` | Band shape. In the manual: 48 or 12 dB/oct low cut, low shelf, peak, notch, high shelf, 12 or 48 dB/oct high cut. Live calls the low cut "High Pass" and the high cut "Low Pass". | `High Pass 48dB`, `High Pass 12dB`, `Low Shelf`, `Bell`, `Notch`, `High Shelf`, `Low Pass 12dB`, `Low Pass 48dB` | band 1 `High Pass 48dB`, band 8 `Low Pass 12dB`, rest `Bell` |
| `1 Frequency A` | Band frequency. | raw 0..1; shows Hz/kHz, seen `14.7 Hz` .. `18.0 kHz`; full range UNCONFIRMED (Live's usual 10 Hz-22 kHz, UNCONFIRMED) | per recipe |
| `1 Gain A` | Boost or cut. Has no effect on the High Pass, Notch and Low Pass types. | raw -15..15 = `-15.00 dB` .. `15.00 dB` | `0.00 dB` |
| `1 Q A` | Bandwidth (bell, notch) or resonance at the cutoff (cuts). Higher = narrower. | raw 0..1; shows a plain number, seen `0.32` .. `0.80`; range UNCONFIRMED | `0.71` |
| `1 Filter On B`, `1 Filter Type B`, `1 Frequency B`, `1 Gain B`, `1 Q B` | The same band on curve B (L/R and M/S modes only). | as above | as A |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Adaptive Q` | Q grows with the amount of boost or cut, like classic analog EQs, for more even loudness. | `Off`, `On` | `On` |
| `Scale` | Scales the gain of every band that has gain (not cuts or notch). 0 % flattens them; negative values invert them (inferred from the range; UNCONFIRMED). | raw -2..2; seen `100 %` (presumably `-200 %` .. `200 %`, UNCONFIRMED) | `100 %` |
| `Output` | Output gain (the panel's Gain). Use it to match level after boosts. | raw -12..12 = `-12.00 dB` .. `12.00 dB` | `0.00 dB` |

### Not device parameters (set through the device object, not `live_set`)

| Name | What it does | Values | How |
|---|---|---|---|
| Mode | Stereo (one curve for both channels), L/R (one curve per side), M/S (mid and side curves). | Stereo, L/R, M/S | Not a parameter. Live's API has an `Eq8Device` with a `global_mode` property (strings `left_right`, `mid_side` in Live's binary); settable through `live_lom` presumably, index order UNCONFIRMED. |
| Edit | Which curve (A or B) the panel shows in L/R and M/S. Does not change the sound. | A, B | `Eq8Device.edit_mode` (UNCONFIRMED value order). Not needed: write the `... B` parameters directly. |
| Oversampling | Context menu: processes at twice the sample rate, smoother high-frequency curves, slightly more CPU. | off, on | `Eq8Device.oversample` (UNCONFIRMED settable). |
| Analyze, Audition | Spectrum display; headphone icon solos one band while you hold its dot. | | UI only. |

## Recipes by role

Bands are listed only when used; leave the others `Off`. Set `Filter Type` before `Gain`, and pass every value as text.

### bass-top
On a mid bass or the bass layer that sits over a separate sub. Why: the sub carries the weight; this layer only needs
its growl in the low mids and must not double the sub or fight the kick's thump.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `110 Hz` · `1 Q A`: `0.71`
- `2 Filter On A`: `On` · `2 Filter Type A`: `Bell` · `2 Frequency A`: `250 Hz` · `2 Gain A`: `-2.50 dB` · `2 Q A`: `1.00`
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `800 Hz` · `3 Gain A`: `1.50 dB` · `3 Q A`: `0.71`
- `8 Filter On A`: `On` · `8 Filter Type A`: `Low Pass 12dB` · `8 Frequency A`: `5.00 kHz` · `8 Q A`: `0.71`
- For a full-range bass with no sub layer: band 1 at `30.0 Hz` instead, and leave the lows alone.
Move first: band 1's frequency against the sub (no gap, no overlap), then band 3 (audibility on small speakers).

### pad
On a pad or atmosphere. Why: pads fill the space under the stabs; cutting their lows and low mids leaves the kick, bass
and stabs upfront.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `200 Hz`
- `2 Filter On A`: `On` · `2 Filter Type A`: `Bell` · `2 Frequency A`: `400 Hz` · `2 Gain A`: `-2.00 dB` · `2 Q A`: `1.00`
- `4 Filter On A`: `On` · `4 Filter Type A`: `High Shelf` · `4 Frequency A`: `8.00 kHz` · `4 Gain A`: `-2.00 dB`
- `Output`: `0.00 dB`
Move first: band 1 (higher = more room for the stab), then the shelf (darker = further back).

### stab
On a chord stab. Why: the stab is one of the upfront parts; take out what the bass owns and add a little bite where
it cuts through.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 12dB` · `1 Frequency A`: `180 Hz` · `1 Q A`: `0.71`
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `350 Hz` · `3 Gain A`: `-2.00 dB` · `3 Q A`: `1.20`
- `4 Filter On A`: `On` · `4 Filter Type A`: `Bell` · `4 Frequency A`: `2.50 kHz` · `4 Gain A`: `1.50 dB` · `4 Q A`: `0.71`
Move first: band 1 against the bassline, then band 4 by ear in the full mix.

### vocal
On a vocal or vocal chop. Why: thin vocals sit better high-passed at about their root note; a mud cut and a little air
make them read without getting louder.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `150 Hz` · `1 Q A`: `0.71`
- `2 Filter On A`: `On` · `2 Filter Type A`: `Bell` · `2 Frequency A`: `300 Hz` · `2 Gain A`: `-2.00 dB` · `2 Q A`: `1.00`
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `3.00 kHz` · `3 Gain A`: `1.50 dB` · `3 Q A`: `0.71`
- `4 Filter On A`: `On` · `4 Filter Type A`: `High Shelf` · `4 Frequency A`: `10.0 kHz` · `4 Gain A`: `1.50 dB`
- Sibilance: a narrow `Bell` at `7.00 kHz`, `-3.00 dB`, `Q` `4.00`, only if it hurts.
Move first: band 1 (Chapman sets it at the sample's root note, about 166 Hz there), then band 3.

### drums
Kick: why: the kick needs little; a small push at its fundamental and less fizz on top (Azara: "the sounds did all the talking").
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `25.0 Hz` · `1 Q A`: `0.71`
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `50.0 Hz` · `3 Gain A`: `2.00 dB` · `3 Q A`: `0.71`
- `4 Filter On A`: `On` · `4 Filter Type A`: `High Shelf` · `4 Frequency A`: `6.50 kHz` · `4 Gain A`: `-3.00 dB`
Clap, snare, hats: why: their lows are only room noise that muddies the kick; cut them and lift the body a little.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `200 Hz` (clap; hats and shakers `400 Hz` to `800 Hz`)
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `1.00 kHz` · `3 Gain A`: `1.50 dB` · `3 Q A`: `0.71` (clap body)
Move first: the kick bell's frequency to the kick's own pitch; the clap's low cut until the clap "lifts" without going thin.

### bus
On a drum, hats or clap group (Summit-style hats bus). Why: one low cut for the whole group, one narrow cut on the
harsh spot, a gentle shelf for sheen.
- `1 Filter On A`: `On` · `1 Filter Type A`: `High Pass 48dB` · `1 Frequency A`: `200 Hz` (hats or clap bus only; never on a group with the kick)
- `3 Filter On A`: `On` · `3 Filter Type A`: `Bell` · `3 Frequency A`: `6.50 kHz` · `3 Gain A`: `-2.50 dB` · `3 Q A`: `4.00`
- `4 Filter On A`: `On` · `4 Filter Type A`: `High Shelf` · `4 Frequency A`: `2.00 kHz` · `4 Gain A`: `1.00 dB`
Move first: band 3: sweep a narrow boost to find the harsh spot, then turn it into the cut.

### build
On a chord, pad or loop that opens through a build or a breakdown (RUZE open break chords by creeping a filter up).
Why: a slowly opening high cut brings the part in from far away without a volume change.
- `8 Filter On A`: `On` · `8 Filter Type A`: `Low Pass 12dB` · `8 Q A`: `0.71`
- `8 Frequency A`: automate `300 Hz` at the start → `20.0 kHz` at the end (8-16 bars)
Move first: the start frequency (lower = more distant), then the automation curve.

### master
On the master, gently. Why: a broad tilt adds weight and air without changing the mix; anything bigger belongs on the tracks.
- `1 Filter On A`: `On` · `1 Filter Type A`: `Low Shelf` · `1 Frequency A`: `90.0 Hz` · `1 Gain A`: `1.00 dB`
- `4 Filter On A`: `On` · `4 Filter Type A`: `High Shelf` · `4 Frequency A`: `10.0 kHz` · `4 Gain A`: `1.00 dB`
- `Output`: `-1.00 dB`
- Mono low end (needs Mode M/S, see Controls): `1 Filter On B`: `On` · `1 Filter Type B`: `High Pass 12dB` · `1 Frequency B`: `100 Hz` (side only; which curve is side is UNCONFIRMED, check with the analyser).
Move first: the two shelf gains, A/B at matched level (use `Output`).

## Pro settings seen

- Kick EQ "just a little bit of a push": band 3 bell 49.5 Hz +2.85 dB Q 0.71, band 4 raised, Output -4.31 dB; then a second EQ Eight, low cut 21.1 Hz Q 0.61. Azara Quest 06:41–06:58 (az-studios-how-i-released-my-3rd-ep-on-c-cille-records C6)
- Kick: band 4 high shelf at 6.67 kHz, -3.84 dB, Q 0.71; a small bell dip in the mids. Steawko 90s 18:07 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part1 C10)
- Kolter's "High Pass" preset: band 1 low cut at 109 Hz, Q 0.66; bands 1-4 on, 5-8 off; Mode Stereo, Adapt. Q On, Scale 100 %. Steawko 90s 2:17:00 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part3 C20)
- SHAKERS: a "High Pass" EQ cutting below 808 Hz, Q 0.11, after a Saturator "Warmer". Djoko Breakbeat 1:21:50 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C17)
- Mochakk remake: a clap layer low-cut at 711 Hz, Q 0.82, only band 1 on. Rhodes Da Fonk 03:23 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C11)
- "Lift" the clap: its low cut raised from about 125 Hz to about 166 Hz (UNCONFIRMED reading). Chapman 17:05–17:11 (dojo-music-how-i-build-tension-before-the-drop-max-chapman C25)
- Thin vocal high-passed at 166 Hz, Q 0.71, at the sample's root note. Chapman Audimee 04:21–04:57 (dojo-music-how-to-use-audimee-to-create-vocal-covers-max-chapman C7)
- Shaker band-passed: band 1 high-pass, band 8 low-pass at 11.1 kHz, Q 0.74. Chapman Shakers 02:54–03:33 (dojo-music-why-i-always-add-shakers-before-i-add-hihats-max-chapman C12)
- Low cut at 200 Hz before a Reverb on a reverb-hit track. Dilby Transitions 12:00–12:12 (dilby-create-transition-effects-for-your-tracks-white-noise C72)
- Saturation brings the low end back: a second EQ Eight after the distortion, low cut at 212 Hz. SSC Drum Mix 22:18–22:54 (super-serious-coaching-ableton-tricks-mixing-drums C33)
- Summit hats bus: low cut ×4 (48 dB) at 200 Hz, narrow -2.85 dB at 6.53 kHz Q 3.99, high shelf +1.12 dB from 1.82 kHz. Summit Tech House Project T3 (als-john-summit-professional-tech-house C30)
- Summit clap bus: low cut ×4 at 200 Hz, bell +1.86 dB at 726 Hz, high shelf +0.62 dB from 3.52 kHz; then a second EQ Eight, narrow -4.83 dB at 979 Hz Q 6.37. Summit Tech House Project T10 (als-john-summit-professional-tech-house C32)
- Summit master: Mode 2 (= `Low Shelf`) at 93.8 Hz +2.6 dB, bell at 774 Hz +0.62 dB, Mode 5 (= `High Shelf`) at 3.67 kHz +2.6 dB, global gain -1, before Saturator, Compressor and Limiter. Summit Viva Voce Master (als-viva-voce-loop C29). The note marks the mode names UNCONFIRMED; the confirmed item order above (index 2 `Low Shelf`, 5 `High Shelf`) matches them.
- Drop sub: Bell +10.4 dB at 45 Hz, Bell -5.75 dB at 120 Hz Q 1.4, Low Pass 12dB at 202 Hz, then an 8:1 Compressor. Remake Garrix Scared T29 (als-martin-garrix-dua-lipa-scared-to-be-lonely C14)
- Break chords opened by a filter automated from 86 Hz up to 20 kHz over about 18 bars (Logic's EQ; EQ Eight does the same). RUZE Samples 14:45–15:02 (dojo-music-how-ruze-process-their-samples C39)
- Find resonances by sweeping a small, narrow boost and listening for where it sounds out of key; Summit solos the band "until it hurts". RPM Workshop 2 53:54–54:58 (repopulate-mars-rpm-free-production-workshop-2-lee-foss-john-summit-latmun C45)
- Kolter's bass chains run EQ Eight → Erosion → EQ Eight: shape, add harmonics, clean again. DOJO Stock 16:43–16:56 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C39)

## Pitfalls

- **Live's names are reversed from the manual's words**: the low cut is `High Pass 48dB` / `High Pass 12dB`, the
  high cut `Low Pass 12dB` / `Low Pass 48dB`. The menu order is 48, 12 (high pass) then 12, 48 (low pass).
- **`Filter Type` raw values are indexes**: 0 `High Pass 48dB`, 1 `High Pass 12dB`, 2 `Low Shelf`, 3 `Bell`, 4 `Notch`,
  5 `High Shelf`, 6 `Low Pass 12dB`, 7 `Low Pass 48dB`. An .als "Mode 2" is a low shelf. Pass the name.
- **`Q` and `Frequency` are raw 0..1**. `1 Q A` given as the number `0.71` sets raw 0.71, which shows a different Q;
  pass `"0.71"` as text (the same trap as Erosion's `Filter Width` on 29.11.2026). `"110 Hz"`, `"2.50 kHz"` as text.
- `Gain` and `Output` raw ranges are -15..15 and -12..12, so their raw value is very likely the dB value (inferred,
  UNCONFIRMED); pass text anyway.
- **Gain does nothing on cut and notch types**; on those `Q` sets resonance or width. A band does nothing while its
  `Filter On` is `Off`, and the `B` parameters do nothing in Stereo mode.
- **Mode, Edit and Oversampling are not parameters**: they are not in the device's parameter list, so `live_set`
  cannot reach them. Read the mode before writing `B` values.
- **Adaptive Q** is on by default: a bigger cut also gets narrower. Turn it `Off` if you set Q by number and want it fixed.
- **Steep cuts shift phase** around the cutoff (minimum-phase EQ, general knowledge). Stacking 48 dB low cuts on a kick
  and a bass at the same frequency can soften the kick; listen to the low end with both on.
- **A low cut on a group that holds the kick or bass** removes them. Cut groups only when they hold no low end.
- Saturation and compression after an EQ can bring back lows you cut; put a second EQ Eight after them (SSC Drum Mix).
- Turn unused bands off: each active band costs CPU (manual). Oversampling costs a little more.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.15 EQ Eight: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, class `Eq8` (`banks` and `read`: every band's five parameters for curves A and B,
  raw ranges, `Filter Type` items in index order, `Adaptive Q`, `Scale`, `Output`).
- Live 12 binary strings (`/tmp/devguide/tools/live_strings.txt`, 29.11.2026): `Eq8Device` properties `global_mode`,
  `edit_mode`, `oversample`, and the GlobalMode strings `left_right`, `mid_side`.
- `dj learn find` (macwhite repo, 29.11.2026): "EQ Eight", "EQ Eight bell", "EQ Eight low cut"; citations inline above.
