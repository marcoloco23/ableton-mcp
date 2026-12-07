"""live_tracks("move"): a track into a group, as a rebuild that is exact or not done.

Live's API has no move_track and cannot group tracks. What it can do (a real set, Live 12, 8.12.2026: 16 audio
tracks, up to 96 arrangement clips each, session clips, EQ Eight / Phaser-Flanger / Utility, the mixer):
- a new track created just before a group's last track is in the group (live.create_in_group);
- new_track.duplicate_clip_to_arrangement(clip_of_another_track, start_time) copies the clip exactly (position,
  length, loop, markers, gain, pitch, warp, name), and slot.duplicate_clip_to(slot_of_another_track) a session clip;
- a stock device loaded afresh takes the source's values, parameter by parameter matched by NAME, in two passes
  (some parameters only enable after others are set).
So a move is: make the new track in the group, copy everything across, read both back, and only when every
property reads the same delete the original and give the new track its name. Anything else leaves the original
untouched and deletes the copy.

What it refuses, because the copy would not be exact:
- a device that is not in COPYABLE. Simpler (OriginalSimpler) showed why: the source exposed 83 parameters, the
  freshly loaded one 63 (Pe Init, Pe A Slope, Fe Peak … are not exposed on a new device). So every instrument,
  plug-in, rack and unknown device is refused by name: "move it by hand: drag it into the group";
- arrangement automation, which the API can neither read nor copy: a parameter Live shows as automated
  (automation_state) refuses here, and the MCP server reads the saved set's lanes before it sends the move;
- clips with envelopes (a copy lost its device envelopes, 7.11.2026), a frozen track, another track taking its
  input from the track, playing into it or keyed by it (that routing would point at a deleted track);
- while Live plays.

All of it runs in this one call, so a track takes seconds (the prototype read one property per round trip: one to
two minutes a track).
"""

from __future__ import absolute_import, print_function, unicode_literals

import collections

from . import live, lom
from .browser import select_track

# class_name -> the name that loads it from the browser. Stock audio effects whose whole state is in the parameter
# list, or in PROPERTIES. Eq8, StereoGain and PhaserNew were moved on a real set (8.12.2026); the others are here by
# their parameter lists (docs/devices) and UNCONFIRMED in Live: a device whose copy reads differently fails the
# check and nothing is moved.
COPYABLE = collections.OrderedDict((
    ("Eq8", "EQ Eight"), ("StereoGain", "Utility"), ("PhaserNew", "Phaser-Flanger"), ("AutoFilter2", "Auto Filter"),
    ("Compressor2", "Compressor"), ("Limiter", "Limiter"), ("Reverb", "Reverb"), ("Echo", "Echo")))
# State a device keeps outside its parameters that the API reads and sets (Eq8Device: Stereo / L/R / M/S and
# Oversampling; CompressorDevice: the sidechain input). Eq8Device.edit_mode is which curve the panel shows: not sound.
PROPERTIES = {"Eq8": ("global_mode", "oversample"),
              "Compressor2": ("input_routing_type", "input_routing_channel")}
# Stock effects with state the API does not hold (docs/devices): a copy would sound like the source only by luck.
HIDDEN = {"Delay": "its Hi-Quality and Dry/Wet Equal-Loudness switches are in the context menu, not parameters",
          "Saturator": "its Hi-Quality switch is in the context menu, not a parameter",
          "GlueCompressor": "its Oversampling switch and its sidechain source are not parameters"}
BY_HAND = "move it by hand: drag it into the group"
MOVING = " (moving)"  # the copy's name until the original is gone
_NONE = "<not there>"
_ROUTING = ("input_routing_type", "input_routing_channel", "output_routing_type", "output_routing_channel")
_CLIP = ("name", "start_time", "end_time", "length", "looping", "loop_start", "loop_end", "start_marker", "end_marker",
         "muted", "color")
_AUDIO = ("file_path", "warping", "warp_mode", "gain", "pitch_coarse", "pitch_fine")
_SESSION = ("launch_mode", "launch_quantization", "legato", "velocity_amount")
_NOTE = ("pitch", "start_time", "duration", "velocity", "mute", "probability", "velocity_deviation", "release_velocity")


