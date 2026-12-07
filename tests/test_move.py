"""live_tracks("move"): a track rebuilt inside a group, exact or not done, on the fake set."""
import gzip
import os

import pytest

from fake_live import (AudioClip, Browser, Chain, Clip, Ctrl, Device, Note, Param, Routing, Track, demo_song,
                       eq_eight, live, lom, take_input, utility)
from handlers import dispatch, move, policy
from MCP_Server import saved_set
from MCP_Server.client import Live
from MCP_Server.connection import AbletonError

STOCK = {"EQ Eight": eq_eight, "Utility": utility,
         "Compressor": lambda: Device("Compressor", [Param("Threshold"), Param("S/C On", items=["Off", "On"])],
                                      class_name="Compressor2"),
         "Auto Filter": lambda: Device("Auto Filter", [Param("Frequency"), Param("S/C On", items=["Off", "On"])],
                                       class_name="AutoFilter2")}


def clap():
    """CLAP, an audio track outside the groups with everything a move has to carry."""
    eq = eq_eight()
    eq.global_mode, eq.oversample = 2, True  # M/S, oversampled: state outside the parameters
    for name, v in (("1 Filter Type A", 1.0), ("1 Frequency A", 0.31), ("1 Gain A", 0.42), ("1 Q A", 0.2)):
        next(x for x in eq.parameters if x.name == name).value = v
    fade = utility()
    fade.name = "Fade"
    for name, v in (("Device On", 0.0), ("Stereo Width", 1.6), ("Bass Mono", 1.0), ("Output", 0.33)):
        next(x for x in fade.parameters if x.name == name).value = v
    a = AudioClip("Clap A", 64.0, 4.0, markers=[(0.0, 0.0), (1.0, 2.05), (2.0, 4.0)])
    a.gain, a.pitch_coarse, a.pitch_fine, a.warp_mode, a.color, a.file_path = 0.52, -2, 13, 4, 0xFF8800, "/s/clap.wav"
    b = AudioClip("Clap B", 16.0, 2.0)
    b.looping, b.loop_start, b.loop_end, b.start_marker, b.end_marker, b.muted = True, 1.0, 3.0, 0.5, 3.0, True
    b.file_path = "/s/clap.wav"
    c = AudioClip("Clap C", 128.0, 8.0, warping=False)
    c.file_path = "/s/clap long.wav"
    t = Track("CLAP", [eq, fade], [a, b, c], audio=True)
    t.clip_slots[1].create_audio_clip("/s/clap idea.wav")
    t.clip_slots[1].clip.gain, t.clip_slots[1].clip.name = 0.7, "Idea"
    m = t.mixer_device
    m.volume.value, m.panning.value, m.sends[0].value, m.sends[1].value, m.crossfade_assign = 0.41, -0.3, 0.25, 0.6, 2
    t.output_routing_type = t.available_output_routing_types[2]  # 🎸 BASS
    t.mute, t.color, t.current_monitoring_state = True, 0x00AAFF, 2
    return t


def grouped(song, name, *children):
    group = Track(name)
    group.is_foldable = True
    for t in children:
        t.is_grouped, t.group_track = True, group
    song.tracks += [group] + list(children)
    return group


@pytest.fixture
def song():
    """demo_song, then CLAP and LEAD (MIDI, notes, no device) outside, 🥁 DRUMS (TOP LOOP, KICK) and 🎹 MUSIC (PAD)."""
    song = demo_song()
    lead = Track("LEAD", [], [Clip("Lead A", 32.0, 40.0, [Note(60, 0.0, 0.5, 100, probability=0.5), Note(67, 1.5, 0.25, 64)])])
    song.tracks += [clap(), lead]
    grouped(song, "🥁 DRUMS", Track("TOP LOOP", audio=True), Track("KICK", audio=True))
    grouped(song, "🎹 MUSIC", Track("PAD"))
    return song


def ctrl(song, **extra):
    return Ctrl(Browser(song, dict(STOCK, **extra)))


def run(song, c=None, **p):
    return live.tracks(song, dict(p, action="move"), c or ctrl(song))


def named(song, name):
    return next(t for t in song.tracks if t.name == name)


def state(song):
    return [(t.name, id(t), len(t.arrangement_clips), [d.name for d in t.devices]) for t in song.tracks]


# --- the exact copy ----------------------------------------------------------------------------------------

