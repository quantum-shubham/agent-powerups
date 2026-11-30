#!/usr/bin/env sh
# agent-powerups installer. Run `./install.sh --help` for options.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v python3 >/dev/null 2>&1; then PY=python3; elif command -v python >/dev/null 2>&1; then PY=python; else
  echo "agent-powerups needs Python 3.9+ (python3) on PATH." >&2; exit 1; fi
exec "$PY" "$DIR/scripts/install.py" "$@"
