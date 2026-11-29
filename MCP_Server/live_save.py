"""Save the open Live set, and prove it landed on disk.

Live's API has no save. On 28./29.11.2026 every save was a hand-typed Cmd+S through System Events and
a manual check of the .als's time: twice it was easy to believe a save had happened. This sends Cmd+S
to Live and then watches the set's own file (song.file_path, which the caller reads from Live), so
"saved" means that file says so.

29.11.2026 (W1.1): the first version rglobbed all of ~/Music/Ableton every 0.3 s for any .als written after
the keystroke. That missed sets kept elsewhere and could name another set's file. It also sent Cmd+S to a set
never saved, which leaves Live's modal Save As dialog open; an empty file_path is now refused before any
keystroke.
"""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

NEVER_SAVED = ("the set open in Live has never been saved, so Cmd+S would open Live's Save As dialog; "
               "save it once by hand (File > Save Live Set As) and run this again. Nothing was sent to Live.")


def _cmd_s() -> None:
    script = ['tell application "System Events" to set p to name of first process whose bundle identifier is "com.ableton.live"',
              'tell application "System Events" to tell process p to set frontmost to true',
              'delay 0.4',
              'tell application "System Events" to keystroke "s" using command down']
    args = ["osascript"]
    for line in script:
        args += ["-e", line]
    subprocess.run(args, check=True, capture_output=True, timeout=15)


def _mtime_ns(f: Path) -> int | None:
    try:
        return f.stat().st_mtime_ns
    except OSError:
        return None


def save(file_path: str | None, wait_s: float = 10.0, press=None, poll: float = 0.2) -> dict:
    """Cmd+S in Live, then wait until file_path (the open set's .als, song.file_path) is written again.
    Refuses before pressing anything when file_path is empty or not an .als. Raises if the file did not change
    within wait_s."""
    if not file_path or not str(file_path).endswith(".als"):
        raise RuntimeError(NEVER_SAVED)
    f = Path(file_path)
    before = _mtime_ns(f)
    (press or _cmd_s)()
    deadline = time.time() + wait_s
    while True:
        now = _mtime_ns(f)
        if now is not None and now != before:
            return {"saved": str(f), "at": time.strftime("%H:%M:%S", time.localtime(now / 1e9))}
        if time.time() >= deadline:
            break
        time.sleep(poll)
    raise RuntimeError("Cmd+S sent but %s was not written within %gs: a dialog may be open in Live, or Live was "
                       "not the app that got the keystroke" % (f, wait_s))
