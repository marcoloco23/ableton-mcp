"""How to use Live's stock devices: the guides in docs/devices/, by device and by role.

29.11.2026 (Marc): "go through all the stock plugins and have a kind of tool which tells you how to use it … if you
don't have basic understanding of plugins and how to use them it's not going to work". That evening Arpeggiator and
Erosion were set by guesswork. Each guide is one markdown file (docs/devices/README.md has the template); this module
finds a file by the device's name or Live class and cuts one role's recipe out of it. No Live: it reads files.
"""
from __future__ import annotations

import difflib
import re
from pathlib import Path

DEVICES = Path(__file__).resolve().parents[1] / "docs" / "devices"

# The roles a guide's recipes are headed by (docs/devices/README.md).
KNOWN_ROLES = ("stab", "pad", "chord-chop", "arp", "lead", "bass-top", "dub-throw", "texture", "build", "drums", "vocal",
               "bus", "master")

# Words a caller may use for a role, to the heading the guides use.
ROLE_WORDS = {"gate": "chord-chop", "chop": "chord-chop", "chord chop": "chord-chop", "atmosphere": "texture",
              "atmos": "texture", "throw": "dub-throw", "dub": "dub-throw", "dub throw": "dub-throw", "bass": "bass-top",
              "bass top": "bass-top", "riser": "build", "drum": "drums", "vocals": "vocal", "group": "bus"}


def _key(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _sections(text: str, level: str) -> dict[str, str]:
    """{heading: body} for the headings of one level ("## " or "### ") in text, each body up to the next heading of
    that level or a higher one."""
    out, name, body = {}, None, []
    stop = tuple("#" * n + " " for n in range(1, len(level)))
    for line in text.splitlines():
        if line.startswith(level) or (name is not None and line.startswith(stop)):
            if name is not None:
                out[name] = "\n".join(body).strip()
            name, body = (line[len(level):].strip(), []) if line.startswith(level) else (None, [])
        elif name is not None:
            body.append(line)
    if name is not None:
        out[name] = "\n".join(body).strip()
    return out


def _read(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), path.stem)
    cls = re.search(r"^Class: `([^`]+)`", text, re.M)
    also = re.search(r"^Also: (.+)$", text, re.M)  # other names the device answers to: "Also: Drum Sampler, `DrumCell`"
    parts = _sections(text, "## ")
    about = parts.get("What it is for", "").split("\n\n")[0].replace("\n", " ").strip()
    roles = list(_sections(parts.get("Recipes by role", ""), "### "))
    return {"device": title, "class": cls.group(1) if cls else None, "file": path.name, "about": about,
            "roles": roles, "text": text, "parts": parts,
            "also": [a.strip(" `") for a in also.group(1).split(",")] if also else []}


def _guides(root: Path | None) -> list[dict]:
    files = sorted((root or DEVICES).glob("*.md"))
    return [_read(p) for p in files if p.name != "README.md" and not p.name.startswith("_")]


def covered(root: Path | None = None) -> list[dict]:
    """Every device with a guide: name, Live class, what it is for, the roles it has recipes for."""
    return [{k: g[k] for k in ("device", "class", "about", "roles")} for g in _guides(root)]


def find(device: str, root: Path | None = None) -> dict:
    """The guide for a device named as Live shows it ("Auto Filter"), by its class ("AutoFilter2") or its file
    ("auto-filter"); case, spaces and dashes do not matter. A miss names the nearest devices."""
    guides, want = _guides(root), _key(device)
    for g in guides:
        names = [g["device"], g["class"] or "", Path(g["file"]).stem] + g["also"]
        if want in {_key(n) for n in names}:
            return g
    names = [g["device"] for g in guides]
    near = difflib.get_close_matches(device, names, 3, 0.4) or names
    raise ValueError("no guide for '%s'; nearest: %s. live_device_guide() lists all %d" % (device, ", ".join(near),
                                                                                           len(names)))


def role_name(role: str) -> str:
    r = role.strip().lower()
    return ROLE_WORDS.get(r, r.replace(" ", "-"))


def guide(device: str, role: str | None = None, root: Path | None = None) -> str:
    """The whole guide, or with role the device's recipe for it followed by the device's pitfalls."""
    g = find(device, root)
    if not role:
        return g["text"]
    want = role_name(role)
    recipes = _sections(g["parts"].get("Recipes by role", ""), "### ")
    hit = next((name for name in recipes if _key(name.split("(")[0]) == _key(want)), None)
    if hit is None:
        raise ValueError("%s has no '%s' recipe; it has: %s" % (g["device"], want, ", ".join(recipes) or "none"))
    head = "# %s, %s\nClass: `%s` · from docs/devices/%s\n" % (g["device"], hit, g["class"], g["file"])
    pitfalls = g["parts"].get("Pitfalls")
    return head + "\n" + recipes[hit] + ("\n\n## Pitfalls\n" + pitfalls if pitfalls else "") + "\n"
