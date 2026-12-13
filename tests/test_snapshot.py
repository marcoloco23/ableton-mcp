"""What changed since the last read (live_changes, live_overview's changed_since_last_read) and the seat map
(live_seats), on the fake Live: the Remote Script's live_snapshot read, stored and diffed by MCP_Server/snapshot.py.

13.12.2026: Marc swapped Simpler samples, muted and unmuted tracks and added and removed tracks by hand between turns,
and the assistant worked on from its last picture of the set."""
import json
import types

import pytest

from fake_live import Clip, Ctrl, Device, Scene, Slot, Track, live
from MCP_Server import snapshot as S


def simpler(path):
    d = Device("Simpler", class_name="OriginalSimpler", type=1)
    d.sample = types.SimpleNamespace(file_path=path) if path else None
    return d


def midi(name, bars=1):
    return Slot(Clip(name, 0.0, 4.0 * bars))


def audio(name, path, bars=4):
    c = Clip(name, 0.0, 4.0 * bars)
    c.is_audio_clip, c.is_midi_clip, c.file_path = True, False, path
    return Slot(c)


def in_group(group, *tracks):
    for t in tracks:
        t.is_grouped, t.group_track = True, group
    return [group] + list(tracks)


def drum_song():
    """🥁 DRUMS with a kick, two closed hats (one muted), a hat loop, vinyl drums, a dead perc seat and an empty clap
    seat; then a pad and its case twin outside the group. Scenes GROOVE A and BREAK."""
    group = Track("🥁 DRUMS")
    group.is_foldable = True
    kick = Track("D Kick", [simpler("/s/KICK.wav")], [Clip("kick", 0.0, 64.0)])
    hat1 = Track("D Hihat Closed 1", [simpler("/s/HAT 1.wav")])
    hat2 = Track("D Hihat Closed 2", [simpler("/s/HAT 2.wav")])
    loop = Track("HH LOOP", audio=True)
    vinyl = Track("VINYL DRUMS", audio=True)
    perc = Track("D Perc", [simpler("/s/PERC.wav")])
    clap = Track("D Clap", [simpler("/s/CLAP.wav")])
    kick.clip_slots = [midi("Kick"), Slot()]
    hat1.clip_slots = [midi("Hat 1"), Slot()]
    hat2.clip_slots = [midi("Hat 2"), Slot()]
    loop.clip_slots = [audio("HH LOOP", "/s/HH LOOP 126.wav"), Slot()]
    vinyl.clip_slots = [audio("Vinyl", "/s/VINYL DRUMS.wav", bars=8), Slot()]
    hat1.mute = perc.mute = True
    tracks = in_group(group, kick, hat1, hat2, loop, vinyl, perc, clap) + [Track("PAD", [Device("Serum 2", type=1)]),
                                                                         Track("Pad", audio=True)]
    tracks[-2].clip_slots = [Slot(), midi("Chords", bars=4)]
    tracks[-1].clip_slots = [Slot(), audio("pad", "/s/pad.wav")]
    from fake_live import Song
    song = Song(tracks, [Track("A-Reverb", sends=())])
    song.scenes = [Scene("GROOVE A"), Scene("BREAK")]
    song.file_path = "/Users/x/Music/Ableton/Projects/Active/2026-12-13 — Groove/Groove.als"
    return song


def named(song, name):
    return next(t for t in song.tracks if t.name == name)


def read(song):
    return live.snapshot(song, {}, Ctrl())


def changes(song):
    return S.changes(read(song))


def test_the_snapshot_is_one_small_read_per_track():
    snap = read(drum_song())
    kick = snap["tracks"][1]
    assert kick == {"name": "D Kick", "kind": "midi", "group": "🥁 DRUMS", "mute": False, "solo": False,
                    "volume": "0.0 dB", "output": "Master", "devices": ["Simpler"], "instrument": "Simpler",
                    "samples": ["KICK.wav"], "session": [[1, "Kick", 1.0]], "arrangement": 1, "files": []}
    assert snap["tracks"][5]["files"] == ["VINYL DRUMS.wav"] and snap["scenes"] == ["GROOVE A", "BREAK"]
    assert snap["set"].endswith("Groove.als") and snap["returns"][0]["name"] == "A-Reverb"
    assert len(json.dumps(S.normalize(snap))) < 4000  # small: a few facts per track


def test_the_first_read_only_stores_and_an_unchanged_set_says_nothing(_snapshots_in_tmp):
    song = drum_song()
    first = changes(song)
    assert first == {"set": "Groove.als", "first_read": True, "changes": []}
    assert (_snapshots_in_tmp / "Groove.json").exists()
    assert changes(song) == {"set": "Groove.als", "first_read": False, "changes": []}


