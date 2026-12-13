"""What changed in the open set since the last read, and who sits in which seat.

Why (13.12.2026, Marc: "why are you so lost? improve your tools"): between two turns Marc swapped Simpler samples,
muted and unmuted tracks and added and removed tracks by hand, and the assistant worked on from its last picture of
the set. Every live_overview and live_changes stores a small snapshot of the set (the Remote Script's
live_snapshot, one read-only round trip) under ~/.config/ableton-mcp/snapshots/<set file name>.json and says, in
plain lines, what differs from the one stored before:

    D Kick: sample KICK.wav -> HOLD DA PHONE KICK.wav
    D Hihat Closed 1: unmuted
    track added: DRUM BUS
    VINYL DRUMS: clip 'Vinyl' in GROOVE A removed

The first read of a set only stores. Per-turn diffs are an idea seen in the Cadence extension; this is our own code.

seats() maps the same snapshot as one row per track (role guessed from the name and the samples, what it plays,
muted, the scenes it plays in, arrangement clips, output) and flags what is worth a look: unmuted tracks of one role
playing in one scene (info: a layer or a leftover), muted tracks with no clip anywhere (dead seats), instruments with
no clip (empty seats, use one before adding a track), names that differ only in case.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path

ENV = "ABLETON_MCP_SNAPSHOTS"
MOST_LINES = 80  # a diff longer than this (another set saved under the same name) is cut, with the count


def snapshot_dir() -> Path:
    return Path(os.environ.get(ENV) or Path.home() / ".config" / "ableton-mcp" / "snapshots")


def _unique(names: list[str], blank: str) -> list[str]:
    """Labels that are unique: the name ("blank N" when empty), the second of one name 'NAME#2', as the tools take it."""
    seen: Counter = Counter()
    out = []
    for k, n in enumerate(names):
        n = str(n or "").strip() or f"{blank} {k + 1}"
        seen[n] += 1
        out.append(n if seen[n] == 1 else f"{n}#{seen[n]}")
    return out


def normalize(raw: dict) -> dict:
    """live_snapshot's answer as stored: tracks and returns keyed by unique name, Session clips by scene name."""
    if not isinstance(raw, dict) or not isinstance(raw.get("tracks"), list):
        raise ValueError(f"live_snapshot answered without tracks: {str(raw)[:200]}")
    scenes = _unique(raw.get("scenes") or [], "scene")
    tracks = {}
    for key, t in zip(_unique([t.get("name") for t in raw["tracks"]], "track"), raw["tracks"]):
        session = {}
        for number, name, bars in t.get("session") or []:
            label = scenes[number - 1] if 0 < number <= len(scenes) else f"scene {number}"
            session[label] = [name, bars]
        tracks[key] = {"kind": t.get("kind"), "group": t.get("group"), "mute": bool(t.get("mute")),
                       "solo": bool(t.get("solo")), "volume": t.get("volume"), "output": t.get("output"),
                       "devices": list(t.get("devices") or []), "instrument": t.get("instrument"),
                       "samples": list(t.get("samples") or []), "session": session,
                       "arrangement": int(t.get("arrangement") or 0), "files": list(t.get("files") or [])}
    returns = {key: {"mute": bool(r.get("mute")), "volume": r.get("volume"), "devices": list(r.get("devices") or [])}
               for key, r in zip(_unique([r.get("name") for r in raw.get("returns") or []], "return"),
                                 raw.get("returns") or [])}
    return {"set": raw.get("set") or "", "tempo": raw.get("tempo"), "scenes": scenes, "tracks": tracks,
            "returns": returns}


# --- the diff ----------------------------------------------------------------------------------------------------

def _num(x) -> str:
    return f"{x:g}" if isinstance(x, (int, float)) else str(x)


def _bars(b) -> str:
    return f"{b:g} bar" + ("" if b == 1 else "s")


def _added_removed(what: str, old: list, new: list) -> list[str]:
    """'device added: Saturator', 'device removed: EQ Eight', or 'devices reordered: …' when only the order moved."""
    plus, minus = Counter(new) - Counter(old), Counter(old) - Counter(new)
    out = [f"{what} added: {x}" for x in plus.elements()] + [f"{what} removed: {x}" for x in minus.elements()]
    if not out and old != new:
        out.append(f"{what}s reordered: {', '.join(new)}")
    return out


