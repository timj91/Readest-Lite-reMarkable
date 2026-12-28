"""Wi-Fi: every sync wakes it and puts it back, page turns never do, and flight mode is left alone.
The tablet's `nmcli` and the network are stand-ins (wifi.py); the app and the server are real."""
import json, os, re, signal, subprocess, time, unittest
from PIL import ImageFont
import standin as S, fixtures as F
from cloud import Cloud
from wifi import Wifi
from test_3_reader import highlight, notes
from test_7_sync import FWD, HASH, live, place, server_place
from test_8_by_hand import ByHand

BAR = S.at(810, 1080)
LIBRARY = (151, 43)                              # the reader's button back to the library; on the Move it is the X
MENU = S.place((1475, 43), (791, 48), (1260, 43))

def width(text):
    """How wide the message is on one line, in the app's own type (Inter 500, smaller on a wide screen)."""
    f = ImageFont.truetype(f'{S.HERE}/inter.woff2', round(S.place(14, 16, 14) * S.MODEL.scale)); f.set_variation_by_axes([14, 500]); return f.getlength(text)

def shown(box):
    """The ink of the message in its box, all lines end to end: what is right of the icon."""
    k = int(7 * S.MODEL.scale); ink = (box < 110).all(axis=2); cols = S.np.where(ink.any(axis=0))[0]
    ink = ink[:, cols[S.np.where(S.np.diff(cols) > k)[0][0] + 1]:]; total = 0; line = None
    for row in list(ink) + [ink[0] & False]:
        if row.any(): line = row if line is None else line | row
        elif line is not None: x = S.np.where(line)[0]; total += x[-1] - x[0]; line = None
    return total

