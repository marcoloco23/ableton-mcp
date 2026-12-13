"""Live: one client for the Remote Script, so every caller gets the same waits, guards and errors.

Why (29.11.2026, W1.2b): on 28-29.11 the assistant drove Live through 134 raw send_command heredocs and 0 MCP
calls. The guards that lived only inside the MCP tools never ran for those: the locator poll (Live adds a locator
on a later tick), the meters polling and its stop, the live_load memory stop (26.11: a rack ran Live to ~167 GB),
the long-job timeouts and the honest "not finished" errors. They live here now. MCP_Server/tools/live.py is a thin
face over this class, and python scripts and dj produce use the same object.

Usage:
    from MCP_Server.client import Live
    live = Live()                                    # its own connection to Live (localhost:9877)
    live.overview()["sections"]
    live.changes()["changes"]                        # what changed since the last read: "D Kick: unmuted"
    live.seats("🥁 DRUMS")["flags"]                  # "3 hats play in GROOVE A: …", dead and empty seats
    live.locators("set", bar=21, name="GROOVE A")    # returns once Live has put the locator down
    live.meters("49-64")["tracks"]                   # plays the bars, polls, returns the analysed levels
    live.automate(lanes, wait=True)                  # starts the pass and polls until it is done
    live.save()                                      # Cmd+S, confirmed by the set's own .als on disk
    live.lom("get", path="tracks", fields=["name"])
    live.stack("https://splice.com/sounds/stacks/share/...")  # a Splice Stack in as the stack; reports what is missing
    live.send_command("lom_get", {"path": "tempo"})  # code written for a raw AbletonConnection takes a Live too

Methods are named like the MCP tools without "live_" and take the same arguments; they return Live's answer as
a dict (the tools only add text formatting). Errors:
- AbletonError: Live refused; its message, word for word.
- TimeoutError: the job is not finished (Live may still be working on it): read the state before retrying.
- LiveUnavailable: no answer at all, after one reconnect: is Live open with AbletonMCP on as a control surface?
- ValueError: the arguments are wrong; nothing was sent.
"""
from __future__ import annotations

import time
from typing import Any, Callable

from MCP_Server import live_memory
from MCP_Server.connection import AbletonError, NotSent, open_connection

# The Remote Script's own waits when it has no script_info to tell them (before the handshake shipped): the jobs
# dispatch._LONG gives 60 s (live_scenes, duplicate copying every clip, and live_warp, marker by marker, joined it
# on 29.11.2026 after getting only 15 s here while Live worked on them longer). Keep the two tables alike.
LONG = ("lom_batch", "live_batch", "get_project_overview", "live_overview", "live_audit", "live_snapshot", "live_heard",
        "live_track", "live_notes_read", "live_notes_write", "live_clips", "live_load", "live_scenes", "live_warp",
        "live_tracks")
SCRIPT_LONG_S, SCRIPT_DEFAULT_S = 60.0, 10.0
MARGIN_S = 5.0  # the socket waits this much longer than Live's main thread, so Live's own "Timeout" reply comes first


class LiveUnavailable(ConnectionError):
    """No answer from Live at all (nothing listens, or the link broke mid-command)."""


def script_wait(info: dict | None, command: str) -> float:
    """Seconds the Remote Script gives `command` on Live's main thread. From the handshake when the script sent
    its table: {"timeouts": {"<cmd>": s, ..., "default": s}} or {"long": [...], "long_s": s, "default_s": s};
    else the table above."""
    info = info if isinstance(info, dict) else {}
    table = info.get("timeouts")
    if isinstance(table, dict):
        if command in table:
            return float(table[command])
        if "default" in table:
            return float(table["default"])
    long = info.get("long")
    if isinstance(long, (list, tuple)):
        return float(info.get("long_s", SCRIPT_LONG_S)) if command in long else float(info.get("default_s",
                                                                                              SCRIPT_DEFAULT_S))
    return SCRIPT_LONG_S if command in LONG else SCRIPT_DEFAULT_S


