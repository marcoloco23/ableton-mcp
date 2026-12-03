"""The index-addressed commands that __init__.py used to hard-wire, as registry entries (W0.4, 29.11.2026).

They lived in __init__.py's _process_command and _dispatch_modifying, ahead of dispatch: so no policy gate, undo
step or timeout in dispatch reached them, and every fix to them waited for a Live restart. Here they hot-reload
and pass the same gate as every other command.

No index defaults (W0.2): a missing track_index, clip_index, device_index ... is an error naming it. On 08.09 an
empty-params probe defaulted to track 0, fired an empty slot and killed the KICK's arrangement playback. Only
track_type "master" may leave track_index out (there is one master).

category: what the command would change (policy.CATEGORIES), None for a read. modifying: runs on Live's main thread.
"""

from __future__ import absolute_import, print_function, unicode_literals

from . import session, tracks, clips, mixer, devices, browser, scenes, arrangement, audio, midi, automation


def need(p, name):
    """p[name], or an error saying it is required: never a default index."""
    if p.get(name) is None:
        raise ValueError("%s is required" % name)
    return p[name]


def track_index(p):
    if p.get("track_index") is None and p.get("track_type") == "master":
        return 0  # ignored for the master
    return need(p, "track_index")


def _tt(p):
    return p.get("track_type", "track")


def _e(handler, category=None, modifying=None, undo=True):
    return {"handler": handler, "category": category,
            "modifying": category is not None if modifying is None else modifying, "undo": undo}