def test_a_moved_track_holds_everything_the_original_held(song):
    old = named(song, "CLAP")
    was_clips, was_mixer = [move._clip(c, False) for c in move._arrangement(old)], move._mixer(old)
    was_devices, was_slot = [move._device(d) for d in old.devices], move._clip(old.clip_slots[1].clip, True)
    r = run(song, track="CLAP", in_group="🥁 DRUMS")
    assert r["moved"] is True and r["group"] == "🥁 DRUMS" and r["track"] == "CLAP" and r["kind"] == "audio"
    assert (r["arrangement_clips"], r["session_clips"], r["devices"], r["output"]) == (3, 1, ["EQ Eight", "Fade"], "🎸 BASS")
    new = named(song, "CLAP")
    assert new is not old and song.deleted == [old] and new.is_grouped and new.group_track.name == "🥁 DRUMS"
    assert [move._clip(c, False) for c in move._arrangement(new)] == was_clips
    assert [c.start_time for c in move._arrangement(new)] == [16.0, 64.0, 128.0]
    assert was_clips[1]["warp_markers"][1] == (2.05, 1.0) and was_clips[1]["gain"] == 0.52  # really the source's values
    assert [move._device(d) for d in new.devices] == was_devices
    assert [(d.name, d.class_name, d.parameters[0].value) for d in new.devices] == [("EQ Eight", "Eq8", 1.0), ("Fade", "StereoGain", 0.0)]
    assert (new.devices[0].global_mode, new.devices[0].oversample) == (2, True)
    assert move._mixer(new) == was_mixer and new.mute and new.color == 0x00AAFF and new.current_monitoring_state == 2
    assert lom.label(new.output_routing_type) == "🎸 BASS" and new.mixer_device.crossfade_assign == 2
    assert not new.clip_slots[0].has_clip and move._clip(new.clip_slots[1].clip, True) == was_slot
    assert new.clip_slots[1].clip is not old.clip_slots[1].clip
    assert r["checked"] > 60 and "differences" not in r


def test_a_midi_track_moves_with_its_notes(song):
    old = named(song, "LEAD")
    r = run(song, track="LEAD", in_group="🎹 MUSIC")
    new = named(song, "LEAD")
    assert r["moved"] and r["kind"] == "midi" and new is not old and new.has_midi_input and new.group_track.name == "🎹 MUSIC"
    notes = move._notes(new.arrangement_clips[0])
    assert notes == move._notes(old.arrangement_clips[0]) and [n[0] for n in notes] == [60, 67] and notes[0][5] == 0.5
    assert new.arrangement_clips[0].notes[0] is not old.arrangement_clips[0].notes[0]


def test_the_moved_track_keeps_its_name_and_the_tracks_their_order(song):
    run(song, track="CLAP", in_group="🥁 DRUMS")
    run(song, track="LEAD", in_group="🥁 DRUMS")
    names = [t.name for t in song.tracks]
    at = names.index("🥁 DRUMS")
    assert names[at:at + 5] == ["🥁 DRUMS", "TOP LOOP", "CLAP", "LEAD", "KICK"]  # in the order moved, before its last track
    assert names.count("CLAP") == names.count("LEAD") == 1 and not [n for n in names if n.endswith(move.MOVING)]
    assert names[:6] == ["BASS MID", "SERUM BASS", "DRUMS", "PAD / STAB", "Drums", "Drums"]  # nothing else moved


def test_parameters_go_by_name_in_two_passes(song):
    """A fresh device lists its parameters in another order, and one only takes a value once another is set."""
    class After(Param):
        """Takes a value only once `first` is on, as Live's dependent parameters do."""
        first = None

        def __setattr__(self, k, v):
            if k == "value" and "value" in self.__dict__ and self.first is not None and not self.first.value:
                raise RuntimeError("parameter is disabled")
            object.__setattr__(self, k, v)

    def gate(order):
        hold, on = After("Hold"), Param("Sync", items=["Off", "On"])
        hold.first = on
        return Device("Reverb", [hold, on] if order else [on, hold], class_name="Reverb")

    src = gate(False)
    src.parameters[1].value, src.parameters[2].value = 1.0, 0.7
    named(song, "LEAD").devices.append(src)
    r = run(song, ctrl(song, Reverb=lambda: gate(True)), track="LEAD", in_group="🎹 MUSIC")
    assert r["moved"], r
    assert dict((x.name, x.value) for x in named(song, "LEAD").devices[0].parameters) == {"Device On": 1.0, "Hold": 0.7, "Sync": 1.0}


