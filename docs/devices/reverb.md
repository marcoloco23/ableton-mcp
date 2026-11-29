# Reverb
Class: `Reverb` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#reverb (29.32 Reverb)

## What it is for

Live's algorithmic reverb: an input filter, early reflections, a diffusion network (the tail) with high and low
shelves, a little chorus, Freeze, and separate levels for reflections and tail. It is light on CPU and, as Disclosure
put it, "good". In house it gives stabs and vocals a short dark room, puts pads back in the mix on a return, keeps a
snare's reverb in the high end only (cut the lows at the input), and makes long bright washes and frozen tails for
transitions. Hybrid Reverb is the bigger, heavier option (convolution, shimmer, Bass Mono).

## Controls

Panel labels differ from API names: panel "Size" is `Room Size`, "Decay" is `Decay Time`, "Stereo" is `Stereo Image`,
"Reflect" is `Reflect Level`, "Diffuse" is `Diffuse Level`. Ranges marked UNCONFIRMED are not in the manual or the read.

### Input filter

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `In Lo Cut On` | Low cut on the reverb's input. Off saves CPU. | Off, On | `On` |
| `In Hi Cut On` | High cut on the reverb's input. | Off, On | `On` |
| `Input Freq` | The filter's frequency (X axis of the X-Y pad). With one cut on, it acts as that cut's corner, as the pros use it (inferred, UNCONFIRMED); with both on, the centre of the passed band. | read shows `10.0 kHz`; range UNCONFIRMED | per recipe |
| `Input Width` | Bandwidth (Y axis). | read shows `8.11 `; range UNCONFIRMED | `5.85` |

### Early reflections

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `ER Spin On` | Modulation of the early reflections. Off saves a little CPU. | Off, On | `On` |
| `ER Spin Rate` | Spin rate. Too high gives Doppler shifts and odd panning. | read shows `0.35 Hz` | `0.30 Hz` |
| `ER Spin Amount` | Spin depth; more gives a more neutral tail. | read shows `19.52 ` (unitless) | `17.5` |
| `ER Shape` | Small: reflections decay slowly and overlap the tail. Large: they decay fast and the tail starts later (clearer source). | read shows `0.63 `; range UNCONFIRMED (seen 0.70 and 1.00) | `0.60` |

### Diffusion network (the tail)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Diff. Hi On` | High shelf/filter in the tail: highs decay faster (air, soft surfaces). | Off, On | `On` |
| `Diff. Hi Type` | Type of the high filter. | read shows `Shelf`; other items UNCONFIRMED | `Shelf` |
| `Diff. Hi Freq` | Its frequency. | read shows `6.59 kHz` | `5.00 kHz` |
| `HiShelf Gain` | How much the highs are damped (unitless; lower = darker). | read shows `0.48 `; range UNCONFIRMED | `0.50` |
| `Diff. Lo On` | Low shelf in the tail: a thinner low decay. | Off, On | `On` |
| `Diff. Lo Freq` | Its frequency. | read shows `341 Hz` | `300 Hz` |
| `LowShelf Gain` | How much the lows are damped (unitless). | read shows `0.65 ` | `0.50` |
| `Diffusion` | Density of the diffusion. The pros' videos label this knob "Density" in %. | read shows `60 %` | `60 %` |
| `Scale` | Coarseness of the diffusion; large effect at very small sizes. | read shows `58 %` | `50 %` |
| `Chorus On` | Chorus modulation of the tail. | Off, On | `On` |
| `Chorus Rate` | Chorus rate. | read shows `1.75 Hz` | `0.20 Hz` |
| `Chorus Amount` | Chorus depth (unitless). | read shows `0.07 ` | `0.20` |