def test_hand_edits_come_back_as_plain_lines():
    song = drum_song()
    changes(song)
    named(song, "D Kick").devices[0].sample.file_path = "/s/HOLD DA PHONE KICK.wav"  # a sample swapped in the Simpler
    named(song, "D Hihat Closed 1").mute = False
    named(song, "VINYL DRUMS").clip_slots[0] = Slot()                                   # its GROOVE A clip deleted
    named(song, "HH LOOP").mixer_device.volume.value = 0.25
    named(song, "D Clap").devices.append(Device("Saturator"))
    named(song, "PAD").name = "STAB"                                                     # renamed, nothing else
    song.tracks.remove(named(song, "D Perc"))
    bus = Track("DRUM BUS", audio=True)
    song.tracks.insert(1, bus)
    song.tempo = 126.0
    assert changes(song)["changes"] == [
        "tempo 124 → 126",
        "track renamed: PAD → STAB",
        "track removed: D Perc",
        "track added: DRUM BUS",
        "D Kick: sample KICK.wav → HOLD DA PHONE KICK.wav",
        "D Hihat Closed 1: unmuted",
        "HH LOOP: volume 0.0 dB → -6.0 dB",
        "VINYL DRUMS: clip 'Vinyl' in GROOVE A removed",
        "VINYL DRUMS: audio file removed: VINYL DRUMS.wav",
        "D Clap: device added: Saturator",
    ]
    assert changes(song)["changes"] == []  # stored: the next read compares with this one


def test_clips_added_changed_moved_into_a_group_and_arrangement_counts():
    song = drum_song()
    changes(song)
    hat2 = named(song, "D Hihat Closed 2")
    hat2.clip_slots[1] = midi("Hat break", bars=2)
    hat2.clip_slots[0] = midi("Hat 2b", bars=2)
    named(song, "D Kick").arrangement_clips.append(Clip("kick", 64.0, 128.0))
    pad = named(song, "Pad")
    pad.is_grouped, pad.group_track = True, named(song, "🥁 DRUMS")
    named(song, "D Clap").devices.insert(0, Device("EQ Eight"))
    named(song, "D Clap").devices.reverse()
    assert changes(song)["changes"] == [
        "D Kick: arrangement clips 1 → 2",
        "D Hihat Closed 2: clip in GROOVE A: 'Hat 2' 1 bar → 'Hat 2b' 2 bars",
        "D Hihat Closed 2: clip 'Hat break' in BREAK added (2 bars)",
        "D Clap: device added: EQ Eight",
        "Pad: moved into group 🥁 DRUMS",
    ]
    named(song, "D Clap").devices.reverse()
    assert changes(song)["changes"] == ["D Clap: devices reordered: EQ Eight, Simpler"]


def test_a_renamed_scene_is_one_line_not_every_clip_again():
    song = drum_song()
    changes(song)
    song.scenes[0].name = "GROOVE B"
    assert changes(song)["changes"] == ["scene renamed: GROOVE A → GROOVE B"]
    song.create_scene(0)
    song.scenes[0].name = "INTRO"
    assert changes(song)["changes"] == ["scene added: INTRO"]


def test_another_set_under_the_same_name_or_an_untitled_set_starts_again(_snapshots_in_tmp):
    song = drum_song()
    changes(song)
    song.file_path = "/elsewhere/Groove.als"
    named(song, "D Kick").mute = True
    assert changes(song)["first_read"] is True  # same file name, another set: nothing compared
    song.file_path = ""
    assert changes(song) == {"set": "untitled", "first_read": True, "changes": []}
    assert (_snapshots_in_tmp / "untitled.json").exists()


# --- the seat map ---------------------------------------------------------------------------------------------

def test_the_seat_map_of_a_group_flags_layers_dead_and_empty_seats():
    m = S.seats(read(drum_song()), group="🥁 drums")  # a group by name, ignoring case
    assert m["group"] == "🥁 DRUMS"
    rows = {r["track"]: r for r in m["seats"]}
    assert list(rows) == ["D Kick", "D Hihat Closed 1", "D Hihat Closed 2", "HH LOOP", "VINYL DRUMS", "D Perc", "D Clap"]
    assert rows["D Kick"] == {"track": "D Kick", "role": "kick", "plays": "KICK.wav", "scenes": ["GROOVE A"],
                              "arrangement": True, "output": "Master"}
    assert rows["D Hihat Closed 1"]["muted"] is True and rows["D Hihat Closed 1"]["role"] == "hat"
    assert (rows["HH LOOP"]["role"], rows["HH LOOP"]["plays"]) == ("hat", "HH LOOP 126.wav")
    assert rows["VINYL DRUMS"]["role"] == "loop" and rows["D Clap"]["role"] == "clap"
    assert m["flags"] == [
        {"check": "same role", "text": "2 hats play in GROOVE A: D Hihat Closed 2, HH LOOP (a layer, or one too many?)"},
        {"check": "dead seat", "text": "muted, no clip in any scene or the arrangement: D Perc"},
        {"check": "empty seat", "text": "an instrument loaded, no clip anywhere (use the seat before adding a track): "
                                        "D Clap (Simpler)"},
    ]