def test_a_compressors_sidechain_input_goes_with_it(song):
    kick = named(song, "KICK")
    comp = STOCK["Compressor"]()
    comp.available_input_routing_types = [Routing("No Input"), Routing("KICK", kick)]
    comp.input_routing_type, comp.input_routing_channel = comp.available_input_routing_types[1], Routing("Post FX")
    comp.available_input_routing_channels = [Routing("Pre FX"), comp.input_routing_channel]
    comp.parameters[2].value = 1.0

    def fresh():
        d = STOCK["Compressor"]()
        d.available_input_routing_types = [Routing("No Input"), Routing("KICK", kick)]
        d.available_input_routing_channels = [Routing("Pre FX"), Routing("Post FX")]
        d.input_routing_type, d.input_routing_channel = d.available_input_routing_types[0], d.available_input_routing_channels[0]
        return d

    named(song, "LEAD").devices.append(comp)
    assert run(song, ctrl(song, Compressor=fresh), track="LEAD", in_group="🎹 MUSIC")["moved"]
    d = named(song, "LEAD").devices[0]
    assert (lom.label(d.input_routing_type), lom.label(d.input_routing_channel), d.parameters[2].value) == ("KICK", "Post FX", 1.0)


# --- refusals: nothing is made -----------------------------------------------------------------------------

@pytest.mark.parametrize("device, says", [
    (Device("Kick 04", [Param("Pe Init")], class_name="OriginalSimpler", type=1), "'Kick 04' on 'LEAD' is an instrument (OriginalSimpler)"),
    (Device("Serum 2", class_name="PluginDevice", type=1), "'Serum 2' on 'LEAD' is an instrument (PluginDevice)"),
    (Device("Kickstart 2", class_name="AuPluginDevice"), "'Kickstart 2' on 'LEAD' is a device (AuPluginDevice)"),
    (Device("Glue Chain", chains=[Chain("A", [])], class_name="AudioEffectGroupDevice"), "'Glue Chain' on 'LEAD' is a rack"),
    (Device("Delay", class_name="Delay"), "'Delay' on 'LEAD' (Delay): its Hi-Quality and Dry/Wet Equal-Loudness switches"),
    (Device("Glue Compressor", class_name="GlueCompressor"), "its Oversampling switch and its sidechain source"),
    (Device("Auto Filter", [Param("S/C On", items=["Off", "On"], value=1.0)], class_name="AutoFilter2"), "has its sidechain on"),
])
def test_a_device_that_cannot_be_copied_exactly_refuses_the_move_by_name(song, device, says):
    named(song, "LEAD").devices[:] = [eq_eight(), device]
    before = state(song)
    with pytest.raises(ValueError) as e:
        run(song, track="LEAD", in_group="🎹 MUSIC")
    assert says in str(e.value) and "nothing was changed" in str(e.value)
    assert str(e.value).endswith("To get it there, move it by hand: drag it into the group.")
    assert state(song) == before and song.deleted == []


def test_refused_while_live_plays(song):
    song.is_playing = True
    before = state(song)
    with pytest.raises(ValueError, match="Live is playing: stop it first") as e:
        run(song, track="CLAP", in_group="🥁 DRUMS")
    assert "by hand" not in str(e.value) and state(song) == before


def test_refused_for_what_is_no_track_no_group_or_already_there(song):
    for p, says in (({"track": "A-Reverb", "in_group": "🥁 DRUMS"}, "is a return track or the master"),
                    ({"track": "CLAP", "in_group": "LEAD"}, "'LEAD' is not a group track"),
                    ({"track": "KICK", "in_group": "🥁 DRUMS"}, "'KICK' is already in '🥁 DRUMS'"),
                    ({"track": "🎹 MUSIC", "in_group": "🥁 DRUMS"}, "is a group track"),
                    ({"track": "CLAP"}, "move needs track and in_group")):
        with pytest.raises(ValueError, match=says):
            run(song, **p)
    with pytest.raises(LookupError, match="no track 'CLAPP'"):
        run(song, track="CLAPP", in_group="🥁 DRUMS")
    named(song, "CLAP").is_frozen = True
    with pytest.raises(ValueError, match="'CLAP' is frozen: unfreeze it first"):
        run(song, track="CLAP", in_group="🥁 DRUMS")
    assert song.deleted == []


