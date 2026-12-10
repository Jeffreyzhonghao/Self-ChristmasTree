#!/bin/sh
# MochiTree photo skin - local static server (macOS / Linux)
set -e
cd "$(dirname "$0")"
PORT="${1:-8818}"

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "Python not found. Any static server pointed at this folder works, e.g.: npx serve ."
  exit 1
fi

echo "serving: $(pwd)"
echo "open:    http://127.0.0.1:$PORT/"
exec "$PY" -m http.server "$PORT" --bind 127.0.0.1
