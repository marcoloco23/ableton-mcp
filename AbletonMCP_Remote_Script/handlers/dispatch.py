"""Dynamic command dispatch — hot-reloadable without restarting Ableton.

Add new commands here instead of editing __init__.py.
Toggle control surface off/on to pick up changes.
"""

from __future__ import absolute_import, print_function, unicode_literals

import bisect
import collections
import re
from . import tracks, browser, devices, arrangement, audio, automation, params, lom, live, pump


def _resolve_track(song, track_index, track_type):
    """Resolve a track object from index and type."""
    if track_type == "return":
        if track_index < 0 or track_index >= len(song.return_tracks):
            raise IndexError("Return track index out of range")
        return song.return_tracks[track_index]
    elif track_type == "master":
        return song.master_track
    else:
        if track_index < 0 or track_index >= len(song.tracks):
            raise IndexError("Track index out of range")
        return song.tracks[track_index]


def _get_track_routing(song, p, ctrl):
    """Get output routing info for a track."""
    track_index = p.get("track_index", 0)
    track_type = p.get("track_type", "track")
    track = _resolve_track(song, track_index, track_type)

    current_type = None
    current_channel = None
    try:
        rt = track.output_routing_type
        current_type = rt.display_name if rt else None
    except Exception:
        pass
    try:
        rc = track.output_routing_channel
        current_channel = rc.display_name if rc else None
    except Exception:
        pass

    available_types = []
    try:
        for rt in track.available_output_routing_types:
            available_types.append(rt.display_name)
    except Exception:
        pass

    available_channels = []
    try:
        for rc in track.available_output_routing_channels:
            available_channels.append(rc.display_name)
    except Exception:
        pass

    return {
        "index": track_index,
        "name": track.name,
        "track_type": track_type,
        "output_routing_type": current_type,
        "output_routing_channel": current_channel,
        "available_output_routing_types": available_types,
        "available_output_routing_channels": available_channels,
    }


def _set_track_routing(song, p, ctrl):
    """Set output routing for a track by display name."""
    track_index = p.get("track_index", 0)
    track_type = p.get("track_type", "track")
    output_type = p.get("output_type", None)
    output_channel = p.get("output_channel", None)
    track = _resolve_track(song, track_index, track_type)

    result = {"index": track_index, "name": track.name, "track_type": track_type}

    if output_type is not None:
        found = False
        for rt in track.available_output_routing_types:
            if rt.display_name == output_type:
                track.output_routing_type = rt
                result["output_routing_type"] = rt.display_name
                found = True
                break
        if not found:
            available = [rt.display_name for rt in track.available_output_routing_types]
            raise ValueError(
                "Output type '{0}' not found. Available: {1}".format(
                    output_type, ", ".join(available)
                )
            )

    if output_channel is not None:
        found = False
        for rc in track.available_output_routing_channels:
            if rc.display_name == output_channel:
                track.output_routing_channel = rc
                result["output_routing_channel"] = rc.display_name
                found = True
                break
        if not found:
            available = [rc.display_name for rc in track.available_output_routing_channels]
            raise ValueError(
                "Output channel '{0}' not found. Available: {1}".format(
                    output_channel, ", ".join(available)
                )
            )

    return result


def _fire_clip_slot(song, p, ctrl):
    """Fire a clip slot regardless of whether it has a clip.

    On an armed track with an EMPTY slot this starts RECORDING the track input
    into a new session clip (used for resampling capture). Unlike fire_clip,
    it does not error on empty slots.
    """
    track_index = p.get("track_index", 0)
    slot_index = p.get("slot_index", 0)
    track = song.tracks[track_index]
    slot = track.clip_slots[slot_index]
    slot.fire()
    return {"track_index": track_index, "slot_index": slot_index, "fired": True,
            "has_clip": slot.has_clip}


def _stop_all_clips(song, p, ctrl):
    """Stop all playing/recording session clips (commits any in-progress recording)."""
    song.stop_all_clips()
    return {"stopped": True}


def _set_clip_quantization(song, p, ctrl):
    """Set global clip launch quantization. 0=None (immediate), 4=1 Bar, etc.

    Returns the previous value so the caller can restore it.
    """
    prev = song.clip_trigger_quantization
    song.clip_trigger_quantization = int(p.get("value", 0))
    return {"previous": prev, "value": song.clip_trigger_quantization}


def _get_input_routing(song, p, ctrl):
    """Get input routing + monitoring info for a track (for resampling capture setup)."""
    track = _resolve_track(song, p.get("track_index", 0), p.get("track_type", "track"))
    current = None
    try:
        rt = track.input_routing_type
        current = rt.display_name if rt else None
    except Exception:
        pass
    available = []
    try:
        for rt in track.available_input_routing_types:
            available.append(rt.display_name)
    except Exception:
        pass
    monitor = None
    try:
        monitor = track.current_monitoring_state
    except Exception:
        pass
    return {
        "name": track.name,
        "input_routing_type": current,
        "available_input_routing_types": available,
        "monitoring_state": monitor,
    }


def _set_input_routing(song, p, ctrl):
    """Set a track's input routing type (e.g. 'Resampling') and monitoring state.

    Params:
        track_index, track_type
        input_type: display name to match (substring ok), e.g. "Resampling"
        monitor: "in"|"auto"|"off" or 0/1/2 (Live: 0=In, 1=Auto, 2=Off)
    """
    track = _resolve_track(song, p.get("track_index", 0), p.get("track_type", "track"))
    input_type = p.get("input_type", None)
    monitor = p.get("monitor", None)
    result = {"name": track.name}

    if input_type is not None:
        found = False
        for rt in track.available_input_routing_types:
            if rt.display_name == input_type or input_type.lower() in rt.display_name.lower():
                track.input_routing_type = rt
                result["input_routing_type"] = rt.display_name
                found = True
                break
        if not found:
            available = [rt.display_name for rt in track.available_input_routing_types]
            raise ValueError(
                "Input type '{0}' not found. Available: {1}".format(
                    input_type, ", ".join(available)
                )
            )

    if monitor is not None:
        mon_map = {"in": 0, "auto": 1, "off": 2}
        mv = mon_map.get(str(monitor).lower(), monitor)
        track.current_monitoring_state = int(mv)
        result["monitoring_state"] = int(mv)

    return result


def _move_device(song, p, ctrl):
    """Move a device to a new position on a track."""
    track_index = p.get("track_index", 0)
    device_index = p.get("device_index", 0)
    new_position = p.get("new_position", 0)
    track_type = p.get("track_type", "track")
    track = devices.resolve_track(song, track_index, track_type)
    device_list = list(track.devices)
    if device_index < 0 or device_index >= len(device_list):
        raise IndexError("Device index out of range")
    if new_position < 0 or new_position >= len(device_list):
        raise IndexError("New position out of range")
    device = device_list[device_index]
    name = device.name
    # Live inserts before the target slot, so a move to the right needs one more
    # to land in new_position. Track has no move_device in Live 12.
    song.move_device(device, track, new_position + 1 if new_position > device_index else new_position)
    return {
        "moved": name,
        "from": device_index,
        "to": new_position,
        "track_type": track_type,
    }


