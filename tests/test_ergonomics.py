"""Wave 1 ergonomics (docs/ROADMAP.md W1.7-W1.12 and the critique): forgiving names, live_set and automation,
transport switches and live_handback, locators that leave the playhead alone, clip edits by name, live_focus,
and the browser search on Live's main thread."""
import pytest

from fake_live import Clip, Ctrl, Device, Param, Slot, Track, demo_song, live, lom


@pytest.fixture
def song():
    return demo_song()


def run(fn, song, **p):
    return fn(song, p, Ctrl())


def kick_track(song, *devices):
    t = Track("KICK", list(devices), audio=True)
    song.tracks.append(t)
    return t


def simpler(name):
    d = Device(name, [Param("Decay"), Param("Volume")], class_name="OriginalSimpler", type=1)
    d.class_display_name = "Simpler"
    return d


# --- W1.7 forgiving names -------------------------------------------------------------------

def test_a_simpler_renamed_after_its_sample_still_answers_to_simpler(song):
    kick_track(song, simpler("kick 04"))
    tg = lom.target(song, "KICK / Simpler / Decay")
    assert tg.device.name == "kick 04" and tg.param.name == "Decay"
    assert tg.resolved == ["'Simpler' -> 'kick 04' (the only Simpler on 'KICK')"]
    r = run(live.set_values, song, changes=[{"target": "KICK / Simpler / Decay", "value": 0.5}])["changed"][0]
    assert r["resolved_as"] == ["'Simpler' -> 'kick 04' (the only Simpler on 'KICK')"] and r["after"] == "0.50"


def test_two_devices_of_one_kind_are_refused_naming_both(song):
    kick_track(song, simpler("kick 04"), simpler("kick 09"))
    with pytest.raises(lom.Ambiguous, match="'Simpler' could be any of 2 devices on 'KICK': 'kick 04', 'kick 09'"):
        lom.target(song, "KICK / Simpler / Decay")


def test_a_name_that_matches_exactly_wins_over_any_forgiving_match(song):
    kick_track(song, simpler("kick 04"), Device("Simpler", [Param("Decay")]))
    assert lom.target(song, "KICK / Simpler").device.class_display_name == "Simpler"
    assert lom.target(song, "KICK / Simpler").resolved == []


def test_parameter_spelling_and_the_utility_alias(song):
    util = Device("Utility", [Param("Output", lambda v: "%.1f dB" % (v * 70 - 35)), Param("Dry/Wet")],
                  class_name="StereoGain")
    song.tracks[3].devices.append(util)
    for spelt in ("Dry Wet", "DryWet", "dry-wet"):
        assert lom.target(song, "PAD / STAB / Utility / " + spelt).param.name == "Dry/Wet"
    tg = lom.target(song, "PAD / STAB / Utility / Gain")
    assert tg.param.name == "Output" and "Live shows Utility's Gain as 'Output'" in tg.resolved[0]


def test_close_names_are_taken_only_on_reads(song):
    with pytest.raises(LookupError, match="did you mean 'BASS MID'"):
        lom.target(song, "BASS MDI / volume")
    with pytest.raises(ValueError, match="no track 'BASS MDI'"):
        run(live.set_values, song, changes=[{"target": "BASS MDI / volume", "value": "-6 dB"}])
    r = run(live.track, song, track="BASS MDI")
    assert r["name"] == "BASS MID" and r["resolved_as"] == ["'BASS MDI' -> 'BASS MID' (the only close name)"]


def test_brackets_stay_names_and_unnamed_things_say_positions(song):
    song.tracks.append(Track("808"))
    assert lom.resolve(song, Ctrl(), "tracks[808]").name == "808"
    with pytest.raises(LookupError) as e:
        lom.resolve(song, Ctrl(), "tracks[SERUM BASS].clip_slots[1]")
    assert "have no names: [1] is not a position; positions are '.1'" in str(e.value)
    assert lom.resolve(song, Ctrl(), "tracks[SERUM BASS].clip_slots.1") is song.tracks[1].clip_slots[1]


def test_label_of_a_thing_with_no_name_is_its_text():
    class Odd:
        def __str__(self):
            return "odd"
    assert lom.label(Odd()) == "odd"