def _get(obj, attr):
    try:
        return getattr(obj, attr)
    except Exception:  # arm on a track that cannot be armed, a property this Live does not have
        return _NONE


def _put(obj, attr, value):
    """Set it if it is there and differs; a refusal shows up in the check, with the property's name."""
    if value is _NONE or _get(obj, attr) is _NONE:
        return
    try:
        if getattr(obj, attr) != value:
            setattr(obj, attr, value)
    except Exception:
        pass


def _label(item):
    return item if item is _NONE or item is None else lom.label(item)


def _route(obj, attr, source):
    """Give obj the routing source has: the option with the same name, and the same track behind it when two
    options share a name."""
    want = _get(source, attr)
    if want is _NONE or want is None or _label(_get(obj, attr)) == _label(want):
        return
    options = [o for o in (_get(obj, "available_%ss" % attr) or []) if o is not _NONE and lom.label(o) == lom.label(want)]
    same = [o for o in options if getattr(o, "attached_object", None) == getattr(want, "attached_object", None)]
    if same or options:
        _put(obj, attr, (same or options)[0])


def _same(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(a)))
        except (TypeError, ValueError):
            return False
    return a == b


def _text(v):
    s = "%r" % (v,) if not isinstance(v, str) else "'%s'" % v
    return s if len(s) <= 80 else s[:77] + "..."


class _Check(object):
    """Counts what was compared and keeps what differs, in words."""

    def __init__(self):
        self.compared, self.differences = 0, []

    def same(self, what, was, now):
        for k in was:
            self.compared += 1
            got = now.get(k, _NONE)
            if not _same(was[k], got):
                self.differences.append("%s: %s is %s, was %s" % (what, k, _text(got), _text(was[k])))

    def differs(self, text):
        self.compared += 1
        self.differences.append(text)


# --- reading a track ------------------------------------------------------------------------------------

def _notes(clip):
    try:
        notes = clip.get_notes_extended(0, 128, -16384.0, 32768.0)
    except Exception:
        notes = clip.get_notes_extended(0, 128, 0.0, 32768.0)
    return sorted(tuple(_get(n, k) for k in _NOTE) for n in notes)


def _clip(clip, session):
    audio = bool(getattr(clip, "is_audio_clip", False))
    out = collections.OrderedDict((k, _get(clip, k)) for k in _CLIP + (_AUDIO if audio else ()) + (_SESSION if session else ()))
    groove = _get(clip, "groove")
    out["groove"] = groove if groove is _NONE else live._groove_name(groove)
    if audio:
        markers = _get(clip, "warp_markers") if out["warping"] is not _NONE and out["warping"] else _NONE
        out["warp_markers"] = markers if markers is _NONE else [(m.beat_time, m.sample_time) for m in markers]
    else:
        out["notes"] = _notes(clip)
    return out


def _arrangement(t):
    return sorted(live._clips(t), key=lambda c: (c.start_time, c.end_time))


def _clip_name(song, clip):
    return "clip '%s' at bar %s" % (clip.name, live._bar(song, clip.start_time))


def _slots(t):
    return [(i, s) for i, s in enumerate(t.clip_slots) if s.has_clip]


def _named_params(device):
    """[((name, k), parameter)]: k counts parameters sharing a name, so each has one key."""
    seen, out = {}, []
    for prm in device.parameters:
        k = seen[prm.name] = seen.get(prm.name, -1) + 1
        out.append(((str(prm.name), k), prm))
    return out


def _device(device):
    out = collections.OrderedDict((("class", str(device.class_name)), ("name", str(device.name))))
    for (name, k), prm in _named_params(device):
        out["parameter '%s'%s" % (name, "#%d" % (k + 1) if k else "")] = prm.value
    for attr in PROPERTIES.get(str(device.class_name), ()):
        v = _get(device, attr)
        out[attr] = _label(v) if attr.startswith("input_routing") else v
    return out


