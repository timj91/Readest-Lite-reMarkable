#!/bin/sh
# Checks a reMarkable, then installs Readest Lite on it. Runs on a Mac or Linux computer:
#   sh install.sh                 checks, asks, then installs or updates
#   sh install.sh --check         checks only
#   sh install.sh --remove-menu   takes Readest out of the tablet's menu, and keeps the app
#   sh install.sh --remove        takes out the menu line and the app, and asks about your books
#   sh install.sh NAME            a tablet by its name in ~/.ssh/config, or root@ADDRESS
#   sh install.sh -i KEY          with this SSH key
# It uses your SSH key if the tablet knows it, and otherwise asks for the password, once.
# It takes the download from the folder it's in, or else from GitHub. Nothing on the tablet changes
# before a question, and books, settings, and highlights are kept. On a Paper Pro or Move it then
# offers to put Readest in the tablet's own menu, under AppLoad.
VERSION=0.1.9
SITE=${INSTALL_SITE:-https://github.com/timj91/Readest-Lite-reMarkable/releases/download/v$VERSION}
APPS=/home/root/xovi/exthome/appload
NEEDS_APPLOAD=0.6.0
MENU=/home/root/xovi/exthome/qt-resource-rebuilder NEW=/home/root/readest-menu.new
WATCH=${INSTALL_WATCH:-40}   # seconds the tablet's screens are watched after a restart

USB=10.11.99.1 TABLET= CHECK= REMOVE= KEY=
while [ $# -gt 0 ]; do
	case $1 in
	--check) CHECK=1 ;;
	--remove) REMOVE=app ;;
	--remove-menu) REMOVE=menu ;;
	-i) [ -f "${2:-}" ] || { echo "There is no key file ${2:-after -i}"; exit 2; }; KEY=$2; shift ;;
	-*) sed -n '2,13s/^# //p' "$0"; exit 2 ;;
	*) TABLET=$1 ;;
	esac
	shift
done
HERE=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d) || exit 1
# one connection for everything, so that a password is asked for once
tablet() { ${INSTALL_SSH:-ssh} ${KEY:+-i "$KEY"} $BATCH -o ControlMaster=auto -o ControlPath="$T/ssh" -o ControlPersist=60 -o ConnectTimeout=10 "$TABLET" "$@"; }
trap 'if [ -S "$T/ssh" ]; then ${INSTALL_SSH:-ssh} -o ControlPath="$T/ssh" -O exit "$TABLET" 2>/dev/null; fi; rm -rf "$T"' EXIT
trap 'exit 1' INT TERM
sum() { if command -v sha256sum > /dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1; }

BAD=0 UNSURE=0
good() { printf '  OK       %s\n' "$1"; }
bad() { printf '  STOP     %s\n           %s\n' "$1" "$2"; BAD=$((BAD + 1)); }
unsure() { printf '  UNSURE   %s\n           %s\n' "$1" "$2"; UNSURE=$((UNSURE + 1)); }

echo "Looking for the tablet"
# Without a name: the ones in ~/.ssh/config for the USB address. Two tablets share it, and SSH turns
# down the name whose tablet isn't the one connected.
NAMES=$TABLET
[ -n "$NAMES" ] || NAMES=$(sed -n 's/^[[:space:]]*[Hh][Oo][Ss][Tt][[:space:]=][[:space:]]*//p' "$HOME/.ssh/config" 2>/dev/null | tr ' \t' '\n\n' | grep -v '[*?!#"]' |
	while read -r n; do [ "$(${INSTALL_SSH:-ssh} -G "$n" < /dev/null 2>/dev/null | sed -n 's/^hostname //p')" != "$USB" ] || echo "$n"; done)
# First with a key alone, which asks nothing. The connection stays open for the rest.
BATCH='-o BatchMode=yes -o ConnectTimeout=5' BYKEY= ALSO=
[ -n "$TABLET" ] || ALSO=root@$USB
for TABLET in $NAMES $ALSO; do
	if tablet true < /dev/null > /dev/null 2>&1; then BYKEY=1; break; fi
