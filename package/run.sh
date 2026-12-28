#!/bin/sh
# Readest Lite on a reMarkable, started by AppLoad (which sets QTFB_KEY).
# The library, settings, log and temporary files stay in $DATA; Import starts in $DATA/Import.
EXT=$(cd "$(dirname "$0")" && pwd)
DATA=${READEST_LITE_DATA:-/home/root/readest-lite}
CONFIG=$DATA/.config/com.bilingify.readest-lite

# The screen, by the model's name in the kernel (AppLoad's shim tells the models apart by it too).
# SCALE is device pixels per page pixel: text comes out the same size on each screen.
case $(tr a-z A-Z < "${READEST_LITE_MODEL:-/sys/devices/soc0/machine}") in
*FERRARI*) SIZE=1620x2160 SCALE=2 COLOR=true ;;    # Paper Pro, 229 ppi
*CHIAPPA*) SIZE=954x1696 SCALE=2.25 COLOR=true ;;  # Paper Pro Move, 264 ppi
*) SIZE=1404x1872 SCALE=2 COLOR=false ;;           # reMarkable 1 and 2, 226 ppi (never tried on one)
esac

mkdir -p "$DATA/tmp" "$DATA/Import" "$CONFIG"
# first start only: highlights in colour on a colour screen, and a page number that counts every
# turn. No usage statistics: Readest asks new readers, but takes a settings file for an earlier yes.
[ -e "$CONFIG/settings.json" ] ||
	echo "{\"globalViewSettings\":{\"isEink\":true,\"isColorEink\":$COLOR,\"stablePageNumbers\":false},\"telemetryEnabled\":false}" > "$CONFIG/settings.json"
export HOME="$DATA" TMPDIR="$DATA/tmp"
export BLITZ_TAURI_WINDOW=qtfb BLITZ_TAURI_SIZE="${READEST_LITE_SIZE:-$SIZE}" BLITZ_TAURI_SCALE="${READEST_LITE_SCALE:-$SCALE}"
export BLITZ_FONTS="$EXT/fonts" READEST_LITE_DOCUMENTS="$DATA/Import"
export READEST_LITE_EINK=1 READEST_LITE_DEVICE=reMarkable READEST_LITE_NO_AUDIO=1 READEST_LITE_NO_DRAWING=1 READEST_LITE_PEN_SELECTS=1 READEST_LITE_NO_EDGE_BARS=1

# Wi-Fi: the app wakes it to sync, through the tablet's own network service, and puts it back.
# READEST_LITE_NMCLI= (empty) leaves Wi-Fi alone. flight-sign says what tells flight mode from Wi-Fi
# switched off: a line in the tablet's own settings, as wifi-check.sh found it on OS 3.29. The line
# isn't there before flight mode was first used, so another OS counts only once it is. What
# wifi-check.sh saved on this tablet goes first. With neither, the app asks before it turns Wi-Fi on.
NMCLI=$(command -v nmcli)
SIGN=$DATA/flight-sign
if [ ! -s "$SIGN" ] && { grep -q '^IMG_VERSION="*3\.29\.' /etc/os-release || grep -q '^AirplaneMode=' /home/root/.config/remarkable/xochitl.conf; } 2>/dev/null; then
	SIGN=$EXT/flight-sign
fi
export READEST_LITE_NMCLI="${READEST_LITE_NMCLI-$NMCLI}" READEST_LITE_FLIGHT_SIGN="$SIGN"

# The last run may still be sending its last page: it stops on being told again.
OLD=$(cat "$DATA/tmp/pid" 2>/dev/null)
if [ -n "$OLD" ] && grep -q readest-lite "/proc/$OLD/cmdline" 2>/dev/null; then
	kill "$OLD"
	for _ in 1 2 3 4 5 6 7 8 9 10; do
		kill -0 "$OLD" 2>/dev/null || break
		sleep 0.5
	done
	kill -9 "$OLD" 2>/dev/null
fi
echo $$ > "$DATA/tmp/pid"

# exec: AppLoad's close button ends the process it started
exec ${READEST_LITE_RUNNER:-} "$EXT/readest-lite" "$@" > "$DATA/readest-lite.log" 2>&1