### Global

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Predelay` | Time before the first reflection. Natural rooms 1 ms to 25 ms (manual). | read shows `90.0 ms`; range about 0.5 ms to 250 ms (UNCONFIRMED) | `20.0 ms` |
| `Room Size` | Room volume: very large gives a diffuse, delay-like smear; very small a coloured, metallic sound. | read shows `500.00 ` (likely the maximum, UNCONFIRMED); lessons show 72 to 180 | `100.00` |
| `Size Smoothing` | How `Room Size` changes: None (instant, can glitch), Slow, Fast. | None, Slow, Fast (manual; read shows `Fast`; order UNCONFIRMED) | `Fast` |
| `Decay Time` | Time for the tail to fall 60 dB. | read shows `2.50 s`; range about 200 ms to 60 s (UNCONFIRMED) | per recipe |
| `Freeze On` | Holds the tail almost forever. | Off, On | `Off` |
| `Flat On` | With Freeze: bypasses the shelves so the frozen tail keeps all its bands. | Off, On | `On` when freezing |
| `Cut On` | With Freeze: stops new input from adding to the frozen tail. | Off, On | `On` when freezing |
| `Stereo Image` | Output width; 120 is fully independent channels, the minimum is mono. | read shows `82.20 `; maximum 120 (manual) | `100.00` |
| `Density` | Quality vs CPU: Sparse (least CPU) to High (richest). | Sparse … High (manual names Sparse and High; read shows `Low`; the full list and order UNCONFIRMED) | `Low` |

### Output

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Reflect Level` | Level of the early reflections. | read shows `4.7 dB`; range about -30 dB to +6 dB (UNCONFIRMED) | `0.0 dB` |
| `Diffuse Level` | Level of the tail. | read shows `2.0 dB` | `0.0 dB` |
| `Dry/Wet` | Dry/wet balance. 100 % on a return. | read shows `17 %` | insert `20 %`, return `100 %` |

## Recipes by role

Keep the low end out of every reverb (input low cut, or EQ after) so the kick and bass stay dry and mono.
If the track pumps from a sidechain, put the reverb before the ducking compressor, or sidechain the return too.

### stab
A short, dark room, like Kolter's reverb after the delay on a vocal shot. Why: the stab gets depth without a tail
that runs into the next hit.
- `In Hi Cut On`: `On` · `In Lo Cut On`: `Off` · `Input Freq`: `830 Hz` · `Input Width`: `5.85`
- `ER Spin On`: `On` · `ER Spin Rate`: `0.30 Hz` · `ER Spin Amount`: `17.5`
- `Room Size`: `100.00`
- `Predelay`: `2.50 ms`
- `Decay Time`: `1.20 s`
- `Diffusion`: `60 %` · `Scale`: `40 %`
- `Stereo Image`: `100.00`
- `Dry/Wet`: `22 %`
Move first: `Decay Time` (shorter if it blurs the groove), then `Input Freq` (higher = brighter).

### pad
On a return, sending the pad or chord group (ALETNA sends a synth group "up to -10"). Why: the pad sits behind the
stabs and drums; a predelay keeps its attack clear and the low cut keeps the low mids clean.
- `In Lo Cut On`: `On` · `In Hi Cut On`: `Off` · `Input Freq`: `300 Hz`
- `Predelay`: `25.0 ms`
- `Room Size`: `120.00`
- `Decay Time`: `3.50 s`
- `Diff. Hi On`: `On` · `Diff. Hi Freq`: `5.00 kHz` · `HiShelf Gain`: `0.50`
- `Chorus On`: `On` · `Chorus Rate`: `0.20 Hz` · `Chorus Amount`: `0.20`
- `Stereo Image`: `110.00`
- `Dry/Wet`: `100 %`
- send from the pad: start at `-10 dB`
Move first: the send level, then `Decay Time`.

### vocal
A short room for presence (Disclosure's "150 millisecond toilet reverb", made in Space Designer; transferable as a
short, small room). Why: it glues a dry vocal to the track without pushing it back.
- `In Lo Cut On`: `On` · `In Hi Cut On`: `Off` · `Input Freq`: `400 Hz`
- `Predelay`: `0.50 ms`
- `Room Size`: `30.00`
- `Decay Time`: `0.40 s`
- `ER Shape`: `0.70`
- `Dry/Wet`: `15 %`
Move first: `Dry/Wet`; for a lead vocal on a return instead, use `Decay Time` `1.80 s` and `Predelay` `30.0 ms`.

