"""The live_* tools: whole jobs on the open Live set, by name and bar.

Each tool is one socket command of the same name, run inside Live by
AbletonMCP_Remote_Script/handlers/live.py (the escape hatch live_lom by lom.py), so a job
is one round trip and Live's own error comes back word for word.

The tools are a thin face over MCP_Server.client.Live (29.11.2026): its waits (locators, meters), guards (the
live_load memory stop), timeouts and errors are the same for every caller, MCP or python.
"""

import json
import subprocess
from pathlib import Path
from typing import Any, Callable, Literal, TypedDict

from mcp.server.fastmcp import Context
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations

from MCP_Server.client import Live

INSTRUCTIONS = """Ableton Live, the set that is open right now. Conventions every live_* tool shares:
- Things are named, never numbered. A target is "Track / Device / Param", e.g. "BASS MID / EQ Eight / 1 Frequency A";
  a track setting is "Track / volume" (also pan, send A or "send A-Reverb", mute, solo, arm, output, output channel,
  input, input channel, monitor). Return tracks by name, the master as "Master". Racks: "DRUMS / Drum Rack / Kick / Simpler / Decay".
  Names match exactly, then ignoring case; "EQ Eight#2" is the second of two with one name. A miss lists the names there are.
- Bars are 1-based and song-absolute (bar 1 starts at the song's start), ranges inclusive: "49-52" is four bars.
  A span that does not start and end on bar lines is shown as positions, 2 decimals, end exclusive: "97-97.07".
  Notes are [bar, beat, pitch, length, velocity]: beat 1 is the downbeat, 2.5 the eighth after beat 2, a 16th step s is beat 1 + s/4; length is in beats.
- Values are what Live shows: "-6 dB", "-inf dB", "110 Hz", "4.5 kHz", "1.80 s", "40 %", "25L", "C", "High Pass 48dB", "On".
  A bare number is Live's raw value; prefer the shown text.
- Session view: name the scene, or give its number (1 is the top scene). With scene=, the notes tools read and write
  that slot's clip, its bars counted from the clip's start; live_scenes lists them, live_clips("to_arrangement") copies them.
- New tracks go where they belong with live_tracks("create", in_group=...): Live puts a track created after a group's
  last track outside the group. A track already there goes into a group with live_tracks("move", track=..., in_group=...).
  "this clip" / "the knob I'm on" is live_focus; when the job is done, live_handback.
- Start with live_overview to know the set (its "audit" lines say what will trip the work up; live_audit adds the sidechain map;
  its "heard" line says what reaches the master at the playhead, live_heard for any bars or a scene, before any A/B or take),
  live_track to see one track's devices and settings. Use live_lom only for what no other tool covers.
- Marc works in Live between turns: live_overview's "changed_since_last_read" (or live_changes) says what he changed
  since the last read; trust it over the earlier picture. live_seats maps who plays what before a track is added.
- Before setting up a stock device (Simpler, Arpeggiator, Auto Filter, Echo …), live_device_guide gives its controls by
  name, starting values by role and its traps.
"""

Format = Literal["concise", "detailed"]

REPO = Path(__file__).resolve().parents[2]  # the checkout this server's code runs from


def code_version(root: Path = REPO) -> tuple[str, str] | None:
    """(HEAD commit, git tree of MCP_Server/ at HEAD) of the checkout; None outside a git checkout. The tree, not the
    commit, says whether the server's code changed: a docs-only commit leaves it as it was."""
    try:
        r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD", "HEAD:MCP_Server"], capture_output=True,
                           text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    lines = r.stdout.split()
    return (lines[0], lines[1]) if r.returncode == 0 and len(lines) == 2 else None


# Recorded once, when the server imports its tools: the code this process runs. 29.11.2026 (critique D): the session
# had no live_save because the server process predated #39, and nothing said so.
STARTED = code_version()


def stale_server(started: tuple[str, str] | None = None, now: tuple[str, str] | None = None) -> str | None:
    """A warning when the repo on disk holds other MCP_Server code than this process started with."""
    started = started or STARTED
    now = now or code_version()
    if not started or not now or started[1] == now[1]:
        return None
    return (f"MCP server is older than the repo: it runs MCP_Server from {started[0][:7]}, the repo on disk is at "
            f"{now[0][:7]} with other server code; restart the MCP server (/mcp reconnect) to get it")


class Change(TypedDict):
    target: str
    value: str | float | bool


class Lane(TypedDict, total=False):
    target: str
    points: list[list[Any]]
    shape: Literal["linear", "ease", "ease-log"]
    clear: str
    value: str | float


def _read(title: str) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)


def _write(title: str, destructive: bool, idempotent: bool) -> ToolAnnotations:
    return ToolAnnotations(title=title, readOnlyHint=False, destructiveHint=destructive, idempotentHint=idempotent,
                           openWorldHint=False)


def _grid_text(rows: list[list[Any]], first_bar: float) -> str:
    from MCP_Server.grid_notation import notes_to_grid

    notes = [{"pitch": p, "start_time": (bar - first_bar) * 4 + beat - 1, "duration": length, "velocity": vel}
             for bar, beat, p, length, vel in rows]
    return notes_to_grid(notes)


