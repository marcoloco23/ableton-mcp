"""The live_* commands: whole jobs on the open set, by name and bar, one round trip each.

Each takes (song, p, ctrl) like every dispatched command, so it also runs inside lom_batch.
Conventions (see lom.py): tracks, devices and parameters are named; bars are 1-based and
song-absolute; values are what Live shows ("-6 dB", "110 Hz", "High Pass 48dB").
"""

from __future__ import absolute_import, print_function, unicode_literals

import bisect
import collections
import math
import os
import re
import time

from . import lom, params
from .browser import select_track


def _concise(p):
    fmt = p.get("response_format", "concise")
    if fmt not in ("concise", "detailed"):
        raise ValueError("response_format is 'concise' or 'detailed', not '%s'" % fmt)
    return fmt == "concise"


def _kind(t):
    if getattr(t, "is_foldable", False):
        return "group"
    return "audio" if getattr(t, "has_audio_input", False) else "midi"


def _clips(t):
    try:
        return list(t.arrangement_clips)
    except Exception:  # the master and some group tracks have none
        return []


def _flags(t):
    out = []
    for name, attr in (("muted", "mute"), ("solo", "solo"), ("silenced by solo", "muted_via_solo"), ("armed", "arm"),
                       ("frozen", "is_frozen")):
        try:
            if getattr(t, attr):
                out.append(name)
        except Exception:  # arm on a track that cannot be armed
            pass
    return out


def _route(t, attr):
    try:
        return lom.label(getattr(t, attr))
    except Exception:
        return None


def _sends(song, t):
    try:
        return dict((r.name, lom.shown(s)) for r, s in zip(song.return_tracks, t.mixer_device.sends))
    except Exception:
        return {}


def _clip_rows(song, t, concise):
    clips = _clips(t)
    if concise:
        return lom.spans_text(song, [(c.start_time, c.end_time) for c in clips])
    return [dict({"name": c.name, "bars": lom.bars_text(song, c.start_time, c.end_time)},
                 **({"muted": True} if getattr(c, "muted", False) else {})) for c in clips]


# --- what sounds where ----------------------------------------------------------------------
#
# A track sounds from its clips, or from another track through its input: on 20.11.2026 BASS MID
# played SUB's MIDI (input "SUB / Post FX", monitor In) and had no clip, so a read of the clips alone
# said it played nowhere. Live's manual (Routing and I/O, Monitoring):
# - In: the input is always heard, armed or not, and the track's own clips are suppressed;
# - Auto: the input is heard while the track is armed, except while the track plays a clip;
# - Off: only the clips.
# A source feeds what it plays before its own mixer (Pre FX, Post FX, and MIDI: a muted MIDI source
# still drives the other track's instrument), after it with Post Mixer (then its mute and solo count).
# A group feeds what its tracks play; the Main (also Resampling) and a return what any other track plays.
# Solo is Live's own answer, track.muted_via_solo: True on every track a solo silences, and not on the
# returns under Solo in Place, the groups around a soloed track or a source feeding one.
# A MIDI clip sounds only in the bars its notes play (looped clips unrolled as live_notes_read reads
# them): on 20.11.2026 SUB's clips at bars 145-152 were emptied on purpose and still read as playing.
# An audio clip sounds over its span. Sounding is kept in whole bars.

def _heard_input(t):
    """'In', 'Auto' (armed: heard where the track plays no clip) or None: when Live hears t's input."""
    try:
        m, armed = t.current_monitoring_state, bool(t.arm)
    except Exception:  # groups, returns and the master have no monitor
        return None
    return "In" if m == 0 else ("Auto" if m == 1 and armed else None)


def _on(t, attr):
    try:
        return bool(getattr(t, attr))
    except Exception:
        return False


def _bars_of(song, spans):
    """[(from, to)] song beats -> the whole bars they touch, merged, as [(from, to)] beats."""
    bpb, out = lom.beats_per_bar(song), []
    for a, b in sorted((math.floor(a / bpb + 1e-6) * bpb, math.ceil(max(b, a + 1e-3) / bpb - 1e-6) * bpb)
                         for a, b in spans):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def _sounds(song, clip):
    """Where an arrangement clip sounds, in whole bars: an audio clip over its span, a MIDI clip where its
    unmuted notes play, its loop unrolled (one notes read per clip)."""
    if not getattr(clip, "is_midi_clip", False):
        return _bars_of(song, [(clip.start_time, clip.end_time)])
    segs = _segments(clip)
    lo = min(ct for _, _, ct in segs) if segs else 0.0
    hi = max(ct + b - a for a, b, ct in segs) if segs else 0.0
    notes = [n for n in clip.get_notes_extended(0, 128, lo, hi - lo) if not getattr(n, "mute", False)]
    return _bars_of(song, [(a0 + n.start_time - ct, min(b0, a0 + n.start_time - ct + n.duration))
                           for a0, b0, ct in segs for n in notes if ct <= n.start_time < ct + (b0 - a0)])


class Sound(object):
    """What sounds where, from one read of the set: each track's clips and their notes, input, mixer and group.

    With scene (its position, 0 the top one) the clips are that scene's Session clips, as if it were fired, each
    one sounding over the bar span (0, one bar): a Session clip loops. Otherwise the arrangement's, and a track
    playing a Session clip (playing_slot_index) is noted in session[k]: Live plays that clip on it instead of the
    arrangement until Back to Arrangement (listen applies it)."""

    def __init__(self, song, scene=None):
        self.song, self.scene = song, scene
        ts = self.tracks = list(song.tracks)
        self.group = [_kind(t) == "group" for t in ts]
        self.parent = [next((j for j, g in enumerate(ts) if g == t.group_track), None)
                       if getattr(t, "is_grouped", False) else None for t in ts]
        self.mute = [_on(t, "mute") for t in ts]
        self.by_solo = [_on(t, "muted_via_solo") for t in ts]
        self.soloed = [t.name for t in ts + list(song.return_tracks) if _on(t, "solo")]
        self.spans, self.via, self.post_mixer, self.rows, self.monitor = [], [], [], [], []
        for t in ts:
            mode, src, row = _heard_input(t), None, {}
            self.monitor.append(mode)
            if mode:
                rt = t.input_routing_type
                obj = getattr(rt, "attached_object", None)
                if obj is not None:  # a track, a group, a return or the Main
                    src = next((j for j, u in enumerate(ts) if u == obj), "any")
                elif lom.label(rt) == "Resampling":
                    src = "any"
                if src is not None:
                    channel = _route(t, "input_routing_channel") or ""
                    row = {"plays_via": ts[src].name if src != "any" else lom.label(rt),
                           "input": lom.label(rt) + (" / " + channel if channel else ""),
                           "monitor": "In" if mode == "In" else "Auto (armed: where it plays no clip)"}
                    self.post_mixer.append(channel == "Post Mixer")
            if src is None:
                self.post_mixer.append(False)
            self.via.append(src)
            self.rows.append(row)
            self.spans.append([] if mode == "In" else self._own(t))
        self.heard = [self._heard(k) for k in range(len(ts))]
        self.session = [None if scene is not None or self.group[k] else _session(song, t) for k, t in enumerate(ts)]

    def _own(self, t):
        """Where t's own clips sound: the arrangement's, or the scene's clip over its one-bar span."""
        if self.scene is None:
            return [x for c in _clips(t) if not getattr(c, "muted", False) for x in _sounds(self.song, c)]
        clip = _scene_clip(t, self.scene)
        return [(0.0, lom.beats_per_bar(self.song))] if clip is not None and _slot_sounds(clip) else []

    def audible(self, k, solo=True):
        """Its mixer and every group around it let it through (and, with solo, no solo silences it)."""
        j = k
        while j is not None:
            if self.mute[j]:
                return False
            j = self.parent[j]
        return not (solo and self.by_solo[k])

    def _heard(self, k, seen=(), spans=None):
        """Where track k makes sound before its mixer, in whole bars: its clips, and what its input hears.
        spans: each track's own, when not self.spans (listen's, with the Session clips in)."""
        spans = self.spans if spans is None else spans
        if k in seen:
            return []
        seen += (k,)
        n = range(len(self.tracks))
        if self.group[k]:
            out = [x for j in n if self.parent[j] == k and not self.mute[j] for x in self._heard(j, seen, spans)]
        else:
            out, src = list(spans[k]), self.via[k]
            if src == "any":
                out += [x for j in n if j != k and not self.group[j] and self.audible(j)
                        for x in self._heard(j, seen, spans)]
            elif src is not None and (not self.post_mixer[k] or self.audible(src)):
                out += self._heard(src, seen, spans)
        return _bars_of(self.song, out)

    def section(self, s, e):
        """(playing, silenced by solo) in [s, e): the tracks heard there, and those a solo silences."""
        on = [k for k in range(len(self.tracks)) if not self.group[k] and self.audible(k, solo=False)
              and any(a < e and b > s for a, b in self.heard[k])]
        return ([self.tracks[k].name for k in on if not self.by_solo[k]],
                [self.tracks[k].name for k in on if self.by_solo[k]])

    def blocked(self, k):
        """Why what track k plays does not reach the master, or None: a solo elsewhere, then its own channel (mute,
        fader, instrument, a Utility, the output), then each channel the sound passes on the way (its group, the
        groups around that, or the track its output goes to)."""
        if self.by_solo[k]:
            return "solo elsewhere: %s soloed" % ", ".join("'%s'" % n for n in self.soloed)
        j, seen = k, set()
        while j is not None and j not in seen:
            seen.add(j)
            why, nxt = self._channel(j)
            if why:
                t = self.tracks[j]
                return ("track " if j == k else "group '%s' " % t.name if self.group[j]
                        else "its output goes to '%s', which is " % t.name) + why
            j = nxt
        return None

    def _channel(self, j):
        """(why track j's channel lets nothing through, or None; where the sound goes next: a track's position,
        or None for the master)."""
        t = self.tracks[j]
        if self.mute[j]:
            return "muted", None
        vol = t.mixer_device.volume
        if vol.value <= vol.min + 1e-9:
            return "fader at %s" % lom.shown(vol), None
        if not self.group[j] and _kind(t) == "midi":
            if not getattr(t, "has_audio_output", True):
                return "with no instrument: its MIDI makes no sound (output %s)" % _route(t, "output_routing_type"), None
            inst = next((d for d in t.devices if getattr(d, "type", 0) == INSTRUMENT), None)
            if inst is not None and not _device_on(inst):
                return "with its instrument '%s' off" % inst.name, None
        for d in t.devices:
            why = _utility_shut(d)
            if why:
                return "shut by %s (at the playhead: automation may move it)" % why, None
        out = getattr(t, "output_routing_type", None)
        name = lom.label(out) if out is not None else ""
        if name == "Sends Only":
            sends = ["send %s %s" % (r.name, lom.shown(x)) for r, x in zip(self.song.return_tracks, t.mixer_device.sends)
                     if x.value > x.min + 1e-9 and not _on(r, "mute")]
            return ("output Sends Only: only %s reach%s the master" % (", ".join(sends), "es" if len(sends) == 1 else "")
                    if sends else "output Sends Only, and no send reaches an unmuted return"), None
        if name == "No Output":
            return "output No Output", None
        if name.startswith("Ext."):
            return "output %s: to an audio interface output, not the master" % name, None
        obj = getattr(out, "attached_object", None)
        if obj is not None and not obj == self.song.master_track:
            at = next((m for m, u in enumerate(self.tracks) if u == obj), None)
            if at is not None and at != self.parent[j]:
                return None, at
        return None, self.parent[j]

    def listen(self, s, e):
        """Each track in [s, e) (song beats; a scene's span when self.scene): heard [{track, volume, ...}] with
        via, session and notes_pass where they apply; silent [{track, why}], the tracks that play there and do not
        reach the master; idle, those that play nothing there."""
        n, spans = len(self.tracks), list(self.spans)
        for k, sess in enumerate(self.session):
            if sess is not None and self.monitor[k] != "In":
                spans[k] = [(s, e)] if sess["sounds"] else []
        heard, silent, idle = [], [], []
        for k in range(n):
            if self.group[k]:
                continue
            t, plays = self.tracks[k], self._heard(k, spans=spans)
            name = t.name
            if any(a < e - 1e-9 and b > s + 1e-9 for a, b in plays):
                why = self.blocked(k) or self._offline(k, s, e)
                if why:
                    silent.append({"track": name, "why": why})
                    continue
                row = dict({"track": name, "volume": lom.shown(t.mixer_device.volume)}, **_group(t))
                if self.rows[k].get("plays_via"):
                    row["via"] = self.rows[k]["plays_via"]
                sess = self.session[k]
                if sess is not None and self.monitor[k] != "In":
                    row["session"] = "plays Session clip '%s' (scene %d), not the arrangement" % (
                        sess["clip"].name, sess["slot"] + 1)
                passes = [d.name for d in t.devices if getattr(d, "type", 0) == MIDI_EFFECT and _device_on(d)]
                if passes and _kind(t) == "midi":
                    row["notes_pass"] = passes
                heard.append(row)
                continue
            why = self._held(k, s, e)
            if why:
                silent.append({"track": name, "why": why})
            else:
                idle.append(name)
        return {"heard": heard, "silent": silent, "idle": idle}

    def _window_clips(self, k, s, e):
        t = self.tracks[k]
        if self.scene is not None:
            c = _scene_clip(t, self.scene)
            return [c] if c is not None else []
        return [c for c in _clips(t) if c.start_time < e - 1e-9 and c.end_time > s + 1e-9]

    def _held(self, k, s, e):
        """Why a track that would play in [s, e) plays nothing there, or None when it has nothing to play: a Session
        clip in the arrangement's place, monitor In, a muted clip."""
        sess, own = self.session[k], self._window_clips(k, s, e)
        sounding = [c for c in own if not getattr(c, "muted", False)]
        if sess is not None and self.monitor[k] != "In" and any(a < e and b > s for a, b in self.spans[k]):
            if sess["slot"] is None:
                return ("stopped in Session (Back to Arrangement is lit): it does not play its arrangement clips "
                        "until Back to Arrangement")
            return "Session clip '%s' (scene %d) overrides the arrangement, and plays nothing" % (
                sess["clip"].name, sess["slot"] + 1)
        if self.monitor[k] == "In" and sounding:
            return "monitor In: it plays its input (%s), and its own clips are silenced" % self._input(k)
        muted = [c for c in own if getattr(c, "muted", False)]
        return "clip muted: %s" % _listed("'%s'" % c.name for c in muted) if muted else None

    def _input(self, k):
        t = self.tracks[k]
        channel = _route(t, "input_routing_channel") or ""
        return lom.label(t.input_routing_type) + (" / " + channel if channel else "")

    def _offline(self, k, s, e):
        """'offline media: …' when every audio clip t plays in [s, e) is missing its file (and it is not frozen)."""
        t = self.tracks[k]
        if self.via[k] is not None or _on(t, "is_frozen"):
            return None
        clips = [c for c in self._window_clips(k, s, e) if not getattr(c, "muted", False)]
        gone = [c for c in clips if _missing(c)]
        if gone and len(gone) == len(clips):
            return "offline media: %s" % _listed(os.path.basename(str(c.file_path)) for c in gone)
        return None

    def warning(self):
        if not self.soloed:
            return None
        quiet = sum(1 for k in range(len(self.tracks)) if self.by_solo[k] and not self.group[k])
        return ("SOLO IS ON: %s soloed, so %d other tracks are silent. Playback, bounces and recordings hear only "
                "what is soloed; unsolo before recording." % (", ".join("'%s'" % n for n in self.soloed), quiet))


