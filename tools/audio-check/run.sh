#!/bin/sh
# Brimlo audio check. Usage: tools/audio-check/run.sh "/path/to/video.mov" [--name <video-file-name>]
DIR="$(cd "$(dirname "$0")" && pwd)"
exec uv run --quiet --project "$DIR" python "$DIR/check.py" "$@"
