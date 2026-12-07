"""live_stack: a Splice Stack into the set in one call (MCP_Server/stack.py). The page is a fixture written by hand
in the shape of a share page read on 7.12.2026: three layers, one unpitched, one with a pitch offset, one muted."""
import asyncio
import json
from pathlib import Path

import pytest
from mcp.server.fastmcp import FastMCP

from fake_live import Ctrl, Routing, Scene, Track, demo_song, live as handlers, lom
from MCP_Server import stack as S
from MCP_Server.client import Live
from MCP_Server.tools import live as tools

PAGE = (Path(__file__).parent / "fixtures" / "splice_stack_page.html").read_text()
URL = "https://splice.com/sounds/stacks/share/house/light-maybe/98ab3f55"
NAMES = ["rah_drm124_inner.wav", "fsh_126_bass_Dmaj.wav", "025_Chord_120bpm_E.wav"]


@pytest.fixture(autouse=True)
def _no_memory_watch(monkeypatch):
    monkeypatch.setattr(S.live_memory, "live_memory", lambda: None)


def files(folder, names=NAMES):
    for n in names:
        p = folder / "packs" / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"RIFF")
    return [folder]


# --- the page, the names, the gain: no Live --------------------------------------------------------------------

def test_parse_reads_the_stack_and_its_layers():
    s = S.parse(PAGE)
    assert (s["name"], s["bpm"], s["root"], s["scale"]) == ("Light Maybe", 132, "E", "Minor")
    drums, bass, chords = s["layers"]
    assert drums == {"type": "drums", "name": "rah_drm124_inner.wav", "uuid": "aaaa-1111",
                     "pack_path": "Retro_House/drum_loops/rah_drm124_inner.wav", "bpm": 124, "bars": 2,
                     "pitched": False, "pitch": 0, "volume": 1.0, "muted": False}
    assert (bass["pitch"], bass["pitched"], bass["volume"]) == (2, True, 0.5)
    assert (chords["bars"], chords["muted"]) == (8, True)
    with pytest.raises(ValueError, match="no stack in this page"):
        S.parse("<html><script type=\"application/json\" data-sveltekit-fetched>{\"body\": \"{}\"}</script></html>")


@pytest.mark.parametrize("kind, name, track, group", [
    ("drums", "x.wav", "DRUM LOOP", "🥁 DRUMS"), ("percussion", "SS_120_perc_shaker.wav", "SHAKER LOOP", "🥁 DRUMS"),
    ("percussion", "conga_120.wav", "PERC LOOP", "🥁 DRUMS"), ("bass", "x.wav", "BASS LOOP", "🎸 BASS"),
    ("chords", "x.wav", "CHORD LOOP", "🎹 MUSIC"), ("others", "x.wav", "MUSIC LOOP", "🎹 MUSIC"),
    ("synth", "x.wav", "SYNTH LOOP", "🎹 MUSIC"), ("leads", "x.wav", "LEAD LOOP", "🎹 MUSIC"),
    ("vocals", "x.wav", "VOX LOOP", "🎤 VOX"), ("vocal", "x.wav", "VOX LOOP", "🎤 VOX"), ("fx", "x.wav", "FX LOOP", "🌊 FX"),
    ("keys", "x.wav", "MUSIC LOOP", "🎹 MUSIC")])
def test_a_layer_is_named_and_grouped_by_its_role(kind, name, track, group):
    assert S.role({"type": kind, "name": name}) == (track, group)


def test_gain_is_20_log10_of_the_volume():
    assert [S.gain_text(v) for v in (1, 0.5, 0.4356, 0)] == ["0.0 dB", "-6.0 dB", "-7.2 dB", "-inf dB"]