def _mixer(t):
    m = t.mixer_device
    out = collections.OrderedDict((("volume", m.volume.value), ("pan", m.panning.value)))
    for i, s in enumerate(m.sends):
        out["send %s" % chr(65 + i)] = s.value
    for k in ("left_split_stereo", "right_split_stereo"):
        prm = _get(m, k)
        out[k] = prm if prm is _NONE else prm.value
    for k in ("panning_mode", "crossfade_assign"):
        out[k] = _get(m, k)
    for k in ("mute", "solo", "arm", "color", "current_monitoring_state"):
        out[k] = _get(t, k)
    for k in _ROUTING:
        out[k] = _label(_get(t, k))
    return out


# --- why a move would not be exact -----------------------------------------------------------------------

def _device_refusal(t, d):
    cls, shown = str(d.class_name), "'%s' on '%s'" % (d.name, t.name)
    if cls in HIDDEN:
        return "%s (%s): %s" % (shown, cls, HIDDEN[cls])
    if cls not in COPYABLE:
        kind = "an instrument" if getattr(d, "type", None) == live.INSTRUMENT else (
            "a rack" if getattr(d, "can_have_chains", False) else "a device")
        return ("%s is %s (%s) that Live's API cannot copy exactly: a freshly loaded one does not expose all its "
                "settings (Simpler: 63 of the source's 83 parameters)" % (shown, kind, cls))
    if cls not in PROPERTIES and any(x.name in live.SIDECHAIN_ON and x.value for x in d.parameters):
        return "%s (%s) has its sidechain on, and its source is not readable through Live's API" % (shown, cls)
    return None


def _automated(t):
    m = t.mixer_device
    named = [("volume", m.volume), ("pan", m.panning)] + [("send %s" % chr(65 + i), s) for i, s in enumerate(m.sends)]
    named += [("%s / %s" % (d.name, prm.name), prm) for d in t.devices for prm in d.parameters]
    return [n for n, prm in named if getattr(prm, "automation_state", 0)]


def _referrers(song, t):
    """Other tracks whose routing names this track: it would point at a deleted track after the move."""
    out = []
    for o in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
        if o == t:
            continue
        name = "Master" if o == song.master_track else o.name
        for attr, what in (("input_routing_type", "takes its input from it"), ("output_routing_type", "plays into it")):
            if getattr(_get(o, attr), "attached_object", None) == t:
                out.append("'%s' %s" % (name, what))
        for d in live._all_devices(o.devices):
            if getattr(_get(d, "input_routing_type"), "attached_object", None) == t:
                out.append("'%s' on '%s' is keyed by it" % (d.name, name))
    return out


def _blind_sidechains(song, t):
    """Devices with a sidechain on whose source the API does not show: one of them may be keyed by this track."""
    out = []
    for o in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
        for d in live._all_devices(o.devices):
            on = any(x.name in live.SIDECHAIN_ON and x.value for x in d.parameters)
            if o != t and on and _get(d, "input_routing_type") is _NONE:
                out.append("'%s' on '%s'" % (d.name, "Master" if o == song.master_track else o.name))
    return out


def _refusals(song, t, group):
    """(why not, by hand): the reasons this move is refused, and whether dragging the track in Live gets it there."""
    if t not in list(song.tracks):
        return ["'%s' is a return track or the master: only a track of the set goes in a group" % t.name], False
    if not getattr(group, "is_foldable", False):
        return ["'%s' is not a group track" % group.name], False
    if getattr(t, "is_grouped", False) and t.group_track == group:
        return ["'%s' is already in '%s'" % (t.name, group.name)], False
    if getattr(t, "is_foldable", False):
        return ["'%s' is a group track, and its tracks would have to be rebuilt too" % t.name], True
    why = []
    if getattr(song, "is_playing", False):
        why.append("Live is playing: stop it first (live_transport play=false)")
    if getattr(t, "is_frozen", False):
        why.append("'%s' is frozen: unfreeze it first" % t.name)
    hand = [x for x in (_device_refusal(t, d) for d in t.devices) if x]
    auto = _automated(t)
    if auto:
        hand.append("'%s' has automation on %s, and Live's API can neither read nor copy arrangement automation"
                    % (t.name, live._listed(auto)))
    with_env = [c for c in _arrangement(t) + [s.clip for _, s in _slots(t)] if getattr(c, "has_envelopes", False)]
    if with_env:
        hand.append("%d clip(s) on '%s' have envelopes (%s), which a copy onto another track loses"
                    % (len(with_env), t.name, live._listed([c.name for c in with_env])))
    refs = _referrers(song, t)
    if refs:
        hand.append("%s: that routing would point at a deleted track" % "; ".join(refs))
    return why + hand, bool(hand)