def test_a_shown_value_past_the_end_is_clamped_and_said(song):
    r = run(live.set_values, song, changes=[{"target": "BASS MID / pan", "value": "51L"}])["changed"][0]
    assert r["after"] == "50L" and r["notes"] == ["'51L' is past the end of Track Panning; set to 50L"]
    with pytest.raises(ValueError, match="pass the shown value as a string"):
        run(live.set_values, song, changes=[{"target": "BASS MID / pan", "value": -3}])


# --- W1.10 live_set respects automation --------------------------------------------------------

def test_an_automated_parameter_is_refused_unless_override(song):
    vol = song.tracks[0].mixer_device.volume
    vol.automation_state = 1
    with pytest.raises(ValueError, match="'BASS MID / volume' has automation: setting it stops the lane"):
        run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-6 dB"}])
    assert vol.value == 0.5
    r = run(live.set_values, song, override=True, changes=[{"target": "BASS MID / volume", "value": "-6 dB"}])
    assert r["changed"][0]["after"] == "-6.0 dB" and "overrides its automation" in r["changed"][0]["notes"][0]
    vol.value = 0.5
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-6 dB", "override": True}])
    assert r["changed"][0]["after"] == "-6.0 dB"


def test_an_overridden_parameter_is_said_and_re_enable_puts_the_lane_back(song):
    vol = song.tracks[0].mixer_device.volume
    vol.automation_state = 2
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-3 dB"}])["changed"][0]
    assert "already overridden" in r["notes"][0]
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "re-enable"}])["changed"][0]
    assert vol.automation_state == 1 and r["notes"] == ["follows its automation again"]
    vol.automation_state = 0
    with pytest.raises(ValueError, match="has no automation to re-enable"):
        run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "re-enable"}])


def test_a_batch_preview_checks_automation_too(song):
    from handlers import dispatch
    song.tracks[0].mixer_device.volume.automation_state = 1
    with pytest.raises(ValueError, match="has automation"):
        dispatch.execute("live_batch", {"jobs": [{"do": "live_set", "changes": [
            {"target": "BASS MID / volume", "value": "-6 dB"}]}], "preview": True}, song, Ctrl())
    r = dispatch.execute("live_batch", {"jobs": [{"do": "live_set", "override": True, "changes": [
        {"target": "BASS MID / volume", "value": "-6 dB"}]}], "preview": True}, song, Ctrl())
    assert r["preview"] == [["BASS MID / volume: 0.0 dB -> -6 dB"]]


# --- W1.8 transport and session switches, live_handback, locators --------------------------------

def song_settings(song):
    """Live 12's song settings, as the LOM names them."""
    song.clip_trigger_quantization, song.groove_amount, song.swing_amount = 4, 1.0, 0.0
    song.root_note, song.scale_name, song.scale_names = 0, "Major", ["Major", "Minor", "Dorian"]
    song.punch_in = song.punch_out = False
    song.count_in_duration = 0
    return song


def test_transport_sets_song_settings_by_their_shown_names(song):
    song_settings(song)
    r = run(live.transport, song, launch_quantization="1/16", groove_amount="40 %", swing_amount=25, root="Bb",
            scale="minor", punch_in=True, count_in="2 Bars")
    assert (song.clip_trigger_quantization, song.groove_amount, song.swing_amount) == (11, 0.4, 0.25)
    assert (song.root_note, song.scale_name, song.punch_in, song.count_in_duration) == (10, "Minor", True, 2)
    assert (r["launch_quantization"], r["groove_amount"], r["swing_amount"], r["scale"], r["count_in"]) == (
        "1/16", "40 %", "25 %", "A# Minor", "2 Bars")


def test_transport_checks_every_setting_before_any_changes(song):
    song_settings(song)
    with pytest.raises(LookupError, match="no launch quantization '1 Bars'"):
        run(live.transport, song, tempo=126, launch_quantization="1 Bars")
    with pytest.raises(ValueError, match="groove amount is 0-130 %"):
        run(live.transport, song, tempo=126, groove_amount="140 %")
    assert song.tempo == 124.0
    bare = demo_song()
    with pytest.raises(ValueError, match="root: this Live has no root_note"):
        run(live.transport, bare, root="F")