def _get_project_overview(song, p, ctrl):
    """Single-call project overview: session, tracks, groups, arrangement clips."""
    try:
        # 1. Session info
        session = {
            "tempo": song.tempo,
            "time_signature": "{0}/{1}".format(
                song.signature_numerator, song.signature_denominator
            ),
            "track_count": len(song.tracks),
            "return_track_count": len(song.return_tracks),
        }

        # 2. All tracks — compact summary with arrangement clip info
        track_list = []
        for i, track in enumerate(song.tracks):
            # Basic track info
            info = {
                "index": i,
                "name": track.name,
                "type": "audio" if track.has_audio_input else "midi",
                "mute": track.mute,
                "volume": round(track.mixer_device.volume.value, 4),
                "pan": round(track.mixer_device.panning.value, 2),
            }

            # Group membership
            try:
                info["is_group"] = track.is_foldable
            except Exception:
                info["is_group"] = False
            try:
                if track.is_grouped and track.group_track:
                    info["group"] = track.group_track.name
            except Exception:
                pass

            # Devices — names only
            info["devices"] = [d.name for d in track.devices]

            # Session clips — just count and names
            session_clips = []
            for slot in track.clip_slots:
                if slot.has_clip:
                    session_clips.append(slot.clip.name)
            if session_clips:
                info["session_clips"] = session_clips

            # Arrangement clips — compact summary
            arr_clips = []
            try:
                if hasattr(track, "arrangement_clips"):
                    for clip in track.arrangement_clips:
                        arr_clips.append({
                            "name": clip.name,
                            "start": clip.start_time,
                            "end": clip.end_time,
                            "muted": getattr(clip, "muted", False),
                            "is_audio": clip.is_audio_clip,
                        })
            except Exception:
                pass
            if arr_clips:
                info["arrangement_clips"] = arr_clips

            track_list.append(info)

        # 3. Return tracks
        returns = []
        for i, rt in enumerate(song.return_tracks):
            returns.append({
                "index": i,
                "name": rt.name,
                "devices": [d.name for d in rt.devices],
            })

        # 4. Master
        master = {
            "volume": round(song.master_track.mixer_device.volume.value, 4),
            "devices": [d.name for d in song.master_track.devices],
        }

        return {
            "session": session,
            "tracks": track_list,
            "return_tracks": returns,
            "master": master,
        }
    except Exception as e:
        if ctrl:
            ctrl.log_message("Error in get_project_overview: " + str(e))
        raise



def _record_arrangement(song, p, ctrl):
    """Record session scenes to arrangement with live automation.

    Fires scenes at the right times based on the plan, recording
    everything to arrangement view. Also applies parameter automation
    in real-time during recording so it gets captured as arrangement
    automation.

    Params:
        plan: list of sections (same format as build_arrangement)
        automation: list of automation lanes:
            {"track_index": int, "parameter_name": str,
             "points": [{"time": float (beats), "value": float (0-1)}, ...]}
        stop_after: bool (default True) - stop recording after last section
    """
    from . import automation as _auto

    plan = p.get("plan", [])
    auto_lanes = p.get("automation", [])
    stop_after = p.get("stop_after", True)

    if not plan:
        return {"error": "no plan provided"}

    # Build scene fire times (in beats). Each plan section may carry an
    # explicit `scene_index` (when scenes aren't contiguous starting at 0);
    # otherwise the section's position in the plan is used.
    scene_times = []
    total_beats = 0
    for i, s in enumerate(plan):
        beat = (s["bar"] - 1) * 4
        sc = int(s.get("scene_index", i))
        scene_times.append({"scene": sc, "beat": beat, "name": s["name"]})
        end = beat + s["bars"] * 4
        if end > total_beats:
            total_beats = end

    # Resolve automation parameters and sort points by time
    auto_resolved = []
    for lane in auto_lanes:
        try:
            tidx = lane["track_index"]
            track = song.tracks[tidx]
            param = _auto._find_parameter(track, lane["parameter_name"])
            if param is None:
                if ctrl:
                    ctrl.log_message("record: param not found: {0} on track {1}".format(
                        lane["parameter_name"], tidx))
                continue
            pts = sorted(lane["points"], key=lambda x: float(x["time"]))
            auto_resolved.append({"param": param, "points": pts, "next": [0],
                                  "name": lane["parameter_name"], "track": tidx})
        except Exception as e:
            if ctrl:
                ctrl.log_message("record: auto resolve error: {0}".format(e))

    next_scene = [1]  # index into scene_times; scene 0 fires immediately

    def poll_and_fire():
        idx = next_scene[0]
        now = song.current_song_time

        # Check if we're past the end
        if now >= total_beats:
            if stop_after:
                song.record_mode = False
                song.stop_playing()
            if ctrl:
                ctrl.log_message("record_arrangement: done at {0}".format(now))
            return

        # Fire next scene 2 beats early — global quantization (1 bar)
        # will snap the actual launch to the correct bar line.
        if idx < len(scene_times):
            target = scene_times[idx]["beat"]
            if now >= target - 2.0:
                song.scenes[scene_times[idx]["scene"]].fire()
                if ctrl:
                    ctrl.log_message("record: fired {0} at {1}".format(
                        scene_times[idx]["name"], now))
                next_scene[0] += 1

        # Apply automation — set parameter values for any points we've passed
        for lane in auto_resolved:
            ni = lane["next"][0]
            pts = lane["points"]
            while ni < len(pts) and now >= float(pts[ni]["time"]):
                val = max(0.0, min(1.0, float(pts[ni]["value"])))
                try:
                    lane["param"].value = val
                except Exception:
                    pass
                ni += 1
                lane["next"][0] = ni

            # Interpolate between points for smooth automation
            if ni > 0 and ni < len(pts):
                prev = pts[ni - 1]
                nxt = pts[ni]
                t0 = float(prev["time"])
                t1 = float(nxt["time"])
                v0 = float(prev["value"])
                v1 = float(nxt["value"])
                if t1 > t0:
                    frac = (now - t0) / (t1 - t0)
                    frac = max(0.0, min(1.0, frac))
                    interp = v0 + (v1 - v0) * frac
                    try:
                        lane["param"].value = max(0.0, min(1.0, interp))
                    except Exception:
                        pass

        # Poll again (~100ms per tick)
        ctrl.schedule_message(1, poll_and_fire)

    # Setup: position at start, quantize to 1 bar, enable record, fire scene 0
    song.stop_playing()
    song.current_song_time = 0.0
    song.clip_trigger_quantization = 4  # 4 = 1 Bar

    # Set initial automation values before recording starts
    for lane in auto_resolved:
        if lane["points"]:
            val = max(0.0, min(1.0, float(lane["points"][0]["value"])))
            try:
                lane["param"].value = val
            except Exception:
                pass

    song.record_mode = True
    # Fire the FIRST scene from the plan (not scene 0) — scenes may be
    # non-contiguous when the plan carries explicit scene_index values.
    first_scene = scene_times[0]["scene"] if scene_times else 0
    song.scenes[first_scene].fire()
    if ctrl:
        ctrl.log_message("record: started, {0} scenes (first={1}), {2} auto lanes".format(
            len(scene_times), first_scene, len(auto_resolved)))

    # Start polling for subsequent scenes
    ctrl.schedule_message(1, poll_and_fire)

    return {
        "status": "recording_started",
        "total_scenes": len(scene_times),
        "total_beats": total_beats,
        "total_bars": total_beats / 4,
        "duration_seconds": total_beats * 60.0 / song.tempo,
        "automation_lanes": len(auto_resolved),
    }