def registry():
    """Built fresh on every call, like dispatch's, so a reload is picked up."""
    T, C = track_index, (lambda p: need(p, "clip_index"))
    D = lambda p: need(p, "device_index")
    return {
        # ---- reads (on the socket thread, as before) ----
        "get_session_info": _e(lambda s, p, c: session.get_session_info(s, c)),
        "get_track_info": _e(lambda s, p, c: tracks.get_track_info(s, T(p), c)),
        "get_loop_info": _e(lambda s, p, c: session.get_loop_info(s, c)),
        "get_device_parameters": _e(lambda s, p, c: devices.get_device_parameters(s, T(p), D(p), _tt(p), c)),
        "get_audio_clip_info": _e(lambda s, p, c: audio.get_audio_clip_info(s, T(p), C(p), c)),
        "analyze_audio_clip": _e(lambda s, p, c: audio.analyze_audio_clip(s, T(p), C(p), c)),
        "get_clip_notes": _e(lambda s, p, c: midi.get_clip_notes(s, T(p), C(p), c)),
        "get_arrangement_clips": _e(lambda s, p, c: arrangement.get_arrangement_clips(s, T(p), c)),
        "get_chain_devices": _e(lambda s, p, c: devices.get_chain_devices(
            s, T(p), D(p), need(p, "chain_index"), _tt(p), c)),
        "get_chain_device_parameters": _e(lambda s, p, c: devices.get_chain_device_parameters(
            s, T(p), D(p), need(p, "chain_index"), need(p, "chain_device_index"), _tt(p), c)),
        "get_macro_values": _e(lambda s, p, c: devices.get_macro_values(s, T(p), D(p), c)),
        "get_browser_item": _e(lambda s, p, c: browser.get_browser_item(s, p.get("uri"), p.get("path"), c)),
        "get_browser_categories": _e(lambda s, p, c: browser.get_browser_categories(s, p.get("category_type", "all"), c)),
        "get_browser_items": _e(lambda s, p, c: browser.get_browser_items(
            s, p.get("path", ""), p.get("item_type", "all"), c)),
        "get_browser_tree": _e(lambda s, p, c: browser.get_browser_tree(s, p.get("category_type", "all"), c)),
        "get_browser_items_at_path": _e(lambda s, p, c: browser.get_browser_items_at_path(s, p.get("path", ""), c)),
        "debug_browser_introspect": _e(lambda s, p, c: browser.debug_browser_introspect(s, c)),
        "get_recording_status": _e(lambda s, p, c: session.get_recording_status(s, c)),
        "get_all_tracks_info": _e(lambda s, p, c: tracks.get_all_tracks_info(s, c)),
        "get_return_tracks_info": _e(lambda s, p, c: tracks.get_return_tracks_info(s, c)),
        "get_notes_from_clip": _e(lambda s, p, c: midi.get_notes_from_clip(s, T(p), C(p), c)),
        # ---- create_locator: steps on later ticks, waited for on the socket thread ----
        "create_locator": _e(create_locator, ("structure", "playback", "delete"), modifying=False, undo=False),
        # ---- writes, on the main thread ----
        "create_midi_track": _e(lambda s, p, c: tracks.create_midi_track(s, p.get("index", -1), c), "structure"),
        "create_audio_track": _e(lambda s, p, c: tracks.create_audio_track(s, p.get("index", -1), c), "structure"),
        "set_track_name": _e(lambda s, p, c: tracks.set_track_name(s, T(p), p.get("name", ""), c), "edit"),
        "create_clip": _e(lambda s, p, c: clips.create_clip(s, T(p), C(p), p.get("length", 4.0), c), "structure"),
        "add_notes_to_clip": _e(lambda s, p, c: clips.add_notes_to_clip(s, T(p), C(p), p.get("notes", []), c), "edit"),
        "set_clip_name": _e(lambda s, p, c: clips.set_clip_name(s, T(p), C(p), p.get("name", ""), c), "edit"),
        "set_tempo": _e(lambda s, p, c: session.set_tempo(s, p.get("tempo", 120.0), c), "edit"),
        "fire_clip": _e(lambda s, p, c: clips.fire_clip(s, T(p), C(p), c), "playback"),
        "stop_clip": _e(lambda s, p, c: clips.stop_clip(s, T(p), C(p), c), "playback"),
        "start_playback": _e(lambda s, p, c: session.start_playback(s, c), "playback"),
        "stop_playback": _e(lambda s, p, c: session.stop_playback(s, c), "playback"),
        "load_instrument_or_effect": _e(lambda s, p, c: browser.load_instrument_or_effect(
            s, T(p), p.get("uri", ""), track_type=_tt(p), ctrl=c), "structure"),  # keyword: positionally ctrl lands in track_type
        "load_browser_item": _e(lambda s, p, c: browser.load_browser_item(
            s, T(p), p.get("uri", p.get("item_uri", "")), track_type=_tt(p), ctrl=c), "structure"),
        "arm_track": _e(lambda s, p, c: tracks.arm_track(s, T(p), c), "record"),
        "disarm_track": _e(lambda s, p, c: tracks.disarm_track(s, T(p), c), "record"),
        "set_arrangement_overdub": _e(lambda s, p, c: session.set_arrangement_overdub(s, p.get("enabled", False), c),
                                      "record"),
        "start_arrangement_recording": _e(lambda s, p, c: session.start_arrangement_recording(s, c), "record"),
        "stop_arrangement_recording": _e(lambda s, p, c: session.stop_arrangement_recording(s, c), "record"),
        "set_loop_start": _e(lambda s, p, c: session.set_loop_start(s, p.get("position", 0.0), c), "edit"),
        "set_loop_end": _e(lambda s, p, c: session.set_loop_end(s, p.get("position", 4.0), c), "edit"),
        "set_loop_length": _e(lambda s, p, c: session.set_loop_length(s, p.get("length", 4.0), c), "edit"),
        "set_playback_position": _e(lambda s, p, c: session.set_playback_position(s, p.get("position", 0.0), c),
                                    "playback"),
        "create_scene": _e(lambda s, p, c: scenes.create_scene(s, p.get("index", -1), p.get("name", ""), c), "structure"),
        "delete_scene": _e(lambda s, p, c: scenes.delete_scene(s, need(p, "scene_index"), c), "delete"),
        "duplicate_scene": _e(lambda s, p, c: scenes.duplicate_scene(s, need(p, "scene_index"), c), "structure"),
        "trigger_scene": _e(lambda s, p, c: scenes.trigger_scene(s, need(p, "scene_index"), c), "playback"),
        "set_scene_name": _e(lambda s, p, c: scenes.set_scene_name(s, need(p, "scene_index"), p.get("name", ""), c),
                             "edit"),
        "set_track_color": _e(lambda s, p, c: tracks.set_track_color(s, T(p), p.get("color_index", 0), c), "edit"),
        "set_device_parameter": _e(lambda s, p, c: devices.set_device_parameter(
            s, T(p), D(p), need(p, "parameter_index"), p.get("value", 0.0), _tt(p), c), "edit"),
        "set_chain_device_parameter": _e(lambda s, p, c: devices.set_chain_device_parameter(
            s, T(p), D(p), need(p, "chain_index"), need(p, "chain_device_index"), need(p, "parameter_index"),
            p.get("value", 0.0), _tt(p), c), "edit"),
        "delete_device": _e(lambda s, p, c: devices.delete_device(s, T(p), D(p), _tt(p), c, p.get("expect")), "delete"),
        "delete_chain_device": _e(lambda s, p, c: devices.delete_chain_device(
            s, T(p), D(p), need(p, "chain_index"), need(p, "chain_device_index"), _tt(p), c, p.get("expect")), "delete"),
        "set_clip_color": _e(lambda s, p, c: clips.set_clip_color(s, T(p), C(p), p.get("color_index", 0), c), "edit"),
        "quantize_clip": _e(lambda s, p, c: midi.quantize_clip(s, T(p), C(p), p.get("quantize_to", 0.25), c), "edit"),
        "transpose_clip": _e(lambda s, p, c: midi.transpose_clip(s, T(p), C(p), p.get("semitones", 0), c), "edit"),
        "duplicate_clip": _e(lambda s, p, c: midi.duplicate_clip(
            s, need(p, "source_track"), need(p, "source_clip"), need(p, "dest_track"), need(p, "dest_clip"), c),
            "structure"),
        "group_tracks": _e(lambda s, p, c: tracks.group_tracks(s, need(p, "track_indices"), p.get("name", ""), c),
                           "structure"),
        "set_track_volume": _e(lambda s, p, c: mixer.set_track_volume(s, T(p), p.get("volume", 0.85), c), "mixer"),
        "set_track_pan": _e(lambda s, p, c: mixer.set_track_pan(s, T(p), p.get("pan", 0.0), c), "mixer"),
        "set_track_mute": _e(lambda s, p, c: mixer.set_track_mute(s, T(p), p.get("mute", False), c), "mixer"),
        "set_track_solo": _e(lambda s, p, c: mixer.set_track_solo(s, T(p), p.get("solo", False), c), "mixer"),
        "load_audio_sample": _e(lambda s, p, c: audio.load_audio_sample(
            s, T(p), C(p), p.get("file_path", ""), p.get("browser_uri", ""), c), "structure"),
        "set_warp_mode": _e(lambda s, p, c: audio.set_warp_mode(s, T(p), C(p), p.get("warp_mode", "beats"), c), "edit"),
        "set_clip_warp": _e(lambda s, p, c: audio.set_clip_warp(s, T(p), C(p), p.get("warping_enabled", True), c),
                            "edit"),
        "crop_clip": _e(lambda s, p, c: audio.crop_clip(s, T(p), C(p), c), "edit"),
        "reverse_clip": _e(lambda s, p, c: audio.reverse_clip(s, T(p), C(p), c), "edit"),
        "set_clip_loop_points": _e(lambda s, p, c: clips.set_clip_loop_points(
            s, T(p), C(p), p.get("loop_start", 0.0), p.get("loop_end", 4.0), c), "edit"),
        "set_clip_start_marker": _e(lambda s, p, c: clips.set_clip_start_marker(
            s, T(p), C(p), p.get("start_marker", 0.0), c), "edit"),
        "set_clip_end_marker": _e(lambda s, p, c: clips.set_clip_end_marker(
            s, T(p), C(p), p.get("end_marker", 4.0), c), "edit"),
        "set_track_send": _e(lambda s, p, c: mixer.set_track_send(
            s, T(p), need(p, "send_index"), p.get("value", 0.0), c), "mixer"),
        "copy_clip_to_arrangement": _e(lambda s, p, c: arrangement.copy_clip_to_arrangement(
            s, T(p), C(p), p.get("arrangement_time", 0.0), c), "structure"),
        "create_automation": _e(lambda s, p, c: automation.create_automation(
            s, T(p), p.get("parameter_name", ""), p.get("automation_points", []), c), "edit"),
        "clear_automation": _e(lambda s, p, c: automation.clear_automation(
            s, T(p), p.get("parameter_name", ""), p.get("start_time", 0.0), p.get("end_time", 4.0), c), "delete"),
        "delete_time": _e(lambda s, p, c: automation.delete_time(s, p.get("start_time", 0.0), p.get("end_time", 4.0), c),
                          "delete"),
        "duplicate_time": _e(lambda s, p, c: automation.duplicate_time(
            s, p.get("start_time", 0.0), p.get("end_time", 4.0), c), "structure"),
        "insert_silence": _e(lambda s, p, c: automation.insert_silence(s, p.get("position", 0.0), p.get("length", 4.0), c),
                             "structure"),
        "delete_clip": _e(lambda s, p, c: clips.delete_clip(s, T(p), C(p), c), "delete"),
        "set_metronome": _e(lambda s, p, c: session.set_metronome(s, p.get("enabled", False), c), "playback"),
        "tap_tempo": _e(lambda s, p, c: session.tap_tempo(s, c), "edit"),
        "set_macro_value": _e(lambda s, p, c: devices.set_macro_value(
            s, T(p), D(p), need(p, "macro_index"), p.get("value", 0.0), c), "edit"),
        "capture_midi": _e(lambda s, p, c: midi.capture_midi(s, T(p), C(p), c), "record"),
        "apply_groove": _e(lambda s, p, c: midi.apply_groove(s, T(p), C(p), p.get("groove_amount", 0.5), c), "edit"),
        "freeze_track": _e(lambda s, p, c: audio.freeze_track(s, T(p), c), "edit"),
        "unfreeze_track": _e(lambda s, p, c: audio.unfreeze_track(s, T(p), c), "edit"),
        "export_track_audio": _e(lambda s, p, c: audio.export_track_audio(
            s, T(p), p.get("output_path", ""), p.get("start_time", 0.0), p.get("end_time", 0.0), c), "edit"),
        "create_return_track": _e(lambda s, p, c: tracks.create_return_track(s, c), "structure"),
        "delete_track": _e(lambda s, p, c: tracks.delete_track(s, T(p), c), "delete"),
        "duplicate_track": _e(lambda s, p, c: tracks.duplicate_track(s, T(p), c), "structure"),
        "set_track_arm": _e(lambda s, p, c: tracks.set_track_arm(s, T(p), p.get("arm", True), c), "record"),
        "set_return_track_name": _e(lambda s, p, c: tracks.set_return_track_name(
            s, need(p, "return_index"), p.get("name", ""), c), "edit"),
        "load_on_return_track": _e(lambda s, p, c: browser.load_on_return_track(
            s, need(p, "return_index"), p.get("uri", ""), c), "structure"),
    }