def _device_on(d):
    on = next((x for x in d.parameters if x.name == "Device On"), None)
    return on is None or bool(on.value)


def _utility_shut(d):
    """'Utility 'Fade' gain -inf dB' (or Mute on) for a Utility switched on that lets nothing through, else None.
    Fades and rides go on a Utility's gain, so a fade-out can leave it at -inf where the playhead stopped."""
    if getattr(d, "class_name", "") != "StereoGain" or not _device_on(d):
        return None
    for x in d.parameters:
        if x.name == "Gain" and lom.shown(x).startswith("-inf"):
            return "Utility '%s' gain %s" % (d.name, lom.shown(x))
        if x.name == "Mute" and x.value:
            return "Utility '%s' Mute on" % d.name
    return None


def _scene_clip(t, scene):
    slots = list(getattr(t, "clip_slots", []))
    if not 0 <= scene < len(slots) or not slots[scene].has_clip:
        return None
    return slots[scene].clip


def _clip_notes(clip):
    """The unmuted notes a Session clip plays (looped: its loop; else to its end marker)."""
    end = _segments(clip, session=True)[0][1]
    return [x for x in clip.get_notes_extended(0, 128, 0.0, end) if not getattr(x, "mute", False)]


def _slot_sounds(clip):
    if getattr(clip, "muted", False):
        return False
    return bool(_clip_notes(clip)) if getattr(clip, "is_midi_clip", False) else True


def _missing(clip):
    path = getattr(clip, "file_path", None) if getattr(clip, "is_audio_clip", False) else None
    return bool(path) and not os.path.exists(str(path))


def _session(song, t):
    """{slot, clip, sounds} when t plays a Session clip, not the arrangement (Live's playing_slot_index; the clip
    plays on, looped, until Back to Arrangement); slot None when t was stopped in Session (playing_slot_index -2,
    the Clip Stop slot, while Back to Arrangement is lit). None when it follows the arrangement."""
    i = getattr(t, "playing_slot_index", -1)
    if i >= 0:
        clip = _scene_clip(t, i)
        if clip is not None:
            return {"slot": i, "clip": clip, "sounds": _slot_sounds(clip)}
    if i == -2 and getattr(song, "back_to_arranger", False):
        return {"slot": None, "clip": None, "sounds": False}
    return None


def _group(t):
    return {"group": t.group_track.name} if getattr(t, "is_grouped", False) else {}


# --- the audit: what in the set trips the work up, before any work ---------------------------
#
# Each check comes from a day it cost: four tracks named HOOK (the recorder and live_track refuse the
# name), a REV CRASH clip at bar 145 0 beats long and silent, an OPEN HAT seat with its Simpler loaded
# duplicated because it had no clip (21.11.2026), REC / CAND tracks and CANDIDATES scenes left behind,
# SERUM soloed all evening (20.11.2026), clips running past the END locator. One place: live_audit,
# live_overview's "audit" lines, and through them dj produce audit, map, track context and checklist.

SHORT_BEATS = 0.25    # an arrangement clip shorter than a 16th is all but silent
TEMP_TRACK = re.compile(r"^(REC|CAND|BUILD LOOP)\b|\bCAND$")   # live_record's REC, candidates' CAND / KICK CAND
TEMP_SCENE = re.compile(r"^CANDIDATES\b")
INSTRUMENT = 1        # Live's DeviceType.instrument: Simpler, Sampler, Drum and Instrument Racks, plug-in instruments
MIDI_EFFECT = 4       # DeviceType.midi_effect: Chord, Pitch, Scale, Arpeggiator change the notes before the instrument
SIDECHAIN_ON = ("S/C On", "Sidechain On")


def _listed(names, most=12):
    names = list(names)
    return ", ".join(names[:most]) + (" … (%d in all)" % len(names) if len(names) > most else "")


def _bar(song, beat):
    return "%g" % round(lom.bar_of(song, beat), 2)


def _last_bar(song, end):
    """Where a span ending at beat ``end`` stops, the way bars are counted: its last bar when it ends on a bar line
    (a clip to beat 832 runs to bar 208), else the position ("112.75")."""
    b = lom.bar_of(song, end)
    return "%d" % (round(b) - 1) if abs(b - round(b)) < 1e-6 else "%g" % round(b, 2)


def _issues(song, sound):
    """[(check, one line)], in the order they cost work."""
    ts, out = sound.tracks, []
    at = collections.OrderedDict()
    for k, t in enumerate(ts):
        at.setdefault(t.name, []).append(k + 1)
    for name, ks in at.items():
        if len(ks) > 1:
            out.append(("duplicate names", "%d tracks named '%s' (tracks %s): live_track and the recorder refuse the "
                        "name; say %s" % (len(ks), name, ", ".join(map(str, ks)),
                                          ", ".join("'%s#%d'" % (name, n + 1) for n in range(len(ks))))))
    short = ["%s at %s (%g beats)" % (t.name, _bar(song, c.start_time), round(c.end_time - c.start_time, 3))
             for t in ts for c in _clips(t) if c.end_time - c.start_time < SHORT_BEATS]
    if short:
        out.append(("short clips", "clips under a 16th, all but silent: " + _listed(short)))
    grid = _grid(song, ts)
    if grid:
        out.append(("grid", "clips off the 16th grid, overlapping or with a dropout (flams and gaps): " + _listed(grid)))
    cues = dict((c.name.strip().upper(), c.time) for c in song.cue_points)
    if "END" in cues:
        past = ["%s to %s" % (t.name, _last_bar(song, max(c.end_time for c in _clips(t))))
                for t in ts if any(c.end_time > cues["END"] + 1e-6 for c in _clips(t))]
        if past:
            out.append(("past END", "clips run past the END locator (bar %s): %s" % (_bar(song, cues["END"]),
                                                                                    _listed(past))))
    missing = [n for n in ("START", "END") if n not in cues]
    if missing:
        out.append(("locators", "no %s locator" % " or ".join(missing)))
    temp = [t.name for t in ts if TEMP_TRACK.search(t.name)]
    temp_scenes = [s.name for s in song.scenes if TEMP_SCENE.match(s.name.strip())]
    if temp or temp_scenes:
        out.append(("leftovers", "; ".join(x for x in ("tracks " + _listed(temp) if temp else "",
                                                       "scenes " + _listed(temp_scenes, 4) if temp_scenes else "") if x)
                    + ": left by a recording or a candidates round"))
    if sound.soloed:
        out.append(("solo", sound.warning()))
    muted = [t.name for t in ts + list(song.return_tracks) if _on(t, "mute")]
    if muted:
        out.append(("muted", "muted: " + _listed(muted)))
    seats = [t.name for k, t in enumerate(ts) if not sound.group[k] and sound.via[k] is None and not _clips(t)
             and not TEMP_TRACK.search(t.name) and any(getattr(d, "type", 0) == INSTRUMENT for d in t.devices)]
    if seats:
        out.append(("unused seats", "an instrument loaded, no clip in the arrangement (use the seat before adding a "
                    "track): " + _listed(seats)))
    return out


GRID_BEATS = 0.25     # the 16th grid: an edge off it flams against the kick
GRID_SLACK = 1e-3     # beats: Live keeps clip times at about float precision


def _sections(song):
    """The locator sections as [(start, name)], START first when no locator sits at the song's start."""
    cues = sorted((c.time, c.name) for c in song.cue_points)
    if not cues or cues[0][0] > 0:
        cues.insert(0, (0.0, "START"))
    return cues


def _section_at(sections, beat):
    return max(k for k, (s, _) in enumerate(sections) if s <= beat + GRID_SLACK)


def _grid(song, ts):
    """Per track, only the problems: a MIDI clip or a looped audio clip starting or ending off the 16th grid, clips
    overlapping, and a gap under a bar between two clips inside one section. Flams and dropouts from to_arrangement
    and hand moves were found late in the polish run (roadmap W1.14). An audio clip that does not loop is left out:
    a vocal is cut in its breaths, off the grid on purpose. Clips under a 16th are the short clips check's."""
    bpb, sections, out = lom.beats_per_bar(song), _sections(song), []
    off = lambda x: abs(x / GRID_BEATS - round(x / GRID_BEATS)) * GRID_BEATS > GRID_SLACK
    for t in ts:
        clips = sorted((c for c in _clips(t) if c.end_time - c.start_time >= SHORT_BEATS), key=lambda c: c.start_time)
        for c in clips:
            if getattr(c, "is_midi_clip", False) or getattr(c, "looping", False):
                edges = [w for w, x in (("starts", c.start_time), ("ends", c.end_time)) if off(x)]
                if edges:
                    out.append("%s: clip '%s' at %s %s off the grid" % (
                        t.name, c.name, lom.bars_text(song, c.start_time, c.end_time), " and ".join(edges)))
        for a, b in zip(clips, clips[1:]):
            if b.start_time < a.end_time - GRID_SLACK:
                out.append("%s: clip '%s' at %s overlaps '%s' (%s)" % (
                    t.name, b.name, _bar(song, b.start_time), a.name, lom.bars_text(song, a.start_time, a.end_time)))
            elif GRID_SLACK < b.start_time - a.end_time < bpb - GRID_SLACK and \
                    _section_at(sections, a.end_time) == _section_at(sections, b.start_time):
                out.append("%s: a %g-beat gap at %s between '%s' and '%s', inside %s" % (
                    t.name, round(b.start_time - a.end_time, 3), lom.bars_text(song, a.end_time, b.start_time),
                    a.name, b.name, sections[_section_at(sections, a.end_time)][1]))
    return out


