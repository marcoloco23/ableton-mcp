"""A Splice Stack into the open set, as the stack sounds on Splice: one call for what was done by hand.

Why (7.12.2026): twice in one day a stack was brought in step by step (read the share page, find each file, make
the tracks, route, load, pitch, gain, warp mode, check the loop lengths). The rules it follows are macwhite's
docs/STACK_TO_TRACK.md: his sounds stay his, so every layer goes straight to SUB LIMITER with nothing on it, never
through the template's buses, and a layer we do not own is never downloaded here (it costs a Splice credit: the
caller asks Marc, downloads and runs this again).

parse, role, gain_text, find_files and assign need no Live; bring does the whole job on a connection (a
client.Live, or a raw AbletonConnection: like meters.py this file imports nothing of the MCP server, so dj produce
loads it on its own).
"""
from __future__ import annotations

import json
import math
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

try:
    from MCP_Server import live_memory
except ImportError:  # loaded on its own with MCP_Server/ on the path (dj produce: no mcp package there)
    import live_memory

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
ROOTS = ("~/Splice", "~/Music/Samples")   # where a layer's file is looked for, then the set's own Samples folder
OUTPUT, FADER = "SUB LIMITER", "-6 dB"
WAIT_S = 65.0   # per command: the Remote Script's long wait (60 s) plus the client's margin
_BLOCK = re.compile(r'<script type="application/json" data-sveltekit-fetched[^>]*>(.*?)</script>', re.S)

# Splice's layerType -> (track name, the template group it goes in)
ROLES = {"drums": ("DRUM LOOP", "🥁 DRUMS"), "percussion": ("PERC LOOP", "🥁 DRUMS"), "bass": ("BASS LOOP", "🎸 BASS"),
         "chords": ("CHORD LOOP", "🎹 MUSIC"), "others": ("MUSIC LOOP", "🎹 MUSIC"), "synth": ("SYNTH LOOP", "🎹 MUSIC"),
         "leads": ("LEAD LOOP", "🎹 MUSIC"), "vocals": ("VOX LOOP", "🎤 VOX"), "fx": ("FX LOOP", "🌊 FX")}


def fetch(url: str) -> str:
    """The share page's HTML: a plain GET with a browser User-Agent (Splice refuses others)."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def _with_layers(o: Any) -> dict | None:
    if isinstance(o, dict):
        if isinstance(o.get("layers"), list):
            return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            found = _with_layers(v)
            if found:
                return found
    return None


def parse(page: str) -> dict:
    """The stack in a share page: each data-sveltekit-fetched script holds JSON whose "body" is JSON again; the stack
    is the dict in there with a "layers" list (data.stackSnapshot.stack on 7.12.2026)."""
    stack = None
    for block in _BLOCK.findall(page):
        try:
            stack = _with_layers(json.loads(json.loads(block)["body"]))
        except (ValueError, KeyError, TypeError):
            continue
        if stack:
            break
    if not stack:
        raise ValueError("no stack in this page: no data-sveltekit-fetched script holds a dict with layers")
    key = stack.get("stackKey") or {}
    root = str(key.get("audioKey") or "")
    scale = str(key.get("chordType") or "")
    layers = []
    for layer in stack["layers"]:
        asset, props = layer.get("asset") or {}, layer.get("properties") or {}
        volume = (props.get("volume") or {}).get("value")
        layers.append({"type": str(layer.get("layerType") or "").lower(), "name": asset.get("display_name"),
                       "uuid": asset.get("uuid"), "pack_path": asset.get("name"), "bpm": layer.get("bpm"),
                       "bars": layer.get("numBars"), "pitched": not layer.get("nonPitched"),
                       "pitch": int(layer.get("psOffset") or 0), "volume": 1.0 if volume is None else float(volume),
                       "muted": bool((props.get("mute") or {}).get("value"))})
    return {"name": stack.get("name"), "bpm": stack.get("stackBpm"), "root": root[:1].upper() + root[1:] or None,
            "scale": scale.capitalize() or None, "layers": layers}


def role(layer: dict) -> tuple[str, str]:
    """(track name, group) for a layer: by its type, a shaker among the percussion by its file name; a type Splice
    adds later is a MUSIC LOOP."""
    kind = layer.get("type") or ""
    name, group = ROLES.get(kind) or ROLES.get(kind + "s") or ROLES["others"]
    if name == "PERC LOOP" and "shaker" in str(layer.get("name") or "").lower():
        name = "SHAKER LOOP"
    return name, group


def gain_text(volume: float) -> str:
    """Splice's linear layer volume as the clip gain Live shows: 20·log10(volume)."""
    return "-inf dB" if volume <= 0 else "%.1f dB" % (20 * math.log10(volume) + 0.0)


