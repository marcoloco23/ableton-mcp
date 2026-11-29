"""live_save: a save counts only when a set file on disk says so."""
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "MCP_Server"))
import live_save  # noqa: E402


def _als(path, t):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")
    os.utime(path, (t, t))
    return path


def test_newest_saved_ignores_backups_and_older_files(tmp_path):
    now = time.time()
    _als(tmp_path / "P/old.als", now - 100)
    _als(tmp_path / "P/Backup/set [2026].als", now)
    new = _als(tmp_path / "P/set.als", now)
    assert live_save.newest_saved([tmp_path], now - 1) == new
    assert live_save.newest_saved([tmp_path], now + 5) is None


def test_save_reports_the_file_the_keystroke_wrote(tmp_path):
    target = tmp_path / "P/set.als"
    r = live_save.save([tmp_path], wait_s=2, press=lambda: _als(target, time.time()))
    assert r["saved"] == str(target)


def test_save_raises_when_nothing_was_written(tmp_path):
    with pytest.raises(RuntimeError, match="no set file was written"):
        live_save.save([tmp_path], wait_s=0.6, press=lambda: None)
