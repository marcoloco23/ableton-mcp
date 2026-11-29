"""freeze_track, unfreeze_track and export_track_audio refuse: Live's Track has no freeze setter (only is_frozen and
can_be_frozen), so they set a Python attribute and said "frozen" (roadmap W0.3, critique E, 29.11.2026)."""
import pytest

from fake_live import demo_song
from handlers import audio


@pytest.mark.parametrize("call", [lambda s: audio.freeze_track(s, 1), lambda s: audio.unfreeze_track(s, 1),
                                  lambda s: audio.export_track_audio(s, 1, "/tmp/x.wav", 0.0, 16.0)])
def test_they_refuse_and_say_what_works_touching_nothing(call):
    song = demo_song()
    before = dict(vars(song.tracks[1]))
    with pytest.raises(RuntimeError) as e:
        call(song)
    assert str(e.value).startswith("Live's API cannot freeze; freeze by hand (Cmd+Opt+F)")
    assert "('SERUM BASS' is not frozen now)" in str(e.value)
    assert vars(song.tracks[1]) == before and not hasattr(song.tracks[1], "freeze")


def test_export_names_the_ways_that_do_work():
    with pytest.raises(RuntimeError, match=r"Cmd\+Shift\+R.*dj produce record"):
        audio.export_track_audio(demo_song(), 0, "/tmp/x.wav", 0.0, 16.0)


def test_a_bad_index_still_refuses_with_the_freeze_message():
    with pytest.raises(RuntimeError, match=r"^Live's API cannot freeze; freeze by hand \(Cmd\+Opt\+F\)$"):
        audio.freeze_track(demo_song(), 99)
