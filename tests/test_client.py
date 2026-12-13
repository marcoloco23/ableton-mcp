"""MCP_Server.client.Live: one client, the same waits, timeouts and honest errors for every caller (W1.2, 29.11.2026)."""
import asyncio
import json
import socket
import threading

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from MCP_Server import client as C
from MCP_Server.client import Live, LiveUnavailable, script_wait
from MCP_Server.connection import AbletonConnection, AbletonError, NotSent, open_connection
from MCP_Server.tools import live as tools


class Conn:
    """A connection: answers by command name (a list is answered one item per call), keeps what was sent."""

    def __init__(self, answers=None, info=None):
        self.sent, self.answers = [], dict(answers or {})
        if info is not None:
            self.info = info

    def send_command(self, name, params=None, timeout=None):
        self.sent.append((name, params, timeout))
        a = self.answers.get(name, {})
        if isinstance(a, list):
            a = a.pop(0)
        if isinstance(a, BaseException):
            raise a
        return a


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


def live_with(conn):
    clock = Clock()
    return Live(conn, sleep=clock.sleep, clock=clock)


# W1.2c: the long-job table ------------------------------------------------------------------------------------

def test_without_a_handshake_batch_scenes_and_warp_wait_long():
    conn = Conn()
    live = live_with(conn)
    live.batch([])
    live.scenes()
    live.warp("REF", bpm=126)
    live.transport()
    assert [(n, t) for n, _, t in conn.sent] == [("live_batch", 65.0), ("live_scenes", 65.0), ("live_warp", 65.0),
                                                 ("live_transport", 15.0)]


def test_the_scripts_table_from_the_handshake_wins():
    info = {"timeouts": {"live_transport": 30.0, "default": 12.0}}
    assert script_wait(info, "live_transport") == 30.0 and script_wait(info, "live_overview") == 12.0
    info = {"long": ["live_meters"], "long_s": 90, "default_s": 8}
    assert script_wait(info, "live_meters") == 90.0 and script_wait(info, "live_batch") == 8.0
    assert script_wait({}, "live_batch") == 60.0 and script_wait(None, "lom_get") == 10.0
    conn = Conn(info={"timeouts": {"live_overview": 120.0, "default": 10.0}})
    live_with(conn).overview()
    assert conn.sent[0][2] == 125.0


def test_the_mcp_tools_take_the_clients_timeouts():
    conn = Conn()
    m = FastMCP("t")
    tools.register(m, lambda: conn)
    asyncio.run(m.call_tool("live_batch", {"jobs": []}))
    asyncio.run(m.call_tool("live_scenes", {}))
    asyncio.run(m.call_tool("live_warp", {"track": "REF", "bpm": 126}))
    assert [t for _, _, t in conn.sent] == [65.0, 65.0, 65.0]


# W1.2d/f: honest errors, one reconnect ------------------------------------------------------------------------

def test_a_command_that_never_reached_live_is_sent_once_more():
    conn = Conn({"live_overview": [NotSent("Live closed the connection before answering"), {"tracks": []}]})
    assert live_with(conn).overview() == {"tracks": []}
    assert [n for n, _, _ in conn.sent] == ["live_overview", "live_overview"]


def test_twice_not_sent_is_live_unavailable():
    conn = Conn({"live_overview": [NotSent("a"), NotSent("b")]})
    with pytest.raises(LiveUnavailable, match="Is Live open"):
        live_with(conn).overview()
    assert len(conn.sent) == 2


def test_a_command_that_reached_live_is_never_sent_twice():
    conn = Conn({"live_set": ConnectionError("Connection to Ableton lost: reset")})
    with pytest.raises(LiveUnavailable, match="Is Live open"):
        live_with(conn).set([{"target": "PAD / volume", "value": "-6 dB"}])
    assert len(conn.sent) == 1