def _grid_rows(grid: str, start_bar: int) -> list[list[float]]:
    """Grid notation (4/4, 16 steps a bar) -> note rows from start_bar."""
    from MCP_Server.grid_notation import parse_grid

    rows = []
    for n in parse_grid(grid):
        at = float(n["start_time"])
        rows.append([start_bar + int(at // 4), round(at % 4 + 1, 6), n["pitch"], n["duration"], n.get("velocity", 100)])
    return rows


class Live:
    """The open Live set. connection: None (its own connection to host:port), a function returning a connection
    (the MCP server's get_ableton_connection), or a connection object (anything with send_command)."""

    def __init__(self, connection: Any = None, host: str = "localhost", port: int = 9877,
                 sleep: Callable[[float], None] | None = None, clock: Callable[[], float] | None = None):
        self.host, self.port, self._conn = host, port, None
        if connection is None:
            self._get = self._own
        elif hasattr(connection, "send_command"):
            self._get = lambda: connection
        else:
            self._get = connection
        self._sleep_fn, self._clock_fn = sleep, clock

    # -- the wire ---------------------------------------------------------------------------------------------
    def _own(self) -> Any:
        if self._conn is None or self._conn.sock is None:
            self._conn = open_connection(self.host, self.port)
        return self._conn

    def _sleep(self, s: float) -> None:
        (self._sleep_fn or time.sleep)(s)  # resolved per call, so a patched time.sleep is honoured

    def _clock(self) -> float:
        return (self._clock_fn or time.monotonic)()

    def timeout(self, command: str, conn: Any = None) -> float:
        """Seconds this side waits for `command`: the script's own wait plus MARGIN_S."""
        return script_wait(getattr(conn, "info", None), command) + MARGIN_S

    def send_command(self, command: str, params: dict | None = None, timeout: float | None = None) -> Any:
        """One command, as AbletonConnection.send_command takes it, with this client's timeouts and errors.
        A command that never reached Live (a stale socket after a Live restart) is sent once more on a fresh
        connection; one that reached Live is never sent twice."""
        params = params or {}
        for attempt in (1, 2):
            try:
                conn = self._get()
                return conn.send_command(command, params, timeout=timeout or self.timeout(command, conn))
            except AbletonError as e:
                msg = str(e)
                if msg.startswith("Timeout"):  # the script's main-thread wait ran out: not finished, not refused
                    if "read the state" not in msg:
                        msg += ". Live may still be finishing it; read the state before retrying."
                    raise TimeoutError(msg) from e
                raise
            except TimeoutError:
                raise
            except NotSent as e:
                if attempt == 1:
                    continue
                raise LiveUnavailable(f"Live did not answer ({e}). Is Live open with AbletonMCP on as a control "
                                      "surface?") from e
            except Exception as e:
                raise LiveUnavailable(f"Live did not answer ({e}). Is Live open with AbletonMCP on as a control "
                                      "surface?") from e

    def call(self, command: str, **params: Any) -> Any:
        """send_command with the arguments that are not None."""
        return self.send_command(command, {k: v for k, v in params.items() if v is not None})

    def script_info(self) -> dict:
        """What the Remote Script said about itself at connect (build, timeouts); {} before the handshake."""
        return getattr(self._get(), "info", None) or {}

    # -- reading ----------------------------------------------------------------------------------------------
    def overview(self, response_format: str = "concise") -> dict:
        return self.call("live_overview", response_format=response_format)

    def audit(self) -> dict:
        return self.call("live_audit")

    def snapshot(self) -> dict:
        """The set in a few facts per track (Remote Script live_snapshot, read-only); changes and seats read it."""
        return self.call("live_snapshot")

    def changes(self) -> dict:
        """What changed since the last stored read of this set, in plain lines; stores this read
        (MCP_Server/snapshot.py). The first read of a set only stores."""
        from MCP_Server import snapshot as S

        return S.changes(self.snapshot())

    def seats(self, group: str | None = None) -> dict:
        """One row per track (of a group, or the whole set): role, what it plays, muted, scenes, arrangement, output;
        then the flags (MCP_Server/snapshot.py). Stores nothing."""
        from MCP_Server import snapshot as S

        return S.seats(self.snapshot(), group)

    def heard(self, bars: str | None = None, scene: str | int | None = None, tracks: list[str] | None = None) -> dict:
        return self.call("live_heard", bars=bars, scene=scene, tracks=tracks)

    def track(self, track: str, response_format: str = "concise") -> dict:
        return self.call("live_track", track=track, response_format=response_format)

    def notes_read(self, track: str, bars: str | None = None, scene: str | int | None = None,
                   response_format: str = "concise") -> dict:
        return self.call("live_notes_read", track=track, bars=bars, scene=scene, response_format=response_format)

    def focus(self) -> dict:
        return self.call("live_focus")

    def browser_find(self, name: str = "", contains: str = "", roots: list[str] | None = None, limit: int = 10,
                     refresh: bool = False, wait_s: float = 20.0) -> dict:
        """Live indexes its browser on its main thread a slice per tick (W1.9), so each answer may be partial; this
        asks again until every root is indexed or `limit` matches are found, up to wait_s, and says in "stopped"
        which roots it could not reach."""
        body = dict(name=name or None, contains=contains or None, roots=roots, limit=limit)
        result = self.call("browser_find", refresh=refresh or None, **body)
        deadline = self._clock() + wait_s
        while not result.get("complete") and len(result.get("matches", [])) < limit and self._clock() < deadline:
            self._sleep(0.25)
            result = self.call("browser_find", **body)
        if not result.get("complete") and len(result.get("matches", [])) < limit:
            result["stopped"] = ("after %g s the index had not reached %s; ask again to search them as it grows"
                                 % (wait_s, ", ".join(result.get("not_searched") or [])))
        return result

    def automation(self, target: str | None = None, plan: list[dict] | None = None) -> dict:
        """Arrangement automation from the saved set (MCP_Server/saved_set.py); plan= checks a pass's steps."""
        from MCP_Server import saved_set as S

        return S.steps(self, plan) if plan else S.lanes(self, target)

    def automate_status(self) -> dict:
        return self.call("automate_status")

    def meters(self, bars: str, tracks: list[str] | None = None, follow: bool = False, kick: str | None = None,
               poll: float = 0.5) -> dict:
        """Plays the bars (or follows Live playing them), polls until the job is done, and returns the analysed
        levels in full (MCP_Server.meters.concise shortens them). Raises meters.MetersError on Live's refusal."""
        from MCP_Server import meters as M

        return M.analyse(M.run(self, bars, follow=follow, tracks=tracks, poll=poll, sleep=self._sleep,
                               clock=self._clock), tracks, kick)

    # -- writing ----------------------------------------------------------------------------------------------
    def set(self, changes: list[dict], override: bool = False) -> dict:
        return self.call("live_set", changes=changes, override=override or None)

    def batch(self, jobs: list[dict], preview: bool = False) -> dict:
        return self.call("live_batch", jobs=jobs, preview=preview)

    def notes_write(self, track: str, start_bar: int, bars: int, notes: list | None = None, grid: str | None = None,
                    mode: str = "replace", clip_name: str | None = None, scene: str | int | None = None) -> dict:
        if (notes is None) == (grid is None):
            raise ValueError("give notes or grid, one of the two")
        rows = _grid_rows(grid, start_bar) if grid is not None else notes
        return self.call("live_notes_write", track=track, start_bar=start_bar, bars=bars, notes=rows, mode=mode,
                         clip_name=clip_name, scene=scene)

    def clips(self, action: str, bars: str | None = None, scene: str | int | None = None, track: str | None = None,
              to_bar: int | None = None, times: int = 1, name: str | None = None, groove: str | None = None,
              clip: dict | None = None, overlap: bool = False, ok_if_empty: bool = False, overwrite: bool = False,
              skip_muted: bool = True, clear: bool = False) -> dict:
        return self.call("live_clips", action=action, bars=bars, scene=scene, track=track, to_bar=to_bar, times=times,
                         name=name, groove=groove, clip=clip, overlap=overlap or None, ok_if_empty=ok_if_empty or None,
                         overwrite=overwrite or None, skip_muted=None if skip_muted else False, clear=clear or None)

    def scenes(self, action: str = "list", scene: str | int | None = None, name: str | None = None,
               response_format: str = "concise", to: str | int | None = None, tracks: list[str] | None = None,
               exclude: list[str] | None = None, replace: bool = False) -> dict:
        return self.call("live_scenes", action=action, scene=scene, name=name, response_format=response_format,
                         to=to, tracks=tracks, replace=replace or None, **({"except": exclude} if exclude else {}))

    def tracks(self, action: str, track: str | None = None, name: str | None = None, kind: str = "midi",
               in_group: str | None = None, moves: list[dict] | None = None, dry_run: bool = False) -> dict:
        """action "move" rebuilds `track` inside the group `in_group` (see _move); moves=[{"track", "in_group"}, …]
        does several, each on its own."""
        if action == "move":
            return self._move(moves, track, in_group, dry_run)
        return self.call("live_tracks", action=action, track=track, name=name, kind=kind, in_group=in_group)

    def _move(self, moves: list[dict] | None, track: str | None, in_group: str | None, dry_run: bool) -> dict:
        """Tracks into groups, one Remote Script call a track (handlers/move.py: rebuilt in the group, every copied
        property read back, the original deleted only when all read the same).

        Arrangement automation is the one thing the Remote Script cannot see or copy, so the saved set is read
        first (saved_set.lane_counts): a track with lanes there is refused; a track the file cannot answer for (the
        set has unsaved changes, no file, or no track of that name) is moved with a warning that says so.
        One move (track, in_group): a refusal raises, as from any other tool. A list: each move stands alone, and
        the answer has a row per move, the refused ones with the reason."""
        from MCP_Server import saved_set as S

        single = moves is None
        moves = [{"track": track, "in_group": in_group}] if single else list(moves)
        if not moves or any(not isinstance(m, dict) or not m.get("track") or not m.get("in_group") for m in moves):
            raise ValueError('move needs track and in_group, or moves=[{"track": ..., "in_group": ...}, ...]')
        try:
            saved = S.lane_counts(self)
            lanes, doubt = saved["lanes"], saved["note"]
        except Exception as e:  # no file, no journal, a file that does not parse: the lanes are unknown, not none
            lanes, doubt = {}, f"the saved set could not be read: {e}"
        rows = []
        for m in moves:
            name = str(m["track"])
            key = next((k for k in lanes if k == name), None) or next((k for k in lanes if k.lower() == name.lower()), None)
            try:
                if key and lanes[key]:
                    raise S.Refused(
                        f"'{key}' was not moved into '{m['in_group']}', nothing was changed: it has {lanes[key]} "
                        "arrangement automation lane(s) in the saved set (live_automation lists them), and Live's "
                        "API can neither read nor copy them. To get it there, move it by hand: drag it into the group.")
                row = self.call("live_tracks", action="move", track=name, in_group=m["in_group"], dry_run=dry_run or None)
            except (AbletonError, S.Refused) as e:
                if single:
                    raise
                rows.append({"track": name, "group": m["in_group"], "moved": False, "refused": str(e)})
                continue
            unknown = doubt or (None if key else "the saved set has no track of that name")
            if unknown:
                row.setdefault("warnings", []).append(
                    f"arrangement automation could not be ruled out ({unknown}): Live showed none on the track, and "
                    "any there was is not carried over")
            rows.append(row)
        if single:
            return rows[0]
        return {"action": "move", "moved": [r["track"] for r in rows if r.get("moved")],
                "not_moved": [r["track"] for r in rows if not r.get("moved")], "results": rows}

    def transport(self, play: bool | None = None, position_bar: float | None = None, loop_bars: str | None = None,
                  loop: bool | None = None, tempo: float | None = None, metronome: bool | None = None,
                  record: bool | None = None, locator: str | None = None, back_to_arrangement: bool | None = None,
                  launch_quantization: str | None = None, groove_amount: str | float | None = None,
                  swing_amount: str | float | None = None, root: str | None = None, scale: str | None = None,
                  punch_in: bool | None = None, punch_out: bool | None = None, count_in: str | None = None) -> dict:
        return self.call("live_transport", play=play, position_bar=position_bar, locator=locator, loop_bars=loop_bars,
                         loop=loop, tempo=tempo, metronome=metronome, record=record,
                         back_to_arrangement=back_to_arrangement, launch_quantization=launch_quantization,
                         groove_amount=groove_amount, swing_amount=swing_amount, root=root, scale=scale,
                         punch_in=punch_in, punch_out=punch_out, count_in=count_in)

    def handback(self) -> dict:
        return self.call("live_handback")

    def locators(self, action: str = "list", bar: float | None = None, name: str | None = None,
                 locator: str | None = None, locators: list[dict] | None = None, wait_s: float | None = None) -> dict:
        """List, set or delete locators; locators=[{bar, name}, ...] sets a whole list in one call. Live adds and
        removes a locator at the playhead on a later tick, so the script answers "pending" (with an id per queued
        locator); this polls the list until Live reports every one done (about 4 ticks each, so 3 s plus 1 s a
        locator) and returns all locators, with a warning naming any Live snapped to another bar."""
        result = self.call("live_locators", action=action, bar=bar, name=name, locator=locator, locators=locators)
        if "pending" not in result:
            return result
        ids = result.get("ids") or []
        wanted = len(ids) or 1
        wait_s = wait_s if wait_s is not None else 3.0 + len(ids)
        what = f"the locator at bar {result['bar']:g}" if locators is None and "bar" in result else "the locators"
        deadline = self._clock() + wait_s
        mine, listed = [], {"locators": None}
        while len(mine) < wanted or listed.get("queued"):
            if self._clock() >= deadline:
                raise TimeoutError(f"Live did not finish {what} within {wait_s:g} s; "
                                   f"locators now: {listed['locators']}")
            self._sleep(0.2)
            listed = self.call("live_locators", action="list")
            recent = listed.get("recent", [])
            mine = ([r for r in recent if r.get("id") in ids] if ids else
                    [r for r in recent if abs(r["asked_bar"] - result["bar"]) < 1e-6][-1:])
        errors = [f"bar {r['asked_bar']:g}: {r['error']}" for r in mine if r.get("error")]
        if errors:
            raise AbletonError(f"locators: {'; '.join(errors)}; locators now: {listed['locators']}")
        moved = [f"'{r.get('name', name)}' at bar {r['landed_bar']:g}, not {r['asked_bar']:g}" for r in mine
                 if action == "set" and r.get("action", "set") == "set"
                 and abs(r["landed_bar"] - r["asked_bar"]) > 1e-3]
        if moved:
            listed["warning"] = (f"Live placed {', '.join(moved)} (Live snaps new locators; each is named where "
                                 "it landed)")
        listed.pop("recent", None)
        return listed

    def load(self, track: str, item: str, scene: str | int | None = None, bar: float | None = None,
             clip: dict | None = None, replace: bool = False, wait_s: float = 5.0) -> dict:
        """live_load, stopped with an error when Live's memory runs away after it (26.11.2026: a kept rack ran Live
        to ~167 GB and took the Mac down). A plug-in preset (a .vstpreset path or 'plugins/...') can land on a later
        tick: the reply then says "pending" (the chain's length before) and this polls the track's devices for up to
        wait_s until the plug-in is there, raising TimeoutError when it is not. replace=True first deletes the
        track's plug-in of the same name (an init instance)."""
        before = live_memory.live_memory()
        try:
            result = self.call("live_load", track=track, item=item, scene=scene, bar=bar, clip=clip,
                               replace=replace or None)
            if "pending" in result:
                result = self._landed(result, wait_s)
        except Exception as e:
            stop = live_memory.runaway(before)
            if stop:
                raise RuntimeError(f"{stop} ({e})") from e
            raise
        stop = live_memory.runaway(before)
        if stop:
            raise RuntimeError(stop)
        return result

    def _landed(self, result: dict, wait_s: float) -> dict:
        """Poll a track's devices until its chain is longer than result["pending"] (a plug-in preset landed)."""
        path, deadline = f"tracks[{result['track']}].devices", self._clock() + wait_s
        names = result.get("devices", [])
        while len(names) <= result["pending"]:
            if self._clock() >= deadline:
                raise TimeoutError(f"Live has not put '{result.get('plugin')}' on '{result['track']}' {wait_s:g} s "
                                   f"after loading '{result.get('loaded')}'; its devices: {names}. Read the track "
                                   "before loading again")
            self._sleep(0.25)
            names = [d["name"] for d in self.call("lom_get", path=path, fields=["name"])["value"]]
        result = dict(result, devices=names)
        result.pop("pending")
        return result

    def stack(self, url: str, scene: str | int = "GROOVE A", allow_missing: bool = False,
              dry_run: bool = False) -> dict:
        """A Splice Stack into the set, layer by layer as it sounds on Splice (MCP_Server/stack.py)."""
        from MCP_Server import stack as S

        return S.bring(self, url, scene=scene, allow_missing=allow_missing, dry_run=dry_run)

    def clip_envelope(self, target: str, scene: str | int, points: list, shape: str = "linear",
                      clear: bool = False) -> dict:
        return self.call("live_clip_envelope", target=target, scene=scene, points=points, shape=shape, clear=clear)

    def warp(self, track: str, bpm: float, first_beat_s: float = 0.0, bar: float | None = None,
             scene: str | int | None = None) -> dict:
        return self.call("live_warp", track=track, bpm=bpm, first_beat_s=first_beat_s, bar=bar, scene=scene)

    def simpler(self, simpler: str, sample: str | None = None, start_ms: float | None = None,
                end_ms: float | None = None, warp: bool | None = None, mode: str | None = None,
                fade_in: str | None = None, fade_out: str | None = None, trigger: str | None = None) -> dict:
        return self.call("simpler_region", target=simpler, sample=sample, start_ms=start_ms, end_ms=end_ms, warp=warp,
                         mode=mode, fade_in=fade_in, fade_out=fade_out, trigger=trigger)

    def automate(self, lanes: list[dict], saved: bool = False, open_set: bool = True, wait: bool = False,
                 poll: float = 0.5, max_s: float | None = None) -> dict:
        """Record automation. saved=True writes a copy of the saved set instead (MCP_Server/saved_set.py).
        The recording pass returns at once; wait=True polls automate_status until it is done and raises
        AbletonError when it ended in error (with the tracks it touched and whether the undo repaired them), or
        TimeoutError when it still runs after max_s (default: 4 s a bar, 60 BPM, plus 30 s)."""
        if saved:
            from MCP_Server import saved_set as S

            return S.patch(self, lanes, open_it=open_set)
        st = self.call("automate", lanes=lanes)
        if not wait:
            return st
        if max_s is None:
            max_s = 30.0 + 4.0 * sum(b - a + 2 for a, b in st.get("windows") or [[0, 0]])
        deadline = self._clock() + max_s
        while st.get("state") == "running":
            if self._clock() >= deadline:
                raise TimeoutError(f"automate not finished after {max_s:g} s: automate_status says running at window "
                                   f"{st.get('window')} of {st.get('windows')}; read live_automate_status again")
            self._sleep(poll)
            st = self.automate_status()
        if st.get("state") == "error":
            extra = "".join(f"; {k}: {st[k]}" for k in ("touched", "repaired") if k in st)
            raise AbletonError(f"automate ended in error: {st.get('error')}{extra}")
        return st

    def save(self) -> dict:
        """Cmd+S in Live, confirmed by the set's own .als (song.file_path, one read) written again. A set never
        saved is refused before the keystroke (Cmd+S would leave Live's Save As dialog open)."""
        from MCP_Server import live_save as saver

        return saver.save(self.call("lom_get", path="file_path").get("value"))

    def lom(self, op: str, path: str | None = None, value: Any = None, value_path: str | None = None,
            args: list | None = None, fields: list[str] | None = None, ops: list[dict] | None = None,
            continue_on_error: bool = False) -> dict:
        """Live's object model by path: get, set, call, or a batch of ops in one round trip."""
        if op == "batch":
            if not ops:
                raise ValueError("batch needs ops")
            return self.call("lom_batch", ops=ops, continue_on_error=continue_on_error)
        if not path:
            raise ValueError(f"{op} needs path")
        if op == "get":
            return self.call("lom_get", path=path, fields=fields)
        if op == "set":
            if value is None and not value_path:
                raise ValueError("set needs value (or value_path to assign another object)")
            return self.call("lom_set", path=path, **({"value_path": value_path} if value_path else {"value": value}))
        if op == "call":
            return self.call("lom_call", path=path, args=args or [])
        raise ValueError(f"op is get, set, call or batch, not {op!r}")

    def reload_handlers(self) -> dict:
        return self.call("reload_handlers")
