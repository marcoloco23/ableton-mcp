"""The gate every command passes (29.11.2026): no default indices, the safety policy, one writer at a time, one undo
step per write, MCP tool names as commands, and a dropped command answered at once."""
import json

import pytest

from fake_live import demo_song, Ctrl
from handlers import dispatch, legacy, policy


class Untouchable(object):
    """A Song that must not be reached: the error has to come first (the undo step around a write aside)."""

    def begin_undo_step(self):
        pass

    end_undo_step = begin_undo_step

    def __getattr__(self, name):
        raise AssertionError("Live was touched (%s) before the missing index was reported" % name)


# Every command that defaulted an index to 0 before W0.2 (in __init__.py, dispatch.py and its registry).
INDEXED = [
    "get_track_info", "get_device_parameters", "get_audio_clip_info", "analyze_audio_clip", "get_clip_notes",
    "get_arrangement_clips", "get_chain_devices", "get_chain_device_parameters", "get_macro_values",
    "get_notes_from_clip", "set_track_name", "create_clip", "add_notes_to_clip", "set_clip_name", "fire_clip",
    "stop_clip", "load_instrument_or_effect", "load_browser_item", "arm_track", "disarm_track", "delete_scene",
    "duplicate_scene", "trigger_scene", "set_scene_name", "set_track_color", "set_device_parameter",
    "set_chain_device_parameter", "delete_device", "delete_chain_device", "set_clip_color", "quantize_clip",
    "transpose_clip", "duplicate_clip", "set_track_volume", "set_track_pan", "set_track_mute", "set_track_solo",
    "load_audio_sample", "set_warp_mode", "set_clip_warp", "crop_clip", "reverse_clip", "set_clip_loop_points",
    "set_clip_start_marker", "set_clip_end_marker", "set_track_send", "copy_clip_to_arrangement",
    "create_automation", "clear_automation", "delete_clip", "set_macro_value", "capture_midi", "apply_groove",
    "freeze_track", "unfreeze_track", "export_track_audio", "delete_track", "duplicate_track", "set_track_arm",
    "set_return_track_name", "load_on_return_track",
    "get_track_routing", "set_track_routing", "fire_clip_slot", "get_input_routing", "set_input_routing",
    "move_device", "inspect_arrangement_clip", "delete_arrangement_clip", "set_clip_gain", "set_clip_source_bpm",
    "set_clip_pitch", "copy_arrangement_to_session", "relocate_track", "create_arrangement_automation",
]


@pytest.mark.parametrize("name", INDEXED)
def test_a_legacy_command_without_its_index_is_an_error_naming_it_and_never_reaches_live(name):
    """08.09: an empty-params probe defaulted to track 0, fired an empty slot and killed the KICK's playback."""
    with pytest.raises(ValueError, match=r"_index is required|_track is required|source_index is required"):
        dispatch.execute(name, {}, Untouchable(), None, gated=True)


def test_the_master_needs_no_track_index():
    assert legacy.track_index({"track_type": "master"}) == 0
    with pytest.raises(ValueError, match="track_index is required"):
        legacy.track_index({"track_type": "return"})


def test_every_command_says_what_it_changes():
    """A command nobody classified would count as an edit; this keeps the table complete."""
    reg, legacy_reg = dispatch._get_registry(), legacy.registry()
    lom_ops = ("lom_get", "lom_set", "lom_call", "lom_set_param", "lom_batch")
    missing = [n for n in reg if n not in dispatch._CATEGORY and n not in legacy_reg and n not in lom_ops]
    assert missing == []


# --- the safety policy ---------------------------------------------------------------------------

def write(path, data):
    path.write_text(data if isinstance(data, str) else json.dumps(data))


WRITES = [("live_set", {"changes": [{"target": "PAD / STAB / volume", "value": "-6 dB"}]}),
          ("live_tracks", {"action": "delete", "track": "PAD / STAB"}),
          ("live_transport", {"play": True}), ("fire_clip", {"track_index": 0, "clip_index": 0}),
          ("lom_call", {"path": "start_playing"}), ("lom_set", {"path": "tracks[KICK].mute", "value": 1}),
          ("live_batch", {"jobs": [{"do": "live_scenes", "action": "fire", "scene": 1}]}),
          ("live_undo", {}), ("start_playback", {}), ("delete_track", {"track_index": 3})]
