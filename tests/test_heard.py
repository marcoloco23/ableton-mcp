"""live_heard: per track, heard or not and why not, for the playhead's bar, any bars, or a Session scene as if fired.
"In the set" is not "heard": the CLAP stayed muted through four A/B rounds, the Stank Face demo went up with the stab
and the vocal muted, and on 29.11.2026 an arrangement was built with the vocals muted (roadmap W1.6, critique H)."""
import asyncio
import json

import pytest

from fake_live import AudioClip, Clip, Ctrl, Device, Note, Param, Routing, Slot, Track, db, demo_song, live, take_input
from handlers import dispatch


@pytest.fixture
def song():
    """The demo set with a 🥁 DRUMS group (KICK, CLAP) playing bars 49-52, beside SERUM BASS (notes in 49-50)."""
    song = demo_song()
    group = Track("🥁 DRUMS")
    group.is_foldable, group.can_be_armed = True, False
    kick = Track("KICK", [Device("Drum Rack", type=1)], [Clip("kick", 192.0, 208.0, [Note(36, k, 0.25) for k in range(16)])])
    clap = Track("CLAP", [Device("Simpler", type=1)],
                 [Clip("clap", 192.0, 208.0, [Note(39, 1.0 + 2 * k, 0.25) for k in range(8)])])
    for t in (kick, clap):
        t.is_grouped, t.group_track = True, group
    song.tracks[2:2] = [group, kick, clap]
    return song


def heard(song, **p):
    return live.heard(song, p, Ctrl())


def track(song, name):
    return next(t for t in song.tracks if t.name == name)


def names(rows):
    return [r["track"] for r in rows]


def test_every_track_is_heard_silent_or_idle_with_why(song):
    track(song, "CLAP").mute = True
    h = heard(song, bars="49-52")
    assert h["where"] == "bars 49-52" and "warnings" not in h
    assert h["heard"] == [{"track": "SERUM BASS", "volume": "0.0 dB"},
                          {"track": "KICK", "volume": "0.0 dB", "group": "🥁 DRUMS"}]
    assert h["silent"] == [{"track": "CLAP", "why": "track muted"}]
    assert h["idle"] == ["BASS MID", "DRUMS", "PAD / STAB", "Drums", "Drums"]  # nothing to play in 49-52


def test_a_muted_group_silences_its_tracks_and_says_so(song):
    track(song, "🥁 DRUMS").mute = True
    h = heard(song, bars="49-52")
    assert h["silent"] == [{"track": "KICK", "why": "group '🥁 DRUMS' muted"},
                           {"track": "CLAP", "why": "group '🥁 DRUMS' muted"}]
    assert names(h["heard"]) == ["SERUM BASS"]


def test_a_solo_elsewhere_is_the_reason_and_the_warning(song):
    track(song, "KICK").solo = True
    for t in song.tracks:
        t.muted_via_solo = t.name not in ("KICK", "🥁 DRUMS")  # Live's own answer, read as is
    h = heard(song, bars="49-52")
    assert h["warnings"][0].startswith("SOLO IS ON: 'KICK' soloed")
    assert {"track": "CLAP", "why": "solo elsewhere: 'KICK' soloed"} in h["silent"] and names(h["heard"]) == ["KICK"]


def test_a_fader_an_instrument_and_a_utility_that_let_nothing_through(song):
    track(song, "KICK").mixer_device.volume.value = 0.0
    track(song, "SERUM BASS").devices[0].parameters[0].value = 0.0  # Serum 2's Device On
    utility = Device("Fade", [Param("Gain", db, value=0.0), Param("Mute", items=["Off", "On"])], class_name="StereoGain")
    track(song, "CLAP").devices.append(utility)
    why = dict((r["track"], r["why"]) for r in heard(song, bars="49-52")["silent"])
    assert why == {"KICK": "track fader at -inf dB", "SERUM BASS": "track with its instrument 'Serum 2' off",
                   "CLAP": "track shut by Utility 'Fade' gain -inf dB (at the playhead: automation may move it)"}
    utility.parameters[1].value = 0.5  # gain back to 0 dB, Mute on
    utility.parameters[2].value = 1.0
    assert heard(song, bars="49-52")["silent"][-1]["why"].startswith("track shut by Utility 'Fade' Mute on")


def test_a_group_fader_at_minus_inf_silences_its_tracks(song):
    track(song, "🥁 DRUMS").mixer_device.volume.value = 0.0
    assert heard(song, bars="49-52")["silent"][0] == {"track": "KICK", "why": "group '🥁 DRUMS' fader at -inf dB"}


