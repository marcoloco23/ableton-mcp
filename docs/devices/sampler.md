# Sampler
Class: `MultiSampler` · instrument · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#sampler (31.10 Sampler)

## What it is for

Sampler is Live's multisample instrument. It does what Simpler does and adds: many samples in one device, mapped by
key, velocity and a "sample select" value; round robin; sustain and release loops; a filter envelope, a pitch envelope,
an aux envelope and three LFOs; a modulation oscillator (FM or AM on the sample); a waveshaper; a MIDI modulation tab.

Use it for:
- a played instrument from a multisample (keys, Rhodes, strings: one sample every few keys, so it sounds natural);
- one sample with deeper modulation than Simpler allows (three LFOs, looping envelopes, sustain loop for an endless pad);
- chops of one record spread over the keyboard, each on its own key (Disclosure puts them "at the bottom of the keyboard");
- round-robin layers so a repeated hit does not sound like a machine gun.

Use Simpler instead when the sample must follow the tempo (Simpler warps; Sampler does not) or when you want slicing.
Use a Drum Rack for drums.

What the API can and cannot reach (important for this MCP):
- `banks` gives 64 confirmed parameter names (below). There is no `read` entry for Sampler in `live12_params.json`,
  so **no shown value format is confirmed for Sampler**. The formats in the recipes follow Simpler's confirmed read
  (same naming family: `Ve`, `Fe`, `Pe`, `L`). Read the device with `live_track` once and copy its formats.
- The Max Live Object Model has a `SimplerDevice` class but no Sampler class. The sample-layer settings (zones, Root
  Key, Sample Start/End, Sustain Mode, Loop Start/End, Release Mode, Round Robin) are most likely **not exposed** as
  parameters. UNCONFIRMED: check `live_track` on a Sampler. If they are missing, zone and loop work is a UI job for
  Marc, and the assistant sets only the parameters below.

## Controls

Names in the API name column are from `banks` unless marked (name UNCONFIRMED). For the unconfirmed ones the
Simpler name is given where Simpler has the same control, as the most likely spelling.

### Zone tab (per sample layer; UI)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Key zone (name UNCONFIRMED; likely not a parameter) | MIDI notes a sample plays on; edges can fade over semitones (Lin or Pow fades) | one key up to the full 127; editor C-2 to G8 | new samples cover the full range |
| Velocity zone (name UNCONFIRMED; likely not a parameter) | Note On velocities a sample answers | 1-127 | full |
| Sample Select zone (name UNCONFIRMED) | data filter like a Rack's Chain Select: only layers whose zone overlaps the selector can trigger | editor 0-127 | 0-0 |
| Sample selector (name UNCONFIRMED; Simpler has `Sample Selector`, raw 0..127) | the value tested against Sample Select zones; changing it does not switch a note already playing | 0-127 | 0 |
| Auto Select (UI) | selects the layers that play the incoming note | on/off | |
| Round Robin, RR (UI) | each new note plays the next layer of those sharing the key zone | Forward, Backward, Other (random, never same twice), Random | off |
| Reset Interval (UI) | when the round-robin cycle restarts (e.g. 1 bar) | chooser, items UNCONFIRMED | |
| Key Zone Shift, "Zn Shft" (name UNCONFIRMED) | shifts which zone is chosen, not the pitch: other samples play at the played pitch | semitones | 0 |

Layer list context menu (UI): Distribute Ranges Equally (over C-2 to G8), Distribute Ranges Around Root Key,
Normalize Volume, Normalize Pan, sorting.

