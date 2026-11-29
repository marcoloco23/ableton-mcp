# Drum Rack
Class: `DrumGroupDevice` · instrument (rack) · Live 12. Its Drum Sampler pads: `DrumCell` (instrument).
Also: Drum Sampler, `DrumCell`
Manual: https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/#drum-racks (25.6 Drum Racks)

## What it is for

A Drum Rack is a kit on one MIDI track: 128 pads, one per MIDI note, each pad holding one or more chains
(an instrument, usually Simpler or Drum Sampler, plus its effects). It adds per-pad choke groups, per-pad sends to up
to six return chains inside the rack, 16 macros, and the pad view for dragging samples in.

Use it for:
- a kit you program in one MIDI clip (kick, clap, hats, percs);
- a sliced loop (Simpler "Slice to Drum Rack": one slice per pad, re-sequence in MIDI);
- layering two samples on one pad, choking open hat by closed hat, sending only the clap to a reverb.

Many pro sets do the opposite: one drum per track, each its own Simpler, no Drum Rack (the remakes of Franky Rizardo,
LP Rhythm, Stussy, Supernova, below). That gives each drum its own fader, insert chain, sidechain source and
arrangement lane. In this project's sets, use a Drum Rack for a group of small sounds (percs, a hat kit, slices) and
keep kick, clap and the main hats on their own tracks unless Marc set it up otherwise.

## Controls

### How the API reaches a Drum Rack

- **Rack parameters** (`live_set "Track / Drum Rack / <param>"`): the macros. Confirmed names `Macro 1` … `Macro 16`.
  A renamed macro is a parameter with the new name (the Live Object Model keeps the old one in `original_name`).
  Whether a Drum Rack also has a `Chain Selector` parameter like an Instrument Rack: UNCONFIRMED.