def _manage_locators(song, p, ctrl):
    """List, delete, or replace all locators/cue_points.

    Actions:
        list: return all locators
        delete_all: remove all locators
        replace_all: delete all, then create from 'locators' list
            locators: [{"position": float, "name": str}, ...]
    """
    action = p.get("action", "list")
    cue_points = list(song.cue_points)

    if action == "list":
        return [{"name": cp.name, "time": cp.time} for cp in cue_points]

    original_time = song.current_song_time

    if action in ("delete_all", "replace_all"):
        # Delete all existing
        times = [cp.time for cp in cue_points]
        for t in times:
            song.current_song_time = t
            song.set_or_delete_cue()
        deleted = len(times)

        if action == "delete_all":
            song.current_song_time = original_time
            return {"deleted": deleted}

        # Create new locators
        locators = p.get("locators", [])
        created = []
        for loc in locators:
            pos = float(loc["position"])
            name = str(loc.get("name", ""))
            song.current_song_time = pos
            song.set_or_delete_cue()
            # Find the cue we just created and name it
            best_cue = None
            best_dist = 999999.0
            for cp in song.cue_points:
                dist = abs(cp.time - pos)
                if dist < best_dist:
                    best_dist = dist
                    best_cue = cp
            if best_cue and name:
                best_cue.name = name
                created.append({"name": name, "position": best_cue.time})
            elif best_cue:
                created.append({"name": best_cue.name, "position": best_cue.time})

        song.current_song_time = original_time
        return {"deleted": deleted, "created": created}

    return {"error": "unknown action"}


def _build_arrangement(song, p, ctrl):
    """Build arrangement as session scenes.

    Creates session clips from arrangement sources and duplicates them
    into scene slots matching the section plan. Clips are auto-named
    to match their track name. User then launches scenes to record.

    Params:
        plan: list of sections:
            {"name": str, "bar": int (1-indexed), "bars": int,
             "tracks": [int, ...] (track indices that should be ACTIVE)}
        source_bars: int (current loop length, auto-detected if omitted)
    """
    plan = p.get("plan", [])
    source_bars = p.get("source_bars", None)

    # Auto-detect source_bars from arrangement clips if not provided
    if source_bars is None:
        max_end = 0
        for track in song.tracks:
            try:
                for clip in track.arrangement_clips:
                    if clip.end_time > max_end:
                        max_end = clip.end_time
            except Exception:
                continue
        source_bars = max(int(max_end / 4), 16)
        if ctrl:
            ctrl.log_message("build_arrangement: auto-detected {0} source bars".format(
                source_bars))

    source_beats = source_bars * 4

    if ctrl:
        ctrl.log_message("build_arrangement: {0} sections".format(len(plan)))

    # Collect source clips per track from arrangement
    track_data = {}
    for i, track in enumerate(song.tracks):
        try:
            arr_clips = track.arrangement_clips
            if not arr_clips:
                continue
            source = [c for c in arr_clips if c.start_time < source_beats]
            if source:
                track_data[i] = source
        except Exception:
            continue

    # Ensure enough scenes exist
    while len(song.scenes) < len(plan):
        song.create_scene(-1)

    # Name scenes
    for si, section in enumerate(plan):
        try:
            song.scenes[si].name = section["name"]
        except Exception:
            pass

    # Build track sets per section
    section_tracks = []
    for s in plan:
        section_tracks.append(set(s.get("tracks", [])))

    # For each track, create source clip in slot 0 then dup to active scenes
    clips_created = 0
    skipped = []
    errors = []

    for tidx, source_clips in track_data.items():
        track = song.tracks[tidx]
        first = source_clips[0]
        slot0 = track.clip_slots[0]

        # Create session clip from first arrangement source
        try:
            if slot0.has_clip:
                slot0.delete_clip()

            if first.is_audio_clip:
                fp = first.file_path
                if not fp:
                    skipped.append({"index": tidx, "name": track.name,
                                    "reason": "no_file_path"})
                    continue
                slot0.create_audio_clip(fp)
                if not slot0.has_clip:
                    skipped.append({"index": tidx, "name": track.name,
                                    "reason": "audio_create_failed"})
                    continue
                sc = slot0.clip
                sc.looping = first.looping
                sc.loop_start = first.loop_start
                sc.loop_end = first.loop_end
                sc.warping = first.warping
                try:
                    sc.warp_mode = first.warp_mode
                except Exception:
                    pass

            elif first.is_midi_clip:
                loop_len = first.loop_end - first.loop_start
                if loop_len <= 0:
                    loop_len = first.length
                slot0.create_clip(loop_len)
                if not slot0.has_clip:
                    skipped.append({"index": tidx, "name": track.name,
                                    "reason": "midi_create_failed"})
                    continue
                sc = slot0.clip
                try:
                    notes = list(first.get_all_notes_extended())
                    if notes:
                        live_notes = tuple(
                            (int(n.pitch),
                             float(n.start_time),
                             float(n.duration),
                             int(round(n.velocity)),
                             bool(n.mute))
                            for n in notes
                        )
                        sc.set_notes(live_notes)
                except Exception as e:
                    if ctrl:
                        ctrl.log_message(
                            "  MIDI note copy fail {0}: {1}".format(tidx, e))
                    errors.append("MIDI {0}: {1}".format(tidx, str(e)))
                sc.looping = True
                sc.loop_start = first.loop_start
                sc.loop_end = first.loop_end
            else:
                continue
        except Exception as e:
            errors.append("Track {0} setup: {1}".format(tidx, str(e)))
            continue

        if not slot0.has_clip:
            continue

        # Name the source clip to match track name
        try:
            slot0.clip.name = track.name
        except Exception:
            pass

        # Duplicate to each active scene slot
        for si, st in enumerate(section_tracks):
            if tidx not in st:
                continue
            if si == 0:
                # Slot 0 already has the clip
                clips_created += 1
                continue
            target_slot = track.clip_slots[si]
            try:
                if target_slot.has_clip:
                    target_slot.delete_clip()
                slot0.duplicate_clip_to(target_slot)
                # Name duplicated clip to match track
                try:
                    target_slot.clip.name = track.name
                except Exception:
                    pass
                clips_created += 1
            except Exception as e:
                errors.append("Dup {0}->scene{1}: {2}".format(tidx, si, e))

        # If track NOT active in scene 0, remove clip from slot 0
        if tidx not in section_tracks[0]:
            try:
                slot0.delete_clip()
            except Exception:
                pass

        if ctrl:
            ctrl.log_message("  [{0}] {1}: done".format(tidx, track.name))

    if ctrl:
        ctrl.log_message("build done: {0} clips".format(clips_created))

    # Scene summary
    scene_summary = []
    for si, section in enumerate(plan):
        scene_summary.append({
            "scene": si,
            "name": section["name"],
            "bars": section["bars"],
            "track_count": len(section.get("tracks", [])),
        })

    return {
        "scenes_created": len(plan),
        "tracks_processed": len(track_data) - len(skipped),
        "clips_placed": clips_created,
        "source_bars": source_bars,
        "scenes": scene_summary,
        "skipped": skipped,
        "errors": errors[:20],
    }


def _fill_session_gaps(song, p, ctrl):
    """Fill empty session clip slots where the plan expects clips.

    For each section/track in the plan, if the session slot is empty but the
    track has a clip in another slot, duplicate it there.

    Params:
        plan: list of sections (same format as build/record)
    """
    plan = p.get("plan", [])
    if not plan:
        return {"error": "no plan provided"}

    filled = 0
    errors = []
    for i, section in enumerate(plan):
        for ti in section.get("tracks", []):
            try:
                track = song.tracks[ti]
                if i >= len(track.clip_slots):
                    continue
                slot = track.clip_slots[i]
                if slot.has_clip:
                    continue  # already has a clip
                # Find a source clip on this track
                source = None
                for s in track.clip_slots:
                    if s.has_clip:
                        source = s
                        break
                if source is None:
                    continue  # no clips at all on this track
                source.duplicate_clip_to(slot)
                filled += 1
            except Exception as e:
                errors.append("[{0}] scene {1}: {2}".format(ti, i, e))

    return {"filled": filled, "errors": errors}


