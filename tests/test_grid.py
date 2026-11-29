"""live_audit's grid check: only the problems, in bar notation. Flams and dropouts from to_arrangement and hand moves
were found late in the polish run (roadmap W1.14, after upstream 96e439a)."""
import pytest

from fake_live import AudioClip, Clip, Ctrl, Cue, Note, Track, demo_song, live


@pytest.fixture
def song():
    return demo_song()  # locators INTRO (bar 17) and GROOVE A (bar 49)


def grid(song):
    found = [i["text"] for i in live.audit(song, {}, Ctrl())["issues"] if i["check"] == "grid"]
    assert len(found) <= 1
    return found[0] if found else None


def add(song, name, *clips, audio=False):
    song.tracks.append(Track(name, clips=list(clips), audio=audio))


def test_a_clean_set_has_no_grid_line(song):
    add(song, "STAB", Clip("stab", 191.0, 208.0, [Note(60, 0.0, 0.5)]))  # from the pickup on beat 4 of bar 48
    add(song, "CRASH", Clip("pickup", 191.75, 192.0, [Note(49, 0.0, 0.25)]),  # the last 16th before the drop
        Clip("crash", 192.0, 200.0, [Note(49, 0.0, 4.0)]))
    assert grid(song) is None


def test_a_clip_off_the_16th_grid_is_named_with_where_it_sits(song):
    add(song, "KICK", Clip("kick", 192.12, 208.0, [Note(36, 0.0, 1.0)]), Clip("kick 2", 208.0, 223.9))
    assert grid(song) == ("clips off the 16th grid, overlapping or with a dropout (flams and gaps): KICK: clip 'kick' "
                          "at 49.03-53 starts off the grid, KICK: clip 'kick 2' at 53-56.98 ends off the grid")


def test_overlapping_clips_are_named(song):
    add(song, "HAT", Clip("A", 192.0, 224.0), Clip("B", 208.0, 240.0))
    assert grid(song).endswith("HAT: clip 'B' at 53 overlaps 'A' (49-56)")


def test_a_gap_under_a_bar_inside_a_section_is_a_dropout(song):
    add(song, "HAT", Clip("A", 192.0, 206.0), Clip("B", 208.0, 224.0))
    assert grid(song).endswith("HAT: a 2-beat gap at 52.5-53 between 'A' and 'B', inside GROOVE A")


@pytest.mark.parametrize("clips", [
    [Clip("A", 176.0, 190.0), Clip("B", 192.0, 208.0)],   # the gap ends on GROOVE A's locator: a section ends there
    [Clip("A", 192.0, 204.0), Clip("B", 208.0, 224.0)],   # a whole bar out: on purpose
])
def test_a_gap_at_a_section_edge_or_of_a_bar_is_left_alone(song, clips):
    add(song, "HAT", *clips)
    assert grid(song) is None


def test_an_audio_clip_cut_in_its_breaths_is_left_alone_and_a_looped_one_is_not(song):
    vox = AudioClip("vox", 192.37, 6.0, tempo=124.0)  # cut by hand, not looped
    loop = AudioClip("loop", 192.37, 6.0, tempo=124.0)
    loop.looping = True
    add(song, "VOX", vox, audio=True)
    assert grid(song) is None
    add(song, "PERC LOOP", loop, audio=True)
    assert grid(song).endswith("PERC LOOP: clip 'loop' at 49.09-52.19 starts and ends off the grid")


def test_the_overview_carries_the_grid_line(song):
    song.cue_points += [Cue("START", 0.0), Cue("END", 1024.0)]
    add(song, "KICK", Clip("kick", 192.12, 208.0, [Note(36, 0.0, 1.0)]))
    audit = live.overview(song, {}, Ctrl())["audit"]
    assert any(line.startswith("clips off the 16th grid") and "KICK: clip 'kick'" in line for line in audit)
