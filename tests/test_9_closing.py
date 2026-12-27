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
