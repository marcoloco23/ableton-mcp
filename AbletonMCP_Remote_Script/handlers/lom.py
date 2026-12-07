"""Address Live by name, count in bars, read values the way Live shows them.

Two spellings reach the same objects:

- a target, for the live_* tools: "BASS MID / EQ Eight / 1 Frequency A",
  "BASS MID / volume", "Drum Rack / Kick / Simpler / Decay";
- a LOM path, for the escape hatch: "tracks[BASS MID].devices[EQ Eight].parameters.1",
  "tracks[SUB].arrangement_clips[@113].name", "song.tempo", "app.view".

Names match exactly, then ignoring case; "Name#2" picks the second of several with one
name. A miss lists the names there are. Bars are 1-based and song-absolute, in the
song's own signature. No Live imports outside the note helpers, so it tests without Live.
"""

from __future__ import absolute_import, print_function, unicode_literals

import difflib
import re

from . import params


# --- names -------------------------------------------------------------------------------

def label(item):
    """What Live shows for an item: its name, or a routing option's display name; anything else as text
    (a clip slot has neither: the 'display_name' crash of 28.11.2026, 11:41)."""
    if hasattr(item, "name"):
        return str(item.name)
    return str(item.display_name) if hasattr(item, "display_name") else str(item)


def _named(item):
    return hasattr(item, "name") or hasattr(item, "display_name")


def _norm(text):
    return re.sub(r"\s*/\s*", "/", str(text)).strip()


def _matches(items, key):
    k = _norm(key)
    hits = [x for x in items if _norm(label(x)) == k]
    return hits or [x for x in items if _norm(label(x)).lower() == k.lower()]


def names_hint(items, key, what, where=""):
    """"no track 'BASS MD' (did you mean 'BASS MID'?). Tracks: 'BASS MID', …" """
    names = [label(x) for x in items]
    close = difflib.get_close_matches(key, names, 3, 0.5)
    shown = ", ".join("'%s'" % n for n in names[:60]) + (" … (%d more)" % (len(names) - 60) if len(names) > 60 else "")
    return "no %s '%s'%s%s. %ss%s: %s" % (
        what, key, where, " (did you mean %s?)" % " or ".join("'%s'" % c for c in close) if close else "",
        what.capitalize(), where, shown or "(none)")


class Ambiguous(LookupError):
    pass


def find(items, key, what="item", where=""):
    """The one item called ``key``; 'Name#2' is the second of several with that name.
    A position is not a name: LOM paths take it as '.N', scenes as a number (see scene)."""
    items = list(items)
    hits = _matches(items, key)
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        at = [items.index(h) + 1 for h in hits]
        raise Ambiguous("%d %ss%s are named '%s', at positions %s and %d of %d; say %s" % (
            len(hits), what, where, key, ", ".join(str(a) for a in at[:-1]), at[-1], len(items),
            " or ".join("'%s#%d'" % (key, k + 1) for k in range(len(hits)))))
    m = re.match(r"^(.*)#(\d+)$", key)
    if m:
        same = _matches(items, m.group(1))
        if 1 <= int(m.group(2)) <= len(same):
            return same[int(m.group(2)) - 1]
    if str(key).strip().isdigit() and items and not any(_named(x) for x in items):
        # brackets stay names (a track named "808" must never become position 808); things with no
        # name at all, such as clip slots, are reached by position (critique I, 29.11.2026)
        raise LookupError("%ss%s have no names: [%s] is not a position; positions are '.%s' (counted from 0, "
                          "%d there)" % (what, where, key, key.strip(), len(items)))
    raise LookupError(names_hint(items, key, what, where))


def scene(song, key):
    """A scene by name, or by its number as Live shows it (1 is the top scene)."""
    scenes = list(song.scenes)
    hits = _matches(scenes, str(key))
    if hits or not str(key).strip().isdigit():
        return find(scenes, str(key), "scene")
    n = int(key)
    if not 1 <= n <= len(scenes):
        raise LookupError("no scene %d; scenes are numbered 1 to %d" % (n, len(scenes)))
    return scenes[n - 1]