def _samples(old: list, new: list) -> list[str]:
    if len(old) != len(new):
        return [f"samples {', '.join(old) or '(none)'} → {', '.join(new) or '(none)'}"]
    return [f"sample {a or '(empty)'} → {b or '(empty)'}" for a, b in zip(old, new) if a != b]


def _session(old: dict, new: dict, scene_map: dict) -> list[str]:
    old = {scene_map.get(s, s): c for s, c in old.items()}
    out = []
    for s in list(old) + [s for s in new if s not in old]:
        a, b = old.get(s), new.get(s)
        if a == b:
            continue
        if b is None:
            out.append(f"clip '{a[0]}' in {s} removed")
        elif a is None:
            out.append(f"clip '{b[0]}' in {s} added ({_bars(b[1])})")
        else:
            out.append(f"clip in {s}: '{a[0]}' {_bars(a[1])} → '{b[0]}' {_bars(b[1])}")
    return out


def _track_lines(a: dict, b: dict, scene_map: dict) -> list[str]:
    out = []
    if a["kind"] != b["kind"]:
        out.append(f"kind {a['kind']} → {b['kind']}")
    if a["group"] != b["group"]:
        out.append(f"moved into group {b['group']}" if a["group"] is None else
                   f"moved out of group {a['group']}" if b["group"] is None else f"group {a['group']} → {b['group']}")
    if a["mute"] != b["mute"]:
        out.append("muted" if b["mute"] else "unmuted")
    if a["solo"] != b["solo"]:
        out.append("soloed" if b["solo"] else "solo off")
    for f in ("volume", "output"):
        if a[f] != b[f]:
            out.append(f"{f} {a[f]} → {b[f]}")
    out += _added_removed("device", a["devices"], b["devices"])
    out += _samples(a["samples"], b["samples"])
    out += _session(a["session"], b["session"], scene_map)
    if a["arrangement"] != b["arrangement"]:
        out.append(f"arrangement clips {a['arrangement']} → {b['arrangement']}")
    return out + _added_removed("audio file", sorted(set(a["files"])), sorted(set(b["files"])))


def diff(old: dict, new: dict) -> list[str]:
    """Plain lines, one per change, from one stored snapshot to the next."""
    out = []
    if old.get("tempo") != new.get("tempo"):
        out.append(f"tempo {_num(old.get('tempo'))} → {_num(new.get('tempo'))}")
    os_, ns = old["scenes"], new["scenes"]
    # the same number of scenes: a scene whose name changed was renamed, its clips are the same clips
    scene_map = dict(zip(os_, ns)) if len(os_) == len(ns) else {}
    if scene_map:
        out += [f"scene renamed: {a} → {b}" for a, b in scene_map.items() if a != b]
    else:
        out += [f"scene added: {s}" for s in ns if s not in os_] + [f"scene removed: {s}" for s in os_ if s not in ns]
    ot, nt = old["tracks"], new["tracks"]
    gone, came = [k for k in ot if k not in nt], [k for k in nt if k not in ot]
    for k in list(gone):  # a track that reads the same under another name was renamed
        twin = next((c for c in came if nt[c] == ot[k]), None)
        if twin:
            out.append(f"track renamed: {k} → {twin}")
            gone.remove(k)
            came.remove(twin)
    out += [f"track removed: {k}" for k in gone] + [f"track added: {k}" for k in came]
    for k, b in nt.items():
        if k in ot:
            out += [f"{k}: {ln}" for ln in _track_lines(ot[k], b, scene_map)]
    orr, nr = old.get("returns", {}), new.get("returns", {})
    out += [f"return removed: {k}" for k in orr if k not in nr] + [f"return added: {k}" for k in nr if k not in orr]
    for k, b in nr.items():
        a = orr.get(k)
        if a is None:
            continue
        lines = (["muted" if b["mute"] else "unmuted"] if a["mute"] != b["mute"] else []) + \
                ([f"volume {a['volume']} → {b['volume']}"] if a["volume"] != b["volume"] else []) + \
                _added_removed("device", a["devices"], b["devices"])
        out += [f"return {k}: {ln}" for ln in lines]
    if len(out) > MOST_LINES:
        out = out[:MOST_LINES] + [f"… and {len(out) - MOST_LINES} more changes"]
    return out


