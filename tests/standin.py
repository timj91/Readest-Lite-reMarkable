"""A stand-in for AppLoad's window server, for testing Readest Lite off the tablet.

Follows rm-appload 0.6.0 (src/qtfb/common.h and fbmanagement.cpp): the socket /tmp/qtfb.sock, the
24- and 32-byte messages, shared memory filled with white, and the 1-second pause on a change of
refresh mode and on a full refresh. It starts the packaged app the way AppLoad does (run.sh, with QTFB_KEY), and fails a
test at once when the app breaks the protocol. What it can't show: the e-ink panel, the real touch
and pen hardware, and AppLoad's own behaviour inside the tablet's interface.

`panel` is what the e-ink screen would show: only the boxes the app announced are copied to it.
"""
import json, mmap, os, random, shutil, signal, socket, struct, subprocess, threading, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get('LITE_APP', os.path.join(os.path.dirname(HERE), 'readest-lite'))
OUT = os.environ.get('LITE_OUT', '/tmp/lite-tests')
SOCK = '/tmp/qtfb.sock'
CHANCE = random.SystemRandom()   # a test may seed the other one, and /dev/shm is shared
class Model:
    def __init__(self, kernel, w, h, scale, cpu, color=True, arm=64): self.__dict__.update(locals())
# Screens as in AppLoad 0.6.0's common.h; kernel names as its shim reads them.
MODELS = {'Paper Pro': Model('reMarkable Ferrari', 1620, 2160, 2, 'cortex-a53'), 'Paper Pro Move': Model('reMarkable Chiappa', 954, 1696, 2.25, 'cortex-a55'),
          'reMarkable 2': Model('reMarkable 2.0', 1404, 1872, 2, 'cortex-a7', False, 32), 'reMarkable 1': Model('reMarkable 1.0', 1404, 1872, 2, 'cortex-a9', False, 32)}
NAME = os.environ.get('LITE_MODEL', 'Paper Pro Move'); MODEL = MODELS[NAME]; PRO = NAME == 'Paper Pro'; SMALL = MODEL.w == 1404
QEMU = 'qemu-aarch64-static' if MODEL.arm == 64 else 'qemu-arm-static'
def place(pro, move, small): """Where a button is, by model."""; return pro if PRO else small if SMALL else move
W, H = MODEL.w, MODEL.h
TOUCH, PEN, BUTTON = 0x10, 0x20, 0x30
RIGHT, LEFT, PGDN, PGUP, SPACE = 0x01000014, 0x01000012, 0x01000017, 0x01000016, 0x20