def _all_devices(devices):
    for d in devices:
        yield d
        if getattr(d, "can_have_chains", False):
            for c in d.chains:
                for x in _all_devices(c.devices):
                    yield x


def _sidechains(song):
    """[{device, keyed_by, tracks}]: every Kickstart, and every device with its sidechain switched on, by what keys it.
    keyed_by is the device's sidechain input as Live shows it, or None where Live's API does not expose it
    (plug-ins such as Kickstart, Glue Compressor)."""
    rows = collections.OrderedDict()
    for t in list(song.tracks) + list(song.return_tracks) + [song.master_track]:
        name = "Master" if t == song.master_track else t.name
        for d in _all_devices(t.devices):
            kind = str(getattr(d, "class_display_name", "") or d.name)
            if "kickstart" not in (kind + " " + d.name).lower():
                sc = next((x for x in d.parameters if x.name in SIDECHAIN_ON), None)
                if sc is None or not sc.value:
                    continue
            key = None
            rt = getattr(d, "input_routing_type", None)
            if rt is not None:
                ch = _route(d, "input_routing_channel")
                key = lom.label(rt) + (" / " + ch if ch else "")
            rows.setdefault((kind, key), []).append(name)
    return [{"device": k, "keyed_by": key, "tracks": list(dict.fromkeys(ts))} for (k, key), ts in rows.items()]


def audit(song, p, ctrl):
    """What in the set trips the work up, read-only: duplicate track names, clips under a 16th, clips off the 16th
    grid, overlapping or with a dropout under a bar inside a section (see _grid), clips past the END
    locator and missing START / END, REC / CAND / BUILD LOOP tracks and CANDIDATES scenes, solo and mute,
    instruments loaded on tracks with no clip, and the sidechain map."""
    return {"issues": [{"check": c, "text": text} for c, text in _issues(song, Sound(song))],
            "sidechain": _sidechains(song)}


# --- reading -------------------------------------------------------------------------------

def overview(song, p, ctrl):
    """The whole set: sections from the locators with what sounds in each, every track in one line.
    A track playing another's clips through its input says so (plays_via); a solo is the first thing said,
    then the audit's lines (see audit), when there are any."""
    concise = _concise(p)
    sound = Sound(song)
    tracks = []
    for k, t in enumerate(sound.tracks):
        row = {"name": t.name, "kind": _kind(t)}
        if getattr(t, "is_grouped", False):
            row["group"] = t.group_track.name
        row["flags"] = _flags(t)
        row["volume"] = lom.shown(t.mixer_device.volume)
        row["output"] = _route(t, "output_routing_type")
        row["devices"] = [d.name for d in t.devices]
        row.update(sound.rows[k])
        row["clips"] = _clip_rows(song, t, concise)
        if not concise:
            row["sounds"] = lom.spans_text(song, sound.heard[k])
            row["pan"] = lom.shown(t.mixer_device.panning)
            row["sends"] = _sends(song, t)
        tracks.append(dict((key, v) for key, v in row.items() if v or not concise))
    end = max([c.end_time for t in sound.tracks for c in _clips(t)] or [lom.beats_per_bar(song)])
    cues = _sections(song)
    sections = []
    for k, (s, name) in enumerate(cues):
        e = cues[k + 1][0] if k + 1 < len(cues) else max(end, s + lom.beats_per_bar(song))
        playing, silenced = sound.section(s, e)
        sections.append(dict({"name": name, "bars": lom.bars_text(song, s, e), "playing": playing},
                             **({"silenced_by_solo": silenced} if sound.soloed else {})))
    head = {"warning": sound.warning(), "soloed": sound.soloed} if sound.soloed else {}
    found = [text for c, text in _issues(song, sound) if c != "solo"]  # the warning above says the solo
    head.update({"audit": found} if found else {})
    head["heard"] = _heard_line(song, sound)
    return dict(head, **{
        "tempo": song.tempo,
        "signature": "%d/%d" % (song.signature_numerator, song.signature_denominator),
        "loop": dict({"on": bool(song.loop)}, bars=lom.bars_text(song, song.loop_start, song.loop_start + song.loop_length)),
        "sections": sections,
        "tracks": tracks,
        "returns": [dict({"name": r.name, "volume": lom.shown(r.mixer_device.volume), "devices": [d.name for d in r.devices]},
                         **({"flags": _flags(r)} if _flags(r) else {})) for r in song.return_tracks],
        "master": {"volume": lom.shown(song.master_track.mixer_device.volume),
                   "devices": [d.name for d in song.master_track.devices]},
    })


# --- heard: what reaches the master ---------------------------------------------------------
#
# "In the set" is not "heard". The CLAP stayed muted through four A/B rounds, the Stank Face demo went up with
# the stab and the vocal muted, and on 29.11.2026 an arrangement was built with the vocals muted: the mute was
# only a flag in a list. live_heard says, per track, heard or not and why not, for the bar at the playhead, any
# bars, or a Session scene as if it were fired. One model with the overview's sections (Sound).

def _now(song):
    """The bar the playhead is in, as [start, end) beats."""
    bpb = lom.beats_per_bar(song)
    s = math.floor(song.current_song_time / bpb + 1e-6) * bpb
    return s, s + bpb


def _heard_warnings(song, sound):
    out = [sound.warning()] if sound.soloed else []
    vol = song.master_track.mixer_device.volume
    if vol.value <= vol.min + 1e-9:
        out.append("The master's fader is at %s: nothing reaches the speakers" % lom.shown(vol))
    if sound.scene is None and getattr(song, "back_to_arranger", False):
        named = [t.name for t, x in zip(sound.tracks, sound.session) if x is not None]
        out.append("Back to Arrangement is lit: tracks that played or were stopped in Session do not follow the "
                   "arrangement%s; Live's API names only those playing a Session clip now. Press Back to Arrangement "
                   "before a take or an A/B" % (" (%s)" % _listed(named) if named else ""))
    return out


def _heard_line(song, sound):
    """The overview's one line: what reaches the master in the bar at the playhead."""
    s, _ = _now(song)
    h = sound.listen(*_now(song))
    n = len(h["heard"])
    text = "bar %d (the playhead): %d track%s reach%s the master" % (
        round(lom.bar_of(song, s)), n, "" if n == 1 else "s", "es" if n == 1 else "")
    if h["silent"]:
        text += "; %d play%s there and %s not heard: %s" % (
            len(h["silent"]), "s" if len(h["silent"]) == 1 else "", "is" if len(h["silent"]) == 1 else "are",
            _listed("%s (%s)" % (r["track"], r["why"]) for r in h["silent"]))
    session = [r["track"] for r in h["heard"] if r.get("session")]
    if session:
        text += "; %s play%s a Session clip, not the arrangement" % (_listed(session), "s" if len(session) == 1 else "")
    return text + ". live_heard says it for any bars or a scene"


def heard(song, p, ctrl):
    """What reaches the master: for the bar at the playhead (no bars, no scene), for bars ("49-64"), or for a
    Session scene as if it were fired (scene, its name or number). heard: [{track, volume, group?, via?, session?,
    notes_pass?}] (via: the track it plays through its input; session: the Session clip it plays instead of the
    arrangement; notes_pass: the MIDI effects its notes pass before the instrument). silent: [{track, why}], the
    tracks that play there and are not heard, each with why: its mute, a group's, a solo elsewhere, a fader at
    -inf, its instrument off, a Utility shut, its output (Sends Only, No Output, Ext. Out), a muted clip, monitor
    In over its clips, offline media, a Session clip or a stop in Session in the arrangement's place. idle: the
    tracks with nothing to play there. tracks narrows the answer (a group brings its tracks)."""
    if p.get("bars") is not None and p.get("scene") is not None:
        raise ValueError("give bars (the arrangement) or scene (a Session scene), not both")
    if p.get("scene") is not None:
        sc = lom.scene(song, p["scene"])
        k = list(song.scenes).index(sc)
        sound, (s, e) = Sound(song, scene=k), (0.0, lom.beats_per_bar(song))
        where = "scene %d '%s', as if it were fired" % (k + 1, sc.name)
    else:
        sound = Sound(song)
        if p.get("bars") is not None:
            s, e = lom.parse_bars(song, p["bars"])
            where = "bars %s" % lom.bars_text(song, s, e)
        else:
            s, e = _now(song)
            where = "bar %d, where the playhead is (%s)" % (round(lom.bar_of(song, s)),
                                                           "playing" if song.is_playing else "stopped")
    out = sound.listen(s, e)
    if p.get("tracks"):
        want = set()
        for name in p["tracks"]:
            t = lom.track(song, name)
            k = next((j for j, u in enumerate(sound.tracks) if u == t), None)
            if k is None:
                raise ValueError("'%s' is a return or the master; live_heard answers for tracks" % name)
            for j in range(len(sound.tracks)):
                g = j
                while g is not None and g != k:
                    g = sound.parent[g]
                if g == k:
                    want.add(sound.tracks[j].name)
        out = {"heard": [r for r in out["heard"] if r["track"] in want],
               "silent": [r for r in out["silent"] if r["track"] in want],
               "idle": [n for n in out["idle"] if n in want]}
    warnings = _heard_warnings(song, sound)
    return dict(dict({"where": where}, **({"warnings": warnings} if warnings else {})), **out)


def _device(dev, concise):
    ps = list(dev.parameters)
    on = next((x for x in ps if x.name == "Device On"), None)
    out = {"name": dev.name, "type": getattr(dev, "class_name", type(dev).__name__)}
    if on is not None:
        out["on"] = bool(on.value)
    rest = [x for x in ps if x is not on]
    out["params"] = dict((x.name, lom.shown(x)) for x in rest) if concise else [lom.param_info(x) for x in rest]
    if getattr(dev, "can_have_chains", False):
        out["chains"] = [{"name": c.name, "devices": [_device(d, concise) for d in c.devices]} for c in dev.chains]
    return out


def track(song, p, ctrl):
    """One track in depth: mixer, sends, routing, every device with every parameter as shown, clips.
    p["track"] may go down to one device: 'SERUM BASS / Saturator'."""
    concise = _concise(p)
    tg = lom.target(song, p["track"])
    if tg.param is not None or tg.setting:
        raise ValueError("'%s' is a setting; live_track reads a track or a device on it" % p["track"])
    t = tg.track
    if tg.device is not None:
        return {"track": t.name, "device": _device(tg.device, concise)}
    out = {"name": t.name, "kind": _kind(t)}
    if getattr(t, "is_grouped", False):
        out["group"] = t.group_track.name
    out["flags"] = _flags(t)
    out["mixer"] = {"volume": lom.shown(t.mixer_device.volume), "pan": lom.shown(t.mixer_device.panning),
                    "sends": _sends(song, t)}
    out["routing"] = dict((k, _route(t, a)) for k, a in sorted(lom.ROUTING.items()))
    try:
        out["routing"]["monitor"] = lom.MONITOR[t.current_monitoring_state]
    except Exception:
        pass
    out["devices"] = [_device(d, concise) for d in t.devices]
    out["clips"] = _clip_rows(song, t, concise)
    return out


# --- setting -------------------------------------------------------------------------------

class _Named(object):
    def __init__(self, name):
        self.name = name