READS = [("live_overview", {}), ("lom_get", {"path": "tracks.name"}), ("live_scenes", {}),
         ("lom_call", {"path": "tracks[PAD].clip_slots.0.clip.get_notes_extended"}), ("get_session_info", {}),
         ("live_meters", {"action": "start", "bars": "49-64", "follow": True}), ("script_info", {}),
         ("live_locators", {})]


@pytest.mark.parametrize("name,p", WRITES)
def test_hands_off_refuses_every_write(_safety_file_in_tmp, name, p):
    write(_safety_file_in_tmp, {"read_only": True, "allow": {"delete": True}})
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.gate(name, p, "c1")


@pytest.mark.parametrize("name,p", READS)
def test_hands_off_lets_every_read_through(_safety_file_in_tmp, name, p):
    write(_safety_file_in_tmp, {"read_only": True})
    assert dispatch.gate(name, p, "c1")[0] == name


def test_every_registered_write_is_refused_in_hands_off(_safety_file_in_tmp):
    write(_safety_file_in_tmp, {"read_only": True})
    for name in dispatch._get_registry():
        if dispatch.categories(name, {"action": "delete", "op": "x"}):
            with pytest.raises(policy.Refused):
                dispatch.gate(name, {"action": "delete"}, "c1")


@pytest.mark.parametrize("text", ["{not json", '{"read_only": "yes"}', '{"allow": {"deletes": true}}', "[1]",
                                  '{"deny_commands": "automate"}'])
def test_a_broken_safety_file_refuses_every_write_and_still_reads(_safety_file_in_tmp, text):
    write(_safety_file_in_tmp, text)
    with pytest.raises(policy.Refused, match="broken"):
        dispatch.gate("live_set", WRITES[0][1], "c1")
    assert dispatch.gate("live_overview", {}, "c1")[0] == "live_overview"


def test_without_a_file_deleting_is_off_and_the_rest_is_on():
    with pytest.raises(policy.Refused, match="no safety file, and deleting is off"):
        dispatch.gate("live_clips", {"action": "delete", "bars": "49-52", "track": "PAD"}, "c1")
    with pytest.raises(policy.Refused, match="delete"):
        dispatch.gate("lom_call", {"path": "tracks[BASS MID].delete_device", "args": [2]}, "c1")
    assert dispatch.gate("live_clips", {"action": "duplicate", "bars": "49-52"}, "c1")[0] == "live_clips"


def test_allow_and_deny_commands(_safety_file_in_tmp):
    write(_safety_file_in_tmp, {"allow": {"delete": True, "playback": False}, "deny_commands": ["record_arrangement"]})
    assert dispatch.gate("live_tracks", {"action": "delete", "track": "X"}, "c1")[0] == "live_tracks"
    with pytest.raises(policy.Refused, match="allow.playback is false"):
        dispatch.gate("lom_batch", {"ops": [{"op": "get", "path": "tempo"}, {"op": "call", "path": "start_playing"}]},
                      "c1")
    with pytest.raises(policy.Refused, match="deny_commands"):
        dispatch.gate("record_arrangement", {"plan": []}, "c1")