def store_path(set_file: str) -> Path:
    stem = Path(set_file).stem if set_file else ""
    return snapshot_dir() / f"{re.sub(r'[/:]', '_', stem) or 'untitled'}.json"


def changes(raw: dict) -> dict:
    """Store this read and say what changed since the one stored before for the same set file.
    {"set", "first_read", "changes": [lines]}; the first read of a set (or of another set saved under the same name)
    only stores, with changes []."""
    new = normalize(raw)
    path = store_path(new["set"])
    try:
        old = json.loads(path.read_text())
    except (OSError, ValueError):
        old = None
    first = not old or old.get("set") != new["set"] or "tracks" not in old
    lines = [] if first else diff(old, new)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(new, ensure_ascii=False))
    tmp.replace(path)
    return {"set": Path(new["set"]).name if new["set"] else "untitled", "first_read": first, "changes": lines}


# --- the seat map ------------------------------------------------------------------------------------------------

# First match wins, on the track's name, then on its samples and audio files. One-shot FX (rolls, crashes, risers)
# come before the drums, so a SNARE ROLL or KICK ROLL reads as fx; open hats before hats; kick before bass; a loop is
# what is left of the drums: BASS LOOP is a bass, CHORD LOOP music, VOX LOOP a vocal, DRUM LOOP and VINYL DRUMS loops.
ROLES = [
    ("fx", r"\broll\b|crash|cymbal|riser|impact|sweep|reverse|\brev\b|uplift|downlift"),
    ("open hat", r"open\s*-?\s*(hi\s*-?\s*)?hat|(hi\s*-?\s*)?hat\s*-?\s*open|\bohh?\b"),
    ("hat", r"\b(hi\s*-?\s*)?hats?\b|hihat|\bc?hh\b"),
    ("kick", r"kick|\bkik\b|\bbd\b|bassdrum"),
    ("clap", r"clap"),
    ("snare", r"snare|\brim"),
    ("perc", r"perc|shaker|conga|bongo|\btoms?\b|tamb|cowbell|clave|\bwood"),
    ("bass", r"bass|\bsub\b|808|reese"),
    ("vocal", r"vox|vocal|voice|acap|chant|choir"),
    ("music", r"pad|chord|stab|\bkeys?\b|piano|organ|synth|lead|hook|string|\barp|pluck|music|serum|diva|rhodes|"
              r"bell|brass"),
    ("loop", r"loop|\bdrums?\b|\bbreak\b|\btops?\b"),
    ("fx", r"\bfx\b|vinyl|noise|atmo|texture|ambien|foley"),
]
PLURAL = {"music": "music parts", "bass": "basses", "fx": "fx"}


def role(name: str, kind: str | None = None, sources: list[str] = ()) -> str:
    """kick, clap, snare, hat, open hat, perc, loop, bass, music, vocal, fx, bus, or '?' when nothing says."""
    if kind == "group" or re.search(r"\bbus\b", name, re.I):
        return "bus"
    for text in [name] + [re.sub(r"\.\w+$", "", s) for s in sources]:
        text = text.replace("_", " ")
        for r, pattern in ROLES:
            if re.search(pattern, text, re.I):
                return r
    return "?"


def _descendants(tracks: dict, group: str) -> set[str]:
    out, todo = set(), [group]
    while todo:
        g = todo.pop()
        kids = [k for k, t in tracks.items() if t["group"] == g and k not in out]
        out.update(kids)
        todo += [k for k in kids if tracks[k]["kind"] == "group"]
    return out


def _muted(tracks: dict, k: str) -> bool:
    """Muted itself or in a muted group."""
    seen = set()
    while k in tracks and k not in seen:
        if tracks[k]["mute"]:
            return True
        seen.add(k)
        k = tracks[k]["group"]
    return False