def _take(parts, i, items, what, where="", fallbacks=(), notes=None):
    """The item named by the longest run of '/'-parts from i (names may hold a '/'), and where the rest starts.

    Only when no run names an item exactly (or ignoring case) are the ``fallbacks`` tried, each over every run,
    longest first: so a forgiving match can never take a name that resolved before (28.11.2026). A fallback is
    fn(items, key, what, where) -> (item, how) or None, and raises Ambiguous when several would do; ``how`` goes
    into ``notes`` as "'key' -> 'name' (how)"."""
    items, error = list(items), None
    for k in range(len(parts), i, -1):
        try:
            return find(items, "/".join(parts[i:k]).strip(), what, where), k
        except Ambiguous:
            raise
        except LookupError as e:
            error = e  # the last one tried is the shortest name: the one worth reporting
    for fallback in fallbacks:
        for k in range(len(parts), i, -1):
            key = "/".join(parts[i:k]).strip()
            hit = fallback(items, key, what, where)
            if hit is not None:
                if notes is not None:
                    notes.append("'%s' -> '%s' (%s)" % (key, label(hit[0]), hit[1]))
                return hit[0], k
    raise error


# --- forgiving names (W1.7): what a write may take, and what only a read may ---------------------

def _compact(text):
    """'Dry/Wet', 'Dry Wet', 'DryWet' and 'dry-wet' are one name."""
    return re.sub(r"[^0-9a-z]+", "", str(text).lower())


def _one(hits, key, what, where, how):
    if len(hits) == 1:
        return hits[0], how
    if len(hits) > 1:
        raise Ambiguous("'%s' could be any of %d %ss%s: %s; name one" % (
            key, len(hits), what, where, ", ".join("'%s'" % label(h) for h in hits)))
    return None


def _loose(items, key, what, where):
    """The one item whose name is the key once spaces, slashes, dashes and case are ignored."""
    k = _compact(key)
    return _one([x for x in items if k and _compact(label(x)) == k], key, what, where, "same name, spelled differently")


# Parameter names this Live build shows under another name than the one people (and the saved set) use,
# per device class (read 21.11.2026, .claude/rules/production.md): Utility's gain shows as "Output".
PARAM_ALIASES = {"utility": {"gain": "Output"}, "stereogain": {"gain": "Output"}}


def _alias(device):
    kinds = [_compact(getattr(device, a, "")) for a in ("class_display_name", "class_name")]

    def fallback(items, key, what, where):
        for kind in kinds:
            name = PARAM_ALIASES.get(kind, {}).get(_compact(key))
            if name:
                hits = _matches(items, name)
                if len(hits) == 1:
                    return hits[0], "Live shows %s's %s as '%s'" % (getattr(device, "class_display_name", kind), key, name)
        return None
    return fallback


def _by_class(items, key, what, where):
    """The one device of that kind: 'KICK / Simpler' after a sample renamed the Simpler 'kick 04' (twice on
    28.11.2026, 11:40 and 11:50). Two Simplers on the track: refused, naming both."""
    k = _compact(key)
    hits = [x for x in items if k and k in (_compact(getattr(x, "class_display_name", "")),
                                            _compact(getattr(x, "class_name", "")))]
    return _one(hits, key, "device", where, "the only %s%s" % (getattr(hits[0], "class_display_name", key) if hits else key,
                                                              where))


def _close(items, key, what, where):
    """For reads only: the one name difflib finds close (never for a write, critique I)."""
    names = [label(x) for x in items]
    close = difflib.get_close_matches(key, names, 2, 0.75)
    if len(close) == 1 and names.count(close[0]) == 1:
        return items[names.index(close[0])], "the only close name"
    return None


# --- targets: "Track / Device / Param" ------------------------------------------------------

TRACK_SETTINGS = ("volume", "pan", "mute", "solo", "arm", "output", "output channel",
                  "input", "input channel", "monitor")
ROUTING = {"output": "output_routing_type", "output channel": "output_routing_channel",
           "input": "input_routing_type", "input channel": "input_routing_channel"}
MONITOR = ["In", "Auto", "Off"]


def all_tracks(song):
    """Tracks, return tracks and the master, the master answering to 'Master'."""
    return list(song.tracks) + list(song.return_tracks) + [_Master(song.master_track)]


class _Master(object):
    """The master track under the name the mixer shows."""

    def __init__(self, track):
        self.track, self.name = track, "Master"


def track(song, name):
    t = find(all_tracks(song), name, "track")
    return t.track if isinstance(t, _Master) else t