@pytest.mark.parametrize("name,p,want", [
    ("lom_call", {"path": "tracks[A].clip_slots.0.fire"}, {"playback"}),
    ("lom_call", {"path": "tracks[A].delete_device"}, {"delete"}),
    ("lom_call", {"path": "create_midi_track"}, {"structure"}),
    ("lom_call", {"path": "undo"}, {"undo"}),
    ("lom_call", {"path": "set_or_delete_cue"}, {"structure", "delete"}),
    ("lom_call", {"path": "tracks[A].clip_slots.0.clip.get_notes_extended"}, set()),
    ("lom_set", {"path": "tracks[A].mixer_device.volume", "value": "-6 dB"}, {"mixer"}),
    ("lom_set", {"path": "tracks[A].output_routing_type", "value": "Master"}, {"routing"}),
    ("lom_set", {"path": "record_mode", "value": 1}, {"record"}),
    ("lom_set", {"path": "tracks[A].devices[EQ Eight].parameters.1", "value": "100 Hz"}, {"edit"}),
    ("lom_set", {"path": "tracks[A].name", "value": "B"}, {"edit"}),
    ("live_set", {"changes": [{"target": "A / send B", "value": "-12 dB"}, {"target": "A / arm", "value": "on"}]},
     {"mixer", "record"}),
    ("live_transport", {"tempo": 124}, {"edit"}),
    ("live_transport", {}, set()),
    ("live_scenes", {"action": "fire", "scene": 2}, {"playback"}),
    ("no_such_command", {}, {"edit"}),
])
def test_lom_and_live_commands_are_classified_by_what_they_reach(name, p, want):
    """Critique B: lom_call reaches start_playing, delete_track, create_midi_track: one category per command
    cannot hold, so the attribute or method decides."""
    assert dispatch.categories(name, p) == want


def test_until_live_restarts_the_old_init_calls_execute_and_the_policy_still_holds(_safety_file_in_tmp):
    """deploy.sh hot-reloads the handlers; the __init__.py Live runs stays the old one until a restart."""
    song = demo_song()
    with pytest.raises(policy.Refused, match="deleting is off"):
        dispatch.execute("live_tracks", {"action": "delete", "track": "PAD / STAB"}, song, Ctrl())
    write(_safety_file_in_tmp, {"read_only": True})
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.execute("live_set", {"changes": [{"target": "PAD / STAB / mute", "value": "on"}]}, song, Ctrl())
    assert not song.tracks[3].mute and dispatch.execute("live_overview", {}, song, Ctrl())


# --- one writer at a time ----------------------------------------------------------------------

def test_a_second_connection_cannot_write_while_the_first_holds_the_lease_but_can_read(monkeypatch):
    ctrl = Ctrl()
    vol = WRITES[0][1]
    dispatch.gate("live_set", vol, "c1", ctrl)
    with pytest.raises(policy.Refused, match=r"Live is busy.*\(c1\).*live_set"):
        dispatch.gate("live_set", vol, "c2", ctrl)
    assert dispatch.gate("live_overview", {}, "c2", ctrl)[0] == "live_overview"
    dispatch.gate("live_set", vol, "c1", ctrl)  # the holder goes on writing
    now = policy.time.time()
    monkeypatch.setattr(policy.time, "time", lambda: now + policy.LEASE_IDLE_S + 1)
    dispatch.gate("live_set", vol, "c2", ctrl)  # idle long enough: c2 takes it
    assert policy.lease_view(ctrl)["holder"] == "c2"


def test_a_closed_connection_gives_the_lease_back_unless_its_job_still_runs():
    ctrl, vol = Ctrl(), WRITES[0][1]
    dispatch.gate("live_set", vol, "c1", ctrl)
    dispatch.release("c1", ctrl)
    dispatch.gate("live_set", vol, "c2", ctrl)
    dispatch._AUTOMATE.update({"state": "running"})
    try:
        with pytest.raises(policy.Refused, match="automate pass is still running"):
            dispatch.gate("live_set", vol, "c1", ctrl)
        dispatch.release("c2", ctrl)  # gone, but its pass runs on: still held
        with pytest.raises(policy.Refused, match="when that job ends"):
            dispatch.gate("live_set", vol, "c3", ctrl)
    finally:
        dispatch._AUTOMATE.clear()
        dispatch._AUTOMATE["state"] = "idle"
    dispatch.gate("live_set", vol, "c3", ctrl)  # the pass ended


def test_the_lease_idle_time_comes_from_the_safety_file(_safety_file_in_tmp, monkeypatch):
    write(_safety_file_in_tmp, {"lease_idle_s": 5})
    ctrl, vol = Ctrl(), WRITES[0][1]
    now = policy.time.time()
    dispatch.gate("live_set", vol, "c1", ctrl)
    monkeypatch.setattr(policy.time, "time", lambda: now + 6)
    dispatch.gate("live_set", vol, "c2", ctrl)