### drums
On a snare or clap: only the high end gets reverb (Earle, Palms Trax style). Why: a low cut at the input stops the
snare's body from muddying the tail.
- `In Lo Cut On`: `On` · `In Hi Cut On`: `Off` · `Input Freq`: `1.48 kHz`
- `Decay Time`: `1.94 s`
- `Room Size`: `80.00`
- `Predelay`: `10.0 ms`
- `Dry/Wet`: `25 %`
Move first: `Dry/Wet` (Earle went 25 % → 20 %), then `Input Freq` (he moved it 1.48 → 1.24 kHz).

### dub-throw
A long, bright return for throws: automate the send for one hit and freeze the tail into the gap. Why: a word or
chord blooms into a wash that hangs while the track breaks.
- `In Lo Cut On`: `On` · `In Hi Cut On`: `Off` · `Input Freq`: `500 Hz`
- `Predelay`: `40.0 ms`
- `Room Size`: `180.00`
- `Decay Time`: `6.00 s`
- `Dry/Wet`: `100 %`
- to hold it: automate `Freeze On` `On` just after the throw, with `Cut On` `On` and `Flat On` `On`; `Off` at the next phrase
Move first: the send automation, then `Decay Time`.

### texture
A big bright wash, like Enamour's "Sizzle" on a drum-bus send for "high-end swooshiness". Why: a hard low cut at the
input plus a long tail leaves only air.
- `In Lo Cut On`: `On` · `In Hi Cut On`: `Off` · `Input Freq`: `1.94 kHz`
- `ER Spin On`: `Off`
- `Room Size`: `180.00`
- `Predelay`: `0.50 ms`
- `ER Shape`: `1.00`
- `Decay Time`: `6.00 s`
- `Chorus On`: `On` · `Chorus Rate`: `0.08 Hz` · `Chorus Amount`: `0.20`
- `Reflect Level`: `-6.0 dB` · `Diffuse Level`: `6.0 dB`
- `Diffusion`: `70 %` · `Scale`: `100 %`
- `Dry/Wet`: `90 %`
Move first: `Input Freq` (higher = thinner, more air), then `Decay Time`.

### build
Automate on the build-up group or an FX return. Why: a reverb that grows and then freezes lifts the build; cutting it
on the downbeat makes the drop hit dry.
- start: `Dry/Wet`: `10 %` · `Decay Time`: `2.00 s`
- end of the build: `Dry/Wet`: `60 %` · `Decay Time`: `8.00 s`; last bar `Freeze On`: `On` (`Flat On`: `On`)
- on the drop: `Freeze On`: `Off`, `Dry/Wet` back to `10 %` (or bypass)
- put the Reverb before the sidechain compressor so the tail ducks too (Chapman)
Move first: how far `Dry/Wet` climbs.

## Pro settings seen