def _place_clips(song, p, ctrl):
    """Place session clips into arrangement without recording.

    For each section in the plan, copies each track's session clip to the
    correct arrangement position. Does NOT use recording mode, so any
    existing arrangement content on non-plan tracks is untouched.

    Params:
        plan: list of sections (same format as build/record)
    """
    plan = p.get("plan", [])
    if not plan:
        return {"error": "no plan provided"}

    placed = 0
    errors = []
    for i, section in enumerate(plan):
        beat = (section["bar"] - 1) * 4
        for ti in section.get("tracks", []):
            try:
                track = song.tracks[ti]
                slot = track.clip_slots[i]
                if not slot.has_clip:
                    continue
                result = arrangement.copy_clip_to_arrangement(
                    song, ti, i, float(beat), ctrl)
                if result and result.get("copied"):
                    placed += 1
                else:
                    errors.append("[{0}] scene {1}: copy returned not-copied".format(ti, i))
            except Exception as e:
                errors.append("[{0}] scene {1}: {2}".format(ti, i, e))

    return {
        "clips_placed": placed,
        "errors": errors,
    }


def _record_automation(song, p, ctrl):
    """Record automation only — plays arrangement, no scene firing.

    Plays the existing arrangement in record mode while setting parameter
    values in real-time. Since no scenes are fired, existing arrangement
    clips (including FX, one-shots, etc.) are NOT overwritten.

    All tracks are disarmed before recording to prevent any audio/MIDI
    input from overwriting clips.

    Params:
        plan: list of sections (used only to calculate total length)
        automation: list of automation lanes (same format as record_arrangement)
        stop_after: bool (default True)
    """
    from . import automation as _auto

    plan = p.get("plan", [])
    auto_lanes = p.get("automation", [])
    stop_after = p.get("stop_after", True)

    if not auto_lanes:
        return {"error": "no automation lanes provided"}
    refusal = _record_refusal(song)  # it promises to leave the clips alone
    if refusal:
        return {"error": refusal}

    # Calculate total beats from plan
    total_beats = 0
    for s in plan:
        end = (s["bar"] - 1) * 4 + s["bars"] * 4
        if end > total_beats:
            total_beats = end

    if total_beats == 0:
        total_beats = max(float(pt["time"]) for lane in auto_lanes for pt in lane["points"]) + 16

    # Resolve automation parameters
    auto_resolved = []
    for lane in auto_lanes:
        try:
            tidx = lane["track_index"]
            track = song.tracks[tidx]
            param = _auto._find_parameter(track, lane["parameter_name"])
            if param is None:
                if ctrl:
                    ctrl.log_message("auto: param not found: {0} on track {1}".format(
                        lane["parameter_name"], tidx))
                continue
            pts = sorted(lane["points"], key=lambda x: float(x["time"]))
            auto_resolved.append({"param": param, "points": pts, "next": [0],
                                  "name": lane["parameter_name"], "track": tidx})
        except Exception as e:
            if ctrl:
                ctrl.log_message("auto: resolve error: {0}".format(e))

    def poll_automation():
        now = song.current_song_time

        if now >= total_beats:
            if stop_after:
                song.record_mode = False
                song.stop_playing()
            if ctrl:
                ctrl.log_message("record_automation: done at {0}".format(now))
            return

        # Apply automation with interpolation
        for lane in auto_resolved:
            ni = lane["next"][0]
            pts = lane["points"]
            while ni < len(pts) and now >= float(pts[ni]["time"]):
                val = max(0.0, min(1.0, float(pts[ni]["value"])))
                try:
                    lane["param"].value = val
                except Exception:
                    pass
                ni += 1
                lane["next"][0] = ni

            if ni > 0 and ni < len(pts):
                prev = pts[ni - 1]
                nxt = pts[ni]
                t0 = float(prev["time"])
                t1 = float(nxt["time"])
                v0 = float(prev["value"])
                v1 = float(nxt["value"])
                if t1 > t0:
                    frac = (now - t0) / (t1 - t0)
                    frac = max(0.0, min(1.0, frac))
                    interp = v0 + (v1 - v0) * frac
                    try:
                        lane["param"].value = max(0.0, min(1.0, interp))
                    except Exception:
                        pass

        ctrl.schedule_message(1, poll_automation)

    # Disarm ALL tracks so recording doesn't capture audio/MIDI input
    for track in song.tracks:
        try:
            if track.can_be_armed and track.arm:
                track.arm = False
        except Exception:
            pass

    # Setup
    song.stop_playing()
    song.current_song_time = 0.0

    # Set initial values
    for lane in auto_resolved:
        if lane["points"]:
            val = max(0.0, min(1.0, float(lane["points"][0]["value"])))
            try:
                lane["param"].value = val
            except Exception:
                pass

    # Start arrangement playback in record mode (no scene firing!)
    song.record_mode = True
    song.start_playing()

    if ctrl:
        ctrl.log_message("record_automation: started, {0} lanes, {1} beats".format(
            len(auto_resolved), total_beats))

    ctrl.schedule_message(1, poll_automation)

    return {
        "status": "recording_automation",
        "total_beats": total_beats,
        "total_bars": total_beats / 4,
        "duration_seconds": total_beats * 60.0 / song.tempo,
        "automation_lanes": len(auto_resolved),
    }