def find_files(names: list[str], roots: list[Any]) -> dict[str, str]:
    """{file name: path} for the names found under the roots, by file name ignoring case; an earlier root wins."""
    want = {n.lower(): n for n in names if n}
    found: dict[str, str] = {}
    for root in roots:
        if len(found) == len(want):
            break
        for folder, _, files in os.walk(os.path.expanduser(str(root))):
            for f in files:
                n = want.get(f.lower())
                if n and n not in found:
                    found[n] = os.path.join(folder, f)
    return found


def assign(layers: list[dict], tracks: list[dict], scenes: list[dict]) -> None:
    """Give each layer its track, from live_overview's track rows and live_scenes' rows: the role's name, an
    existing audio track of that name only when it holds no clip at all and no device, else a new one, numbered
    ("DRUM LOOP 2"): a stack layer's track has NOTHING on it (7.12.2026: the template's DRUM LOOP seat carries an
    EQ Eight with a 48 dB high-pass at 80 Hz, and reusing it low-cut Marc's drum loop). A second layer of a role
    is numbered the same way. group is the template group a new track goes in, None when the
    set has no such group; for a track that is there, the group it sits in."""
    rows = {t["name"]: t for t in tracks}
    in_session = {n for s in scenes for n in s.get("clips", [])}
    taken: set[str] = set()
    for layer in layers:
        base, group = role(layer)
        k = 1
        while True:
            name = base if k == 1 else "%s %d" % (base, k)
            row = rows.get(name)
            empty = (row is not None and row.get("kind") == "audio" and not row.get("clips")
                     and not row.get("devices") and name not in in_session)
            if name not in taken and (row is None or empty):
                break
            k += 1
        taken.add(name)
        layer["track"], layer["new"] = name, row is None
        layer["group"] = row.get("group") if row else (group if rows.get(group, {}).get("kind") == "group" else None)


def _scene_row(scenes: list[dict], scene: str | int) -> dict:
    for match in (lambda s: str(s["scene"]) == str(scene), lambda s: s["name"] == scene,
                  lambda s: str(s["name"]).lower() == str(scene).lower()):
        row = next((s for s in scenes if match(s)), None)
        if row:
            return row
    raise ValueError("no scene '%s'; the set has %s" % (scene, ", ".join("'%s'" % s["name"] for s in scenes)))


def _send(conn: Any, command: str, **params: Any) -> Any:
    return conn.send_command(command, {k: v for k, v in params.items() if v is not None}, timeout=WAIT_S)


