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


def resolve_value(param, value, iterations=40):
    """The raw value that makes ``param`` show ``value``.

    A number is taken as raw. A string matches a list item (case-insensitive)
    for switches and menus, else is searched for by bisection over the
    parameter's range on its shown number.
    """
    if not isinstance(value, str):
        v = float(value)
        if not param.min <= v <= param.max:
            raise ValueError("%s: %s is outside %s..%s (raw); pass the shown value as a string, e.g. \"%s\""
                             % (param.name, v, param.min, param.max, param.str_for_value(param.value)))
        return v
    if param.is_quantized:
        items = [str(i) for i in param.value_items]
        lowered = [i.lower() for i in items]
        want = value.strip().lower()
        if want in lowered:
            return float(param.min) + lowered.index(want)
        raise ValueError("%s: '%s' is not one of %s" % (param.name, value, items))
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
    if isinstance(value, str) and not param.is_quantized:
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
