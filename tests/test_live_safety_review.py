"""The live-safety review of the Wave 1 integration (29.11.2026): Marc's playback and playhead stay his while a
locator job runs, create_locator refuses while Live plays, and a reload never orphans a running job."""
import importlib

import pytest

from fake_live import Ctrl, MeterTransport, Song, Track, demo_song, live
from handlers import dispatch, legacy, policy


class TickCtrl:
    """Like Live: a scheduled step runs on a later tick, one per run_one()."""

    def __init__(self):
        self.queue = []

    def schedule_message(self, ticks, fn):
        self.queue.append(fn)

    def log_message(self, m):
        pass

    def run(self, until=None):
        while self.queue and not (until and until()):
            self.queue.pop(0)()


@pytest.fixture(autouse=True)
def _empty_locator_queue():
    del live._LOCATOR_QUEUE[:]
    del live._LOCATOR_HOME[:]
    yield
    del live._LOCATOR_QUEUE[:]
    del live._LOCATOR_HOME[:]


# --- the locator queue stops when Marc presses play -------------------------------------------------

def test_playback_started_mid_queue_stops_it_and_leaves_the_playhead_alone():
    song, ctrl = demo_song(), TickCtrl()
    song.current_song_time = 8.0
    for bar in (33, 97, 113):
        live.locators(song, {"action": "set", "bar": bar, "name": "L%d" % bar}, ctrl)
    ctrl.queue.pop(0)()  # the first toggle
    song.is_playing, song.current_song_time = True, 200.0  # Marc presses play
    ctrl.run()
    assert song.current_song_time == 200.0  # never jumped back to 8.0, nor to a locator
    assert live._LOCATOR_QUEUE == [] and live._LOCATOR_HOME == []
    recent = live.locators(song, {"action": "list"}, ctrl)["recent"]
    assert any("playback started" in (r.get("error") or "") for r in recent)


def test_playback_started_on_the_last_entry_skips_the_playhead_restore():
    song, ctrl = demo_song(), TickCtrl()
    song.current_song_time = 8.0
    live.locators(song, {"action": "set", "bar": 33, "name": "BUILD"}, ctrl)
    ctrl.queue.pop(0)()  # toggle: the locator is added
    song.is_playing, song.current_song_time = True, 300.0
    ctrl.run()  # check, then done: the queue is empty, Live plays
    assert song.current_song_time == 300.0 and live._LOCATOR_HOME == []


def test_a_queue_not_disturbed_still_puts_the_playhead_back():
    song, ctrl = demo_song(), TickCtrl()
    song.current_song_time = 8.0
    live.locators(song, {"action": "set", "bar": 33, "name": "BUILD"}, ctrl)
    ctrl.run()
    assert song.current_song_time == 8.0


# --- create_locator --------------------------------------------------------------------------------

def test_create_locator_is_playback_and_delete_too():
    assert dispatch.categories("create_locator", {"position": 32}) == {"structure", "playback", "delete"}


def test_create_locator_refuses_while_live_plays_and_never_stops_it():
    song = demo_song()
    song.is_playing, song.current_song_time = True, 40.0
    with pytest.raises(RuntimeError, match="stop playback first"):
        legacy.create_locator(song, {"position": 64.0, "name": "X"}, Ctrl())
    assert song.is_playing and song.current_song_time == 40.0


def test_create_locator_puts_the_playhead_back():
    song = demo_song()
    song.current_song_time = 12.0
    r = legacy.create_locator(song, {"position": 64.0, "name": "DROP"}, Ctrl())
    assert r["name"] == "DROP" and song.current_song_time == 12.0


def test_create_locator_is_refused_when_playback_is_off(_safety_file_in_tmp):
    _safety_file_in_tmp.write_text('{"allow": {"delete": true, "playback": false}}')
    with pytest.raises(policy.Refused, match="allow.playback is false"):
        dispatch.gate("create_locator", {"position": 64.0}, "c1")


# --- a reload keeps a running job's state -----------------------------------------------------------

@pytest.fixture
def meters_set():
    k = Track("KICK", audio=True)
    song = Song([k], [])
    song.current_song_time, song.loop = 6.0, True
    ctrl = MeterTransport(song, {k: lambda t: (0.5, 0.5)})
    yield song, ctrl
    live._METERS.clear()
    live._METERS["state"] = "idle"


def test_a_reload_mid_meters_run_still_puts_the_transport_back(meters_set):
    song, ctrl = meters_set
    dispatch.execute("live_meters", {"action": "start", "bars": "3-4"}, song, ctrl)
    for _ in range(5):  # a few ticks in: it plays
        ctrl.queue and ctrl.run(limit=1)
    importlib.reload(live)
    importlib.reload(dispatch)
    assert dispatch._running_job() == "a meters run"
    ctrl.run()
    assert (song.is_playing, song.current_song_time, song.loop) == (False, 6.0, True)
    assert song.master_track.meter_listeners == [] and live._METERS["state"] == "done"


def test_a_reload_keeps_a_running_automate_pass():
    dispatch._AUTOMATE.update({"state": "running"})
    try:
        importlib.reload(dispatch)
        assert dispatch._running_job() == "an automate pass"
    finally:
        dispatch._AUTOMATE.clear()
        dispatch._AUTOMATE["state"] = "idle"


def _script():
    from test_socket import init, script
    return init, script()


def test_reload_handlers_is_refused_while_a_job_runs_or_another_holds_the_lease():
    init, s = _script()
    d = init.handlers.dispatch  # the package's own copy, as Live runs it
    d._AUTOMATE.update({"state": "running"})
    try:
        r = s._process_command({"type": "reload_handlers"}, "c2")
        assert r["status"] == "error" and "automate pass is running" in r["message"]
    finally:
        d._AUTOMATE.clear()
        d._AUTOMATE["state"] = "idle"
    d.gate("live_set", {"changes": [{"target": "PAD / STAB / mute", "value": "on"}]}, "c1", s)
    r = s._process_command({"type": "live_reload_handlers"}, "c2")
    assert r["status"] == "error" and "(c1) holds the write lease" in r["message"]
    assert s._reload_refusal("c1") is None  # the holder may reload
    d.release("c1", s)
    assert s._reload_refusal("c2") is None


def test_a_broken_dispatch_can_still_be_reloaded(monkeypatch):
    init, s = _script()
    monkeypatch.setattr(init.handlers.dispatch, "_running_job", lambda: 1 / 0)
    assert s._reload_refusal("c1") is None
