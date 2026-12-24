#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
for name in node npm ffmpeg ffprobe "${PYTHON:-python3.12}"; do command -v "$name" >/dev/null || { echo "Missing $name";exit 1; };done
PYTHON="${PYTHON:-python3.12}"
node -e 'if (Number(process.versions.node.split(".")[0]) < 22) {console.error("Use Node.js 22 or newer");process.exit(1)}'
"$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3,10) else "Use Python 3.10+ or set PYTHON to its path")'
if [[ "${1:-}" = --check ]]; then exit 0; fi
test -x .venv/bin/python || "$PYTHON" -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if ! test -e node_modules/.bin/remotion;then npm ci --legacy-peer-deps --no-audit --no-fund;fi
npm run typecheck
mkdir -p out public/audio projects