- **A device inside a pad**: `"Track / Drum Rack / <chain> / <device> / <param>"`, e.g.
  `"DRUMS / Drum Rack / Kick / Simpler / Ve Decay"` (Simpler's confirmed name is `Ve Decay`). The chain name is the pad's chain name as Live shows it (it usually
  takes the sample's name, e.g. `SM_SW_Hat_05`; UNCONFIRMED in general, read it with `live_track`). Two chains with
  one name: `Kick#2`. A Simpler renamed after its sample is still found as `Simpler` when it is the only one in the
  chain; a Drum Sampler is found by its class `DrumCell` (its display name "Drum Sampler" UNCONFIRMED).
- **Not reachable by `live_set` paths** (the MCP's target walker only walks `chains`; it does not read a chain's mixer,
  return chains or pad settings). Use `live_lom` with a Live Object Model path:

| What | LOM path (live_lom get / set) | Values |
|---|---|---|
| chain volume | `tracks[DRUMS].devices[Drum Rack].chains[Kick].mixer_device.volume` | as shown, e.g. `-6 dB` |
| chain pan | `….chains[Kick].mixer_device.panning` | as shown |
| chain sends to the rack's returns | `….chains[Clap].mixer_device.sends[0]` | one per return chain, post-fader |
| chain mute / solo / name | `….chains[Kick].mute`, `.solo`, `.name` | 0/1, text |
| choke group | `….chains[Open Hat].choke_group` | int; 0 is presumably "None", 1-16 the groups (UNCONFIRMED) |
| receive note | `….chains[Kick].in_note` | MIDI note; -1 = "All Notes"; **Live 12.3+ only** |
| play note | `….chains[Kick].out_note` | MIDI note sent into the chain |
| return chains | `tracks[DRUMS].devices[Drum Rack].return_chains[0].devices[0]` | list of chains |
| pads | `….drum_pads[36]` (`name`, `note`, `mute`, `solo`, `chains`; `delete_all_chains()`) | all 128 on the top-level rack; empty on a nested one |
| visible pads | `….visible_drum_pads` | the 16 shown |
| copy a pad | call `….copy_pad` with source and destination note index | |
| new chain / device | `….insert_chain(index)`, `chains[X].insert_device("Simpler")` | **Live 12.3+** |
| macros | `….visible_macro_count`, `add_macro()`, `remove_macro()`, `randomize_macros()`, `store_variation()`, `selected_variation_index`, `recall_selected_variation()` | |

Exact `_step` key syntax (by name in brackets vs by index) follows the MCP's `live_lom` path rules; when a name
fails, use the index (`devices.0`, `chains.3`).

### Rack view column and chain list (UI)

| Control | What it does | Range / values | Start at |
|---|---|---|---|
| Input/Output section toggle | shows Receive / Play / Choke per chain | | on while building |
| Send section toggle | shows send sliders | | |
| Return section toggle | shows the return chains | | |
| Auto Select | selects the chain that receives the incoming note | on/off | on |
| Receive (LOM `in_note`) | the MIDI note the chain answers; list shows note names, numbers and GM names; "All Notes" passes everything | note or All Notes | the pad's note |
| Play (LOM `out_note`) | the note sent into the chain's devices (a Simpler plays its root pitch at C3) | note | C3 |
| Choke (LOM `choke_group`) | 16 choke groups; a chain silences others in its group | None, 1-16 (labels UNCONFIRMED) | None |
| Preview | fires a note into the chain | | |
| Chain volume, pan (LOM `mixer_device.volume`, `.panning`) | chain mix | dB, pan | 0 dB, C |
| Send sliders (LOM `mixer_device.sends`) | post-fader send to each return chain; absent until a return chain exists | -inf to 0 dB | -inf dB |
| Return chain "Audio To" | the return's output: the rack's main out, or straight to the Set's return tracks | chooser | rack out |
| Chain activator, Solo, Hot-Swap | per chain | | |

Up to **six** return chains. Return chains hold audio effects only.

### Pad view (UI)

- 128 pads = 128 notes, shown 16 at a time. Live's note names: C3 = MIDI 60, so the usual first visible pad C1 = 36.
- A sample dropped on an empty pad makes a chain with a **Simpler**. If Marc used a pad's "Save as Default Pad" with a
  Drum Sampler, new samples get a **Drum Sampler** instead (manual 31.4.5). Check which one a pad holds.
- A sample dropped on a filled pad replaces only the instrument and sample; MIDI effects before it and audio effects
  after it stay.
- An audio effect dropped on a pad goes after the instrument in that chain.
- A multi-selection of samples dropped on a pad maps upwards chromatically from it, replacing what was on those pads.
  Cmd-drag (Mac) layers them on one pad in a nested Instrument Rack.
- Dragging a pad onto another swaps their notes: MIDI clips then play the other sound. Cmd-drag layers both pads.
- A pad that triggers several chains shows "Multi"; mute/solo/preview act on all of them; no hot-swap or rename.
- Hot-Swap mode: D toggles the target between the rack and the last selected pad.

GM drum notes (General MIDI, well established; Live's list shows them): kick 36 (C1), rim 37 (C#1), snare 38 (D1),
clap 39 (D#1), closed hat 42 (F#1), pedal hat 44 (G#1), open hat 46 (A#1), low tom 45, crash 49, ride 51,
tambourine 54, cowbell 56, high/low bongo 60/61, conga 62-64, shaker/maracas 70.

### Macros

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Macro 1` … `Macro 8` | first macro bank (confirmed) | 0-127 | 0 |
| `Macro 9` … `Macro 16` | second bank (confirmed); up to 16 per rack, 8 shown by default | 0-127 | 0 |

A macro mapped to one parameter shows that parameter's unit; several mappings show 0-127. Map Mode, min/max per
mapping and inverted ranges are UI. Rand randomizes mapped macros (a macro can be excluded); Variations store and
recall macro states. Mapping a macro through the API: UNCONFIRMED (the LOM reference lists no mapping call).

### Drum Sampler (`DrumCell`) on a pad

Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#drum-sampler (31.4). Names from
`DrumCell.banks`; no `read`, so shown formats are UNCONFIRMED.

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `Start` | sample start, % of length | % | 0 % |
| `Length` | played length, % of length | % | 100 % |
| Sample Gain (name UNCONFIRMED) | sample level | -70 to 24 dB | 0 dB |
| `Env Mode` | Trigger: plays through Hold after Note Off; Gate: fades by Decay at Note Off | Trigger, Gate (manual names; API items UNCONFIRMED) | Trigger |
| `Attack` | envelope attack | time | 0 ms |
| `Hold` | time at peak (Trigger only; can be inf = whole sample) | time or inf | inf for one-shots |
| `Decay` | fall to zero after Hold (Trigger) or after Note Off (Gate) | time | |
| `Transpose` | pitch | -48 to 48 st | 0 |
| `Detune` | fine pitch | -50 to 50 ct | 0 |
| `Filter On` | filter on/off | Off, On | Off |
| `Filter Type` | 12 dB low-pass, 24 dB low-pass, 24 dB high-pass, peak (manual names; API item spelling UNCONFIRMED) | | |
| `Filter Freq` | cutoff / peak frequency | Hz | |
| `Filter Res` | resonance (LP/HP); the peak's gain control has another name (UNCONFIRMED) | | |
| `FX On` | playback effect on/off | Off, On | Off |
| `FX Type` | Stretch, Loop, Pitch Env, Punch, 8-Bit, FM, Ring Mod, Sub Osc, Noise (manual; API spelling UNCONFIRMED) | | |
| `Pitch Env Amt`, `Pitch Env Decay` | the Pitch Env effect's two controls (-100 to 100 %; decay time). Whether the other effects' two controls have their own names or reuse these slots: UNCONFIRMED | | |
| `Vel > Vol` | velocity to volume | % | 35-45 % |
| Mod Source (name UNCONFIRMED) | Velocity or Slide (MPE) | | Velocity |
| `Mod Dest` | Filter, Attack, Hold, Decay, FX1, FX2 (manual; API spelling UNCONFIRMED) | | |
| `Mod Amt` | modulation amount | | |
| `Pan` | pan | | C |
| `Volume` | output | -36 to 36 dB | |

Sub Osc's frequency runs 30-120 Hz. Effect pitch follows the played note and Transpose. Context menu: Enable
Per-Note Pitch Bend (on), Envelope Follows Pitch, Drum Sampler > Simpler.

## Recipes by role

### drums
A house kit in one rack, built from Marc's signature kit (`Samples/00 SIGNATURES`). Pads on GM notes so MIDI from
elsewhere lands right. Per pad, Simpler in 1-Shot.
- pads: kick `C1` (36), clap `D#1` (39), closed hat `F#1` (42), open hat `A#1` (46), shaker `A#3` (70), percs/congas on `C3`-`E3` (60-64)
- `….chains[<open hat>].choke_group`: `1`; `….chains[<closed hat>].choke_group`: `1`
- `"DRUMS / Drum Rack / <hat chain> / Simpler / Vol < Vel"`: `45 %`
- `"DRUMS / Drum Rack / <hat chain> / Simpler / Volume"`: `-12.0 dB`
- `"DRUMS / Drum Rack / <kick chain> / Simpler / Fade Out"`: `216 ms` (Simpler's `Fade Out` is confirmed; Silva's kick plays in 1-Shot)
- clap reverb: a return chain with Reverb (Dry/Wet `100 %`, Decay Time `3.02 s`, Predelay `2.50 ms`, Lo Cut and Hi Cut on), clap send `-12 dB`, other pads `-inf dB`
Why: Kolter-style hats (velocity 45 %, -12 dB), open hat cut by the closed hat, space only on the clap (Point Blank
Latch). Move the clap send and the hats' `Vol < Vel` first. Keep the kick on its own track if it must key a sidechain.

With Drum Sampler pads instead of Simpler (shown formats UNCONFIRMED):
- `Env Mode`: `Trigger`
- `Hold`: `inf` for kick and clap; hats `60 ms`, open hat `250 ms`
- `Decay`: hats `40 ms`
- `Vel > Vol`: `45 %`
- kick `FX On`: `On`, `FX Type`: `Pitch Env`, `Pitch Env Amt`: `15 %`, `Pitch Env Decay`: `40 ms`
Why: Hold/Decay shape the tail per hit; a small pitch envelope adds a click to a soft kick. Move `Hold` and
`Pitch Env Amt` first.

### build
Builds from the rack itself, automated over 8 or 16 bars into the drop.
- clap or snare roll pad: `"DRUMS / Drum Rack / <snare chain> / Simpler / Transpose"` automated `0 st` → `+12 st`
- clap send to the reverb return (`….chains[<clap>].mixer_device.sends[0]`): `-24 dB` → `-6 dB`
- or a `Macro` mapped to the return chain's Reverb Dry/Wet and an Auto Filter high-pass on the rack, automated `0` → `127`
- last bar before the drop: mute the kick pad (`….drum_pads[36].mute` = `1`) or end the kick notes, then everything on the one
Why: rising pitch and growing space make tension; the empty bar before the drop resets the ear (Rhodes Da Fonk:
the Drum Rack clip stops at bar 32, everything returns at bar 33). Automation through `live_automate` on chain
mixer sends needs those to be addressable; if not, map them to a macro and automate the macro. Move the send
range first.

## Pro settings seen

- Kolter Scratch Minimal 09:26 (underground-beats-kolter-minimal-funky-house-from-scratch-ableton-live C4 the hats come from a saved drum rack "HAT (SM).adg"; pads hold "SM SC Hat" and "SM SW Hat" samples; SM_SW_Hat_05 plays in Simpler 1-Shot, Gain 0.0 dB, Vol<Vel 45 %, Volume −12.0 dB). A drum rack per sound family, saved as a preset.
- Silva Bumpa 06:49–06:59 (musicradar-tech-silva-bumpa-delivers-a-uk-garage-masterclass-as-he-breaks C8 a "classic 909 kind of hit": Drum Rack on the KICK track, pad PIV_DJK KICK_01, Simpler 1-Shot, Fade Out 216 ms, Volume −15.0 dB).
- Silva Bumpa 15:08–15:49 (musicradar-tech-silva-bumpa-delivers-a-uk-garage-masterclass-as-he-breaks C36 at mix time he adds a drum rack with a very poppy extra hi-hat and clap; the clap pad holds four layers, 0.0, −8.7, 0.0, 0.0 dB).
- Point Blank Latch 07:59–08:17 (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C11 reverb on some drums, like the clap, as a return chain inside the Drum Rack: Lo Cut and Hi Cut on, Spin on, Quality Eco, Size 100.00, Predelay 2.50 ms, Decay Time 3.02 s, Diffusion High 4.50 kHz 0.70, Chorus on, Density 60 %, Scale 40 %, Dry/Wet 100 %).
- Point Blank Latch 08:25–08:49 (pointblank-music-school-disclosure-latch-ableton-live-deconstruction-ffl C13 a Glue Compressor last on the Drums track after the Drum Rack: Threshold −10.2 dB, Makeup 0.00 dB, Range 70.0 dB, Dry/Wet 49 %, Ratio 4, Clip Soft).
- Disclosure Hangs 5/9/25 29:24–29:37 (musical-streams-disclosure-new-music-hanggggsss-5-9-25-twitch-stream C32 a Splice drum loop into a Drum Rack that chops it into slices, pads Slice 1 to Slice 16, re-arranged with MIDI). Also Kolter Dive 1 1:07:26–1:07:38.
- Baker Street Wisdom 14:06 (syntho-josh-baker-street-wisdom-full-track-breakdown C42 a Drum Rack "74 HH2" with a sliced loop, pads Slice 17–32; the slice's Simpler in Classic, Preserve Transients, warped as 2 Beats, Volume −16.9 dB; rack macros Attack 0.10 ms, Decay 600 ms, Sustain −0.3 dB, Release 52.2 ms; Loop Length 90.0 %, X-Fade/Snap 50.8 %).
- Baker Twenty Minutes 14:41 (syntho-making-a-track-in-20-minutes-josh-baker C35 the PERCS track is a Drum Rack, pads RIM01 and SHAKER03, followed by the Echo preset "Climbing Flange", Dry/Wet 26 %).
- Kolter Gangster 02:04–02:35 (kolter-track-breakdown-kolter-gangster-boogie C3 he made the drums from Ableton's own Drum Rack kits (.adg presets in the browser)). Also Kolter Limitation 01:17–01:54, Kolter Dive 3 1:47:33–1:47:40.
- DOJO TouchMe 07:36–07:57 (dojo-music-i-turned-a-classic-rui-da-silva-s-touch-me-into-a-modern C9 pads Tambourines, Claps 1/2, Snares 1/2, Open Hats 1, Closed Hats 1 each hold an Instrument Rack of up to 127 samples, chosen by a "Sample Selector" macro on chain-select zones 0–127). A sample browser inside a pad.
- Rhodes Da Fonk 05:37 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C23 a Compressor keyed from the Drum Rack track, "2-Drum Rack", Post FX: Ratio 4.49:1, Attack 5.00 ms, Release 20.0 ms, Thresh −19.2 dB, RMS). The whole rack keys it, not only the kick.
- Rhodes Da Fonk 00:13–02:54 (rhodes-studio-in-english-house-mochakk-da-fonk-remake-ableton-live C4 the bass stops at bar 25; the Drum Rack clip stops at bar 32, so bar 32 has no drums; at bar 33 drums and bass return and the Top clips begin). Mochakk-style: empty the last bar, everything back on the one.
- Remake LP Rhythm How Ya Feelin T6–T14 (als-l-p-rhythm-how-ya-feelin-extended-mix-ableton-remake C28 a parallel reverb rack on drum tracks, dry chain plus reverb chain, the return EQ'd with +9.55 dB high shelf from 1.32 kHz, per-part WET macro: clap 101.6, shaker and bongos 82.6, percs 86, Hat1 55.3, open hat 40.4; Reverb DecayTime 1200, PreDelay 0.5, RoomSize 100). Transferable to Drum Rack sends: clap most, open hat least.
- Remake ANOTR Out Of My Head T2, T14 (als-anotr-out-of-my-head-extended-mix-ableton-remake C30 the drum reverb is a rack chain ducked by the kick: Compressor keyed by the kick, Threshold 0.384, Ratio 5.25, Release 30.7; high-passed at 194 Hz, +7.56 dB at 791 Hz, low-pass 2.11 kHz; dry drums not ducked). Transferable: put a kick-keyed Compressor on the Drum Rack's reverb return chain.
- Remake Franky Marido Dansa (als-franky-rizardo-marido-dansa-extended-mix-ableton-remake C1 19 Simplers, one drum per track, no Drum Rack; Volume −12 dB, velocity to volume 0.35, decay 600 ms on every Simpler, i.e. Simpler defaults). Same in Remake LP Rhythm How Ya Feelin T2–T21 (C1), Remake Stussy Side to Side T3–T20 (C1), Remake Supernova Close My Eyes (C2, twelve Simplers plus a two-pad Drum Rack for the congas).

## Pitfalls

- **Pad swaps move notes.** Dragging pad onto pad swaps note mappings; existing MIDI clips then trigger other sounds.
- **"All Notes" in Receive** disables Play and Choke for that chain.
- **Choke is per chain**, and only chains in the same group choke each other. An open hat that never stops: check both
  hats have the same group and neither is on None.
- **Chain mixer, sends, return chains, choke and notes are not `live_set` targets.** Use `live_lom` paths (table above).
  `in_note`, `insert_chain` and `insert_device` need Live 12.3; on an older Live they are missing.
- **Name resolution:** in `"Track / Drum Rack / X"` the MCP tries a rack parameter named X before a chain named X. A
  macro renamed "Kick" hides the chain "Kick". Name macros by job ("Clap Verb"), not by pad.
- **Nested Drum Racks** have no `drum_pads` (empty list). Only the top-level rack's pads are addressable that way.
- **Sends are post-fader.** Turning a chain down also turns its reverb down.
- **Return chains output to the rack's main out by default.** Set "Audio To" to the Set's returns only if you mean it.
- **A sidechain keyed from the Drum Rack track hears every pad.** For a kick-only key, put the kick on its own track
  (this project's convention) or choose the kick chain as the source if Live lists rack chains in the sidechain
  chooser (UNCONFIRMED).
- **Simpler vs Drum Sampler:** check which a pad holds before setting `Decay`: Simpler's `Ve Decay` vs Drum Sampler's
  `Decay`, Simpler's `Vol < Vel` vs Drum Sampler's `Vel > Vol`. Same job, different names.
- **Drum Sampler `Hold`** is disabled in Gate mode. In Trigger mode a short Hold cuts the sample regardless of note length.
- **Drum Sampler `Pitch Env Amt`/`Pitch Env Decay`** only act when `FX On` is On and `FX Type` is Pitch Env.
- **Live's note names:** C3 = MIDI 60, C1 = 36. A pad "C1" is the GM kick note.
- **CPU:** every pad is its own instrument; 30 Simplers with long tails add up. Drum Sampler is light.
- Saved drum racks (.adg) can be big: this project quarantined `dj produce keep` racks after one blew Live up
  (macwhite memory, 26.11). Never `live_load` an unopened kept rack.

## Sources

- Live 12 Reference Manual, 25 Instrument, Drum and Effect Racks: https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/
  (#drum-racks 25.6, #pad-view 25.6.1, #macro-controls 25.7, #chain-select-zones 25.5.4).
- Live 12 Reference Manual, 31.4 Drum Sampler: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#drum-sampler
  (31.4.5: Save as Default Pad); Slice to Drum Rack in 31.11 Simpler.
- Max Live Object Model: https://docs.cycling74.com/apiref/lom/rackdevice/ , …/drumchain/ (in_note 12.3+), …/chain/ ,
  …/chainmixerdevice/ , …/drumpad/ .
- Parameter names: `_sources/live12_params.json` → `DrumGroupDevice.banks`, `DrumCell.banks` (no `read` for either).
- The MCP's path resolver: `AbletonMCP_Remote_Script/handlers/lom.py::target` (chains walked by name, parameters
  tried first, by-kind device fallback).
- Project lessons: `dj learn find "Drum Rack"`, `"Drum Rack choke"`, `"Drum Rack return chain"`, `"Simpler drum rack pad"`,
  `"drum rack choke hat"` (macwhite repo, 29.11.2026).
