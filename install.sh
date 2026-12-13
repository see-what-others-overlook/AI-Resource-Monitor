#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
python3 -B -m unittest discover -s tests -v
printf '\nReady. Run: %s/run.sh\n' "$PWD"
if command -v macmon >/dev/null 2>&1 || [ -x /opt/homebrew/bin/macmon ]; then echo 'Optional macmon provider detected.'; else echo 'Optional GPU/temperature/fan provider: brew install macmon (not installed automatically).'; fi