# --- hands-off switch ----------------------------------------------------------------------------

def test_hands_off_on_locks_out_writes_and_off_lets_them_in(_safety_file_in_tmp):
    write(_safety_file_in_tmp, {"allow": {"delete": True}, "deny_commands": ["record_arrangement"]})
    r = dispatch.run("hands_off", {"on": True}, demo_song(), Ctrl())
    assert r["result"]["hands_off"] is True
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.gate("live_set", WRITES[0][1], "c1")
    kept = json.loads(_safety_file_in_tmp.read_text())
    assert kept["allow"] == {"delete": True} and kept["deny_commands"] == ["record_arrangement"]
    policy.set_read_only(False)  # Marc lifts it (ableton-cli.py hands-off off), not a connection
    assert dispatch.gate("live_set", WRITES[0][1], "c1")[0] == "live_set"


def test_no_connection_can_lift_hands_off(_safety_file_in_tmp):
    """29.11.2026 review: hands_off is a read for the gate, so any connection could lift Marc's hands-off."""
    dispatch.run("hands_off", {"on": True}, demo_song(), Ctrl())
    with pytest.raises(policy.Refused, match="lifted by Marc"):
        dispatch.run("hands_off", {"on": False}, demo_song(), Ctrl())
    assert json.loads(_safety_file_in_tmp.read_text())["read_only"] is True
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.gate("live_set", WRITES[0][1], "c1")


def test_the_cli_lifts_hands_off_by_writing_the_file(_safety_file_in_tmp, capsys):
    import importlib.util
    import os
    spec = importlib.util.spec_from_file_location("ableton_cli", os.path.join(os.path.dirname(__file__), "..",
                                                                              "ableton-cli.py"))
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    assert cli.hands_off(True) == 0 and json.loads(_safety_file_in_tmp.read_text())["read_only"] is True
    assert cli.hands_off(False) == 0 and json.loads(_safety_file_in_tmp.read_text())["read_only"] is False
    assert "Hands-off is off" in capsys.readouterr().out


def test_hands_off_passes_its_own_gate_and_never_overwrites_a_broken_file(_safety_file_in_tmp):
    assert dispatch.gate("hands_off", {"on": True}, "c1")[0] == "hands_off"
    write(_safety_file_in_tmp, "{broken")
    with pytest.raises(policy.Refused, match="broken"):
        dispatch.run("hands_off", {"on": True}, demo_song(), Ctrl())
    assert _safety_file_in_tmp.read_text() == "{broken"


def test_hands_off_creates_the_file_and_its_folder(tmp_path, monkeypatch):
    path = tmp_path / "deep" / "safety.json"
    monkeypatch.setenv("ABLETON_MCP_SAFETY_CONFIG", str(path))
    dispatch.run("hands_off", {"on": "on"}, demo_song(), Ctrl())
    assert json.loads(path.read_text()) == {"read_only": True}


# --- one undo step per write ---------------------------------------------------------------------

def test_a_write_is_one_undo_step_and_a_read_is_none():
    song = demo_song()
    r = dispatch.run("live_set", {"changes": [{"target": "PAD / STAB / mute", "value": "on"},
                                              {"target": "PAD / STAB / pan", "value": "C"}]}, song, Ctrl())
    assert r["status"] == "success" and song.steps == ["begin", "end"] and "Cmd+Z" in r["undo"]
    r = dispatch.run("live_overview", {}, song, Ctrl())
    assert song.steps == ["begin", "end"] and "undo" not in r


def test_transport_is_not_wrapped_it_is_not_in_lives_undo():
    song, ctrl = demo_song(), Ctrl()
    r = dispatch.run("live_transport", {"play": True}, song, ctrl)
    assert song.is_playing and not hasattr(song, "steps") and "undo" not in r
    assert not dispatch._journal(ctrl)["undo"]  # live_undo will not name it


def test_the_undo_step_is_closed_when_the_command_fails():
    song = demo_song()
    r = dispatch.run("live_tracks", {"action": "rename", "track": "PAD / STAB"}, song, Ctrl())
    assert r["status"] == "error" and song.steps == ["begin", "end"]


