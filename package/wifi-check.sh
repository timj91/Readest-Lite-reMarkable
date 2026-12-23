#!/bin/sh
# Finds out how this tablet shows flight mode, so that Readest Lite can turn Wi-Fi on when it is
# merely switched off and never while flight mode is on. The app knows this for OS 3.29. On another
# OS, if the app asks before every sync, run it once over the USB cable:
#   sh wifi-check.sh
# It changes nothing on the tablet but $DATA/flight-sign, and it prints no passwords: it only looks
# at settings that are on or off and have to do with radios.
DATA=${READEST_LITE_DATA:-/home/root/readest-lite}
SETTINGS=${WIFI_CHECK_SETTINGS:-/home/root/.config/remarkable}
RFKILL=${WIFI_CHECK_RFKILL:-/sys/class/rfkill}
NMCLI=${READEST_LITE_NMCLI:-nmcli}
WORK=$(mktemp -d) || exit 1
trap 'rm -rf "$WORK"' EXIT

look() {
	for f in "$SETTINGS"/*.conf; do
		[ -f "$f" ] || continue
		grep -iE '^ *[a-z0-9_.-]*(wi-?fi|wlan|wireless|radio|flight|air(plane)?_?mode|airplane|bluetooth)[a-z0-9_.-]* *= *(true|false|on|off|yes|no|0|1) *$' "$f" |
			sed "s/^ *//; s/ *\$//; s|^|conf	$f	|"
	done
	for r in "$RFKILL"/*; do
		[ "$(cat "$r/soft" 2>/dev/null)" = 1 ] && printf 'rfkill\t%s\n' "$(cat "$r/type")"
	done
	return 0
}

# $1: the name of the state, $2: what to do
state() {
	printf '\n%s\nThen press Enter here. ' "$2"
	read -r _
	sleep "${WIFI_CHECK_WAIT:-4}"
	look | sort -u > "$WORK/$1"
	echo "$($NMCLI radio wifi 2>&1)" > "$WORK/$1.radio"
	echo "Wi-Fi radio: $(cat "$WORK/$1.radio")"
	sed 's/^/  /' "$WORK/$1"
}

state on "1 of 3. On the tablet, have Wi-Fi switched on and flight mode off."
state off "2 of 3. Switch Wi-Fi off, in Settings > Wi-Fi. Leave flight mode off."
state flight "3 of 3. Switch Wi-Fi on again, then turn flight mode on."
echo
if [ "$(cat "$WORK/off.radio")" != disabled ] || [ "$(cat "$WORK/flight.radio")" != disabled ]; then
	echo "Not as expected: the radio should read disabled in steps 2 and 3. Nothing was saved."
	exit 1
fi
# what shows in flight mode alone
cat "$WORK/on" "$WORK/off" > "$WORK/other"
sign=$(grep -vxFf "$WORK/other" "$WORK/flight" | head -n 1)
if [ -n "$sign" ]; then
	mkdir -p "$DATA" && printf '%s\n' "$sign" > "$DATA/flight-sign"
	echo "Saved. Readest Lite can tell flight mode apart here, by: $sign"
	echo "It will turn Wi-Fi on for a sync when it is off, and never in flight mode."
else
	rm -f "$DATA/flight-sign"
	echo "Flight mode looks the same as Wi-Fi switched off on this tablet."
	echo "Readest Lite will leave Wi-Fi off, and ask before turning it on when you tap Sync."
fi
echo "You can turn flight mode off again."