def test_the_whole_set_also_names_tracks_alike_ignoring_case_and_a_muted_group_silences_its_layers():
    song = drum_song()
    m = S.seats(read(song))
    assert {"check": "name collision", "text": "2 tracks named alike ignoring case: 'PAD', 'Pad'"} in m["flags"]
    assert m["seats"][0]["role"] == "bus" and m["seats"][0]["plays"] == "its tracks"
    named(song, "🥁 DRUMS").mute = True
    assert not [f for f in S.seats(read(song))["flags"] if "GROOVE A" in f["text"]]
    with pytest.raises(ValueError, match="no group 'KEYS'. Groups: 🥁 DRUMS"):
        S.seats(read(song), group="KEYS")


@pytest.mark.parametrize("name, sources, role", [
    ("D Kick", [], "kick"), ("Hihat Closed 1", [], "hat"), ("OPEN HAT", [], "open hat"), ("Hihat Open", [], "open hat"),
    ("SNARE ROLL", [], "fx"), ("KICK ROLL", [], "fx"), ("CLAP", [], "clap"), ("SHAKER LOOP", [], "perc"),
    ("DRUM LOOP", [], "loop"), ("VINYL DRUMS", [], "loop"), ("BASS LOOP", [], "bass"), ("CHORD LOOP", [], "music"),
    ("VOX LOOP", [], "vocal"), ("SUB", [], "bass"), ("SERUM BASS", [], "bass"), ("PAD / STAB", [], "music"),
    ("VINYL BED", [], "fx"), ("DRUM BUS", [], "bus"), ("MIDI 3", ["Tight_Rim_04.wav"], "snare"),
    ("Audio 2", ["HOLD DA PHONE KICK.wav"], "kick"), ("MIDI 1", [], "?"),
])
def test_roles_are_guessed_from_the_name_then_the_samples(name, sources, role):
    assert S.role(name, "midi", sources) == role


# --- through the tools ----------------------------------------------------------------------------------------

def tools_on(song):
    import asyncio
    from mcp.server.fastmcp import FastMCP
    from handlers import dispatch
    from MCP_Server.tools import live as tools

    sent = []

    class Conn:
        def send_command(self, name, params=None, timeout=None):
            sent.append(name)
            return dispatch.execute(name, params or {}, song, Ctrl())

    m = FastMCP("t")
    tools.register(m, lambda: Conn())

    def call(name, **args):
        res = asyncio.run(m.call_tool(name, args))
        return json.loads((res[0] if isinstance(res, tuple) else res)[0].text)
    return call, sent


def test_live_overview_says_what_changed_first_and_audits_the_seats():
    song = drum_song()
    call, sent = tools_on(song)
    r = call("live_overview")
    assert list(r)[0] == "changed_since_last_read" and r["changed_since_last_read"] == []
    assert sent == ["live_overview", "live_snapshot"]
    assert "dead seats (muted, no clip in any scene or the arrangement: D Perc): live_seats maps every seat" in r["audit"]
    assert any("'PAD', 'Pad'" in a for a in r["audit"])
    named(song, "D Hihat Closed 1").mute = False
    r = call("live_overview")
    assert r["changed_since_last_read"] == ["D Hihat Closed 1: unmuted"]
    assert call("live_changes") == {"set": "Groove.als", "first_read": False, "changes": []}
    seats = call("live_seats", group="🥁 DRUMS")
    assert seats["flags"][0]["text"].startswith("3 hats play in GROOVE A: D Hihat Closed 1, D Hihat Closed 2, HH LOOP")


def test_a_remote_script_without_live_snapshot_leaves_the_overview_whole():
    from handlers import dispatch
    from MCP_Server.connection import AbletonError
    from MCP_Server.tools import live as tools
    import asyncio
    from mcp.server.fastmcp import FastMCP

    class Old:  # a Remote Script from before live_snapshot: Live answers "Unknown command"
        def send_command(self, name, params=None, timeout=None):
            if name == "live_snapshot":
                raise AbletonError("Unknown command: live_snapshot.")
            return {"tempo": 124.0, "tracks": []}

    m = FastMCP("t")
    tools.register(m, lambda: Old())
    res = asyncio.run(m.call_tool("live_overview", {}))
    r = json.loads((res[0] if isinstance(res, tuple) else res)[0].text)
    assert r["changed_since_last_read"] == ["not read: Unknown command: live_snapshot."] and r["tempo"] == 124.0
    with pytest.raises(ValueError, match="runs in the MCP server"):
        dispatch.resolve("live_changes", {})
    assert dispatch.categories("live_snapshot", {}) == set()  # a read: no safety category