def test_back_to_arrangement_stops_session_clips_then_follows_the_arrangement(song):
    song.tracks[1].playing_slot_index, song.back_to_arranger = 1, True
    assert "Back to Arrangement is lit: 'SERUM BASS' plays Session clips" in run(live.transport, song)["session"]
    r = run(live.transport, song, back_to_arrangement=True)
    assert song.stopped_clips == [0] and song.back_to_arranger is False and "session" not in r


def test_transport_jumps_to_a_locator_while_stopped_only(song):
    r = run(live.transport, song, locator="groove a")
    assert song.current_song_time == 192.0 and r["position_bar"] == 49.0
    song.is_playing = True
    with pytest.raises(RuntimeError, match="stop first, or give position_bar"):
        run(live.transport, song, locator="INTRO")
    with pytest.raises(LookupError, match="no locator 'DROP 9'"):
        run(live.transport, song, locator="DROP 9")


def test_handback_puts_everything_right_and_deletes_only_the_recorders_tracks(song, _safety_file_in_tmp):
    _safety_file_in_tmp.write_text('{"allow": {"delete": true}}')
    song.is_playing, song.record_mode, song.session_record = True, True, True
    song.tracks[1].solo, song.tracks[0].arm = True, True
    song.tracks.append(Track("REC SERUM BASS", audio=True))             # the recorder's
    song.tracks.append(Track("REC VOX", audio=True))                    # no track VOX: not ours
    keep = Track("REC BASS MID", [], [Clip("take", 0.0, 16.0)], audio=True)  # holds a clip: not ours
    song.tracks.append(keep)
    song.tracks.append(Track("CAND KEYS 1"))
    song.scenes.append(type(song.scenes[0])("CANDIDATES 1"))
    song.tracks[3].playing_slot_index, song.back_to_arranger = 0, True
    r = run(live.handback, song)
    assert r["fixed"] == ["stopped the transport", "Arrangement Record off", "Session Overdub off",
                          "disarmed 'BASS MID'", "unsoloed 'SERUM BASS'", "deleted 'REC SERUM BASS'", "Back to Arrangement"]
    names = [t.name for t in song.tracks]
    assert "REC SERUM BASS" not in names and {"REC VOX", "REC BASS MID", "CAND KEYS 1"} <= set(names)
    assert any("'CAND KEYS 1'" in x for x in r["left"]) and any("'CANDIDATES 1'" in x for x in r["left"])
    assert r["left"][-1] == "not saved: live_save saves the set"
    assert not song.is_playing and not song.record_mode and not song.tracks[1].solo and not song.back_to_arranger
    assert "session" not in r["state"]


def test_handback_with_delete_off_leaves_the_rec_track_and_says_why(song):
    """No safety file: delete is off, so handback still stops and unsolos but keeps the REC track (29.11.2026)."""
    song.tracks[1].solo = True
    song.tracks.append(Track("REC SERUM BASS", audio=True))
    r = run(live.handback, song)
    assert r["fixed"] == ["unsoloed 'SERUM BASS'"] and "REC SERUM BASS" in [t.name for t in song.tracks]
    assert any(x.startswith("track 'REC SERUM BASS': deleting is off in the safety file") for x in r["left"])


def test_handback_on_a_clean_set_fixes_nothing(song):
    assert run(live.handback, song)["fixed"] == []


def test_handback_names_a_step_live_refuses_and_runs_the_rest(song):
    song.tracks[1].solo, song.is_playing = True, True
    song.stop_playing = lambda: (_ for _ in ()).throw(RuntimeError("busy"))
    r = run(live.handback, song)
    assert r["left"][0] == "stopped the transport: busy" and r["fixed"] == ["unsoloed 'SERUM BASS'"]


def test_a_locator_list_lands_in_one_call_and_the_playhead_goes_back(song):
    song.current_song_time = 40.0
    r = run(live.locators, song, action="set", locators=[{"bar": 49, "name": "GROOVE"}, {"bar": 97, "name": "BREAK"},
                                                         {"bar": 209, "name": "END"}])
    assert r["renamed"] == [{"name": "GROOVE", "bar": 49.0}] and r["bars"] == [97.0, 209.0] and len(r["ids"]) == 2
    got = run(live.locators, song)
    assert {(x["name"], x["bar"]) for x in got["locators"]} >= {("GROOVE", 49.0), ("BREAK", 97.0), ("END", 209.0)}
    assert [x["id"] for x in got["recent"][-2:]] == r["ids"] and song.current_song_time == 40.0


