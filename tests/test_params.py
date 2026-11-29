"""Setting a parameter by the value Live shows, without Live."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "AbletonMCP_Remote_Script", "handlers"))
import params  # noqa: E402


class Param:
    """A fake DeviceParameter: raw 0..1 mapped to a display by `show`."""

    def __init__(self, name, show, quantized=False, items=(), lo=0.0, hi=1.0):
        self.name, self.show, self.is_quantized, self.value_items = name, show, quantized, list(items)
        self.min, self.max, self.value = lo, hi, lo

    def str_for_value(self, v):
        return self.show(v)


def hz(v):  # 20 Hz .. 20 kHz, exponential like Live's filters
    f = 20 * 1000 ** v
    return "%.2f kHz" % (f / 1000) if f >= 1000 else "%.0f Hz" % f


@pytest.mark.parametrize("text, n", [("1.80 s", 1800), ("600 ms", 600), ("4.50 kHz", 4500), ("830 Hz", 830),
                                      ("-18.0 dB", -18), ("-inf dB", -1e9), ("40 %", 40), ("5.85 ", 5.85), ("On", None)])
def test_display_number(text, n):
    assert params.display_number(text) == n


def test_shown_value_is_found_by_search():
    p = Param("Freq", hz)
    raw = params.resolve_value(p, "830 Hz")
    assert math.isclose(20 * 1000 ** raw, 830, rel_tol=0.01)
    raw = params.resolve_value(p, "4.50 kHz")
    assert math.isclose(20 * 1000 ** raw, 4500, rel_tol=0.01)


def test_falling_display_and_list_items():
    falling = Param("Atten", lambda v: "%.1f dB" % (-60 * v))
    assert math.isclose(params.resolve_value(falling, "-18 dB"), 0.3, abs_tol=0.01)
    menu = Param("Channel Mode", None, quantized=True, items=["Stereo", "Ping Pong", "Mid/Side"], hi=2.0)
    assert params.resolve_value(menu, "ping pong") == 1.0


def test_errors_name_the_problem():
    with pytest.raises(ValueError, match="outside"):
        params.resolve_value(Param("Freq", hz), "50 kHz")
    with pytest.raises(ValueError, match="raw"):
        params.resolve_value(Param("Freq", hz), 5.85)
    with pytest.raises(ValueError, match="not one of"):
        params.resolve_value(Param("Mode", None, quantized=True, items=["A", "B"], hi=1.0), "C")


@pytest.mark.parametrize("text, n", [("C", 0.0), ("25L", -25.0), ("50R", 50.0)])
def test_pan_reads_left_as_negative(text, n):
    assert params.display_number(text) == n


def test_pan_and_the_ends_of_a_range_are_hit_exactly():
    pan = Param("Pan", lambda v: "C" if abs(v) < 0.01 else ("%dL" % round(-v * 50) if v < 0 else "%dR" % round(v * 50)),
                lo=-1.0)
    assert math.isclose(params.resolve_value(pan, "25L"), -0.5, abs_tol=0.01)
    assert params.resolve_value(pan, "50R") == 1.0
    fader = Param("Volume", lambda v: "-inf dB" if v <= 0 else "%.1f dB" % (20 * math.log10(v / 0.5)))
    assert params.resolve_value(fader, "-inf dB") == 0.0


# Arpeggiator as Live 12 reads (29.11.2026): Synced Rate raw 0..13, not quantized, raw 0 shows "1/128"; Ret. Interval
# raw 0..14, not quantized, raw 6 shows "3/4". The order of the other steps is the manual's (only the ends were read).
RATES = ["1/128", "1/96", "1/64", "1/48", "1/32", "1/24", "1/16", "1/12", "1/8", "1/6", "1/4", "1/3", "1/2", "1"]
INTERVALS = ["1/16", "1/8", "1/4", "1/2", "1/3", "2/3", "3/4", "1", "9/8", "5/4", "3/2", "2", "4", "8", "16"]


def stepped(name, labels):
    return Param(name, lambda v: labels[int(round(v))], hi=float(len(labels) - 1))


@pytest.mark.parametrize("labels, text", [(RATES, "1/16"), (RATES, "1/128"), (RATES, "1"), (INTERVALS, "2"),
                                          (INTERVALS, "3/4"), (INTERVALS, "9/8")])
def test_a_stepped_menu_live_does_not_call_quantized_is_set_by_its_text(labels, text):
    p = stepped("Synced Rate", labels)
    assert params.resolve_value(p, text) == float(labels.index(text))
    assert params.resolve_clamped(p, text) == (float(labels.index(text)), None)


def test_shown_text_matches_ignoring_spaces_and_case():
    lfo16 = Param("LFO 16th", lambda v: "%d  / 16" % round(v), lo=1.0, hi=64.0)  # Auto Filter shows "16  / 16"
    assert params.resolve_value(lfo16, "8 / 16") == 8.0
    slope = Param("Filter Slope", None, quantized=True, items=["12dB", "24dB"], hi=1.0)
    assert params.resolve_value(slope, "24 dB") == 1.0


def test_a_continuous_parameter_still_searches_between_steps():
    width = Param("Filter Width", lambda v: "%.2f " % (0.08 + v * 2.48))  # Erosion: raw 0..1, shown with a space
    raw = params.resolve_value(width, "0.30")
    assert width.show(raw).strip() == "0.30"


def test_a_fraction_that_is_no_step_is_refused_with_the_steps():
    with pytest.raises(ValueError, match=r"not one of its steps \['1/128'"):
        params.resolve_value(stepped("Synced Rate", RATES), "1/7")