def test_tracks_reuse_an_empty_one_of_the_name_and_number_the_rest():
    tracks = [{"name": "🥁 DRUMS", "kind": "group"}, {"name": "DRUM LOOP", "kind": "audio", "group": "🥁 DRUMS"},
              {"name": "🎹 MUSIC", "kind": "group"}, {"name": "CHORD LOOP", "kind": "audio", "clips": "5-12"},
              {"name": "MUSIC LOOP", "kind": "audio"}, {"name": "🎤 VOX", "kind": "group"},
              {"name": "VOX LOOP", "kind": "audio", "group": "🎤 VOX", "devices": ["EQ Eight"]}]
    layers = [{"type": t, "name": "x.wav"} for t in ("drums", "drums", "chords", "chords", "others", "bass", "vocals")]
    S.assign(layers, tracks, [{"scene": 1, "name": "GROOVE A", "clips": ["MUSIC LOOP"]}])
    assert [(la["track"], la["new"], la["group"]) for la in layers] == [
        ("DRUM LOOP", False, "🥁 DRUMS"), ("DRUM LOOP 2", True, "🥁 DRUMS"),
        ("CHORD LOOP 2", True, "🎹 MUSIC"), ("CHORD LOOP 3", True, "🎹 MUSIC"),   # CHORD LOOP has arrangement clips
        ("MUSIC LOOP 2", True, "🎹 MUSIC"),                                        # MUSIC LOOP has a session clip
        ("BASS LOOP", True, None),                                                 # the set has no 🎸 BASS group
        ("VOX LOOP 2", True, "🎤 VOX")]                                            # VOX LOOP has a device: left alone


def test_files_are_found_by_name_ignoring_case_the_first_root_first(tmp_path):
    (tmp_path / "a" / "deep").mkdir(parents=True)
    (tmp_path / "b").mkdir()
    (tmp_path / "a" / "deep" / "Loop_One.WAV").write_bytes(b"")
    (tmp_path / "b" / "loop_one.wav").write_bytes(b"")
    (tmp_path / "b" / "two.wav").write_bytes(b"")
    found = S.find_files(["loop_one.wav", "two.wav", "three.wav"], [tmp_path / "a", tmp_path / "b", tmp_path / "none"])
    assert found == {"loop_one.wav": str(tmp_path / "a" / "deep" / "Loop_One.WAV"), "two.wav": str(tmp_path / "b" / "two.wav")}


# --- the calls, against a connection that answers by command ---------------------------------------------------

class Conn:
    """Answers by command name (a list: one item per call) and keeps what was sent."""

    def __init__(self, answers):
        self.sent, self.answers = [], dict(answers)

    def send_command(self, name, params=None, timeout=None):
        self.sent.append((name, params))
        a = self.answers.get(name, {})
        return a.pop(0) if isinstance(a, list) else a


def template(after=None):
    scenes = {"scenes": [{"scene": 1, "name": "IDEA", "clips": []}, {"scene": 2, "name": "GROOVE A", "clips": []}]}
    return Conn({"live_scenes": [scenes, {"scenes": [scenes["scenes"][0], dict(scenes["scenes"][1], clips=after or [])]}],
                 "live_overview": {"tracks": [{"name": "🥁 DRUMS", "kind": "group"},
                                              {"name": "DRUM LOOP", "kind": "audio", "group": "🥁 DRUMS"},
                                              {"name": "🎸 BASS", "kind": "group"}, {"name": "🎹 MUSIC", "kind": "group"}]},
                 "live_tracks": [{"track": "BASS LOOP", "group": "🎸 BASS"}, {"track": "CHORD LOOP", "group": "🎹 MUSIC"}]})


