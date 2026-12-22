#!/bin/sh
set -eu
# AWM owns the one-device lease. Use --device-keep-apps; the runner removes only
# its freshly installed viewer after every output has been retrieved successfully.
# No Unity Editor, build, original-game install, or original-game account operation.
command -v python3 >/dev/null 2>&1 || { printf 'python3 is required on this worker\n' >&2; exit 70; }
exec python3 viewer_runner.py "$@"
