# Utility
Class: `StereoGain` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#utility

## What it is for

Gain, width, mono, bass mono, balance, phase and mute, anywhere in a chain. In this project it has two standing
jobs: every fade and ride goes on a Utility's gain, never the track fader (the fader stays free for the mix), and a
Utility with Bass Mono sits last on the bass. Also: narrowing a bass or a centre clap, widening a pad, polarity
flips, and the level macro in builds.

## Controls

Names from `_sources/live12_params.json` (bank map and a read of Marc's set).

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Output` | The panel's **Gain** knob. Level of the signal. The manual: for automating fades while the track's Volume stays free for balance. | `-inf dB` .. `+35 dB` (manual); shown `0.00 dB`, `-18.0 dB` | `0.00 dB` |
| `Stereo Width` | Stereo width. 0 % = mono, above 100 % = wider. | %, shown `100 %`, `55 %`, `36 %` (maximum UNCONFIRMED) | `100 %` |
| `Mono` | Sums the input to mono. | `Off` / `On` | `Off` |
| `Bass Mono` | Makes the lows mono below `Bass Freq`. | `Off` / `On` | `On` on bass |
| `Bass Freq` | Bass Mono crossover. | `50 Hz` .. `500 Hz` (manual); shown `120 Hz` | `120 Hz` |
| `Balance` | Pans the signal. | shown `C`; `21R`, `22L` seen on screen | `C` |
| `Channel Mode` | Use one channel on both outputs. | `Stereo` shown; `Left`, `Right` from the manual; any further item (e.g. Swap) UNCONFIRMED | `Stereo` |
| `Left Inv` | Inverts the left channel's phase. | `Off` / `On` | `Off` |
| `Right Inv` | Inverts the right channel's phase. | `Off` / `On` | `Off` |
| `Mute` | Silences the input at this point of the chain (a delay or reverb after it keeps ringing). | `Off` / `On` | `Off` |
| `DC Filter` | Removes DC offset and sub-audible lows. | `Off` / `On` | `Off` |
| Mid/Side control | From the Width context menu: 0 to `100M` sums to mono, toward `100S` only the side. | name UNCONFIRMED (the `.als` calls it MidSideBalance) | |
| Bass Mono Audition | Hear only the lows below Bass Freq. | name UNCONFIRMED | |

## Recipes by role

### bass-top
Last device on the bass (and any bass layer).
- `Bass Mono`: `On`
- `Bass Freq`: `120 Hz`
- `Stereo Width`: `100 %` (or `0 %` to keep the whole bass centred)
- `Output`: `0.00 dB`

Why: Kolter, DOJO and Summit all do it: a stereo bass loses punch on a mono club system. If chorus or width effects sit
on the bass, raise `Bass Freq` (Palms Trax-style chain: `368 Hz`). The macwhite checklist looks for this Utility on the
way out of the bass.

### pad
Widen a pad or chord while keeping its low end centred.
- `Stereo Width`: `120 %`
- `Bass Mono`: `On`
- `Bass Freq`: `250 Hz`
- `Output`: `0.00 dB`

Why: width above 100 % with mono lows; the macwhite checklist flags widening below 270 Hz. Move first: Width, and
check in mono with `Mono` `On` that the pad does not vanish. Narrow a stab bus instead (Cloonee remake: width 44 %).

### build
Fades and rides, on the Utility's gain, in the arrangement.
- Add a Utility at the end of the chain (or of the group), `Output` `0.00 dB`.
- Fade-in over 8 bars: lane `TRACK / Utility / Output` from `-inf dB` to `0.00 dB`.
- Pre-drop dip: `0.00 dB` to `-6.00 dB` over the last 4 bars, snap back on the drop.
- Width lift into the drop: `Stereo Width` `100 %` to `160 %` (what `dj produce lift --roll` writes).
- Breakdown exit: `Output` down 6-12 dB over 15 bars, back to `0.00 dB` on the drop (Supernova remake).

Why: Marc's rule: fades never on the fader. Write lanes with `live_automate` / `dj produce automate` (target
`PAD / Utility / Output`, values in dB), 16-bar eased fade-outs.

### master
Checks and safety, not tone.
- `Mono`: `On` (temporarily) to check mono compatibility, then `Off`
- `Bass Mono`: `On`, `Bass Freq`: `120 Hz` only if a low-end stereo problem cannot be fixed at its source
- `Output`: `0.00 dB` (level trims before the Limiter)

Why: the master should not need width tools; Dennis Quin's reference chain does start with a Bass Mono Utility.
Move first: nothing, unless a check fails.

## Pro settings seen

- Bass in mono: Width 0.0 %, Bass Mono on at 120 Hz. DOJO Stock 16:05–16:09
  (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C35); alike Kolter Fame 14:23–14:27, DOJO Beatport
  02:36–02:44
- Bass Mono 120 Hz when the bass sound is a bit stereo. Kolter Gangster 11:00–11:38
  (kolter-track-breakdown-kolter-gangster-boogie C20); also Kolter Trapped 08:54–09:36 (kolter-how-i-made-trapped-beatport-1 C18)
- Sub through chorus, then Bass Mono at 368 Hz, Width 100 %. Earle Palms Trax 10:33, 11:02–11:13
  (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C33)
- Kick chain: Utility Bass Mono at 84.2 Hz before Drum Buss. Stones Taro T2 (als-ableton-taro-pack C16)
- A Utility does the volume automation, ducking wherever a pause should be. ALETNA Beat 08:50–09:08
  (aletna-making-a-kaytranada-disclosure-inspired-beat-breakdown C39)
- Automate a Utility, not the fader, because it doesn't get in the way of mixing later; Utility Gain lane ramping
  up across the build. Chapman 25:06–25:14 (dojo-music-how-i-build-tension-before-the-drop-max-chapman C34)
- Chords group: Utility Gain automated, second Utility at -0.55 dB (automated), before a sidechained Compressor.
  Böhmer Beyond Beliefs 14:57 (production-music-live-ben-b-hmer-in-the-studio-beyond-beliefs-ableton-tutorial C23)
- Three claps: a centre one made mono through Utility and loudest, a wide one 6.3 dB under it with no Utility, a
  texture one at 6L. Summit Tech House Project T10–T13 (als-john-summit-professional-tech-house C31)
- FX tracks placed left and right with Utility Balance (ECHO R 21R, ECHO L 22L), mixer pans at C. Durosai Ear Candy
  00:57–06:45 (durosai-ear-candy-for-minimal-house-using-cinematic-fx C27)
- "Fade 2 Grey" build macro: Utility Gain mapped -inf dB to 35.0 dB alongside delay, filter and reverb rows; the
  finished rack compensates with 0 to about 8.58 dB. PML Fade 2 Grey 10:13–11:05
  (production-music-live-fade-2-grey-washout-effect-for-djing-and-dynamic C42)
- Mochakk-style sample chain ends in Utility Width 100 %, Gain 6.90 dB. Rhodes Da Fonk 05:37
  (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C23)

## Pitfalls

- **The gain is `Output`, not `Gain`.** The panel and Live's automation chooser say Gain, the `.als` XML says `Gain`,
  but the live tools want `TRACK / Utility / Output` (macwhite `production.md`, read 21.11.2026).
- `.als` files store the gain linear (1 = 0 dB, 0.316 = -10 dB, 0.5 = -6 dB). The live tools take dB text.
- Between `-18 dB` and `-inf dB` the knob accelerates; `-inf dB` is a valid shown value, pass it as text.
- `Stereo Width` and the Mid/Side control are disabled when `Channel Mode` is `Left` or `Right`.
- Width above 100 % pushes side signal: check `Mono` before keeping it; never widen the low end.
- `Left Inv` + `Right Inv` both on flips polarity (useful to fix a layer cancelling the kick); one alone makes the
  channels out of phase and the sound collapses in mono.
- `Mute` mutes the input at that point, not the track output: a reverb after it keeps its tail.
- `DC Filter` only changes the sound if DC is present and nonlinear devices follow.
- An automated `Output` lane stops following its automation if set by hand; `live_set` refuses unless overridden.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.40 Utility:
  https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#utility
- `_sources/live12_params.json` (`StereoGain`).
- macwhite `.claude/rules/production.md` ("Utility's gain is `Output`") and `cli/produce.py` (`automate`: fades go on a
  Utility's Output); `dj learn find "Utility"`, `dj learn find "Utility Bass Mono"` (citations above).