def test_lives_own_timeout_is_not_finished_and_a_refusal_stays_lives_message():
    conn = Conn({"live_clips": AbletonError("Timeout: Live took longer than 60 s on live_clips"),
                 "live_track": AbletonError("no track 'BASS MD'")})
    live = live_with(conn)
    with pytest.raises(TimeoutError, match="may still be finishing it; read the state before retrying"):
        live.clips("delete", bars="1-4")
    with pytest.raises(AbletonError, match="no track 'BASS MD'"):
        live.track("BASS MD")


def test_a_partial_reply_then_silence_is_not_finished_not_is_live_open():
    a, b = socket.socketpair()
    part = b'{"status": "success", "result": {"tracks": ['
    b.sendall(part)
    conn = AbletonConnection("localhost", 0, a)
    with pytest.raises(TimeoutError, match=f"live_overview not finished: Live sent {len(part)} bytes"):
        conn.send_command("live_overview", {}, timeout=0.2)
    assert conn.sock is None
    b.close()


def test_through_the_tool_a_partial_reply_reads_not_finished():
    a, b = socket.socketpair()
    b.sendall(b'{"status": "succ')
    conn = AbletonConnection("localhost", 0, a)
    m = FastMCP("t")
    tools.register(m, lambda: conn)
    real = C.Live.timeout
    C.Live.timeout = lambda self, command, conn=None: 0.2
    try:
        with pytest.raises(ToolError) as e:
            asyncio.run(m.call_tool("live_overview", {}))
    finally:
        C.Live.timeout = real
    assert "not finished" in str(e.value) and "Is Live open" not in str(e.value)
    b.close()


def test_a_reply_split_inside_a_character_is_read_whole():
    a, b = socket.socketpair()
    reply = json.dumps({"status": "success", "result": {"name": "🎸 BASS — Sub"}}, ensure_ascii=False).encode()
    cut = reply.index("—".encode()) + 1  # inside the em dash's three bytes

    def send():
        b.sendall(reply[:cut])
        threading.Event().wait(0.05)
        b.sendall(reply[cut:])
    threading.Thread(target=send).start()
    conn = AbletonConnection("localhost", 0, a)
    assert conn.send_command("live_track", {"track": "x"}, timeout=2.0) == {"name": "🎸 BASS — Sub"}
    b.close()


class FakeScript:
    """A Remote Script on a real socket: answers commands from a table, can close a connection unanswered."""

    def __init__(self, answers):
        self.answers, self.seen, self.close_next = answers, [], 0
        self.srv = socket.socket()
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen()
        self.port = self.srv.getsockname()[1]
        threading.Thread(target=self.accept, daemon=True).start()

    def accept(self):
        while True:
            try:
                c, _ = self.srv.accept()
            except OSError:
                return
            threading.Thread(target=self.serve, args=(c,), daemon=True).start()

    def serve(self, c):
        buf = b""
        while True:
            try:
                data = c.recv(8192)
            except OSError:
                return
            if not data:
                return
            buf += data
            try:
                cmd = json.loads(buf)
            except ValueError:
                continue
            buf = b""
            self.seen.append(cmd["type"])
            if self.close_next:
                self.close_next -= 1
                c.close()
                return
            a = self.answers.get(cmd["type"])
            reply = {"status": "error", "message": f"Unknown command: {cmd['type']}"} if a is None else \
                {"status": "success", "result": a}
            c.sendall(json.dumps(reply).encode())

    def close(self):
        self.srv.close()


def test_open_connection_proves_the_main_thread_and_shakes_hands():
    s = FakeScript({"lom_get": {"path": "tempo", "value": 124.0}, "script_info": {"build_id": "b1"}})
    try:
        conn = open_connection("127.0.0.1", s.port)
        assert s.seen == ["lom_get", "script_info"] and conn.info == {"build_id": "b1"}
        conn.disconnect()
        old = FakeScript({"lom_get": {"value": 124.0}})  # a script from before script_info
        try:
            assert open_connection("127.0.0.1", old.port).info == {}
        finally:
            old.close()
    finally:
        s.close()


