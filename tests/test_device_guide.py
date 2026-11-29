"""live_device_guide: the guide for a device, one role's recipe from it, and the list of devices covered."""
import asyncio

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from MCP_Server import device_guide as G
from MCP_Server.tools import live

ARP = """# Arpeggiator
Class: `MidiArpeggiator` · MIDI effect · Live 12
Manual: https://www.ableton.com/en/live-manual/12/live-midi-effect-reference/

## What it is for
Plays held notes one after another.

Second paragraph.

## Controls
| API name | What it does |
|---|---|
| `Synced Rate` | the step |

## Recipes by role
### arp
Rolling 16ths.
- `Synced Rate`: `1/16`
- `Gate`: `60 %`

### chord-chop
- `Style`: `Chord Trigger`

## Pitfalls
- `Tranpose Mode` is Live's spelling.

## Sources
- the manual
"""


@pytest.fixture
def root(tmp_path):
    (tmp_path / "arpeggiator.md").write_text(ARP, encoding="utf-8")
    (tmp_path / "README.md").write_text("# not a device\n", encoding="utf-8")
    return tmp_path


def test_the_list_names_each_device_its_class_and_roles(root):
    assert G.covered(root) == [{"device": "Arpeggiator", "class": "MidiArpeggiator",
                                "about": "Plays held notes one after another.", "roles": ["arp", "chord-chop"]}]


@pytest.mark.parametrize("name", ["Arpeggiator", "arpeggiator", "MidiArpeggiator", "ARPEGGIATOR "])
def test_a_device_is_found_by_its_name_or_class(root, name):
    assert G.guide(name, root=root) == ARP


def test_a_role_gives_its_recipe_and_the_pitfalls_only(root):
    r = G.guide("Arpeggiator", "arp", root=root)
    assert "`Synced Rate`: `1/16`" in r and "Chord Trigger" not in r and "Tranpose Mode" in r and "Sources" not in r
    assert "`Style`: `Chord Trigger`" in G.guide("Arpeggiator", "gate", root=root)  # a word for the role


def test_misses_name_what_there_is(root):
    with pytest.raises(ValueError, match="nearest: Arpeggiator"):
        G.guide("Arpegiator", root=root)
    with pytest.raises(ValueError, match="it has: arp, chord-chop"):
        G.guide("Arpeggiator", "pad", root=root)


def test_every_guide_in_the_repo_follows_the_template():
    guides = G.covered()
    assert len(guides) >= 40
    for g in guides:
        assert g["class"] and g["about"] and g["roles"], g["device"]
        for role in g["roles"]:
            assert G.role_name(role.split("(")[0].strip()) in G.KNOWN_ROLES, (g["device"], role)
    for name in ("Simpler", "Arpeggiator", "Auto Filter", "EQ Eight", "Erosion2", "Utility", "StereoGain", "Drum Sampler",
                 "DrumCell", "Auto Pan"):
        assert G.find(name)


def test_the_tool_lists_and_reads(root, monkeypatch):
    monkeypatch.setattr(G, "DEVICES", root)
    m = FastMCP("test")
    live.register(m, lambda: None)
    call = lambda **a: asyncio.run(m.call_tool("live_device_guide", a))[0][0].text
    assert '"MidiArpeggiator"' in call()
    assert "`Gate`: `60 %`" in call(device="Arpeggiator", role="arp")
    with pytest.raises(ToolError, match="nearest"):
        asyncio.run(m.call_tool("live_device_guide", {"device": "Arpegiator"}))