def test_a_locator_list_is_checked_whole_and_refused_while_playing(song):
    with pytest.raises(ValueError, match="nothing was changed: locator 2: give bar and name; locator 3: bar 97 is given"):
        run(live.locators, song, action="set", locators=[{"bar": 97, "name": "A"}, {"bar": 98}, {"bar": 97, "name": "B"}])
    song.is_playing = True
    with pytest.raises(RuntimeError, match="stop playback first"):
        run(live.locators, song, action="set", locators=[{"bar": 97, "name": "BREAK"}])
    assert run(live.locators, song, action="set", locators=[{"bar": 17, "name": "INTRO 1"}])["renamed"] == [
        {"name": "INTRO 1", "bar": 17.0}]  # a rename needs no playhead


def test_a_locator_live_removed_by_mistake_is_restored_before_the_playhead_goes_back(song):
    song.current_song_time = 8.0
    real = song.set_or_delete_cue
    calls = []

    def near_miss():  # Live's toggle near an existing locator removes that one (measured 20.11.2026)
        calls.append(song.current_song_time)
        if len(calls) == 1:
            song.cue_points.remove(next(c for c in song.cue_points if c.name == "INTRO"))
        else:
            real()
    song.set_or_delete_cue = near_miss
    run(live.locators, song, action="set", bar=18, name="X")
    got = run(live.locators, song)
    assert ("INTRO", 17.0) in {(x["name"], x["bar"]) for x in got["locators"]}
    assert got["recent"][-1]["error"].startswith("Live removed a nearby locator") and song.current_song_time == 8.0


# --- the MCP face of W1.8 ----------------------------------------------------------------------

def tools_on(song, ctrl=None):
    """The live_* tools talking to the fake Live through dispatch, one command at a time."""
    import asyncio
    from mcp.server.fastmcp import FastMCP
    from handlers import dispatch
    from MCP_Server.tools import live as tools

    class Conn:
        def __init__(self):
            self.sent = []

        def send_command(self, name, params=None, timeout=None):
            self.sent.append(name)
            return dispatch.execute(name, params or {}, song, ctrl or Ctrl())

    conn, m = Conn(), FastMCP("t")
    tools.register(m, lambda: conn)

    def call(name, **args):
        import json
        res = asyncio.run(m.call_tool(name, args))
        blocks = res[0] if isinstance(res, tuple) else res
        return json.loads(blocks[0].text)
    return call, conn


def test_live_locators_waits_for_the_whole_list(song, monkeypatch):
    import time
    monkeypatch.setattr(time, "sleep", lambda s: None)
    call, conn = tools_on(song)
    r = call("live_locators", action="set", locators=[{"bar": 97, "name": "BREAK"}, {"bar": 209, "name": "END"}])
    assert {("BREAK", 97.0), ("END", 209.0)} <= {(x["name"], x["bar"]) for x in r["locators"]} and "recent" not in r
    assert conn.sent[0] == "live_locators"


def test_live_handback_is_one_command(song):
    song.tracks[0].solo = True
    call, conn = tools_on(song)
    assert call("live_handback")["fixed"] == ["unsoloed 'BASS MID'"] and conn.sent == ["live_handback"]


def test_overview_head_shows_the_song_scale(song):
    assert "scale" not in run(live.overview, song)
    song_settings(song).root_note, song.scale_name = 5, "Minor"
    assert run(live.overview, song)["scale"] == "F Minor"


# --- W1.11 clip ergonomics ---------------------------------------------------------------------

from fake_live import AudioClip  # noqa: E402