def test_own_connection_reconnects_once_after_live_closed_the_socket():
    s = FakeScript({"lom_get": {"value": 124.0}, "live_overview": {"tracks": ["PAD"]}})
    try:
        live = Live(host="127.0.0.1", port=s.port)
        assert live.overview() == {"tracks": ["PAD"]}
        s.close_next = 1  # Live restarted: the old socket is closed without an answer
        assert live.overview() == {"tracks": ["PAD"]}
        assert s.seen == ["lom_get", "script_info", "live_overview", "live_overview",
                          "lom_get", "script_info", "live_overview"]
    finally:
        s.close()


def test_nothing_listening_is_live_unavailable():
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    port = srv.getsockname()[1]
    srv.close()
    with pytest.raises(LiveUnavailable, match="Is Live open with AbletonMCP on"):
        Live(host="127.0.0.1", port=port).overview()


# the waits that used to live only in the MCP tools ------------------------------------------------------------

def test_locators_waits_for_live_to_put_the_locator_down():
    listed = {"locators": [{"bar": 21, "name": "GROOVE A"}],
              "recent": [{"asked_bar": 21.0, "landed_bar": 21.0, "error": None}]}
    conn = Conn({"live_locators": [{"pending": "set", "bar": 21.0}, {"locators": []}, listed]})
    assert live_with(conn).locators("set", bar=21, name="GROOVE A") == listed
    assert [p for _, p, _ in conn.sent] == [{"action": "set", "bar": 21, "name": "GROOVE A"},
                                            {"action": "list"}, {"action": "list"}]


def test_locators_says_where_live_snapped_it_and_times_out_honestly():
    snapped = {"locators": [], "recent": [{"asked_bar": 21.0, "landed_bar": 21.5}]}
    conn = Conn({"live_locators": [{"pending": "set", "bar": 21.0}, snapped]})
    assert "not 21" in live_with(conn).locators("set", bar=21, name="A")["warning"]
    conn = Conn({"live_locators": [{"pending": "set", "bar": 21.0}] + [{"locators": []}] * 20})
    with pytest.raises(TimeoutError, match="did not finish the locator at bar 21"):
        live_with(conn).locators("set", bar=21, name="A")


def test_automate_wait_polls_until_done_and_an_error_is_raised():
    windows = {"state": "running", "windows": [[41, 57]], "window": 0}
    conn = Conn({"automate": dict(windows), "automate_status": [dict(windows), {"state": "done", "windows": [[41, 57]]}]})
    assert live_with(conn).automate([{"target": "PAD / Utility / Output"}], wait=True)["state"] == "done"
    assert [n for n, _, _ in conn.sent] == ["automate", "automate_status", "automate_status"]
    assert live_with(Conn({"automate": dict(windows)})).automate([])["state"] == "running"  # wait=False: at once
    conn = Conn({"automate": dict(windows), "automate_status": {"state": "error", "error": "a clip changed",
                                                                "touched": ["PAD"], "repaired": True}})
    with pytest.raises(AbletonError, match="a clip changed; touched: \\['PAD'\\]; repaired: True"):
        live_with(conn).automate([], wait=True)
    conn = Conn({"automate": dict(windows), "automate_status": dict(windows)})
    with pytest.raises(TimeoutError, match="automate not finished"):
        live_with(conn).automate([], wait=True, max_s=2)


def test_live_load_stops_on_runaway_memory_for_every_caller(monkeypatch):
    from MCP_Server import live_memory

    monkeypatch.setattr(live_memory, "live_memory", lambda: (10.0, 0.0))
    monkeypatch.setattr(live_memory, "runaway", lambda before: "Live's memory ran from 10 GB to 90 GB")
    with pytest.raises(RuntimeError, match="ran from 10 GB to 90 GB"):
        live_with(Conn()).load("PAD", "Serum 2")


