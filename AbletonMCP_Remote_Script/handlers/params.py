"""Set a device parameter the way Live shows it: "1.80 s", "830 Hz", "-18 dB", "Ping Pong".

Live stores most parameters as a raw value (often 0..1) and only shows the unit
through ``str_for_value``. Finding the raw value for a shown value is a search;
doing it here, inside Live, costs one call instead of dozens of round trips.
No Live imports, so it is testable on its own.
"""

from __future__ import absolute_import, print_function, unicode_literals

import re

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def display_number(text):
    """A shown value as one comparable number: kHz → Hz, s → ms, "-inf dB" → -1e9, pan "25L" → -25,
    "C" → 0, "25R" → 25. Returns None when the text has no number (an on/off or list label)."""
    t = text.strip().lower().replace(",", ".")
    if t == "c":
        return 0.0
    if re.match(r"^\d+(\.\d+)?\s*l$", t):
        return -float(t[:-1])
    if "inf" in t:
        return -1e9 if "-" in t else 1e9
    m = _NUMBER.search(t)
    if not m:
        return None
    v = float(m.group(0))
    if "khz" in t:
        v *= 1000.0
    elif re.search(r"\d\s*s$", t):  # "1.80 s", not "ms"
        v *= 1000.0
    return v


def _same_text(a, b):
    """Shown texts compared as Live prints them, give or take case and spaces ("16  / 16", "24dB" vs "24 dB")."""
    return re.sub(r"\s+", "", a).lower() == re.sub(r"\s+", "", b).lower()


# A stepped parameter with more steps than this is not scanned for its text (none in Live's stock devices comes close).
MAX_STEPS = 2048


def _stepped(param):
    lo, hi = float(param.min), float(param.max)
    return lo == int(lo) and hi == int(hi) and hi - lo <= MAX_STEPS


def exact_step(param, text):
    """The raw step whose shown text is ``text``, for a parameter whose raw range is whole numbers; None otherwise.

    Some menus are not quantized in Live's API: the raw value is an index and only the display says what it means.
    29.11.2026: Arpeggiator "Synced Rate" (raw 0..13, raw 0 shows "1/128") set to "1/16" became 1/128, and
    "Ret. Interval" "2" became "3/4", because the shown number of "1/16" is 1 and of "3/4" is 3, and the search
    bisected on those. Matching the text at every step finds the step Live itself shows."""
    if not _stepped(param):
        return None
    for raw in range(int(param.min), int(param.max) + 1):
        if _same_text(param.str_for_value(float(raw)), text):
            return float(raw)
    return None


def resolve_value(param, value, iterations=40):
    """The raw value that makes ``param`` show ``value``.

    A number is taken as raw. A string matches a list item (case-insensitive)
    for switches and menus, else the text shown at a whole-number step of the
    range (stepped menus Live does not call quantized), else is searched for by
    bisection over the parameter's range on its shown number.
    """
    if not isinstance(value, str):
        v = float(value)
        if not param.min <= v <= param.max:
            raise ValueError("%s: %s is outside %s..%s (raw); pass the shown value as a string, e.g. \"%s\""
                             % (param.name, v, param.min, param.max, param.str_for_value(param.value)))
        return v
    if param.is_quantized:
        items = [str(i) for i in param.value_items]
        for k, item in enumerate(items):
            if _same_text(item, value):
                return float(param.min) + k
        raise ValueError("%s: '%s' is not one of %s" % (param.name, value, items))
    step = exact_step(param, value)
    if step is not None:
        return step
    if "/" in value and _stepped(param) and param.max - param.min >= 2:
        # a note value or a fraction ("1/4", "3/4") that is no step's text: its first number would bisect to a
        # wrong step without a word (the Synced Rate bug), so name the steps instead. A 0..1 range is a continuous
        # knob, never a menu ("50 lp/bp" on a filter morph)
        steps = [param.str_for_value(float(r)) for r in range(int(param.min), int(param.max) + 1)]
        raise ValueError("%s: '%s' is not one of its steps %s" % (param.name, value, [x.strip() for x in steps]))
    target = display_number(value)
    if target is None:
        raise ValueError("%s: no number in '%s'" % (param.name, value))

    def shown(raw):
        n = display_number(param.str_for_value(raw))
        if n is None:
            raise ValueError("%s shows no number ('%s'); pass a raw value" % (param.name, param.str_for_value(raw)))
        return n

    lo, hi = float(param.min), float(param.max)
    at_lo, at_hi = shown(lo), shown(hi)
    rising = at_hi >= at_lo
    if (target < min(at_lo, at_hi)) or (target > max(at_lo, at_hi)):
        raise ValueError("%s: '%s' is outside %s..%s" % (param.name, value, param.str_for_value(lo), param.str_for_value(hi)))
    if target in (at_lo, at_hi):  # an end of the range ("-inf dB") is that end exactly, not a hair inside it
        return lo if target == at_lo else hi
    a, b = lo, hi
    for _ in range(iterations):
        mid = (a + b) / 2.0
        if (shown(mid) < target) == rising:
            a = mid
        else:
            b = mid
    return b


def resolve_clamped(param, value):
    """(raw, note): resolve_value, except that a shown value past an end of the range is set to that end and
    the note says so. On 28.11.2026 (12:56) "51L" on a pan failed a whole live_set; Live's pan stops at 50L.
    A raw number out of range is still an error: it is usually a shown value passed as a number."""
    if isinstance(value, str) and not param.is_quantized and exact_step(param, value) is None:
        target = display_number(value)
        if target is not None:
            lo, hi = float(param.min), float(param.max)
            ends = [(display_number(param.str_for_value(lo)), lo), (display_number(param.str_for_value(hi)), hi)]
            if None not in (ends[0][0], ends[1][0]):
                (low, low_raw), (high, high_raw) = sorted(ends)
                end = low_raw if target < low else (high_raw if target > high else None)
                if end is not None:
                    return end, "'%s' is past the end of %s; set to %s" % (value, param.name, param.str_for_value(end))
    return resolve_value(param, value), None


def find_parameter(device, name):
    """A device's parameter by its exact name, case-insensitive as a fallback."""
    params = list(device.parameters)
    for p in params:
        if p.name == name:
            return p
    for p in params:
        if p.name.lower() == name.lower():
            return p
    raise ValueError("No parameter '%s' on %s; it has: %s" % (name, device.name, [p.name for p in params]))