def test_an_empty_delete_can_be_fine_and_overlap_is_said(song):
    with pytest.raises(LookupError, match="no clip starts in bars 1-4 on 'SERUM BASS'"):
        run(live.clips, song, action="delete", track="SERUM BASS", bars="1-4")
    r = run(live.clips, song, action="delete", track="SERUM BASS", bars="1-4", ok_if_empty=True)
    assert r == {"action": "delete", "clips": [], "none": "no clip starts in bars 1-4 on 'SERUM BASS'",
                 "selected": "clips that start in bars 1-4"}
    assert song.tracks[1].arrangement_clips  # nothing deleted
    r = run(live.clips, song, action="delete", track="SERUM BASS", bars="50-51", overlap=True)
    assert r["clips"] == [{"track": "SERUM BASS", "name": "Bass A", "bars": "49-52"}]
    assert song.tracks[1].arrangement_clips == []
    with pytest.raises(ValueError, match="overlap does not go with it"):
        run(live.clips, song, action="duplicate", bars="1-4", to_bar=9, overlap=True)


def test_duplicate_refuses_to_copy_over_clips_unless_overwrite(song):
    song.tracks[1].arrangement_clips.append(Clip("Bass B", 224.0, 240.0))
    with pytest.raises(ValueError, match="bars 53-60 already hold clips: SERUM BASS: 'Bass B' 57-60. Nothing was copied"):
        run(live.clips, song, action="duplicate", track="SERUM BASS", bars="49-52", to_bar=53, times=2)
    assert len(song.tracks[1].arrangement_clips) == 2
    r = run(live.clips, song, action="duplicate", track="SERUM BASS", bars="49-52", to_bar=53, times=2, overwrite=True)
    assert r["overwrote"] == ["SERUM BASS: 'Bass B' 57-60"]


def test_to_arrangement_skips_muted_tracks_and_clears_only_inside(song):
    for t in song.tracks[:2]:
        t.clip_slots[1] = Slot(Clip("loop " + t.name, 0.0, 16.0))
    song.tracks[0].mute = True
    r = run(live.clips, song, action="to_arrangement", scene="Groove", bars="17-24")
    assert r["skipped_muted"] == ["BASS MID"] and [c["track"] for c in r["clips"]] == ["SERUM BASS"]
    assert song.tracks[0].arrangement_clips == []
    with pytest.raises(ValueError, match="bars 17-24 already hold clips: SERUM BASS: 'loop SERUM BASS' 17-20"):
        run(live.clips, song, action="to_arrangement", scene="Groove", bars="17-24", skip_muted=False)
    r = run(live.clips, song, action="to_arrangement", scene="Groove", bars="17-24", skip_muted=False, clear=True)
    assert r["cleared"] == ["SERUM BASS: 'loop SERUM BASS' 17-20", "SERUM BASS: 'loop SERUM BASS' 21-24"]
    assert [(c.start_time, c.end_time) for c in song.tracks[1].arrangement_clips if c.name.startswith("loop")] == [
        (64.0, 80.0), (80.0, 96.0)]
    song.tracks[1].arrangement_clips.append(Clip("long", 90.0, 120.0))
    with pytest.raises(ValueError, match="these cross its edges: SERUM BASS: 'long' 23.5-31"):
        run(live.clips, song, action="to_arrangement", scene="Groove", bars="17-24", track="SERUM BASS", clear=True)


def vox(song):
    t = Track("VOX", audio=True)
    t.arrangement_clips = [AudioClip("vox", 384.0, 8.0, tempo=124.0)]
    t.clip_slots[0] = Slot(AudioClip("vox loop", 0.0, 8.0, tempo=124.0))
    song.tracks.append(t)
    return t


def test_set_changes_clip_properties_by_shown_value_and_reads_them_back(song):
    t = vox(song)
    r = run(live.clips, song, action="set", track="VOX", bars="97", clip={
        "gain": "-3 dB", "pitch": "+2 st", "pitch_fine": -10, "warp_mode": "complex pro", "loop": "1-2",
        "markers": "1-4", "launch_mode": "Gate", "legato": True, "name": "vox up"})
    c = t.arrangement_clips[0]
    assert (c.pitch_coarse, c.pitch_fine, c.warp_mode, c.looping, c.loop_start, c.loop_end) == (2, -10, 6, True, 0.0, 8.0)
    after = r["clips"][0]["after"]
    assert after["gain"] == "-3.0 dB" and after["pitch"] == "+2 st" and after["warp_mode"] == "Complex Pro"
    assert (after["loop"], after["markers"], after["launch_mode"], after["legato"], after["name"]) == (
        "1-2", "1-4", "Gate", "on", "vox up")
    assert after["sounds"] == "97-101" and r["selected"] == "clips that start in bars 97-97"
    s = run(live.clips, song, action="set", track="VOX", scene=1, clip={"warp": False, "loop": "off"})
    assert s["clips"][0]["after"]["warp"] == "off" and "sounds" not in s["clips"][0]["after"] and s["scene"] == 1