def test_notes_write_takes_grid_and_checks_before_sending():
    conn = Conn()
    live = live_with(conn)
    live.notes_write("DRUMS", 65, 1, grid="KK|o---o---o---o---|")
    assert [n[:3] for n in conn.sent[0][1]["notes"]] == [[65, 1.0, 36], [65, 2.0, 36], [65, 3.0, 36], [65, 4.0, 36]]
    with pytest.raises(ValueError, match="notes or grid"):
        live.notes_write("DRUMS", 65, 1)
    with pytest.raises(ValueError, match="batch needs ops"):
        live.lom("batch")
    assert len(conn.sent) == 1


def test_a_live_is_a_drop_in_for_a_raw_connection():
    conn = Conn({"lom_get": {"value": 124.0}})
    live = live_with(conn)
    assert live.send_command("lom_get", {"path": "tempo"}) == {"value": 124.0}
    assert conn.sent == [("lom_get", {"path": "tempo"}, 15.0)]
    assert live.script_info() == {}


# critique D: the MCP server process going stale ---------------------------------------------------------------

def test_code_version_reads_the_server_tree_of_this_checkout():
    v = tools.code_version()
    assert v is None or (len(v[0]) == 40 and len(v[1]) == 40)
    assert tools.code_version(tools.REPO / "no such dir") is None


def test_overview_warns_first_when_the_repo_has_other_server_code(monkeypatch):
    started, now = ("a" * 40, "1" * 40), ("b" * 40, "2" * 40)
    monkeypatch.setattr(tools, "STARTED", started)
    monkeypatch.setattr(tools, "code_version", lambda root=None: now)
    m = FastMCP("t")
    tools.register(m, lambda: Conn({"live_overview": {"tempo": 124.0}}))
    r = asyncio.run(m.call_tool("live_overview", {}))
    body = json.loads(r[0][0].text if isinstance(r, tuple) else r[0].text)
    assert list(body) == ["server", "changed_since_last_read", "tempo"]
    assert "restart the MCP server" in body["server"] and "aaaaaaa" in body["server"] and "bbbbbbb" in body["server"]
    assert tools.stale_server(started, ("c" * 40, "1" * 40)) is None  # a docs-only commit: same server tree
    monkeypatch.setattr(tools, "code_version", lambda root=None: started)
    r = asyncio.run(m.call_tool("live_overview", {}))
    assert "server" not in json.loads(r[0][0].text if isinstance(r, tuple) else r[0].text)


# the Wave 1 tools through the client (29.11.2026 integration) ------------------------------------------------

def test_locators_waits_for_every_locator_of_a_list_by_id():
    first = {"locators": [], "queued": 1, "recent": [{"id": 1, "action": "set", "asked_bar": 97.0, "landed_bar": 97.0}]}
    done = {"locators": [{"bar": 97, "name": "BREAK"}, {"bar": 209, "name": "END"}],
            "recent": [{"id": 1, "action": "set", "asked_bar": 97.0, "landed_bar": 97.0},
                       {"id": 2, "action": "set", "name": "END", "asked_bar": 209.0, "landed_bar": 209.5}]}
    conn = Conn({"live_locators": [{"pending": "set", "bar": 97.0, "ids": [1, 2]}, first, done]})
    r = live_with(conn).locators("set", locators=[{"bar": 97, "name": "BREAK"}, {"bar": 209, "name": "END"}])
    assert r["locators"] == done["locators"] and "recent" not in r and "'END' at bar 209.5" in r["warning"]
    assert conn.sent[0][1] == {"action": "set", "locators": [{"bar": 97, "name": "BREAK"}, {"bar": 209, "name": "END"}]}
    conn = Conn({"live_locators": [{"pending": "set", "bar": 97.0, "ids": [1, 2]}] + [first] * 40})
    with pytest.raises(TimeoutError, match="did not finish the locators within 5 s"):
        live_with(conn).locators("set", locators=[{"bar": 97}, {"bar": 209}])