# --- the copy -------------------------------------------------------------------------------------------

def _load(song, ctrl, new, source, items):
    """A fresh device of source's kind at the end of new's chain, or an error when Live did not put it there.
    items: the browser items found so far in this move (a second EQ Eight is not searched for again)."""
    want = COPYABLE[str(source.class_name)]
    item = items[want] = items.get(want) or live._browser_item(ctrl, want)
    before = list(new.devices)
    select_track(song, new)
    if before:
        song.view.select_device(before[-1])
    ctrl.application().browser.load_item(item)
    after = list(new.devices)
    if len(after) != len(before) + 1 or str(after[-1].class_name) != str(source.class_name):
        raise RuntimeError("loading '%s' did not put a %s at the end of the chain (devices now: %s)" % (
            lom.label(item), source.class_name, ", ".join("'%s'" % d.name for d in after) or "none"))
    return after[-1]


def _copy_device(source, device):
    for attr in PROPERTIES.get(str(source.class_name), ()):
        if attr.startswith("input_routing"):
            _route(device, attr, source)
        else:
            _put(device, attr, _get(source, attr))
    want = dict((key, prm.value) for key, prm in _named_params(source))
    for _ in range(2):  # some parameters only enable after others are set
        for key, prm in _named_params(device):
            if key in want and not _same(prm.value, want[key]):
                try:
                    prm.value = want[key]
                except Exception:
                    pass
    _put(device, "name", source.name)


def _copy_mixer(t, new):
    a, b = t.mixer_device, new.mixer_device
    for k in ("panning_mode", "crossfade_assign"):
        _put(b, k, _get(a, k))
    pairs = [(a.volume, b.volume), (a.panning, b.panning)] + list(zip(a.sends, b.sends))
    pairs += [(_get(a, k), _get(b, k)) for k in ("left_split_stereo", "right_split_stereo")]
    for src, dst in pairs:
        if src is not _NONE and dst is not _NONE:
            _put(dst, "value", src.value)
    for attr in _ROUTING:  # a routing type before its channel
        _route(new, attr, t)
    for k in ("current_monitoring_state", "color", "mute", "solo", "arm"):
        _put(new, k, _get(t, k))


def _build(song, ctrl, t, new):
    items = {}
    for d in t.devices:
        _copy_device(d, _load(song, ctrl, new, d, items))
    for c in _arrangement(t):
        new.duplicate_clip_to_arrangement(c, c.start_time)
    for a, b in zip(_arrangement(t), _arrangement(new)):
        for k in ("color", "groove"):
            _put(b, k, _get(a, k))
    for i, slot in _slots(t):
        slot.duplicate_clip_to(new.clip_slots[i])
        for k in ("color", "groove"):
            _put(new.clip_slots[i].clip, k, _get(slot.clip, k))
    for src, dst in zip(t.clip_slots, new.clip_slots):
        _put(dst, "has_stop_button", _get(src, "has_stop_button"))
    _copy_mixer(t, new)