class AppLoad:
    def __init__(self, data, args=(), env=None, serve=True, key=None, answer='ok', rotation=0):
        self.data, self.errors, self.updates, self.messages = data, [], [], []
        self.answer, self.t0, self.hung_up, self.conn = answer, time.time(), None, None
        self.panel = np.full((H, W, 4), 255, np.uint8)
        self.key = CHANCE.randrange(10_000_000)
        self.rotation, self.lock, self.shm = rotation, threading.Lock(), None
        if os.path.exists(SOCK): os.unlink(SOCK)
        if serve:
            self.srv = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            self.srv.bind(SOCK); self.srv.listen(4)
            threading.Thread(target=self._accept, daemon=True).start()
        e = {'PATH': os.environ['PATH'], 'READEST_LITE_DATA': data, 'QEMU_CPU': MODEL.cpu, 'READEST_LITE_MODEL': f'{OUT}/homes/kernel',
             'READEST_LITE_RUNNER': QEMU, 'READEST_LITE_NMCLI': f'{HERE}/nmcli-on'}
        os.makedirs(OUT + '/homes', exist_ok=True); mine = f"{e['READEST_LITE_MODEL']}-{CHANCE.getrandbits(31)}"
        with open(mine, 'w') as f: f.write(MODEL.kernel + '\n')
        os.rename(mine, e['READEST_LITE_MODEL'])   # another test may be reading it
        if key is None: e['QTFB_KEY'] = str(self.key)
        elif key: e['QTFB_KEY'] = key
        e.update({k: v for k, v in (env or {}).items() if v is not None})
        self.app = subprocess.Popen(['./run.sh', *args], cwd=APP, env=e, start_new_session=True)

    # --- the server side
    def _fail(self, what): self.errors.append(what)

    def _accept(self):
        c, _ = self.srv.accept()
        self.conn, self.connected = c, time.time() - self.t0
        m = c.recv(64)
        if len(m) != 24: self._fail(f'a message of {len(m)} bytes')
        kind, key, fmt, w, h = struct.unpack_from('=B3xiBxHH', m)
        if (kind, key, fmt, w, h) != (2, self.key, 2, W, H): self._fail(f'first message {(kind, key, fmt, w, h)}')
        if self.answer == 'refuse': c.close(); return
        number = CHANCE.getrandbits(31); self.path = f'/dev/shm/qtfb_{number}'
        size = W * H * 4 if self.answer == 'ok' else 4096
        with open(self.path, 'wb') as f: f.write(b'\xff' * size)
        os.chmod(self.path, 0o666)
        f = open(self.path, 'r+b'); mem = mmap.mmap(f.fileno(), 0)
        if self.answer == 'ok': self.shm = np.frombuffer(mem, np.uint8).reshape(H, W, 4)
        # a size_t in the messages from AppLoad makes them longer on the 64-bit tablets
        c.send(struct.pack(*(('=B7xi4xQ8x', 0, number, size) if MODEL.arm == 64 else ('=B3xiI12x', 0, number, size))))
        c.send(struct.pack('=B7xii16x' if MODEL.arm == 64 else '=B3xii12x', 8, 0, self.rotation))
        while True:
            try: m = c.recv(64)
            except OSError: m = b''
            if not m: self.hung_up = time.time(); return
            if len(m) != 24: self._fail(f'a message of {len(m)} bytes')
            if m[0] == 1:
                t, x, y, w, h = struct.unpack_from('=5i', m, 4)
                if t != 1 or min(x, y) < 0 or min(w, h) < 1 or x + w > W or y + h > H:
                    self._fail(f'an update of {(t, x, y, w, h)}'); continue
                with self.lock:
                    self.panel[y:y+h, x:x+w] = self.shm[y:y+h, x:x+w]
                    self.updates.append((time.time(), x, y, w, h))
            elif m[0] == 5:
                self.messages.append((5, struct.unpack_from('=i', m, 4)[0])); time.sleep(1)
            elif m[0] == 6:
                with self.lock: self.messages.append((6, time.time(), bool((self.panel == 255).all())))
                time.sleep(1)
            else: self._fail(f'a message of type {m[0]}')

    # --- a person at the screen
    def ev(self, kind, x, y, i=5, d=0):
        try: self.conn.send(struct.pack('=B7x5i4x' if MODEL.arm == 64 else '=B3x5i', 4, kind, i, int(x), int(y), d), socket.MSG_DONTWAIT)
        except BlockingIOError: pass    # AppLoad drops it too

    def tap(self, x, y, i=5, source=TOUCH):
        self.ev(source, x, y, i); time.sleep(.08); self.ev(source + 1, x, y, i)

    def drag(self, x0, y0, x1, y1, hold=0.05, source=TOUCH, i=5, lift=True, steps=10, pause=.03):
        self.ev(source, x0, y0, i); time.sleep(hold)
        for j in range(1, steps + 1):
            self.ev(source + 2, x0 + (x1 - x0) * j / steps, y0 + (y1 - y0) * j / steps, i); time.sleep(pause)
        if lift: self.ev(source + 1, x1, y1, i)

    def key_press(self, key): self.ev(BUTTON, key, 0, 0); self.ev(BUTTON + 1, key, 0, 0)

    # --- looking
    def settle(self, need=1, quiet=2.0, timeout=30, since=None):
        """Waits for `need` updates and then for quiet; returns how many came."""
        start = time.time(); n0 = self.mark if since is None else since
        while time.time() - start < timeout:
            n = len(self.updates) - n0
            last = self.updates[-1][0] if self.updates else start
            if n >= need and time.time() - max(last, start) > quiet: break
            if self.app.poll() is not None: raise AssertionError(f'the app ended ({self.app.returncode}): {self.log()[-400:]}')
            time.sleep(.05)
        else:
            if len(self.updates) - n0 < need: raise AssertionError(f'no update in {timeout} s')
        n = len(self.updates) - n0; self.mark = len(self.updates); self.check(); return n

    mark = 0

    def check(self):
        assert not self.errors, self.errors
        for _ in range(20):   # a frame may be between its copy and its message right now
            with self.lock: stale = (self.panel != self.shm).any(axis=2)
            if not stale.any(): return
            time.sleep(.1)
        assert not stale.any(), f'{stale.sum()} pixels changed without an update'

    def shot(self, name=None):
        with self.lock: a = self.panel[:, :, :3].copy()
        if name: save(a, name)
        return a

    def do(self, what, *a, **k):
        """Does it, waits for the screen, returns the picture."""
        self.mark = len(self.updates); what(*a, **k); self.settle(); return self.shot()

    def log(self):
        p = os.path.join(self.data, 'readest-lite.log')
        return open(p, errors='replace').read() if os.path.exists(p) else ''

    def rss(self):
        for l in open(f'/proc/{self.app.pid}/status'):
            if l.startswith('VmRSS'): return int(l.split()[1]) / 1024

    # --- closing
    WIPE = 2.3   # the window is wiped before it goes, and AppLoad gets time to take it down (qtfb.rs: WHITE, REFRESH, GONE)
    def term(self, timeout=5, hang_up=False):
        """AppLoad's own close button: SIGTERM to the process it started; it may close the window's socket too."""
        t = time.time(); os.kill(self.app.pid, signal.SIGTERM)
        if hang_up: self.conn.shutdown(socket.SHUT_RDWR)
        self.app.wait(timeout); return time.time() - t

    def close(self):
        if self.app.poll() is None:
            os.killpg(self.app.pid, signal.SIGKILL); self.app.wait()
        for s in (self.conn, getattr(self, 'srv', None)):
            if s: s.close()
        if getattr(self, 'path', None) and os.path.exists(self.path): os.unlink(self.path)

    def __enter__(self): return self
    def __exit__(self, *a): self.close()