def test_commands_with_their_own_undo_are_not_wrapped_again():
    song = demo_song()
    dispatch.run("live_batch", {"jobs": [{"do": "live_set", "changes": [{"target": "PAD / STAB / mute",
                                                                          "value": "on"}]}]}, song, Ctrl())
    assert song.steps == ["begin", "end"]
    song.history.append((lambda: None, lambda: None))
    assert dispatch.run("lom_call", {"path": "undo"}, song, Ctrl())["status"] == "success"
    assert song.steps == ["begin", "end"] and not song.history  # an undo inside an undo step: never


def test_live_undo_takes_back_steps_and_names_the_tools_last_ones():
    song, ctrl = demo_song(), Ctrl()
    dispatch.run("live_set", {"changes": [{"target": "PAD / STAB / mute", "value": "on"}]}, song, ctrl)
    pad = song.tracks[3]
    song.history.append((lambda: setattr(pad, "mute", False), lambda: setattr(pad, "mute", True)))  # Live's entry
    r = dispatch.run("live_undo", {}, song, ctrl)["result"]
    assert r["undone"] == 1 and not pad.mute and r["tool_steps"][0].startswith("live_set at ") and r["can_redo"]
    r = dispatch.run("live_redo", {}, song, ctrl)["result"]
    assert r["redone"] == 1 and pad.mute
    r = dispatch.run("live_undo", {"n": 3, "marcs": True}, song, ctrl)["result"]
    assert r["undone"] == 1 and "only 1 step" in r["short"]
    with pytest.raises(ValueError, match="1 to 50"):
        dispatch.execute("live_undo", {"n": 0}, song, ctrl)


# --- MCP tool names as commands ------------------------------------------------------------------

def test_mcp_tool_names_resolve_to_their_commands():
    assert dispatch.resolve("live_browser_find", {"name": "Utility"}) == ("browser_find", {"name": "Utility"})
    assert dispatch.resolve("live_simpler", {"simpler": "KICK / Simpler", "start_ms": 5}) == (
        "simpler_region", {"target": "KICK / Simpler", "start_ms": 5})
    assert dispatch.resolve("live_automate_status", {})[0] == "automate_status"
    assert dispatch.resolve("live_automate", {"lanes": [], "saved": False})[0] == "automate"
    assert dispatch.resolve("live_lom", {"op": "get", "path": "tempo"}) == ("lom_get", {"path": "tempo"})
    assert dispatch.resolve("live_reload_handlers", {})[0] == "reload_handlers"
    for name in ("live_overview", "live_set", "live_meters", "live_scenes", "live_undo"):
        assert dispatch.resolve(name, {})[0] == name


def test_server_side_tools_say_where_they_run():
    for name, where in (("live_save", "osascript"), ("live_automation", "saved .als"), ("live_memory", "macOS"),
                        ("live_device_guide", "docs/devices")):
        with pytest.raises(ValueError, match=where):
            dispatch.resolve(name, {})
    with pytest.raises(ValueError, match="saved=True"):
        dispatch.resolve("live_automate", {"lanes": [], "saved": True})


def test_an_unknown_command_names_the_nearest():
    with pytest.raises(ValueError, match=r"Unknown command: live_browse_find\. Nearest: 'live_browser_find' "
                                         r"\(= browser_find\)"):
        dispatch.gate("live_browse_find", {}, "c1")
    r = dispatch.run("live_overveiw", {}, demo_song(), Ctrl())
    assert r["status"] == "error" and "'live_overview'" in r["message"]


# --- a command's own deadline ----------------------------------------------------------------------

class Dropping(object):
    """The pump drops what it is given: past its deadline, behind a long job."""

    def schedule_message(self, delay, task):
        assert task.deadline == dispatch.timeout(task.label) - 1
        task.dropped(task.deadline + 0.5)


class Late(object):
    """The task comes on Live's own tick, late: the pump never saw it."""

    def __init__(self, monkeypatch):
        self.monkeypatch = monkeypatch

    def schedule_message(self, delay, task):
        now = dispatch.time.time()
        self.monkeypatch.setattr(dispatch.time, "time", lambda: now + 61)
        task()