# Registry of dynamically dispatched commands.
# Key: command name, Value: (handler_func, param_extractor, needs_main_thread)
def _get_registry():
    """Build registry fresh each call so hot-reload picks up changes."""
    return {
        "set_return_track_name": {
            "handler": lambda song, p, ctrl: tracks.set_return_track_name(
                song, p.get("return_index", 0), p.get("name", ""), ctrl
            ),
            "modifying": True,
        },
        "load_on_return_track": {
            "handler": lambda song, p, ctrl: browser.load_on_return_track(
                song, p.get("return_index", 0), p.get("uri", ""), ctrl
            ),
            "modifying": True,
        },
        "load_on_master_track": {
            "handler": lambda song, p, ctrl: browser.load_on_master_track(
                song, p.get("uri", ""), ctrl
            ),
            "modifying": True,
        },
        "move_device": {
            "handler": lambda song, p, ctrl: _move_device(song, p, ctrl),
            "modifying": True,
        },
        "get_track_meters": {
            "handler": lambda song, p, ctrl: tracks.get_track_meters(
                song,
                p.get("track_indices", None),
                p.get("include_returns", False),
                p.get("include_master", False),
                ctrl,
            ),
            "modifying": False,
        },
        "inspect_arrangement_clip": {
            "handler": lambda song, p, ctrl: arrangement.inspect_arrangement_clip(
                song,
                p.get("track_index", 0),
                p.get("arrangement_clip_index", 0),
                ctrl,
            ),
            "modifying": False,
        },
        "delete_arrangement_clip": {
            "handler": lambda song, p, ctrl: arrangement.delete_arrangement_clip(
                song,
                p.get("track_index", 0),
                p.get("start_time", None),
                p.get("end_time", None),
                p.get("arrangement_clip_index", None),
                ctrl,
            ),
            "modifying": True,
        },
        "get_all_clip_gains": {
            "handler": lambda song, p, ctrl: audio.get_all_clip_gains(
                song, p.get("track_indices", None), ctrl
            ),
            "modifying": False,
        },
        "set_clip_gain": {
            "handler": lambda song, p, ctrl: audio.set_clip_gain(
                song,
                p.get("track_index", 0),
                p.get("clip_index", 0),
                p.get("gain", 0.5),
                ctrl,
            ),
            "modifying": True,
        },
        "set_clip_source_bpm": {
            "handler": lambda song, p, ctrl: audio.set_clip_source_bpm(
                song,
                p.get("track_index", 0),
                p.get("clip_index", 0),
                p.get("source_bpm", 120.0),
                p.get("duration_seconds", 0.0),
                ctrl,
            ),
            "modifying": True,
        },
        "set_clip_pitch": {
            "handler": lambda song, p, ctrl: audio.set_clip_pitch(
                song,
                p.get("track_index", 0),
                p.get("clip_index", 0),
                p.get("pitch_coarse", 0),
                p.get("pitch_fine", 0.0),
                ctrl,
            ),
            "modifying": True,
        },
        "copy_arrangement_to_session": {
            "handler": lambda song, p, ctrl: arrangement.copy_arrangement_to_session(
                song,
                p.get("track_index", 0),
                p.get("arrangement_clip_index", 0),
                p.get("clip_slot_index", 0),
                ctrl,
            ),
            "modifying": True,
        },
        "get_group_structure": {
            "handler": lambda song, p, ctrl: tracks.get_group_structure(song, ctrl),
            "modifying": False,
        },
        "relocate_track": {
            "handler": lambda song, p, ctrl: tracks.relocate_track(
                song,
                p.get("source_index", 0),
                p.get("target_index", 0),
                p.get("device_uris", None),
                ctrl,
            ),
            "modifying": True,
        },
        "move_to_group": {
            "handler": lambda song, p, ctrl: tracks.move_to_group(
                song,
                p.get("track_name", None),
                p.get("track_index", None),
                p.get("group_name", ""),
                p.get("position", "last"),
                p.get("device_uris", None),
                ctrl,
            ),
            "modifying": True,
        },
        "get_track_routing": {
            "handler": lambda song, p, ctrl: _get_track_routing(song, p, ctrl),
            "modifying": True,  # reads Live: the main thread (W1.9)
        },
        "set_track_routing": {
            "handler": lambda song, p, ctrl: _set_track_routing(song, p, ctrl),
            "modifying": True,
        },
        "get_input_routing": {
            "handler": lambda song, p, ctrl: _get_input_routing(song, p, ctrl),
            "modifying": True,  # reads Live: the main thread (W1.9)
        },
        "set_input_routing": {
            "handler": lambda song, p, ctrl: _set_input_routing(song, p, ctrl),
            "modifying": True,
        },
        "fire_clip_slot": {
            "handler": lambda song, p, ctrl: _fire_clip_slot(song, p, ctrl),
            "modifying": True,
        },
        "stop_all_clips": {
            "handler": lambda song, p, ctrl: _stop_all_clips(song, p, ctrl),
            "modifying": True,
        },
        "set_clip_quantization": {
            "handler": lambda song, p, ctrl: _set_clip_quantization(song, p, ctrl),
            "modifying": True,
        },
        "create_arrangement_automation": {
            "handler": lambda song, p, ctrl: automation.create_arrangement_automation(
                song,
                p.get("track_index", 0),
                p.get("parameter_name", "Volume"),
                p.get("automation_points", []),
                start_bar=p.get("start_bar", 1),
                end_bar=p.get("end_bar"),
                ctrl=ctrl,
            ),
            "modifying": True,
        },
        "get_project_overview": {
            "handler": lambda song, p, ctrl: _get_project_overview(song, p, ctrl),
            "modifying": True,  # reads Live: the main thread (W1.9)
        },
        "build_arrangement": {
            "handler": lambda song, p, ctrl: _build_arrangement(song, p, ctrl),
            "modifying": True,
        },
        "manage_locators": {
            "handler": lambda song, p, ctrl: _manage_locators(song, p, ctrl),
            "modifying": True,
        },
        "record_arrangement": {
            "handler": lambda song, p, ctrl: _record_arrangement(song, p, ctrl),
            "modifying": True,
        },
        "place_clips": {
            "handler": lambda song, p, ctrl: _place_clips(song, p, ctrl),
            "modifying": True,
        },
        "fill_session_gaps": {
            "handler": lambda song, p, ctrl: _fill_session_gaps(song, p, ctrl),
            "modifying": True,
        },
        "record_automation": {
            "handler": lambda song, p, ctrl: _record_automation(song, p, ctrl),
            "modifying": True,
        },
        "lom_get": {
            "handler": lom.lom_get,
            "modifying": True,  # the main thread is the only safe place to read Live
        },
        "lom_set": {
            "handler": lom.lom_set,
            "modifying": True,
        },
        "lom_call": {
            "handler": lom.lom_call,
            "modifying": True,
        },
        "lom_set_param": {
            "handler": lom.lom_set_param,
            "modifying": True,
        },
        "lom_batch": {
            "handler": lambda song, p, ctrl: _lom_batch(song, p, ctrl),
            "modifying": True,
        },
        "live_overview": {
            "handler": live.overview,
            "modifying": True,
        },
        "live_audit": {
            "handler": live.audit,
            "modifying": True,
        },
        "live_track": {
            "handler": live.track,
            "modifying": True,
        },
        "live_set": {
            "handler": live.set_values,
            "modifying": True,
        },
        "live_batch": {
            "handler": lambda song, p, ctrl: _live_batch(song, p, ctrl),
            "modifying": True,
        },
        "live_notes_read": {
            "handler": live.read_notes,
            "modifying": True,
        },
        "live_notes_write": {
            "handler": live.write_notes,
            "modifying": True,
        },
        "live_clips": {
            "handler": live.clips,
            "modifying": True,
        },
        "live_tracks": {
            "handler": live.tracks,
            "modifying": True,
        },
        "live_transport": {
            "handler": live.transport,
            "modifying": True,
        },
        "live_locators": {
            "handler": live.locators,
            "modifying": True,
        },
        "live_handback": {
            "handler": live.handback,
            "modifying": True,
        },
        "live_focus": {
            "handler": live.focus,
            "modifying": True,  # reads Live: the main thread
        },
        "live_load": {
            "handler": live.load,
            "modifying": True,
        },
        "live_scenes": {
            "handler": live.scenes,
            "modifying": True,
        },
        "live_clip_envelope": {
            "handler": live.clip_envelope,
            "modifying": True,
        },
        "live_warp": {
            "handler": live.warp,
            "modifying": True,
        },
        "live_meters": {
            "handler": live.meters,
            "modifying": True,
        },
        "simpler_region": {
            "handler": lambda song, p, ctrl: _simpler_region(song, p, ctrl),
            "modifying": True,
        },
        "browser_find": {
            "handler": live.browser_find,
            "modifying": True,  # Live's browser only on the main thread (W1.9); the walk is time-sliced there
        },
        "automate": {
            "handler": lambda song, p, ctrl: _automate(song, p, ctrl),
            "modifying": True,
        },
        "automate_check": {
            "handler": lambda song, p, ctrl: _automate_check(song, p, ctrl),
            "modifying": True,
        },
        "automate_status": {
            "handler": lambda song, p, ctrl: dict(_AUTOMATE),
            "modifying": False,
        },
        "record_check": {
            "handler": lambda song, p, ctrl: _record_check(song, p, ctrl),
            "modifying": True,  # reads Live: the main thread
        },
    }


def _lom_batch(song, p, ctrl):
    """Run many commands in one round trip, in order.

    ops: [{"op": "get", "path": ...}, {"op": "live_set", "changes": [...]}, ...]: an op is any
    dispatched command, named in full or without its "lom_" prefix (get, set, call, set_param).
    Stops at the first error unless continue_on_error is true; each result says ok or error.
    """
    reg = _get_registry()
    results = []
    for op in p.get("ops", []):
        try:
            name = op["op"] if op["op"] in reg else "lom_" + op["op"]
            if name not in reg:
                raise ValueError("unknown op '%s'" % op["op"])
            results.append({"ok": True, "result": reg[name]["handler"](song, op, ctrl)})
        except Exception as e:  # report and decide per batch, never half-silently
            results.append({"ok": False, "op": op, "error": str(e)})
            if not p.get("continue_on_error"):
                break
    return {"results": results, "done": sum(1 for r in results if r["ok"]), "total": len(p.get("ops", []))}