def test_browser_find_asks_again_while_live_indexes_and_says_what_it_did_not_reach():
    partial = {"matches": [], "complete": False, "not_searched": ["samples"]}
    found = {"matches": [{"name": "Basic Organ Bass.adv"}], "complete": True}
    conn = Conn({"browser_find": [partial, found]})
    assert live_with(conn).browser_find("Basic Organ Bass", refresh=True) == found
    assert [p for _, p, _ in conn.sent] == [{"name": "Basic Organ Bass", "limit": 10, "refresh": True},
                                            {"name": "Basic Organ Bass", "limit": 10}]  # refresh only once
    conn = Conn({"browser_find": [dict(partial) for _ in range(200)]})
    assert "had not reached samples" in live_with(conn).browser_find("X", wait_s=1.0)["stopped"]


def test_transport_handback_focus_set_and_clips_send_the_new_arguments():
    conn = Conn()
    live = live_with(conn)
    live.transport(back_to_arrangement=True, scale="Minor", root="F")
    live.handback()
    live.focus()
    live.set([{"target": "PAD / volume", "value": "-6 dB"}], override=True)
    live.clips("set", track="VOX", bars="97", clip={"gain": "-3 dB"}, skip_muted=False, clear=True)
    sent = [(n, p) for n, p, _ in conn.sent]
    assert sent[0] == ("live_transport", {"back_to_arrangement": True, "root": "F", "scale": "Minor"})
    assert [n for n, _ in sent[1:3]] == ["live_handback", "live_focus"] and sent[3][1]["override"] is True
    assert sent[4][1] == {"action": "set", "track": "VOX", "bars": "97", "times": 1, "clip": {"gain": "-3 dB"},
                          "skip_muted": False, "clear": True}


def test_the_heard_tool_goes_through_the_client_and_waits_long():
    conn = Conn({"live_heard": {"heard": [], "silent": []}})
    assert live_with(conn).heard(bars="49-64") == {"heard": [], "silent": []}
    assert conn.sent == [("live_heard", {"bars": "49-64"}, 65.0)]


def test_the_fallback_table_matches_the_scripts_own():
    from handlers import dispatch
    assert set(C.LONG) == set(dispatch._LONG)


def test_live_load_of_a_plugin_preset_polls_until_it_lands(monkeypatch):
    from MCP_Server import live_memory

    monkeypatch.setattr(live_memory, "live_memory", lambda: None)
    monkeypatch.setattr(live_memory, "runaway", lambda before: None)
    pending = {"track": "D BASS", "loaded": "HDP · BASS.vstpreset", "plugin": "Serum 2", "devices": ["Saturator"],
               "pending": 1, "replaced": 1}
    conn = Conn({"live_load": dict(pending),
                 "lom_get": [{"value": [{"name": "Saturator"}]},
                             {"value": [{"name": "Serum 2"}, {"name": "Saturator"}]}]})
    r = live_with(conn).load("D BASS", "/p/Presets/Xfer Records/Serum 2/HDP · BASS.vstpreset", replace=True)
    assert r["devices"] == ["Serum 2", "Saturator"] and "pending" not in r
    assert conn.sent[0][1]["replace"] is True
    assert [(n, p) for n, p, _ in conn.sent[1:]] == [("lom_get", {"path": "tracks[D BASS].devices",
                                                                   "fields": ["name"]})] * 2
    plain = Conn({"live_load": {"devices": ["EQ Eight"]}})
    live_with(plain).load("PAD", "EQ Eight")
    assert plain.sent == [("live_load", {"track": "PAD", "item": "EQ Eight"}, 65.0)]  # no replace, no poll
    conn = Conn({"live_load": dict(pending), "lom_get": {"value": [{"name": "Saturator"}]}})
    with pytest.raises(TimeoutError, match="Live has not put 'Serum 2' on 'D BASS' 2 s after loading"):
        live_with(conn).load("D BASS", "/p/x.vstpreset", replace=True, wait_s=2)