def test_a_dropped_command_answers_at_once_and_says_behind_what():
    dispatch._RECENT.append(("live_batch", dispatch.time.time() - 1, dispatch.time.time() + 50))
    r = dispatch.run("live_overview", {}, demo_song(), Dropping())
    assert r["status"] == "error" and "live_overview was dropped unrun after 59.5 s behind live_batch" in r["message"]


def test_a_command_that_comes_too_late_on_lives_tick_is_not_run(monkeypatch):
    song = demo_song()
    r = dispatch.run("live_set", {"changes": [{"target": "PAD / STAB / mute", "value": "on"}]}, song, Late(monkeypatch))
    assert r["status"] == "error" and "dropped unrun" in r["message"] and not song.tracks[3].mute


# --- the handshake -----------------------------------------------------------------------------------

def test_script_info_reports_the_loaded_build_and_what_runs():
    class App(object):
        get_major_version, get_minor_version, get_bugfix_version = (lambda s: 12), (lambda s: 4), (lambda s: 16)

    class C(Ctrl):
        build_id = "2026-11-29.w0"

        def application(self):
            return App()

    r = dispatch.run("script_info", {}, demo_song(), C())["result"]
    assert r["build_id"] == "2026-11-29.w0" and r["live_version"] == "12.4.16"
    assert "live_undo" in r["commands"] and "fire_clip" in r["commands"] and r["aliases"]["live_simpler"] == "simpler_region"
    assert len(r["handlers_hash"]) == 12 and r["policy"]["allow"]["delete"] is False
    # the server's client takes its waits from this table (B's handshake contract): long jobs 60 s, the rest 10 s
    from MCP_Server.client import script_wait
    assert [script_wait(r, c) for c in ("live_overview", "live_scenes", "live_warp", "live_set")] == [60, 60, 60, 10]
    old = dispatch.run("script_info", {}, demo_song(), Ctrl())["result"]
    assert old["build_id"].startswith("none") and old["live_version"] is None


# --- integration seams (29.11.2026: Wave 1 arguments the gate did not know) ----------------------------

@pytest.mark.parametrize("p, want", [
    ({"back_to_arrangement": True}, {"playback"}), ({"locator": "DROP 2"}, {"playback"}),
    ({"scale": "Minor", "root": "F"}, {"edit"}), ({"launch_quantization": "1 Bar"}, {"edit"}),
    ({"groove_amount": "40 %"}, {"edit"}), ({"punch_in": True}, {"record"}), ({"count_in": "1 Bar"}, {"record"}),
    ({}, set())])
def test_every_transport_argument_is_a_write(p, want):
    assert dispatch.categories("live_transport", p) == want


@pytest.mark.parametrize("p, want", [
    ({"action": "to_arrangement", "scene": "A", "bars": "1-8", "clear": True}, {"edit", "delete"}),
    ({"action": "duplicate", "bars": "1-8", "to_bar": 9, "overwrite": True}, {"edit", "delete"}),
    ({"action": "set", "bars": "1", "clip": {"gain": "-3 dB"}}, {"edit"}), ({"action": "delete"}, {"delete"})])
def test_clips_that_take_clips_away_need_delete(p, want):
    assert dispatch.categories("live_clips", p) == want


def test_back_to_arrangement_is_refused_in_hands_off(_safety_file_in_tmp):
    write(_safety_file_in_tmp, {"read_only": True})
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.gate("live_transport", {"back_to_arrangement": True}, "c1")
    with pytest.raises(policy.Refused, match="hands-off"):
        dispatch.gate("live_handback", {}, "c1")
    assert dispatch.gate("live_focus", {}, "c1")[0] == "live_focus"
    assert dispatch.gate("live_heard", {"bars": "1-4"}, "c1")[0] == "live_heard"


# --- 29.11.2026 review: the undo journal follows Live's own history ----------------------------------