# What a job may be, and what can be checked of it without doing it.
_JOBS = ("live_set", "live_notes_write", "live_clips", "live_tracks", "live_locators", "live_load", "live_warp", "live_clip_envelope",
         "simpler_region", "live_transport")


def _preview_job(song, job):
    """One job, checked and not done: what it will touch, or why it can't."""
    name = job.get("do")
    if name not in _JOBS:
        raise ValueError("a job is {\"do\": one of %s, ...its own fields}; got '%s'" % (", ".join(_JOBS), name))
    if name == "live_set":
        return live.check_changes(song, job.get("changes"), job.get("override"))
    if name == "live_load" and (job.get("bar") is not None or job.get("scene") is not None):
        import os
        if not os.path.isfile(str(job.get("item"))):
            raise ValueError("no such file: %s" % job.get("item"))
    if name == "live_notes_write":
        live._midi_track(song, job["track"])
        n = len(job.get("notes") or [])
        return "%s: %d notes into bars %s-%s" % (job["track"], n, job["start_bar"], job["start_bar"] + job["bars"] - 1)
    if job.get("track"):
        lom.target(song, job["track"])
    return "%s %s" % (name, job.get("action") or job.get("track") or "")


def _live_batch(song, p, ctrl):
    """Whole jobs in order, as ONE step in Live's undo: Cmd+Z once takes all of it back.

    Every job is checked first (preview): if one is wrong, nothing is done and each problem is listed. preview=true
    stops there. If Live then refuses a job, the jobs before it stay done and are named: they are in the one undo
    step, so one Cmd+Z takes them back. Nothing is undone here: an undo with nothing of ours in it would take back
    the musician's own last step.
    """
    jobs = p.get("jobs") or []
    plan, errors = [], []
    for k, job in enumerate(jobs):
        try:
            plan.append(_preview_job(song, job))
        except Exception as e:
            errors.append("job %d (%s): %s" % (k + 1, job.get("do"), e))
    if not jobs:
        raise ValueError("jobs is empty")
    if errors:
        raise ValueError("nothing was done:\n" + "\n".join(errors))
    if p.get("preview"):
        return {"preview": plan}
    reg, results = _get_registry(), []
    song.begin_undo_step()
    try:
        for k, job in enumerate(jobs):
            try:
                results.append(reg[job["do"]]["handler"](song, {a: b for a, b in job.items() if a != "do"}, ctrl))
            except Exception as e:
                raise RuntimeError("job %d (%s) failed in Live: %s. The %d job(s) before it are done; one Cmd+Z takes "
                                   "them all back" % (k + 1, job["do"], e, k))
    finally:
        song.end_undo_step()
    return {"done": len(results), "results": results}


def _simpler_region(song, p, ctrl):
    """Set what a Simpler shows: the sample region in ms, warp, mode and fades.

    target ("KICK / Simpler") or path: the Simpler. sample: a file to load into it first
    (Simpler keeps its own Volume). start_ms/end_ms move the visible markers (Fade Out acts
    at the end marker); giving either resets S Start/S Length to 0/100 % so the sample
    is not shortened a second time, invisibly. mode: classic | one-shot | slicing.
    """
    dev = lom.target(song, p["target"]).device if p.get("target") else lom.resolve(song, ctrl, p["path"])
    if dev is None or not hasattr(dev, "sample"):
        raise ValueError("'%s' is not a Simpler" % (p.get("target") or p.get("path")))
    if p.get("sample"):
        dev.replace_sample(p["sample"])
    sample = dev.sample
    sr = float(sample.sample_rate)
    if "warp" in p:
        sample.warping = bool(p["warp"])
    if "mode" in p:
        dev.playback_mode = {"classic": 0, "one-shot": 1, "slicing": 2}[p["mode"]]
    if "start_ms" in p or "end_ms" in p:
        params.find_parameter(dev, "S Start").value = params.find_parameter(dev, "S Start").min
        params.find_parameter(dev, "S Length").value = params.find_parameter(dev, "S Length").max
        last = int(sample.length) - 1
        if "start_ms" in p:
            sample.start_marker = max(0, min(last, int(sr * p["start_ms"] / 1000.0)))
        if "end_ms" in p:
            sample.end_marker = max(sample.start_marker + 1, min(last, int(sr * p["end_ms"] / 1000.0)))
    for key, name in (("fade_in", "Fade In"), ("fade_out", "Fade Out"), ("trigger", "Trigger Mode")):
        if key in p:
            param = params.find_parameter(dev, name)
            param.value = params.resolve_value(param, p[key])
    return {
        "file": str(sample.file_path).rsplit("/", 1)[-1],
        "start_ms": round(sample.start_marker / sr * 1000.0, 1),
        "end_ms": round(sample.end_marker / sr * 1000.0, 1),
        "length_ms": round(sample.length / sr * 1000.0, 1),
        "warp": bool(sample.warping),
        "mode": ["classic", "one-shot", "slicing"][int(dev.playback_mode)],
        "fade_out": params.find_parameter(dev, "Fade Out").str_for_value(params.find_parameter(dev, "Fade Out").value),
    }


# Jobs that can outlast the usual 10 s on Live's main thread (a big set, a browser scan, many clips).
_LONG = ("lom_batch", "live_batch", "get_project_overview", "live_overview", "live_audit", "live_track", "live_notes_read", "live_notes_write", "live_clips", "live_load")


def timeout(command_type):
    """Seconds the socket thread waits for Live's main thread to finish a command."""
    return 60.0 if command_type in _LONG else 10.0


def is_known(command_type):
    """Check if this command is in the dynamic registry."""
    return command_type in _get_registry()


def is_modifying(command_type):
    """Check if this command modifies state (needs main thread)."""
    reg = _get_registry()
    if command_type in reg:
        return reg[command_type].get("modifying", False)
    return False


def execute(command_type, params, song, ctrl):
    """Execute a dynamically registered command."""
    reg = _get_registry()
    if command_type not in reg:
        raise ValueError("Unknown dynamic command: " + command_type)
    if reg[command_type].get("modifying", False):  # on the main thread, where a timer may start
        pump.install(ctrl)
    return reg[command_type]["handler"](song, params, ctrl)


# ---------------------------------------------------------------------------
# automate: arrangement automation recorded into the open set, in real time.
#
# Live's API cannot write arrangement automation directly, but Live records any
# parameter move made between begin_gesture() and end_gesture() while Arrangement
# Record and Automation Arm are on (that is how Push writes automation). So a plan
# is played back only over the bars that hold moves, with the moves made on every
# tick; nothing is saved, nothing is reopened, and Cmd+Z takes it back.
# ---------------------------------------------------------------------------

_AUTOMATE = {"state": "idle"}
_TICK_BEATS = 0.125  # curve resolution of the precomputed values
# A value moves only on a tick: about 10 a second, each 9 or 10 audio buffers (0.2112 or 0.2347 beats at 132 BPM,
# 96 or 107 ms, between the points of every lane recorded into Serenity, 23.11.2026), and Live records it at the
# playhead the tick reads. A jump written on the first tick after its bar landed up to a tick late (48.04, 64.05,
# 65.04, 177.04: the kick group's high-pass opened inside the downbeat kick). So a jump is written on the last tick
# before it, the next tick predicted from the longest of the last few; until the pass has measured them, this:
_TICK_S = 0.11

# Arrangement Record writes every track that does not follow the arrangement into it: a track playing or
# launching a Session clip, or one stopped in Session (Back to Arrangement lit), and that cuts its clips
# there. An automate pass over two windows, run after scenes were auditioned and deleted, cut the clips
# of 19 tracks exactly where Arrangement Record went on and off; 18 undos took it back.
_SWITCHES = (("record_mode", "Arrangement Record is already on"),
             ("arrangement_overdub", "MIDI Arrangement Overdub is on"),
             ("session_record", "Session Overdub is on"))


