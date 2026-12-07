"""Live starts at its insert marker (Song.start_time), not at the playhead. 7.12.2026, a real set:
live_transport(position_bar=77, play=True) and live_meters("77-80") played bar 157, where the marker sat, and the
meters read every track silent past the END locator. Every path that positions and plays now puts the marker
there too (lom.seek / lom.play_from), checks where Live plays, and puts the marker and the playhead back."""
import pytest

from fake_live import Ctrl, Device, Param, Slot, Song, Clip, Transport, db, demo_song, lom
from handlers import dispatch, session

MARKER = 624.0  # bar 157


class PlaysElsewhere(Song):
    """A Live that plays at the old marker whatever is asked: neither the marker nor a jump moves it."""

    def tick(self):
        Song.tick(self)
        if self.is_playing and self.current_song_time < 600.0:
            self.current_song_time = MARKER


@pytest.fixture
def song():
    s = demo_song()
    s.tracks[3].devices.append(Device("Utility", [Param("Output", db, value=0.5)]))  # PAD / STAB
    s.start_time, s.current_song_time = MARKER, 6.0
    yield s
    dispatch._AUTOMATE.clear()


def transport(song, **p):
    return dispatch.execute("live_transport", p, song, Ctrl())


def test_position_and_play_starts_at_the_bar_not_at_the_insert_marker(song):
    r = transport(song, position_bar=77, play=True)
    song.tick()  # Live starts on its next tick, at the marker
    assert song.is_playing and song.current_song_time == 304.0 and r["position_bar"] == 77


def test_a_position_set_while_stopped_is_where_a_later_play_starts(song):
    transport(song, position_bar=77)
    transport(song, play=True)
    song.tick()
    assert song.current_song_time == 304.0


def test_a_jump_while_live_plays_leaves_the_users_insert_marker(song):
    song.is_playing = True
    transport(song, position_bar=77)
    assert (song.current_song_time, song.start_time) == (304.0, MARKER)
    transport(song, position_bar=81, play=True)  # asked to play from there: the marker goes too
    song.tick()
    assert song.current_song_time == 320.0


def test_a_locator_and_play_starts_at_the_locator(song):
    transport(song, locator="GROOVE A", play=True)
    song.tick()
    assert song.is_playing and song.current_song_time == 192.0


def test_seek_works_on_a_live_without_start_time():
    class Old:
        current_song_time = 0.0
    old = Old()
    lom.seek(old, 16.0)
    assert old.current_song_time == 16.0 and not hasattr(old, "start_time")


class Logging(Transport):
    def log_message(self, text):
        pass


LANES = [{"target": "PAD / STAB / Utility / Output", "points": [[41, "-inf dB"], [57, "-4 dB"]], "shape": "linear"}]


def test_automate_records_its_bars_wherever_the_marker_sat_and_puts_marker_and_playhead_back(song):
    g = song.tracks[3].devices[-1].parameters[1]
    live = Transport(song, [g])
    dispatch.execute("automate", {"lanes": LANES}, song, live)
    live.run()
    assert dispatch._AUTOMATE["state"] == "done", dispatch._AUTOMATE
    written = sorted(live.lanes[id(g)])
    assert 156.0 <= written[0] <= 160.5 and 223.0 <= written[-1] <= 226.0  # bars 41-57, not bar 157
    assert (song.is_playing, song.current_song_time, song.start_time) == (False, 6.0, MARKER)


def test_automate_refuses_to_record_where_live_plays_instead(song):
    song.__class__ = PlaysElsewhere
    g = song.tracks[3].devices[-1].parameters[1]
    live = Transport(song, [g])
    dispatch.execute("automate", {"lanes": LANES}, song, live)
    live.run()
    a = dispatch._AUTOMATE
    assert a["state"] == "error" and "Live played bar 157" in a["error"] and "asked for bar 40" in a["error"]
    assert live.lanes[id(g)] == {} and not song.record_mode and not song.is_playing  # nothing written at bar 157
    assert (song.current_song_time, song.start_time) == (6.0, MARKER)


def test_the_older_record_paths_start_at_their_position_too(song):
    song.tracks[1].clip_slots = [Slot(Clip("Bass A", 0.0, 16.0))]
    song.tracks[1].clip_slots[0].fire = lambda: None
    song.tracks[1].can_be_armed = True
    session.record_arrangement_clip(song, 1, 0, start_time=64.0)
    song.tick()
    assert song.is_playing and song.current_song_time == 64.0

    song.stop_playing()
    song.record_mode, song.arrangement_overdub, song.start_time = False, False, MARKER
    lane = {"track_index": 3, "parameter_name": "Output", "points": [{"time": 0.0, "value": 0.5}]}
    r = dispatch._record_automation(song, {"plan": [{"bar": 1, "bars": 2}], "automation": [lane]}, Logging(song, []))
    assert r is None or "error" not in r, r
    song.tick()
    assert song.is_playing and song.current_song_time == 0.0  # from the top, not from bar 157
