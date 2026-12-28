"""Closing a book: the library as it was left shows at once, and is the real one as soon as that is built."""
import glob, os, shutil, subprocess, time, unittest
import standin as S, fixtures as F

X = S.place((1564, 44), (890, 58), (1348, 44))   # the close button, of the reader and of the library
def cover(n): return S.place(lambda: (150 + 265 * (n % 6), 260 + 445 * (n // 6)), lambda: (110 + 229 * (n % 4), 300 + 497 * (n // 4)), lambda: (150 + 265 * (n % 5), 260 + 445 * (n // 5)))()

class Closing(unittest.TestCase):
    def opened(self, a, n):
        """Opens the nth book of the shelf and turns a page; returns the picture of the shelf."""
        a.settle(need=2, quiet=4, timeout=60); shelf = a.shot('closing-shelf'); self.read(a, n); return shelf
    def read(self, a, n):
        a.mark = len(a.updates); a.tap(*cover(n)); a.settle(need=1, quiet=4, timeout=40); a.do(a.key_press, S.RIGHT); a.do(a.tap, S.W // 2, S.H // 2); self.book = a.shot('closing-book')
    def shows(self, img, shelf): return S.changed(img, shelf) < .03
    def library(self, img): return S.tinted(img)[0] > S.area(200_000)   # its covers; the sample books have no colour

    def closed(self, a):
        """Taps the close button; returns how many updates there were before the first that shows more than the button pressed."""
        n = len(a.updates); t = time.time(); a.tap(*X)
        while time.time() - t < 10:
            big = [i for i, u in enumerate(a.updates[n:], n) if u[4] > S.H * .2]
            if big: a.mark = big[0]; return big[0]
            time.sleep(.01)
        self.fail('nothing showed')

    def test_the_library_shows_at_once(self):
        with S.AppLoad(F.fresh('16', 'closing')) as a:
            shelf = self.opened(a, 0); self.assertFalse(self.shows(self.book, shelf)); t = time.time(); n = self.closed(a)
            first = a.updates[n][0] - t; time.sleep(.05); self.assertTrue(self.shows(a.shot('closing-first'), shelf), 'the first thing to show is not the library')
            a.tap(*X)   # pressed twice: the library's own button is there, and closes the app
            a.settle(need=1, quiet=4); self.assertIsNone(a.app.poll()); self.assertLessEqual(len(a.updates) - n, 3); self.assertTrue(self.library(a.shot('closing-last')))
            self.assertLess(first, 3); self.note = f'the library after {first:.1f} s, final after {a.updates[-1][0] - t:.1f} s, {len(a.updates) - n} refreshes (emulated)'
            self.read(a, 1); a.mark = len(a.updates); a.do(a.tap, *X); self.assertTrue(self.library(a.shot()))   # and again
            time.sleep(1); a.tap(*X); self.assertEqual(a.app.wait(20), 0)   # by now the button is the library's

    def test_the_app_outlives_its_window(self):
        """AppLoad 0.6.0 takes a window down from two threads, one for each end: at once, or under a finger, that can end the tablet's own interface."""
        menus = {'nothing': None, 'settings': S.place((1476, 44), (826, 60), (1260, 44)), 'view': S.place((1380, 44), (778, 60), (1164, 44))}; said = []
        for name, at in menus.items():
            with S.AppLoad(F.fresh('16', f'closing-{name}')) as a:
                a.settle(need=2, quiet=4, timeout=60); shelf = a.shot()
                if at: self.assertGreater(S.changed(a.do(a.tap, *at), shelf), .02, f'{name}: no menu'); a.shot(f'closing-menu-{name}')
                n = len(a.updates); a.tap(*X); time.sleep(1); a.ev(S.TOUCH, S.W / 2, S.H / 2)   # a finger that rests there while the window goes
                time.sleep(1.5); self.assertIsNone(a.hung_up, f'{name}: the window went under a finger'); a.ev(S.TOUCH + 1, S.W / 2, S.H / 2); up = time.time()
                self.assertEqual(a.app.wait(20), 0); end = time.time(); time.sleep(.2); drawn = [u for u in a.updates[n:] if u[0] > a.messages[-1][1]]
                said.append(f'{name}: gone {a.hung_up - up:.1f} s after the finger, the app {end - a.hung_up:.1f} s later'); self.assertGreater(a.hung_up - up, .2, said[-1]); self.assertGreater(end - a.hung_up, .5, said[-1]); self.assertEqual(drawn, [], f'{name}: drawn after the wipe'); self.assertEqual(a.errors, [])
        self.note = '; '.join(said)

    def test_a_finger_that_never_lifts(self):
        with S.AppLoad(F.fresh('16', 'closing-held')) as a:
            a.settle(need=2, quiet=4, timeout=60); a.tap(*X); time.sleep(.5); a.ev(S.TOUCH, S.W / 2, S.H / 2); t = time.time(); self.assertEqual(a.app.wait(12), 0); self.assertLess(time.time() - t, 7)

    def tap_early(self, a, n):
        """Closes the book and taps where the nth book was, while the library as it was left stands in for the real one."""
        k = self.closed(a); time.sleep(.75); early = len(a.updates) - k; a.tap(*cover(n)); a.settle(need=2, quiet=5, timeout=40)
        self.assertEqual(early, 1, 'the library was ready before the tap: this shows nothing')

    def test_a_tap_before_the_library_is_ready(self):
        with S.AppLoad(F.fresh('461', 'closing-tap')) as a:
            self.opened(a, 0); self.tap_early(a, 1); self.assertFalse(self.library(a.shot('closing-tapped')), 'the tap got lost')

    def test_a_tap_where_another_book_is_by_then(self):
        with S.AppLoad(F.fresh('461', 'closing-moved')) as a:
            self.opened(a, 4); self.tap_early(a, 4)   # the book read last goes first
            self.assertTrue(self.library(a.shot('closing-moved')), 'a tap opened a book that was not under it')

    def test_a_scrolled_shelf(self):
        with S.AppLoad(F.fresh('461', 'closing-far')) as a:
            a.settle(need=2, quiet=5, timeout=60); first = a.shot(); a.do(a.drag, S.W // 2, S.H * .8, S.W // 2, S.H * .5, steps=20, pause=.05); t = time.time()
            while time.time() - t < 60 and (S.changed(a.shot(), first) < .1 or S.cover(a.shot()) is None or time.time() - a.updates[-1][0] < 8): time.sleep(.5)   # until it has scrolled, all the way, and the covers there are made
            shelf = a.shot('closing-far'); at = S.cover(shelf)
            a.mark = len(a.updates); a.tap(*at); a.settle(need=1, quiet=4, timeout=40); a.do(a.tap, S.W // 2, S.H // 2)
            n = self.closed(a); early = []
            while not early or time.time() - a.updates[-1][0] < 4:
                if len(a.updates) - n > len(early): early.append(a.shot(f'closing-far-{len(early)}'))
                time.sleep(.02); self.assertLess(len(early), 6)
            self.assertTrue(self.shows(early[0], shelf)); blank = [i for i, e in enumerate(early) if S.cover(e) is None]; self.assertEqual(blank, [], 'the shelf went blank')
            last = a.shot('closing-far-last'); half = S.H // 2; self.assertLess(S.changed(last[half:], shelf[half:]), S.changed(last[half:], first[half:]), 'the shelf is back at its top'); self.note = f'{len(a.updates) - n} refreshes'

    def test_a_save_that_fails_still_asks(self):
        d = F.fresh('16', 'closing-full'); m = '/tmp/full'; os.makedirs(m)
        n = sum(os.path.getsize(p) for p in glob.glob(d + '/**', recursive=True, include_hidden=True) if os.path.isfile(p)) // 1024 + 3000
        subprocess.run(['mount', '-t', 'tmpfs', '-o', f'size={n}k', 'tmpfs', m], check=True); shutil.copytree(d, m + '/d', dirs_exist_ok=True)
        with S.AppLoad(m + '/d') as a:
            shelf = self.opened(a, 0)
            with open(m + '/fill', 'wb') as f:
                try:
                    while True: f.write(b'x' * 4096); f.flush()
                except OSError: pass
            a.mark = len(a.updates); a.tap(*X); a.settle(need=2, quiet=4); self.assertFalse(self.shows(a.shot('closing-asks'), shelf), 'the question is out of sight')

class Opening(unittest.TestCase):
    """0.1.8 on a Paper Pro: opening a book flashed the screen some ten times, for an empty page, a sidebar, its rows, a spinner, the text, and the page number."""
    def opens(self, name, pinned=False, env=None, broken=False, wait=5):
        d = F.fresh('16', name); S.edit(S.settings_path(d), lambda j: j['globalReadSettings'].update(isSideBarPinned=pinned))
        if broken:
            for p in glob.glob(d + '/**/*.epub', recursive=True, include_hidden=True): open(p, 'wb').write(b'not a book')
        with S.AppLoad(d, env=env) as a:
            a.settle(need=2, quiet=4, timeout=60); shelf = a.shot(); n = len(a.updates); t = time.time(); a.tap(*cover(0)); a.settle(need=2, quiet=wait, timeout=60)
            self.assertLess(S.changed(shelf, a.shot(name)), .9); return [(round(u[0] - t, 2), u[3] * u[4] / S.W / S.H, u[1:]) for u in a.updates[n:]], shelf, a.shot(), a.log()
    def two(self, name, **k):
        ups, shelf, img, _ = self.opens(name, **k); self.assertEqual(len(ups), 2, ups); self.assertLess(ups[0][1], .1, 'the frame around the cover'); self.assertGreater(S.changed(shelf, img), .05); self.assertFalse(S.tinted(img)[0] > S.area(200_000)); self.note = f'the page after {ups[1][0]:.1f} s (emulated)'
    def test_a_book_opens_in_two_refreshes(self): self.two('opening')
    def test_so_it_does_with_the_sidebar_open(self): self.two('opening-sidebar', pinned=True)
    def test_a_book_that_never_says_it_is_ready_shows_all_the_same(self):
        with open('/tmp/mute.js', 'w') as f: f.write("if (window === window.top) { const all = window.__BLITZ_SCREEN; window.__BLITZ_SCREEN = (what) => what === 'done' || all(what); }")
        ups, shelf, img, _ = self.opens('opening-mute', env={'BLITZ_TAURI_INIT': '/tmp/mute.js'}, wait=11); self.assertGreater(ups[1][0], 9); self.assertGreater(S.changed(shelf, img), .05)
    def test_a_book_that_cannot_open_says_so(self):
        ups, *_, log = self.opens('opening-broken', broken=True); self.assertLess(ups[1][0], 6); self.assertIn('Error initializing book', log)