# --- a data folder, as run.sh lays it out
APPID = 'com.bilingify.readest-lite'
def settings_path(d): return f'{d}/.config/{APPID}/settings.json'
def books_dir(d): return f'{d}/.local/share/{APPID}/Readest/Books'
def library(d): return json.load(open(books_dir(d) + '/library.json'))
def config(d, title='Moby-Dick'):
    h = next(b['hash'] for b in library(d) if b['title'] == title)
    return f'{books_dir(d)}/{h}/config.json'
def edit(path, change):
    j = json.load(open(path)); change(j); json.dump(j, open(path, 'w')); return j

def save(img, name): Image.fromarray(img).save(os.path.join(OUT, name + '.png'))

def at(x, y): return round(x * W / 1620), round(y * H / 2160)
"""The same place on this model's screen, for a point given on the Paper Pro's."""

def lines(img):
    """Middles of the lines of text in the body, top to bottom."""
    p = lambda v: int(v * MODEL.scale); ink = (img[:, p(30):W - p(30)] < 110).all(axis=2).sum(axis=1) > p(8); rows, start = [], None
    for y in range(int(H * .15), int(H * .85)):
        if ink[y] and start is None: start = y
        if not ink[y] and start is not None: rows.append((start + y) // 2); start = None
    return rows

def line(img, y, x0=300, x1=900):
    """A drag along the line of text nearest y (a point on the Paper Pro's screen) that is long enough."""
    a, b = at(x0, 0)[0], at(x1, 0)[0]; k = int(8 * MODEL.scale); dark = lambda v, x: (img[v - k:v + k, max(0, x - 2 * k):x + 2 * k] < 110).any()
    y = min((v for v in lines(img) if dark(v, a) and dark(v, b)), key=lambda v: abs(v - at(0, y)[1]))
    # A long press on a full stop or a comma selects no word: start on the first letter from there on.
    letter = lambda x: (img[y - 2 * k:y + 2 * k, x - 1:x + 2] < 110).all(axis=2).any(axis=1).sum() > k
    return next((x for x in range(int(a), int(b)) if letter(x)), a), y, b, y

def area(n):
    """That many of the Paper Pro's pixels, on this model."""
    return n * W * H / (1620 * 2160)

def cover(img):
    """A point on a book cover of the library's first column, near the middle: left of its cloud button."""
    x = int(W * .1); col = img[:, x].astype(int); k = int(40 * MODEL.scale)
    on = np.convolve(col.max(axis=1) - col.min(axis=1) > 30, np.ones(k), 'same') > k - 5
    return (x, int(min(np.where(on)[0], key=lambda y: abs(y - H * .45)))) if on.any() else None

def changed(a, b): return float((a != b).any(axis=2).mean())

def find(img, rgb):
    """Boxes' centre of an exact colour, the rightmost cluster (the swatch row, not the text styles)."""
    ys, xs = np.where((img == np.array(rgb, np.uint8)).all(axis=2))
    if len(xs) == 0: return None
    k = xs > xs.max() - 40; ys, xs = ys[k], xs[k]; k = ys > ys.max() - 40
    return int(xs[k].mean()), int(ys[k].mean())

def tinted(img):
    """Pixels that aren't gray, as (count, mean colour)."""
    a = img.astype(int); m = a.max(axis=2) - a.min(axis=2) > 30
    return int(m.sum()), a[m].mean(axis=0) if m.any() else None
