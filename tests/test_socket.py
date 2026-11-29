"""__init__.py's socket: byte framing, the gate first, one connection one client id (W0, 29.11.2026).

Runs the real _handle_client on one end of a socketpair; no port is opened and Live is never reached."""
import importlib
import json
import os
import socket
import sys
import threading
import time
import types

import pytest

import fake_live
from fake_live import demo_song


def _load_init():
    """Import the Remote Script package with a stand-in for Live's _Framework."""
    if "_Framework.ControlSurface" not in sys.modules:
        fw = types.ModuleType("_Framework")
        cs = types.ModuleType("_Framework.ControlSurface")

        class ControlSurface(object):
            def __init__(self, c_instance):
                pass

            def log_message(self, m):
                pass

            def show_message(self, m):
                pass

            def schedule_message(self, delay, fn, *a):
                fn(*a)

        cs.ControlSurface = ControlSurface
        fw.ControlSurface = cs
        sys.modules["_Framework"], sys.modules["_Framework.ControlSurface"] = fw, cs
    root = os.path.join(os.path.dirname(__file__), "..")
    if root not in sys.path:
        sys.path.insert(0, root)
    return importlib.import_module("AbletonMCP_Remote_Script")


init = _load_init()


def script(song=None):
    """An AbletonMCP without its server: _handle_client is fed by hand."""
    s = object.__new__(init.AbletonMCP)
    s.running, s._song, s.build_id, s._clients_seen = True, song or demo_song(), init.BUILD_ID, 0
    return s


class Link(object):
    """One connection: the script's end runs _handle_client in a thread, ours sends bytes and reads replies."""

    def __init__(self, s, client_id="c1"):
        self.ours, theirs = socket.socketpair()
        self.ours.settimeout(5.0)
        self.thread = threading.Thread(target=s._handle_client, args=(theirs, client_id))
        self.thread.daemon = True
        self.thread.start()
        self.framer, self.waiting = init.Framer(), []

    def send(self, data):
        self.ours.sendall(data if isinstance(data, bytes) else json.dumps(data).encode("utf-8"))

    def reply(self):
        while not self.waiting:
            data = self.ours.recv(65536)
            if not data:
                raise EOFError("closed")
            self.waiting += self.framer.feed(data)
        return self.waiting.pop(0)

    def closed(self):
        try:
            return self.ours.recv(1) == b""
        except socket.timeout:
            return False

    def close(self):
        self.ours.close()
        self.thread.join(2.0)


def split_payload(char, at=8191):
    """A script_info command whose `char` straddles byte `at` of the encoded payload."""
    head = '{"type": "script_info", "params": {"note": "'
    width = len(char.encode("utf-8"))
    fill = at - len(head.encode("utf-8")) - 1  # the char's first byte lands just before `at`
    text = head + "a" * fill + char + ' 🎸 BASS — end"}}'
    data = text.encode("utf-8")
    first = data.index(char.encode("utf-8"))
    assert first < at < first + width
    return data


@pytest.mark.parametrize("char", ["—", "🎸", "é"])
def test_a_character_split_across_two_reads_gives_one_clean_reply(char):
    """Before W0.1 each 8 KB chunk was decoded on its own: the split character raised, and the stream desynced."""
    link = Link(script())
    data = split_payload(char)
    link.send(data[:8191])
    time.sleep(0.05)  # two reads, not one
    link.send(data[8191:])
    r = link.reply()
    assert r["status"] == "success" and r["result"]["build_id"] == init.BUILD_ID
    link.send({"type": "script_info"})  # and the stream is still in step
    assert link.reply()["status"] == "success"
    link.close()


def test_a_payload_fed_one_byte_at_a_time_decodes_once():
    framer = init.Framer()
    data = json.dumps({"type": "x", "params": {"name": "🎸 BASS — {[\"}\\\\"}}, ensure_ascii=False).encode("utf-8")
    got = []
    for k in range(len(data)):
        got += framer.feed(data[k:k + 1])
    assert got == [{"type": "x", "params": {"name": "🎸 BASS — {[\"}\\\\"}}]


def test_two_commands_in_one_read_get_two_replies_in_order():
    link = Link(script())
    link.send(b'{"type": "script_info"}  \n{"type": "live_overveiw", "params": {}}{"type": "scr')
    assert link.reply()["status"] == "success"
    r = link.reply()
    assert r["status"] == "error" and "'live_overview'" in r["message"]
    link.send(b'ipt_info"}')
    assert link.reply()["status"] == "success"
    link.close()


@pytest.mark.parametrize("data", [b'{"type": ]}', b'["script_info"]', b'{"type": "\xff\xfe"}'])
def test_a_framing_error_is_answered_and_the_connection_closes(data):
    link = Link(script())
    link.send(data)
    r = link.reply()
    assert r["status"] == "error" and r["message"].startswith("framing:") and "connection is closed" in r["message"]
    assert link.closed()
    link.close()


def test_a_command_over_the_cap_closes_the_connection(monkeypatch):
    monkeypatch.setattr(init, "MAX_COMMAND_BYTES", 1024 * 1024)
    link = Link(script())
    link.send(b'{"type": "live_set", "params": {"x": "' + b"a" * (1024 * 1024))
    r = link.reply()
    assert "more than 1 MB" in r["message"] and link.closed()
    link.close()


def test_legacy_commands_pass_the_gate_and_need_their_index(_safety_file_in_tmp):
    link = Link(script())
    link.send({"type": "fire_clip", "params": {}})
    assert link.reply() == {"status": "error", "message": "track_index is required"}
    _safety_file_in_tmp.write_text(json.dumps({"read_only": True}))
    link.send({"type": "start_playback", "params": {}})
    r = link.reply()
    assert r["status"] == "error" and "hands-off" in r["message"]
    link.send({"type": "get_session_info", "params": {}})  # a read gets through to Live
    assert link.reply()["status"] in ("success", "error")
    link.close()


def test_one_connection_writes_at_a_time_and_closing_it_frees_the_lease():
    s = script()
    s.schedule_message = lambda delay, fn, *a: fn(*a)
    mute = {"type": "live_set", "params": {"changes": [{"target": "PAD / STAB / mute", "value": "on"}]}}
    a, b = Link(s, "c1"), Link(s, "c2")
    a.send(mute)
    assert a.reply()["status"] == "success"
    b.send(mute)
    r = b.reply()
    assert r["status"] == "error" and "Live is busy" in r["message"] and "(c1)" in r["message"]
    a.close()
    b.send(mute)
    assert b.reply()["status"] == "success"
    b.close()


def test_a_reload_comes_before_the_gate(_safety_file_in_tmp, monkeypatch):
    """A reload changes no set, and must work even when a bad deploy broke dispatch."""
    _safety_file_in_tmp.write_text("{broken")
    s = script()
    monkeypatch.setattr(s, "_reload_handlers", lambda: {"reloaded": ["dispatch"], "errors": []})
    monkeypatch.setattr(init.handlers.dispatch, "gate", None)  # broken
    assert s._process_command({"type": "live_reload_handlers"}, "c1")["status"] == "success"