def test_the_whole_stack_goes_in_with_these_calls(tmp_path):
    roots = files(tmp_path)
    path = lambda n: str(tmp_path / "packs" / n)
    conn = template(after=[{"track": "DRUM LOOP", "length_bars": 2.0}, {"track": "BASS LOOP", "length_bars": 2.0},
                           {"track": "CHORD LOOP", "length_bars": 7.74}])
    r = S.bring(Live(conn), URL, roots=roots, page=PAGE)
    assert conn.sent == [
        ("live_scenes", {}),
        ("live_overview", {}),
        ("live_transport", {"tempo": 132, "root": "E", "scale": "Minor"}),
        ("live_tracks", {"action": "create", "kind": "audio", "name": "BASS LOOP", "in_group": "🎸 BASS"}),
        ("live_tracks", {"action": "create", "kind": "audio", "name": "CHORD LOOP", "in_group": "🎹 MUSIC"}),
        ("live_set", {"changes": [{"target": t + " / " + k, "value": v} for t in ("DRUM LOOP", "BASS LOOP", "CHORD LOOP")
                                  for k, v in (("output", "SUB LIMITER"), ("volume", "-6 dB"))]}),
        ("live_load", {"track": "DRUM LOOP", "item": path(NAMES[0]), "scene": "GROOVE A",
                       "clip": {"pitch_coarse": 0, "warping": True, "looping": True}}),
        ("live_clips", {"action": "set", "track": "DRUM LOOP", "scene": "GROOVE A",
                        "clip": {"gain": "0.0 dB", "warp_mode": "Beats"}}),
        ("live_load", {"track": "BASS LOOP", "item": path(NAMES[1]), "scene": "GROOVE A",
                       "clip": {"pitch_coarse": 2, "warping": True, "looping": True}}),
        ("live_clips", {"action": "set", "track": "BASS LOOP", "scene": "GROOVE A",
                        "clip": {"gain": "-6.0 dB", "warp_mode": "Complex Pro"}}),
        ("live_load", {"track": "CHORD LOOP", "item": path(NAMES[2]), "scene": "GROOVE A",
                       "clip": {"pitch_coarse": 0, "warping": True, "looping": True, "muted": True}}),
        ("live_clips", {"action": "set", "track": "CHORD LOOP", "scene": "GROOVE A",
                        "clip": {"gain": "-7.2 dB", "warp_mode": "Complex Pro"}}),
        ("live_scenes", {"response_format": "detailed"}),
        ("live_overview", {})]
    assert (r["stack"], r["bpm"], r["key"], r["loaded"], r["missing"]) == ("Light Maybe", 132, "E Minor", True, [])
    assert [(la["track"], la["new"], la["bars_ok"]) for la in r["layers"]] == [
        ("DRUM LOOP", False, True), ("BASS LOOP", True, True), ("CHORD LOOP", True, False)]
    assert r["check"] == ["CHORD LOOP loops 7.74 bars, the stack says 8 (the file is 120 BPM: live_warp sets it straight)"]
    assert "LOOP 7.74 BARS" in S.render(r) and "bars ok" in S.render(r)


def test_the_templates_seat_with_an_eq_is_left_alone_and_a_device_on_a_stack_track_is_reported(tmp_path):
    conn = template(after=[{"track": "DRUM LOOP 2", "length_bars": 2.0}])
    seat = {"name": "DRUM LOOP", "kind": "audio", "group": "🥁 DRUMS", "devices": ["EQ Eight"]}
    conn.answers["live_overview"] = [
        {"tracks": [{"name": "🥁 DRUMS", "kind": "group"}, seat]},
        {"tracks": [{"name": "🥁 DRUMS", "kind": "group"}, seat,   # the new track came with a default device
                    {"name": "DRUM LOOP 2", "kind": "audio", "group": "🥁 DRUMS", "devices": ["Auto Filter"]}]}]
    conn.answers["live_tracks"] = [{"track": "DRUM LOOP 2", "group": "🥁 DRUMS"}]
    r = S.bring(Live(conn), URL, allow_missing=True, roots=files(tmp_path, NAMES[:1]), page=PAGE)
    assert [(p["name"], p["in_group"]) for n, p in conn.sent if n == "live_tracks"] == [("DRUM LOOP 2", "🥁 DRUMS")]
    assert all(p["track"] == "DRUM LOOP 2" for n, p in conn.sent if n in ("live_load", "live_clips"))
    assert r["check"] == ["DRUM LOOP 2 has Auto Filter on it: a stack layer's track carries nothing (an EQ or filter "
                          "there cuts the loop, e.g. its low end); take it off"]