def _prepare(song, change, earlier):
    """Check one change without applying it: (before, apply, undo, after).

    ``earlier`` holds the (track, setting) pairs earlier changes in the same call set (tracks compared
    with ==: Live hands out a new wrapper for the same track on every read, so id() differs): a
    routing channel after its routing type is looked up when it is applied, among the
    channels the new type offers.
    """
    if not isinstance(change, dict) or "target" not in change or "value" not in change:
        raise ValueError("each change is {\"target\": \"Track / Device / Param\", \"value\": \"110 Hz\"}")
    text, value = change["target"], change["value"]
    tg = lom.target(song, text)
    t = tg.track
    if tg.param is not None or tg.device is not None:
        prm = tg.param
        if prm is None:
            prm = next((x for x in tg.device.parameters if x.name == "Device On"), None)
            if prm is None:
                raise ValueError("'%s' is a device; set one of its parameters, or switch it with on/off" % text)
            value = 1.0 if lom.to_bool(value, text) else 0.0
        if not getattr(prm, "is_enabled", True):
            raise ValueError("'%s' cannot be changed now: Live has it disabled (a macro or another control holds it)"
                             % text)
        raw, old = params.resolve_value(prm, value), prm.value
        return (lom.shown(prm), lambda: setattr(prm, "value", raw), lambda: setattr(prm, "value", old),
                lambda: lom.shown(prm))
    s = tg.setting
    if s is None:
        raise ValueError("'%s' names a track; add a device, parameter or setting (volume, pan, send A, mute, solo, "
                         "arm, output, output channel, input, input channel, monitor)" % text)
    is_master = t is song.master_track
    if is_master and s in ("mute", "solo", "arm", "monitor"):
        raise ValueError("'%s': the master has no %s" % (text, s))
    if s in ("arm", "monitor") and not getattr(t, "can_be_armed", False):
        raise ValueError("'%s': '%s' cannot be armed, so it has no %s (group and return tracks don't)" % (text, t.name, s))
    if s in ("mute", "solo", "arm"):
        b, old = lom.to_bool(value, text), bool(getattr(t, s))
        read = lambda: "on" if getattr(t, s) else "off"
        return (read(), lambda: setattr(t, s, b), lambda: setattr(t, s, old), read)
    if s == "monitor":
        m = lom.MONITOR.index(lom.find([_Named(x) for x in lom.MONITOR], str(value), "monitor setting").name)
        old = t.current_monitoring_state
        read = lambda: lom.MONITOR[t.current_monitoring_state]
        return (read(), lambda: setattr(t, "current_monitoring_state", m),
                lambda: setattr(t, "current_monitoring_state", old), read)
    attr = lom.ROUTING[s]
    pick = lambda: lom.find(getattr(t, "available_%ss" % attr), str(value), "%s option" % s, " of '%s'" % t.name)
    later = s.endswith(" channel") and any(tr == t and st == s.split()[0] for tr, st in earlier)
    option = None if later else pick()
    old = getattr(t, attr)
    read = lambda: _route(t, attr)
    return (_route(t, attr), lambda: setattr(t, attr, option or pick()), lambda: setattr(t, attr, old), read)


def check_changes(song, changes):
    """live_set's changes, checked and not applied: "target: before -> value", or the problem with each."""
    out, errors, earlier = [], [], []
    for k, change in enumerate(changes or []):
        try:
            before = _prepare(song, change, earlier)[0]
            tg = lom.target(song, change["target"])
            earlier.append((tg.track, tg.setting))
            out.append("%s: %s -> %s" % (change["target"], before, change["value"]))
        except Exception as e:
            errors.append("change %d (%s): %s" % (k + 1, change.get("target") if isinstance(change, dict) else change, e))
    if errors:
        raise ValueError("; ".join(errors))
    if not out:
        raise ValueError("changes is empty")
    return out


def set_values(song, p, ctrl):
    """Apply every change or none. Each target and value is checked before the first is set; if Live
    still refuses one, the changes already made are put back from their recorded before-values."""
    prepared, errors, earlier = [], [], []
    for k, change in enumerate(p.get("changes") or []):
        try:
            prepared.append((change["target"], _prepare(song, change, earlier)))
            tg = lom.target(song, change["target"])
            earlier.append((tg.track, tg.setting))
        except Exception as e:
            errors.append("change %d (%s): %s" % (k + 1, change.get("target") if isinstance(change, dict) else change, e))
    if errors:
        raise ValueError("nothing was changed:\n" + "\n".join(errors))
    if not prepared:
        raise ValueError("changes is empty")
    out, undo = [], []
    for k, (text, (before, apply, back, after)) in enumerate(prepared):
        try:
            apply()
        except Exception as e:
            for u in reversed(undo):
                try:
                    u()
                except Exception:
                    pass
            raise RuntimeError("change %d (%s) failed in Live: %s. The %d change(s) before it were put back"
                               % (k + 1, text, e, len(undo)))
        undo.append(back)
        out.append({"target": text, "before": before, "after": after()})
    return {"changed": out}


# --- notes ---------------------------------------------------------------------------------
#
# A note's position is (bar, beat). On an arrangement clip bars count from the song's start;
# on a session clip (track + scene) from the clip's start. A looped arrangement clip plays
# from its start marker to its loop end once, then loop start to loop end over and over:
# reads unroll that, writes go into the first pass only (later passes are repeats of it).

_EXTRA = (("mute", False), ("probability", 1.0), ("velocity_deviation", 0.0), ("release_velocity", 64.0))
COLUMNS = ["bar", "beat", "pitch", "length", "velocity"]


def _midi_track(song, name):
    tg = lom.target(song, name)
    if tg.device is not None or tg.param is not None or tg.setting:
        raise ValueError("'%s': name just the track" % name)
    if getattr(tg.track, "has_audio_input", False) and not getattr(tg.track, "has_midi_input", True):
        raise ValueError("'%s' is an audio track; notes live on MIDI tracks" % tg.track.name)
    return tg.track


def _segments(clip, session=False):
    """Where a clip's notes sound: [(from, to, clip time at from)] in positions (song beats, or clip
    beats for a session clip). The first segment is the clip's own notes; later ones repeat its loop."""
    looping = bool(getattr(clip, "looping", False))
    if session:
        return [(0.0, clip.loop_end if looping else clip.end_marker, 0.0)]
    s, e, m = clip.start_time, clip.end_time, clip.start_marker
    if not looping:
        return [(s, e, m)]
    first, length = max(0.0, clip.loop_end - m), clip.loop_end - clip.loop_start
    out = [(s, min(e, s + first), m)] if first > 0 else []
    at = s + first
    while length > 0 and at < e - 1e-9:
        out.append((at, min(e, at + length), clip.loop_start))
        at += length
    return out


def _slot(song, t, scene):
    sc = lom.scene(song, scene)
    return list(t.clip_slots)[list(song.scenes).index(sc)], list(song.scenes).index(sc) + 1


def _note_row(song, at, n, concise, clip_name):
    bpb = lom.beats_per_bar(song)
    bar = int(at / bpb + 1e-6) + 1
    row = [bar, round(at - (bar - 1) * bpb + 1, 6), n.pitch, round(n.duration, 6), n.velocity]
    if concise:
        return row
    d = dict(zip(COLUMNS, row), clip=clip_name)
    d.update((k, getattr(n, k)) for k, dflt in _EXTRA if getattr(n, k, dflt) != dflt)
    return d


def read_notes(song, p, ctrl):
    """Notes in bars: bar, beat (1 the downbeat, 2.5 the eighth after beat 2), pitch, length (beats),
    velocity. Arrangement clips by song bar, looped ones unrolled; with scene, the session clip there."""
    concise = _concise(p)
    t = _midi_track(song, p["track"])
    start, end = lom.parse_bars(song, p["bars"]) if p.get("bars") else (0.0, 1e9)
    session = p.get("scene") is not None
    if session:
        slot, number = _slot(song, t, p["scene"])
        if not slot.has_clip:
            raise LookupError("'%s' has no clip in scene %d" % (t.name, number))
        sources = [slot.clip]
    else:
        sources = [c for c in _clips(t) if c.start_time < end and c.end_time > start and getattr(c, "is_midi_clip", True)]
    clips, notes = [], []
    for c in sources:
        segs = _segments(c, session)
        clips.append(dict({"name": c.name, "bars": lom.bars_text(song, segs[0][0], segs[-1][1]) if segs else ""},
                          **({"loop_bars": lom.bars_text(song, *segs[0][:2])} if len(segs) > 1 else {})))
        for a0, b0, ct in segs:
            a, b = max(start, a0), min(end, b0)
            if b <= a:
                continue
            for n in c.get_notes_extended(0, 128, ct + (a - a0), b - a):
                at = a0 + (n.start_time - ct)
                if a - 1e-6 <= at < b - 1e-6:
                    notes.append(_note_row(song, at, n, concise, c.name))
    notes.sort(key=lambda r: (r[0], r[1], r[2]) if concise else (r["bar"], r["beat"], r["pitch"]))
    out = {"track": t.name, "bars": lom.bars_text(song, start, end) if p.get("bars") else "all", "clips": clips}
    if session:
        out["scene"] = number
    if concise:
        out["columns"] = COLUMNS
    out["notes"] = notes
    return out


def _note_in(song, n):
    """A note as [bar, beat, pitch, length(, velocity)] or a dict -> (position, note spec), checked."""
    if isinstance(n, (list, tuple)):
        if len(n) < 4:
            raise ValueError("note %s: give [bar, beat, pitch, length, velocity]" % (list(n),))
        n = dict(zip(COLUMNS, n))
    missing = [k for k in COLUMNS[:4] if k not in n]
    if missing:
        raise ValueError("note %s is missing %s" % (n, ", ".join(missing)))
    bpb = lom.beats_per_bar(song)
    pitch, length, vel, beat = int(n["pitch"]), float(n["length"]), float(n.get("velocity", 100)), float(n["beat"])
    problems = [w for w, bad in (("pitch is 0-127", not 0 <= pitch <= 127), ("length must be above 0", length <= 0),
                                 ("velocity is 1-127", not 1 <= vel <= 127),
                                 ("beat is 1 to below %g" % (bpb + 1), not 1 <= beat < bpb + 1)) if bad]
    if problems:
        raise ValueError("note %s: %s" % ([n[k] for k in COLUMNS if k in n], "; ".join(problems)))
    spec = {"pitch": pitch, "duration": length, "velocity": vel}
    spec.update((k, n[k]) for k, _ in _EXTRA if k in n)
    return lom.beat_of(song, n["bar"]) + beat - 1.0, spec


def write_notes(song, p, ctrl):
    """Write notes into bars [start_bar, start_bar + bars) of a MIDI track (or, with scene, of the
    session clip there, bar 1 its start).

    mode "replace" clears those bars first, "add" keeps what is there. Clips that cover the bars
    are written into; with no clip there, one is created. A clip covering only part of the bars,
    or bars that are a looped clip's repeats, is an error that says so. Everything is checked and
    every clip's notes are built before the first note is removed or a clip created.
    """
    t = _midi_track(song, p["track"])
    mode = p.get("mode", "replace")
    if mode not in ("replace", "add"):
        raise ValueError("mode is 'replace' or 'add', not '%s'" % mode)
    first, count = float(p["start_bar"]), float(p["bars"])
    if count <= 0 or first < 1:
        raise ValueError("start_bar is 1 or later and bars at least 1")
    start, end = lom.beat_of(song, first), lom.beat_of(song, first + count)
    span = lom.bars_text(song, start, end)
    placed = []
    for n in p.get("notes") or []:
        at, spec = _note_in(song, n)
        if not (start - 1e-6 <= at < end - 1e-6):
            bar = int(at / lom.beats_per_bar(song) + 1e-6) + 1
            raise ValueError("a note at bar %d beat %g is outside bars %s" % (
                bar, round(at - lom.beat_of(song, bar) + 1, 6), span))
        placed.append((at, spec))
    session = p.get("scene") is not None
    create = None
    if session:
        slot, number = _slot(song, t, p["scene"])
        clips = [slot.clip] if slot.has_clip else []
        if not clips:
            create = lambda: (slot.create_clip(end), [slot.clip])[1]
    else:
        clips = sorted((c for c in _clips(t) if c.start_time < end - 1e-6 and c.end_time > start + 1e-6),
                       key=lambda c: c.start_time)
        if not clips:
            def create():
                t.create_midi_clip(start, end - start)
                return [c for c in _clips(t) if abs(c.start_time - start) < 1e-6]
        else:
            edge, gaps = start, []
            for c in clips:
                if c.start_time > edge + 1e-6:
                    gaps.append(lom.bars_text(song, edge, c.start_time))
                edge = max(edge, c.end_time)
            if edge < end - 1e-6:
                gaps.append(lom.bars_text(song, edge, end))
            if gaps:
                raise ValueError("bars %s on '%s' are only partly in clips (%s); no clip covers bars %s. Write within "
                                 "a clip, or delete those clips first (live_clips)" % (
                                     span, t.name,
                                     ", ".join("'%s' %s" % (c.name, lom.bars_text(song, c.start_time, c.end_time))
                                               for c in clips), ", ".join(gaps)))
    # plan: (clip or None for the one to create, clip-time from, length, specs)
    plan = []
    for c in clips or [None]:
        a0, b0, ct = _segments(c, session)[0] if c is not None else ((0.0, end, 0.0) if session else (start, end, 0.0))
        a, b = (max(start, c.start_time), min(end, c.end_time)) if c is not None and not session else (start, end)
        if b > b0 + 1e-6:
            own, extra = lom.bars_text(song, a0, b0), lom.bars_text(song, max(a, b0), b)
            if getattr(c, "looping", False):
                raise ValueError("'%s' holds its notes in bars %s and %s; notes in bars %s would never play as "
                                 "written. Write within bars %s, or turn the clip's loop off" % (
                                     c.name, own, "loops them" if session else "repeats them to its end", extra, own))
            raise ValueError("'%s' plays bars %s; bars %s are past its end" % (c.name, own, extra))
        mine = [dict(spec, start_time=ct + (at - a0)) for at, spec in placed if a - 1e-6 <= at < b - 1e-6]
        plan.append((c, ct + (a - a0), b - a, lom.note_specs(mine) if mine else ()))
    if create is not None:
        made = create()
        if not made:
            raise RuntimeError("Live did not create a clip at bar %g on '%s'" % (first, t.name))
        plan = [(made[0],) + plan[0][1:]]
    removed = added = 0
    for c, frm, length, specs in plan:
        if mode == "replace":
            removed += len(list(c.get_notes_extended(0, 128, frm, length)))
            c.remove_notes_extended(0, 128, frm, length)
        if specs:
            c.add_new_notes(specs)
            added += len(specs)
        if p.get("clip_name"):
            c.name = p["clip_name"]
    out = {"track": t.name, "bars": span, "mode": mode, "removed": removed, "added": added,
           "clips": [dict({"name": c.name}, **({"created": True} if create is not None else {}),
                          **({} if session else {"bars": lom.bars_text(song, c.start_time, c.end_time)}))
                     for c, _, _, _ in plan]}
    if session:
        out["scene"] = number
    return out


