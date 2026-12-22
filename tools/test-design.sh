#!/usr/bin/env bash
# Switch the Portal's background and look from adb (for screenshots), by index or by name:
#   tools/test-design.sh 8 9        tools/test-design.sh Notebook "Marker Stacked"
# With no arguments, lists both from the code. Pass -1 to leave one as it is.
# Showing a design this way dismisses any holiday design for the day.
set -euo pipefail
cd "$(dirname "$0")/.."
SRC=app/src/main/java/com/acechase/kidclock
names() { sed -n "/val $2 = listOf(/,/)/p" "$SRC/$1" | grep -o '"[^"]*"' | tr -d '"'; }
FACES=$(names faces/ClockFace.kt NAMES)
LOOKS=$(names looks/LookCatalog.kt names)
index() { # value, names, kind
  if [[ "$1" =~ ^-?[0-9]+$ ]]; then echo "$1"; return; fi
  local n; n=$(grep -nixF -- "$1" <<< "$2" | cut -d: -f1)
  [[ -n "$n" ]] || { echo "no $3 called \"$1\"; run $0 for the list" >&2; exit 2; }
  echo $((n - 1))
}
if [[ $# -eq 0 ]]; then
  echo "faces:"; awk '{print "  " NR-1 " " $0}' <<< "$FACES"
  echo "looks:"; awk '{print "  " NR-1 " " $0}' <<< "$LOOKS"
  exit 0
fi
FACE=$(index "$1" "$FACES" face)
LOOK=$(index "${2:--1}" "$LOOKS" look)
. tools/env.sh
PKG=com.acechase.kidclock
adb -s "$PORTAL_SERIAL" shell am broadcast --include-stopped-packages -n $PKG/.alarm.BootReceiver -a $PKG.TEST_DESIGN --ei face "$FACE" --ei look "$LOOK"