def bring(conn: Any, url: str, scene: str | int = "GROOVE A", allow_missing: bool = False, dry_run: bool = False,
          roots: list[Any] | None = None, page: str | None = None) -> dict:
    """Bring the stack at `url` into the open set and return the report.

    Reads first: the page, the files on disk (ROOTS, then the Samples folder next to the saved set), the set's
    tracks and scenes. Nothing in Live is changed on dry_run, or while a layer's file is missing unless
    allow_missing (the layers on disk are then loaded, the others left out). Then: tempo and scale; a track per
    layer (assign) with its output on SUB LIMITER and its fader at -6 dB; the file into `scene`, pitched by the
    layer's psOffset, warped, looped, muted when the layer is, clip gain from the layer volume, warp mode Beats for
    unpitched and Complex Pro for pitched; then each clip's loop length is read back against the layer's bars, and each track's
    devices too: "check" names a loop of another length and any track with a device on it."""
    stack = parse(page if page is not None else fetch(url))
    layers = stack["layers"]
    if roots is None:
        roots = list(ROOTS)
        saved = _send(conn, "lom_get", path="file_path").get("value")
        if saved:
            roots.append(Path(saved).parent / "Samples")
    found = find_files([layer["name"] for layer in layers], roots)
    scenes = _send(conn, "live_scenes")["scenes"]
    _scene_row(scenes, scene)
    assign(layers, _send(conn, "live_overview")["tracks"], scenes)
    for layer in layers:
        layer["file"] = found.get(layer["name"])
        layer["gain"] = gain_text(layer["volume"])
        layer["warp_mode"] = "Complex Pro" if layer["pitched"] else "Beats"
    missing = [{"uuid": la["uuid"], "name": la["name"], "pack_path": la["pack_path"], "type": la["type"]}
               for la in layers if not la["file"]]
    report = {"stack": stack["name"], "bpm": stack["bpm"],
              "key": " ".join(x for x in (stack["root"], stack["scale"]) if x) or None, "scene": scene,
              "loaded": False, "layers": layers, "missing": missing}
    if dry_run:
        report["why"] = "dry run: nothing in Live was changed"
        return report
    if missing and not allow_missing:
        report["why"] = ("%d layer%s not on disk, nothing in Live was changed. Each costs a Splice credit: ask Marc, "
                         "download, run again (allow_missing loads the rest)" % (
                             len(missing), " is" if len(missing) == 1 else "s are"))
        return report
    todo = [la for la in layers if la["file"]]
    _send(conn, "live_transport", tempo=stack["bpm"], root=stack["root"], scale=stack["scale"])
    for la in todo:
        if la["new"]:
            la["group"] = _send(conn, "live_tracks", action="create", kind="audio", name=la["track"],
                                in_group=la["group"]).get("group")
    if todo:
        _send(conn, "live_set", changes=[c for la in todo for c in (
            {"target": la["track"] + " / output", "value": OUTPUT}, {"target": la["track"] + " / volume", "value": FADER})])
    before = live_memory.live_memory()  # one watch for all the loads (client.Live.load waits 6 s after each)
    for la in todo:
        clip = {"pitch_coarse": la["pitch"], "warping": True, "looping": True}
        _send(conn, "live_load", track=la["track"], item=la["file"], scene=scene,
              clip=dict(clip, muted=True) if la["muted"] else clip)
        _send(conn, "live_clips", action="set", track=la["track"], scene=scene,
              clip={"gain": la["gain"], "warp_mode": la["warp_mode"]})
    stop = live_memory.runaway(before)
    if stop:
        raise RuntimeError(stop)
    lengths = {c["track"]: c["length_bars"] for c in
               _scene_row(_send(conn, "live_scenes", response_format="detailed")["scenes"], scene).get("clips", [])}
    devices = {t["name"]: t.get("devices") for t in _send(conn, "live_overview")["tracks"]}
    check = []
    for la in todo:
        if devices.get(la["track"]):
            check.append("%s has %s on it: a stack layer's track carries nothing (an EQ or filter there cuts the "
                         "loop, e.g. its low end); take it off" % (la["track"], ", ".join(devices[la["track"]])))
        la["loop_bars"] = lengths.get(la["track"])
        la["bars_ok"] = la["loop_bars"] is not None and abs(la["loop_bars"] - (la["bars"] or 0)) < 0.01
        if not la["bars_ok"]:
            check.append("%s loops %s bars, the stack says %s (the file is %s BPM: live_warp sets it straight)"
                         % (la["track"], la["loop_bars"], la["bars"], la["bpm"]))
    report.update(loaded=True, **({"check": check} if check else {}))
    return report


def render(report: dict) -> str:
    """The report as text, a line per layer."""
    out = ["%s  %s BPM  %s  -> scene %s" % (report["stack"], report["bpm"], report["key"] or "no key", report["scene"])]
    for la in report["layers"]:
        bars = "" if "bars_ok" not in la else ("  bars ok" if la["bars_ok"] else "  LOOP %s BARS" % la["loop_bars"])
        out.append("  %-14s %-10s %+d st  %8s  %-11s %s bars%s%s  %s" % (
            la["track"], la["type"], la["pitch"], la["gain"], la["warp_mode"], la["bars"], bars,
            "  muted" if la["muted"] else "", la["file"] or "MISSING " + str(la["name"])))
    for m in report["missing"]:
        out.append("missing: %s  (%s, asset %s)" % (m["name"], m["type"], m["uuid"]))
    for line in report.get("check", []):
        out.append("check: " + line)
    out.append("loaded" if report["loaded"] else report.get("why", "not loaded"))
    return "\n".join(out)
