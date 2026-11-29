# Electric
Class: `LoungeLizard` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#electric

## What it is for
A modelled 1970s electric piano (Rhodes / Wurlitzer type, made with Applied Acoustics Systems). A hammer hits a
fork (tine + tone bar), a pickup amplifies it, a damper stops it on release. No samples. In house: the deep-house
Rhodes chord ("for a deeper deep house track you almost cannot evade the Rhodes", Kolter), short keys stabs,
offbeat chord comps, a lead line in a break. It has no tremolo, chorus, phaser or EQ inside: add Auto Pan,
Chorus-Ensemble, Phaser-Flanger and EQ Eight after it.

## Controls

All names below are in Live 12's bank map (`banks` in `_sources/live12_params.json`) unless marked. No `read` exists
for this class, so **ranges and display formats are (names)* unless the manual states them. Read the device
with `live_track` first. Recipe values written as "~x % of range" are positions, not display text.

Note: the manual calls the first section **Hammer**; the API names it **M** (Mallet): `M Stiffness`, `M Force`.

### Hammer (API "M")
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `M Stiffness` | Hammer hardness: higher = brighter, lower = mellow | UNCONFIRMED | ~40 % of range |
| `M Stiff < Vel` | Velocity to stiffness | UNCONFIRMED | ~30 % |
| `M Stiff < Key` | Note pitch to stiffness | UNCONFIRMED | centre / 0 |
| `M Force` | Impact strength: soft to hard | UNCONFIRMED | ~50 % |
| `M Force < Vel` | Velocity to force (the main "play dynamics" control) | UNCONFIRMED | ~50 % |
| `M Force < Key` | Note pitch to force | UNCONFIRMED | 0 |
| `Noise Amount` | Hammer impact noise level | UNCONFIRMED | ~20 % |
| `Noise Pitch` | Centre frequency of the impact noise | UNCONFIRMED | |
| `Noise Decay` | How fast the noise fades | UNCONFIRMED | short |
| `Noise < Key` | Note pitch to noise level | UNCONFIRMED | |

### Fork
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `F Tine Color` | Balance of low vs high partials in the tine | UNCONFIRMED | ~45 % |
| `F Tine Decay` | Tine decay while the key is held | UNCONFIRMED | long for chords |
| `F Tine Vol` | Tine level (the bell/bark) | UNCONFIRMED | |
| `F Tine < Key` | Note pitch to tine level | UNCONFIRMED | |
| `F Tone Vol` | Tone bar level (the body) | UNCONFIRMED | |
| `F Tone Decay` | Tone bar decay | UNCONFIRMED | |
| `F Release` | Decay after key release, tine and tone together | UNCONFIRMED | short for stabs |

### Damper and Pickup
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Damp Tone` | Damper hardness: soft = mellow, hard = bright damper noise | UNCONFIRMED | |
| `Damp Amount` | Damper noise level (manual: "Level") | UNCONFIRMED | low |
| `Damp Balance` | Damper noise at attack vs release (manual: "Att/Rel") | -100 (attack only) .. 100 (release only) (manual) | `0` |
| `Pickup Model` | R = electro-dynamic (Rhodes-like), W = electro-static (Wurlitzer-like) | R / W (manual; API item text UNCONFIRMED) | R |
| `P Symmetry` | Pickup height; 50 % = in front of the tine, brightest | % (manual says 50 %) | `50 %` |
| `P Distance` | Pickup distance; closer = more overdrive | UNCONFIRMED | |
| `P Amp In` | Signal into the pickup: more = more distortion | UNCONFIRMED | low for clean |
| `P Amp Out` | Pickup output level | UNCONFIRMED | |
| `P Amp < Key` | Note pitch to pickup output | UNCONFIRMED | |

### Global
| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Volume` | Output level | dB (UNCONFIRMED) | |
| `Voices` | Polyphony (CPU per voice) | menu (items UNCONFIRMED) | enough for chords + release tails |
| `Semitone` | Transpose in semitones | UNCONFIRMED | `0` |
| `Detune` | Fine tune | ±50 cents (manual) | `0` |
| `KB Stretch` | Stretch tuning: + = upper notes sharper, lower flatter | % (manual) | small positive |
| `PB Range` | Pitch-bend range | semitones | |
| `Note PB Range` (names) | MPE per-note bend range | semitones | |

(names) = in the `names` list of `live12_params.json`: Live 12's own remote-script parameter-name table.

## Recipes by role