### Sample tab (per layer unless noted)

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Reverse (name UNCONFIRMED) | global, modulatable: plays from Sample End backwards | on/off | Off |
| Snap (name UNCONFIRMED; Simpler `Snap`) | snaps start/end/loop points to zero crossings (left channel) | Off, On | On |
| Root Key (name UNCONFIRMED) | the note at which the sample plays at its own pitch | note | C3 is the usual default (UNCONFIRMED) |
| Detune, per layer (name UNCONFIRMED) | sample tuning | ±50 cents | 0 ct |
| Volume, per layer (name UNCONFIRMED) | layer level | full attenuation to +24 dB | 0 dB |
| Pan, per layer (name UNCONFIRMED) | layer pan | L-R | C |
| Sample Start / Sample End (names UNCONFIRMED) | playback region, in samples or m:s:ms | | whole file |
| Sustain Mode (name UNCONFIRMED) | loop while the note is held | No Sustain Loop, Sustain Loop Enabled, Back-and-Forth Sustain Loop Enabled | No Sustain Loop |
| Link (name UNCONFIRMED) | Sample Start = Loop Start | on/off | off |
| Loop Start / Loop End (names UNCONFIRMED) | sustain loop, in samples | | |
| Release Mode (name UNCONFIRMED) | only with a sustain loop: off (release stays in the loop), Release Enabled (plays on to Sample End), Release Loop Enabled, Back-and-Forth Release Loop Enabled | 4 options | off |
| Release Loop (name UNCONFIRMED) | start of the release loop; it ends at Sample End | | |
| Crossfade (name UNCONFIRMED) | loop crossfade against clicks; constant power unless the title-bar option is off | | small |
| Loop Detune (name UNCONFIRMED) | retunes the loop region to match the rest (short loops drift in pitch) | cents | 0 |
| Interpol (name UNCONFIRMED) | global transposition quality | Normal, Good, Best | Normal (Good/Best cost much CPU) |
| RAM (name UNCONFIRMED) | loads the whole multisample into RAM | on/off | off |

### Pitch/Osc tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| `O Mode` | modulation oscillator mode: FM or AM on the sample; it is never heard itself. Whether "off" is an item: UNCONFIRMED | FM, AM (spelling and order UNCONFIRMED) | off |
| Osc Type (name UNCONFIRMED) | modulator waveform | 21 waveforms | |
| `O Volume` | modulation depth | | low |
| Osc Vol < Vel (name UNCONFIRMED) | velocity to modulation depth | | |
| Osc Fixed / Freq / Multi (names UNCONFIRMED) | fixed modulator frequency instead of following the key | | Fixed off |
| `O Coarse` | modulator ratio (Fixed off) | 0.125-48 | 1 |
| `O Fine` | modulator fine tune (Fixed off) | 0-1000 | 0 |
| `Oe Attack`, `Oe Decay`, `Oe Sustain`, `Oe Release` | the modulator's own envelope (also Initial, Peak, End, Loop: names UNCONFIRMED) | times / levels | |
| `Transpose` | global transpose | semitones (Simpler: -48..48 st) | 0 st |
| Detune, global (name UNCONFIRMED; Simpler `Detune`) | global detune | cents | 0 ct |
| `Spread` | two detuned voices per note; doubles CPU | Simpler shows % (0-100) | 0 % |
| `Pe < Env` | pitch envelope depth | semitones (Simpler: -48..48 st) | 0 st |
| `Pe Attack`, `Pe Peak`, `Pe Decay`, `Pe Sustain`, `Pe Release` | pitch envelope stages (Initial, End, slopes, Loop: names UNCONFIRMED; Simpler `Pe Init`, `Pe End`, `Pe Mode`) | | |
| Glide (name UNCONFIRMED; Simpler `Glide Mode`) | Glide = mono glide, Portamento = polyphonic | Off, Glide, Portamento (order UNCONFIRMED) | Off |
| Glide Time (name UNCONFIRMED; Simpler `Glide Time`) | glide length | ms | 50 ms |