def test_the_output_sends_only_no_output_or_to_a_muted_track(song):
    serum, bass_mid = track(song, "SERUM BASS"), track(song, "BASS MID")
    serum.output_routing_type = Routing("Sends Only")
    assert heard(song, bars="49-50")["silent"] == [
        {"track": "SERUM BASS", "why": "track output Sends Only, and no send reaches an unmuted return"}]
    serum.mixer_device.sends[0].value = 0.5
    assert heard(song, bars="49-50")["silent"][0]["why"] == (
        "track output Sends Only: only send A-Reverb 0.0 dB reaches the master")
    serum.output_routing_type = Routing("No Output")
    assert heard(song, bars="49-50")["silent"][0]["why"] == "track output No Output"
    serum.output_routing_type = Routing("BASS MID", bass_mid)
    assert names(heard(song, bars="49-50")["heard"]) == ["SERUM BASS", "KICK", "CLAP"]
    bass_mid.mute = True
    assert heard(song, bars="49-50")["silent"][0] == {"track": "SERUM BASS",
                                                      "why": "its output goes to 'BASS MID', which is muted"}


def test_a_muted_clip_and_monitor_in_over_the_tracks_own_clips(song):
    track(song, "CLAP").arrangement_clips[0].muted = True
    take_input(track(song, "KICK"), "Resampling")  # monitor In: it plays its input, not its clips
    track(song, "KICK").input_routing_type = Routing("Ext. In")
    track(song, "KICK").input_routing_channel = Routing("1/2")
    why = dict((r["track"], r["why"]) for r in heard(song, bars="49-52")["silent"])
    assert why == {"CLAP": "clip muted: 'clap'",
                   "KICK": "monitor In: it plays its input (Ext. In / 1/2), and its own clips are silenced"}


def test_a_track_heard_through_its_input_says_via(song):
    take_input(track(song, "BASS MID"), track(song, "SERUM BASS"))
    row = heard(song, bars="49-52")["heard"][0]
    assert row == {"track": "BASS MID", "volume": "0.0 dB", "via": "SERUM BASS"}


def test_the_midi_effects_the_notes_pass_are_named(song):
    serum = track(song, "SERUM BASS")
    serum.devices[:0] = [Device("Chord", type=4), Device("Pitch", type=4)]
    serum.devices[1].parameters[0].value = 0.0  # Pitch off: the notes pass it unchanged
    assert heard(song, bars="49-52")["heard"][0]["notes_pass"] == ["Chord"]


def test_offline_media_is_not_heard(song, tmp_path):
    vox = Track("VOX", audio=True)
    clip = AudioClip("vox", 192.0, 8.0, tempo=124.0)
    clip.file_path = str(tmp_path / "Vox Take 3.wav")
    vox.arrangement_clips = [clip]
    song.tracks.append(vox)
    assert heard(song, bars="49-52")["silent"] == [{"track": "VOX", "why": "offline media: Vox Take 3.wav"}]
    (tmp_path / "Vox Take 3.wav").write_bytes(b"RIFF")
    assert "VOX" in names(heard(song, bars="49-52")["heard"])


# --- Session clips in the arrangement's place ------------------------------------------------

def test_a_track_playing_a_session_clip_is_heard_from_it_not_from_the_arrangement(song):
    kick = track(song, "KICK")
    kick.clip_slots[1] = Slot(Clip("LOOP B", 0.0, 4.0, [Note(36, 0.0, 1.0)]))
    kick.playing_slot_index = 1
    h = heard(song, bars="1-4")  # the arrangement has no kick here; the Session clip plays on
    assert h["heard"] == [{"track": "KICK", "volume": "0.0 dB", "group": "🥁 DRUMS",
                           "session": "plays Session clip 'LOOP B' (scene 2), not the arrangement"}]
    kick.clip_slots[1].clip.notes = []
    assert heard(song, bars="49-52")["silent"][0] == {
        "track": "KICK", "why": "Session clip 'LOOP B' (scene 2) overrides the arrangement, and plays nothing"}


def test_a_track_stopped_in_session_does_not_play_the_arrangement(song):
    song.back_to_arranger = True
    track(song, "CLAP").playing_slot_index = -2  # the Clip Stop slot
    h = heard(song, bars="49-52")
    assert h["silent"] == [{"track": "CLAP", "why": "stopped in Session (Back to Arrangement is lit): it does not "
                                                    "play its arrangement clips until Back to Arrangement"}]
    assert h["warnings"] == ["Back to Arrangement is lit: tracks that played or were stopped in Session do not follow "
                             "the arrangement (CLAP); Live's API names only those playing a Session clip now. Press "
                             "Back to Arrangement before a take or an A/B"]