# --- clips, scenes, tracks, transport, locators --------------------------------------------

CLIP_ACTIONS = ("duplicate", "move", "delete", "mute", "unmute", "rename", "groove", "to_arrangement")


def clips(song, p, ctrl):
    """Act on arrangement clips that start in `bars`, or on the session clips in `scene`, on one
    track or every track: duplicate | move | delete | mute | unmute | rename | groove | to_arrangement.

    groove gives each clip the groove pool's `groove` ("none" takes it off); if Live refuses one clip,
    the clips before it get their old groove back. to_arrangement fills the arrangement `bars` with
    the scene's clips, each repeated back to back at its own length; a copy that would run past the
    bars is left out and reported.
    """
    action = p.get("action")
    if action not in CLIP_ACTIONS:
        raise ValueError("action is %s, not '%s'" % (", ".join(CLIP_ACTIONS), action))
    tracks = [lom.track(song, p["track"])] if p.get("track") else list(song.tracks)
    where = "'%s'" % p["track"] if p.get("track") else "any track"
    session = p.get("scene") is not None
    if action in ("duplicate", "move") and session:
        raise ValueError("%s works on arrangement clips (give bars); to put session clips in the arrangement use "
                         "to_arrangement" % action)
    if action == "to_arrangement" and not (session and p.get("bars")):
        raise ValueError("to_arrangement fills arrangement bars with a scene's clips: give scene and bars, "
                         "e.g. scene=\"DROP 1\", bars=\"89-112\"")
    if action == "rename" and not p.get("name"):
        raise ValueError("rename needs name")
    if action == "groove":
        if not p.get("groove"):
            raise ValueError("groove needs groove: a name from the set's groove pool, or \"none\" to take it off")
        groove = None if p["groove"].strip().lower() == "none" else lom.find(
            song.groove_pool.grooves, p["groove"], "groove", " in the groove pool")
    if session:
        sc = lom.scene(song, p["scene"])
        number = list(song.scenes).index(sc) + 1
        slots = [(t, list(t.clip_slots)[number - 1]) for t in tracks]
        chosen = [(t, s.clip, s) for t, s in slots if s.has_clip]
        if not chosen:
            raise LookupError("no session clip in scene %d on %s" % (number, where))
        before = [{"track": t.name, "name": c.name, "scene": number} for t, c, _ in chosen]
    else:
        if not p.get("bars"):
            raise ValueError("%s needs bars (arrangement clips) or scene (session clips)" % action)
        start, end = lom.parse_bars(song, p["bars"])
        chosen = [(t, c, None) for t in tracks for c in _clips(t) if start - 1e-6 <= c.start_time < end - 1e-6]
        if not chosen:
            raise LookupError("no clip starts in bars %s on %s" % (lom.bars_text(song, start, end), where))
        before = [{"track": t.name, "name": c.name, "bars": lom.bars_text(song, c.start_time, c.end_time)}
                  for t, c, _ in chosen]
    if action == "to_arrangement":
        start, end = lom.parse_bars(song, p["bars"])
        left = []
        for t, c, _ in chosen:
            at = start
            while at + c.length <= end + 1e-6:
                t.duplicate_clip_to_arrangement(c, at)
                at += c.length
            if at < end - 1e-6:
                left.append({"track": t.name, "name": c.name, "bars": lom.bars_text(song, at, end),
                             "why": "a %g-beat clip does not fit" % c.length})
        return dict({"action": action, "clips": before, "to": lom.bars_text(song, start, end)},
                    **({"left_empty": left} if left else {}))
    if action in ("duplicate", "move"):
        if p.get("to_bar") is None:
            raise ValueError("%s needs to_bar" % action)
        to, times = lom.beat_of(song, p["to_bar"]), int(p.get("times", 1))
        if times < 1:
            raise ValueError("times is 1 or more")
        span = end - start
        if action == "move" and (times != 1 or to < end and to + span > start):
            raise ValueError("move goes once, to bars that do not overlap the clips' own")
        for k in range(times):
            for t, c, _ in chosen:
                t.duplicate_clip_to_arrangement(c, to + k * span + (c.start_time - start))
        if action == "move":
            for t, c, _ in chosen:
                t.delete_clip(c)
        return {"action": action, "clips": before, "to": lom.bars_text(song, to, to + times * span), "times": times}
    if action == "groove":
        was = [c.groove for _, c, _ in chosen]
        for k, (t, c, _) in enumerate(chosen):
            try:
                c.groove = groove
            except Exception as e:
                for (_, d, _), g in zip(chosen[:k], was):
                    d.groove = g
                raise RuntimeError("'%s' on '%s' refused the groove: %s. The %d clip(s) before it have their old "
                                   "groove back" % (c.name, t.name, e, k))
        return {"action": action, "clips": [dict(row, before=_groove_name(g), after=_groove_name(c.groove))
                                            for row, g, (_, c, _) in zip(before, was, chosen)]}
    for t, c, slot in chosen:
        if action == "delete":
            slot.delete_clip() if slot is not None else t.delete_clip(c)
        elif action in ("mute", "unmute"):
            c.muted = action == "mute"
        else:
            c.name = p["name"]
    if action == "delete":
        return {"action": action, "clips": before}
    return {"action": action, "clips": [dict(row, name=c.name, **({"muted": bool(c.muted)} if action != "rename" else {}))
                                        for row, (t, c, _) in zip(before, chosen)]}


def _groove_name(groove):
    return "none" if groove is None else str(groove.name)


# --- clip envelopes ------------------------------------------------------------------------
#
# Live's API writes automation into a SESSION clip only (clip.create_automation_envelope answers None on an
# arrangement clip), and only for parameters: MIDI controllers, the pitch bend among them, are not parameters, so
# they are out of reach; a pitch move goes on the instrument's Transpose or Detune instead.

_STEP = 1.0 / 64     # beats between the steps that draw a ramp
_MOST = 4000         # steps one call may write


def _envelope_steps(points, shape, end):
    """[(beat, length, raw value)] drawing the points: flat steps, up to `end` (the clip's end, beats)."""
    out = []
    for k, (at, v) in enumerate(points):
        stop = points[k + 1][0] if k + 1 < len(points) else end
        if shape == "hold" or k + 1 == len(points):
            out.append((at, stop - at, v))
            continue
        w, n = points[k + 1][1], max(1, int(round((stop - at) / _STEP)))
        size = (stop - at) / n
        out += [(at + i * size, size, v + (w - v) * (i + 0.5) / n) for i in range(n)]
    return out


def clip_envelope(song, p, ctrl):
    """Draw automation into a Session clip: target is "Track / Device / Param" (shown values, e.g. "+1.79 st"), on the
    track's clip in scene. points [[beat, value], ...] with beats from the clip's start (0 is its first beat); shape
    "linear" ramps between them in 1/64-beat steps, "hold" keeps each value until the next one; the last value holds to
    the clip's end. clear=true empties the envelope first. Every point is read back; a difference is an error."""
    if p.get("scene") is None:
        raise ValueError("clip_envelope writes Session clips only: give scene (Live's API has no envelope on arrangement "
                         "clips, and live_clips(\"to_arrangement\") leaves the envelope behind: for an arranged track use "
                         "live_automate(saved=True))")
    tg = lom.target(song, p["target"])
    if tg.param is None:
        raise ValueError("'%s': name a device's parameter (\"Track / Device / Param\"); a MIDI controller such as the "
                         "pitch bend is no parameter, so Live's API can't draw it" % p["target"])
    if tg.setting == "volume" or tg.param == tg.track.mixer_device.volume:
        raise ValueError("'%s': fades and rides go on a Utility's gain, so the fader stays free" % p["target"])
    shape = p.get("shape", "linear")
    if shape not in ("linear", "hold"):
        raise ValueError("shape is linear or hold, not '%s'" % shape)
    pts = p.get("points") or []
    if not pts and not p.get("clear"):
        raise ValueError("points is empty")
    slot, number = _slot(song, tg.track, p["scene"])
    if not slot.has_clip:
        raise ValueError("'%s' has no clip in scene %d" % (tg.track.name, number))
    clip = slot.clip
    end = float(clip.loop_end if getattr(clip, "looping", False) else clip.end_marker)
    raw = []
    for b, v in pts:
        b = float(b)
        if not 0.0 <= b < end:
            raise ValueError("beat %g is outside the clip (0 to %g)" % (b, end))
        raw.append((b, params.resolve_value(tg.param, v)))
    if raw != sorted(raw, key=lambda x: x[0]) or len({b for b, _ in raw}) != len(raw):
        raise ValueError("points go in order, each beat once")
    steps = _envelope_steps(raw, shape, end)
    if len(steps) > _MOST:
        raise ValueError("%d steps are too many for one call (at most %d): shorten the ramps" % (len(steps), _MOST))
    if p.get("clear"):
        clip.clear_envelope(tg.param)
    env = None
    if raw:
        env = clip.automation_envelope(tg.param) or clip.create_automation_envelope(tg.param)
        if env is None:
            raise RuntimeError("Live gave no envelope for '%s' on this clip" % p["target"])
        for at, length, v in steps:
            env.insert_step(at, length, v)
    span = float(tg.param.max - tg.param.min)
    off = []
    for k, (b, v) in enumerate(raw):
        # a point is the start of its step: a ramp's first step sits half a step up the ramp, so look just past it
        got = float(env.value_at_time(b + (_STEP / 4.0 if shape == "linear" else 1e-3)))
        slack = 0.01 * span
        if shape == "linear" and k + 1 < len(raw):  # its first step sits half a step up the ramp
            slack += abs(raw[k + 1][1] - v) / max(1, int(round((raw[k + 1][0] - b) / _STEP)))
        # 24.11.2026: Live read 0 st back as a raw number off by more than the slack though both show "0 st"
        if abs(got - v) > slack and tg.param.str_for_value(got) != tg.param.str_for_value(v):
            off.append("beat %g: asked for %s (raw %.4f), the clip has %s (raw %.4f)"
                       % (b, tg.param.str_for_value(v), v, tg.param.str_for_value(got), got))
    if off:
        raise RuntimeError("written, but not as asked: %s" % "; ".join(off))
    return {"target": p["target"], "scene": number, "clip": clip.name, "steps": len(steps), "shape": shape,
            "points": [[b, tg.param.str_for_value(v)] for b, v in raw]}


# --- session clips -------------------------------------------------------------------------

def _slot_clip(song, t, c):
    """A session clip in detail: its name, length in bars and, for audio, the file and transpose."""
    out = {"track": t.name, "name": c.name, "length_bars": round(c.length / lom.beats_per_bar(song), 4)}
    if getattr(c, "is_audio_clip", False):
        out.update(file=str(c.file_path), pitch_coarse=c.pitch_coarse)
    return out


def _scenes(song, detailed=False):
    rows = []
    for k, s in enumerate(song.scenes):
        filled = [(t, list(t.clip_slots)[k]) for t in song.tracks if list(t.clip_slots)[k].has_clip]
        rows.append({"scene": k + 1, "name": s.name,
                     "clips": [_slot_clip(song, t, sl.clip) if detailed else t.name for t, sl in filled]})
    return rows