### Filter/Global tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Filter on (name UNCONFIRMED; Simpler `F On`) | filter on/off | Off, On | |
| `Filter Type` | filter type | Lowpass, Highpass, Bandpass, Notch, Morph (as Simpler's confirmed items; Sampler order UNCONFIRMED) | Lowpass |
| Filter slope (name UNCONFIRMED; Simpler `Filter Slope`) | 12 or 24 dB | Simpler items `12 dB`, `24 dB` | 24 dB |
| Filter circuit (names UNCONFIRMED; Simpler `Filter Circuit - LP/HP`, `Filter Circuit - BP/NO/Morph`) | Clean, OSR (all types); MS2, SMP, PRD (LP/HP only) | | Clean |
| `Filter Freq` | cutoff | Simpler shows Hz/kHz up to 22.0 kHz | |
| `Filter Res` | resonance | Simpler shows %; raw 0..1.25 | 0-25 % |
| `Filter Morph` | Morph type only: LP → BP → HP → notch → LP | Simpler shows "0 lp/bp" | |
| Filter Drive (name UNCONFIRMED; Simpler `Filter Drive`, 0-24 dB) | drive before the filter; only for LP/HP/BP with a non-Clean circuit | dB | 0 dB |
| `Filt < Vel` | velocity to cutoff | % | 0-30 % |
| `Filt < Key` | key tracking of cutoff | % | |
| `Fe < Env` | filter envelope depth. **Zero = the filter envelope does nothing** | Simpler: -72..72, shown as a bare number | 0 |
| F. Env on (name UNCONFIRMED; Simpler `Fe On`) | filter envelope on/off | Off, On | |
| `Fe Attack`, `Fe Peak`, `Fe Decay`, `Fe Sustain`, `Fe Release`, `Fe End` | filter envelope stages | times / levels | Decay 150-600 ms |
| `Fe Mode` | filter envelope loop mode | Simpler: None, Loop, Beat, Sync, Trigger (Sampler items UNCONFIRMED) | None |
| `Fe Loop` | loop time in Loop/Trigger, rate in Beat/Sync (shown values UNCONFIRMED) | | |
| Shaper on, Shaper type (names UNCONFIRMED) | waveshaper before or after the filter (arrow button) | Soft, Hard, Sine, 4bit | off |
| `Shaper Amt` | waveshaper amount | | |
| `Volume` | global volume | Simpler: -36..36 dB | -12 dB (Simpler default seen in many sets) |
| `Vol < Vel` | velocity to volume | % | 35-45 % |
| `Ve Attack`, `Ve Decay`, `Ve Sustain`, `Ve Release` | volume envelope (ADSR; Initial, Peak, slopes: names UNCONFIRMED) | Simpler: ms/s; Sustain in dB | 0 ms / 600 ms / 0.0 dB / 50 ms (Simpler defaults) |
| `Ve R < Vel` | release velocity to release time | % | 0 % |
| Ve loop mode (name UNCONFIRMED; Simpler `Ve Mode`) | None, Loop, Beat, Sync, Trigger (Simpler's confirmed items). Trigger ignores Note Off | | None |
| Ve loop time / repeat (name UNCONFIRMED; Simpler `Ve Loop`, `Ve Retrig`) | Loop/Trigger: time back to Initial; Beat/Sync: repeat rate | | |
| `Time` | in the Volume bank; most likely the Global Time that scales all envelopes (the manual's "Time"); it could be the volume loop time. UNCONFIRMED which | | 0 % |
| Pan, Pan < Rnd (names UNCONFIRMED; Simpler `Pan`, `Pan < Rnd`) | global pan, random pan per note | | C, 0 % |
| Time < Key (name UNCONFIRMED) | envelope times follow pitch | | 0 |
| Voices (name UNCONFIRMED) | polyphony | up to 32 | 8-12 |
| Retrigger, R (name UNCONFIRMED) | a repeated note retriggers its voice instead of stacking; saves CPU | on/off | off; On for fast repeats with long release |

### Modulation tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| Aux envelope (names UNCONFIRMED) | loopable envelope to 29 destinations, slots A and B with amounts | | |
| `L 1 On`, `L 2 On`, `L 3 On` | LFO on. **Every LFO control does nothing until its On is On** | Off, On | Off |
| `L 1 Wave`, `L 2 Wave`, `L 3 Wave` | Sine, Square, Triangle, Sawtooth Down, Sawtooth Up, Sample and Hold (manual names; API items UNCONFIRMED, Simpler's are `Sine, Square, Triangle, Saw Down, Saw Up, Random`) | | Sine |
| `L 1 Sync`, `L 2 Sync`, `L 3 Sync` | free (Hz) or tempo synced | Simpler items `Free`, `Sync` | |
| `L 1 Sync Rate`, `L 2 Sync Rate`, `L 3 Sync Rate` | synced rate, 64th notes to 8 bars. Simpler's is not quantized (raw 0..21); pass the shown text, e.g. `1/16` | | 1/4 |
| LFO rate in Hz (name UNCONFIRMED; Simpler `L Rate`) | 0.01-30 Hz | | |
| LFO Attack, Retrig (names UNCONFIRMED; Simpler `L Attack`, `L Retrig`) | fade-in; restart phase per note | | |
| `L 2 Offset`, `L 3 Offset` | start phase | Simpler: 0-360° | 0° |
| `L 2 R < Key`, `L 3 R < Key` | rate follows key | % | 0 % |
| `L 2 St Mode`, `L 3 St Mode` | stereo mode: Phase or Spin (items UNCONFIRMED) | | |
| `L 2 Spin`, `L 3 Spin` | in Spin, right channel runs up to 50 % faster | | |
| L 2/L 3 Phase (names UNCONFIRMED) | in Phase mode, right-channel offset | | |
| `Vol < LFO` | LFO 1 to volume | 0-100 scale | 0 |
| `Pan < LFO` | LFO 1 to pan | 0-100 scale | 0 |
| `Filt < LFO` | LFO 1 to cutoff | **0-24 scale** | 0 |
| `Pitch < LFO` | LFO 1 to pitch (vibrato) | 0-100 scale | 0 |
| LFO 2/3 destinations A/B and amounts (names UNCONFIRMED) | routing slots | | |

### MIDI tab

| API name | What it does | Range / values | Start at |
|---|---|---|---|
| per source Destination A/B, Amount A/B (names UNCONFIRMED) | Key, Velocity, Release Velocity, Aftertouch, Mod Wheel, Foot Controller, Pitch Bend, each to two destinations (e.g. Velocity to Loop Length) | amounts | |
| Pitch Bend Range (name UNCONFIRMED) | bend range | 0-24 semitones | 2 |

### What happens on load

- Live's browser presets for Sampler are under Sampler in the browser; third-party multisamples (REX in Standard and
  Suite, ACID Loops, Soundtrack Loops) dragged into a Set are imported to User Library/Sampler/Imports. Some become an
  Instrument Rack holding several Samplers.
- A sample dropped into Sampler covers the full key range at its root key. Notes above or below the root key play
  faster or slower and higher or lower (no warping).
- Dropping several samples at once: how Live lays them out (stacked or spread) is UNCONFIRMED. Check in the Zone tab.
- The device title becomes the name of the top sample layer ("Show Preset Name" in the title bar menu). So the API
  device name is usually the sample's name, not "Sampler".
- Title bar menu: "Sampler -> Simpler" converts; Simpler has "Simpler -> Sampler" the other way (general Live knowledge).

## Recipes by role

Shown formats follow Simpler's confirmed read; Sampler's are UNCONFIRMED. If Live refuses a text, read the
parameter with `live_track` and copy what it shows.

### stab
One chord hit (a resampled chord or a one-shot), played short. The filter envelope gives the bite.
- `Ve Attack`: `0.00 ms`
- `Ve Decay`: `300 ms`
- `Ve Sustain`: `-inf dB` (if refused, pass the raw `0`)
- `Ve Release`: `120 ms`
- `Filter Type`: `Lowpass`
- `Filter Freq`: `2.50 kHz`
- `Filter Res`: `20 %`
- `Fe < Env`: `24`
- `Fe Decay`: `180 ms`
- `Vol < Vel`: `40 %`
- `Volume`: `-12.0 dB`
Why: short, bright on the hit, darker right after; velocity gives accents. Move `Fe Decay` and `Filter Freq` first;
shorter `Ve Release` = more staccato (TAL-Sampler stab note, below).

### pad
One sustained sample (or a held chord) looped for an endless pad, slow filter movement.
- `Ve Attack`: `400 ms`
- `Ve Decay`: `2.00 s`
- `Ve Sustain`: `-3.0 dB`
- `Ve Release`: `1.50 s`
- `Filter Type`: `Lowpass`
- `Filter Freq`: `1.80 kHz`
- `Filter Res`: `10 %`
- `L 1 On`: `On`
- `L 1 Wave`: `Sine` (item spelling UNCONFIRMED)
- `L 1 Sync`: `Sync`
- `L 1 Sync Rate`: `1/1` (spelling of the bar steps UNCONFIRMED: read the steps first)
- `Filt < LFO`: `3`
- `Spread`: `20 %`
Why: slow attack, long release, a filter that breathes once a bar. Needs Sustain Mode "Sustain Loop Enabled" (or
Back-and-Forth) on the layer so the sample does not run out; that is set in the UI (UNCONFIRMED via API).
Move `Ve Attack` and `Filter Freq` first.

### chord-chop
Chops of one record on separate keys (Disclosure: zones at the bottom of the keyboard). The zone mapping is UI work;
these are the voice settings.
- `Ve Attack`: `0.00 ms`
- `Ve Decay`: `600 ms`
- `Ve Sustain`: `0.0 dB`
- `Ve Release`: `40.0 ms`
- `Filter Freq`: `22.0 kHz`
- `Vol < Vel`: `30 %`
- `Volume`: `-12.0 dB`
Why: each chop plays as cut, short release keeps chops from smearing into each other. Use Snap On and a small loop
crossfade against clicks. If the chops must stay at tempo or you need them sliced fast, use Simpler in Slice mode or
Slice to Drum Rack instead. Move `Ve Release` first.

### lead
A single-sample lead (a played one-shot, a pluck) with vibrato that comes in late.
- `Ve Attack`: `5.00 ms`
- `Ve Release`: `200 ms`
- `L 1 On`: `On`
- `L 1 Wave`: `Sine`
- `L 1 Sync`: `Free`
- `Pitch < LFO`: `3`
- `L 1 Attack` (name UNCONFIRMED; Simpler's is `L Attack`): `300 ms`
- `Glide Mode` (name UNCONFIRMED; Simpler's name): `Glide`
- `Glide Time` (name UNCONFIRMED; Simpler's name): `60.0 ms`
- `Voices` (name UNCONFIRMED): `1`
Why: mono glide between overlapping notes, a little delayed vibrato. Move `Pitch < LFO` first; keep it small.

### bass-top
The mid layer of a bass over a separate sub (transferable from Summit's saw one-shot in Simpler, below).
- `Ve Attack`: `1.24 ms`
- `Ve Sustain`: `0.0 dB`
- `Ve Release`: `100 ms`
- `Volume`: `-12.0 dB`
- `Filter Type`: `Lowpass`
- `Filter Freq`: `900 Hz`
- `Fe < Env`: `18`
- `Fe Decay`: `150 ms`
Why: a saw one-shot across several notes, the filter envelope plucks it. High-pass it on the track (EQ Eight) so the
sub owns the lows. Move `Filter Freq` and `Fe Decay` first.

### texture
A noise, vinyl, foley or field sample turned into moving background.
- `L 2 On`: `On`
- `L 2 Wave`: `S&H` (item spelling UNCONFIRMED: the manual calls it Sample and Hold; read the items first)
- `L 2 St Mode`: `Spin` (item spelling UNCONFIRMED)
- `L 2 Spin`: `20 %` (shown format UNCONFIRMED)
- `L 1 On`: `On`
- `L 1 Sync`: `Sync`
- `L 1 Sync Rate`: `1/2`
- `Pan < LFO`: `30`
- `Filt < LFO`: `4`
- `O Mode`: `AM` (item spelling UNCONFIRMED)
- `O Volume`: `10 %` (shown format UNCONFIRMED)
- `Volume`: `-20.0 dB`
Why: random stereo and filter movement keep a static loop alive; AM adds slow tremolo. Sits low under the music.
Move `Filt < LFO` and the level first.

### vocal
One word or vowel per key (Sampler repitches, so formants move: higher = smaller voice). For a phrase that must
stay at tempo use Simpler with Warp, not Sampler.
- `Ve Attack`: `5.00 ms`
- `Ve Release`: `150 ms`
- `Filter Type`: `Highpass`
- `Filter Freq`: `150 Hz`
- `Vol < Vel`: `30 %`
- `Voices` (name UNCONFIRMED): `1`
- `Retrigger` (name UNCONFIRMED): `On`
Why: no click, no low rumble, one voice at a time so chops cut each other like a hand on a sampler. Move `Ve Release`
and `Transpose` first.

## Pro settings seen

Ableton Sampler itself:
- Producer Notes You & Me 07:45–08:19 (producer-notes-by-fran-ois-tutorial-flume-disclosure-you-me-flume-remix-ableton-live-9 C23 an Instrument Rack holding two Operators and a Sampler, "Gardening Fork 2"; rack macros Metal −36.0 dB, Wood −40 dB, Phaser 100 %, Delay 31 %; then Ping Pong Delay and a Compressor keyed from "SC", Ratio 2.00:1, Attack 2.00 ms, Release 50.0 ms). Sampler as one layer of a Rhodes, under a rack's macros.
- DOJO Stock 11:50–12:20 (dojo-music-i-made-a-club-track-with-only-ableton-stock-plugins C27 the stock "Vintage Sampler Noise Pad" sounds "horrible in the preview" and "bang on" once it plays the melody). Judge a pad preset with the real notes, not the browser preview.
- Kolter Dive 2 1:12:03 (lessons-in-live-kolter-interview-ableton-project-breakdown-dive-in-live-part2 C14 the BASSLINE is a sampler instrument, Simpler or Sampler UNCONFIRMED, → Drum Buss → Auto Filter → Compressor with sidechain from KICK).

Transferable from other samplers (not Ableton's Sampler; labelled as such):
- Web Stab Keys Pad C15 (web-stab-keys-pad C15 a resampled chord gets its envelope in the sampler, TAL-Sampler: Attack .10, Decay .30, Sustain .90, Release .50, cutoff 15 kHz; shorter Release for a more staccato stab).
- Disclosure Production Time 10:20–12:10 (musical-streams-disclosure-production-time-twitch-stream-part1 C13 a Splice organ stab chord in Logic's Quick Sampler, root key C3, played as short hits mostly on C3 and a few on one lower note; Time Quantize 1/16). A stab is often one chord sample on one or two keys.
- Disclosure Blue World 08:33–08:58 (disclosure-how-i-wrote-blue-world-with-mac-miller-guy-disclosure C21 the chops are mapped to the bottom of the keyboard, key range C-2 to G8, zones at the low end).
- RPM Workshop 2 05:02–05:41 (repopulate-mars-rpm-free-production-workshop-2-lee-foss-john-summit-latmun C8 Summit threw a saw one-shot into the sampler for a bass, played on several notes; the device with Sample and Controls tabs, so Simpler: Attack 1.24 ms, Sustain 0.0 dB, Release 100.0 ms, Volume −12.0 dB).
- DOJO TouchMe 07:36–07:57 (dojo-music-i-turned-a-classic-rui-da-silva-s-touch-me-into-a-modern C9 each drum pad holds an Instrument Rack of up to 127 samples chosen by a "Sample Selector" macro on chain-select zones 0–127). Same idea as Sampler's Sample Select zones.
- Disclosure NFT 35:52 (musical-streams-disclosure-creating-the-first-ever-disclosure-n-f-t-live-part1 C25 Logic's Sampler with Velocity → Sample Select at +100 %). In Ableton's Sampler: velocity zones do this.

## Pitfalls

- **The device's name is the sample's name.** Sampler titles itself after the top layer. `"KEYS / Sampler / Filter Freq"`
  works only through the MCP's by-kind fallback, and only when the track has one Sampler. Read the track first.
- **No warping.** A loop or phrase in Sampler plays faster when played higher. For tempo-locked material use Simpler.
- **Zones, root key, sample start/end and loops are probably not API parameters** (UNCONFIRMED). Do not promise
  Marc a mapped multisample built through the API; ask him to map in the Zone tab, or use Simpler, Slice to Drum
  Rack, or an Instrument Rack with one Simpler per chain.
- **`Fe < Env` at 0 = no filter envelope.** The manual says the amount must be non-zero. Same for `Pe < Env`.
- **LFO sliders do nothing until the LFO is on.** `Filt < LFO`, `Pitch < LFO`, `Vol < LFO`, `Pan < LFO` need `L 1 On`.
- **`Filt < LFO` is on a 0-24 scale**, the other LFO 1 sliders on 0-100. A "50" on the filter is out of range.
- **Sync rates are probably not quantized** (Simpler's `L Sync Rate` raw 0..21 is not). Pass the shown text
  (`"1/16"`), never a bare number: a bare number is the raw index.
- **Envelope loop modes:** Trigger ignores Note Off (note length stops mattering); Loop, Beat and Sync restart the
  envelope while the note is held. A stab that "keeps pulsing" has a loop mode on.
- **`Time` in the Volume bank:** if it is the Global Time, it stretches every envelope at once. Leave it at its
  default unless you mean that. UNCONFIRMED which "Time" it is.
- **CPU:** `Spread` doubles voices; Interpolation Good/Best is expensive; Voices up to 32; Retrigger saves CPU on fast
  repeated notes with long releases. RAM mode on a big multisample can eat the machine's memory.
- **Sample Select does not switch a playing note.** Moving the selector only affects the next notes.
- **Round robin only cycles layers that share the same key zone.**
- **Normalize Volume in the layer menu moves `Volume`.** Re-check the level after using it.
- Live's note naming: C3 = MIDI 60. A "C1" in Live is MIDI 36.

## Sources

- Live 12 Reference Manual, 31.10 Sampler: https://www.ableton.com/en/live-manual/12/live-instrument-reference/#sampler
  (sections 31.10.5 The Zone Tab, 31.10.6 The Sample Tab, 31.10.7 The Pitch/Osc Tab, 31.10.8 The Filter/Global Tab,
  31.10.9 The Modulation Tab, 31.10.10 The MIDI Tab, 31.10.11 Importing Third-Party Multisamples).
- Parameter names: `_sources/live12_params.json` → `MultiSampler.banks` (no `read`); Simpler's `read` for analogous
  spellings and shown formats.
- Max Live Object Model reference (no Sampler class; SimplerDevice exists): https://docs.cycling74.com/apiref/lom/
- Project lessons: `dj learn find Sampler`, `"Ableton Sampler"`, `"Instrument Rack Sampler"` (macwhite repo, 29.11.2026).