class Target(object):
    """What a target names: a track, a device on it, one of its parameters, or a track setting.
    resolved: how a name that matched only forgivingly was read ("'Simpler' -> 'kick 04' (the only Simpler …)")."""

    def __init__(self, text, track, device=None, param=None, setting=None, resolved=None):
        self.text, self.track, self.device, self.param, self.setting = text, track, device, param, setting
        self.resolved = resolved or []


def send_param(song, trk, which):
    """'A', 'A-Reverb' or the return's name -> that send."""
    returns = list(song.return_tracks)
    sends = list(trk.mixer_device.sends)
    w = which.strip()
    if len(w) == 1 and w.isalpha() and ord(w.upper()) - 65 < len(sends):
        return sends[ord(w.upper()) - 65]
    return sends[returns.index(find(returns, w, "return track"))]


def target(song, text, read=False):
    """Resolve 'Track', 'Track / Device[ / Chain / Device …][ / Param]' or 'Track / <setting>'.

    Settings: volume, pan, send <A | return name>, mute, solo, arm, output, output channel,
    input, input channel, monitor. A rack's chains are walked by name.

    Names match exactly, then ignoring case. Only when that fails: a parameter spelled differently
    ('Dry Wet' for 'Dry/Wet') or under its alias (Utility 'Gain' is 'Output'), a device by its kind when it
    is the only one ('KICK / Simpler'). read=True (live_track) also takes the one close name difflib
    finds. Each forgiving match is listed in Target.resolved.
    """
    notes = []
    close = (_close,) if read else ()
    parts = text.split("/")
    t, i = _take(parts, 0, all_tracks(song), "track", fallbacks=close, notes=notes)
    trk = t.track if isinstance(t, _Master) else t
    if i == len(parts):
        return Target(text, trk, resolved=notes)
    rest = _norm("/".join(parts[i:])).lower()
    if rest in TRACK_SETTINGS:
        md = trk.mixer_device
        if rest == "volume":
            return Target(text, trk, param=md.volume, resolved=notes)
        if rest == "pan":
            return Target(text, trk, param=md.panning, resolved=notes)
        return Target(text, trk, setting=rest, resolved=notes)
    if rest.startswith("send "):
        return Target(text, trk, param=send_param(song, trk, "/".join(parts[i:]).strip()[5:]), resolved=notes)
    holder, where = trk, " on '%s'" % trk.name
    while True:
        dev, i = _take(parts, i, holder.devices, "device", where, (_by_class,) + close, notes)
        if i == len(parts):
            return Target(text, trk, device=dev, resolved=notes)
        not_param = LookupError("'%s' goes past a parameter of '%s'" % (text, dev.name))
        try:
            # a rack's chain names come before a close parameter name: 'Drum Rack / Kick' is the chain
            prm, j = _take(parts, i, dev.parameters, "parameter", " on '%s'" % dev.name,
                           (_loose, _alias(dev)) + (() if getattr(dev, "can_have_chains", False) else close), notes)
            if j == len(parts):
                return Target(text, trk, device=dev, param=prm, resolved=notes)
        except Ambiguous:
            raise
        except LookupError as e:
            not_param = e
        if not getattr(dev, "can_have_chains", False):
            raise not_param
        try:
            chain, i = _take(parts, i, dev.chains, "chain", " in '%s'" % dev.name, close, notes)
        except Ambiguous:
            raise
        except LookupError as e:
            raise LookupError("%s; and %s" % (not_param, e))
        if i == len(parts):
            raise LookupError("'%s' names a chain; add a device in it" % text)
        holder, where = chain, " in chain '%s'" % chain.name


# --- bars ----------------------------------------------------------------------------------

def beats_per_bar(song):
    return song.signature_numerator * 4.0 / song.signature_denominator


def beat_of(song, bar):
    return (float(bar) - 1.0) * beats_per_bar(song)


def bar_of(song, beat):
    return round(beat / beats_per_bar(song) + 1.0, 6)


def seek(song, beat, marker=True):
    """The playhead at beat. Live's start_playing starts at the arrangement's insert marker (Song.start_time, beats),
    not at current_song_time: a playhead set and played in one go played from wherever the marker sat (7.12.2026:
    asked for bar 77, Live played bar 157 and the meters read silence past the END locator). So the marker goes
    to beat too, unless marker is False (a jump while Live plays leaves the user's marker alone)."""
    if marker and hasattr(song, "start_time"):
        song.start_time = beat
    song.current_song_time = beat


def play_from(song, beat):
    """Play from beat, exactly: the insert marker and the playhead are put there, then Live starts."""
    seek(song, beat)
    song.start_playing()