done
BATCH=
case $NAMES in *[[:space:]]*) ;; ?*) [ -n "$BYKEY" ] || TABLET=$NAMES ;; esac   # the only name there is
if [ -n "$BYKEY" ]; then
	echo "Checking the tablet at $TABLET, with your SSH key."
else
	echo "Checking the tablet at $TABLET. If it asks for a password, it's under Settings, General, Help, Copyrights and licenses."
fi
tablet '
	echo "kernel=$(tr -d "\000" < /sys/devices/soc0/machine)"
	echo "os=$(sed -n "s/^\(IMG_VERSION\|REMARKABLE_RELEASE_VERSION\)=//p" /etc/os-release /usr/share/remarkable/update.conf 2>/dev/null | tr -d "\"" | head -n 1)"
	[ -d /home/root/xovi ] && echo xovi=1
	so=/home/root/xovi/extensions.d/appload.so
	[ -f $so ] && echo "appload=$(sha256sum $so | cut -d " " -f 1)"
	echo "vellum=$(awk "/^P:/ { p = \$0 } /^V:/ && p == \"P:appload\" { print substr(\$0, 3) }" /home/root/.vellum/lib/apk/db/installed 2>/dev/null)"
	[ -d /home/root/xovi/exthome/appload ] && echo folder=1
	for p in $(pidof xochitl); do grep -q appload.so /proc/$p/maps && echo loaded=1; done
	echo "free=$(df -k /home | awk "END { print \$(NF - 2) }")"
	[ -e /home/root/xovi/exthome/appload/readest-lite/readest-lite ] && echo installed=1
	pidof readest-lite > /dev/null && echo running=1
	[ -e /home/root/readest-lite ] && echo books=1
	m=/home/root/xovi/exthome/qt-resource-rebuilder
	[ -f /home/root/xovi/extensions.d/qt-resource-rebuilder.so ] && [ -f $m/hashtab ] && echo rebuilder=1
	[ -e $m/readest-menu.qmd ] && echo menu=1
	echo end=1
' < /dev/null > "$T/found" || true
is() { sed -n "s/^$1=//p" "$T/found" | head -n 1; }

if [ -z "$(is end)" ]; then
	echo
	echo "The tablet didn't answer. Check that:"
	echo "  - it's awake, unlocked, and connected over USB"
	echo "  - developer mode is on (Paper Pro and Move)"
	echo "  - no VPN is on: many VPNs block the USB address"
	echo "  - 'ssh $TABLET' works by itself"
	echo "If it has a name in ~/.ssh/config, or a key of its own, give that: sh install.sh NAME, or sh install.sh -i KEY"
	exit 1
fi

if [ -n "$REMOVE" ]; then
	[ -z "$(is running)" ] || { echo "Readest Lite is open. Close it, wait a minute, then run this again. Nothing was changed."; exit 1; }
	if [ $REMOVE = menu ]; then
		[ -n "$(is menu)" ] || { echo "Readest isn't in this tablet's menu. Nothing was changed."; exit 0; }
		printf 'Take Readest out of the tablet'"'"'s menu? The tablet'"'"'s screens restart once. [y/N] '
	else
		[ -n "$(is menu)$(is installed)$(is books)" ] || { echo "Readest Lite isn't on this tablet. Nothing was changed."; exit 0; }
		printf 'Remove Readest Lite from the tablet? [y/N] '
	fi
	read -r yes
	case $yes in [yY]*) ;; *) echo "Nothing was changed."; exit 0 ;; esac
	BOOKS=
	if [ $REMOVE = app ] && [ -n "$(is books)" ]; then
		echo "Its books, settings, and highlights are on the tablet too. What was synced stays in your Readest account."
		printf 'Delete them from the tablet as well? This can'"'"'t be undone. [y/N] '
		read -r yes
		case $yes in [yY]*) BOOKS=/home/root/readest-lite ;; esac
	fi
	APP=; [ $REMOVE = menu ] || APP=/home/root/xovi/exthome/appload/readest-lite
	tablet "rm -rf $MENU/readest-menu.qmd $MENU/readest-menu.rcc /home/root/readest-menu.new $APP $BOOKS && sync && echo done" < /dev/null > "$T/end"
	[ "$(cat "$T/end")" = done ] || { echo "It couldn't be removed. Run this again."; exit 1; }
	echo "Removed."
	[ -z "$APP" ] || [ -n "$BOOKS" ] || [ -z "$(is books)" ] || echo "The books, settings, and highlights are still in /home/root/readest-lite on the tablet."
	if [ -n "$(is menu)" ] && [ -n "$(is loaded)" ]; then
		echo "The tablet's screens restart now, which takes about half a minute."
		tablet "systemctl restart xochitl" < /dev/null
	elif [ -n "$APP" ]; then
		echo "Tap Reload in AppLoad."
	fi
	exit 0