def test_refused_with_automation_clip_envelopes_or_a_track_that_is_routed_from(song):
    t = named(song, "CLAP")
    t.mixer_device.volume.automation_state, t.devices[1].parameters[3].automation_state = 1, 2
    with pytest.raises(ValueError, match="'CLAP' has automation on volume, Fade / Output, and Live's API can neither"):
        run(song, track="CLAP", in_group="🥁 DRUMS")
    t.mixer_device.volume.automation_state = t.devices[1].parameters[3].automation_state = 0
    t.clip_slots[1].clip.create_automation_envelope(t.mixer_device.volume)
    with pytest.raises(ValueError, match=r"1 clip\(s\) on 'CLAP' have envelopes \(Idea\)"):
        run(song, track="CLAP", in_group="🥁 DRUMS")
    t.clip_slots[1].clip.clear_envelope(t.mixer_device.volume)
    take_input(named(song, "LEAD"), t)
    with pytest.raises(ValueError, match="'LEAD' takes its input from it: that routing would point at a deleted track"):
        run(song, track="CLAP", in_group="🥁 DRUMS")
    assert song.deleted == [] and named(song, "CLAP") is t


def test_a_sidechain_whose_source_live_hides_is_a_warning(song):
    named(song, "PAD").devices.append(Device("Glue Compressor", [Param("S/C On", items=["Off", "On"], value=1.0)],
                                             class_name="GlueCompressor"))
    r = run(song, track="CLAP", in_group="🥁 DRUMS")
    assert r["moved"] and r["warnings"] == [
        "Live's API does not show what keys 'Glue Compressor' on 'PAD': if 'CLAP' does, pick the moved track there again"]


def test_dry_run_says_what_would_be_copied_and_changes_nothing(song):
    before = state(song)
    r = run(song, track="CLAP", in_group="🥁 DRUMS", dry_run=True)
    assert r["dry_run"] and not r["moved"] and (r["arrangement_clips"], r["session_clips"]) == (3, 1)
    assert state(song) == before and song.deleted == []


# --- the check fails: the original stays, the copy goes ------------------------------------------------------

def test_a_copy_that_reads_differently_is_deleted_and_the_original_left_alone(song, monkeypatch):
    old, before = named(song, "CLAP"), state(song)
    exact = Track.duplicate_clip_to_arrangement

    def lossy(self, clip, at):  # a Live that drops a clip's gain and one clip altogether
        if clip.name == "Clap C":
            return
        exact(self, clip, at)
        self.arrangement_clips[-1].gain = 0.4
    monkeypatch.setattr(Track, "duplicate_clip_to_arrangement", lossy)
    r = run(song, track="CLAP", in_group="🥁 DRUMS")
    assert r["moved"] is False and "the original is untouched; the half-built copy was deleted" in r["note"]
    assert "arrangement clips: 2 on the copy, 3 on the original" in r["differences"]
    assert "clip 'Clap A' at bar 17: gain is 0.4, was 0.52" in r["differences"]
    assert state(song) == before and named(song, "CLAP") is old and len(song.deleted) == 1
    assert song.deleted[0].name == "CLAP" + move.MOVING and song.deleted[0] is not old


def test_a_device_that_loads_with_fewer_parameters_fails_the_check(song):
    """What Simpler did in Live: the fresh device exposes fewer parameters than the source."""
    def short():
        d = eq_eight()
        del d.parameters[-1]
        return d
    old, before = named(song, "CLAP"), state(song)
    r = run(song, ctrl(song, **{"EQ Eight": short}), track="CLAP", in_group="🥁 DRUMS")
    assert not r["moved"] and state(song) == before and named(song, "CLAP") is old
    assert "device 1 'EQ Eight': parameter '1 Q A' is '<not there>', was 0.2" in r["differences"]


def test_a_device_live_did_not_load_stops_the_move(song):
    c = ctrl(song)
    c.browser.load_item = lambda item: None  # a Live that has not put the device there when the handler looks
    old, before = named(song, "CLAP"), state(song)
    with pytest.raises(RuntimeError, match="loading 'EQ Eight' did not put a Eq8 at the end of the chain") as e:
        run(song, c, track="CLAP", in_group="🥁 DRUMS")
    assert "The original is untouched; the half-built copy was deleted" in str(e.value)
    assert state(song) == before and named(song, "CLAP") is old and song.deleted[0] is not old


