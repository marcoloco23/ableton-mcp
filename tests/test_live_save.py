"""live_save: a save counts only when the open set's own file on disk says so."""
import asyncio
import os
import time

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from MCP_Server import live_save
from MCP_Server.tools import live


def _als(path, t):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")
    os.utime(path, (t, t))
    return path


def test_save_waits_for_the_sets_own_file(tmp_path):
    target = _als(tmp_path / "P/set.als", time.time() - 100)
    other = tmp_path / "Q/other.als"
    r = live_save.save(str(target), wait_s=2, press=lambda: (_als(other, time.time()), _als(target, time.time())))
    assert r["saved"] == str(target)


def test_another_set_written_meanwhile_is_not_a_save(tmp_path):
    target = _als(tmp_path / "P/set.als", time.time() - 100)
    with pytest.raises(RuntimeError, match="was not written"):
        live_save.save(str(target), wait_s=0.5, press=lambda: _als(tmp_path / "Q/other.als", time.time()))


def test_a_never_saved_set_is_refused_before_any_keystroke():
    pressed = []
    for empty in ("", None, "/Users/me/Untitled"):
        with pytest.raises(RuntimeError, match="never been saved.*Nothing was sent"):
            live_save.save(empty, wait_s=0.5, press=lambda: pressed.append(1))
    assert pressed == []


class Conn:
    def __init__(self, file_path):
        self.sent, self.file_path = [], file_path

    def send_command(self, name, params=None, timeout=None):
        self.sent.append((name, params))
        return {"path": "file_path", "value": self.file_path}


def test_the_registered_tool_reads_file_path_once_and_saves_that_file(tmp_path, monkeypatch):
    target = _als(tmp_path / "P/set.als", time.time() - 100)
    monkeypatch.setattr(live_save, "_cmd_s", lambda: _als(target, time.time()))
    conn = Conn(str(target))
    m = FastMCP("t")
    live.register(m, lambda: conn)
    out = asyncio.run(m.call_tool("live_save", {}))
    assert str(target) in str(out)
    assert conn.sent == [("lom_get", {"path": "file_path"})]


def test_the_registered_tool_refuses_a_never_saved_set(monkeypatch):
    pressed = []
    monkeypatch.setattr(live_save, "_cmd_s", lambda: pressed.append(1))
    m = FastMCP("t")
    live.register(m, lambda: Conn(""))
    with pytest.raises(ToolError, match="never been saved"):
        asyncio.run(m.call_tool("live_save", {}))
    assert pressed == []


def test_a_failed_keystroke_says_macos_own_words(monkeypatch):
    import subprocess as sp
    monkeypatch.setattr(live_save.subprocess, "run",
                        lambda *a, **k: sp.CompletedProcess(a, 1, "", "execution error: not allowed to send keystrokes (1002)"))
    with pytest.raises(RuntimeError, match="not allowed to send keystrokes.*nothing was saved"):
        live_save._cmd_s()


def test_live_is_found_by_bundle_id_and_never_launched():
    assert 'application id "com.ableton.live" is running' in live_save.SCRIPT[0]
    assert "whose bundle identifier" not in " ".join(live_save.SCRIPT)