fi

echo
FILE=readest-lite-paper-pro.tar.gz COLOR=
case $(is kernel | tr '[:lower:]' '[:upper:]') in
*FERRARI*) good "Tablet: reMarkable Paper Pro"; COLOR=1 ;;
*CHIAPPA*) good "Tablet: reMarkable Paper Pro Move"; COLOR=1 ;;
*"REMARKABLE 2"*) good "Tablet: reMarkable 2"; FILE=readest-lite-rm1-rm2.tar.gz ;;
*"REMARKABLE 1"* | *"REMARKABLE PROTOTYPE"*) good "Tablet: reMarkable 1"; FILE=readest-lite-rm1-rm2.tar.gz ;;
*) bad "Tablet: not one this app knows ($(is kernel))" "It supports the Paper Pro, the Paper Pro Move, and the reMarkable 1 and 2." ;;
esac

OS=$(is os)
case $OS in
3.28 | 3.28.* | 3.29 | 3.29.*) good "OS: $OS" ;;
"") unsure "OS: the version wasn't found" "AppLoad $NEEDS_APPLOAD is made for OS 3.28 and 3.29." ;;
*) unsure "OS: $OS" "AppLoad $NEEDS_APPLOAD is made for OS 3.28 and 3.29. This app wasn't tested on others." ;;
esac

GET="Install it with reManager (https://github.com/rmitchellscott/reManager) or Vellum (https://github.com/vellum-dev/vellum-cli)."
HAS=$(is vellum); HAS=${HAS%-r*}
case $(is appload) in   # AppLoad 0.6.0's own files, for 64-bit and 32-bit tablets
5b2dd6c066da6932d88a1d62be1068ca5ba751f481636dd51f727221db62e3ad | 28082cb18c5ca26740d15babc7334388866394004040a659613a0640047cb551) HAS=0.6.0 ;;
esac
if [ -z "$(is xovi)" ]; then
	bad "XOVI and AppLoad: not installed" "$GET"
elif [ -z "$(is appload)" ]; then
	bad "AppLoad: not installed" "$GET"
else
	OLDEST=$(printf '%s\n%s\n' "$NEEDS_APPLOAD" "$HAS" | sort -t . -k 1,1n -k 2,2n -k 3,3n | head -n 1)
	if [ -z "$HAS" ]; then
		unsure "AppLoad: installed, but the version wasn't found" "This app needs $NEEDS_APPLOAD."
	elif [ "$HAS" = "$NEEDS_APPLOAD" ]; then
		good "AppLoad: $HAS"
	elif [ "$OLDEST" = "$HAS" ]; then
		bad "AppLoad: $HAS, and this app needs $NEEDS_APPLOAD" "Update it with reManager or Vellum."
	else
		unsure "AppLoad: $HAS" "It's newer than $NEEDS_APPLOAD, the version this app was tested with."
	fi
	[ -n "$(is folder)" ] || good "AppLoad has no apps yet. Its folder will be made."
	[ -n "$(is loaded)" ] || unsure "AppLoad isn't running" "Installing works, but start XOVI before you look for the app. A restart of the tablet can stop it."