def scenes(song, p, ctrl):
    """list | create | duplicate | rename | fire | delete session scenes, by name or number (1 the top one).
    duplicate is Live's Duplicate Scene: a copy of `scene` with every clip, right below it, named `name`
    when given (Stank Face, 28.11.2026: six variants were rebuilt clip by clip for want of it)."""
    action = p.get("action", "list")
    if action == "list":
        return {"scenes": _scenes(song, detailed=not _concise(p))}
    if action == "create":
        at = list(song.scenes).index(lom.scene(song, p["scene"])) + 1 if p.get("scene") is not None else len(song.scenes)
        song.create_scene(at)
        if p.get("name"):
            list(song.scenes)[at].name = p["name"]
        return {"action": action, "scene": at + 1, "scenes": _scenes(song)}
    if p.get("scene") is None:
        raise ValueError("%s needs scene" % action)
    sc = lom.scene(song, p["scene"])
    number = list(song.scenes).index(sc) + 1
    if action == "rename":
        if not p.get("name"):
            raise ValueError("rename needs name")
        sc.name = p["name"]
    elif action == "fire":
        sc.fire()
        return {"action": action, "scene": number, "name": sc.name}
    elif action == "delete":
        song.delete_scene(number - 1)
    elif action == "duplicate":
        song.duplicate_scene(number - 1)
        if p.get("name"):
            list(song.scenes)[number].name = p["name"]
        return {"action": action, "scene": number + 1, "from": number, "scenes": _scenes(song)}
    else:
        raise ValueError("action is list, create, duplicate, rename, fire or delete, not '%s'" % action)
    return {"action": action, "scene": number, "scenes": _scenes(song)}


def tracks(song, p, ctrl):
    """create | duplicate | delete | rename tracks, by name.

    Live's API cannot group tracks, and a new track joins the group of the track it is inserted
    before: right after a group's last track it lands outside the group (as seen in Live, 19.11.2026).
    So create with in_group inserts it just before the group's last track, then checks Live put it
    there; if not, the new track is deleted again and the error says where it went."""
    action, name = p.get("action"), p.get("name")
    if action == "create":
        kind, group = p.get("kind", "midi"), None
        if kind == "return":
            if p.get("in_group"):
                raise ValueError("a return track cannot go in a group")
            song.create_return_track()
            new = list(song.return_tracks)[-1]
        else:
            ts = list(song.tracks)
            if p.get("in_group"):
                if p.get("track"):
                    raise ValueError("give track (create after it) or in_group (create in that group), not both")
                group = lom.find(ts, p["in_group"], "track")
                if not getattr(group, "is_foldable", False):
                    raise ValueError("'%s' is not a group track" % group.name)
                inside = [k for k, t in enumerate(ts) if getattr(t, "is_grouped", False) and t.group_track == group]
                at = inside[-1] if inside else ts.index(group) + 1
            else:
                at = ts.index(lom.track(song, p["track"])) + 1 if p.get("track") else len(ts)
            {"midi": song.create_midi_track, "audio": song.create_audio_track}[kind](at)
            new = list(song.tracks)[at]
            if group is not None and not (getattr(new, "is_grouped", False) and new.group_track == group):
                where = "in '%s'" % new.group_track.name if getattr(new, "is_grouped", False) else "outside any group"
                song.delete_track(at)
                raise RuntimeError("Live put the new track %s, not in '%s'; it was deleted again. Duplicating a "
                                   "track in the group (live_tracks duplicate) puts the copy there" % (where, group.name))
        if name:
            new.name = name
        return dict({"action": action, "track": new.name, "kind": kind}, **_group(new))
    t = lom.track(song, p["track"])
    if action == "duplicate":
        ts = list(song.tracks)
        song.duplicate_track(ts.index(t))
        new = list(song.tracks)[ts.index(t) + 1]
        if name:
            new.name = name
        return dict({"action": action, "from": t.name, "track": new.name}, **_group(new))
    if action == "rename":
        if not name:
            raise ValueError("rename needs name")
        old, t.name = t.name, name
        return {"action": action, "from": old, "track": t.name}
    if action == "delete":
        gone = t.name
        if t in list(song.return_tracks):
            song.delete_return_track(list(song.return_tracks).index(t))
        else:
            song.delete_track(list(song.tracks).index(t))
        return {"action": action, "track": gone}
    raise ValueError("action is create, duplicate, delete or rename, not '%s'" % action)


def transport(song, p, ctrl):
    """Check every argument, then change what is given (tempo, loop_bars, loop, metronome,
    position_bar, record, play) and report the state."""
    todo = []
    if p.get("tempo") is not None:
        tempo = float(p["tempo"])
        if not 20 <= tempo <= 999:
            raise ValueError("tempo is 20-999 BPM, not %g" % tempo)
        todo.append(lambda: setattr(song, "tempo", tempo))
    if p.get("loop_bars"):
        a, b = lom.parse_bars(song, p["loop_bars"])
        todo.append(lambda: (setattr(song, "loop_start", a), setattr(song, "loop_length", b - a)))
    for key in ("loop", "metronome"):
        if p.get(key) is not None:
            v = lom.to_bool(p[key], key)
            todo.append(lambda k=key, v=v: setattr(song, k, v))
    if p.get("position_bar") is not None:
        if float(p["position_bar"]) < 1:
            raise ValueError("position_bar is 1 or later")
        beat = lom.beat_of(song, p["position_bar"])
        todo.append(lambda: setattr(song, "current_song_time", beat))
    if p.get("record") is not None:
        rec = lom.to_bool(p["record"], "record")
        todo.append(lambda: setattr(song, "record_mode", rec))
    if p.get("play") is not None:
        play = lom.to_bool(p["play"], "play")
        todo.append(lambda: (song.start_playing if play else song.stop_playing)())
    for step in todo:
        step()
    # Live moves the playhead on its next tick, so a position just set is reported as set
    position = float(p["position_bar"]) if p.get("position_bar") is not None else lom.bar_of(song, song.current_song_time)
    return {"playing": bool(song.is_playing), "recording": bool(song.record_mode),
            "position_bar": position,
            "tempo": song.tempo, "signature": "%d/%d" % (song.signature_numerator, song.signature_denominator),
            "loop": bool(song.loop), "loop_bars": lom.bars_text(song, song.loop_start, song.loop_start + song.loop_length),
            "metronome": bool(song.metronome)}


def _locators(song):
    return [{"name": c.name, "bar": lom.bar_of(song, c.time)} for c in sorted(song.cue_points, key=lambda c: c.time)]


# Live adds or removes a locator at the playhead, and a playhead move lands on the next tick. So the
# adds and removes of a batch (or of calls close together) run one at a time, in order: move, then on
# the next tick toggle and name, then the next one. Run together, they all toggled at the last playhead.
_LOCATOR_QUEUE = []


def _next_locator(song, ctrl):
    """Live adds or removes a locator at the playhead, but measured on 20.11.2026 it doesn't always put a new
    one where the playhead is: asked for bar 12 it made bar 13, asked for beat 92 it made 92.6, and a toggle
    near an existing locator removes that one instead. So each add or remove is checked against the cue list
    before and after: a new cue is named wherever Live put it, a locator removed by mistake is put back, and
    the result (target and where it landed) is kept in _LOCATOR_DONE for the tool to report."""
    beat, action, name = _LOCATOR_QUEUE[0]
    log = getattr(ctrl, "log_message", lambda m: None)
    before = {}

    def times():
        return {round(c.time, 4): c for c in song.cue_points}

    def done(result):
        _LOCATOR_DONE.append(result)
        del _LOCATOR_DONE[:-20]
        _LOCATOR_QUEUE.pop(0)
        if _LOCATOR_QUEUE:
            _next_locator(song, ctrl)

    def check():
        try:
            now = times()
            added = sorted(set(now) - set(before))
            removed = sorted(set(before) - set(now))
            if action == "set":
                if added:
                    landed = added[0]
                    now[landed].name = name
                    done({"action": "set", "name": name, "asked_beat": beat, "landed_beat": landed})
                    return
                if removed:  # the toggle hit a locator nearby: put it back, then report the miss
                    back = removed[0]
                    lost_name = before[back]
                    song.current_song_time = back

                    def restore():
                        song.set_or_delete_cue()
                        ctrl.schedule_message(2, lambda: _rename_at(back, lost_name))
                    ctrl.schedule_message(2, restore)
                done({"action": "set", "name": name, "asked_beat": beat, "landed_beat": None,
                      "error": "Live removed a nearby locator instead of adding one (restored)" if removed else "Live added nothing"})
            else:
                done({"action": "delete", "asked_beat": beat, "removed_beat": removed[0] if removed else None,
                      "error": None if removed else "Live removed nothing"})
        except Exception as e:
            log("locator check error: %s" % e)
            done({"action": action, "asked_beat": beat, "error": str(e)})

    def _rename_at(t, n):
        for c in song.cue_points:
            if abs(c.time - t) < 1e-3:
                c.name = n

    def toggle():
        try:
            before.update({t: c.name for t, c in times().items()})
            log("locator toggle at %s (asked %s)" % (song.current_song_time, beat))
            song.set_or_delete_cue()
            ctrl.schedule_message(2, check)
        except Exception as e:
            log("locator toggle error: %s" % e)
            done({"action": action, "asked_beat": beat, "error": str(e)})

    song.current_song_time = beat
    ctrl.schedule_message(2, toggle)


_LOCATOR_DONE = []


def locators(song, p, ctrl):
    """list | set | delete. set names the locator at `bar`, or renames `locator`; a new one is
    added on the next tick (Live adds locators at the playhead), so the reply says pending."""
    action = p.get("action", "list")
    if action == "list":
        out = {"locators": _locators(song)}
        if _LOCATOR_DONE:
            out["recent"] = [dict(r, asked_bar=lom.bar_of(song, r["asked_beat"]),
                                  landed_bar=lom.bar_of(song, r["landed_beat"]) if r.get("landed_beat") is not None else None)
                             for r in _LOCATOR_DONE[-10:]]
        return out
    if action not in ("set", "delete"):
        raise ValueError("action is list, set or delete, not '%s'" % action)
    if action == "set" and not p.get("name"):
        raise ValueError("set needs name")
    cues = list(song.cue_points)
    if p.get("locator"):
        cue = lom.find(cues, p["locator"], "locator")
    elif p.get("bar") is not None:
        beat = lom.beat_of(song, p["bar"])
        cue = next((c for c in cues if abs(c.time - beat) < 1e-6), None)
    else:
        raise ValueError("%s needs bar or locator" % action)
    if action == "set" and cue is not None:
        cue.name = p["name"]
        return {"locators": _locators(song)}
    if action == "delete" and cue is None:
        raise LookupError("no locator at bar %g; locators: %s" % (p["bar"], _locators(song)))
    if song.is_playing:
        raise RuntimeError("Live adds and removes locators at the playhead: stop playback first")
    beat = cue.time if cue is not None else lom.beat_of(song, p["bar"])
    _LOCATOR_QUEUE.append((beat, action, p.get("name")))
    if len(_LOCATOR_QUEUE) == 1:
        _next_locator(song, ctrl)
    return {"pending": action, "bar": lom.bar_of(song, beat)}


# --- loading -------------------------------------------------------------------------------

LOAD_ROOTS = ("audio_effects", "instruments", "midi_effects", "plugins", "drums", "user_folders", "packs")
LOAD_DEPTH, LOAD_ITEMS = 4, 5000  # devices and plugins sit 2-3 deep; this keeps the scan to a second or two
FIND_ROOTS = ("plugins", "audio_effects", "instruments", "midi_effects", "user_folders", "packs")
FIND_DEPTH, FIND_SECONDS = 6, 4.0  # a pack's presets sit 4 deep (pack, Sounds, Suitcase Piano, preset)


def _walk(browser, roots, depth):
    """(path, item) for the browser items under roots, breadth-first, `depth` levels down; the path is
    what lom.resolve and live_load take. An item that cannot be loaded is opened even when it says it is
    no folder: an installed pack does (is_folder False), while its Sounds, Presets, … are folders."""
    queue = collections.deque()
    for r in roots:
        top = getattr(browser, r, None)
        if top is not None:
            base = "app.browser.%s" % r if r == "user_folders" else "app.browser.%s.children" % r
            queue.extend(("%s.%d" % (base, i), it, 1) for i, it in enumerate(top if r == "user_folders" else top.children))
    while queue:
        path, it, d = queue.popleft()
        yield path, it
        if d < depth and (it.is_folder or not it.is_loadable):
            queue.extend(("%s.children.%d" % (path, i), ch, d + 1) for i, ch in enumerate(it.children))