def test_a_missing_file_changes_nothing_in_live_and_is_named(tmp_path):
    roots = files(tmp_path, NAMES[:2])
    conn = template()
    r = S.bring(Live(conn), URL, roots=roots, page=PAGE)
    assert [n for n, _ in conn.sent] == ["live_scenes", "live_overview"]   # reads only
    assert r["loaded"] is False and "1 layer is not on disk" in r["why"] and "Splice credit" in r["why"]
    assert r["missing"] == [{"uuid": "cccc-3333", "name": NAMES[2], "pack_path": "Deep_House/Grooves/" + NAMES[2],
                             "type": "chords"}]
    assert "missing: 025_Chord_120bpm_E.wav  (chords, asset cccc-3333)" in S.render(r)


def test_allow_missing_loads_the_layers_that_are_there(tmp_path):
    conn = template(after=[{"track": "DRUM LOOP", "length_bars": 2.0}, {"track": "BASS LOOP", "length_bars": 2.0}])
    r = S.bring(Live(conn), URL, allow_missing=True, roots=files(tmp_path, NAMES[:2]), page=PAGE)
    assert [p["track"] for n, p in conn.sent if n == "live_load"] == ["DRUM LOOP", "BASS LOOP"]
    assert [p["name"] for n, p in conn.sent if n == "live_tracks"] == ["BASS LOOP"]
    assert r["loaded"] is True and len(r["missing"]) == 1 and "check" not in r


def test_dry_run_and_an_unknown_scene_change_nothing(tmp_path):
    conn = template()
    r = S.bring(Live(conn), URL, dry_run=True, roots=files(tmp_path), page=PAGE)
    assert [n for n, _ in conn.sent] == ["live_scenes", "live_overview"]
    assert r["loaded"] is False and r["why"].startswith("dry run") and r["layers"][1]["track"] == "BASS LOOP"
    conn = template()
    with pytest.raises(ValueError, match="no scene 'DROP'; the set has 'IDEA', 'GROOVE A'"):
        S.bring(Live(conn), URL, scene="DROP", roots=files(tmp_path), page=PAGE)
    assert [n for n, _ in conn.sent] == ["live_scenes"]


def test_the_sets_own_samples_folder_is_searched_and_the_page_fetched(tmp_path, monkeypatch):
    files(tmp_path / "Project" / "Samples" / "Imported", NAMES)
    monkeypatch.setattr(S, "ROOTS", (str(tmp_path / "nothing"),))
    monkeypatch.setattr(S, "fetch", lambda url: PAGE if url == URL else "")
    conn = template()
    conn.answers["lom_get"] = {"value": str(tmp_path / "Project" / "Light Maybe.als")}
    r = S.bring(Live(conn), URL, dry_run=True)
    assert conn.sent[0] == ("lom_get", {"path": "file_path"}) and r["missing"] == []


# --- the same job through the Remote Script's own handlers, on the fake set --------------------------------------

class Handlers:
    """A connection that runs each command in the Remote Script's handler on a fake Song."""

    COMMANDS = {"live_overview": handlers.overview, "live_scenes": handlers.scenes, "live_tracks": handlers.tracks,
                "live_set": handlers.set_values, "live_load": handlers.load, "live_clips": handlers.clips,
                "live_transport": handlers.transport, "lom_get": lom.lom_get}

    def __init__(self, song):
        self.song, self.sent = song, []

    def send_command(self, name, params=None, timeout=None):
        self.sent.append(name)
        return self.COMMANDS[name](self.song, params or {}, Ctrl())


