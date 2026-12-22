#!/usr/bin/env bash
# Show a holiday design on the Portal now, to check it without waiting for the date.
#   tools/test-holiday.sh halloween      pretend today is in Halloween's window
#   tools/test-holiday.sh off            back to the real calendar
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
PKG=com.acechase.kidclock
IDS=$(sed -nE 's/^ +[A-Z_]+\("([a-z0-9]+)", ".*/\1/p' app/src/main/java/com/acechase/kidclock/holiday/Holiday.kt)
ID="${1:-}"
grep -qxF -- "${ID:-none}" <<< "$IDS"$'\n'off || { echo "usage: $0 $(tr '\n' '|' <<< "$IDS")off" >&2; exit 2; }
adb -s "$PORTAL_SERIAL" shell am broadcast --include-stopped-packages -n $PKG/.alarm.BootReceiver -a $PKG.TEST_HOLIDAY --es id "$ID"