def browser_find(song, p, ctrl):
    """Browser items by exact name or by a case-insensitive part of one, breadth-first under roots,
    FIND_DEPTH levels down, packs included. Stops at `limit` matches or after FIND_SECONDS, and says
    how many items it looked at and how long it took."""
    browser = ctrl.application().browser
    roots = p.get("roots") or FIND_ROOTS
    unknown = [r for r in p.get("roots") or () if getattr(browser, r, None) is None]
    if unknown:
        raise ValueError("no browser root %s; roots: %s" % (", ".join("'%s'" % r for r in unknown), ", ".join(FIND_ROOTS)))
    want, part = p.get("name"), (p.get("contains") or "").lower()
    if not (want or part):
        raise ValueError("browser_find needs name (exact) or contains (part of a name)")
    limit, found, seen, began = int(p.get("limit", 10)), [], 0, time.time()
    for path, it in _walk(browser, roots, int(p.get("depth", FIND_DEPTH))):
        seen += 1
        n = str(it.name)
        if (want and n == want) or (part and part in n.lower()):
            found.append({"path": path, "name": n, "loadable": bool(it.is_loadable)})
            if len(found) >= limit:
                break
        if time.time() - began > FIND_SECONDS:
            return {"matches": found, "searched": seen, "seconds": round(time.time() - began, 2),
                    "stopped": "after %g s; name fewer roots to search the rest" % FIND_SECONDS}
    return {"matches": found, "searched": seen, "seconds": round(time.time() - began, 2)}


def _browser_item(ctrl, item):
    """A browser item by exact name, searched breadth-first inside Live (bounded), or by the path
    live_browser_find gave."""
    if item.startswith("app.browser"):
        return lom.resolve(None, ctrl, item)
    want, seen, near = lom._norm(item).lower(), 0, []
    for _, it in _walk(ctrl.application().browser, LOAD_ROOTS, LOAD_DEPTH):
        if seen >= LOAD_ITEMS:
            break
        seen += 1
        n = str(it.name)
        if lom._norm(n).lower() == want and it.is_loadable:
            return it
        if want in n.lower() and it.is_loadable and len(near) < 8:
            near.append(n)
    raise LookupError("no loadable browser item '%s' in the first %d items, %d folders deep%s; live_browser_find "
                      "searches deeper by part of a name, and its path loads anything" % (
                          item, seen, LOAD_DEPTH, "; close: %s" % ", ".join("'%s'" % x for x in near) if near else ""))


def _load_audio(song, t, p):
    """An audio file into a session slot (scene) or onto the arrangement (bar), as a new clip, with
    the clip properties in p["clip"] set on it. A property Live refuses removes the clip again."""
    path, settings = p["item"], p.get("clip") or {}
    if p.get("scene") is not None and p.get("bar") is not None:
        raise ValueError("give scene (a session slot) or bar (the arrangement), not both")
    if not os.path.isabs(path) or not os.path.isfile(path):
        raise ValueError("with scene or bar, item is the absolute path of an audio file; '%s' is not one" % path)
    if not getattr(t, "has_audio_input", False):
        raise ValueError("'%s' is a MIDI track; an audio file needs an audio track" % t.name)
    if p.get("scene") is not None:
        slot, number = _slot(song, t, p["scene"])
        if slot.has_clip:
            raise ValueError("'%s' already has '%s' in scene %d; delete it first (live_clips)"
                             % (t.name, slot.clip.name, number))
        slot.create_audio_clip(path)
        clip, where, remove = slot.clip, {"scene": number}, slot.delete_clip
    else:
        beat = lom.beat_of(song, p["bar"])
        taken = [c for c in _clips(t) if c.start_time - 1e-6 <= beat < c.end_time - 1e-6]
        if taken:
            raise ValueError("bar %g on '%s' is in '%s' (bars %s); delete it first (live_clips)" % (
                float(p["bar"]), t.name, taken[0].name, lom.bars_text(song, taken[0].start_time, taken[0].end_time)))
        t.create_audio_clip(path, beat)
        clip = next(c for c in _clips(t) if abs(c.start_time - beat) < 1e-6)
        remove = lambda: t.delete_clip(clip)
    try:
        for k in sorted(settings):
            if not hasattr(clip, k):
                raise AttributeError("a clip has no '%s'" % k)
            setattr(clip, k, settings[k])
    except Exception as e:
        remove()
        raise ValueError("clip setting %s: %s; the new clip was removed again" % (k, e))
    if p.get("bar") is not None:
        where = {"bars": lom.bars_text(song, clip.start_time, clip.end_time)}
    info = dict((k, getattr(clip, k)) for k in ["name", "warping", "pitch_coarse"] + sorted(settings) if hasattr(clip, k))
    return dict({"track": t.name, "loaded": os.path.basename(path), "clip": info}, **where)


# --- warping -------------------------------------------------------------------------------
#
# Live 12's warp markers, as measured: clip.warp_markers lists the real markers (sample_time in
# seconds, beat_time in beats), then a shadow marker 1/32 beat after the last real one. The shadow
# cannot be removed or moved; Live puts it back after whichever real marker is last. A clip keeps at
# least one real marker: removing the only one does nothing. Markers are addressed by beat_time.
# move_warp_marker shifts a marker's beat and keeps its sample (dragging it), below beat 0 too.

WARP_TOLERANCE = 1e-3  # seconds and beats: Live keeps marker times at about float precision


def _warp_marker(sample_time, beat_time):
    import Live
    return Live.Clip.WarpMarker(sample_time=float(sample_time), beat_time=float(beat_time))


def _real_markers(clip):
    """The real warp markers as [(seconds, beat)], the shadow marker left off."""
    return [(m.sample_time, m.beat_time) for m in list(clip.warp_markers)[:-1]]


def _curve(points):
    """seconds -> beat along the warp through points [(seconds, beat)], its ends extended straight."""
    pts = sorted(points)
    at = [s for s, _ in pts]

    def beat_at(s):
        k = max(1, min(len(pts) - 1, bisect.bisect_right(at, s)))
        (s1, b1), (s2, b2) = pts[k - 1], pts[k]
        return b1 + (s - s1) * (b2 - b1) / (s2 - s1)
    return beat_at


def _place(clip, markers, beat_at):
    """Make the clip's real warp markers exactly `markers` [(seconds, beat)], all on the warp beat_at.

    Only steps Live allows: every old marker but the first is removed; that one is moved onto the new
    warp (a move keeps its sample); the new markers go in from the last back, so each lands between
    markers already on the new warp and the shadow is out of the way; the old one is removed last,
    unless it sits where a new one goes."""
    real = _real_markers(clip)
    for _, b in reversed(real[1:]):
        clip.remove_warp_marker(b)
    s0, b0 = real[0]
    if abs(beat_at(s0) - b0) > 1e-9:
        clip.move_warp_marker(b0, beat_at(s0) - b0)
    kept = False
    for s, b in sorted(markers, reverse=True):
        if abs(s - s0) < 1e-6:
            kept = True
        else:
            clip.add_warp_marker(_warp_marker(s, b))
    if not kept:
        clip.remove_warp_marker(min(_real_markers(clip), key=lambda m: abs(m[0] - s0))[1])


def _same_markers(got, want):
    return len(got) == len(want) and all(abs(a - c) < WARP_TOLERANCE and abs(b - d) < WARP_TOLERANCE
                                         for (a, b), (c, d) in zip(sorted(got), sorted(want)))


def _marker_rows(markers):
    return [[round(s, 4), round(b, 4)] for s, b in markers]


def warp(song, p, ctrl):
    """Warp an audio clip straight: one tempo from its first downbeat, what Clear All Warp Markers,
    Set 1.1.1 Here, Warp From Here (Straight) and Seg. BPM do by hand. The arrangement clip starting at
    `bar`, or the session clip in `scene`. first_beat_s (seconds into the file as Live reads it) lands on
    the clip's start, every later beat 60/bpm seconds apart: two real markers, on the first beat and on
    the last whole beat in the file. Checked against what Live then shows; if Live refuses a step or puts
    a marker elsewhere, the old markers are put back."""
    t = lom.track(song, p["track"])
    if p.get("scene") is not None and p.get("bar") is not None:
        raise ValueError("give bar (the arrangement clip starting there) or scene (a session clip), not both")
    if p.get("scene") is not None:
        slot, number = _slot(song, t, p["scene"])
        if not slot.has_clip:
            raise ValueError("'%s' has no clip in scene %d" % (t.name, number))
        clip, where = slot.clip, {"scene": number}
    elif p.get("bar") is not None:
        beat = lom.beat_of(song, p["bar"])
        found = [c for c in _clips(t) if abs(c.start_time - beat) < 1e-6]
        if not found:
            raise ValueError("no clip on '%s' starts at bar %g; its clips: %s" % (t.name, float(p["bar"]), ", ".join(
                "'%s' %s" % (c.name, lom.bars_text(song, c.start_time, c.end_time)) for c in _clips(t)) or "none"))
        clip, where = found[0], {"bar": float(p["bar"])}
    else:
        raise ValueError("give bar (the arrangement clip starting there) or scene (a session clip)")
    if not getattr(clip, "is_audio_clip", False):
        raise ValueError("'%s' on '%s' is a MIDI clip; only audio clips warp" % (clip.name, t.name))
    if p.get("bpm") is None:
        raise ValueError("bpm is needed: the record's tempo, e.g. 126")
    bpm, first = float(p["bpm"]), float(p.get("first_beat_s") or 0.0)
    if not 20 <= bpm <= 999:
        raise ValueError("bpm %g is outside 20-999" % bpm)
    seconds = clip.sample_length / float(clip.sample_rate)
    if not 0 <= first < seconds:
        raise ValueError("first_beat_s %g is outside the file (0-%.3f s)" % (first, seconds))
    beats = int((seconds - first) * bpm / 60.0)
    if beats < 1:
        raise ValueError("the file holds less than one beat at %g BPM after %g s" % (bpm, first))
    new = [(first, 0.0), (first + beats * 60.0 / bpm, float(beats))]

    was_warping = bool(clip.warping)
    clip.warping = True  # an unwarped clip is auto-warped by Live here: one real marker and the shadow
    old = [(m.sample_time, m.beat_time) for m in clip.warp_markers]
    if len(old) < 2:
        raise RuntimeError("Live shows %d warp marker(s) on '%s'; a warped clip has a real one and a shadow"
                           % (len(old), clip.name))
    try:
        _place(clip, new, _curve(new))
        got = _real_markers(clip)
        if not _same_markers(got, new):
            raise RuntimeError("Live put the markers at %s, not %s" % (_marker_rows(got), _marker_rows(new)))
    except Exception as e:
        try:
            if not was_warping:
                clip.warping = False
                back = "The clip is unwarped again"
            else:
                _place(clip, old[:-1], _curve(old))
                got = _real_markers(clip)
                back = "The old markers are back" if _same_markers(got, old[:-1]) else (
                    "Putting the old markers back left them at %s, not %s; Cmd+Z in Live undoes the steps"
                    % (_marker_rows(got), _marker_rows(old[:-1])))
        except Exception as e2:
            back = "Putting the old markers back failed too (%s); Cmd+Z in Live undoes the steps" % str(e2).rstrip(".")
        raise RuntimeError("Live refused the warp: %s. %s" % (str(e).rstrip("."), back))
    try:
        clip.start_marker = clip.loop_start = 0.0
        clip.end_marker = clip.loop_end = float(beats)
    except Exception as e:
        raise RuntimeError("'%s' is warped, but Live refused to set its start to the first beat and its end to "
                           "beat %d: %s" % (clip.name, beats, e))
    return dict({"track": t.name, "clip": clip.name, "bpm": bpm, "first_beat_s": first, "beats": beats,
                 "markers_before": _marker_rows(old[:-1]) if was_warping else "unwarped",
                 "markers": _marker_rows(_real_markers(clip))}, **where)


def load(song, p, ctrl):
    """Load a device, plugin, preset or sample onto a track, at the end of its chain: Live inserts
    after the selected device, so the last device is selected first. With scene or bar, item is an
    audio file and becomes a new clip there (see _load_audio)."""
    t = lom.track(song, p["track"])
    if p.get("scene") is not None or p.get("bar") is not None:
        return _load_audio(song, t, p)
    it = _browser_item(ctrl, p["item"])
    select_track(song, t)
    devices = list(t.devices)
    if devices:
        song.view.select_device(devices[-1])
    ctrl.application().browser.load_item(it)
    return {"track": t.name, "loaded": str(it.name), "devices": [d.name for d in t.devices]}