def _record_refusal(song, switches=_SWITCHES):
    """Why recording now would write more into the arrangement than asked, or None."""
    session = [t.name for t in song.tracks if t.playing_slot_index >= 0 or t.fired_slot_index >= 0
               or getattr(t, "back_to_arranger", False)]
    why = []
    if session or song.back_to_arranger:
        who = ("%s play%s Session" % (live._listed("'%s'" % n for n in session), "" if len(session) > 1 else "s")
               if session else "a track was stopped in Session")
        why.append("%s, not the arrangement (Back to Arrangement is lit): Arrangement Record would write that over "
                   "the arrangement's clips, and a take would hear it. Press Back to Arrangement first" % who)
    why += [text for attr, text in switches if getattr(song, attr)]
    return "Not recording: %s." % "; ".join(why) if why else None


def _arrangement(song):
    """Every arrangement clip as (track, start, end, name), counted: what a pass must leave as it found it."""
    return collections.Counter((t.name, round(c.start_time, 4), round(c.end_time, 4), c.name)
                               for t in song.tracks for c in live._clips(t))


def _touched(before, after):
    """The tracks whose arrangement clips differ between two _arrangement counts."""
    return sorted({k[0] for k in (before - after) + (after - before)})


def _record_check(song, p, ctrl):
    """For a recorder that fires Session slots and leaves Arrangement Record off (macwhite's record and record_many):
    why it should not record now, or None, and the arrangement's clips, to compare with after the take."""
    refusal = _record_refusal(song, _SWITCHES[:1])
    if _AUTOMATE.get("state") == "running":
        refusal = "Not recording: an automate pass is running (it switches Arrangement Record on per window)."
    return {"refused": refusal, "clips": [list(k) for k in sorted(_arrangement(song).elements())]}


def _automate_param(song, track, name):
    """'volume', 'pan', 'send A'..'send L', or '<device>.<parameter>' (device by name or index).
    The older lane form; a lane's "target" ("PAD / Auto Filter / Frequency") goes through lom.target."""
    key = name.strip()
    md = track.mixer_device
    if key.lower() == "volume":
        return md.volume
    if key.lower() == "pan":
        return md.panning
    if key.lower().startswith("send "):
        return md.sends[ord(key.split()[-1].upper()) - ord("A")]
    dev_name, _, par = key.partition(".")
    devs = list(track.devices)
    dev = devs[int(dev_name)] if dev_name.isdigit() else next(d for d in devs if d.name == dev_name)
    return params.find_parameter(dev, par)


def _automate_curve(param, points, shape):
    """[(beat, raw)] every _TICK_BEATS from the first to the last point, plus each point exactly."""
    import math
    pts = [((float(b) - 1) * 4.0, v) for b, v in sorted(points, key=lambda x: float(x[0]))]
    def unit(v):  # display_number turns kHz into Hz and s into ms; the text must say the same
        u = re.sub(r"^[\s\-+0-9.,]*", "", v).strip() if isinstance(v, str) else ""
        return {"khz": "Hz", "s": "ms"}.get(u.lower(), u)
    num = lambda v: params.display_number(v) if isinstance(v, str) else float(v)
    raw = lambda n, u: params.resolve_value(param, ("%.6g %s" % (n, u)).strip()) if u else float(n)
    out = []
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        n0, n1, u = num(v0), num(v1), unit(v0) or unit(v1)
        if abs(n0) >= 1e9 or abs(n1) >= 1e9:
            # "-inf dB" has no number to ease in: a fade from it sat at -inf until its last tick, and one
            # to it never got there (20.11.2026, PAD silent over bars 41-56). Ease the raw value instead.
            n0, n1, u = params.resolve_value(param, v0), params.resolve_value(param, v1), ""
        steps = max(1, int(round((t1 - t0) / _TICK_BEATS)))
        for k in range(steps):
            x = k / float(steps)
            e = x * x * (3 - 2 * x) if shape in ("ease", "ease-log") else x
            if shape == "ease-log" and n0 > 0 and n1 > 0:
                n = n0 * math.exp(math.log(n1 / n0) * e)
            else:
                n = n0 + (n1 - n0) * e
            out.append((t0 + (t1 - t0) * x, raw(n, u)))
    t_last, v_last = pts[-1]  # the last point exactly as shown: "-inf dB" is the bottom of the range
    out.append((t_last, params.resolve_value(param, v_last)))
    return out


def _automate_lanes(song, plan):
    """A plan's lanes as [{name, param, curve}], each lane {"target": "PAD / Utility / Output"} or the older
    {"track": "PAD", "param": "Utility.Output"}; the curve is _automate_curve's, the one recorded."""
    lanes = []
    for lane in plan:
        if lane.get("target"):
            tg = lom.target(song, lane["target"])
            track, param, name = tg.track, tg.param, lane["target"]
            if param is None:
                raise ValueError("'%s' is not a parameter, volume, pan or send" % name)
        else:
            track = lom.track(song, lane["track"])
            param, name = _automate_param(song, track, lane["param"]), "%s / %s" % (lane["track"], lane["param"])
        if lane.get("clear"):
            if lane.get("points"):
                raise ValueError("'%s': give points or clear, not both" % name)
            a, b = ((0.0, float(song.song_length)) if str(lane["clear"]).strip().lower() == "all"
                    else lom.parse_bars(song, lane["clear"]))
            value = lane.get("value", param.value)  # raw: exactly what it holds now
            points = [[lom.bar_of(song, a), value], [lom.bar_of(song, b), value]]
        elif param == track.mixer_device.volume:
            raise ValueError("'%s': fades go on a Utility's Output, its gain (Marc's rule): add a "
                             "Utility and automate '%s / Utility / Output'" % (name, track.name))
        else:
            points = lane["points"]
        curve = _automate_curve(param, points, lane.get("shape"))
        times = sorted((float(b) - 1) * 4.0 for b, _ in points)
        lanes.append({"name": name, "param": param, "curve": curve, "times": times})
    return lanes


def _written_for(times, now, lead):
    """The plan time a tick at now writes the value of: now, or the end of a jump (two plan points closer than a
    tick, which no tick can draw between) that falls before the next tick, at now + lead. So a jump lands on the
    last tick before its time, up to one tick early, and never on the first tick after it."""
    ends = [t1 for t0, t1 in zip(times, times[1:]) if t1 - t0 < lead and now < t1 <= now + lead]
    return ends[-1] if ends else now


def _automate_check(song, p, ctrl):
    """Read-only, during playback: where the playhead is and, per lane of a plan, what the control holds against the
    plan's curve there (_automate_curve's, the one recorded, eased or not). off is the distance as a fraction of
    the control's range; None for a switch or menu."""
    now = song.current_song_time
    rows = []
    for l in _automate_lanes(song, p["lanes"]):
        prm, curve = l["param"], l["curve"]
        k = bisect.bisect_right([t for t, _ in curve], now)
        if k == 0 or k == len(curve):
            want = curve[0][1] if k == 0 else curve[-1][1]
        else:
            (t0, v0), (t1, v1) = curve[k - 1], curve[k]
            want = v0 + (v1 - v0) * (now - t0) / (t1 - t0) if t1 > t0 else v1
        rows.append({"name": l["name"], "shown": lom.shown(prm), "plan": str(prm.str_for_value(want)),
                     "off": None if prm.is_quantized else abs(prm.value - want) / ((prm.max - prm.min) or 1.0)})
    return {"bar": lom.bar_of(song, now), "playing": bool(song.is_playing), "lanes": rows}


