# Erosion
Class: `Erosion2` · audio effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/ (29.17 Erosion; the page shows no anchor id)

## What it is for

Erosion modulates a very short delay with a sine wave, filtered noise, or a blend of both. The result is new high
harmonics or noisy grit that were not in the sound. In house it is the "make it cut through" device: on a bass with no
top end so it still reads on a phone, on a hook or lead to bring it out of the mix, on noise or organ for air. Kolter
and DOJO use it on most basses, at low amounts. Live 12.4 replaced the old device: sets made before 12.4 load
**Erosion Legacy** (class `Erosion`: `Mode` Noise / Wide Noise / Sine, `Frequency`, `Width`, `Amount`).

## Controls

All five names confirmed in `_sources/live12_params.json` (`banks` and `read`). All raw 0..1, not quantized.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Amount` | Modulation depth: how much grit. | raw 0..1; shows %, seen `20 %` | `10 %` |
| `Frequency` | Sine frequency and centre of the noise filter: where the new content sits. | raw 0..1; shows Hz/kHz, seen `500 Hz`; range UNCONFIRMED | `6.00 kHz` |
| `Noise Blend` | 0 % sine only, 100 % noise only. | raw 0..1; `0 %` .. `100 %` | `0 %` |
| `Filter Width` | Bandwidth of the noise filter. Greyed out at `Noise Blend` 0 % (no effect on the sine). | raw 0..1; shows a plain number, seen `1.00 `; range UNCONFIRMED. Raw 0.3 shows `0.82` | `1.00` |
| `Stereo Width` | Modulation source from mono (0 %) to stereo (100 %): a subtle widening. | raw 0..1; `0.0 %` .. `100 %`, seen `25 %` | `0.0 %` on bass |

## Recipes by role

The lessons' values are Erosion Legacy readings. Legacy Sine mode corresponds to `Noise Blend` `0 %`; Legacy Noise
to `100 %`. Legacy Amount (shown without unit, e.g. 26.8) and Width do not map 1:1 to this device's % and width:
start low and raise by ear (UNCONFIRMED mapping).

### bass-top
Last in the bass chain, after its EQ (Kolter: "Sine 4.6 Mid" preset; Liquor bass at a low amount). Why: sine
modulation adds harmonics high up, so a bass with no top end is still heard on systems that cannot play the lows.
- `Noise Blend`: `0 %`
- `Frequency`: `5.50 kHz`
- `Amount`: `10 %`
- `Stereo Width`: `0.0 %`
Move first: `Amount` (stop before it fizzes), then `Frequency` (higher = airier, lower = more audible growl).

### lead
On a hook or lead synth (DOJO: "does a lot of the work on the hook"). Why: the added top brings the synth out of the
mix and gives it clarity and punch without EQ boosts.
- `Noise Blend`: `0 %`
- `Frequency`: `6.00 kHz`
- `Amount`: `25 %`
- `Stereo Width`: `25 %`
Move first: `Amount`, A/B against the bypassed hook in the full mix.

### stab
On a chord stab or chord stem before its filter. Why: a little grit gives the filter something to open into (Burnski and
DOJO put Erosion next to a moving filter).
- `Noise Blend`: `0 %`
- `Frequency`: `8.00 kHz`
- `Amount`: `15 %`
- `Stereo Width`: `25 %`
Move first: `Amount`.

### texture
On noise, organ or an atmosphere layer (Kolter's ORGAN group: a sine preset then a "Noisy" preset). Why: band-limited
noise modulation adds airy hiss that moves with the sound.
- `Noise Blend`: `100 %`
- `Frequency`: `9.00 kHz`
- `Filter Width`: `2.50` (pass as text; whether this device reaches 2.50 is UNCONFIRMED, read back)
- `Amount`: `5 %`
- `Stereo Width`: `50 %`
Move first: `Amount` (keep it subtle), then `Filter Width`.

## Pro settings seen

- Hook: Erosion Legacy, Sine, Freq 6.04 kHz, Width 0.30, Amount 26.8. DOJO Stock 07:40–07:59 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C14)
- Second layer: Sine, 6.82 kHz, Width 0.30, Amount 65.7; an EQ Eight after it shows new top end "that wasn't there before". DOJO Stock 09:44–10:12 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C20)
- Reese layer: Sine, 6.82 kHz, Width 0.30, Amount 60.2, then Wider 36 %: "sounds like a different sample". DOJO Stock 14:36–14:50 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C32)
- BASS 2 ends in Kolter's preset "Sine 4.6 Mid": Sine, 8.96 kHz, Width 0.46, Amount 20.1. Kolter Scratch Minimal 53:31–53:33 (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C25)
- On a bass with no highs, so phones still pick it up: Compressor keyed from KICK → EQ Eight → Erosion Sine, about 5.52 kHz (UNCONFIRMED reading), Width 0.30, Amount 10.7. Kolter Liquor 20:23–21:00 (kolter-track-breakdown-kolter-liquor-store C29)
- ORGAN group: "Sine 16 Max" (Sine, 14.1 kHz, Width 0.46, Amount 13.1) then "Noisy" (Noise, 8.96 kHz, Width 2.50, Amount 3.00). Steawko 90s 1:17:20 (underground-beats-kolter-aka-djoko-dj-steaw-steawko-90-s-house-from-scratch-part2 C8)
- Filtered Operator noise: Erosion Sine 9.52 kHz, Width 0.30, Amount 59.8, "more harmonic information", heavily sidechained. Silva Bumpa 32:25–32:42 (musicradar-tech-silva-bumpa-delivers-a-uk-garage-masterclass-as-he-breaks C71)
- Bass made mono and sidechained, a resonance cut, then Erosion Legacy 4.33 kHz, Width 0.30. DOJO TouchMe 22:25–22:37 (dojo-music-i-turned-a-classic-rui-da-silva-s-touch-me-into-a-modern C36)
- Erosion next to a FilterFreak so the filter is heard "kicking in a bit more". Burnski SL 30:18–30:48 (super-serious-coaching-sounds-like-burnski-danny-snowden C34)

## Pitfalls

- **Bare numbers are raw**: 29.11.2026, `Filter Width` given as the number `0.3` showed `0.82`. Pass `"0.30"`,
  `"6.00 kHz"`, `"10 %"` as text. All five parameters are raw 0..1.
- **Legacy vs Live 12**: an older set holds Erosion Legacy (class `Erosion`) with `Mode`, `Width` and an `Amount` on
  another scale. Check the class with `live_track` before using these names.
- `Filter Width` does nothing at `Noise Blend` `0 %`.
- **`Stereo Width` on a bass** makes its top stereo; keep `0.0 %` on bass and check mono.
- **Harshness builds up**: a little on several tracks adds up to fizz in the top octave. Keep `Amount` low and check the
  whole mix, not the solo.

## Sources

- Live 12 Reference Manual, Live Audio Effect Reference, 29.17 Erosion: https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- `_sources/live12_params.json`, classes `Erosion2` (`banks` and `read`) and `Erosion` (Legacy names).
- `dj learn find` (macwhite repo, 29.11.2026): "Erosion"; citations inline above.
