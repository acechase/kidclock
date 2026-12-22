#!/usr/bin/env bash
# Open the weather page on the Portal dressed for a sky (for screenshots), e.g. tools/test-weather.sh RAINY
#   no argument = whatever the real weather picks; an unknown sky lists the ones in weather/WeatherSky.kt.
set -euo pipefail
cd "$(dirname "$0")/.."
. tools/env.sh
PKG=com.acechase.kidclock
SKIES=$(sed -nE 's/^ +([A-Z]+)\(intArrayOf.*/\1/p' app/src/main/java/com/acechase/kidclock/weather/WeatherSky.kt)
[[ $# -eq 0 ]] || grep -qxF -- "$1" <<< "$SKIES" || { echo "usage: $0 [$(tr '\n' '|' <<< "$SKIES" | sed 's/|$//')]" >&2; exit 2; }
adb -s "$PORTAL_SERIAL" shell am broadcast --include-stopped-packages -n $PKG/.alarm.BootReceiver -a $PKG.TEST_WEATHER ${1:+--es sky "$1"}