- On a vocal shot after a ping-pong delay: Hi Cut on, 830 Hz, 5.85; Lo Cut off; Spin 0.30 Hz / 17.5; Eco; Size 100.00; Predelay 2.50 ms; Decay Time 1.20 s; Density 60 %, Scale 40 %; Dry/Wet 22 %. Djoko Breakbeat 1:47:50–1:48:32 (underground-beats-djoko-kolter-breakbeat-house-track-from-scratch-ableton-part2 C39)
- Snare reverb only in the high end: Lo Cut 1.48 kHz, Dry/Wet 25 %, Decay Time 1.94 s, then 1.24 kHz and 20 %. Earle Palms Trax 12:29–12:53 (julien-earle-how-to-modern-italo-disco-like-palms-trax-samples C38)
- Stock Reverb on a return, the synth group sent at -10 dB: Decay Time 2.50 s, Size 100.00, Predelay 2.50 ms, Dry/Wet 100 %, then EQ Eight, Utility, Compressor. ALETNA Beat 10:14–10:26 (aletna-making-a-kaytranada-disclosure-inspired-beat-breakdown C45)
- Reverb return sidechained to the kick (Compressor: Threshold -20.1 dB, Ratio 2.00:1, Attack 2.00 ms, Release 30.7 ms) so the tail does not cover the pumping. ALETNA Beat 10:48–11:04 (aletna-making-a-kaytranada-disclosure-inspired-beat-breakdown C48)
- "Sizzle", a big bright verb for transitions: Lo Cut 1.94 kHz, Spin off, Quality High, Size 180.00, Predelay 0.50 ms, Shape 1.00, Decay 5.96 s, Chorus 0.08 Hz / 0.20, Reflect -6.0 dB, Diffuse 6.0 dB, Density 70 %, Scale 100 %, Dry/Wet 90 %. Enamour Transitions 00:28–00:36 (enamour-creating-better-transitions-in-your-music-stop-using C3)
- Then "Bright Long Verb" after it, fed the whole drum bus: cuts off, Spin 0.24 Hz / 13.8, Size 72.00, Predelay 0.50 ms, Shape 0.70, Diffusion High 16.0 kHz (1.00), Low 479 Hz (0.42), Decay 7.48 s, Flat and Cut on, Chorus 0.21 Hz / 0.62, Diffuse 2.0 dB, Density 55 %, Dry/Wet 80 %. Enamour Transitions 00:37–00:52 (enamour-creating-better-transitions-in-your-music-stop-using C4)
- Ping-pong delay then Reverb with Hi Cut 830 Hz, Size 100.00, Predelay 2.50 ms, Quality Eco changed to High. Dilby Transitions 09:10–09:36 (dilby-create-transition-effects-for-your-tracks-white-noise C25)
- On build FX, put the reverb before the sidechain compressor so its tail is ducked too. Chapman 04:49–05:24 (dojo-music-how-i-build-tension-before-the-drop-max-chapman C7)
- No returns at all: every reverb is an insert (bass parallel chain, stab bus, synth group, master). Remake Cloonee Free Your Mind T1–T30 (als-cloonee-prospa-free-your-mind C25)
- Freeze a reverb tail to audio and use it as its own clip (a riser/transition piece). Chris Lake Vocal Riser 11:24–11:46 (musicradar-tech-chris-lake-in-the-studio-explaining-how-to-create-vocal C21)
- "I like the Ableton reverb, it's good". Disclosure No Cap 1:29:44–1:29:54 (disclosure-disclosure-no-cap-production-breakdown-part2 C31)

## Pitfalls

- The pros' screenshots show a Live 11 style panel: their "Quality Eco/High" and "Density %" are not Live 12's names.
  In Live 12 the API has `Density` as the quality chooser (read shows `Low`) and `Diffusion` as the percentage knob.
  So a lesson's "Density 60 %" goes to `Diffusion`: `60 %`, and "Quality High" to `Density` (likely `High`; the
  mapping of Eco/Mid UNCONFIRMED).
- `Input Freq` is one frequency shared by both input cuts. With both `In Lo Cut On` and `In Hi Cut On`, the filters
  pass a band around it (width `Input Width`); a low-cut-only reverb needs `In Hi Cut On` `Off`. The read default
  (both on, 10.0 kHz, width 8.11) is a wide band; check the low end is cut if you need it to be.
- `HiShelf Gain`, `LowShelf Gain`, `Chorus Amount`, `ER Spin Amount`, `ER Shape`, `Room Size`, `Stereo Image` and
  `Input Width` are unitless numbers in the display (trailing space in the read, e.g. `0.48 `). Pass them as shown;
  a bare number is a raw value.
- `Freeze On` alone loses energy in the shelved bands unless `Flat On` is on, and keeps taking input unless `Cut On`
  is on.
- `Size Smoothing` `None` plus automating `Room Size` glitches. Leave it on `Fast` or `Slow`.
- `Density` `High` costs the most CPU; the input cuts, `ER Spin On`, `Diff. Hi On` and `Diff. Lo On` each save CPU off.
- `Stereo Image` at 120 gives independent channels; on a mono club system this is fine for a tail but check the dry
  balance. Never feed the sub into a reverb.
- On a return, `Dry/Wet` must be `100 %`.

## Sources

- Live 12 Reference Manual, 29.32 Reverb (29.32.1 to 29.32.6): https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/#reverb
- Parameter names, read values: `_sources/live12_params.json` → `Reverb` (banks and read).
- Pro settings: `dj learn find Reverb`, `"Ableton Reverb"`, `"Dark Fade Analog Echo stab"` (macwhite repo, 29.11.2026).