fi

FREE=$(is free)
if [ "${FREE:-0}" -ge 512000 ]; then good "Free space: $((FREE / 1024)) MB"; else bad "Free space: $((${FREE:-0} / 1024)) MB" "500 MB are needed."; fi
[ -z "$(is running)" ] || bad "Readest Lite is open" "Close it from AppLoad's bar, wait a minute, then run this again."

echo
if [ $BAD -gt 0 ]; then echo "Nothing was installed. Fix what says STOP, then run this again."; exit 1; fi
[ -z "$CHECK" ] || { echo "The tablet is ready. Nothing was installed."; exit 0; }

if [ -n "$(is installed)" ]; then printf 'Replace the installed Readest Lite with %s? Your books and settings stay. [y/N] ' "$VERSION"; else printf 'Install Readest Lite %s? [y/N] ' "$VERSION"; fi
read -r yes
case $yes in [yY]*) ;; *) echo "Nothing was installed."; exit 0 ;; esac

if [ -f "$HERE/$FILE" ] && [ -f "$HERE/SHA256SUMS" ]; then
	cp "$HERE/$FILE" "$HERE/SHA256SUMS" "$T/"
else
	echo "Downloading $FILE"
	curl -fL --progress-bar -o "$T/$FILE" "$SITE/$FILE" && curl -fsSL -o "$T/SHA256SUMS" "$SITE/SHA256SUMS" ||
		{ echo "The download failed. Nothing was installed."; exit 1; }
fi
[ "$(sum "$T/$FILE")" = "$(awk -v f="$FILE" '$2 == f { print $1 }' "$T/SHA256SUMS")" ] ||
	{ echo "The download is damaged: its checksum is wrong. Nothing was installed."; exit 1; }

echo "Copying it to the tablet"
# into a folder beside AppLoad's, checked there, and only then put in place
tablet "rm -rf /home/root/readest-lite.install && mkdir /home/root/readest-lite.install && tar -xz -C /home/root/readest-lite.install" < "$T/$FILE" &&
	tablet "cd /home/root/readest-lite.install/readest-lite && sha256sum -c SHA256SUMS > /dev/null && mkdir -p $APPS && rm -rf $APPS/readest-lite && mv /home/root/readest-lite.install/readest-lite $APPS/ && rmdir /home/root/readest-lite.install && echo done" < /dev/null > "$T/end"
if [ "$(cat "$T/end" 2>/dev/null)" != done ]; then
	tablet "rm -rf /home/root/readest-lite.install" < /dev/null
	echo "The copy didn't finish. Run this again."
	exit 1
fi
echo "Installed. On the tablet, open AppLoad, tap Reload, then Readest Lite."

# The line in the tablet's own menu. It's made for one OS and one AppLoad, so elsewhere it's left out.
menu_state() {   # what stands in the way, or: there, old, new
	[ -n "$COLOR" ] || { echo "it's made for the Paper Pro and the Move"; return; }
	case $OS in 3.29.*) ;; *) echo "it's made for OS 3.29"; return ;; esac
	[ -n "$(is rebuilder)" ] || { echo "qt-resource-rebuilder, which AppLoad's own menu line needs too, wasn't found"; return; }
	[ -n "$(is loaded)" ] || { echo "AppLoad isn't running"; return; }
	tablet "
		cd $APPS/readest-lite/menu || exit
		for n in \$(grep -v '^;' readest-menu.qmd | grep -oE '[0-9]{6,}' | sort -u); do
			grep -q \$n /home/root/xovi/extensions.d/appload.so || { echo \"this AppLoad's own menu line differs from the one in $NEEDS_APPLOAD\"; exit; }
		done
		{ echo 'VERSION $OS'; cat readest-menu.qmd; } > /tmp/readest-menu.qmd
		if cmp -s /tmp/readest-menu.qmd $MENU/readest-menu.qmd && cmp -s readest-menu.rcc $MENU/readest-menu.rcc; then echo there
		elif [ -e $MENU/readest-menu.qmd ]; then echo old
		else echo new; fi
		rm -f /tmp/readest-menu.qmd
	" < /dev/null
}
STATE=$(menu_state)
case $STATE in
there) echo "Readest is in the tablet's menu already."; exit 0 ;;
new | old) ;;
*) echo "Readest can't be put in the tablet's own menu: ${STATE:-the tablet no longer answers}."; exit 0 ;;
esac