### pad
Deep-house Rhodes chords (the main use). Clean, round, held:
- `Pickup Model`: R
- `M Stiffness`: ~35 % of range
- `M Force < Vel`: ~60 %
- `Noise Amount`: ~15 %
- `F Tine Color`: ~40 %
- `F Tine Decay`: ~80 % (long)
- `F Release`: ~40 %
- `P Symmetry`: `50 %`
- `P Amp In`: ~30 % (clean)
- `KB Stretch`: a little above 0
After it: EQ Eight low cut around `110 Hz` (Disclosure's Rhodes low cut sat at 112 Hz, transferable), Auto Pan for
a slow tremolo or none (Disclosure turned the tremolo off for "raw and plain"), Chorus-Ensemble or a Phaser, and a
sidechain from the kick. Why: soft hammer and clean pickup keep the chord warm under the groove. Move `M Stiffness`
first (dark to bright), then `P Amp In` (clean to bark).

### stab
Short offbeat keys stab:
- `M Stiffness`: ~55 %
- `M Force`: ~60 %
- `M Force < Vel`: ~50 %
- `F Tine Decay`: ~35 %
- `F Release`: ~10 % (short)
- `Damp Amount`: ~30 %
- `Damp Balance`: `100` (damper noise on release, the "chk" when the key comes up)
- `P Amp In`: ~50 %
Why: a fast release plus audible damper turns the piano into a percussive comp. Program short notes (a 16th or
less) on the offbeats; set `F Release` by ear against the hats.

### lead
A Rhodes line or a single-note hook in a break:
- `Pickup Model`: R
- `M Stiffness`: ~55 %
- `F Tine Vol`: ~70 %
- `P Distance`: closer than default (a little drive)
- `P Amp In`: ~60 %
- `Voices`: low (mono lines don't need many)
Why: more tine and a closer pickup give the bell-like bark that carries a melody. Follow with a Phaser-Flanger
(Disclosure goes for a phaser on his Rhodes and turns the distortion off) and a dotted-1/8 Echo send.

## Pro settings seen
Few lessons use Live's Electric itself; most Rhodes parts in the lessons are samples, Keyscape or other plugins.
These carry over as settings around an electric piano:
- Kolter HK 28:28–29:22 (kolter-track-breakdown-h-k-first-summer C26 an extra Rhodes chord sample fills the groove; "for a deeper deep house track you almost cannot evade" the Rhodes; then EQ Eight with a narrow peak band at 505 Hz)
- Disclosure Let Go 01:48–01:58 (disclosure-disclosure-x-zedd-you-ve-got-to-let-go-if-you-want-to-be C6 Keyscape electric piano with the tremolo off and a bit of EQ: "very raw and just plain sounding"; transferable)
- Disclosure Logic Template 1:57:59–1:58:40 (music-production-streams-disclosure-built-a-logic-template-for-you-guys C22 on his Rhodes he turns the distortion off and goes for a phaser; transferable)
- Disclosure Mali Mali 46:49 (disclosure-disclosure-howard-is-here-mali-mali-breakdown-twitch-part1 C29 Low Cut on the Keyscape Rhodes at 112.35 Hz, 24 dB/oct; transferable)
- Disclosure Blue World 19:10–19:25 (disclosure-how-i-wrote-blue-world-with-mac-miller-guy-disclosure C65 a reverb on the Rhodes and a sidechain compressor; transferable)
- Web Stab Keys Pad C1 (web-stab-keys-pad C1 Joey Negro, MusicRadar, 17.07.2017: he replays MIDI Rhodes parts on a real Rhodes 95 % of the time for body and expression; a reason to play Electric in, not draw it)

## Pitfalls
- Hammer controls are `M ...` in the API (Mallet), not "Hammer". Damper "Level" is `Damp Amount`, "Att/Rel" is
  `Damp Balance`, pickup R/W is `Pickup Model`, Stretch is `KB Stretch`, Semi is `Semitone`.
- No `read` yet: ranges and display formats are unknown here. Read with `live_track` and pass the shown text.
- Velocity matters a lot (`M Force < Vel`, `M Stiff < Vel`). Notes drawn all at velocity 127 sound hard and samey;
  vary velocity 70-110.
- `P Amp In` and a close `P Distance` add distortion; the level jumps. Re-check gain staging after changing them.
- Long `F Release` plus held chords stacks voices and CPU; set `Voices` to cover chords plus tails, no more.
- No built-in tremolo/chorus: the "Rhodes sound" in records is usually Electric plus Auto Pan (tremolo) and chorus/phaser.
- Electric is mono-ish at its core; width comes from the effects after it. Keep the low end of chords mono-safe.

## Sources
- Live 12 Reference Manual, Electric: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#electric
- `_sources/live12_params.json` → `LoungeLizard` (`banks` only)
- Live 12 remote-script parameter-name table (`names` in `live12_params.json`)
- `dj learn find Electric`, `"Ableton Electric"`, `Rhodes` (macwhite repo), citations above
