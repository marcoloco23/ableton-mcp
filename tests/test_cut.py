"""live_clips("cut"): bars out of a track's clips, audio left in place (12.12.2026: Live's API has no split)."""
import pytest

from fake_live import Clip, Ctrl, Track, demo_song, live


class ArrClip(Clip):
    """An arrangement clip as Live 12 behaves, measured 12.12.2026: with looping off, loop_end ends the clip
    where it stands and loop_start moves where it plays from (start_marker with it), the clip staying put."""

    def __setattr__(self, k, v):
        if k in ("loop_start", "loop_end") and getattr(self, "looping", True) is False and "loop_end" in self.__dict__:
            object.__setattr__(self, k, v)
            if k == "loop_start":
                object.__setattr__(self, "start_marker", v)
            object.__setattr__(self, "end_time", self.start_time + self.loop_end - self.loop_start)
            return
        object.__setattr__(self, k, v)


def vocal(song, *clips):
    t = Track("VOX", clips=list(clips), audio=True)
    song.tracks.append(t)
    return t


def layout(t):
    return [(c.start_time, c.end_time, c.loop_start) for c in sorted(t.arrangement_clips, key=lambda c: c.start_time)]


def test_cut_takes_two_bars_out_and_leaves_the_audio_where_it_played():
    song = demo_song()
    t = vocal(song, ArrClip("Music is pumping", 112.0, 144.0, loop=(0.0, 32.0)))
    r = live.clips(song, {"action": "cut", "track": "VOX", "bars": "31-32,35-36"}, Ctrl())
    assert layout(t) == [(112.0, 120.0, 0.0), (128.0, 136.0, 16.0)]
    assert len(r["removed"]) == 2


def test_a_cut_across_two_clips_splits_both():
    song = demo_song()
    t = vocal(song, ArrClip("a", 112.0, 144.0, loop=(0.0, 32.0)), ArrClip("b", 144.0, 176.0, loop=(0.0, 32.0)))
    live.clips(song, {"action": "cut", "track": "VOX", "bars": "36-37"}, Ctrl())
    assert layout(t) == [(112.0, 140.0, 0.0), (148.0, 176.0, 4.0)]


def test_a_clip_repeating_a_shorter_loop_is_refused():
    song = demo_song()
    vocal(song, ArrClip("loop", 112.0, 144.0, loop=(0.0, 8.0)))
    with pytest.raises(ValueError, match="consolidate"):
        live.clips(song, {"action": "cut", "track": "VOX", "bars": "31"}, Ctrl())


def test_split_cuts_every_track_at_the_lines_and_deletes_nothing():
    song = demo_song()
    t = vocal(song, ArrClip("a", 112.0, 176.0, loop=(0.0, 64.0)))
    r = live.clips(song, {"action": "split", "track": "VOX", "bars": "37,45"}, Ctrl())
    assert layout(t) == [(112.0, 144.0, 0.0), (144.0, 176.0, 32.0)]
    assert r["splits"] == 1
