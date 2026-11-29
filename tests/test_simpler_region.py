"""live_simpler's region: the markers move in an order Live accepts."""
import pytest

from fake_live import Ctrl, Device, Param, Song, Track
from handlers import dispatch


class Sample:
    """A Simpler's sample with Live's rule: the start marker stays before the end marker, each refused otherwise."""

    def __init__(self, seconds=4.0, sample_rate=44100):
        self.sample_rate, self.length, self.file_path, self.warping = sample_rate, int(seconds * sample_rate), "/s/vox.wav", False
        self._start, self._end = 0, int(seconds * sample_rate) - 1

    @property
    def start_marker(self):
        return self._start

    @start_marker.setter
    def start_marker(self, v):
        if v >= self._end:
            raise RuntimeError("Cannot set start marker to the same position as the end marker or behind it")
        self._start = v

    @property
    def end_marker(self):
        return self._end

    @end_marker.setter
    def end_marker(self, v):
        if v <= self._start:
            raise RuntimeError("Cannot set end marker to the same position as the start marker or before it")
        self._end = v


def simpler_song():
    dev = Device("Simpler", [Param("S Start"), Param("S Length"), Param("Fade Out", lambda v: "%.2f ms" % (v * 100))],
                 class_name="OriginalSimpler", type=1)
    dev.sample, dev.playback_mode = Sample(), 0
    return Song([Track("VOX", [dev])]), dev.sample


@pytest.mark.parametrize("first, then", [((0, 500), (1200, 2650)),     # later, past the old end: the end moves first
                                         ((1200, 2650), (100, 400)),    # earlier, before the old start
                                         ((1000, 2000), (1500, 3000)),  # overlapping, either way
                                         ((1000, 2000), (500, 1500))])
def test_a_region_moves_anywhere_without_crossing_its_markers(first, then):
    song, sample = simpler_song()
    for start, end in (first, then):
        r = dispatch.execute("simpler_region", {"target": "VOX / Simpler", "start_ms": start, "end_ms": end}, song, Ctrl())
        assert (r["start_ms"], r["end_ms"]) == (start, end)


def test_one_marker_alone_keeps_the_other():
    song, sample = simpler_song()
    dispatch.execute("simpler_region", {"target": "VOX / Simpler", "start_ms": 1000, "end_ms": 2000}, song, Ctrl())
    r = dispatch.execute("simpler_region", {"target": "VOX / Simpler", "end_ms": 3000}, song, Ctrl())
    assert (r["start_ms"], r["end_ms"]) == (1000, 3000)
    r = dispatch.execute("simpler_region", {"target": "VOX / Simpler", "start_ms": 200}, song, Ctrl())
    assert (r["start_ms"], r["end_ms"]) == (200, 3000)
