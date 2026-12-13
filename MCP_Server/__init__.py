"""Ableton Live integration through the Model Context Protocol."""

__version__ = "0.1.0"

# Expose key classes and functions for easier imports. The server needs the `mcp` package; the client
# (MCP_Server.client) doesn't, and the dj CLI imports it from an environment without `mcp` (13.12.2026).
try:
    from .server import AbletonConnection, get_ableton_connection
except ModuleNotFoundError as e:  # pragma: no cover - only where `mcp` isn't installed
    if e.name != "mcp" and not str(e.name or "").startswith("mcp."):
        raise