def test_live_undo_with_no_tool_step_left_refuses_and_leaves_marcs_step(_safety_file_in_tmp):
    song, ctrl = demo_song(), Ctrl()
    pad = song.tracks[3]
    song.history.append((lambda: setattr(pad, "mute", True), lambda: setattr(pad, "mute", False)))  # Marc's edit
    r = dispatch.run("live_undo", {}, song, ctrl)
    assert r["status"] == "error" and "Marc's own" in r["message"] and len(song.history) == 1
    r = dispatch.run("live_undo", {"marcs": True}, song, ctrl)
    assert r["status"] == "success" and r["result"]["undone"] == 1 and not song.history


def test_live_undo_refuses_when_the_top_tool_step_failed():
    song, ctrl = demo_song(), Ctrl()
    dispatch.run("live_tracks", {"action": "rename", "track": "PAD / STAB"}, song, ctrl)  # fails: no step in Live
    song.history.append((lambda: None, lambda: None))
    r = dispatch.run("live_undo", {}, song, ctrl)
    assert r["status"] == "error" and "failed" in r["message"] and song.history


def test_live_batch_is_journalled_so_live_undo_names_it():
    song, ctrl = demo_song(), Ctrl()
    dispatch.run("live_batch", {"jobs": [{"do": "live_set", "changes": [{"target": "PAD / STAB / mute",
                                                                          "value": "on"}]}]}, song, ctrl)
    assert [e["command"] for e in dispatch._journal(ctrl)["undo"]] == ["live_batch"]
    song.history.append((lambda: None, lambda: None))
    r = dispatch.run("live_undo", {}, song, ctrl)["result"]
    assert r["tool_steps"][0].startswith("live_batch at ")


@pytest.mark.parametrize("path", ["view.selected_track", "song.view.selected_scene", "view.detail_clip"])
def test_a_selection_is_not_wrapped_or_journalled_live_keeps_no_undo_for_it(path):
    song, ctrl = demo_song(), Ctrl()
    entry = dispatch._get_registry()["lom_set"]
    assert not dispatch._wraps_undo("lom_set", {"path": path, "value": 1}, entry)
    assert dispatch._wraps_undo("lom_set", {"path": "tracks.0.name", "value": "X"}, entry)


# --- 29.11.2026 review: the lease is kept by the holder's reads ---------------------------------------

def test_the_holders_reads_keep_the_lease_through_a_long_take(monkeypatch):
    """A 16-bar take at 132 BPM sleeps 31 s and then reads: another connection must not take the lease meanwhile."""
    ctrl, vol = Ctrl(), WRITES[0][1]
    now = [policy.time.time()]
    monkeypatch.setattr(policy.time, "time", lambda: now[0])
    dispatch.gate("live_set", vol, "c1", ctrl)
    for _ in range(4):  # 40 s, a read every 10 s
        now[0] += 10
        dispatch.gate("lom_get", {"path": "is_playing"}, "c1", ctrl)
    with pytest.raises(policy.Refused, match="Live is busy"):
        dispatch.gate("live_set", vol, "c2", ctrl)
    dispatch.gate("lom_get", {"path": "is_playing"}, "c2", ctrl)  # another's read keeps nothing
    now[0] += policy.LEASE_IDLE_S + 1
    dispatch.gate("live_set", vol, "c2", ctrl)


# --- 29.11.2026 review: a connection deletes the tracks it made, with deleting off --------------------

def _socket_run(name, p, song, ctrl, client):
    name, p = dispatch.gate(name, p, client, ctrl)
    return dispatch.run(name, p, song, ctrl, client)


def test_a_connection_deletes_its_own_rec_track_with_no_safety_file():
    song, ctrl = demo_song(), Ctrl()
    n = len(song.tracks)
    assert _socket_run("lom_call", {"path": "create_audio_track", "args": [n]}, song, ctrl, "c1")["status"] == "success"
    _socket_run("lom_set", {"path": "tracks.%d.name" % n, "value": "REC KICK"}, song, ctrl, "c1")
    with pytest.raises(policy.Refused, match="deleting is off"):  # not c2's to delete
        dispatch.gate("lom_call", {"path": "delete_track", "args": [n]}, "c2", ctrl)
    r = _socket_run("lom_call", {"path": "delete_track", "args": [n]}, song, ctrl, "c1")
    assert r["status"] == "success" and len(song.tracks) == n and "REC KICK" not in [t.name for t in song.tracks]
    assert dispatch._owned(ctrl, "c1") == []


