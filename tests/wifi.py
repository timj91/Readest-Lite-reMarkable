"""A stand-in for the tablet's Wi-Fi: an `nmcli` like NetworkManager's (the service that runs Wi-Fi
on OS 3.28 and later), and the link itself, a relay to the local server that only works while
connected. The test plays the owner, who switches Wi-Fi off or flight mode on, and the air."""
import os, shutil, socket, threading, time
import standin as S

NMCLI = r'''#!/bin/sh
cd "$(dirname "$0")" || exit 1
say() { echo "$(date +%s.%N) $1" >> log; }
case "$*" in
"radio wifi") cat radio ;;
"radio wifi on") say on; echo enabled > r2; mv r2 radio ;;
"radio wifi off") say off; echo disabled > r2; mv r2 radio ;;
"-g GENERAL.STATE device show wlan0") echo "$(cat state) (words)" ;;
"-w 0 device connect wlan0") say connect; : > connect ;;
*) say "unknown: $*"; exit 2 ;;
esac
'''

class Wifi:
    """`up`: connected at the start; `on`: switched on; `join`: seconds to join a network, None
    for never; `sign`: whether wifi-check.sh found how to tell flight mode apart, or 'tablet'
    for a tablet's own settings, which run.sh knows."""
    PORT, SETTINGS = 8011, '/home/root/.config/remarkable/xochitl.conf'
    def __init__(self, cloud, up=True, on=True, join=1.5, sign=True, flight=False):
        self.dir = f'{S.OUT}/homes/wifi-{cloud.name}-{os.getpid()}'; shutil.rmtree(self.dir, ignore_errors=True); os.makedirs(self.dir)
        self.to, self.join, self.sign, self.cut, self.conns, self.srv, self.joined, self.carried = cloud.PORT, join, sign, None, set(), None, None, 0
        cloud.url = f'http://localhost:{self.PORT}'; self.live, self.lock = True, threading.RLock()
        open(f'{self.dir}/nmcli', 'w').write(NMCLI); os.chmod(f'{self.dir}/nmcli', 0o755)
        self.owner(on and not flight, flight); self._state(100 if up and on and not flight else 30 if on and not flight else 20)
        if self.state == 100: self._link(True)
        threading.Thread(target=self._run, daemon=True).start()

    # --- the owner and the air
    def owner(self, on, flight=False):
        self._put('conf', f'[General]\nwifion={str(on).lower()}\nflightmode={str(flight).lower()}\n'); self._put('radio', 'enabled\n' if on else 'disabled\n')
        if self.sign == 'tablet':   # as the tablet keeps it: no line before its first flight
            os.makedirs(os.path.dirname(self.SETTINGS), exist_ok=True); self.flown = flight or getattr(self, 'flown', False)
            open(self.SETTINGS, 'w').write('[General]\n' + (f'AirplaneMode={str(flight).lower()}\n' if self.flown else '') + f'wifion={str(on).lower()}\n')
    def lose(self): self._link(False); self._state(30)

    def _put(self, name, text): open(f'{self.dir}/{name}.new', 'w').write(text); os.rename(f'{self.dir}/{name}.new', f'{self.dir}/{name}')
    def _state(self, n): self.state = n; self._put('state', str(n))
    def on(self): return open(f'{self.dir}/radio').read().strip() == 'enabled'
    def log(self): return [l.split(' ', 1) for l in open(f'{self.dir}/log').read().splitlines()] if os.path.exists(f'{self.dir}/log') else []
    def did(self): return [w for _, w in self.log()]

    def _run(self):
        ask = f'{self.dir}/connect'
        while self.live:
            time.sleep(.05)
            if not self.on():
                if self.state != 20: self._link(False); self._state(20)
                self.joined = None; continue
            told = os.path.exists(ask)
            if told: os.unlink(ask)
            if self.state == 20 or (self.state == 30 and told): self._state(50); self.joined = time.time()
            if self.state == 50:
                if self.join is None:
                    if time.time() - self.joined > 8: self._state(30)
                elif time.time() - self.joined > self.join: self._link(True); self._state(100)

    # --- the link
    def _link(self, up):
        with self.lock:
            if up and not self.srv:
                s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('127.0.0.1', self.PORT)); s.listen(50); self.srv = s
                threading.Thread(target=self._accept, args=(s,), daemon=True).start()
            elif not up and self.srv:
                for c in [self.srv, *self.conns]:
                    try: c.shutdown(socket.SHUT_RDWR)
                    except OSError: pass
                    c.close()
                self.srv, self.conns = None, set()
    def _accept(self, s):
        while True:
            try: a, _ = s.accept()
            except OSError: return
            b = socket.create_connection(('127.0.0.1', self.to))
            with self.lock: self.conns |= {a, b}
            for x, y in ((a, b), (b, a)): threading.Thread(target=self._pump, args=(x, y), daemon=True).start()
    def _pump(self, x, y):
        try:
            while d := x.recv(65536):
                self.carried += len(d)
                if self.cut and self.cut(d): self.cut = None; self.lose(); return
                y.sendall(d)
        except OSError: pass
        for c in (x, y):
            try: c.shutdown(socket.SHUT_RDWR)
            except OSError: pass

    # --- for the tests
    def env(self, data):
        """What the app gets, and what wifi-check.sh left in its data folder."""
        if self.sign is True: open(f'{data}/flight-sign', 'w').write(f'conf\t{self.dir}/conf\tflightmode=true\n')
        return {'READEST_LITE_NMCLI': f'{self.dir}/nmcli'}
    def wait(self, what, timeout=30, why=''):
        t = time.time()
        while time.time() - t < timeout:
            if what(self): return time.time() - t
            time.sleep(.1)
        raise AssertionError(f'{why or "it never happened"}: radio {"on" if self.on() else "off"}, state {self.state}, {self.log()}')
    def wait_off(self, timeout=40): return self.wait(lambda w: not w.on(), timeout, 'Wi-Fi stayed on')
    def close(self): self.live = False; self._link(False)
