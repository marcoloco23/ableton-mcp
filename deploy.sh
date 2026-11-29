#!/bin/bash
# Deploy AbletonMCP handler changes and hot-reload

set -e

SRC="$(dirname "$0")/AbletonMCP_Remote_Script"
APP_DEST="/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/MIDI Remote Scripts/AbletonMCP"
CLI="$(dirname "$0")/ableton-cli.py"

echo "Syncing to App-Resources..."
# macOS blocks writes to /Applications/.../*.app/Contents without sudo. The
# User Remote Scripts copy below is what Live actually loads, so don't let
# this kill the deploy.
if rsync -a --delete "$SRC/" "$APP_DEST/" 2>/dev/null; then
    find "$APP_DEST" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
    echo "  App-Resources OK"
else
    echo "  App-Resources skipped (sandboxed path — User Remote Scripts is authoritative)"
fi

# Sync to every installed Live version's User Remote Scripts (auto-covers updates)
for live_pref in "$HOME/Library/Preferences/Ableton/Live "*; do
    [ -d "$live_pref/User Remote Scripts" ] || continue
    user_dest="$live_pref/User Remote Scripts/AbletonMCP"
    echo "Syncing to $user_dest"
    rsync -a --delete "$SRC/" "$user_dest/"
    find "$user_dest" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
done
echo "Cleared __pycache__."

# The safety file. Without one, deleting is off, and the recorder's own clean-up (a take's clip, a REC track)
# is a delete: every take would fail or leave REC tracks in the set (29.11.2026 review). So a first deploy writes
# one that allows deleting; an existing file is never touched.
SAFETY="${ABLETON_MCP_SAFETY_CONFIG:-$HOME/.config/ableton-mcp/safety.json}"
if [ ! -e "$SAFETY" ]; then
    mkdir -p "$(dirname "$SAFETY")"
    printf '{\n  "allow": {"delete": true}\n}\n' > "$SAFETY"
    echo "Wrote $SAFETY (allow.delete true)"
fi

# Hot-reload via socket
echo "Sending reload_handlers..."
python3 "$CLI" reload_handlers

echo "Done."