def test_a_connection_still_cannot_delete_a_track_it_did_not_make():
    song, ctrl = demo_song(), Ctrl()
    n = len(song.tracks)
    _socket_run("lom_call", {"path": "create_audio_track", "args": [n]}, song, ctrl, "c1")
    r = _socket_run("lom_call", {"path": "delete_track", "args": [0]}, song, ctrl, "c1")  # Marc's
    assert r["status"] == "error" and "deleting is off" in r["message"] and len(song.tracks) == n + 1
    dispatch.release("c1", ctrl)  # the claim goes with the connection
    with pytest.raises(policy.Refused, match="deleting is off"):
        dispatch.gate("lom_call", {"path": "delete_track", "args": [n]}, "c1", ctrl)


def test_record_many_with_no_safety_file_ends_with_no_rec_track():
    """The integration seam: record_many's own clean-up, through the gate, with deleting off."""
    song, ctrl = demo_song(), Ctrl()
    before = [t.name for t in song.tracks]
    n = len(song.tracks)
    for k, src in enumerate(("KICK", "PAD")):
        _socket_run("lom_call", {"path": "create_audio_track", "args": [n + k]}, song, ctrl, "c1")
        _socket_run("lom_set", {"path": "tracks.%d.name" % (n + k), "value": "REC " + src}, song, ctrl, "c1")
    for i in (n + 1, n):  # _put_back: from the last one
        assert _socket_run("lom_call", {"path": "delete_track", "args": [i]}, song, ctrl, "c1")["status"] == "success"
    assert [t.name for t in song.tracks] == before


def test_script_info_says_a_connection_may_delete_what_it_made():
    assert dispatch.execute("script_info", {}, demo_song(), Ctrl())["owned_deletes"] is True


def test_a_batch_of_reads_is_a_read_and_leaves_the_lease_alone():
    """29.11.2026: `dj produce checklist` (one lom_batch of gets and live_overview) was refused "Live is busy"
    while the MCP server held the lease: an all-read batch counted as an edit."""
    reads = {"ops": [{"op": "get", "path": "tempo"}, {"op": "live_overview", "response_format": "detailed"},
                     {"op": "get", "path": "tracks", "fields": ["name"]}]}
    assert dispatch.categories("lom_batch", reads) == set()
    assert dispatch.categories("lom_batch", {"ops": []}) == {"edit"}
    assert dispatch.categories("lom_batch", {"ops": [{"op": "get", "path": "tempo"},
                                                    {"op": "set", "path": "tempo", "value": 130}]}) == {"edit"}
    dispatch.gate("live_set", {"changes": [{"target": "tempo", "value": 130}]}, "c1")   # c1 holds the lease
    assert dispatch.gate("lom_batch", reads, "c2")[0] == "lom_batch"                     # c2 still reads


def test_a_lease_refusal_is_waited_out_and_other_errors_are_not(monkeypatch):
    """29.11.2026: CLIs died on "holds the write lease" though it frees in 30 s; the refusal means nothing was done."""
    from MCP_Server import connection as C
    conn = C.AbletonConnection.__new__(C.AbletonConnection)
    calls = []

    def once(name, params=None, timeout=None):
        calls.append(name)
        if len(calls) < 3:
            raise C.AbletonError("Refused: Live is busy. Another connection (c2) holds the write lease: x")
        return {"ok": True}
    monkeypatch.setattr(conn, "_send_once", once, raising=False)
    monkeypatch.setattr(C, "LEASE_RETRY_S", 0.0)
    assert conn.send_command("lom_get", {"path": "tempo"}) == {"ok": True} and len(calls) == 3

    def boom(name, params=None, timeout=None):
        raise C.AbletonError("no track 'X'")
    monkeypatch.setattr(conn, "_send_once", boom, raising=False)
    with pytest.raises(C.AbletonError, match="no track"):
        conn.send_command("lom_get", {"path": "tracks[X]"})