def test_set_checks_every_clip_first_and_refuses_audio_keys_on_midi(song):
    vox(song)
    with pytest.raises(ValueError, match="'Bass A' on 'SERUM BASS': 'Bass A' is a MIDI clip; gain belongs to audio"):
        run(live.clips, song, action="set", bars="49-200", clip={"gain": "-3 dB"})
    with pytest.raises(ValueError, match="clip has no 'volume'; it takes name, gain"):
        run(live.clips, song, action="set", track="VOX", bars="97", clip={"volume": "-3 dB"})
    with pytest.raises(ValueError, match="pitch is a whole number from -48 to 48"):
        run(live.clips, song, action="set", track="VOX", bars="97", clip={"pitch": 60})
    with pytest.raises(ValueError, match="offers the warp modes Beats, Tones, Texture, Re-Pitch, Complex, Complex Pro, not REX"):
        run(live.clips, song, action="set", track="VOX", bars="97", clip={"warp_mode": "REX"})
    with pytest.raises(ValueError, match="set needs clip"):
        run(live.clips, song, action="set", track="VOX", bars="97")
    assert song.tracks[-1].arrangement_clips[0].gain == 0.4


def test_a_loop_moved_past_its_old_end_goes_in_the_order_live_takes(song):
    class Strict(AudioClip):  # Live refuses a loop start at or after the loop end
        def __setattr__(self, k, v):
            if k == "loop_start" and hasattr(self, "loop_end") and v >= self.loop_end:
                raise RuntimeError("LoopStart behind LoopEnd")
            if k == "loop_end" and hasattr(self, "loop_start") and v <= self.loop_start:
                raise RuntimeError("LoopEnd before LoopStart")
            object.__setattr__(self, k, v)
    t = vox(song)
    t.arrangement_clips = [Strict("vox", 384.0, 8.0, tempo=124.0)]
    run(live.clips, song, action="set", track="VOX", bars="97", clip={"loop": "5-6"})
    c = t.arrangement_clips[0]
    assert (c.loop_start, c.loop_end) == (16.0, 24.0)
    run(live.clips, song, action="set", track="VOX", bars="97", clip={"loop": "1-2"})
    assert (c.loop_start, c.loop_end) == (0.0, 8.0)


def test_set_puts_every_clip_back_when_live_refuses_one(song):
    class Refusing(AudioClip):
        @property
        def legato(self):
            return False

        @legato.setter
        def legato(self, v):
            if v:
                raise RuntimeError("no legato here")
    t = vox(song)
    t.arrangement_clips.append(Refusing("vox 2", 416.0, 8.0, tempo=124.0))
    with pytest.raises(RuntimeError, match="'vox 2' on 'VOX' refused legato: no legato here. Every clip has its old"):
        run(live.clips, song, action="set", track="VOX", bars="97-110", clip={"pitch": 3, "legato": True})
    assert [c.pitch_coarse for c in t.arrangement_clips] == [0, 0]


# --- W1.12 live_focus and selection hygiene ------------------------------------------------------

def test_focus_names_what_marc_is_on_as_targets(song):
    v = song.view
    rack = song.tracks[2].devices[0]
    v.selected_track, v.selected_device = song.tracks[2], rack.chains[0].devices[0]
    v.selected_parameter = rack.chains[0].devices[0].parameters[1]
    v.selected_scene, v.detail_clip = song.scenes[1], song.tracks[1].arrangement_clips[0]
    assert run(live.focus, song) == {
        "track": "DRUMS", "device": "DRUMS / Drum Rack / Kick / Simpler",
        "parameter": "DRUMS / Drum Rack / Kick / Simpler / Decay = 0.00",
        "scene": {"scene": 2, "name": "Groove"},
        "detail_clip": {"track": "SERUM BASS", "name": "Bass A", "bars": "49-52"}}
    tg = lom.target(song, run(live.focus, song)["parameter"].split(" = ")[0])
    assert tg.param is v.selected_parameter