def test_a_track_live_puts_outside_the_group_is_not_built(song):
    before = state(song)
    song._placed = lambda t, i: t
    with pytest.raises(RuntimeError, match="outside any group, not in '🥁 DRUMS'; it was deleted again"):
        run(song, track="CLAP", in_group="🥁 DRUMS")
    assert state(song) == before


# --- the Remote Script's gate ----------------------------------------------------------------------------------

def test_a_move_is_structure_and_delete_and_its_dry_run_a_read(_safety_file_in_tmp, song):
    p = {"action": "move", "track": "CLAP", "in_group": "🥁 DRUMS"}
    assert dispatch.categories("live_tracks", p) == {"structure", "delete"}
    assert dispatch.categories("live_tracks", dict(p, dry_run=True)) == set()
    assert dispatch.categories("live_tracks", {"action": "delete"}) == {"delete"}
    assert dispatch.categories("live_tracks", {"action": "rename"}) == {"edit"}
    assert dispatch.timeout("live_tracks") == 60.0
    with pytest.raises(policy.Refused, match="would delete"):  # no safety file: deleting is off
        dispatch.gate("live_tracks", p)
    _safety_file_in_tmp.write_text('{"allow": {"delete": true}}')
    r = dispatch.execute("live_tracks", p, song, ctrl(song))
    assert r["moved"] and song.steps == ["begin", "end"]  # one step in Live's undo


def test_a_batch_checks_a_move_before_any_job_runs(_safety_file_in_tmp, song):
    _safety_file_in_tmp.write_text('{"allow": {"delete": true}}')
    named(song, "LEAD").devices.append(Device("Serum 2", class_name="PluginDevice", type=1))
    jobs = [{"do": "live_tracks", "action": "move", "track": "CLAP", "in_group": "🥁 DRUMS"},
            {"do": "live_tracks", "action": "move", "track": "LEAD", "in_group": "🎹 MUSIC"}]
    with pytest.raises(ValueError, match=r"nothing was done:\njob 2 \(live_tracks\): 'LEAD' was not moved"):
        dispatch.execute("live_batch", {"jobs": jobs}, song, ctrl(song))
    assert song.deleted == []
    r = dispatch.execute("live_batch", {"jobs": jobs[:1], "preview": True}, song, ctrl(song))
    assert r == {"preview": ["move CLAP into 🥁 DRUMS: 3 arrangement clips, 1 session clips, devices ['EQ Eight', 'Fade']"]}


# --- the client: several moves, and the saved set's lanes ------------------------------------------------------

class Script:
    """A connection answered by the Remote Script's handlers on the fake set; an error comes back as Live's."""

    def __init__(self, song, file_path=""):
        self.song, self.sent, self.ctrl = song, [], ctrl(song)
        song.file_path = file_path

    def send_command(self, name, params=None, timeout=None):
        self.sent.append((name, dict(params or {})))
        try:
            return dispatch._get_registry()[name]["handler"](self.song, params or {}, self.ctrl)
        except Exception as e:
            raise AbletonError(str(e))


ALS = """<?xml version="1.0" encoding="UTF-8"?>
<Ableton><LiveSet><Tracks>
 <AudioTrack Id="1"><Name><EffectiveName Value="CLAP"/></Name><AutomationEnvelopes><Envelopes>%s</Envelopes></AutomationEnvelopes></AudioTrack>
 <MidiTrack Id="2"><Name><EffectiveName Value="LEAD"/></Name><AutomationEnvelopes><Envelopes/></AutomationEnvelopes></MidiTrack>
 <GroupTrack Id="3"><Name><EffectiveName Value="🥁 DRUMS"/></Name><AutomationEnvelopes><Envelopes/></AutomationEnvelopes></GroupTrack>
</Tracks></LiveSet></Ableton>"""
LANE = '<AutomationEnvelope Id="0"><EnvelopeTarget><PointeeId Value="9"/></EnvelopeTarget></AutomationEnvelope>'


@pytest.fixture
def saved(tmp_path, monkeypatch):
    """A set file saved at 1000 s, with `lanes` automation lanes on CLAP; Live's last undo step at `changed`."""
    def make(lanes=0, changed=1000.0):
        path, undo = tmp_path / "Feel Good.als", tmp_path / "prefs" / "Live 12.4" / "Undo"
        path.write_bytes(gzip.compress((ALS % (LANE * lanes)).encode("utf-8")))
        os.utime(path, (1000.0, 1000.0))
        undo.mkdir(parents=True, exist_ok=True)
        for name, t in (("bands.cfg", 900.0), ("0.band", changed)):
            (undo / name).write_bytes(b"")
            os.utime(undo / name, (t, t))
        monkeypatch.setattr(saved_set, "PREFS", tmp_path / "prefs")
        return str(path)
    return make


