"""Touch, pen and buttons, sent as AppLoad 0.6.0 sends them, its faults included."""
import json, time, unittest
import standin as S, fixtures as F
FWD, BACK = S.at(1400, 1100), S.at(150, 1100)
CONTENTS = S.place((56, 44), (108, 1624), (56, 44))   # the Move's buttons are along the bottom

class Pages(unittest.TestCase):
    def setUp(self):
        self.a = S.AppLoad(F.moby('pages'), [F.MOBY]); self.addCleanup(self.a.close)
        self.a.settle(need=3, quiet=4); self.one = self.a.shot()

    def test_tap_forward_and_back(self):
        a = self.a; two = a.do(a.tap, *FWD); self.assertGreater(S.changed(self.one, two), .03)
        three = a.do(a.tap, *FWD); self.assertGreater(S.changed(two, three), .03)
        self.assertEqual(S.changed(a.do(a.tap, *BACK), two), 0, 'the page back is not the page left')
        self.assertEqual(S.changed(a.do(a.tap, *BACK), self.one), 0)

    def test_swipe_both_ways(self):
        a = self.a; two = a.do(a.drag, *S.at(1300, 1100), *S.at(400, 1110)); self.assertGreater(S.changed(self.one, two), .03)
        self.assertEqual(S.changed(a.do(a.drag, *S.at(400, 1100), *S.at(1300, 1110)), self.one), 0)

    def test_page_buttons(self):
        a = self.a
        for fwd, back in ((S.RIGHT, S.LEFT), (S.PGDN, S.PGUP), (S.SPACE, S.LEFT)):
            self.assertGreater(S.changed(self.one, a.do(a.key_press, fwd)), .03)
            self.assertEqual(S.changed(a.do(a.key_press, back), self.one), 0)

    def test_quick_turns_all_count(self):
        a = self.a; pages = [self.one]
        for _ in range(4): pages.append(a.do(a.tap, *FWD))
        for _ in range(4): a.do(a.tap, *BACK)
        def four():
            for _ in range(4): a.tap(*FWD); time.sleep(.35)
        self.assertEqual(S.changed(a.do(four), pages[4]), 0, 'a quick tap was lost or counted twice')

class Selecting(unittest.TestCase):
    def setUp(self):
        self.a = S.AppLoad(F.moby('selecting', isColorEink=True), [F.MOBY]); self.addCleanup(self.a.close)
        self.a.settle(need=3, quiet=4); self.one = self.a.shot(); self.word = S.line(self.one, 700)

    def black(self, img):
        """How much of the line that was dragged along is black."""
        x0, y, x1, _ = self.word; k = int(12 * S.MODEL.scale); return float((img[y - k:y + k, x0:x1].max(axis=2) < 40).mean())

    def test_finger_hold_and_drag_selects(self):
        a = self.a; img = a.do(a.drag, *self.word, hold=1.2); a.shot('select-finger')
        self.assertGreater(self.black(img), self.black(self.one) + .3); self.assertIsNotNone(S.find(img, (0xac, 0xff, 0x85)))

    def test_pen_hold_and_drag_selects(self):
        a = self.a; img = a.do(a.drag, *self.word, hold=1.2, source=S.PEN); a.shot('select-pen')
        self.assertGreater(self.black(img), self.black(self.one) + .3)

    def test_a_palm_under_the_pen_changes_nothing(self):
        a = self.a
        def both():
            x0, y0, x1, y1 = self.word; px, py = S.at(1300, 1900); a.ev(S.PEN, x0, y0, 0); a.ev(S.TOUCH, px, py, 7); time.sleep(1.2)
            for j in range(1, 11):
                a.ev(S.PEN + 2, x0 + (x1 - x0) * j / 10, y0 + (y1 - y0) * j / 10, 0); a.ev(S.TOUCH + 2, px + j, py, 7); time.sleep(.03)
            a.ev(S.PEN + 1, x1, y1, 0); a.ev(S.TOUCH + 1, px + 10, py, 7)
        palm = a.do(both); a.do(a.tap, *S.at(1400, 2000))   # closes the selection
        self.assertEqual(S.changed(palm, a.do(a.drag, *self.word, hold=1.2, source=S.PEN)), 0)

class Justified(unittest.TestCase):
    def test_a_selection_reaches_the_end_of_every_line(self):
        """Lines selected whole were as dark as they are wide before they are stretched: 0.1.6 left the end of them white."""
        a = S.AppLoad(F.moby('justified', isColorEink=True, fullJustification=True), [F.MOBY]); self.addCleanup(a.close); a.settle(need=3, quiet=4)
        one = a.shot(); x0, y, x1, _ = S.line(one, 700); ys = [n for n in S.lines(one) if n >= y]; rows = ys[:1]
        for n in ys[1:]:
            if n - rows[-1] > 30 * S.MODEL.scale: rows.append(n)
        img = a.do(a.drag, x0, y, x0 + (x1 - x0) * .5, rows[5], hold=1.2, steps=25, pause=.08); a.shot('select-justified')
        ink = lambda p: p.min(axis=2) < 140; dark = lambda p: p.max(axis=2) < 60; k = int(8 * S.MODEL.scale); ends = []
        for n in rows[1:5]:
            end = ink(one[n - k:n + k]).any(axis=0).nonzero()[0].max(); black = (dark(img[n - k:n + k]).mean(axis=0) > .9).nonzero()[0].max(); ends.append(int(end - black))
        self.assertLessEqual(max(ends), 2, 'white at the end of a line'); self.note = f'white at the ends: {ends}'

