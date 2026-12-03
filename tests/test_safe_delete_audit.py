"""2.12.2026 (All I Need): a device deleted by a stale position took the master's Glue; a RESAMPLE track on monitor
In and a 50 ms Ozone sat under the master unnoticed. Deletes go by name; the audit says the other two."""
import pytest

from fake_live import Ctrl, Device, Track, demo_song, live, lom, take_input
from handlers import devices  # noqa: E402  (fake_live puts the handlers on the path)


@pytest.fixture
def song():
    return demo_song()


def call(song, path, args):
    return lom.lom_call(song, {"path": path, "args": args}, Ctrl())


def test_delete_device_takes_the_name_and_deletes_that_one(song):
    t = song.tracks[1]                                   # SERUM BASS: Serum 2, Saturator
    call(song, "tracks[SERUM BASS].delete_device", ["Saturator"])
    assert [d.name for d in t.devices] == ["Serum 2"]


def test_delete_device_by_position_is_refused_and_nothing_goes(song):
    for args in ([1], ["1"], []):
        with pytest.raises(ValueError, match="takes the device's name, not its position.*'Serum 2', 'Saturator'"):
            call(song, "tracks[SERUM BASS].delete_device", args)
    assert [d.name for d in song.tracks[1].devices] == ["Serum 2", "Saturator"]


def test_a_wrong_name_deletes_nothing(song):
    with pytest.raises(LookupError):
        call(song, "tracks[SERUM BASS].delete_device", ["Glue Compressor"])
    assert len(song.tracks[1].devices) == 2


def test_the_old_position_commands_need_the_name_they_mean(song):
    with pytest.raises(ValueError, match="the device at that position is 'Saturator'.*Nothing was deleted"):
        devices.delete_device(song, 1, 1)
    with pytest.raises(ValueError, match="not 'Serum 2'"):
        devices.delete_device(song, 1, 1, expect="Serum 2")
    assert devices.delete_device(song, 1, 1, expect="saturator")["deleted"] == "Saturator"


def checks(song):
    return {i["check"]: i["text"] for i in live.audit(song, {}, Ctrl())["issues"]}


def test_audit_names_a_track_monitoring_resampling(song):
    rs = Track("RESAMPLE", audio=True)
    song.tracks.append(rs)
    take_input(rs, "Resampling", monitor=2)              # Off: fine
    assert "feedback" not in checks(song)
    rs.current_monitoring_state = 0                      # In: the master into itself
    assert "RESAMPLE" in checks(song)["feedback"]
    rs.current_monitoring_state, rs.arm = 1, True         # Auto and armed: also heard
    assert "RESAMPLE" in checks(song)["feedback"]


def test_audit_names_plugins_with_latency(song):
    oz = Device("Ozone 8 Vintage Tape")
    oz.latency_in_ms = 50.48
    lim = Device("Limiter")
    lim.latency_in_ms = 5.5
    song.tracks[0].devices.append(oz)
    song.master_track.devices.append(lim)
    text = checks(song)["latency"]
    assert "BASS MID / Ozone 8 Vintage Tape 50 ms" in text and "Limiter" not in text


def test_no_latency_line_without_slow_devices(song):
    assert "latency" not in checks(song)
