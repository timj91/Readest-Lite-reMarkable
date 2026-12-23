#!/usr/bin/env python3
"""The faults run.sh plants, one at a time:  plant.py NAME readest/   |   plant.py --list"""
import sys
LITE, APP = 'apps/readest-lite/crates/tauri-runtime-blitz/src/', 'apps/readest-app/src/app/reader/'
QTFB, WIFI, DISPLAY = LITE + 'qtfb.rs', LITE + 'wifi.rs', LITE + 'display.rs'
PROGRESS, CONTENT = APP + 'hooks/useProgressSync.ts', APP + 'components/ReaderContent.tsx'
# name: (what is broken, the test that must notice, file, code, broken code)
FAULTS = {
 'colors': ('Red and blue are swapped in the picture', 'same_picture', DISPLAY, '*d = [p[2], p[1], p[0], 255];', '*d = [p[0], p[1], p[2], 255];'),
 'box': ('The refreshed area is one pixel column too narrow', 'tap_forward', QTFB, '&message(UPDATE, &[UPDATE_PARTIAL, x, y, w, h])', '&message(UPDATE, &[UPDATE_PARTIAL, x, y, w - 1, h])'),
 'resting': ('A resting finger counts as a second press', 'resting_finger', QTFB, '(0, Some(d)) if d.who == who && d.at == at => d.heard = now,', '(0, Some(d)) if false && d.who == who && d.at == at => d.heard = now,'),
 'edge': ("AppLoad's strip at the top edge isn't guarded", 'pulling_down', QTFB, 'let edge = source == 0x10 && at.1 < EDGE;', 'let edge = false && source == 0x10 && at.1 < EDGE;'),
 'silent': ('A finger that never lifts holds the screen', 'never_lifts', QTFB, 'const SILENT: Duration = Duration::from_secs(1);', 'const SILENT: Duration = Duration::from_secs(1000);'),
 'stays-on': ('Wi-Fi is never switched off again', 'a_highlight_turns', WIFI, 'self.nmcli(&["radio", "wifi", "off"]);', ''),
 'flight': ("Flight mode isn't looked at", 'flight_mode_is', WIFI, 'match self.in_flight() {', 'match Some(false) {'),
 'turns-hold': ('Page turns keep Wi-Fi on', 'reading_on', WIFI, 'at.elapsed() < PART);', 'at.elapsed() < PART * 1000);'),
 'killed': ('Nothing switches Wi-Fi off if the app is killed', 'test_killed_while', WIFI, 'self.guard();', ''),
 'no-wait': ('It syncs without waiting for a real connection', 'no_network_says', WIFI, '} else if device == 100 {\n                if (fresh && !waited) || reachable(name, *port) {', '} else if radio {\n                if true || fresh || reachable(name, *port) {'),
 'turns-wake': ('Page turns switch Wi-Fi on', 'page_turns_never', PROGRESS, "    markUnsent(bookKey.split('-')[0]!, 'place');\n    handleAutoSync();", "    markUnsent(bookKey.split('-')[0]!, 'place');\n    if (managesWifi()) void wakeWifi();\n    handleAutoSync();"),
 'closing': ("Closing a book doesn't send your place", 'page_turns_never', CONTENT, 'if (!hasUnsent() || !appService) return;', 'if (hasUnsent() || !appService) return;'),
}
if __name__ == '__main__':
    if sys.argv[1] == '--list': print('\n'.join(f'{n} {f[1]} {"ts" if f[2].endswith(("ts", "tsx")) else "rust"}' for n, f in FAULTS.items())); sys.exit()
    _, _, path, code, broken = FAULTS[sys.argv[1]]; path = sys.argv[2] + '/' + path; s = open(path).read()
    if s.count(code) != 1: sys.exit(f'{sys.argv[1]}: found {s.count(code)} times')
    open(path, 'w').write(s.replace(code, broken))
