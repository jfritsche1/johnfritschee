#!/usr/bin/env bash
# Transcribe + caption a day's video in one shot, with the GPU env set up.
#
#   ./src/run.sh 8            # transcribe day 8 then build its captions
#   ./src/run.sh 8 --no-caps  # transcribe only
#
# Handles the CTranslate2 / faster-whisper gotcha: the bundled NVIDIA libs must be
# on LD_LIBRARY_PATH or it errors "libcublas.so.12 not found". See MEMORY.md.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d .venv ]; then
  echo "No .venv — create it first (uv venv && uv pip install faster-whisper nvidia-cublas-cu12 nvidia-cudnn-cu12). See MEMORY.md." >&2
  exit 1
fi

SP="$(.venv/bin/python -c 'import site; print(site.getsitepackages()[0])')"
LIBS="$(find "$SP/nvidia" -name lib -type d 2>/dev/null | paste -sd:)"
export LD_LIBRARY_PATH="${LIBS}:${LD_LIBRARY_PATH:-}"

DAY="${1:?usage: src/run.sh <day-number> [--no-caps]}"
.venv/bin/python src/transcribe.py "$DAY"
if [ "${2:-}" != "--no-caps" ]; then
  .venv/bin/python src/make_captions.py "$DAY"
fi
