#!/bin/bash
# I'ECO website — local preview. Double-click this file, or run:  bash start.command
cd "$(dirname "$0")"
PORT=8080
echo "I'ECO website is running at http://localhost:$PORT  (press Ctrl+C to stop)"
( sleep 1; open "http://localhost:$PORT" ) &
if command -v python3 >/dev/null 2>&1; then python3 -m http.server "$PORT"
else npx --yes serve -l "$PORT" .
fi