def seats(raw: dict, group: str | None = None) -> dict:
    """One row per track (of `group`, nested groups included, or of the whole set) and the flags on those rows."""
    snap = normalize(raw)
    tracks = snap["tracks"]
    keys = list(tracks)
    if group:
        groups = [k for k in keys if tracks[k]["kind"] == "group"]
        hit = [k for k in groups if k == group] or [k for k in groups if k.lower() == group.lower()]
        if len(hit) != 1:
            raise ValueError(f"no group '{group}'. Groups: {', '.join(groups) or '(none)'}")
        inside = _descendants(tracks, hit[0])
        keys, group = [k for k in keys if k in inside], hit[0]
    rows, by_role = [], {}
    for k in keys:
        t = tracks[k]
        r = role(k, t["kind"], t["samples"] + t["files"])
        by_role[k] = r
        plays = (_few([s for s in t["samples"] if s], "samples") or t["instrument"] or _few(t["files"], "files")
                 or ("its tracks" if t["kind"] == "group" else "nothing"))
        rows.append(dict({"track": k, "role": r, "plays": plays}, **({"muted": True} if t["mute"] else {}),
                         scenes=list(t["session"]), arrangement=t["arrangement"] > 0, output=t["output"]))
    flags = []
    for s in snap["scenes"]:
        same: dict[str, list[str]] = {}
        for k in keys:
            if by_role[k] not in ("bus", "?") and s in tracks[k]["session"] and not _muted(tracks, k):
                same.setdefault(by_role[k], []).append(k)
        for r, ks in same.items():
            if len(ks) > 1:
                flags.append({"check": "same role", "text": f"{len(ks)} {PLURAL.get(r, r + 's')} play in {s}: "
                                                            f"{', '.join(ks)} (a layer, or one too many?)"})
    unused = [k for k in keys if tracks[k]["kind"] != "group" and not tracks[k]["session"]
              and not tracks[k]["arrangement"]]
    dead = [k for k in unused if tracks[k]["mute"]]
    if dead:
        flags.append({"check": "dead seat", "text": f"muted, no clip in any scene or the arrangement: {', '.join(dead)}"})
    seat = [f"{k} ({tracks[k]['instrument']})" for k in unused if tracks[k]["instrument"] and not tracks[k]["mute"]]
    if seat:
        flags.append({"check": "empty seat", "text": f"an instrument loaded, no clip anywhere (use the seat before "
                                                     f"adding a track): {', '.join(seat)}"})
    for ns in _collisions(keys):
        flags.append({"check": "name collision", "text": f"{len(ns)} tracks named alike ignoring case: "
                                                         f"{_quoted(ns)}"})
    return dict({"group": group} if group else {}, seats=rows, flags=flags)


def _quoted(names: list[str]) -> str:
    return ", ".join("'%s'" % n for n in names)


def _few(items: list[str], what: str, most: int = 4) -> str:
    return ", ".join(items[:most]) + (f" … ({len(items)} {what})" if len(items) > most else "")


def _collisions(keys: list[str]) -> list[list[str]]:
    """Track names that are equal ignoring case (keys carry '#2' for the second of one name), each list in set order."""
    names: dict[str, list[str]] = {}
    for k in keys:
        n = re.sub(r"#\d+$", "", k)
        names.setdefault(n.lower(), []).append(n)
    return [ns for ns in names.values() if len(ns) > 1]


def audit_lines(seat_map: dict) -> list[str]:
    """The seat map's lines for live_overview's audit: dead seats, and names that differ only in case (exact
    duplicates are the audit's own 'duplicate names' line)."""
    out = [f"dead seats ({f['text']}): live_seats maps every seat" for f in seat_map["flags"] if f["check"] == "dead seat"]
    for ns in _collisions([r["track"] for r in seat_map["seats"]]):
        if len(set(ns)) > 1:
            out.append(f"tracks named alike ignoring case: {_quoted(ns)} (a name in "
                       "another case is ambiguous); live_seats maps every seat")
    return out