def create_locator(song, p, ctrl):
    """A locator at position (beats), named name, in three ticks (Live adds a locator at the playhead, on its next
    tick); waited for here, on the socket thread, up to 10 s. Moved as it was from __init__.py.

    Refused while Live plays, as live_locators is, and the playhead is put back (29.11.2026 review: it stopped
    Marc's playback and left the playhead at the locator; it was classed structure only, so allow.playback=false
    did not hold it, and its set_or_delete_cue can delete a locator nearby)."""
    try:
        import Queue as queue  # Python 2
    except ImportError:
        import queue
    done = queue.Queue()
    position = float(need(p, "position"))
    name = str(p.get("name", ""))
    home = []

    def step1():
        try:
            if song.is_playing:
                return done.put(RuntimeError("Live adds a locator at the playhead: stop playback first. Nothing was "
                                             "done."))
            home.append(song.current_song_time)
            song.current_song_time = max(0.0, position)
            ctrl.schedule_message(2, step2)
        except Exception as e:
            done.put(e)

    def step2():
        try:
            song.set_or_delete_cue()
            ctrl.schedule_message(2, step3)
        except Exception as e:
            done.put(e)

    def step3():
        try:
            if home and not song.is_playing:
                song.current_song_time = home[0]
        except Exception as e:
            ctrl.log_message("Locator: putting the playhead back failed: " + str(e))
        try:
            best = min(song.cue_points, key=lambda cp: abs(cp.time - position)) if len(song.cue_points) else None
            if best is None:
                return done.put({"position": position, "name": name, "warning": "cue not found"})
            if name:
                try:
                    best.name = name
                except Exception as e:
                    ctrl.log_message("Locator: naming failed: " + str(e))
            done.put({"position": best.time, "name": getattr(best, "name", name)})
        except Exception as e:
            done.put(e)

    ctrl.schedule_message(1, step1)
    try:
        out = done.get(timeout=10.0)
    except queue.Empty:
        raise RuntimeError("Timeout waiting for locator creation")
    if isinstance(out, Exception):
        raise out
    return out
