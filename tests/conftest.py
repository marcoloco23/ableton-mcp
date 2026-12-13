"""Every test reads and writes a safety file in its own tmp folder, never ~/.config/ableton-mcp/safety.json, and
starts with no browser index: the index is kept for a Live session, a test's fake browser is not."""
import pytest

from fake_live import live


@pytest.fixture(autouse=True)
def _safety_file_in_tmp(tmp_path, monkeypatch):
    monkeypatch.setenv("ABLETON_MCP_SAFETY_CONFIG", str(tmp_path / "safety.json"))
    return tmp_path / "safety.json"


@pytest.fixture(autouse=True)
def _fresh_browser_index():
    live._INDEX.clear()
    yield
    live._INDEX.clear()


@pytest.fixture(autouse=True)
def _snapshots_in_tmp(tmp_path, monkeypatch):
    """live_overview and live_changes store the set's snapshot: in the test's tmp folder, never ~/.config."""
    monkeypatch.setenv("ABLETON_MCP_SNAPSHOTS", str(tmp_path / "snapshots"))
    return tmp_path / "snapshots"
