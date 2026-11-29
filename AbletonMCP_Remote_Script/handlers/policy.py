"""Who may change Live, and what: the safety file, hands-off, and one writer at a time.

Why it is here, in the Remote Script (29.11.2026): an audit agent started playback during Marc's export, and two
jobs drove Live at once and left a REC track. The rule "no subagent with Live access" was kept only by convention,
and the guards in the MCP tools never ran for the 134 raw send_command heredocs of 28-29.11. Every command passes
the Remote Script, whoever sends it, so the gate is here.

The safety file, ~/.config/ableton-mcp/safety.json (or the path in ABLETON_MCP_SAFETY_CONFIG), is read on every
command:
    {"read_only": false,
     "allow": {"delete": false, "playback": true, "record": true, "mixer": true, "routing": true,
               "structure": true, "edit": true, "undo": true},
     "deny_commands": ["record_arrangement"],
     "lease_idle_s": 30}
Every field is optional. With no file, deleting is off and everything else is on. A file that is not valid JSON, or
has a field of the wrong kind, refuses every write until it is fixed: a broken guard must not read as no guard.
read_only is hands-off: Live is Marc's, reads only.

The lease: one connection writes at a time. The first write takes it; a write from another connection is refused
while the holder sent a command (a read too) within lease_idle_s seconds, and while a job it started (an automate pass, a meters run) is
still running. A connection that closes gives it back.

No Live imports, so it tests without Live.
"""

from __future__ import absolute_import, print_function, unicode_literals

import json
import os
import threading
import time

CATEGORIES = ("delete", "playback", "record", "mixer", "routing", "structure", "edit", "undo")
DEFAULT_ALLOW = dict((c, c != "delete") for c in CATEGORIES)
LEASE_IDLE_S = 30.0


class Refused(Exception):
    """The policy or the lease says no. Nothing was done."""


def config_path():
    return os.environ.get("ABLETON_MCP_SAFETY_CONFIG") or os.path.join(
        os.path.expanduser("~"), ".config", "ableton-mcp", "safety.json")


def load():
    """The policy as it stands in the file now: {path, exists, error, read_only, allow, deny_commands, lease_idle_s}.
    error is why the file can't be trusted (then every write is refused), else None."""
    path = config_path()
    out = {"path": path, "exists": False, "error": None, "read_only": False, "allow": dict(DEFAULT_ALLOW),
           "deny_commands": [], "lease_idle_s": LEASE_IDLE_S}
    try:
        with open(path) as f:
            text = f.read()
    except (IOError, OSError) as e:
        if os.path.exists(path):  # there but unreadable: as bad as broken
            out["error"] = "cannot read it: %s" % e
        return out
    out["exists"] = True
    try:
        data = json.loads(text)
    except ValueError as e:
        out["error"] = "not valid JSON: %s" % e
        return out
    problems = []
    if not isinstance(data, dict):
        problems.append("it is not a JSON object")
        data = {}
    if "read_only" in data:
        if isinstance(data["read_only"], bool):
            out["read_only"] = data["read_only"]
        else:
            problems.append("read_only is true or false")
    allow = data.get("allow", {})
    if not isinstance(allow, dict):
        problems.append("allow is an object of category: true/false")
        allow = {}
    for k, v in allow.items():
        if k not in CATEGORIES:
            problems.append("allow has no category '%s' (categories: %s)" % (k, ", ".join(CATEGORIES)))
        elif not isinstance(v, bool):
            problems.append("allow.%s is true or false" % k)
        else:
            out["allow"][k] = v
    deny = data.get("deny_commands", [])
    if not isinstance(deny, list) or not all(isinstance(c, str) for c in deny):
        problems.append("deny_commands is a list of command names")
    else:
        out["deny_commands"] = list(deny)
    if "lease_idle_s" in data:
        v = data["lease_idle_s"]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
            problems.append("lease_idle_s is a number of seconds")
        else:
            out["lease_idle_s"] = float(v)
    if problems:
        out["error"] = "; ".join(problems)
    return out


