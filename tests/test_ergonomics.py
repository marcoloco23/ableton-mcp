"""Wave 1 ergonomics (docs/ROADMAP.md W1.7-W1.12 and the critique): forgiving names, live_set and automation,
transport switches and live_handback, locators that leave the playhead alone, clip edits by name, live_focus,
and the browser search on Live's main thread."""
import pytest

from fake_live import Clip, Ctrl, Cue, Device, Param, Slot, Track, demo_song, live, lom, pan


@pytest.fixture
def song():
    return demo_song()


def run(fn, song, **p):
    return fn(song, p, Ctrl())


def kick_track(song, *devices):
    t = Track("KICK", list(devices), audio=True)
    song.tracks.append(t)
    return t


def simpler(name):
    d = Device(name, [Param("Decay"), Param("Volume")], class_name="OriginalSimpler", type=1)
    d.class_display_name = "Simpler"
    return d


# --- W1.7 forgiving names -------------------------------------------------------------------

def test_a_simpler_renamed_after_its_sample_still_answers_to_simpler(song):
    kick_track(song, simpler("kick 04"))
    tg = lom.target(song, "KICK / Simpler / Decay")
    assert tg.device.name == "kick 04" and tg.param.name == "Decay"
    assert tg.resolved == ["'Simpler' -> 'kick 04' (the only Simpler on 'KICK')"]
    r = run(live.set_values, song, changes=[{"target": "KICK / Simpler / Decay", "value": 0.5}])["changed"][0]
    assert r["resolved_as"] == ["'Simpler' -> 'kick 04' (the only Simpler on 'KICK')"] and r["after"] == "0.50"


def test_two_devices_of_one_kind_are_refused_naming_both(song):
    kick_track(song, simpler("kick 04"), simpler("kick 09"))
    with pytest.raises(lom.Ambiguous, match="'Simpler' could be any of 2 devices on 'KICK': 'kick 04', 'kick 09'"):
        lom.target(song, "KICK / Simpler / Decay")


def test_a_name_that_matches_exactly_wins_over_any_forgiving_match(song):
    kick_track(song, simpler("kick 04"), Device("Simpler", [Param("Decay")]))
    assert lom.target(song, "KICK / Simpler").device.class_display_name == "Simpler"
    assert lom.target(song, "KICK / Simpler").resolved == []


def test_parameter_spelling_and_the_utility_alias(song):
    util = Device("Utility", [Param("Output", lambda v: "%.1f dB" % (v * 70 - 35)), Param("Dry/Wet")],
                  class_name="StereoGain")
    song.tracks[3].devices.append(util)
    for spelt in ("Dry Wet", "DryWet", "dry-wet"):
        assert lom.target(song, "PAD / STAB / Utility / " + spelt).param.name == "Dry/Wet"
    tg = lom.target(song, "PAD / STAB / Utility / Gain")
    assert tg.param.name == "Output" and "Live shows Utility's Gain as 'Output'" in tg.resolved[0]


def test_close_names_are_taken_only_on_reads(song):
    with pytest.raises(LookupError, match="did you mean 'BASS MID'"):
        lom.target(song, "BASS MDI / volume")
    with pytest.raises(ValueError, match="no track 'BASS MDI'"):
        run(live.set_values, song, changes=[{"target": "BASS MDI / volume", "value": "-6 dB"}])
    r = run(live.track, song, track="BASS MDI")
    assert r["name"] == "BASS MID" and r["resolved_as"] == ["'BASS MDI' -> 'BASS MID' (the only close name)"]


def test_brackets_stay_names_and_unnamed_things_say_positions(song):
    song.tracks.append(Track("808"))
    assert lom.resolve(song, Ctrl(), "tracks[808]").name == "808"
    with pytest.raises(LookupError) as e:
        lom.resolve(song, Ctrl(), "tracks[SERUM BASS].clip_slots[1]")
    assert "have no names: [1] is not a position; positions are '.1'" in str(e.value)
    assert lom.resolve(song, Ctrl(), "tracks[SERUM BASS].clip_slots.1") is song.tracks[1].clip_slots[1]


def test_label_of_a_thing_with_no_name_is_its_text():
    class Odd:
        def __str__(self):
            return "odd"
    assert lom.label(Odd()) == "odd"


def test_a_shown_value_past_the_end_is_clamped_and_said(song):
    r = run(live.set_values, song, changes=[{"target": "BASS MID / pan", "value": "51L"}])["changed"][0]
    assert r["after"] == "50L" and r["notes"] == ["'51L' is past the end of Track Panning; set to 50L"]
    with pytest.raises(ValueError, match="pass the shown value as a string"):
        run(live.set_values, song, changes=[{"target": "BASS MID / pan", "value": -3}])


# --- W1.10 live_set respects automation --------------------------------------------------------

def test_an_automated_parameter_is_refused_unless_override(song):
    vol = song.tracks[0].mixer_device.volume
    vol.automation_state = 1
    with pytest.raises(ValueError, match="'BASS MID / volume' has automation: setting it stops the lane"):
        run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-6 dB"}])
    assert vol.value == 0.5
    r = run(live.set_values, song, override=True, changes=[{"target": "BASS MID / volume", "value": "-6 dB"}])
    assert r["changed"][0]["after"] == "-6.0 dB" and "overrides its automation" in r["changed"][0]["notes"][0]
    vol.value = 0.5
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-6 dB", "override": True}])
    assert r["changed"][0]["after"] == "-6.0 dB"


def test_an_overridden_parameter_is_said_and_re_enable_puts_the_lane_back(song):
    vol = song.tracks[0].mixer_device.volume
    vol.automation_state = 2
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "-3 dB"}])["changed"][0]
    assert "already overridden" in r["notes"][0]
    r = run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "re-enable"}])["changed"][0]
    assert vol.automation_state == 1 and r["notes"] == ["follows its automation again"]
    vol.automation_state = 0
    with pytest.raises(ValueError, match="has no automation to re-enable"):
        run(live.set_values, song, changes=[{"target": "BASS MID / volume", "value": "re-enable"}])


def test_a_batch_preview_checks_automation_too(song):
    from handlers import dispatch
    song.tracks[0].mixer_device.volume.automation_state = 1
    with pytest.raises(ValueError, match="has automation"):
        dispatch.execute("live_batch", {"jobs": [{"do": "live_set", "changes": [
            {"target": "BASS MID / volume", "value": "-6 dB"}]}], "preview": True}, song, Ctrl())
    r = dispatch.execute("live_batch", {"jobs": [{"do": "live_set", "override": True, "changes": [
        {"target": "BASS MID / volume", "value": "-6 dB"}]}], "preview": True}, song, Ctrl())
    assert r["preview"] == [["BASS MID / volume: 0.0 dB -> -6 dB"]]