# --- meters: levels while the set plays, sampled inside Live -------------------------------------
#
# A socket round trip per reading can't keep up with 40 tracks, so the samples are taken here, on Live's
# own clock: on every tick (schedule_message, about 10 a second) and whenever the master's meter updates
# (its listener), at most _METER_HZ times a second of song time. The client starts the job, asks for the
# status, and gets every sample once the span has played. MCP_Server/meters.py turns them into levels.

_METERS = {"state": "idle"}
_METER_HZ = 30.0
_MARGIN_S = 10.0  # the job ends itself this long after the span should have played
_LEAD_BEATS = 1.0  # sampled before the bars too, so a kick on the first beat is seen rising
_clock = time.time


def _meter_rows(song):
    """Every track, group, return and the master that has an output meter: (object, row)."""
    out = []
    every = ([(t, "group" if _kind(t) == "group" else "track") for t in song.tracks]
             + [(t, "return") for t in song.return_tracks] + [(song.master_track, "master")])
    for t, kind in every:
        try:
            float(t.output_meter_left), float(t.output_meter_right)
        except Exception:  # a MIDI track with no instrument has no audio out, and no meter
            continue
        row = {"name": "Master" if kind == "master" else t.name, "kind": kind}
        if getattr(t, "is_grouped", False):
            row["group"] = t.group_track.name
        pump = [d.name for d in t.devices if d.name.lower().startswith("kickstart") or _sidechained(d)]
        if pump:
            row["pump"] = pump
        out.append((t, row))
    return out


def _sidechained(device):
    """A compressor (Compressor, Glue Compressor) with its sidechain switched on."""
    for prm in device.parameters:
        if prm.name == "S/C On":
            return prm.value >= 0.5
    return False


def _meter_scale(song):
    """Live's meter is drawn on the fader's scale: the shown dB of raw 0, 0.01, ..., 1.0 on the master's
    fader (None for -inf). The client reads a meter value through this table."""
    vol = song.master_track.mixer_device.volume
    out = []
    for k in range(101):
        n = params.display_number(str(vol.str_for_value(vol.min + (vol.max - vol.min) * k / 100.0)))
        out.append(None if n is None or n <= -1e9 else n)
    return out


def _same_set(song, ctrl):
    """The job in _METERS ran on the set open now. Live makes a new control surface (ctrl) when a set is opened,
    while this module, and _METERS with it, lives on: after a reopen, status served the old set's samples and a
    job cut short by the reopen stayed "running", refusing every new start (roadmap W1.13, 29.11.2026)."""
    if _METERS.get("ctrl") is not ctrl:
        return False
    try:
        return bool(_METERS.get("song") == song)
    except Exception:  # the old set's Song is gone
        return False


def _meter_check(song, rows, job, a, b):
    """The self-check after a job: a track inside a group that read loud, reading silent itself, is looked up in the
    set (Sound.listen over the bars). Where the set says it plays there and reaches the master, its row says
    "unreliable": the meter, not the track, is silent (24.11 and 28-29.11.2026, tracks in groups read silent that
    were heard; why Live's meter stays at 0 there is UNCONFIRMED: a folded group is the suspect). Where the set says
    why it is not heard, its row says why. Sound is read only when there is such a track."""
    names = [row["name"] for _, row in rows]
    loud = set(n for k, n in enumerate(names) if any(job["l"][k]) or any(job["r"][k]))
    by = dict((row["name"], row) for _, row in rows)

    def under_loud_group(row):
        g, seen = row.get("group"), set()
        while g is not None and g not in seen:
            if g in loud:
                return True
            seen.add(g)
            g = by.get(g, {}).get("group")
        return False

    todo = [row for _, row in rows if row["kind"] == "track" and row["name"] not in loud and under_loud_group(row)]
    if not todo:
        return
    h = Sound(song).listen(a, b)
    heard, why = set(r["track"] for r in h["heard"]), dict((r["track"], r["why"]) for r in h["silent"])
    for row in todo:
        if row["name"] in heard:
            row["unreliable"] = ("its meter read silent while its group read loud, and the set says it plays in "
                                 "these bars and reaches the master: record it (dj produce record) for its level")
        elif row["name"] in why:
            row["why"] = why[row["name"]]


def meters(song, p, ctrl):
    """action start | status | stop.

    start {bars: "49-64", follow: false, tracks: [names]}: plays the bars once (one bar of pre-roll) and samples
    every meter while the playhead is inside them (and the beat before); returns at once. Refused while anything is
    soloed, while the transport plays inside or past the bars (playing before them, it follows: samples as Live plays
    through the bars and touches nothing, as follow does), while Live's loop would turn back before the bars, and
    while a meters or automate job runs. tracks are only checked to exist, before anything plays. Afterwards the
    transport is stopped and the playhead and loop switch are put back (with follow, nothing was touched), and a
    track in a loud group that read silent is checked against the set (_meter_check).
    status: the state, and when the job has ended (done, stopped, error) every sample; a job that ran on a set
    closed since is not served (_same_set).
    stop: ends a running job now, puts everything back, and returns what it has.
    """
    action = p.get("action", "status")
    if action not in ("start", "status", "stop"):
        raise ValueError("action is start, status or stop, not '%s'" % action)
    if _METERS.get("state", "idle") != "idle" and not _same_set(song, ctrl):
        stale = ("the last meters job (bars %s) ran on a set closed since (reopened, or another set opened): its "
                 "samples are not served" % _METERS.get("bars"))
        _METERS.clear()
        _METERS["state"] = "idle"  # a tick of the old job still scheduled sees this and stops
        if action != "start":
            return {"state": "idle", "stale": stale}
    if action == "status":
        return _meters_view()
    if action == "stop":
        if _METERS.get("state") == "running":
            _METERS["finish"]("stopped on request")
        return _meters_view()
    if _METERS.get("state") == "running":
        raise RuntimeError("meters is already running (bars %s); live_meters(action='stop') ends it" % _METERS["bars"])
    from . import dispatch
    if dispatch._AUTOMATE.get("state") == "running":
        raise RuntimeError("automate is recording; meters waits until it is done")
    a, b = lom.parse_bars(song, p["bars"])
    for name in p.get("tracks") or []:
        lom.track(song, name)
    soloed = [t.name for t in list(song.tracks) + list(song.return_tracks) if _on(t, "solo")]
    if soloed:
        raise RuntimeError("SOLO IS ON: %s soloed, so the other meters read silence. Unsolo first."
                           % ", ".join("'%s'" % n for n in soloed))
    follow = bool(p.get("follow"))
    now = song.current_song_time
    note = None
    if song.is_playing and not follow:
        if now >= a:
            raise RuntimeError("The transport is playing (bar %g), inside or past bars %s. meters plays the bars itself "
                               "and would take the playhead away; stop playback first, or start it before the bars "
                               "to meter as Live plays through them." % (lom.bar_of(song, now), lom.bars_text(song, a, b)))
        # 24-29.11.2026: "stop playback first" sent the assistant to slow real-time takes; before the bars, follow
        follow, note = True, ("the transport was playing before the bars, so this meters as Live plays through them "
                              "(follow): nothing was moved")
    if follow and now >= b:
        raise RuntimeError("The playhead is at bar %g, past bars %s; follow meters as Live plays through them."
                           % (lom.bar_of(song, now), lom.bars_text(song, a, b)))
    loop_end = song.loop_start + song.loop_length
    if follow and song.loop and song.loop_start <= now < loop_end <= a + 1e-6:
        raise RuntimeError("Live's loop (bars %s) turns back before bars %s, so the playhead never gets there; switch "
                           "the loop off or move it" % (lom.bars_text(song, song.loop_start, loop_end),
                                                        lom.bars_text(song, a, b)))
    rows = _meter_rows(song)
    beats_s = 60.0 / song.tempo
    start = max(0.0, a - lom.beats_per_bar(song))
    span_s = ((b - min(now, a)) if follow else (b - start)) * beats_s
    saved = {"playing": song.is_playing, "time": now, "loop": song.loop}
    job = {"beats": [], "l": [[] for _ in rows], "r": [[] for _ in rows], "phase": "seek", "settle": 0}
    master = song.master_track

    def sample():
        t = song.current_song_time
        if not a - _LEAD_BEATS <= t < b or (job["beats"] and t - job["beats"][-1] < 1.0 / _METER_HZ / beats_s):
            return
        job["beats"].append(round(t, 4))
        for k, (trk, _) in enumerate(rows):
            job["l"][k].append(round(trk.output_meter_left, 3))
            job["r"][k].append(round(trk.output_meter_right, 3))

    def mine():  # this job, still running: a tick of a job from a set closed since must not touch the next one
        return _METERS.get("job") is job and _METERS.get("state") == "running"

    def on_meter():
        if mine() and job["phase"] == "sample":
            sample()

    def finish(why=None, error=None):
        if not mine():
            return
        _METERS["state"] = "error" if error else ("stopped" if why else "done")
        problems = []
        steps = [lambda: master.remove_output_meter_left_listener(on_meter)] if job.get("listening") else []
        if not follow:
            steps += [song.stop_playing, lambda: setattr(song, "current_song_time", saved["time"]),
                      lambda: setattr(song, "loop", saved["loop"])]
        for step in steps:  # each one on its own: one failing must not keep the others from running
            try:
                step()
            except Exception as e:
                problems.append(str(e))
        _METERS.update({"why": why, "error": error, "cleanup_errors": problems})
        if not error:
            try:
                _meter_check(song, rows, job, a, b)
            except Exception as e:  # the samples stand without it
                _METERS["check_error"] = "the silent-track check failed: %s" % e

    def tick():
        if not mine():
            return
        try:
            t = song.current_song_time
            if _clock() > job["deadline"]:
                return finish(error="no end of bars %s within %.0f s; transport put back"
                              % (_METERS["bars"], span_s + _MARGIN_S))
            if job["phase"] == "seek":
                if not follow:
                    song.start_playing()
                    song.current_song_time = start
                job["phase"] = "settle"
            elif job["phase"] == "settle":  # Live moves the playhead on its next tick
                job["phase"] = "sample"
            else:
                if not song.is_playing:
                    return finish("the transport stopped at bar %g" % lom.bar_of(song, t))
                sample()
                if t >= b or (job["beats"] and t < job["beats"][-1] - 1.0):  # past the end, or looped back
                    return finish()
            ctrl.schedule_message(1, tick)
        except Exception as e:
            finish(error=str(e))

    _METERS.clear()
    _METERS.update({"state": "running", "bars": lom.bars_text(song, a, b), "from_beat": a, "to_beat": b,
                    "song": song, "ctrl": ctrl, "note": note,
                    "tempo": song.tempo, "beats_per_bar": lom.beats_per_bar(song), "follow": follow, "rows": [r for _, r in rows], "job": job,
                    "finish": finish, "scale": _meter_scale(song), "timeout_s": round(span_s + _MARGIN_S, 1),
                    "warning": ("Back to Arrangement is lit: some tracks play Session clips, not the arrangement"
                                if getattr(song, "back_to_arranger", False) else None)})
    job["deadline"] = _clock() + span_s + _MARGIN_S
    if hasattr(master, "add_output_meter_left_listener"):
        master.add_output_meter_left_listener(on_meter)
        job["listening"] = True
    ctrl.schedule_message(1, tick)
    return _meters_view()


def _meters_view():
    """The job as JSON: progress while it runs; every sample once it has ended."""
    m = _METERS
    if m.get("state", "idle") == "idle":
        return {"state": "idle"}
    job = m["job"]
    out = {"state": m["state"], "bars": m["bars"], "tempo": m["tempo"], "beats_per_bar": m["beats_per_bar"],
           "follow": m["follow"],
           "samples": len(job["beats"]), "timeout_s": m["timeout_s"]}
    for key in ("note", "warning", "why", "error", "cleanup_errors", "check_error"):
        if m.get(key):
            out[key] = m[key]
    if m["state"] != "running":
        out.update({"from_beat": m["from_beat"], "to_beat": m["to_beat"], "scale": m["scale"],
                    "beats": list(job["beats"]), "tracks": [  # a track silent throughout sends no samples
                        dict(row, l=list(job["l"][k]), r=list(job["r"][k])) if any(job["l"][k]) or any(job["r"][k])
                        else dict(row, silent=True) for k, row in enumerate(m["rows"])]})
    return out