def where(song):
    """The playhead and the insert marker, for put_back."""
    return {"time": song.current_song_time, "start_time": getattr(song, "start_time", None)}


def put_back(song, ctrl, saved):
    """After a job that played: the playhead and the insert marker as where() read them. Done now and once more
    two ticks later, unless Live plays again by then: a playhead set in the tick that stops the transport was left
    where playback stopped (7.12.2026; that Live applies the stop a tick later is UNCONFIRMED)."""
    def put():
        if saved.get("start_time") is not None:
            song.start_time = saved["start_time"]
        song.current_song_time = saved["time"]

    def again():
        try:
            if not song.is_playing:
                put()
        except Exception:
            pass  # the set was closed in between

    put()
    ctrl.schedule_message(2, again)


def played_elsewhere(song, t, start):
    """Live plays at t after a start asked for at start: None when that is the bar asked for or the one after
    (a start takes a tick or two), else the sentence for the error."""
    if start - 0.01 <= t <= start + beats_per_bar(song):
        return None
    return "Live played bar %g, asked for bar %g" % (round(bar_of(song, t), 2), round(bar_of(song, start), 2))


def bars_text(song, start, end):
    """[start, end) in beats as text. On bar lines: whole bars, the last one inclusive ("33-34" is two
    bars). Otherwise the start and end positions in bars, 2 decimals, end exclusive ("97-97.07")."""
    a, b = bar_of(song, start), bar_of(song, end)
    if abs(a - round(a)) < 1e-6 and abs(b - round(b)) < 1e-6 and b - a >= 1 - 1e-6:
        return "%d-%d" % (round(a), round(b) - 1)
    return "%g-%g" % (round(a, 2), round(b, 2))


def parse_bars(song, bars):
    """'49-52', '49', 49 or [49, 52] (inclusive) -> [start, end) in beats."""
    if isinstance(bars, (list, tuple)):
        a, b = bars
    elif isinstance(bars, (int, float)):
        a = b = bars
    else:
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(?:-\s*(\d+(?:\.\d+)?))?\s*$", str(bars))
        if not m:
            raise ValueError("bars '%s' should look like '49-52' or '49'" % bars)
        a, b = m.group(1), m.group(2) or m.group(1)
    a, b = float(a), float(b)
    if b < a or a < 1:
        raise ValueError("bars '%s': the first bar is 1 and comes before the last" % (bars,))
    return beat_of(song, a), beat_of(song, b + 1)


def spans_text(song, spans):
    """Merge touching [start, end) beat spans: '17-48, 65-208'."""
    merged = []
    for s, e in sorted(spans):
        if merged and s <= merged[-1][1] + 1e-6:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return ", ".join(bars_text(song, s, e) for s, e in merged)


def clip_at(song, clips, bar):
    beat = beat_of(song, bar)
    clips = list(clips)
    for c in clips:
        if c.start_time - 1e-6 <= beat < c.end_time - 1e-6:
            return c
    raise LookupError("no clip at bar %g; clips are at bars %s" % (
        bar, spans_text(song, [(c.start_time, c.end_time) for c in clips]) or "(none)"))


# --- LOM paths -----------------------------------------------------------------------------

def parse_path(path):
    """'tracks[BASS MID].devices.0' -> [('attr','tracks'), ('key','BASS MID'), ('attr','devices'), ('index',0)].
    A dot inside brackets is part of the name; brackets may nest: 'tracks[Bass [Sub]]'."""
    steps, word, i, n = [], "", 0, len(path)

    def flush(w):
        if w:
            steps.append(("index", int(w)) if w.isdigit() else ("attr", w))
        return ""

    while i < n:
        c = path[i]
        if c == ".":
            word = flush(word)
            i += 1
        elif c == "[":
            word = flush(word)
            depth, j = 1, i + 1
            while j < n and depth:
                depth += {"[": 1, "]": -1}.get(path[j], 0)
                j += 1
            if depth:
                raise ValueError("path '%s': a '[' is never closed" % path)
            key = path[i + 1:j - 1]
            if key.startswith("@"):
                try:
                    steps.append(("at", float(key[1:])))
                except ValueError:
                    raise ValueError("path '%s': [@…] takes a bar number, e.g. [@49]" % path)
            else:
                steps.append(("key", key))
            i = j
        else:
            word += c
            i += 1
    flush(word)
    return steps