def test_focus_on_mixer_controls_duplicate_names_and_session_clips(song):
    v = song.view
    v.selected_track = song.tracks[5]                       # the second of two tracks named Drums
    v.selected_parameter = song.tracks[0].mixer_device.sends[1]
    song.tracks[5].clip_slots[0] = Slot(Clip("loop", 0.0, 16.0))
    v.detail_clip = song.tracks[5].clip_slots[0].clip
    f = run(live.focus, song)
    assert f["track"] == "Drums#2" and f["parameter"] == "BASS MID / send B-Delay = -inf dB"
    assert f["detail_clip"] == {"track": "Drums#2", "name": "loop", "scene": 1}
    assert lom.target(song, "Drums#2").track is song.tracks[5]
    assert run(live.focus, demo_song()) == {}


def test_load_puts_marcs_selection_back(song):
    import types
    item = types.SimpleNamespace(name="Utility", children=[], is_loadable=True, is_folder=False)
    browser = types.SimpleNamespace(audio_effects=types.SimpleNamespace(children=[item]),
                                    load_item=lambda it: song.view.selected_track.devices.append(Device("Utility")))
    ctrl = types.SimpleNamespace(application=lambda: types.SimpleNamespace(browser=browser))
    mine = song.tracks[0].devices[0]
    song.view.selected_track, song.view.selected_device = song.tracks[0], mine
    r = live.load(song, {"track": "SERUM BASS", "item": "Utility"}, ctrl)
    assert r["devices"][-1] == "Utility" and "selection" not in r
    assert song.view.selected_track is song.tracks[0] and song.view.selected_device is mine


# --- W1.9 the browser index on Live's main thread ------------------------------------------------

class Item:
    def __init__(self, name, children=(), loadable=True, uri=None):
        self.name, self.children, self.is_loadable, self.is_folder = name, list(children), loadable, bool(children)
        self.uri = uri or "query:%s" % name.replace(" ", "%20")


class Ticks(Ctrl):
    """Live's tick: a scheduled step waits until run() is called, as on the main thread."""

    def __init__(self, browser):
        self.queue, self.browser, self.loaded = [], browser, []

    def application(self):
        import types
        return types.SimpleNamespace(browser=self.browser)

    def schedule_message(self, ticks, fn):
        self.queue.append(fn)

    def run(self, n=1):
        for _ in range(n):
            if self.queue:
                self.queue.pop(0)()


def big_browser():
    import types
    sounds = Item("Sounds", [Item("Bass", [Item("Basic Organ Bass.adv"), Item("Deep Sub.adv")], loadable=False),
                             Item("Keys", [Item("Organ Keys.adv")], loadable=False)], loadable=False)
    samples = Item("Samples", [Item("smp %d.wav" % k) for k in range(40)], loadable=False)
    return types.SimpleNamespace(sounds=sounds, samples=samples, audio_effects=Item("Audio Effects", [Item("EQ Eight")]),
                                 load_item=None)


def test_basic_organ_bass_is_found_in_sounds_by_its_name(song):
    ctrl = Ctrl()
    ctrl.application = lambda: __import__("types").SimpleNamespace(browser=big_browser())
    r = live.browser_find(song, {"name": "basic organ bass"}, ctrl)
    assert r["matches"] == [{"path": "app.browser.sounds.children.0.children.0", "name": "Basic Organ Bass.adv",
                             "loadable": True, "root": "sounds", "uri": "query:Basic%20Organ%20Bass.adv"}]
    assert r["complete"] is True


def test_the_index_builds_a_slice_per_tick_and_says_what_it_has_not_searched(song, monkeypatch):
    monkeypatch.setattr(live, "INDEX_SLICE_ITEMS", 5)
    ctrl = Ticks(big_browser())
    r = live.browser_find(song, {"contains": "smp", "limit": 100}, ctrl)
    assert r["complete"] is False and r["not_searched"] == ["sounds", "audio_effects", "samples"] and r["searched"] == 5
    assert len(ctrl.queue) == 1  # one slice ran now; the next waits for Live's tick
    live.browser_find(song, {"contains": "smp"}, ctrl)
    assert len(ctrl.queue) == 1  # a second ask does not start a second build
    ctrl.run(20)
    r = live.browser_find(song, {"contains": "smp", "limit": 100}, ctrl)
    assert r["complete"] is True and len(r["matches"]) == 40 and ctrl.queue == []


