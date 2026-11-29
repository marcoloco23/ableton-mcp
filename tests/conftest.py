"""Every test reads and writes a safety file in its own tmp folder, never ~/.config/ableton-mcp/safety.json."""
import pytest


@pytest.fixture(autouse=True)
def _safety_file_in_tmp(tmp_path, monkeypatch):
    monkeypatch.setenv("ABLETON_MCP_SAFETY_CONFIG", str(tmp_path / "safety.json"))
    return tmp_path / "safety.json"