def _is_list(obj):
    return not isinstance(obj, (str, dict)) and hasattr(obj, "__len__") and hasattr(obj, "__getitem__")


def _step(song, obj, kind, arg, what):
    if kind == "index":
        return list(obj)[arg]
    if kind == "key":
        return find(obj, arg, what)
    if kind == "at":
        return clip_at(song, obj, arg)
    try:
        return getattr(obj, arg)
    except AttributeError:
        if _is_list(obj):  # an attribute of a list is that attribute of each item: 'tracks.name'
            return [getattr(x, arg) for x in obj]
        raise AttributeError("%s has no '%s'" % (type(obj).__name__, arg))


def resolve(song, ctrl, path, start=None):
    """Walk a LOM path from the Song ('app.' starts at the Application), or from ``start``."""
    steps = parse_path(path)
    obj = song if start is None else start
    if steps[:1] == [("attr", "app")]:
        obj, steps = ctrl.application(), steps[1:]
    elif steps[:1] == [("attr", "song")]:
        steps = steps[1:]
    what = "item"
    for kind, arg in steps:
        obj = _step(song, obj, kind, arg, what)
        if kind == "attr":
            what = arg[:-1] if arg.endswith("s") else arg
    return obj


# --- values --------------------------------------------------------------------------------

NOTE_FIELDS = ("pitch", "start_time", "duration", "velocity", "mute",
               "probability", "velocity_deviation", "release_velocity")


def is_param(obj):
    return hasattr(obj, "str_for_value") and hasattr(obj, "value") and hasattr(obj, "is_quantized")


def shown(param):
    return str(param.str_for_value(param.value))


def param_info(param):
    out = {"name": str(param.name), "value": param.value, "display": shown(param),
           "min": param.min, "max": param.max, "quantized": bool(param.is_quantized)}
    if param.is_quantized:
        out["items"] = [str(i) for i in param.value_items]
    return out


