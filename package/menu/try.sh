#!/bin/sh
# Runs on the tablet by itself, so that it goes on if the cable comes out: puts the files in place,
# restarts the tablet's screens, and watches them. If anything is wrong, it takes the files out again.
NEW=/home/root/readest-menu.new
D=${1:-/home/root/xovi/exthome/qt-resource-rebuilder}
SECONDS_TO_WATCH=${2:-40}
say() { echo "$1" > $NEW/result.tmp; mv $NEW/result.tmp $NEW/result; }
pid() { systemctl show -p MainPID xochitl | sed 's/^MainPID=//'; }
log() { journalctl -u xochitl --since "@$FROM" -o cat 2>/dev/null; }
wrong() { grep -E 'is not a type|non-existent property|Syntax error|Expected token|Type .* unavailable' | grep -c '\.qml:'; }
undo() {
	rm -f $D/readest-menu.qmd $D/readest-menu.rcc; sync
	systemctl reset-failed xochitl 2>/dev/null
	systemctl restart xochitl
	say "undone $1"; exit 1
}

FROM=$(($(date +%s) - 86400)); BEFORE=$(log | wrong)
cp $NEW/readest-menu.rcc $D/readest-menu.rcc.new && mv $D/readest-menu.rcc.new $D/readest-menu.rcc &&
	cp $NEW/readest-menu.qmd $D/readest-menu.qmd.new && mv $D/readest-menu.qmd.new $D/readest-menu.qmd || { rm -f $D/readest-menu.*; say "undone the files could not be copied"; exit 1; }
sync
FROM=$(date +%s)
systemctl restart xochitl || undo "the tablet's screens did not start"
P=$(pid); i=0
while [ $i -lt "$SECONDS_TO_WATCH" ]; do
	sleep 1; i=$((i + 1))
	NOW=$(pid)
	[ -n "$NOW" ] && [ "$NOW" != 0 ] && [ "$NOW" = "$P" ] || undo "the tablet's screens stopped"
	[ $((i % 4)) = 0 ] || continue
	log > $NEW/log
	! grep readest-menu $NEW/log | grep -qE 'Failed to load|has been removed|have been blocked' || undo "the tablet turned the menu line down"
	! grep -E 'Error while processing' $NEW/log | grep -q readest-menu || undo "the menu line did not fit this tablet's menu"
done
grep -q appload.so /proc/"$P"/maps || undo "AppLoad did not start with the tablet's screens"
[ "$BEFORE" != 0 ] || [ "$(wrong < $NEW/log)" = 0 ] || undo "the tablet's screens reported a fault"
if grep -q 'Loading file readest-menu.qmd' $NEW/log; then say "good"; else say "unseen"; fi