def test_several_moves_in_one_call_each_stand_alone(song, saved):
    named(song, "LEAD").devices.append(Device("Kick 04", class_name="OriginalSimpler", type=1))
    conn = Script(song, saved())
    r = Live(conn).tracks("move", moves=[{"track": "CLAP", "in_group": "🥁 DRUMS"}, {"track": "LEAD", "in_group": "🎹 MUSIC"},
                                         {"track": "PAD / STAB", "in_group": "🎹 MUSIC"}])
    assert (r["moved"], r["not_moved"]) == (["CLAP", "PAD / STAB"], ["LEAD"])
    assert [x["moved"] for x in r["results"]] == [True, False, True]
    assert "'Kick 04' on 'LEAD' is an instrument (OriginalSimpler)" in r["results"][1]["refused"]
    assert "drag it into the group" in r["results"][1]["refused"]
    assert named(song, "CLAP").group_track.name == "🥁 DRUMS" and named(song, "PAD / STAB").group_track.name == "🎹 MUSIC"
    assert not named(song, "LEAD").is_grouped
    assert "warnings" not in r["results"][0]  # the saved set has CLAP, without lanes, and Live holds nothing unsaved
    assert "the saved set has no track of that name" in r["results"][2]["warnings"][0]
    assert [n for n, _ in conn.sent].count("live_tracks") == 3  # one call a track


def test_lanes_in_the_saved_set_refuse_the_move(song, saved):
    conn = Script(song, saved(lanes=2))
    live_ = Live(conn)
    with pytest.raises(saved_set.Refused, match="'CLAP' was not moved .* it has 2 arrangement automation lane"):
        live_.tracks("move", track="CLAP", in_group="🥁 DRUMS")
    assert [n for n, _ in conn.sent] == ["lom_batch"] and song.deleted == []  # the move was never sent
    r = live_.tracks("move", moves=[{"track": "clap", "in_group": "🥁 DRUMS"}, {"track": "LEAD", "in_group": "🎹 MUSIC"}])
    assert r["moved"] == ["LEAD"] and "drag it into the group" in r["results"][0]["refused"]


def test_unsaved_changes_or_no_file_move_with_a_warning(song, saved):
    r = Live(Script(song, saved(changed=2000.0))).tracks("move", track="CLAP", in_group="🥁 DRUMS")
    assert r["moved"] and "arrangement automation could not be ruled out (Live has changes since Feel Good.als" in r["warnings"][0]
    r = Live(Script(song, "")).tracks("move", track="LEAD", in_group="🎹 MUSIC")
    assert r["moved"] and "the saved set could not be read: the set has no saved file" in r["warnings"][0]
    assert "not carried over" in r["warnings"][0]


def test_one_move_raises_lives_refusal_and_bad_arguments_send_nothing(song, saved):
    conn = Script(song, saved())
    song.is_playing = True
    with pytest.raises(AbletonError, match="Live is playing"):
        Live(conn).tracks("move", track="CLAP", in_group="🥁 DRUMS")
    conn.sent[:] = []
    for bad in ({"moves": []}, {"moves": [{"track": "CLAP"}]}, {"track": "CLAP"}):
        with pytest.raises(ValueError, match="move needs track and in_group"):
            Live(conn).tracks("move", **bad)
    assert conn.sent == []
    song.is_playing = False
    r = Live(conn).tracks("move", track="CLAP", in_group="🥁 DRUMS", dry_run=True)
    assert conn.sent[-1] == ("live_tracks", {"action": "move", "track": "CLAP", "in_group": "🥁 DRUMS", "dry_run": True})
    assert r["dry_run"] and song.deleted == []


def test_lane_counts_reads_only_the_file_and_the_sets_path(song, saved):
    conn = Script(song, saved(lanes=3))
    r = saved_set.lane_counts(conn)
    assert r["lanes"] == {"CLAP": 3, "LEAD": 0, "🥁 DRUMS": 0} and r["state"] == "saved" and r["note"] is None
    assert conn.sent == [("lom_batch", {"ops": [{"op": "get", "path": "file_path"}], "continue_on_error": True})]