class Base(unittest.TestCase):
    def start(self, wifi={}, books=('tablet',), **view):
        n = self.id().split('.')[-1][5:29]; self.c = Cloud(n); self.addCleanup(self.c.__exit__)
        self.w = Wifi(self.c, **wifi); self.addCleanup(self.w.close); self.d = F.moby(n, isColorEink=True, **view)
    def app(self, d=None, book=True, **k):
        d = d or self.d; return S.AppLoad(d, [F.MOBY] if book else [], env={**self.w.env(d), **self.c.env(**k)})
    def turn(self, a, n=1):
        for _ in range(n): a.do(a.tap, *FWD)
    def mac_reads_on(self, page=40):
        """Another device, further on in the same book."""
        d = self.d + '-mac'; j = json.load(open(S.config(self.d))); b = S.library(self.d)[0]; now = int(time.time() * 1000)
        self.c.push(configs=[{'bookHash': b['hash'], 'metaHash': b['metaHash'], 'location': 'epubcfi(/6/14!/4/2/20/1:0)', 'progress': [page, 872], 'updatedAt': now}])
    def quiet(self, a, why):
        """Opened, synced, and Wi-Fi off again."""
        a.settle(need=3, quiet=3); self.w.wait(lambda w: 'on' in w.did(), 20, why); return self.w.wait_off()
    def assertSays(self, a, words, name, timeout=60):
        """The message is in the log, and over the page there is a box in the middle that goes away."""
        t = time.time()
        while words not in a.log() and time.time() - t < timeout: time.sleep(.1)
        self.assertIn(words, a.log()); shots = []; t = time.time()
        while time.time() - t < 13: shots.append(a.shot()); time.sleep(.4)
        end = shots[-1]; mid = slice(S.H * 2 // 5, S.H * 3 // 5)
        box = [x for x in shots if S.changed(x[mid], end[mid]) > .02 and S.changed(x[S.H * 7 // 10:S.H * 9 // 10], end[S.H * 7 // 10:S.H * 9 // 10]) == 0]
        self.assertTrue(box, 'the message is not on the screen'); S.Image.fromarray(box[0]).save(f'{S.OUT}/{name}.png')
        img = box[0]; ys, xs = S.np.where((img[mid] != end[mid]).any(axis=2)); e = int(6 * S.MODEL.scale)
        self.assertGreater(shown(img[mid][ys.min() + e:ys.max() - e, xs.min() + e:xs.max() - e]), .9 * width(re.search(re.escape(words) + r'[^\n]*', a.log())[0]), 'the message is cut off')
    def assertSent(self, timeout=40):
        self.c.wait(lambda c: c.rows('book_configs') and server_place(c) == place(self.d), timeout)

# What the menu of a book says of its sync, and how large the menu is, whenever that changes.
SAYS = """(() => { if (window !== window.top) return; let was = '', size = ''; setInterval(() => { const row = [...document.querySelectorAll('[role=menuitem]')].map((e) => [...e.querySelectorAll('span')].flatMap((x) => [...x.childNodes]).filter((n) => n.nodeType === 3)[0]).find((n) => n && /^(Sync|Never)/.test(n.data));
  if (!row) return; if (row.data !== was) console.log('SAYS ' + (was = row.data)); const b = row.parentElement.closest('.menu-container').getBoundingClientRect(), now = [b.left, b.width, b.height].map((v) => v.toFixed(1)).join(' '); if (now !== size) console.log('SIZE ' + (size = now)); }, 50); })();"""

class ByMenu(Base):
    """The sync line in the menu of an open book. Up to 0.1.9-test4 a tap on it woke Wi-Fi and synced, but the line stayed as it was."""
    def synced(self, wifi, tap=None, within=12):
        self.start(wifi); env = self.c.env(); path = env['BLITZ_TAURI_INIT']
        with open(path, 'a') as f: f.write(SAYS)
        with S.AppLoad(self.d, [F.MOBY], env={**self.w.env(self.d), **env}) as a:
            a.settle(need=3, quiet=3); time.sleep(16); before = self.w.did(); self.assertFalse(wifi.get('on') is False and self.w.on())
            u = '22222222-2222-4222-8222-222222222222'; b = S.library(self.d)[0]; now = int(time.time() * 1000)
            tap and tap(b, now); time.sleep(60)   # the line says how many minutes ago
            n = len(self.c.state()['log']); a.do(a.tap, *BAR); a.do(a.tap, *MENU); time.sleep(1); a.shot(f'wifi-line-{self.id().split("_")[-1]}'); says = lambda: re.findall(r'SAYS (.*)', a.log()); old = says(); self.assertRegex(old[-1], 'minute')
            a.tap(*S.place((1200, 521), (537, 609), (960, 520))); time.sleep(1); a.shot(f'wifi-line-syncing-{self.id().split("_")[-1]}'); time.sleep(within); a.shot(f'wifi-line-synced-{self.id().split("_")[-1]}')
            new = says()[len(old):]; self.assertEqual(len(re.findall(r'SIZE .*', a.log())), 1, f"the menu changed its size: {re.findall(r'SIZE .*', a.log())}"); log = self.c.state()['log'][n:]; self.w.on() and wifi.get('on') is False and self.w.wait_off(); did = self.w.did()[len(before):]; a.term(75)
        return new, log, did
    def test_a_tap_turns_wifi_on_syncs_and_says_so(self):
        def other(b, now): self.c.push(notes=[{'bookHash': b['hash'], 'metaHash': b['metaHash'], 'id': 'fromothr', 'type': 'annotation', 'cfi': 'epubcfi(/6/14!/4/2,/4/1:0,/4/1:40)', 'text': 'x', 'note': '', 'style': 'highlight', 'color': 'green', 'createdAt': now, 'updatedAt': now}])
        new, log, did = self.synced(dict(on=False), other); self.assertEqual(new[0], 'Syncing…'); self.assertRegex(new[-1], 'Synced (a few seconds|just now)'); self.assertEqual(did, ['on', 'off']); self.assertTrue([l for l in log if 'type=configs' in l]); self.assertTrue([l for l in log if 'type=notes' in l])
        self.assertIn('fromothr', [x['id'] for x in notes(self.d)], "another device's highlight did not come")
    def test_a_tap_with_wifi_on_says_so_too(self):
        new, log, did = self.synced(dict(on=True)); self.assertEqual(new[0], 'Syncing…'); self.assertRegex(new[-1], 'Synced (a few seconds|just now)'); self.assertEqual(did, [])
    def test_a_tap_with_no_network_says_it_failed(self):
        def gone(b, now): self.w.join = None
        new, log, did = self.synced(dict(on=False), gone, 45); self.assertEqual(new, ['Syncing…', 'Sync failed']); self.assertEqual((did[0], did[-1]), ('on', 'off')); self.assertEqual(log, [])

# The longest time nothing else got its turn, since the covers first showed, and the books on the page shown.
BUSY = """(() => { if (window !== window.top) return; let last = Date.now(), most = 0, was = ''; setInterval(() => { const n = Date.now(), gap = n - last; last = n; const seen = [...document.querySelectorAll('[data-page]:not([aria-hidden]) [data-book-hash]')].map((e) => e.dataset.bookHash).join(' ');
  if (was && gap > most) console.log('BUSY ' + (most = gap)); if (seen && seen !== was) console.log('SHELF ' + (was = seen)); }, 10); })();"""

class OpenedEarly(Base):
    """The first book after a start, with 462 in the library. Up to 0.1.9-test6 a tap could wait for the library and its first sync: it drew every cover again up to eight times, two pages out of sight included."""
    def begin(self, join):
        self.start(dict(on=False, join=join)); self.d = F.many(self.id().split('_')[-1]); self.b = S.library(self.d)
        with self.app(book=False) as a: a.settle(need=3, quiet=4); self.w.wait(lambda w: w.on(), 20); self.w.wait_off(90); a.term(75)
        self.c.backdate(); now = int(time.time() * 1000); old = self.b[0]
        self.new = {**old, 'hash': 'f' * 32, 'metaHash': 'e' * 32, 'title': 'Added elsewhere', 'createdAt': now - 60000, 'updatedAt': now - 60000, 'uploadedAt': now - 60000}; self.c.push(books=[self.new, {**self.b[7], 'progress': [77, 200], 'updatedAt': now - 90000}]); self.before = len(self.w.did())
        env = self.c.env(); open(env['BLITZ_TAURI_INIT'], 'a').write(BUSY); return S.AppLoad(self.d, env={**self.w.env(self.d), **env})
    def shelf(self, a): return re.findall(r'SHELF (.*)', a.log())[-1].split()
    def whole(self, a, moby_first):
        """Every book is there once, what changed elsewhere came in, and the shelf shows them in order."""
        self.c.wait(lambda c: 'f' * 32 in [b['hash'] for b in S.library(self.d)], 60); self.w.wait_off(60); time.sleep(3); L = S.library(self.d)
        self.assertEqual(sorted(b['hash'] for b in L), sorted([b['hash'] for b in self.b] + ['f' * 32])); self.assertEqual(next(b for b in L if b['hash'] == self.b[7]['hash'])['progress'], [77, 200])
        want = [b['hash'] for b in sorted(L, key=lambda b: -b['updatedAt'])]; got = self.shelf(a); self.assertEqual(got, want[:len(got)]); self.assertGreater(len(got), 10); m = HASH(self.d); self.assertEqual(got[0] == m, moby_first); self.assertIn(m, got[:3])
        return L
    def read(self, join):
        with self.begin(join) as a:
            a.settle(need=3, quiet=.15, timeout=60); t = time.time(); a.tap(*S.at(150, 250)); a.settle(need=2, quiet=1.5, timeout=60); took = a.updates[-1][0] - t; first = a.shot(f'early-{join}')
            self.turn(a, 3); highlight(a, 1300, 'green'); self.assertGreater(S.changed(first, a.shot()), .05); to_library(a); a.settle(need=1, quiet=3, timeout=60)
            self.whole(a, True); self.c.wait(lambda c: live(c) == ['green'], 60); self.assertSent(); self.assertGreater(place(self.d), 22); a.shot(f'early-shelf-{join}'); did = self.w.did()[self.before:]; self.assertEqual(did, ['on', 'off'] * (len(did) // 2)); a.term(75)
        self.assertEqual([n['color'] for n in notes(self.d)], ['green']); self.assertEqual(len(S.library(self.d)), 463); self.note = f'the page was there {took:.1f} s after the tap'
        with self.app(book=False) as a: a.settle(need=3, quiet=4, timeout=60); a.shot(f'early-again-{join}'); a.term(75)
        self.assertEqual(len(S.library(self.d)), 463); self.assertEqual(place(self.d), server_place(self.c))
    def test_opened_read_and_closed_while_the_first_sync_goes_on(self): self.read(3)
    def test_opened_read_and_closed_before_there_is_a_connection(self): self.read(25)
    def test_nothing_holds_up_a_tap_for_long(self):
        with self.begin(5) as a:
            a.settle(need=3, quiet=6, timeout=60); self.whole(a, False); most = int(re.findall(r'BUSY (\d+)', a.log())[-1]); self.note = f'{most} ms at most'; a.shot('early-rest'); a.term(75)
        self.assertLess(most, 1400)
    def test_page_turns_in_a_book_opened_early_leave_wifi_alone(self):
        with self.begin(3) as a:
            a.settle(need=3, quiet=.15, timeout=60); a.tap(*S.at(150, 250)); a.settle(need=2, quiet=1.5, timeout=60); self.w.wait(lambda w: len(w.did()) >= self.before + 1, 30); self.w.wait_off(60); did = self.w.did()
            for _ in range(8): self.turn(a); time.sleep(1.5)
            time.sleep(8); self.assertEqual(self.w.did(), did); a.term(75)
        self.assertSent(5)

class Off(Base):
    """Wi-Fi switched off in the tablet's settings, and known not to be flight mode."""
    def test_opening_a_book_turns_it_on_syncs_and_turns_it_off(self):
        self.start(dict(on=False)); self.mac_reads_on()
        with self.app() as a:
            took = self.quiet(a, 'opening a book did not wake Wi-Fi'); a.term(75)
        self.assertGreater(place(self.d), 22, "the Mac's place did not come"); self.assertEqual(self.w.did()[:2], ['on', 'off'])
        self.note = f'off again {took:.0f} s after it went on'

    def test_page_turns_never_turn_it_on_and_the_place_goes_with_closing(self):
        self.start(dict(on=False))
        with self.app() as a:
            self.quiet(a, 'opening'); before = self.w.did(); there = server_place(self.c) if self.c.rows('book_configs') else None
            t = time.time(); n = 0
            while time.time() - t < 45: self.turn(a); n += 1; time.sleep(1.5); self.assertEqual(self.w.did(), before, f'turn {n} touched Wi-Fi')
            self.assertNotEqual(place(self.d), there); self.assertFalse(self.w.on())
            took = a.term(75, hang_up=True)
        self.assertEqual(server_place(self.c), place(self.d), 'closing did not send the place'); self.assertEqual(self.w.did(), before + ['on', 'off']); self.assertFalse(self.w.on())
        self.note = f'{n} page turns in 45 s; closing sent the place in {took:.0f} s, after its window was gone'

    def test_reading_on_after_a_sync_does_not_keep_it_on(self):
        self.start(dict(on=False))
        with self.app() as a:
            a.settle(need=2, quiet=.5); self.w.wait(lambda w: w.on(), 20); t = time.time()
            while self.w.on() and time.time() - t < 70: self.turn(a); time.sleep(3)
            took = time.time() - t; a.term(75)
        self.assertLess(took, 55, 'page turns kept Wi-Fi on'); self.note = f'off {took:.0f} s after it came on, with a page turned every few seconds'

    def test_going_back_to_the_library_sends_the_place(self):
        self.start(dict(on=False))
        with self.app() as a:
            self.quiet(a, 'opening'); self.turn(a, 4); time.sleep(2); before = self.w.did(); to_library(a)
            self.assertSent(); self.w.wait_off(); self.assertEqual(self.w.did()[:len(before) + 2], before + ['on', 'off']); a.term(75)

    def test_a_highlight_turns_it_on(self):
        self.start(dict(on=False))
        with self.app() as a:
            self.quiet(a, 'opening'); before = self.w.did(); highlight(a, 700, 'green'); self.c.wait(lambda c: live(c) == ['green'])
            self.w.wait_off(); self.assertEqual(self.w.did(), before + ['on', 'off']); a.term(75)

    def test_the_library_is_pulled_and_a_book_downloaded(self):
        self.start(dict(on=False)); b = S.library(self.d)[0]; h = b['hash']; now = int(time.time() * 1000); u = '11111111-1111-4111-8111-111111111111'
        for name, p in ((f'{h}.epub', F.MOBY), ('cover.png', f'{S.books_dir(self.d)}/{h}/cover.png')): self.c._req(f'/_test/file?key={u}/Readest/Books/{h}/{name}', open(p, 'rb').read())
        self.c.push(books=[{**b, 'uploadedAt': now, 'updatedAt': now}]); self.d = F.fresh(None, 'wifi-empty')
        with self.app(book=False) as a:
            a.settle(need=2, quiet=3); self.c.wait(lambda c: os.path.exists(S.books_dir(self.d) + '/library.json') and S.library(self.d)); self.w.wait_off(); before = self.w.did(); time.sleep(1)
            a.tap(*S.at(150, 250)); self.w.wait(lambda w: len(w.did()) > len(before), 20, 'downloading did not wake Wi-Fi')
            self.c.wait(lambda c: [f for f in os.listdir(f'{S.books_dir(self.d)}/{h}') if f.endswith('.epub')]); self.w.wait_off(); a.shot('wifi-downloaded'); a.term(75)
        self.assertEqual([os.path.getsize(f'{S.books_dir(self.d)}/{h}/{f}') for f in os.listdir(f'{S.books_dir(self.d)}/{h}') if f.endswith('.epub')], [os.path.getsize(F.MOBY)])

    def test_signing_in_turns_it_on(self):
        self.start(dict(on=False)); d = F.fresh(None, 'wifi-sign-in')
        with self.app(d, book=False, signed_in=False) as a:
            ByHand.sign_in(self, a, 'readingroom'); self.c.wait(lambda c: 'ok POST /auth/v1/token?grant_type=password' in c.state()['log'])
            self.c.wait(lambda c: [l for l in c.state()['log'] if '/api/sync' in l]); self.w.wait_off(); a.term(75)

    def test_killed_while_it_is_on_leaves_it_off(self):
        self.start(dict(on=False, join=6))
        with self.app() as a:
            a.settle(need=2, quiet=.5); self.w.wait(lambda w: w.on(), 20); a.app.kill(); a.app.wait(); self.note = f'off {self.w.wait_off(10):.0f} s after the app was killed'
        self.assertEqual(self.w.did(), ['on', 'off'])

    def test_starting_again_while_the_last_page_is_still_going_out(self):
        self.start(dict(on=False))
        with self.app() as a:
            self.quiet(a, 'opening'); self.turn(a, 3); time.sleep(2); self.w.join = 12; os.kill(a.app.pid, signal.SIGTERM); time.sleep(3); self.assertIsNone(a.app.poll(), 'it did not stay to sync')
            self.w.join = 1.5
            with self.app() as b:
                b.settle(need=3, quiet=3); self.assertIsNotNone(a.app.poll(), 'two copies are running'); self.assertSent(); self.w.wait_off(); b.term(75)
        self.assertFalse(self.w.on())

    def test_switched_off_again_by_its_owner_meanwhile(self):
        """The app must not fight over the switch."""
        self.start(dict(on=False, join=15))
        with self.app() as a:
            a.settle(need=2, quiet=.5); self.w.wait(lambda w: w.on(), 20); time.sleep(4); self.w.owner(False); time.sleep(20); self.assertEqual(self.w.did(), ['on']); self.assertFalse(self.w.on())
            self.turn(a, 2); a.app.kill()

class Asleep(Base):
    def test_a_sleeping_connection_is_woken_and_left_on(self):
        self.start(dict(up=False)); self.mac_reads_on()
        with self.app() as a: a.settle(need=3, quiet=4); self.c.wait(lambda c: place(self.d) > 22); time.sleep(12); a.term(75)
        self.assertEqual(self.w.did(), ['connect']); self.assertTrue(self.w.on())

    def test_a_network_that_takes_14_seconds(self):
        self.start(dict(on=False, join=14)); self.mac_reads_on()
        with self.app() as a:
            a.settle(need=3, quiet=3); t = time.time(); self.turn(a, 1); self.note = f'pages turn meanwhile ({a.updates[-1][0] - t:.1f} s, emulated)'
            self.c.wait(lambda c: [l for l in c.state()['log'] if 'type=configs' in l]); self.w.wait_off(); a.term(75)

    def test_the_tablet_sleeps_while_the_app_is_open(self):
        """The whole app is frozen, wakes without a connection, and the next highlight gets one."""
        self.start()
        with self.app() as a:
            a.settle(need=3, quiet=5); os.kill(a.app.pid, signal.SIGSTOP); self.w.lose(); time.sleep(15); os.kill(a.app.pid, signal.SIGCONT); time.sleep(1); self.assertEqual(self.w.did(), [])
            self.turn(a, 2); time.sleep(8); self.assertEqual(self.w.did(), [], 'a page turn woke Wi-Fi')
            highlight(a, 700, 'green'); self.c.wait(lambda c: live(c) == ['green']); self.assertSent(); self.assertEqual(self.w.did()[0], 'connect'); a.term(75)

    def test_the_tablet_sleeps_in_the_middle_of_a_sync(self):
        self.start(dict(on=False, join=6))
        with self.app() as a:
            a.settle(need=2, quiet=.5); self.w.wait(lambda w: w.on(), 20); os.kill(a.app.pid, signal.SIGSTOP); time.sleep(3); self.w.lose(); time.sleep(12); self.w.join = 1.5; os.kill(a.app.pid, signal.SIGCONT)
            self.c.wait(lambda c: [l for l in c.state()['log'] if 'type=configs' in l]); self.w.wait_off(); self.turn(a, 2); time.sleep(2); a.term(75); self.assertSent(5)

class Dropping(Base):
    def vanish(self, d):
        """The network is gone for good as a push goes out."""
        if b'POST /api/sync HTTP' not in d: return False
        self.w.join = None; return True
    def test_a_connection_lost_in_the_middle_of_sending(self):
        self.start(dict(on=False))
        with self.app() as a:
            self.quiet(a, 'opening'); self.w.cut = self.vanish
            highlight(a, 700, 'blue'); self.w.wait(lambda w: w.cut is None, 20, 'nothing was cut'); time.sleep(4); self.assertEqual(live(self.c), [])
            self.turn(a, 2); self.w.wait_off(60); self.w.join = 1.5; time.sleep(3); a.term(75)
        if live(self.c) != ['blue']:
            with self.app(book=False) as a: a.settle(need=2, quiet=3); self.c.wait(lambda c: live(c) == ['blue']); a.term(75)
        self.assertEqual([n['color'] for n in notes(self.d)], ['blue']); self.assertSent(5)

    def test_lost_while_downloading_a_book(self):
        """No half a book: it is fetched whole on the next try."""
        self.start(); b = S.library(self.d)[0]; h = b['hash']; now = int(time.time() * 1000); u = '11111111-1111-4111-8111-111111111111'
        for name, p in ((f'{h}.epub', F.MOBY), ('cover.png', f'{S.books_dir(self.d)}/{h}/cover.png')): self.c._req(f'/_test/file?key={u}/Readest/Books/{h}/{name}', open(p, 'rb').read())
        self.c.push(books=[{**b, 'uploadedAt': now, 'updatedAt': now}]); self.d = F.fresh(None, 'wifi-half'); at = f'{S.books_dir(self.d)}/{h}'
        got = lambda: [os.path.getsize(f'{at}/{f}') for f in os.listdir(at) if f.endswith('.epub')] if os.path.isdir(at) else []
        with self.app(book=False) as a:
            a.settle(need=3, quiet=6); start = self.w.carried; self.w.cut = lambda d: self.w.carried - start > 300_000
            a.tap(*S.at(150, 250)); self.w.wait(lambda w: w.cut is None, 30, 'the download was never cut'); time.sleep(3); self.assertNotIn(os.path.getsize(F.MOBY), got()); a.settle(need=0, quiet=3); a.shot('wifi-cut'); time.sleep(8)
            if got() != [os.path.getsize(F.MOBY)]: a.tap(*S.at(150, 250))
            self.c.wait(lambda c: got() == [os.path.getsize(F.MOBY)], 60); self.assertIn('connect', self.w.did()); a.term(75)

class NoConnection(Base):
    def test_no_network_says_so_and_gives_up(self):
        self.start(dict(on=False, join=None))
        with self.app() as a:
            self.assertSays(a, 'No Wi-Fi connection.', 'wifi-no-network'); self.assertFalse(self.w.on()); did = self.w.did()
            t = time.time(); self.turn(a, 3); time.sleep(8); self.assertEqual(self.w.did(), did); self.assertEqual(self.c.rows('book_configs'), [])
            self.w.join = 1.5; a.term(75)
        if not self.c.rows('book_configs'):
            with self.app(book=False) as a: a.settle(need=2, quiet=3); self.assertSent(); a.term(75)
        self.assertSent(5)

    def test_flight_mode_is_never_touched(self):
        self.start(dict(on=False, flight=True))
        with self.app() as a:
            self.assertSays(a, 'Flight mode is on.', 'wifi-flight'); self.turn(a, 2); highlight(a, 700, 'green'); time.sleep(5); a.term(75)
        self.assertEqual(self.w.did(), []); self.assertFalse(self.w.on()); self.assertEqual(self.c.rows('book_notes') + self.c.rows('book_configs'), []); self.assertEqual([n['color'] for n in notes(self.d)], ['green'])
        self.w.owner(True)   # landed
        with self.app(book=False) as a: a.settle(need=2, quiet=3); self.c.wait(lambda c: live(c) == ['green']); self.assertSent(); a.term(75)

    def test_the_end_of_flight_mode_syncs_an_open_library(self):
        """Nobody closes or taps anything: what waited goes out, and the tablet's own Wi-Fi stays on."""
        self.start(dict(on=False, flight=True))
        with self.app() as a:
            a.settle(need=3, quiet=4); highlight(a, 700, 'green'); time.sleep(2); self.turn(a, 2); to_library(a); time.sleep(12)
            self.assertEqual(self.w.did(), []); self.assertEqual(self.c.rows('book_notes') + self.c.rows('book_configs'), [])
            self.w.owner(True); t = time.time(); self.c.wait(lambda c: live(c) == ['green'], 40); self.assertSent(); self.note = f'sent {time.time() - t:.0f} s after it ended'
            time.sleep(15); self.assertNotIn('on', self.w.did()); self.assertNotIn('off', self.w.did()); self.assertTrue(self.w.on()); a.term(75)

    def test_the_end_of_flight_mode_syncs_an_open_book(self):
        """With Wi-Fi itself switched off, so it comes on for the sync and goes off again."""
        self.start(dict(on=False, flight=True))
        with self.app() as a:
            a.settle(need=3, quiet=4); highlight(a, 700, 'green'); time.sleep(5); self.assertEqual(self.w.did(), [])
            self.w.owner(False); self.c.wait(lambda c: live(c) == ['green'], 40); self.w.wait_off(); time.sleep(12); self.assertEqual(self.w.did(), ['on', 'off']); a.term(75)

    def test_off_that_may_be_flight_mode_waits_for_a_yes(self):
        """wifi-check.sh found no sign, or never ran."""
        self.start(dict(on=False, sign=False))
        with self.app() as a:
            a.settle(need=3, quiet=3); self.turn(a, 2); time.sleep(3); self.assertEqual(self.w.did(), [])
            sync_by_hand(a); time.sleep(2); a.settle(need=0, quiet=2); a.shot('wifi-ask'); self.assertEqual(self.w.did(), [])
            yes(a); self.assertSent(); self.w.wait_off(); self.assertEqual(self.w.did(), ['on', 'off']); a.term(75)

    def test_the_tablets_own_flight_mode_is_known_without_the_check(self):
        subprocess.run(['mount', '-t', 'tmpfs', 'tmpfs', '/home'], check=True); open('/tmp/os', 'w').write('IMG_VERSION="3.29.0.148"\n'); subprocess.run(['mount', '--bind', '/tmp/os', '/etc/os-release'], check=True)
        self.start(dict(on=False, sign='tablet')); self.assertFalse(os.path.exists(self.d + '/flight-sign'))
        with self.app() as a: self.quiet(a, 'opening'); a.term(75)
        self.w.wait_off(); before = self.w.did(); self.assertEqual(before[:2], ['on', 'off']); self.w.owner(False, flight=True)
        with self.app() as a:
            a.settle(need=3, quiet=3); highlight(a, 700, 'green'); time.sleep(8); sync_by_hand(a); time.sleep(6); self.assertEqual(self.w.did(), before, 'it touched Wi-Fi in flight mode')
            self.w.owner(False); self.c.wait(lambda c: live(c) == ['green'], 40); self.w.wait_off(); a.term(75)
        open('/tmp/os', 'w').write('IMG_VERSION="3.28.0.172"\n'); self.w.owner(False, flight=True); before = self.w.did()   # another OS, once the line is there
        with self.app() as a: a.settle(need=3, quiet=3); time.sleep(6); self.assertEqual(self.w.did(), before); self.w.owner(False); self.w.wait(lambda w: len(w.did()) > len(before), 40); self.w.wait_off(); a.term(75)

    def test_an_expired_session_offline_stays_signed_in(self):
        self.start(dict(on=False, flight=True)); env = self.c.env(); p = env['BLITZ_TAURI_INIT']; js = open(p).read()
        js = re.sub(r'(\\*"expires_at\\*": )\d+', r'\g<1>1700000000', js); open(p, 'w').write(js); self.assertIn('1700000000', js)
        with S.AppLoad(self.d, [F.MOBY], env={**self.w.env(self.d), **env}) as a:
            a.settle(need=3, quiet=4); one = a.shot(); self.turn(a, 1); time.sleep(12); a.settle(need=0, quiet=1); img = a.shot('wifi-expired'); self.assertGreater(S.changed(one, img), .02); self.turn(a, 1); a.term(75)
        self.assertGreater(place(self.d), 22); self.w.owner(True)
        with S.AppLoad(self.d, env={**self.w.env(self.d), **env}) as a: a.settle(need=2, quiet=3); self.assertSent(); a.term(75)

class On(Base):
    def test_page_turns_send_the_place_when_connected(self):
        self.start()
        with self.app() as a: a.settle(need=3, quiet=4); self.turn(a, 3); time.sleep(6); self.assertEqual(server_place(self.c), place(self.d)); a.term(75)
        self.assertEqual(self.w.did(), []); self.assertTrue(self.w.on())

    def test_a_closed_book_goes_with_another_books_sync(self):
        self.start(dict(on=False, flight=True)); d = self.d; F.epub(d + '/two.epub', 5, 'Two')
        with self.app() as a: a.settle(need=3, quiet=3); self.turn(a, 3); highlight(a, 700, 'red'); time.sleep(3); a.term(75)
        self.assertEqual(self.c.rows('book_configs'), []); self.w.owner(True)
        with S.AppLoad(d, [d + '/two.epub'], env={**self.w.env(d), **self.c.env()}) as a:
            self.c.wait(lambda c: live(c) == ['red']); a.term(75)
        h = HASH(d); r = [r for r in self.c.rows('book_configs') if r['book_hash'] == h]; p = r[0]['progress']; self.assertEqual((json.loads(p) if isinstance(p, str) else p)[0], place(d))

class Check(unittest.TestCase):
    """wifi-check.sh, on a made-up tablet."""
    def run_check(self, states, rf=('0', '0', '0')):
        t = f'{S.OUT}/homes/check-{os.getpid()}'; subprocess.run(['rm', '-rf', t]); os.makedirs(t + '/set'); os.makedirs(t + '/rf/rfkill0'); open(t + '/rf/rfkill0/type', 'w').write('bluetooth\n')
        open(t + '/nmcli', 'w').write(f'#!/bin/sh\ncat {t}/radio\n'); os.chmod(t + '/nmcli', 0o755)
        p = subprocess.Popen(['sh', S.APP + '/wifi-check.sh'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={'PATH': os.environ['PATH'], 'READEST_LITE_DATA': t + '/data', 'WIFI_CHECK_SETTINGS': t + '/set', 'WIFI_CHECK_RFKILL': t + '/rf', 'READEST_LITE_NMCLI': t + '/nmcli', 'WIFI_CHECK_WAIT': '1.2'})
        for i, (conf, radio) in enumerate(states):
            open(t + '/set/xochitl.conf', 'w').write('[General]\nDeveloperPassword=hunter2\nwifinetworks=@ByteArray(secret)\n' + conf); open(t + '/radio', 'w').write(radio + '\n'); open(t + '/rf/rfkill0/soft', 'w').write(rf[i] + '\n'); p.stdin.write('\n'); p.stdin.flush(); time.sleep(1.8)
        out = p.communicate(timeout=20)[0]; self.assertNotIn('hunter2', out); self.assertNotIn('secret', out)
        s = t + '/data/flight-sign'; return out, (open(s).read() if os.path.exists(s) else None), t
    def test_finds_a_setting(self):
        out, sign, t = self.run_check([('wifion=true\nairplaneMode=false\n', 'enabled'), ('wifion=false\nairplaneMode=false\n', 'disabled'), ('wifion=false\nairplaneMode=true\n', 'disabled')]); self.assertEqual(sign, f'conf\t{t}/set/xochitl.conf\tairplaneMode=true\n')
    def test_finds_a_blocked_radio(self):
        self.assertEqual(self.run_check([('wifion=true\n', 'enabled'), ('wifion=false\n', 'disabled'), ('wifion=false\n', 'disabled')], ('0', '0', '1'))[1], 'rfkill\tbluetooth\n')
    def test_says_when_it_cannot_tell(self):
        out, sign, _ = self.run_check([('wifion=true\n', 'enabled'), ('wifion=false\n', 'disabled'), ('wifion=false\n', 'disabled')]); self.assertIsNone(sign); self.assertIn('looks the same', out)
    def test_steps_done_wrong_save_nothing(self):
        out, sign, _ = self.run_check([('wifion=true\n', 'enabled')] * 3); self.assertIsNone(sign); self.assertIn('Not as expected', out)

def to_library(a):
    a.do(a.tap, *BAR)
    if S.PRO or S.SMALL: a.tap(*LIBRARY)
    else: a.tap(890, 48)
def sync_by_hand(a):
    a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.tap(*S.place((1200, 521), (537, 609), (960, 520)))
def yes(a): a.tap(*S.place((602, 1121), (277, 895), (494, 977)))