def template_song():
    song = demo_song()
    song.scenes = [Scene("IDEA"), Scene("GROOVE A")]
    song.root_note, song.scale_name, song.scale_names = 0, "Major", ["Major", "Minor", "Dorian"]
    for name in ("🥁 DRUMS", "🎸 BASS", "🎹 MUSIC"):
        group, inside = Track(name), Track(name.split()[1] + " SEAT", audio=True)
        group.is_foldable, inside.is_grouped, inside.group_track = True, True, group
        song.tracks += [group, inside]
    song.tracks[-5].name = "DRUM LOOP"   # the template's own, empty
    make = song.create_audio_track

    def create(i):   # a new track offers the template's SUB LIMITER as an output, as in the real set
        make(i)
        song.tracks[i].available_output_routing_types.append(Routing("SUB LIMITER"))
    song.create_audio_track = create
    song.tracks[-5].available_output_routing_types.append(Routing("SUB LIMITER"))
    return song


def test_the_remote_script_takes_every_call_and_the_set_ends_up_as_the_stack(tmp_path):
    song = template_song()
    r = S.bring(Live(Handlers(song)), URL, roots=files(tmp_path), page=PAGE)
    by = {t.name: t for t in song.tracks}
    assert (song.tempo, song.root_note, song.scale_name) == (132, 4, "Minor")
    assert by["BASS LOOP"].group_track.name == "🎸 BASS" and by["CHORD LOOP"].group_track.name == "🎹 MUSIC"
    for name, pitch, gain, mode, muted in (("DRUM LOOP", 0, 0.0, 0, False), ("BASS LOOP", 2, -6.0, 6, False),
                                           ("CHORD LOOP", 0, -7.2, 6, True)):
        t = by[name]
        clip = t.clip_slots[1].clip
        assert t.output_routing_type.display_name == "SUB LIMITER" and lom.shown(t.mixer_device.volume) == "-6.0 dB"
        assert (clip.pitch_coarse, clip.warp_mode, clip.muted) == (pitch, mode, muted)
        assert float(clip.gain_display_string.split()[0]) == gain
        assert clip.warping and clip.looping and not t.clip_slots[0].has_clip
    # the fake's audio clips are all 2 bars long: the 8-bar chord layer is the one reported
    assert [la["bars_ok"] for la in r["layers"]] == [True, True, False]
    assert r["check"][0].startswith("CHORD LOOP loops 2.0 bars, the stack says 8")


def test_on_the_fake_set_a_seat_with_an_eq_keeps_no_clip_and_the_loop_goes_on_a_clean_track(tmp_path):
    from fake_live import eq_eight

    song = template_song()
    seat = next(t for t in song.tracks if t.name == "DRUM LOOP")
    seat.devices.append(eq_eight())
    r = S.bring(Live(Handlers(song)), URL, allow_missing=True, roots=files(tmp_path, NAMES[:1]), page=PAGE)
    new = next(t for t in song.tracks if t.name == "DRUM LOOP 2")
    assert not seat.clip_slots[1].has_clip and new.clip_slots[1].has_clip and not new.devices
    assert new.group_track.name == "🥁 DRUMS" and r["layers"][0]["track"] == "DRUM LOOP 2" and "check" not in r


# --- the MCP face ---------------------------------------------------------------------------------------------

def test_live_stack_is_a_tool_that_returns_the_report(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "fetch", lambda url: PAGE)
    monkeypatch.setattr(S, "ROOTS", tuple(files(tmp_path)))
    m = FastMCP("test")
    conn = template()
    tools.register(m, lambda: conn)
    content = asyncio.run(m.call_tool("live_stack", {"url": URL, "dry_run": True}))
    text = content[0][0].text if isinstance(content, tuple) else content[0].text
    r = json.loads(text)
    assert r["stack"] == "Light Maybe" and r["loaded"] is False and [la["track"] for la in r["layers"]] == [
        "DRUM LOOP", "BASS LOOP", "CHORD LOOP"]