def plain(value):
    """A Live value as JSON: parameters with their shown value, notes as dicts, objects by name."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if is_param(value):
        return param_info(value)
    if hasattr(value, "pitch") and hasattr(value, "start_time"):
        return dict((f, getattr(value, f)) for f in NOTE_FIELDS + ("note_id",) if hasattr(value, f))
    if hasattr(value, "name"):
        return {"name": str(value.name), "class": type(value).__name__}
    if hasattr(value, "display_name"):
        return {"name": str(value.display_name), "class": type(value).__name__}
    try:
        return [plain(v) for v in value]
    except TypeError:
        return str(value)


def to_bool(value, what):
    if isinstance(value, bool):
        return value
    v = str(value).strip().lower()
    if v in ("on", "true", "1", "yes"):
        return True
    if v in ("off", "false", "0", "no"):
        return False
    raise ValueError("%s takes on/off, got '%s'" % (what, value))


# --- the lom_* commands --------------------------------------------------------------------

def lom_get(song, p, ctrl):
    """{path, fields?, list_attrs?}. fields: read these (dotted, named) on each element or on the object."""
    obj = resolve(song, ctrl, p["path"])
    if p.get("list_attrs"):
        return {"path": p["path"], "class": type(obj).__name__,
                "attrs": sorted(a for a in dir(obj) if not a.startswith("_"))}
    fields = p.get("fields")
    if not fields:
        return {"path": p["path"], "value": plain(obj)}
    errors = []

    def row(item, where):
        out = {}
        for f in fields:
            try:
                out[f] = plain(resolve(song, ctrl, f, start=item))
            except Exception as e:
                out[f] = None
                errors.append("%s.%s: %s" % (where, f, e))
        return out

    value = [row(x, "%s.%d" % (p["path"], i)) for i, x in enumerate(obj)] if _is_list(obj) else row(obj, p["path"])
    out = {"path": p["path"], "value": value}
    if errors:
        out["errors"] = errors[:20]
    return out


def set_param_value(param, value):
    """Set a parameter by its shown value (or a raw number); returns before and after as shown."""
    before = shown(param)
    param.value = params.resolve_value(param, value)
    return {"param": str(param.name), "before": before, "display": shown(param), "value": param.value}


def lom_set(song, p, ctrl):
    """{path, value | value_path}. A parameter path takes what Live shows ("-6 dB", "110 Hz").
    An object property given a name picks that option: 'tracks[X].output_routing_type' = "Master"."""
    if p.get("value") is None and not p.get("value_path"):
        raise ValueError("set '%s' needs a value (or value_path for an object)" % p["path"])
    steps = parse_path(p["path"])
    target = resolve(song, ctrl, p["path"])
    if is_param(target) and "value_path" not in p:
        return dict(set_param_value(target, p["value"]), path=p["path"])
    head, last = p["path"], steps[-1]
    if last[0] != "attr":
        raise ValueError("set needs a path ending in a property or a parameter, not '%s'" % p["path"])
    parent = resolve(song, ctrl, head[:len(head) - len(last[1])].rstrip(".")) if len(steps) > 1 else song
    attr = last[1]
    if "value_path" in p:
        value = resolve(song, ctrl, p["value_path"])
    else:
        value = p["value"]
        options = getattr(parent, "available_%ss" % attr, None)
        if isinstance(value, str) and options is not None:
            value = find(options, value, attr.replace("_", " "))
    setattr(parent, attr, value)
    return {"path": p["path"], "value": plain(getattr(parent, attr))}


def _delete_by_name(song, ctrl, path, args):
    """delete_device takes the device's NAME, never its position: on 2.12.2026 a remembered position, stale after a
    reorder, deleted the master's Glue Compressor instead of the plug-in meant. The name ('Glue Compressor',
    'EQ Eight#2' for the second of two) is looked up on the track or chain the path names, at the moment of the call."""
    owner = resolve(song, ctrl, path.rsplit(".", 1)[0])
    devs = list(owner.devices)
    where = " on '%s'" % getattr(owner, "name", "")
    if len(args) != 1 or not isinstance(args[0], str) or str(args[0]).strip().lstrip("-").isdigit():
        raise ValueError("delete_device takes the device's name, not its position (a position goes stale after any "
                         "reorder); devices%s: %s" % (where, ", ".join("'%s'" % d.name for d in devs) or "none"))
    return [devs.index(find(devs, args[0], "device", where))]


def lom_call(song, p, ctrl):
    method = resolve(song, ctrl, p["path"])
    args = [lom_arg(song, ctrl, a) for a in p.get("args", [])]
    if p["path"].split(".")[-1] == "delete_device":
        args = _delete_by_name(song, ctrl, p["path"], args)
    out = {"path": p["path"], "result": plain(method(*args))}
    warning = _outside_group(song, p["path"], args)
    if warning:
        out["warning"] = warning
    return out


def _outside_group(song, path, args):
    """A raw create_midi_track / create_audio_track right after a group's tracks lands outside the group (Live puts
    a new track in the group of the track it is inserted before): say so. The discovery miss of 28-29.11.2026,
    where in_group was not known (critique 2.4)."""
    if path.split(".")[-1] not in ("create_midi_track", "create_audio_track") or not args:
        return None
    try:
        ts, at = list(song.tracks), int(args[0])
        if at < 1 or at >= len(ts):
            return None
        new, prev = ts[at], ts[at - 1]
        group = prev if getattr(prev, "is_foldable", False) else (prev.group_track if getattr(prev, "is_grouped", False)
                                                                 else None)
        mine = new.group_track if getattr(new, "is_grouped", False) else None
        if group is not None and not (mine is not None and mine == group):
            return ("the new track is outside '%s' (Live groups a new track with the one it is inserted before); "
                    "live_tracks(\"create\", in_group=\"%s\") puts it inside, live_tracks(\"move\") brings "
                    "an existing track in" % (group.name, group.name))
    except Exception:
        return None
    return None


def lom_arg(song, ctrl, a):
    """{"$path": ...} is a Live object; {"$notes": [{pitch, start_time, duration, ...}]} is
    the tuple of MidiNoteSpecification that clip.add_new_notes takes; anything else as is."""
    if isinstance(a, dict) and "$path" in a:
        return resolve(song, ctrl, a["$path"])
    if isinstance(a, dict) and "$notes" in a:
        return note_specs(a["$notes"])
    return a


def lom_set_param(song, p, ctrl):
    """{path: device, param: name} or {path: parameter}; value as Live shows it or a raw number."""
    obj = resolve(song, ctrl, p["path"])
    param = params.find_parameter(obj, p["param"]) if p.get("param") else obj
    return set_param_value(param, p["value"])


def note_specs(notes):
    import Live
    return tuple(Live.Clip.MidiNoteSpecification(**dict((k, n[k]) for k in NOTE_FIELDS if k in n))
                 for n in notes)