def register(mcp: Any, get_ableton_connection: Callable[[], Any]) -> None:
    live = Live(get_ableton_connection)

    def run(job: Callable[[], Any]) -> Any:
        """A client call; whatever it raises (Live's refusal word for word, "not finished", "Is Live open…",
        a saved-set refusal) becomes the tool's error."""
        try:
            return job()
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(str(e)) from e

    def call(command: str, **params: Any) -> Any:
        return run(lambda: live.call(command, **params))

    def out(result: Any) -> str:
        return json.dumps(result, ensure_ascii=False)

    @mcp.tool(annotations=_read("Read the whole set"))
    def live_overview(ctx: Context, response_format: Format = "concise") -> str:
        """The whole open set in one call: tempo, loop, the sections (from the locators) with the tracks
        heard in each, and every track with its group, mute/solo/arm/frozen flags, volume as shown,
        output, device names and the bars its clips cover; then return tracks and the master.
        Read this before saying anything about the set. When the repo on disk holds newer server code than this
        MCP server runs, "server" comes first and says to restart the MCP server.

        What sounds where, as Live plays it: a track whose input is another track and whose monitor is In
        (or Auto while armed, where it plays no clip) says plays_via, input and monitor, and is heard
        wherever its source plays (Resampling: wherever anything plays). Monitor In silences a track's own
        clips. A MIDI clip sounds only in the bars its notes play (an emptied clip plays nothing), an audio clip
        over its span; "detailed" gives each track's "sounds" in bars. Muted tracks and tracks in a muted group
        are not heard. When anything is soloed, "warning"
        and "soloed" come first, the tracks Live silences via solo carry the flag "silenced by solo", and
        each section lists them under silenced_by_solo, not playing. "audit" then lists, one line each, what
        live_audit flags (duplicate names, clips under a 16th, off the grid or past END, leftovers, mutes,
        unused seats).
        "heard" says in one line how many tracks reach the master in the bar at the playhead
        and which play there unheard, and why (live_heard for any bars or a scene).
        "changed_since_last_read" comes first: what Marc changed by hand since the last live_overview or
        live_changes, one line each (live_changes says how); [] when nothing changed and on the first read of a set.
        Dead seats and names that differ only in case join the audit lines (live_seats maps every seat).

        response_format "concise" gives clip bars as merged spans ("17-48, 65-208"); "detailed" lists each
        clip by name and bars, plus pan and sends per track.

        Examples:
          live_overview()                              -> what plays in BREAK, which tracks are muted
          live_overview(response_format="detailed")    -> every clip's name and bars
          live_overview()  -> {"changed_since_last_read": ["D Kick: sample KICK.wav → HOLD DA PHONE KICK.wav",
                                                            "track added: DRUM BUS"], "audit": [...], "tempo": 128.0, ...}
        """
        result = call("live_overview", response_format=response_format)
        if isinstance(result, dict):
            result = with_changes(result)
        stale = stale_server()
        if stale and isinstance(result, dict):
            result = {"server": stale, **result}  # first, at the head
        return out(result)

    def with_changes(result: dict) -> dict:
        """The overview with changed_since_last_read at its head and the seat map's audit lines, from one
        live_snapshot read. A Remote Script without live_snapshot (not deployed yet) says so in the line."""
        from MCP_Server import snapshot as S

        try:
            snap = live.snapshot()
            changed = S.changes(snap)["changes"]
            seat_lines = S.audit_lines(S.seats(snap))
        except Exception as e:
            return {"changed_since_last_read": [f"not read: {e}"], **result}
        if seat_lines:
            audit = result.get("audit", []) + seat_lines
            head = [k for k in ("warning", "soloed", "audit") if k in result]
            result = {**{k: result[k] for k in head}, "audit": audit,
                      **{k: v for k, v in result.items() if k not in head}}
        return {"changed_since_last_read": changed, **result}

    # read-only in Live; it keeps its snapshot on disk, so a second call says only what changed since the first
    @mcp.tool(annotations=ToolAnnotations(title="What changed since the last read", readOnlyHint=True,
                                          destructiveHint=False, idempotentHint=False, openWorldHint=False))
    def live_changes(ctx: Context) -> str:
        """What changed in the open set since the last live_overview or live_changes, one plain line per change, then
        this read is stored for the next (~/.config/ableton-mcp/snapshots/<set file>.json; Live is only read).
        Call it at the start of a turn when Marc may have worked in Live: sample swaps in a Simpler, mute and solo,
        volume, output, devices added, removed or reordered, tracks added, removed, renamed or moved into a group,
        Session clips added, removed or changed per scene, arrangement clip counts, audio files, scenes, tempo,
        returns. first_read is true on the first read of a set file (it only stores; changes is []).

        Examples:
          live_changes()  -> {"set": "Groove.als", "first_read": false, "changes": [
                                "D Kick: sample KICK.wav → HOLD DA PHONE KICK.wav", "D Hihat Closed 1: unmuted",
                                "track added: DRUM BUS", "VINYL DRUMS: clip 'Vinyl' in GROOVE A removed"]}
        """
        return out(run(live.changes))

    @mcp.tool(annotations=_read("Who sits in which seat"))
    def live_seats(ctx: Context, group: str | None = None) -> str:
        """The seat map of a group (nested groups included) or the whole set, one row per track: role guessed from its
        name and samples (kick, clap, snare, hat, open hat, perc, loop, bass, music, vocal, fx, bus, ? when nothing
        says), what it plays (Simpler samples, else its instrument, else its audio files), muted, the scenes it has a
        Session clip in, arrangement clips yes/no, output. flags: unmuted tracks of one role playing in one scene
        (info, not an error: a layer, or one too many?), dead seats (muted, no clip anywhere), empty seats (an
        instrument, no clip anywhere: use it before adding a track), names equal ignoring case. Read-only; run it
        before adding a track or a sound, so a seat that is already there is used.

        Examples:
          live_seats(group="🥁 DRUMS")  -> {"seats": [{"track": "D Kick", "role": "kick", "plays": "KICK.wav",
                                            "scenes": ["GROOVE A"], "arrangement": true, "output": "🥁 DRUMS"}, ...],
                                           "flags": [{"check": "same role",
                                                      "text": "3 hats play in GROOVE A: HH 1, HH 2, HAT LOOP (...)"}]}
          live_seats()                  -> every track in the set
        """
        return out(run(lambda: live.seats(group)))

    @mcp.tool(annotations=_read("Audit the set before work"))
    def live_audit(ctx: Context) -> str:
        """What in the open set will trip the work up, in one read-only pass; run it before any work.
        issues, one line each: tracks sharing a name (live_track and the recorder refuse it; the line gives
        their positions and the 'HOOK#2' form that addresses each), arrangement clips under a 16th (all but
        silent), grid: a MIDI or looped audio clip starting or ending off the 16th grid, clips overlapping, a gap
        under a bar between two clips inside one section ("KICK: clip 'kick' at 49.03-53 starts off the grid",
        "HAT: a 2-beat gap at 52.5-53 between 'A' and 'B', inside GROOVE A"; a vocal cut in its breaths is left
        alone), clips past the END locator and a missing START or END locator, leftover REC / CAND /
        BUILD LOOP tracks and CANDIDATES scenes, a solo and what it silences, muted tracks, and tracks with
        an instrument loaded (Simpler, Sampler, a rack, a plug-in instrument) but no clip in the arrangement:
        a seat to use before adding a track. sidechain: every Kickstart and every device with its sidechain
        on (S/C On), grouped by what keys it; keyed_by is null where Live's API hides the input (plug-ins,
        Glue Compressor). live_overview carries the same issue lines as "audit".

        Examples:
          live_audit()   -> {"issues": [{"check": "duplicate names", "text": "3 tracks named 'HOOK' (tracks 37, 38, 39): ..."}],
                             "sidechain": [{"device": "Compressor", "keyed_by": "👊 KICK / Post FX", "tracks": ["PAD"]}]}
        """
        return out(call("live_audit"))

    @mcp.tool(annotations=_read("What reaches the master"))
    def live_heard(ctx: Context, bars: str | None = None, scene: str | int | None = None,
                   tracks: list[str] | None = None) -> str:
        """What is heard, per track: for the bar at the playhead (no arguments), for bars, or for a Session scene as
        if it were fired. Run it before any A/B, recording or measurement, and before saying a part is in: "in the
        set" is not "heard" (29.11.2026: an arrangement was built with the vocals muted).
        heard: each track that reaches the master, with its volume as shown; via names the track it plays through
        its input, session the Session clip it plays instead of the arrangement, notes_pass the MIDI effects its notes
        pass (Chord, Pitch, Scale: what Live plays is not the MIDI written).
        silent: each track that plays there and is NOT heard, with why: "track muted", "group '🥁 DRUMS' muted",
        "solo elsewhere: 'SERUM' soloed", "track fader at -inf dB", "track with its instrument 'Serum 2' off",
        "track shut by Utility 'Fade' gain -inf dB", "track output Sends Only: …", "clip muted: 'Vox A'",
        "monitor In: …", "offline media: …", "Session clip 'X' (scene 3) overrides the arrangement…",
        "stopped in Session (Back to Arrangement is lit)…".
        idle: tracks with nothing to play there. warnings: a solo, the master at -inf, Back to Arrangement lit.
        tracks narrows the answer (a group brings its tracks). live_overview's "heard" line says the same for the
        playhead's bar.

        Examples:
          live_heard()                                  -> what reaches the master where the playhead is
          live_heard(bars="49-64")                      -> the drop: is the CLAP heard? why not?
          live_heard(scene="LINE B", tracks=["🎤 VOX"])  -> would the vocal be heard if LINE B were fired
        """
        return out(run(lambda: live.heard(bars=bars, scene=scene, tracks=tracks)))

    @mcp.tool(annotations=_read("What Marc is on"))
    def live_focus(ctx: Context) -> str:
        """What Marc has selected in Live, each as a target the other live_* tools take: track, device ("KICK /
        Simpler", racks down their chains), parameter with its shown value ("PAD / Auto Filter / Frequency =
        900 Hz"), scene (number and name) and detail_clip, the clip in Detail View ({track, name, bars} on the
        arrangement, {track, name, scene} in Session). Use it for "this clip" or "the knob I'm on". Read-only.

        Example:
          live_focus()   -> {"track": "VOX", "device": "VOX / EQ Eight", "detail_clip": {"track": "VOX", "name": "vox", "bars": "97-104"}}
        """
        return out(run(live.focus))

    @mcp.tool(annotations=_read("Read one track or device"))
    def live_track(ctx: Context, track: str, response_format: Format = "concise") -> str:
        """One track in depth: volume, pan and sends as shown, routing (output, input, monitor), every
        device with every parameter's shown value (racks with their chains), and its clips' bars.
        Name a device after the track to read only that device. A name that matches nothing exactly but is
        close to exactly one name is read as that name, and resolved_as says so (reads only; writes never guess).

        "concise" gives each device's parameters as {name: shown value}; "detailed" adds raw value,
        min, max and, for switches and menus, the items to choose from.

        Examples:
          live_track("BASS MID")                                        -> EQ, mixer, routing, clips
          live_track("SERUM BASS / Saturator")                          -> every Saturator setting
          live_track("BASS MID / EQ Eight", response_format="detailed") -> filter types to choose from
        """
        return out(call("live_track", track=track, response_format=response_format))

    @mcp.tool(annotations=_write("Set parameters and track settings", destructive=False, idempotent=True))
    def live_set(ctx: Context, changes: list[Change], override: bool = False) -> str:
        """Set any number of parameters and track settings in one round trip, by the value Live shows.
        Every target and value is checked first; if one is wrong nothing is changed and each problem is
        listed. Returns each target's shown value before and after (keep it to undo).

        A parameter with automation is refused: setting it would stop its lane silently. override=True sets it
        anyway and says so; the value "re-enable" makes an overridden parameter follow its lane again. A shown
        value past the end of its range is set to that end ("51L" -> 50L) and the change's notes say so. A device
        that is the only one of its kind answers to the kind ("KICK / Simpler" after a sample renamed it), a
        parameter to another spelling ("Dry Wet") or alias (Utility "Gain" is "Output"); resolved_as says how.

        target is "Track / Device / Param" or "Track / <setting>" with setting volume, pan, send A (or the
        return's name), mute, solo, arm (on/off), output, output channel, input, input channel (an option
        Live lists, e.g. "Resampling", "🎸 BASS", "Post FX") or monitor (In/Auto/Off). "Track / Device"
        with on/off switches the device. Tempo and loop are in live_transport.

        Examples:
          live_set([{"target": "BASS MID / EQ Eight / 1 Filter Type A", "value": "High Pass 48dB"},
                    {"target": "BASS MID / EQ Eight / 1 Frequency A", "value": "110 Hz"},
                    {"target": "BASS MID / volume", "value": "-6 dB"}])
          live_set([{"target": "PAD / send A-Reverb", "value": "-12 dB"}, {"target": "PAD / pan", "value": "15L"}])
          live_set([{"target": "RESAMPLE / input", "value": "Resampling"}, {"target": "RESAMPLE / monitor", "value": "Off"}])
          live_set([{"target": "PAD / Auto Filter / Frequency", "value": "re-enable"}])   -> follows its lane again
        """
        return out(run(lambda: live.set(changes, override=override)))

    @mcp.tool(annotations=_write("Run a whole job in one undo step", destructive=True, idempotent=False))
    def live_batch(ctx: Context, jobs: list[dict], preview: bool = False) -> str:
        """Do a whole job in one call and one undo step: one Cmd+Z in Live takes all of it back.

        jobs, in order: {"do": "live_set" | "live_notes_write" | "live_clips" | "live_tracks" | "live_locators" |
        "live_load" | "live_warp" | "simpler_region" | "live_transport", ...that tool's own arguments}. Every job is
        checked first; if one is wrong nothing is done and each problem is listed. preview=True stops after the check
        and says what each job will do. If Live refuses a job midway, the jobs before it stay done (and named).

        Examples:
          live_batch([{"do": "live_notes_write", "track": "SUB", "start_bar": 33, "bars": 1, "notes": [[33, 1, 38, 0.5, 100]]},
                      {"do": "live_set", "changes": [{"target": "SUB / volume", "value": "-6 dB"}]}], preview=True)
        """
        return out(call("live_batch", jobs=jobs, preview=preview))

    @mcp.tool(annotations=_read("Read MIDI notes in bars"))
    def live_notes_read(ctx: Context, track: str, bars: str | None = None, scene: str | int | None = None,
                        as_grid: bool = False, response_format: Format = "concise") -> str:
        """The MIDI notes on a track's arrangement clips, in bars: rows of [bar, beat, pitch, length,
        velocity] (bar song-absolute, beat 1 the downbeat, length in beats), plus the clips they sit in.
        bars "49-52" limits the read (inclusive); without it, the whole track. A looped clip is unrolled:
        its repeats come back as the notes that play there.

        With scene (its name, or its number from 1) it reads the session clip in that slot instead, and
        bars count from the clip's start (bar 1).

        "detailed" gives each note as a dict with its clip and any non-default mute, probability,
        velocity_deviation or release_velocity. as_grid=True (needs bars, 4/4) draws the notes as grid
        notation instead, handy for drums.

        Examples:
          live_notes_read("SERUM BASS", bars="49-52")
          live_notes_read("DRUMS", bars="65-66", as_grid=True)
          live_notes_read("SUB", scene="Groove")         -> the session clip in scene Groove
        """
        if as_grid and not bars:
            raise ToolError("as_grid needs bars, e.g. bars=\"65-66\"")
        result = call("live_notes_read", track=track, bars=bars, scene=scene,
                      response_format="concise" if as_grid else response_format)
        if as_grid:
            first = float(str(bars).split("-")[0])
            return f"{result['track']} bars {result['bars']}\n\n{_grid_text(result['notes'], first)}"
        return out(result)

    @mcp.tool(annotations=_write("Write MIDI notes in bars", destructive=True, idempotent=False))
    def live_notes_write(ctx: Context, track: str, start_bar: int, bars: int,
                         notes: list[list[float] | dict[str, Any]] | None = None, grid: str | None = None,
                         mode: Literal["replace", "add"] = "replace", clip_name: str | None = None,
                         scene: str | int | None = None) -> str:
        """Write MIDI notes into bars start_bar … start_bar+bars-1 of a MIDI track, in one call.
        If no clip covers those bars, a clip is created over exactly them; clips that already cover them
        are written into. A clip covering only part of them is an error naming it (delete or move it with
        live_clips first), and so are bars that are only a looped clip's repeats. mode "replace" clears
        those bars before writing; "add" keeps what is there. clip_name names the clip(s). Every note must
        fall inside the bars, with pitch 0-127, length above 0 and velocity 1-127; nothing is changed
        until all of it checks out.

        With scene (name, or number from 1) it writes the session clip in that slot, creating one when the
        slot is empty; bars then count from the clip's start (bar 1).

        notes: rows [bar, beat, pitch, length, velocity] with song-absolute bars (what live_notes_read
        returns), or dicts with those keys. grid: grid notation instead of notes (4/4, starts at start_bar).

        Examples:
          live_notes_write("SUB", start_bar=33, bars=2, clip_name="Bass call/answer",
                           notes=[[33, 1, 38, 0.45, 110], [33, 1.75, 38, 0.2, 92], [33, 2.5, 33, 0.4, 100],
                                  [34, 1, 38, 0.45, 108], [34, 2.5, 36, 0.4, 100], [34, 4.5, 40, 0.4, 102]])
          live_notes_write("DRUMS", start_bar=65, bars=1, grid="KK|o---o---o---o---|\\nHC|--x---x---x---x-|")
          live_notes_write("BASS", start_bar=1, bars=2, scene="Groove", notes=[[1, 1, 38, 0.45, 110], [2, 2.5, 36, 0.4, 100]])
        """
        return out(run(lambda: live.notes_write(track, start_bar, bars, notes=notes, grid=grid, mode=mode,
                                                clip_name=clip_name, scene=scene)))

    @mcp.tool(annotations=_write("Edit clips", destructive=True, idempotent=False))
    def live_clips(ctx: Context,
                   action: Literal["duplicate", "move", "delete", "mute", "unmute", "rename", "groove",
                                   "to_arrangement", "set", "cut", "split"],
                   bars: str | None = None, scene: str | int | None = None, track: str | None = None,
                   to_bar: int | None = None, times: int = 1, name: str | None = None,
                   groove: str | None = None, clip: dict[str, Any] | None = None, overlap: bool = False,
                   ok_if_empty: bool = False, overwrite: bool = False, skip_muted: bool = True,
                   clear: bool = False) -> str:
        """Act on clips on one track, or on every track when track is left out. With bars ("49-52",
        inclusive): the arrangement clips that START in those bars (overlap=True: every clip that overlaps
        them; the reply's "selected" says which rule chose). With scene (name, or number from 1): the session
        clips in that scene. An empty choice is an error unless ok_if_empty=True, which answers clips: [].

        duplicate copies arrangement clips to to_bar, `times` copies back to back (the bars' length apart);
        move copies once to to_bar and deletes the originals (bars may not overlap); delete; mute / unmute;
        rename gives each clip `name`; groove gives each clip `groove`, a groove in the set's groove pool by
        name, or "none" to take the groove off, and returns each clip's groove before and after (if Live
        refuses one clip, the clips before it get their old groove back). to_arrangement takes scene and
        bars: it fills those arrangement bars with the scene's clips, each repeated back to back at its own
        length (exact, no real-time recording); a copy that would run past the bars is left out and listed;
        muted tracks are skipped unless skip_muted=False, and clear=True deletes the clips inside the bars first.
        duplicate, move and to_arrangement refuse to copy over clips already there, naming them, unless
        overwrite=True.

        cut takes `bars` out of `track`'s arrangement clips, the way Cmd+E and delete do by hand: a clip crossing an
        edge is split there, the pieces inside deleted, and every remaining piece plays exactly what it played before
        (bars can list several ranges: "31-32,35-36"; a clip repeating a loop shorter than itself is refused:
        consolidate first). The reply lists what went and the track's clips after.

        split cuts every clip crossing the positions in `bars` ("69,85,93": bar starts; "96.75": a position) on `track`,
        or on every track, Cmd+E at each line: nothing is deleted, each piece plays what it played.

        set changes `clip` properties on every chosen clip, all checked first, put back if Live refuses one, and
        each clip read back with where it now sounds: name; gain ("-3 dB"); pitch (semitones, "+2 st") and
        pitch_fine (cents); warp (on/off) and warp_mode ("Complex Pro", "Beats", ...); loop (on/off, or "1-4" in the
        clip's own bars: bar 1 is the clip's start); markers ("1-8", where it starts and stops playing);
        launch_mode (Trigger, Gate, Toggle, Repeat); legato. Gain, pitch and warp are for audio clips.

        Examples:
          live_clips("mute", bars="113-176", track="BASS STK")
          live_clips("duplicate", bars="1-8", to_bar=17, times=24)          -> every track's 8-bar loop over 17-208
          live_clips("to_arrangement", scene="DROP 1", bars="89-112", clear=True)   -> the DROP 1 scene over its section
          live_clips("delete", track="VOX", bars="97-104", overlap=True, ok_if_empty=True)
          live_clips("cut", track="VOX", bars="31-32,35-36")              -> 2 bars on, 2 bars off, audio in place
          live_clips("set", track="VOX", bars="97", clip={"gain": "-3 dB", "pitch": -2, "warp_mode": "Complex Pro"})
          live_clips("set", track="PERC", scene="DROP 1", clip={"loop": "1-2"})
          live_clips("groove", track="CLOSED HAT", bars="1-208", groove="Swing MPC 3000 16ths 57")
        """
        return out(run(lambda: live.clips(action, bars=bars, scene=scene, track=track, to_bar=to_bar, times=times,
                                          name=name, groove=groove, clip=clip, overlap=overlap,
                                          ok_if_empty=ok_if_empty, overwrite=overwrite, skip_muted=skip_muted,
                                          clear=clear)))

    @mcp.tool(annotations=_write("Session scenes", destructive=True, idempotent=False))
    def live_scenes(ctx: Context,
                    action: Literal["list", "create", "duplicate", "copy_clips", "rename", "fire", "delete"] = "list",
                    scene: str | int | None = None, name: str | None = None,
                    response_format: Format = "concise", to: str | int | None = None,
                    tracks: list[str] | None = None, exclude: list[str] | None = None,
                    replace: bool = False) -> str:
        """The session view's scenes, by name or by number as Live shows it (1 is the top scene).
        list gives each scene's number, name and the tracks with a clip in it; with "detailed", each
        clip's name and length in bars and, for audio, its file and pitch_coarse. create adds a scene
        after `scene` (or at the end) named `name`; duplicate copies `scene` with all its clips right below it
        (named `name` if given): the way to make an A/B variant of a loop; copy_clips copies `scene`'s clips into
        the existing scene `to`, slot by slot (`tracks` to choose, `exclude` to leave some out; a filled slot is kept
        unless replace=True); rename; fire launches it; delete. A session clip's
        notes are live_notes_read / live_notes_write with scene=; copying a scene into the arrangement
        is live_clips("to_arrangement").

        Examples:
          live_scenes()
          live_scenes(response_format="detailed")   -> every slot's clip: name, length, file, transpose
          live_scenes("create", name="Groove")
          live_scenes("fire", scene="Groove")
          live_scenes("duplicate", scene="LINE SW", name="STAB THROW")   -> a variant to change one thing in
          live_scenes("copy_clips", scene="GROOVE A", to="GROOVE B", exclude=["VOX"])   -> B gets A's drums
        """
        extra = {"to": to, "tracks": tracks, "replace": replace or None}
        if exclude:
            extra["except"] = exclude
        return out(call("live_scenes", action=action, scene=scene, name=name, response_format=response_format,
                        **{k: v for k, v in extra.items() if v is not None}))

    @mcp.tool(annotations=_write("Save the open set", destructive=False, idempotent=True))
    def live_save(ctx: Context) -> str:
        """Save the open Live set (Cmd+S sent to Live) and confirm it: returns the set's own .als (Live's
        file_path) once it is written again, and when. Fails, saying so, when that file did not change; a set
        never saved is refused before any keystroke (Cmd+S would leave Live's Save As dialog open).
        Save before handing Live back, before Suno Bridge (it uploads the saved set) and before a backup copy.

        Example:
          live_save()   -> {"saved": ".../2026-11-28 — Stank Face.als", "at": "13:37:02"}"""
        return out(run(live.save))

    @mcp.tool(annotations=_read("How to use a stock device"))
    def live_device_guide(ctx: Context, device: str | None = None, role: str | None = None) -> str:
        """How to use one of Live's stock devices: what it is for, every control by the name live_set takes, starting
        values by role, pro settings seen in producers' sessions, and the traps. Read it before setting up a device
        you have not used in this set. role (stab, pad, chord-chop, arp, lead, bass-top, dub-throw, texture, build,
        drums, vocal, bus, master) returns just that recipe and the device's pitfalls. No device lists the devices
        covered, with the roles each has. Reads docs/devices/ in the MCP server; Live is not touched.

        Examples:
          live_device_guide()                              -> [{"device": "Arpeggiator", "class": "MidiArpeggiator", ...}, ...]
          live_device_guide("Arpeggiator", role="arp")     -> the arp recipe: "Synced Rate": "1/16", "Gate": "60 %", ...
          live_device_guide("Simpler")                     -> the whole Simpler guide
        """
        from MCP_Server import device_guide as G

        if device is None:
            if role:
                raise ToolError("name a device for role='%s'; live_device_guide() lists them" % role)
            return out(run(G.covered))
        return run(lambda: G.guide(device, role))

    @mcp.tool(annotations=_write("Create, duplicate, delete, rename or move tracks", destructive=True, idempotent=False))
    def live_tracks(ctx: Context, action: Literal["create", "duplicate", "delete", "rename", "move"],
                    track: str | None = None, name: str | None = None,
                    kind: Literal["midi", "audio", "return"] = "midi", in_group: str | None = None,
                    moves: list[dict[str, str]] | None = None, dry_run: bool = False) -> str:
        """Create, duplicate, delete or rename a track by name, or move one into a group.

        create makes a `kind` track named `name`, right after `track` (or at the end); with in_group
        (a group track's name) instead, inside that group, so it can route to the group's bus: a track
        created after a group's last track lands outside it, so the new track goes just before the
        group's last track and is checked: if Live put it elsewhere it is deleted again and the error
        says where. duplicate copies `track` with its devices and clips, the copy named `name`, right
        after it; delete removes `track`; rename names `track` `name`. A created or copied track that
        sits in a group reports it as group. Routing and mixer settings are in live_set.

        move puts `track` into the group `in_group`. Live's API has no move, so the track is rebuilt:
        a new track in the group (before its last track) gets the arrangement clips, session clips,
        devices (order, names, on/off, every parameter) and mixer (volume, pan, sends, output and input
        as they were, monitor, mute, solo, arm, colour); then every copied property is read back against
        the original. All the same: the original is deleted and the new track takes its name
        ("moved": true, "checked": how many properties). Any difference: the copy is deleted, the
        original stays untouched, and "differences" lists them ("moved": false). It is exact or not done,
        so it refuses, before anything is made: while Live plays; a track with an instrument, plug-in,
        rack or any device other than EQ Eight, Utility, Phaser-Flanger, Auto Filter (sidechain off),
        Compressor, Limiter, Reverb, Echo (a fresh Simpler exposes 63 of the source's 83 parameters;
        Delay, Saturator and Glue Compressor keep switches outside their parameters); a track with
        automation (Live's API cannot read or copy arrangement lanes: the saved set's lanes are checked
        too, and a set with unsaved changes gets a warning that they could not be ruled out); clips with
        envelopes; a frozen track; a track another track takes its input from, plays into or is keyed
        by. The error names the device or reason and says "move it by hand: drag it into the group".
        moves=[{"track": ..., "in_group": ...}, ...] moves several in one call, each on its own: the
        answer has a row per move, a refused one with its reason, and the others are still moved.
        dry_run=True only says whether each can be moved and what would be copied. Needs allow.delete.

        Examples:
          live_tracks("duplicate", track="BASS MID", name="BASS MID 2")
          live_tracks("create", kind="audio", track="DRUMS", name="RESAMPLE")
          live_tracks("create", kind="audio", in_group="🥁 DRUMS", name="TOP CLAP")   -> {"group": "🥁 DRUMS", ...}
          live_tracks("rename", track="Audio 3", name="TOPS")
          live_tracks("move", track="TOP CLAP", in_group="🥁 DRUMS")   -> {"moved": true, "checked": 212, ...}
          live_tracks("move", moves=[{"track": "SHAKER", "in_group": "🥁 DRUMS"}, {"track": "PAD", "in_group": "🎹 MUSIC"}])
        """
        if action == "move":
            return out(run(lambda: live.tracks("move", track=track, in_group=in_group, moves=moves, dry_run=dry_run)))
        return out(call("live_tracks", action=action, track=track, name=name, kind=kind, in_group=in_group))

    @mcp.tool(annotations=_write("Transport, tempo, loop and song settings", destructive=False, idempotent=True))
    def live_transport(ctx: Context, play: bool | None = None, position_bar: float | None = None,
                       locator: str | None = None, loop_bars: str | None = None, loop: bool | None = None,
                       tempo: float | None = None, metronome: bool | None = None, record: bool | None = None,
                       back_to_arrangement: bool | None = None, launch_quantization: str | None = None,
                       groove_amount: str | float | None = None, swing_amount: str | float | None = None,
                       root: str | None = None, scale: str | None = None, punch_in: bool | None = None,
                       punch_out: bool | None = None, count_in: str | None = None) -> str:
        """Set any of tempo, loop brace (bars, inclusive), loop on/off, metronome, playhead (position_bar, or
        locator: jump to a locator by name, while stopped), arrangement record on/off, Back to Arrangement (stops
        every Session clip, then all tracks follow the arrangement), launch quantization ("1 Bar", "1/16", "None"),
        the groove pool's global amount and the record swing ("40 %"), the song's root ("F", "Bb") and scale
        ("Minor"), punch in/out, count-in ("None", "1 Bar", "2 Bars", "4 Bars") and play/stop. Then reports the
        transport: playing, recording, position bar, tempo, signature, loop, metronome, launch quantization, groove,
        swing, scale, punch, count-in, and "session" when tracks play Session clips. All arguments are checked
        before any is applied. Called with nothing, it only reports.

        Examples:
          live_transport()                                        -> is it playing, where, what tempo
          live_transport(loop_bars="17-208", loop=True, position_bar=17, play=True)
          live_transport(play=False, record=False)               -> stop, and Arrangement Record off
          live_transport(back_to_arrangement=True)               -> before any recording or automate pass
          live_transport(locator="DROP 2", launch_quantization="1 Bar", root="F", scale="Minor")
        """
        return out(run(lambda: live.transport(play=play, position_bar=position_bar, locator=locator,
                                              loop_bars=loop_bars, loop=loop, tempo=tempo, metronome=metronome,
                                              record=record, back_to_arrangement=back_to_arrangement,
                                              launch_quantization=launch_quantization, groove_amount=groove_amount,
                                              swing_amount=swing_amount, root=root, scale=scale, punch_in=punch_in,
                                              punch_out=punch_out, count_in=count_in)))

    @mcp.tool(annotations=_write("Hand Live back to Marc", destructive=True, idempotent=True))
    def live_handback(ctx: Context) -> str:
        """Hand Live back after a job, in one call: stop the transport, Arrangement Record and the overdubs off,
        disarm every track, unsolo, delete the recorder's leftover REC tracks ("REC <a track>" with no arrangement
        clip), and Back to Arrangement. CAND tracks, CANDIDATES scenes and any other REC-named track are left and
        listed (Marc may still be choosing). Returns fixed (what it changed), left (what it did not, and why;
        saving is live_save) and the transport state.

        Example:
          live_handback()   -> {"fixed": ["stopped the transport", "unsoloed 'SERUM'", "Back to Arrangement"], "left": [...]}
        """
        return out(run(live.handback))

    @mcp.tool(annotations=_write("Arrangement locators", destructive=True, idempotent=True))
    def live_locators(ctx: Context, action: Literal["list", "set", "delete"] = "list", bar: float | None = None,
                      name: str | None = None, locator: str | None = None,
                      locators: list[dict[str, Any]] | None = None) -> str:
        """List, add, rename or delete the arrangement locators (the section markers live_overview reads).

        set with bar and name names the locator at that bar, adding one if there is none; set with
        locator (its current name) and name renames it; set with locators=[{"bar": 97, "name": "BREAK"}, ...]
        does a whole list in one call (all checked first). delete takes bar or locator. Live adds and removes
        locators at the playhead, so adding or deleting needs playback stopped; the playhead goes back where it
        was afterwards. Waits until Live has placed every one. Returns all locators.

        Examples:
          live_locators()
          live_locators("set", bar=97, name="BREAK")
          live_locators("set", locator="BREAK", name="BREAK 1")
          live_locators("set", locators=[{"bar": 1, "name": "START"}, {"bar": 97, "name": "BREAK"}, {"bar": 209, "name": "END"}])
        """
        return out(run(lambda: live.locators(action, bar=bar, name=name, locator=locator, locators=locators)))

    @mcp.tool(annotations=_read("Search Live's browser"))
    def live_browser_find(ctx: Context, name: str = "", contains: str = "", roots: list[str] | None = None,
                          limit: int = 10, refresh: bool = False) -> str:
        """Search Live's browser inside Live: by name (ignoring case and a preset's extension, so "Basic Organ
        Bass" finds "Basic Organ Bass.adv"), or by a case-insensitive part of a name. roots: sounds, drums,
        instruments, audio_effects, midi_effects, plugins, user_folders, packs, samples (default all, sounds
        first), six levels down, which reaches a pack's presets (pack / Sounds / Suitcase Piano / preset).

        Live walks its browser on its own main thread, a slice per tick and only while the transport is stopped,
        into an index kept for the session, so a second search answers at once. This call waits (up to 20 s)
        until every root is indexed or `limit` matches are found; "not_searched" names the roots it could not
        reach yet (ask again), "paused" says when Live is playing. refresh=True rebuilds the index after a pack or
        plug-in is added. Each match gives a path and a uri, both of which live_load takes as item; the uri stays
        valid when packs are added.

        Examples:
          live_browser_find(name="Basic Organ Bass")
          live_browser_find(name="Serum 2", roots=["plugins"])
          live_browser_find(contains="tape", roots=["audio_effects", "plugins"])
          live_browser_find(contains="suitcase", roots=["packs"])
            -> {"path": "app.browser.packs.children.11.children.2.children.0.children.3", "name": "Suitcase Blender.adg", "uri": "..."}
          then live_load("KEYS", "<that uri or path>")
        """
        return out(run(lambda: live.browser_find(name, contains, roots=roots, limit=limit, refresh=refresh)))

    @mcp.tool(annotations=_write("Load a device, plugin or preset", destructive=False, idempotent=False))
    def live_load(ctx: Context, track: str, item: str, scene: str | int | None = None, bar: float | None = None,
                  clip: dict[str, Any] | None = None, replace: bool = False) -> str:
        """Load something onto a track.

        Without scene or bar: a device, plugin, preset or sample from Live's browser, at the end of the
        track's chain (Live inserts after the selected device, so the last one is selected first). Found by
        exact name inside Live, searching the first few thousand items a few folders deep, or by any path
        or uri from live_browser_find. Returns the track's devices after loading. The selected track and device
        are put back afterwards, so Marc's view stays where it was.

        A plug-in preset, so a plug-in arrives with its patch and not an init sound: item is the absolute path
        of a .vstpreset under ~/Library/Audio/Presets/<Vendor>/<Plug-in>/ (Live lists it under Plug-ins / VST3 /
        <Vendor> / <Plug-in>, a subfolder's files directly there), or a browser path
        "plugins/VST3/<Vendor>/<Plug-in>/<preset>". replace=True first deletes the track's devices named like the
        plug-in (the init instance), after the preset was found. The instrument lands first in the chain. Live
        may add it a tick later: the call polls the track's devices for up to 5 s and returns the chain. The
        selection stays on the track (the plug-in lands on whatever track is selected then). A hand-built .adv
        wrapping a set's <PluginDevice> loads nothing: write a .vstpreset instead.

        With scene (name, or number from 1) or bar: item is the absolute path of an audio file, placed on
        an audio track as a new clip in that empty session slot, or in the arrangement starting at that bar.
        clip sets the new clip's properties in the same call, by their Live names: pitch_coarse
        (semitones), pitch_fine (cents), warping (true/false), warp_mode, gain, name, looping. If Live
        refuses one, the new clip is removed again and the error says which.

        Examples:
          live_load("BASS MID", "EQ Eight")
          live_load("KEYS", "app.browser.packs.children.11.children.2.children.0.children.3")   -> a pack preset, by its path
          live_load("PERC", "/Users/me/Splice/perc_loop_126.wav", scene="DROP 1", clip={"pitch_coarse": -2, "warping": True})
          live_load("VOX", "/Users/me/Stems/vox_chop.wav", bar=97, clip={"name": "Vox chop"})
          live_load("D BASS", "/Users/me/Library/Audio/Presets/Xfer Records/Serum 2/Mac White HDP/HDP · BASS.vstpreset",
                    replace=True)   -> Serum 2 with that patch, in place of the init Serum 2
        """
        return out(run(lambda: live.load(track, item, scene=scene, bar=bar, clip=clip, replace=replace)))

    @mcp.tool(annotations=ToolAnnotations(title="Bring a Splice Stack in", readOnlyHint=False, destructiveHint=False,
                                          idempotentHint=False, openWorldHint=True))
    def live_stack(ctx: Context, url: str, scene: str | int = "GROOVE A", allow_missing: bool = False,
                   dry_run: bool = False) -> str:
        """A Splice Stack into the open set as it sounds on Splice, in one call. url is the stack's share link.

        Reads the share page (name, BPM, key; per layer its file, type, bars, pitch offset, volume, mute) and
        finds each layer's file by name under ~/Splice, ~/Music/Samples and the Samples folder next to the
        saved set. A layer not on disk is listed under "missing" with its asset uuid, and then nothing in Live
        is changed: each costs a Splice credit, so ask Marc, download and call again (it never downloads;
        allow_missing=True loads the layers that are there). dry_run=True reads and plans only.

        Then: tempo and scale from the stack; an audio track per layer, named by role (DRUM LOOP, SHAKER LOOP /
        PERC LOOP, BASS LOOP, CHORD LOOP, MUSIC LOOP, SYNTH LOOP, LEAD LOOP, VOX LOOP, FX LOOP; an existing
        track of that name is used only when it has no clip and no device, else a new one is numbered,
        "DRUM LOOP 2": a layer's track carries nothing) in its template group, output
        straight to SUB LIMITER, fader -6 dB; the file in `scene` with the layer's pitch, warp and loop on, clip
        gain 20·log10(volume), warp mode Beats (unpitched) or Complex Pro, muted when the layer is. Each clip's
        loop length is then read back against the layer's bars; "check" names any that differs, and any stack
        track that has a device on it (an EQ or filter there cuts the loop). Returns the
        stack's name, bpm and key, a row per layer (track, file, pitch, gain, bars_ok) and "missing".

        Examples:
          live_stack("https://splice.com/sounds/stacks/share/house/light-maybe/98ab3f55-...", dry_run=True)
          live_stack("https://splice.com/sounds/stacks/share/house/light-maybe/98ab3f55-...", scene="GROOVE A")
        """
        return out(run(lambda: live.stack(url, scene=scene, allow_missing=allow_missing, dry_run=dry_run)))

    @mcp.tool(annotations=_write("Draw automation into a Session clip", destructive=True, idempotent=True))
    def live_clip_envelope(ctx: Context, target: str, scene: str | int, points: list[list[float | str]],
                           shape: Literal["linear", "hold"] = "linear", clear: bool = False) -> str:
        """Draw automation into the SESSION clip in scene on target's track, for jams and tests: live_clips("to_arrangement")
        does NOT carry the envelope (measured in Live 24.11.2026), so for an arranged track use live_automate(saved=True) on
        the instrument's Transpose. target "Track / Device / Param"; points [[beat, value], ...]
        with beats from the clip's start (0 = its first beat) and values as Live shows them. shape "linear" ramps in
        1/64-beat steps between the points, "hold" keeps each value until the next; the last value holds to the clip's end.
        clear empties the parameter's envelope first. Every point is read back; a difference is an error.
        A MIDI pitch bend is no parameter and can't be drawn: bend the instrument's Transpose instead.

        Example: a note at beat 2.5 bent up 1.79 st over a 16th and held, then back on beat 3 ->
          live_clip_envelope("BEND TEST / Operator / Transpose", scene=1, points=[[0, "0 st"], [2.5, "0 st"], [2.75, "+1.79 st"], [2.99, "+1.79 st"], [3, "0 st"]])
        (two points with one value make a hold; the step from 2.99 back to 0 is 0.01 beat long)
        """
        return out(call("live_clip_envelope", target=target, scene=scene, points=points, shape=shape, clear=clear))

    @mcp.tool(annotations=_write("Warp an audio clip straight", destructive=True, idempotent=True))
    def live_warp(ctx: Context, track: str, bpm: float, first_beat_s: float = 0.0, bar: float | None = None,
                  scene: str | int | None = None) -> str:
        """Warp an audio clip straight at one tempo from its first downbeat: what Clear All Warp Markers,
        Set 1.1.1 Here, Warp From Here (Straight) and Seg. BPM do by hand. The clip is the arrangement clip
        that STARTS at bar, or the session clip in scene (name, or number from 1). Every old warp marker
        goes; first_beat_s lands on beat 0 (the clip's start) and every later beat follows 60/bpm seconds
        apart: one marker on the first beat, one on the last whole beat in the file. The clip's start is
        set to the first beat, its end to that last beat. If Live refuses a step or puts a marker elsewhere,
        the old markers are put back and the error says so. Returns the markers before and after,
        [seconds, beat] each.

        first_beat_s is seconds into the file AS LIVE READS IT. Live does not skip an MP3's encoder delay
        when the file has no LAME tag, while Rekordbox grids, soundfile and librosa do: for such an MP3
        add ffprobe's start_time (e.g. 0.025057 s) to a Rekordbox first-beat time, or the kick lands
        ~25 ms late.

        Examples:
          live_warp("REF FULL", bar=1, bpm=126, first_beat_s=0.135)    -> a reference from its Rekordbox grid
          live_warp("PERC", scene="DROP 1", bpm=124)                     -> a loop that starts on its downbeat
          live_warp("VOX", bar=97, bpm=122.5, first_beat_s=1.48)         -> an acapella whose first beat is 1.48 s in
        """
        return out(call("live_warp", track=track, bpm=bpm, first_beat_s=first_beat_s, bar=bar, scene=scene))

    @mcp.tool(annotations=_write("Set up a Simpler", destructive=True, idempotent=True))
    def live_simpler(ctx: Context, simpler: str, sample: str | None = None, start_ms: float | None = None,
                     end_ms: float | None = None, warp: bool | None = None,
                     mode: Literal["classic", "one-shot", "slicing"] | None = None, fade_in: str | None = None,
                     fade_out: str | None = None, trigger: Literal["Trigger", "Gate"] | None = None) -> str:
        """Set what a Simpler plays: load a sample file into it, the visible start/end in ms (S Start and
        S Length go back to 0 / 100 % so nothing is cut twice), warp, mode, fades ("80 ms") and trigger.
        sample= replaces the Simpler's sample; Simpler keeps its own Volume. Returns what it now shows.

        Examples:
          live_simpler("KICK / Simpler", sample="/Users/me/Samples/kick 04.wav", mode="one-shot", fade_out="0.10 ms")
          live_simpler("VOX / Simpler", start_ms=1200, end_ms=2650, warp=False)
        """
        return out(call("simpler_region", target=simpler, sample=sample, start_ms=start_ms, end_ms=end_ms, warp=warp,
                        mode=mode, fade_in=fade_in, fade_out=fade_out, trigger=trigger))

    @mcp.tool(annotations=_write("Write arrangement automation", destructive=True, idempotent=True))
    def live_automate(ctx: Context, lanes: list[Lane], saved: bool = False, open_set: bool = True) -> str:
        """Record automation into the arrangement: each lane is a target (a parameter, "Track / pan" or
        "Track / send A"), points [[bar, value], …] with values as Live shows them, and a shape: linear
        (default), ease, or ease-log (for frequencies); a fade from or to "-inf dB" eases the knob's
        position. A mixer volume is refused: fades and rides go on a Utility's Output (its gain), so the fader stays
        free. Live plays only the bars that move, with Arrangement Record and Automation Arm on, moving
        the knobs the way Push writes automation; Cmd+Z undoes it. Returns at once: poll
        live_automate_status until state is done.

        A knob moves only on Live's ticks, about 10 a second: a jump (two points closer than a tick) lands on the
        last tick before its time, up to one tick (about 0.1 s) early, never late. For steps exact to the beat, use
        saved=True; to see where a pass's steps landed, save the set and call live_automation(plan=lanes).

        Refused while a track plays Session or Back to Arrangement is lit (Arrangement Record would write those
        tracks over their clips), or while Arrangement Record, MIDI Arrangement Overdub or Session Overdub is on.
        A pass that changed any arrangement clip anyway is undone until the clips match again and ends in state
        "error", naming the tracks in "touched", with "repaired" saying whether the undo got there.

        Live's API cannot delete arrangement automation. A lane with clear ("41-57", or "all" for the whole
        song) instead of points records a flat line over those bars, at value or at what the parameter
        holds now; it is allowed on a mixer volume, to undo an old fade there.

        Examples:
          live_automate([{"target": "PAD / Auto Filter / Frequency", "points": [[89, "900 Hz"], [97, "20 kHz"]],
                          "shape": "ease-log"}])
          live_automate([{"target": "TOPS / Utility / Output", "points": [[96, "0 dB"], [97, "-inf dB"]]}])
          live_automate([{"target": "PAD / volume", "clear": "41-57", "value": "-4 dB"}])   -> a flat line

        saved=True writes the same lanes in seconds and to the beat into a copy of the saved set,
        "<set> [auto <date time>].als" beside it, and opens that copy in Live, which keeps working there (Cmd+S
        saves into it; the set itself stays as it was, with a copy in Backup/Before automate). Refused unless the
        set was saved after its last change, as Live's undo journal shows: Live would ask "Save changes?" before
        switching. A set just opened counts as changed (its plug-ins record steps while loading), so save once
        first. open_set=False writes the copy without opening it. A lane may also be {"target": ..., "clear": "all"},
        which removes it. Devices inside racks, switches and menus stay with the recording.

          live_automate([{"target": "PAD / Utility / Output", "points": [[41, "-inf dB"], [57, "-4 dB"]]}], saved=True)
        """
        return out(run(lambda: live.automate(lanes, saved=saved, open_set=open_set)))

    @mcp.tool(annotations=_read("Read arrangement automation"))
    def live_automation(ctx: Context, target: str | None = None, plan: list[Lane] | None = None) -> str:
        """Every arrangement automation lane, read from the saved set without playing: target, the value before
        the song, and its breakpoints as [bar, shown value]. target narrows it to a track ("PAD"), a device
        ("PAD / Utility") or one lane ("PAD / send A"). A lane recorded in real time is thinned to the points
        that shape it (within 0.5 dB, a quarter tone, or 0.5 % of the range). It reads the last save: "state"
        says "unsaved" when Live has changed the set since.

        plan= (the lanes given to live_automate) checks their steps instead (two points under a 16th apart): "off"
        names lane and bar of every step the saved lanes put more than 1/64 bar late, more than 0.25 s early, or
        nowhere.

        Examples:
          live_automation("PAD")         -> PAD / Utility / Output, PAD / send A, … with [[41, "-inf dB"], [57, "-4.0 dB"]]
          live_automation("VOX LEAD / send E")
          live_automation(plan=[{"target": "KICK / Auto Filter / Frequency", "points": [[47.99, "20 Hz"], [48, "150 Hz"]]}])
            -> {"off": ["KICK / Auto Filter / Frequency: the step at bar 48 lands 0.045 bars late, at 48.040"]}
        """
        return out(run(lambda: live.automation(target, plan=plan)))

    @mcp.tool(annotations=_read("Automation recording progress"))
    def live_automate_status(ctx: Context) -> str:
        """How live_automate is doing: state running | done | error, the spans (bars) it records and which one
        is recording now, and tick_beats: Live's tick as the pass measured it, the most a step lands early.

        Example: live_automate_status()  -> {"state": "done", ...}
        """
        return out(run(live.automate_status))

    @mcp.tool(annotations=_write("Meter every track over bars", destructive=False, idempotent=True))
    def live_meters(ctx: Context, bars: str, tracks: list[str] | None = None, follow: bool = False,
                    kick: str | None = None, response_format: Format = "concise") -> str:
        """Levels without recording: plays the bars once and reads every track's, group's, return's and the master's
        output meter (post-fader) inside Live 20-30 times a second, then stops and puts the playhead back. Takes as
        long as the bars play. Per track: level (the mean), peak and an envelope per beat ("concise": per bar), in dB
        on Live's meter scale (the fader's; not LUFS), in the mixer's hierarchy: groups and ungrouped tracks loudest
        first, each group's tracks under it. A track with Kickstart or a sidechained compressor gets its pump: the dip
        in dB on each kick and how long until it is back within 1 dB, against the kick group (else the kick track;
        or `kick`); the median over the kicks the track sounds across, with the IQR of the dips, and "not
        measurable" when it sounds across fewer than half (a sparse bass: its gaps are not a duck). tracks narrows the answer (a group brings its tracks); every track is metered either way.
        Refused while anything is soloed, and while the transport plays inside or past the bars; playing before
        them it follows on its own (note says so), as follow=True does: meters the bars as Live plays through them
        and touches nothing. "silent" lists the tracks that read silent, silent_why why the set says some are not
        heard; a track in a loud group that reads silent while the set says it is heard is listed under
        "unreliable" instead: the meter failed, so record it (dj produce record) for its level.

        Examples:
          live_meters("49-64")                                  -> the drop: what is loudest, what pumps how much
          live_meters("81-88", tracks=["🎸 BASS", "PAD"])
          live_meters("97-112", follow=True)                    -> while Marc plays the set
        """
        from MCP_Server import meters as M

        s = run(lambda: live.meters(bars, tracks=tracks, follow=follow, kick=kick))
        return out(M.concise(s) if response_format == "concise" else s)

    @mcp.tool(annotations=_write("Anything else in Live's object model", destructive=True, idempotent=False))
    def live_lom(ctx: Context, op: Literal["get", "set", "call", "batch"], path: str | None = None,
                 value: Any = None, value_path: str | None = None, args: list[Any] | None = None,
                 fields: list[str] | None = None, ops: list[dict[str, Any]] | None = None,
                 continue_on_error: bool = False) -> str:
        """The escape hatch: Live's object model by path, for what no other live_* tool covers.

        A path walks from the Song ("app." from the Application): dotted attributes, numbers for
        positions, [Name] for an element by name (a dot or slash inside brackets is part of the name),
        [@49] for the arrangement clip at bar 49. An attribute of a list reads it on every element.
        get reads (a parameter comes with its shown value; fields reads several things per element);
        set writes a property (a parameter path takes a shown value; an option property such as
        output_routing_type takes the option's name; value_path assigns another object); call runs a
        method with args ({"$path": ...} passes an object); batch runs ops in one round trip, each op
        {"op": "get"|"set"|"call"|"set_param" or any live_* command name, ...its fields}.

        Examples:
          live_lom("get", path="tracks", fields=["name", "is_frozen", "output_routing_type.display_name"])
          live_lom("set", path="tracks[SUB].arrangement_clips[@113].color_index", value=12)
          live_lom("call", path="tracks[BASS MID].delete_device", args=["EQ Eight"])   # by name, never position
          live_lom("batch", ops=[{"op": "call", "path": "undo"}, {"op": "get", "path": "tracks[PAD].devices.name"}])
        """
        return out(run(lambda: live.lom(op, path=path, value=value, value_path=value_path, args=args, fields=fields,
                                        ops=ops, continue_on_error=continue_on_error)))

    @mcp.tool(annotations=_write("Reload the Remote Script handlers", destructive=False, idempotent=True))
    def live_reload_handlers(ctx: Context) -> str:
        """Reload the Remote Script's handler code inside Live after deploy.sh copied a new version,
        without restarting Live. Run it only when asked to deploy.

        Example: live_reload_handlers()
        """
        return out(call("reload_handlers"))
