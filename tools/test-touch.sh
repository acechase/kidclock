#!/usr/bin/env bash
# Do on the Portal what a finger does on the clock, from adb (the 1280x800 screen).
#   tools/test-touch.sh weather | settings | picker
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
case "${1:-}" in
  weather)  INPUT="tap 1130 100" ;;                   # the weather, top right
  settings) INPUT="swipe 60 60 60 60 1200" ;;         # hold the top-left corner past a second
  picker)   INPUT="swipe 640 400 640 400 1200" ;;     # hold the time past a second
  *)        echo "usage: $0 weather|settings|picker" >&2; exit 2 ;;
esac
adb -s "$PORTAL_SERIAL" shell input $INPUT