back() {
	echo "If the tablet's screen stays blank or stuck:"
	echo "  1. Hold its power button until it turns off, then turn it on again. It starts without XOVI,"
	echo "     with its normal menu, unless you made XOVI start by itself."
	echo "  2. Run: sh install.sh $TABLET --remove-menu"
	echo "  3. Start XOVI again the way you usually do."
}
report() { tablet "tail -n 400 $NEW/log" < /dev/null > readest-menu-log.txt 2>/dev/null; }
echo
echo "Readest can also be in the tablet's own menu, under AppLoad."
echo "That restarts the tablet's screens once. Close any open notebook first."
echo "The restart is watched. If something goes wrong, the menu line is taken out by itself."
back
if [ "$STATE" = old ]; then printf "Renew Readest's line in the tablet's menu? [y/N] "; else printf 'Put Readest in the menu? [y/N] '; fi
read -r yes
case $yes in [yY]*) ;; *) echo "The menu stays as it is."; exit 0 ;; esac

# only for the version that's on the tablet now: after an update the line stays away and the menu is whole
tablet "rm -rf /home/root/readest-menu.new && cp -R $APPS/readest-lite/menu $NEW && { echo 'VERSION $OS'; cat $APPS/readest-lite/menu/readest-menu.qmd; } > $NEW/readest-menu.qmd && echo done" < /dev/null > "$T/end"
[ "$(cat "$T/end")" = done ] || { echo "The menu line couldn't be copied. The menu stays as it is."; exit 1; }
tablet "systemd-run -q sh $NEW/try.sh $MENU $WATCH 2> /dev/null || setsid sh $NEW/try.sh $MENU $WATCH > /dev/null 2>&1 < /dev/null &" < /dev/null
echo "The tablet's screens restart now. Watching them for $WATCH seconds. Enter your passcode on the tablet if it asks."
i=0 R=
while [ $i -lt $((WATCH + 60)) ] && [ -z "$R" ]; do sleep 2; i=$((i + 2)); R=$(tablet "cat $NEW/result 2>/dev/null" < /dev/null 2>/dev/null); done
case $R in
undone*)
	report
	echo "The menu line didn't work: ${R#undone }."
	echo "It's taken out again, and the tablet's screens restarted. Readest Lite is in AppLoad. What the tablet reported is in readest-menu-log.txt."
	exit 1 ;;
good | unseen) ;;
*) echo "The tablet no longer answers, so it isn't known how the restart went."; back; exit 1 ;;
esac
printf 'Look at the tablet. Does it show its normal screens, with Readest under AppLoad in the menu? [y/n] '
read -r yes
case $yes in
[nN]*)
	report
	tablet "rm -rf $MENU/readest-menu.qmd $MENU/readest-menu.rcc /home/root/readest-menu.new && sync && systemctl restart xochitl" < /dev/null
	echo "Taken out again, and the tablet's screens restarted. Readest Lite is in AppLoad. What the tablet reported is in readest-menu-log.txt."
	exit 1 ;;
esac
tablet "rm -rf /home/root/readest-menu.new" < /dev/null
echo "Done. Tap Readest in the menu to open it. To take it out: sh install.sh $TABLET --remove-menu"
