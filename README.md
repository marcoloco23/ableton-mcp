# AbletonMCP - Ableton Live Model Context Protocol Integration
[![smithery badge](https://smithery.ai/badge/@ahujasid/ableton-mcp)](https://smithery.ai/server/@ahujasid/ableton-mcp)

AbletonMCP connects Ableton Live to Claude AI through the Model Context Protocol (MCP), allowing Claude to directly interact with and control Ableton Live. This integration enables prompt-assisted music production, track creation, and Live session manipulation.

### Join the Community

Give feedback, get inspired, and build on top of the MCP: [Discord](https://discord.gg/3ZrMyGKnaU). Made by [Siddharth](https://x.com/sidahuj)

## Features

- **Two-way communication**: Connect Claude AI to Ableton Live through a socket-based server
- **Track manipulation**: Create, modify, and manipulate MIDI and audio tracks
- **Instrument and effect selection**: Claude can access and load the right instruments, effects and sounds from Ableton's library
- **Clip creation**: Create and edit MIDI clips with notes
- **Session control**: Start and stop playback, fire clips, and control transport

## Components

The system consists of two main components:

1. **Ableton Remote Script** (`Ableton_Remote_Script/__init__.py`): A MIDI Remote Script for Ableton Live that creates a socket server to receive and execute commands
2. **MCP Server** (`server.py`): A Python server that implements the Model Context Protocol and connects to the Ableton Remote Script

## Installation

### Installing via Smithery

To install Ableton Live Integration for Claude Desktop automatically via [Smithery](https://smithery.ai/server/@ahujasid/ableton-mcp):

```bash
npx -y @smithery/cli install @ahujasid/ableton-mcp --client claude
```

### Prerequisites

- Ableton Live 10 or newer
- Python 3.8 or newer
- [uv package manager](https://astral.sh/uv)

If you're on Mac, please install uv as:
```
brew install uv
```

Otherwise, install from [uv's official website][https://docs.astral.sh/uv/getting-started/installation/]

⚠️ Do not proceed before installing UV

### Claude for Desktop Integration

[Follow along with the setup instructions video](https://youtu.be/iJWJqyVuPS8)

1. Go to Claude > Settings > Developer > Edit Config > claude_desktop_config.json to include the following:

```json
{
    "mcpServers": {
        "AbletonMCP": {
            "command": "uvx",
            "args": [
                "ableton-mcp"
            ]
        }
    }
}
```

### Cursor Integration

Run ableton-mcp without installing it permanently through uvx. Go to Cursor Settings > MCP and paste this as a command:

```
uvx ableton-mcp
```

⚠️ Only run one instance of the MCP server (either on Cursor or Claude Desktop), not both

### Installing the Ableton Remote Script

[Follow along with the setup instructions video](https://youtu.be/iJWJqyVuPS8)

1. Download the `AbletonMCP_Remote_Script/__init__.py` file from this repo

2. Copy the folder to Ableton's MIDI Remote Scripts directory. Different OS and versions have different locations. **One of these should work, you might have to look**:

   **For macOS:**
   - Method 1: Go to Applications > Right-click on Ableton Live app → Show Package Contents → Navigate to:
     `Contents/App-Resources/MIDI Remote Scripts/`
   - Method 2: If it's not there in the first method, use the direct path (replace XX with your version number):
     `/Users/[Username]/Library/Preferences/Ableton/Live XX/User Remote Scripts`
   
   **For Windows:**
   - Method 1:
     C:\Users\[Username]\AppData\Roaming\Ableton\Live x.x.x\Preferences\User Remote Scripts 
   - Method 2:
     `C:\ProgramData\Ableton\Live XX\Resources\MIDI Remote Scripts\`
   - Method 3:
     `C:\Program Files\Ableton\Live XX\Resources\MIDI Remote Scripts\`
   *Note: Replace XX with your Ableton version number (e.g., 10, 11, 12)*

4. Create a folder called 'AbletonMCP' in the Remote Scripts directory and paste the downloaded '\_\_init\_\_.py' file

3. Launch Ableton Live

4. Go to Settings/Preferences → Link, Tempo & MIDI

5. In the Control Surface dropdown, select "AbletonMCP"

6. Set Input and Output to "None"

## Usage

### Starting the Connection

1. Ensure the Ableton Remote Script is loaded in Ableton Live
2. Make sure the MCP server is configured in Claude Desktop or Cursor
3. The connection should be established automatically when you interact with Claude

### Using with Claude

Once the config file has been set on Claude, and the remote script is running in Ableton, you will see a hammer icon with tools for the Ableton MCP.

## Tools

The `live_*` tools, each a whole job in one round trip (`MCP_Server/tools/live.py`; each runs
inside Live as the socket command of the same name, `AbletonMCP_Remote_Script/handlers/live.py`).
The conventions are stated once, in the server's instructions:

- **Named, never numbered.** A target is `"Track / Device / Param"` (`"BASS MID / EQ Eight / 1 Frequency A"`)
  or `"Track / <setting>"` (`volume`, `pan`, `send A` or `send A-Reverb`, `mute`, `solo`, `arm`, `output`,
  `output channel`, `input`, `input channel`, `monitor`). Racks: `"DRUMS / Drum Rack / Kick / Simpler / Decay"`.
  The master is `Master`. A name matches exactly, then ignoring case; `"EQ Eight#2"` picks the second of two.
  A miss lists the names there are and the close ones.
- **Bars are 1-based and song-absolute**, ranges inclusive (`"49-52"`); a span off the bar lines shows positions, 2 decimals, end exclusive (`"97-97.07"`). Notes are
  `[bar, beat, pitch, length, velocity]`, beat 1 the downbeat, length in beats. A looped clip reads
  unrolled; writes go into its own notes, never its repeats.
- **Session view by scene**: name or number (1 is the top scene). With `scene=`, the notes tools read and
  write that slot's clip, bars counted from the clip's start.
- **Values are what Live shows**: `"-6 dB"`, `"-inf dB"`, `"110 Hz"`, `"25L"`, `"High Pass 48dB"`, `"On"`.

| Tool | Job |
|------|-----|
| `live_overview(response_format)` | The whole set: sections from the locators with what is heard in each, every track (group, flags, volume, output, devices, clip bars, `plays_via` when it plays another track through its input, detailed: `sounds`, the bars its notes or audio play), returns, master; a solo comes first as `warning` |
| `live_audit()` | Before any work, read-only: duplicate track names with their `#n` form, arrangement clips under a 16th, clips past the END locator and a missing START / END, leftover REC / CAND / BUILD LOOP tracks and CANDIDATES scenes, solo and mute, instruments loaded on tracks with no clip, and the sidechain map (Kickstart and every S/C On, by what keys it); a `grid` line names clips off the 16th grid, overlapping clips and gaps under a bar inside a section. `live_overview` carries the issue lines as `audit` and a one-line `heard` for the playhead's bar |
| `live_changes()` | What changed in the set since the last `live_overview` or `live_changes`, one plain line each (`"D Kick: sample KICK.wav → HOLD DA PHONE KICK.wav"`, `"D Hihat Closed 1: unmuted"`, `"track added: DRUM BUS"`, `"VINYL DRUMS: clip 'Vinyl' in GROOVE A removed"`): mute, solo, volume, output, devices, Simpler samples, group, Session clips per scene, arrangement clip counts, audio files, tracks added, removed or renamed, scenes, tempo, returns. Each read is stored as a small snapshot in `~/.config/ableton-mcp/snapshots/<set file name>.json` (`ABLETON_MCP_SNAPSHOTS` moves it); the first read of a set only stores. `live_overview` carries the lines first as `changed_since_last_read`. Read by the Remote Script's `live_snapshot` in one round trip; diffed in `MCP_Server/snapshot.py` |
| `live_seats(group)` | The seat map of a group (nested groups included) or the whole set: per track its role guessed from name and samples (kick, clap, snare, hat, open hat, perc, loop, bass, music, vocal, fx, bus), what it plays (Simpler samples, instrument or audio files), muted, the scenes it plays in, arrangement clips yes/no, output; flags: unmuted tracks of one role in one scene (info), dead seats (muted, no clip anywhere), empty seats (an instrument, no clip anywhere), names equal ignoring case. `live_overview`'s audit names dead seats and case collisions |
| `live_heard(bars, scene, tracks)` | What reaches the master, per track, for the playhead's bar, any bars or a Session scene as if fired: `heard` (volume, via, Session clip, MIDI effects the notes pass), `silent` with why (muted, group muted, solo elsewhere, fader or Utility at -inf, instrument off, Sends Only / No Output, clip muted, monitor In, offline media, a Session clip over the arrangement), `idle`, `warnings` |
| `live_track(track, response_format)` | One track, or one device on it (`"SERUM BASS / Saturator"`): mixer, sends, routing, every parameter as shown, clips; a name close to exactly one name is read as it (`resolved_as`), on reads only |
| `live_focus()` | What Marc has selected (track, device, parameter with its shown value, scene, the Detail View clip), each as a target the other tools take |
| `live_set(changes, override)` | Any number of parameters and track settings by shown value; all checked before any is set, the rest put back if Live refuses one; returns before → after. An automated parameter is refused unless `override` (the value `"re-enable"` puts its lane back); a shown value past the range's end is set to the end with a note; a device answers to its kind when it is the only one (`KICK / Simpler`), a parameter to another spelling or alias (Utility `Gain` is `Output`) |
| `live_notes_read(track, bars, scene, as_grid, response_format)` | Notes in bars, from every clip on the track (or the session clip in scene) |
| `live_notes_write(track, start_bar, bars, notes \| grid, mode, clip_name, scene)` | Replace or add notes in bars; creates the clip when none covers them; all checked before anything changes |
| `live_clips(action, bars, scene, track, to_bar, times, name, groove, clip, overlap, ok_if_empty, overwrite, skip_muted, clear)` | duplicate, move, delete, mute, unmute, rename the arrangement clips that start in bars (`overlap`: that overlap them), or the session clips of a scene; groove sets each clip's groove from the set's groove pool by name (`"none"` takes it off) and returns before → after; to_arrangement fills arrangement bars with a scene, each clip repeated at its own length, muted tracks skipped, `clear` empties the bars first; duplicate, move and to_arrangement refuse to copy over clips unless `overwrite`; set changes clip properties (gain, pitch, warp mode, loop, markers, launch mode, legato, name) by shown value and reads each clip back with where it sounds |
| `live_scenes(action, scene, name, response_format)` | list, create, rename, fire, delete scenes; detailed list gives each slot clip's name, length in bars and, for audio, file and pitch_coarse |
| `live_tracks(action, track, name, kind, in_group, moves, dry_run)` | create, duplicate, delete, rename, move; `in_group` creates the track inside a group, just before its last track (after it, Live puts it outside), so it can route to the group's bus; checked, and deleted again if Live put it elsewhere. `move` puts an existing track into a group (Live's API has no move, so it is rebuilt there: arrangement and session clips, devices with every parameter, mixer, routing, colour; every copied property is read back, and only when all read the same is the original deleted and the name taken over; a difference deletes the copy, leaves the original and lists the differences). Exact or not done: refused while Live plays, for a track with an instrument, plug-in, rack or any device outside EQ Eight, Utility, Phaser-Flanger, Auto Filter, Compressor, Limiter, Reverb, Echo (the error names it: "move it by hand: drag it into the group"), with automation (Live's parameter state, and the saved set's lanes), clip envelopes, or routing from another track. `moves=[{track, in_group}, …]` does several, a row each; `dry_run` only checks (`handlers/move.py`) |
| `live_transport(play, position_bar, locator, loop_bars, loop, tempo, metronome, record, back_to_arrangement, launch_quantization, groove_amount, swing_amount, root, scale, punch_in, punch_out, count_in)` | Check, then set any of them; report the transport (and which tracks play Session clips) |
| `live_handback()` | Hand Live back: stop, record and overdubs off, disarm, unsolo, delete the recorder's REC tracks, Back to Arrangement; CAND tracks and CANDIDATES scenes are listed, never deleted |
| `live_locators(action, bar, name, locator, locators)` | list, set (add or rename; `locators=[{bar, name}, …]` a whole list in one call), delete; refused while playing, the playhead put back afterwards |
| `live_browser_find(name, contains, roots, limit, refresh)` | Search Live's browser on Live's main thread, sounds, drums and samples included, six levels down, from an index built a slice per tick while the transport is stopped; says which roots it has not searched yet; each match's path or uri loads with `live_load` |
| `live_load(track, item, scene, bar, clip, replace)` | Load a device, plugin, preset or sample by name at the end of the chain; with `scene` or `bar`, an audio file as a new clip in that session slot or at that arrangement bar, its clip properties (`pitch_coarse`, `warping`, `name`, …) set in the same call. A plug-in preset (the absolute path of a `.vstpreset` under `~/Library/Audio/Presets/<Vendor>/<Plug-in>/`, or `plugins/VST3/<Vendor>/<Plug-in>/<preset>`) loads the plug-in with that patch, first in the chain; `replace=True` deletes the track's init instance of that plug-in first; the client polls until it lands. A hand-built `.adv` around a set's `<PluginDevice>` loads nothing |
| `live_warp(track, bpm, first_beat_s, bar, scene)` | Warp an audio clip straight: every old marker goes, `first_beat_s` (seconds into the file as Live reads it; an MP3 without a LAME tag keeps its encoder delay, so add ffprobe's `start_time` to a Rekordbox time) lands on beat 0, then one tempo; old markers put back if Live refuses |
| `live_simpler(simpler, sample, start_ms, end_ms, …)` | Load a sample into a Simpler and set its region, warp, mode, fades |
| `live_automate(lanes)` / `live_automate_status()` | Record arrangement automation in real time, over the bars that move; a fade from or to `-inf dB` eases the knob's position; a mixer volume is refused (fades go on a Utility's Output, its gain); a lane with `clear` (`"41-57"` or `"all"`) records a flat line, the only way to undo a lane since Live's API cannot delete arrangement automation |
| `live_stack(url, scene, allow_missing, dry_run)` | A Splice Stack into the set as it sounds on Splice: reads the share page, finds each layer's file on disk (`~/Splice`, `~/Music/Samples`, the set's Samples folder; a layer not there is returned as `missing` and nothing is changed, it never downloads), sets tempo and scale, makes an audio track per layer by role in its template group, output straight to SUB LIMITER at -6 dB, loads the file into the scene with the layer's pitch, clip gain and warp mode, and reads each loop's length back against the layer's bars (`MCP_Server/stack.py`) |
| `live_meters(bars, tracks, follow, kick, response_format)` | Levels without recording: plays the bars once and samples every track's, group's, return's and the master's post-fader meter inside Live (on its own clock, 20-30 a second), then stops and puts the playhead back. Per track level (mean), peak and an envelope per beat in dB on Live's meter scale (the fader's; not LUFS), in the mixer's hierarchy, loudest first; a track with Kickstart or a sidechained compressor gets its pump (dip per kick, time until back within 1 dB; median and IQR over the kicks it sounds across, not measurable when that is under half) against the kick group. Refused while anything is soloed; when the transport already plays before the bars it follows (refused inside or past them). A track in a loud group that reads silent while the set says it is heard is listed as `unreliable` ("record it"), each silent one with why (`MCP_Server/meters.py`) |
| `live_lom(op, path, …)` | Escape hatch: get / set / call / batch on Live's object model by path, with names in brackets: `tracks[BASS MID].devices[EQ Eight].parameters`, `tracks[SUB].arrangement_clips[@113]` |
| `live_reload_handlers()` | Reload the Remote Script after `deploy.sh` |
| `live_device_guide(device, role)` | How to use a stock device (server-side, Live untouched): what it is for, every control by the name `live_set` takes, starting values by role (`stab`, `pad`, `chord-chop`, `arp`, `dub-throw`, …), pro settings from the checked lessons, pitfalls; no device lists the devices covered. See below |

The older index-based socket commands (`get_device_parameters`, `create_clip`, …) still answer for
scripts that use them; they no longer have MCP tools. Tests run without Live: `uv run pytest tests`.

### Device guides (docs/devices/)

`docs/devices/<device>.md` is a guide per Live 12 stock device (Simpler, Arpeggiator, Auto Filter, Echo, Roar, …),
returned by `live_device_guide`. Each has the controls by the name Live's API gives them, recipes by role with
values as Live shows them, on-screen pro settings from the project's checked lessons (`dj learn find`, with
citations), and traps such as stepped menus Live does not call quantized. Parameter names come from Live 12 itself
(`docs/devices/_sources/live12_params.json`: Live's control-surface bank map plus parameters read from the open set);
what a control does comes from the Live 12 manual, cited per file; anything not confirmed is marked UNCONFIRMED.
Template and conventions: `docs/devices/README.md`.

### macwhite additions (handlers/dispatch.py)

Hot-reloadable commands added for the master-measurement / auto-mastering workflow
(see `production/README.md` in the parent repo):

| Command | Purpose |
|---------|---------|
| `get_input_routing` / `set_input_routing` | Read/set a track's `input_routing_type` (e.g. `Resampling`) + `monitor` (`in`/`auto`/`off`). |
| `fire_clip_slot` | Fire a clip slot regardless of `has_clip` — on an armed track with an empty slot this starts **recording** (used to capture the master via Resampling). |
| `stop_all_clips` | `song.stop_all_clips()` — commits any in-progress session recording. |
| `set_clip_quantization` | Set/restore global clip-launch quantization (returns previous). |

Also: `get_arrangement_clips` now includes `file_path` for audio clips.

## Example Commands

Here are some examples of what you can ask Claude to do:

- "Create an 80s synthwave track" [Demo](https://youtu.be/VH9g66e42XA)
- "Create a Metro Boomin style hip-hop beat"
- "Create a new MIDI track with a synth bass instrument"
- "Add reverb to my drums"
- "Create a 4-bar MIDI clip with a simple melody"
- "Get information about the current Ableton session"
- "Load a 808 drum rack into the selected track"
- "Add a jazz chord progression to the clip in track 1"
- "Set the tempo to 120 BPM"
- "Play the clip in track 2"


## Troubleshooting

- **Connection issues**: Make sure the Ableton Remote Script is loaded, and the MCP server is configured on Claude
- **Timeout errors**: Try simplifying your requests or breaking them into smaller steps
- **Have you tried turning it off and on again?**: If you're still having connection errors, try restarting both Claude and Ableton Live

## Technical Details

### Communication Protocol

The system uses a simple JSON-based protocol over TCP sockets:

- Commands are sent as JSON objects with a `type` and optional `params`
- Responses are JSON objects with a `status` and `result` or `message`

### Limitations & Security Considerations

- Creating complex musical arrangements might need to be broken down into smaller steps
- The tool is designed to work with Ableton's default devices and browser items
- Always save your work before extensive experimentation

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This is a third-party integration and not made by Ableton.