class Faults(unittest.TestCase):
    """What AppLoad 0.6.0 gets wrong or leaves out."""
    def setUp(self):
        self.a = S.AppLoad(F.moby('faults'), [F.MOBY]); self.addCleanup(self.a.close)
        self.a.settle(need=3, quiet=4); self.one = self.a.shot(); a = self.a
        self.two = a.do(a.tap, *FWD); a.do(a.tap, *BACK)

    def nothing(self, what):
        n = len(self.a.updates); what(); time.sleep(4); self.a.check()
        self.assertEqual(S.changed(self.a.shot(), self.one), 0); return len(self.a.updates) - n

    def test_a_resting_finger_sent_as_pressed_again_turns_one_page(self):
        a = self.a
        def two_fingers():
            a.ev(S.TOUCH, *FWD, 1)
            for _ in range(3): a.ev(S.TOUCH, *FWD, 1); a.ev(S.TOUCH + 2, *S.at(1500, 1900), 2); time.sleep(.02)
            a.ev(S.TOUCH + 1, *FWD, 1); a.ev(S.TOUCH + 1, *S.at(1500, 1900), 2)
        self.assertEqual(S.changed(a.do(two_fingers), self.two), 0)

    def test_a_finger_that_never_lifts_does_not_lock_the_screen(self):
        """AppLoad 0.6.0 may never say it lifted. It counts as held, so it selects a word; taps put that away, then turn the page."""
        a = self.a; a.ev(S.TOUCH, *S.at(800, 1500), 1); time.sleep(3)
        for n in range(1, 4):
            a.tap(*FWD, n + 1); time.sleep(4); a.check()
            if S.changed(self.one, a.shot()) > .03 and S.changed(a.shot(), self.two) < .001: break
        else: self.fail('three taps and the page never turned')
        self.note = f'page turned on tap {n}'

    def pulled(self, **k):
        """Pulls down AppLoad's bar; returns once the screen is white and a full refresh was asked for."""
        a = self.a; page = a.shot(); n, t = len(a.messages), time.time(); a.drag(S.W // 2, 20, S.W // 2 + 5, 300, **k)
        while len(a.messages) == n: time.sleep(.02); self.assertLess(time.time() - t, 5, 'no full refresh')
        self.assertEqual(a.messages[n][0::2], (6, True), 'a full refresh of something else than white'); self.assertGreater(a.messages[n][1] - a.updates[-1][0], .3, 'the refresh comes before the white does'); return page, t

    def test_pulling_down_apploads_bar_leaves_the_page(self):
        """AppLoad's close button is behind this gesture, and takes the window away before the app hears of it: what is on the screen then stays
        on the e-ink as a ghost. So the screen is wiped, and the page comes back by itself. (The reader once took it for a swipe to the chapter before.)"""
        a = self.a
        for how in ({}, {'pause': .008}, {'lift': False}):   # AppLoad may not say that the finger lifted
            page, t = self.pulled(**how); n = len(a.updates)
            while len(a.updates) == n: time.sleep(.02); self.assertLess(time.time() - t, 8, 'the page never came back')
            back = a.updates[n][0] - t; self.assertGreater(back, 3); time.sleep(1); self.assertEqual(S.changed(page, a.shot()), 0, 'another page'); a.check()
        self.note = f'the page is back after {back:.1f} s'

    def test_a_touch_brings_the_page_back(self):
        a = self.a; page, _ = self.pulled(); time.sleep(.2); a.tap(*FWD); a.mark = len(a.updates); a.settle(need=0, quiet=3)
        self.assertEqual(S.changed(page, a.shot()), 0, 'the touch turned the page, or the page is not back'); self.assertGreater(S.changed(page, a.do(a.tap, *FWD)), .01, 'the next touch did nothing')

    def test_the_toolbar_at_the_top_edge_still_takes_taps(self):
        a = self.a; bars = a.do(a.tap, S.W // 2, 60); self.assertGreater(S.changed(self.one, bars), .002)
        self.assertGreater(S.changed(bars, a.do(a.tap, *CONTENTS)), .05, 'the contents button did nothing')

    def test_a_finger_that_leaves_the_window_does_not_tap_the_corner(self):
        a = self.a
        def off(): a.ev(S.TOUCH, S.W - 20, 1000, 1); time.sleep(.05); a.ev(S.TOUCH + 2, 0, 0, 1); a.ev(S.TOUCH + 1, 0, 0, 1)
        img = a.do(off); self.assertEqual(S.changed(img, self.two), 0, 'not the plain tap at the right edge')

    def test_unknown_messages_are_left_alone(self):
        def odd():
            for kind in (0x00, 0x13, 0x1f, 0x50, -1): self.a.ev(kind, 700, 700)
            self.a.key_press(0x41); self.a.conn.send(b'\x09' * 32); self.a.conn.send(b'\x04'); self.a.conn.send(bytes([7]) + b'\0' * 31)
        self.assertEqual(self.nothing(odd), 0)

    def test_a_flood_of_moves_leaves_it_answering(self):
        a = self.a; x, y = S.at(200, 1500); a.ev(S.TOUCH, x, y, 1)
        for i in range(5000): a.ev(S.TOUCH + 2, x + i % 9, y + i % 7, 1); (i % 50) or time.sleep(.002)
        a.ev(S.TOUCH + 1, x, y, 1); time.sleep(6); a.mark = len(a.updates); before = a.shot(); t = time.time()
        a.tap(*FWD); a.settle(); self.assertGreater(S.changed(before, a.shot()), .01)
        self.assertLess(a.updates[-1][0] - t, 4, 'the page lags behind the finger')
        self.note = f'answered {a.updates[-1][0] - t:.1f} s after the flood (emulated)'