def _verify(song, t, new):
    check = _Check()
    a, b = _arrangement(t), _arrangement(new)
    if len(a) != len(b):
        check.differs("arrangement clips: %d on the copy, %d on the original" % (len(b), len(a)))
    for x, y in zip(a, b):
        check.same(_clip_name(song, x), _clip(x, False), _clip(y, False))
    sa, sb = dict(_slots(t)), dict(_slots(new))
    if sorted(sa) != sorted(sb):
        check.differs("session clips: in scenes %s on the copy, %s on the original" % (
            [i + 1 for i in sorted(sb)], [i + 1 for i in sorted(sa)]))
    for i in sorted(set(sa) & set(sb)):
        check.same("session clip '%s' in scene %d" % (sa[i].clip.name, i + 1), _clip(sa[i].clip, True), _clip(sb[i].clip, True))
    check.same("stop buttons", {"has_stop_button": [_get(s, "has_stop_button") for s in t.clip_slots]},
               {"has_stop_button": [_get(s, "has_stop_button") for s in new.clip_slots]})
    da, db = list(t.devices), list(new.devices)
    if [str(d.class_name) for d in da] != [str(d.class_name) for d in db]:
        check.differs("devices: %s on the copy, %s on the original" % ([str(d.name) for d in db], [str(d.name) for d in da]))
    for k, (x, y) in enumerate(zip(da, db)):
        was, now = _device(x), _device(y)
        extra = [n for n in now if n not in was]
        if extra:
            check.differs("device %d '%s': the copy exposes %d setting(s) the original does not (%s)" % (
                k + 1, x.name, len(extra), live._listed(extra)))
        check.same("device %d '%s'" % (k + 1, x.name), was, now)
    check.same("mixer", _mixer(t), _mixer(new))
    return check


def _drop(song, new):
    try:
        song.delete_track(list(song.tracks).index(new))
        return "the half-built copy was deleted"
    except Exception as e:
        return "the half-built copy '%s' could not be deleted (%s): delete it by hand" % (_get(new, "name"), e)


def move(song, p, ctrl):
    """Move `track` into the group `in_group`: rebuilt there, checked, then the original deleted. dry_run: only say
    whether it can be moved and what would be copied.

    -> {"action": "move", "track", "group", "moved": true, "arrangement_clips", "session_clips", "devices",
    "output", "checked"} or, when the copy read differently, {"moved": false, "differences": [...]} with the
    original untouched and the copy deleted. A track that cannot be moved exactly is refused (an error) before
    anything is made."""
    if not p.get("track") or not p.get("in_group"):
        raise ValueError("move needs track and in_group (the group track's name)")
    t = lom.track(song, p["track"])
    group = lom.find(list(song.tracks), p["in_group"], "track")
    why, by_hand = _refusals(song, t, group)
    if why:
        raise ValueError("'%s' was not moved into '%s', nothing was changed: %s.%s" % (
            t.name, group.name, "; ".join(why), " To get it there, %s." % BY_HAND if by_hand else ""))
    name, kind = t.name, live._kind(t)
    out = collections.OrderedDict((
        ("action", "move"), ("track", name), ("group", group.name), ("kind", kind),
        ("arrangement_clips", len(_arrangement(t))), ("session_clips", len(_slots(t))),
        ("devices", [str(d.name) for d in t.devices]), ("output", _label(_get(t, "output_routing_type")))))
    warnings = []
    blind = _blind_sidechains(song, t)
    if blind:
        warnings.append("Live's API does not show what keys %s: if '%s' does, pick the moved track there again" % (
            live._listed(blind), name))
    if warnings:
        out["warnings"] = warnings
    if p.get("dry_run"):
        return dict(out, dry_run=True, moved=False)
    was_track = getattr(song.view, "selected_track", None)
    back_to = None if was_track is None or was_track == t else was_track
    new = live.create_in_group(song, kind, group)
    try:
        new.name = name + MOVING
        _build(song, ctrl, t, new)
        check = _verify(song, t, new)
    except Exception as e:
        raise RuntimeError("'%s' was not moved into '%s': %s. The original is untouched; %s" % (
            name, group.name, e, _drop(song, new)))
    if check.differences:
        return dict(out, moved=False, differences=check.differences, checked=check.compared,
                    note="the copy did not read like the original, so the original is untouched; %s. To get it "
                         "there, %s" % (_drop(song, new), BY_HAND))
    try:
        song.delete_track(list(song.tracks).index(t))
    except Exception as e:
        raise RuntimeError("'%s' is rebuilt in '%s' as '%s' and reads like the original (%d properties), but Live "
                           "would not delete the original: %s. Delete one of the two by hand"
                           % (name, group.name, name + MOVING, check.compared, e))
    new.name = name
    try:  # a move must not move Marc's view; the moved track stands in for the one that is gone
        song.view.selected_track = back_to or new
    except Exception:
        pass
    return dict(out, moved=True, checked=check.compared, **live._group(new))