def test_back_to_arrangement_lit_with_no_track_named_still_warns(song):
    song.back_to_arranger = True
    assert "follow the arrangement; Live's API names only" in heard(song, bars="49-52")["warnings"][0]


# --- a scene as if fired, the playhead, tracks ----------------------------------------------

def test_a_scene_as_if_fired(song):
    for name, clip in [("KICK", Clip("kick", 0.0, 4.0, [Note(36, 0.0, 1.0)])),
                       ("CLAP", Clip("clap", 0.0, 4.0, [Note(39, 1.0, 1.0)], muted=True)),
                       ("PAD / STAB", Clip("empty", 0.0, 4.0)),
                       ("SERUM BASS", Clip("bass", 0.0, 4.0, [Note(38, 0.0, 1.0)]))]:
        track(song, name).clip_slots[1] = Slot(clip)
    take_input(track(song, "BASS MID"), track(song, "SERUM BASS"))
    track(song, "SERUM BASS").mute = True  # Post FX: it still feeds BASS MID
    h = heard(song, scene="Groove")
    assert h["where"] == "scene 2 'Groove', as if it were fired"
    assert names(h["heard"]) == ["BASS MID", "KICK"] and h["heard"][0]["via"] == "SERUM BASS"
    assert h["silent"] == [{"track": "SERUM BASS", "why": "track muted"}, {"track": "CLAP", "why": "clip muted: 'clap'"}]
    assert h["idle"] == ["DRUMS", "PAD / STAB", "Drums", "Drums"]  # no clip, or a clip with no notes
    assert heard(song, scene=1)["heard"] == []  # the top scene is empty


def test_no_bars_is_the_bar_at_the_playhead(song):
    song.current_song_time = 197.0  # bar 50, beat 2: SERUM BASS's last note
    track(song, "CLAP").mute = True
    h = heard(song)
    assert h["where"] == "bar 50, where the playhead is (stopped)"
    assert names(h["heard"]) == ["SERUM BASS", "KICK"] and names(h["silent"]) == ["CLAP"]
    song.current_song_time = 202.0  # bar 51: the bass is done
    assert names(heard(song)["heard"]) == ["KICK"]


def test_tracks_narrows_the_answer_and_a_group_brings_its_tracks(song):
    track(song, "CLAP").mute = True
    h = heard(song, bars="49-52", tracks=["🥁 DRUMS"])
    assert names(h["heard"]) == ["KICK"] and names(h["silent"]) == ["CLAP"] and h["idle"] == []
    with pytest.raises(LookupError, match="no track 'CLAPP'"):
        heard(song, bars="49-52", tracks=["CLAPP"])


def test_bars_and_scene_together_are_refused(song):
    with pytest.raises(ValueError, match="not both"):
        heard(song, bars="49-52", scene="Groove")


def test_the_master_at_minus_inf_is_a_warning(song):
    song.master_track.mixer_device.volume.value = 0.0
    assert heard(song, bars="49-52")["warnings"] == ["The master's fader is at -inf dB: nothing reaches the speakers"]


# --- the overview's line, dispatch, the MCP tool ---------------------------------------------

def test_the_overview_says_what_is_heard_at_the_playhead(song):
    song.current_song_time = 192.0
    track(song, "CLAP").mute = True
    o = live.overview(song, {}, Ctrl())
    assert o["heard"] == ("bar 49 (the playhead): 2 tracks reach the master; 1 plays there and is not heard: "
                          "CLAP (track muted). live_heard says it for any bars or a scene")
    song.current_song_time = 0.0
    assert live.overview(song, {}, Ctrl())["heard"].startswith("bar 1 (the playhead): 0 tracks reach the master. ")
    assert list(o)[:2] == ["audit", "heard"]  # after the audit lines, before the set


def test_live_heard_is_a_dispatched_long_command(song):
    assert dispatch.execute("live_heard", {"bars": "49-52"}, song, Ctrl())["where"] == "bars 49-52"
    assert dispatch.timeout("live_heard") == 60.0


def test_the_mcp_tool_forwards_one_command():
    from mcp.server.fastmcp import FastMCP

    from MCP_Server.tools import live as tools

    class Conn:
        sent = []

        def send_command(self, name, params=None, timeout=None):
            self.sent.append((name, params, timeout))
            return {"where": "bars 49-64", "heard": [], "silent": [], "idle": []}

    m, conn = FastMCP("test"), Conn()
    tools.register(m, lambda: conn)
    asyncio.run(m.call_tool("live_heard", {"bars": "49-64", "tracks": ["CLAP"]}))
    assert conn.sent == [("live_heard", {"bars": "49-64", "tracks": ["CLAP"]}, 65.0)]