def _automate(song, p, ctrl):
    """Record a plan of lanes into the arrangement, only over the bars that move.

    lanes: [{"target": "TOP LOOP 2 / Auto Filter / Frequency" | "PAD / Utility / Output" | "PAD / send A",
             "points": [[49, "900 Hz"], [57, "20 kHz"]], "shape": "ease-log"}]
    (the older {"track": ..., "param": "Auto Filter.Frequency"} form still works)
    Values are what Live shows ("-12 dB", "40 %") or raw numbers. Bars are 1-based.
    A mixer volume is refused: fades go on a Utility's Output, its gain. {"target": ..., "clear": "41-57" | "all",
    "value": "-4 dB"} records a flat line over those bars (the whole song with "all") at value, or at
    the value the parameter holds now: Live's API cannot delete arrangement automation, so this is
    how a bad lane is undone, mixer volume included.
    A move goes in on Live's ticks, about 10 a second. A ramp follows the playhead; a jump (two points closer than
    a tick) is written on the last tick before its time, so it lands up to one tick (about 0.1 s) early, never late;
    automate_status shows the tick as measured ("tick_beats"). For steps exact to the beat, use the saved route
    (live_automate saved=True).
    Returns at once; automate_status tells progress. Tracks are disarmed while it runs.
    Refused while a track plays Session, Back to Arrangement is lit, or Arrangement Record, its MIDI Overdub
    or Session Overdub is on: Arrangement Record would write more than the automation. And whatever happens,
    the arrangement's clips are compared before and after: a pass that changed them is undone (Live's undo,
    checked after each step) and ends in "error" naming the tracks, "repaired" saying whether it worked.
    """
    if _AUTOMATE.get("state") == "running":
        raise RuntimeError("automate is already running")
    refusal = _record_refusal(song)
    if refusal:
        raise RuntimeError(refusal)
    lanes = _automate_lanes(song, p["lanes"])
    # windows: the spans that hold moves, merged when they touch
    spans = sorted((l["curve"][0][0], l["curve"][-1][0]) for l in lanes)
    windows = []
    for a, b in spans:
        if windows and a <= windows[-1][1] + 4.0:
            windows[-1][1] = max(windows[-1][1], b)
        else:
            windows.append([a, b])
    before = _arrangement(song)
    undo_cap = len(windows) * (2 * len(lanes) + 2)  # per window a seek value and a recording per lane, and a margin
    armed = [t for t in song.tracks if getattr(t, "can_be_armed", False) and t.arm]
    for t in armed:
        t.arm = False
    saved = {"automation_arm": song.session_automation_record, "loop": song.loop}
    song.loop = False
    song.session_automation_record = True
    _AUTOMATE.clear()
    _AUTOMATE.update({"state": "running", "windows": [[a / 4 + 1, b / 4 + 1] for a, b in windows],
                      "window": 0, "lanes": [l["name"] for l in lanes], "ticks": 0})
    state = {"w": 0, "phase": "seek", "touching": False, "last": None, "periods": collections.deque(maxlen=8)}

    def finish(error=None):
        for l in lanes:
            try:
                l["param"].end_gesture()
            except Exception:
                pass
        song.record_mode = False
        song.stop_playing()
        ctrl.schedule_message(3, lambda: guard(error, 0, []))  # a few ticks for Live to lay the take down

    def guard(error, undone, cut):
        """Compare the arrangement with the one before the pass. Changed: undo one step and look again on the next
        tick, up to undo_cap steps; still changed then, every undo is redone, leaving the set as the pass left it."""
        try:
            touched = _touched(before, _arrangement(song))
            cut = cut or touched
            if touched and undone < undo_cap and song.can_undo:
                song.undo()
                return ctrl.schedule_message(1, lambda: guard(error, undone + 1, cut))
            for _ in range(undone if touched else 0):
                song.redo()
            if cut:
                which = "%s (%d track%s)" % (live._listed("'%s'" % n for n in cut), len(cut), "s" if len(cut) > 1 else "")
                error = ("The pass changed the arrangement clips of %s, and %d undos did not bring them back, so they "
                         "were redone: the set is as the pass left it; put those clips back by hand (Live's Undo goes "
                         "back through the pass)" % (which, undone) if touched else
                         "The pass changed the arrangement clips of %s, so it was undone (%d undos): the clips are as "
                         "before, and the automation went with it. Find what made those tracks record (a Session clip, "
                         "Back to Arrangement) and run it again" % (which, undone)) + (
                         " (the pass itself stopped on: %s)" % error if error else "")
                _AUTOMATE.update({"touched": cut, "repaired": not touched})
        except Exception as e:
            error = error or "checking the arrangement after the pass: %s" % e
        restore(error)

    def restore(error):
        song.session_automation_record = saved["automation_arm"]
        song.loop = saved["loop"]
        for l in lanes:  # the seek set values by hand; hand these lanes back to their automation, and
            try:         # leave every other override in the set alone (song.re_enable_automation would not)
                l["param"].re_enable_automation()
            except Exception:
                pass
        for t in armed:
            t.arm = True
        _AUTOMATE.update({"state": "error" if error else "done", "error": error})

    def value_at(curve, now):
        if now <= curve[0][0]:
            return curve[0][1]
        for (t0, v0), (t1, v1) in zip(curve, curve[1:]):
            if t0 <= now < t1:
                return v0
        return curve[-1][1]

    def tick():
        try:
            a, b = windows[state["w"]]
            now = song.current_song_time
            if state["last"] is not None and 0.0 < now - state["last"] < 1.0:  # the beats from the last tick
                state["periods"].append(now - state["last"])
            state["last"] = now
            lead = max(state["periods"]) if state["periods"] else _TICK_S * song.tempo / 60.0
            _AUTOMATE["tick_beats"] = round(lead, 4)
            if state["phase"] == "seek":
                song.start_playing()
                song.current_song_time = max(0.0, a - 4.0)  # one bar of pre-roll
                for l in lanes:
                    l["param"].value = value_at(l["curve"], a)
                state["phase"], state["last"] = "wait", None  # Live moves the playhead on its next tick
            elif state["phase"] == "wait":
                if now >= a - 0.5:
                    song.record_mode = True
                    state["phase"] = "write"
            else:
                written = [_written_for(l["times"], now, lead) for l in lanes]
                if not state["touching"] and max(written) >= a:
                    for l in lanes:
                        l["param"].begin_gesture()
                    state["touching"] = True
                if state["touching"]:
                    odd = _AUTOMATE["ticks"] % 2
                    for lane, t in zip(lanes, written):
                        if lane["curve"][0][0] - _TICK_BEATS <= t <= lane["curve"][-1][0] + _TICK_BEATS:
                            v = value_at(lane["curve"], t)
                            prm = lane["param"]
                            # Live records only a value that changes: a flat lane gets an inaudible
                            # alternating nudge (a millionth of the range), or nothing is written. From
                            # the last point on it holds that point exactly, so a fade ends on -inf.
                            eps = (prm.max - prm.min) * 1e-6 if (odd and not prm.is_quantized
                                                                 and t < lane["curve"][-1][0]) else 0.0
                            prm.value = min(prm.max, max(prm.min, v + eps)) if v + eps <= prm.max else v - eps
                    _AUTOMATE["ticks"] += 1
                if now >= b + 0.25:
                    for l in lanes:
                        l["param"].end_gesture()
                    state["touching"] = False
                    song.record_mode = False
                    song.stop_playing()
                    state["w"] += 1
                    _AUTOMATE["window"] = state["w"]
                    if state["w"] >= len(windows):
                        finish()
                        return
                    state["phase"] = "seek"
            ctrl.schedule_message(1, tick)
        except Exception as e:
            finish(str(e))

    ctrl.schedule_message(1, tick)
    return dict(_AUTOMATE)
