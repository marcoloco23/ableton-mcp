"""Save the open Live set, and prove it landed on disk.

Live's API has no save. On 28./29.11.2026 every save was a hand-typed Cmd+S through System Events and
a manual check of the .als's time: twice it was easy to believe a save had happened. This sends Cmd+S
to Live and then looks for the set file written after that moment, so "saved" means a file says so.
"""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

ROOTS = [Path("~/Music/Ableton").expanduser()]
SKIP = ("Backup",)  # Live's own backups are written on save too; the set is what counts


def newest_saved(roots, since: float) -> Path | None:
    """The .als written at or after `since` (newest first), outside Backup folders."""
    hits = []
    for root in roots:
        root = Path(root)
        if not root.exists():
            continue
        for f in root.rglob("*.als"):
            if any(part in SKIP for part in f.parts):
                continue
            try:
                m = f.stat().st_mtime
            except OSError:
                continue
            if m >= since:
                hits.append((m, f))
    return max(hits)[1] if hits else None


def _cmd_s() -> None:
    script = ['tell application "System Events" to set p to name of first process whose bundle identifier is "com.ableton.live"',
              'tell application "System Events" to tell process p to set frontmost to true',
              'delay 0.4',
              'tell application "System Events" to keystroke "s" using command down']
    args = ["osascript"]
    for line in script:
        args += ["-e", line]
    subprocess.run(args, check=True, capture_output=True, timeout=15)


def save(roots=None, wait_s: float = 10.0, press=_cmd_s) -> dict:
    """Cmd+S in Live, then wait for the .als it writes. Raises if no set file changed within wait_s."""
    t0 = time.time() - 0.5
    press()
    deadline = time.time() + wait_s
    while time.time() < deadline:
        f = newest_saved(roots or ROOTS, t0)
        if f is not None:
            return {"saved": str(f), "at": time.strftime("%H:%M:%S", time.localtime(f.stat().st_mtime))}
        time.sleep(0.3)
    raise RuntimeError("Cmd+S sent but no set file was written within %gs: a Save As dialog may be open in Live "
                       "(a set never saved), or the set lives outside %s" % (wait_s, ", ".join(map(str, roots or ROOTS))))