def check(policy, name, categories, asked=None):
    """Refuse `name` (sent as `asked`) when the policy says no. categories: what it would change; empty for a read."""
    shown = name if not asked or asked == name else "%s (%s)" % (asked, name)
    if name in policy["deny_commands"] or (asked and asked in policy["deny_commands"]):
        raise Refused("Refused: %s is in deny_commands in %s. Nothing was done." % (shown, policy["path"]))
    if not categories:
        return
    if policy["error"]:
        raise Refused("Refused: the safety file %s is broken (%s), so every write is refused until it is fixed. "
                      "Reads still work. Nothing was done." % (policy["path"], policy["error"]))
    if policy["read_only"]:
        raise Refused("Refused: hands-off. Live is Marc's (read_only in %s); reads only. %s would change %s. "
                      "Nothing was done." % (policy["path"], shown, ", ".join(sorted(categories))))
    off = sorted(c for c in categories if not policy["allow"].get(c, False))
    if off:
        how = ("no safety file, and deleting is off without one" if not policy["exists"] and off == ["delete"]
               else "allow.%s is false" % off[0])
        raise Refused("Refused: %s would %s, and %s (%s). To allow it, set \"allow\": {\"%s\": true} there. "
                      "Nothing was done." % (shown, " and ".join(_VERB.get(c, c) for c in off), how, policy["path"],
                                             off[0]))


_VERB = {"delete": "delete", "playback": "start or stop playback", "record": "record or arm", "mixer": "change the mixer",
         "routing": "change routing", "structure": "add tracks, scenes, clips or devices", "edit": "edit the set",
         "undo": "undo or redo"}


def set_read_only(on):
    """Hands-off on or off: write read_only into the safety file, keeping every other field. -> load() after.
    A broken file is not overwritten: it may hold more than read_only, and Marc should see why it broke."""
    policy = load()
    if policy["error"] and policy["exists"]:
        raise Refused("Not switching hands-off: the safety file %s is broken (%s); fix it first."
                      % (policy["path"], policy["error"]))
    path = policy["path"]
    data = {}
    if policy["exists"]:
        with open(path) as f:
            data = json.loads(f.read())
    data["read_only"] = bool(on)
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)  # whole, or not at all: a half-written file would refuse every write
    return load()


# --- the lease: one writing connection at a time -------------------------------------------------

_LOCK = threading.Lock()
_FALLBACK = {}


def _store(ctrl):
    """The lease lives on the control surface, so a reload of this module does not hand it to someone else."""
    if ctrl is None:
        return _FALLBACK
    lease = getattr(ctrl, "_mcp_lease", None)
    if lease is None:
        lease = {}
        try:
            ctrl._mcp_lease = lease
        except Exception:
            return _FALLBACK
    return lease


def _clock_text(t):
    return time.strftime("%H:%M:%S", time.localtime(t))


def take(ctrl, client_id, name, idle_s, running=None, now=None):
    """Let client_id write (name is the command), or refuse: another connection holds the lease.
    running: the name of a job still running in Live (it keeps the lease held), or None."""
    if client_id is None:  # not from a socket (tests, a handler calling another): nothing to keep apart
        return
    now = time.time() if now is None else now
    with _LOCK:
        lease = _store(ctrl)
        holder = lease.get("holder")
        if holder is not None and holder != client_id:
            idle = now - lease["last"]
            if running or idle <= idle_s:
                raise Refused(
                    "Refused: Live is busy. Another connection (%s) holds the write lease: %s since %s, last command %.0f s "
                    "ago%s. One writer at a time; it frees %s. Nothing was done." % (
                        holder, lease["job"], _clock_text(lease["since"]), idle,
                        "; %s is still running" % running if running else "",
                        "when that job ends" if running else "after %g s without a command, or when it disconnects" % idle_s))
        if holder != client_id:
            lease["since"] = now
        lease.update({"holder": client_id, "job": name, "last": now})


def touch(ctrl, client_id, now=None):
    """The holder sent a read: its lease stays held (29.11.2026 review: a real-time take sleeps 31 s for 16 bars
    at 132 BPM and then only reads, so the lease ran out mid-take, another connection took it, and the recorder's
    stop, loop and clean-up were refused as "Live is busy" while armed REC tracks recorded on). A read from anyone
    else changes nothing."""
    if client_id is None:
        return
    now = time.time() if now is None else now
    with _LOCK:
        lease = _store(ctrl)
        if lease.get("holder") == client_id:
            lease["last"] = now


def release(ctrl, client_id, running=None):
    """A connection closed: its lease goes, unless a job it started still runs (then it goes when that ends)."""
    with _LOCK:
        lease = _store(ctrl)
        if lease.get("holder") == client_id and client_id is not None:
            if running:
                lease["last"] = 0.0  # expires the moment the job ends
            else:
                lease.clear()


def lease_view(ctrl, now=None):
    now = time.time() if now is None else now
    lease = dict(_store(ctrl))
    if not lease.get("holder"):
        return {"holder": None}
    return {"holder": lease["holder"], "job": lease["job"], "since": _clock_text(lease["since"]),
            "idle_s": round(now - lease["last"], 1)}