def test_the_index_waits_while_live_plays(song, monkeypatch):
    monkeypatch.setattr(live, "INDEX_SLICE_ITEMS", 2)
    ctrl = Ticks(big_browser())
    live.browser_find(song, {"contains": "organ"}, ctrl)
    song.is_playing = True
    ctrl.run(5)
    r = live.browser_find(song, {"contains": "organ"}, ctrl)
    assert r["searched"] == 2 and r["paused"].startswith("Live is playing")
    song.is_playing = False
    ctrl.run(40)
    assert live.browser_find(song, {"contains": "organ"}, ctrl)["complete"] is True


def test_a_stalled_build_is_started_again(song, monkeypatch):
    monkeypatch.setattr(live, "INDEX_SLICE_ITEMS", 2)
    clock = [100.0]
    monkeypatch.setattr(live, "_clock", lambda: clock[0])
    ctrl = Ticks(big_browser())
    live.browser_find(song, {"contains": "organ"}, ctrl)
    ctrl.queue.clear()  # Live dropped the tick
    clock[0] += live.INDEX_STALL_S + 1
    live.browser_find(song, {"contains": "organ"}, ctrl)
    assert len(ctrl.queue) == 1


def test_live_load_takes_a_uri_from_the_index(song):
    loaded = []
    browser = big_browser()
    browser.load_item = lambda it: loaded.append(it.name)
    ctrl = Ctrl()
    ctrl.application = lambda: __import__("types").SimpleNamespace(browser=browser)
    with pytest.raises(LookupError, match="no indexed browser item with uri 'query:Deep%20Sub.adv'"):
        live.load(song, {"track": "BASS MID", "item": "query:Deep%20Sub.adv"}, ctrl)
    live.browser_find(song, {"contains": "sub"}, ctrl)
    assert live.load(song, {"track": "BASS MID", "item": "query:Deep%20Sub.adv"}, ctrl)["loaded"] == "Deep Sub.adv"
    assert live.load(song, {"track": "BASS MID", "item": "Basic Organ Bass"}, ctrl)["loaded"] == "Basic Organ Bass.adv"


def test_browser_find_runs_on_the_main_thread_and_so_do_routing_reads():
    from handlers import dispatch
    for name in ("browser_find", "get_track_routing", "get_input_routing", "get_project_overview"):
        assert dispatch.is_modifying(name), name
    assert dispatch.timeout("get_project_overview") == 60.0


def test_live_browser_find_asks_again_until_the_roots_are_searched(song, monkeypatch):
    import time
    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(live, "INDEX_SLICE_ITEMS", 5)
    ctrl = Ticks(big_browser())
    call, conn = tools_on(song, ctrl)
    orig = conn.send_command

    def send(name, params=None, timeout=None):  # a tick of Live between two asks
        ctrl.run(2)
        return orig(name, params, timeout)
    conn.send_command = send
    r = call("live_browser_find", contains="smp", limit=50)
    assert r["complete"] is True and len(r["matches"]) == 40 and len(conn.sent) > 1


def test_a_raw_create_after_a_group_says_it_landed_outside(song):
    group = Track("🥁 DRUMS")
    group.is_foldable = True
    kick = Track("KICK", audio=True)
    kick.is_grouped, kick.group_track = True, group
    song.tracks[1:1] = [group, kick]
    r = lom.lom_call(song, {"path": "create_audio_track", "args": [3]}, Ctrl())
    assert "outside '🥁 DRUMS'" in r["warning"] and 'in_group="🥁 DRUMS"' in r["warning"]
    assert "warning" not in lom.lom_call(song, {"path": "create_audio_track", "args": [2]}, Ctrl())  # before KICK: inside
    assert "warning" not in lom.lom_call(song, {"path": "create_midi_track", "args": [0]}, Ctrl())
