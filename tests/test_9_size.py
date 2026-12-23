"""The page and the touch on it, measured on the picture itself, so the same on every screen."""
import time, unittest
import numpy as np
import standin as S, fixtures as F
from cloud import Cloud
from test_3_reader import SWATCH, hue, notes
from test_7_sync import live

class Size(unittest.TestCase):
    """Points are in page pixels from an edge, so they mean the same place on every screen."""
    def setUp(self): self.w, self.h, self.n = S.W, S.H, S.NAME.replace(' ', '-').lower()
    def px(self, v): return int(v * S.MODEL.scale)
    def open(self, d, *args, **k): a = S.AppLoad(d, args, **k); self.addCleanup(a.close); return a
    def reading(self, tag, env=None, **view):
        self.d = F.moby(f'{self.n}-{tag}', isColorEink=True, **view); a = self.open(self.d, F.MOBY, env=env)
        a.settle(need=3, quiet=5, timeout=45); return a
    def fwd(self): return self.w * .87, self.h * .5
    def back(self): return self.w * .09, self.h * .5

    def test_the_page_fills_the_screen(self):
        a = self.reading('page'); a.do(a.tap, *self.fwd()); img = a.shot(f'{self.n}-page'); ink = (img < 110).all(axis=2)
        xs, ys = np.where(ink.any(axis=0))[0], np.where(ink.any(axis=1))[0]
        self.assertLess(xs[0], self.px(60)); self.assertGreater(xs[-1], self.w - self.px(60)); self.assertGreater(ys[-1], self.h * .85)
        self.assertGreater(xs[0], self.px(4)); self.assertLess(xs[-1], self.w - self.px(4), 'text runs off the side')

    def test_taps_and_swipes_turn_one_page(self):
        a = self.reading('turn'); one = a.shot(); two = a.do(a.tap, *self.fwd()); self.assertGreater(S.changed(one, two), .03)
        self.assertEqual(S.changed(a.do(a.tap, *self.back()), one), 0); y = self.h / 2
        self.assertEqual(S.changed(a.do(a.drag, self.w * .8, y, self.w * .25, y), two), 0); self.assertEqual(S.changed(a.do(a.drag, self.w * .25, y, self.w * .8, y), one), 0)

    def marks(self, source, tag):
        """What is under the finger or pen is what gets selected, near the top and near the bottom."""
        a = self.reading(tag); one = a.shot(); rows = S.lines(one); self.assertGreater(len(rows), 12)
        for y in (rows[2], rows[-3]):
            x0, x1 = self.w * .3, self.w * .6; img = a.do(a.drag, x0, y, x1, y, hold=1.2, source=source); a.shot(f'{self.n}-{tag}')
            new = ((img < 40).all(axis=2) & (one > 200).all(axis=2))[y - self.px(9):y + self.px(9)].mean(axis=0) > .4; xs = np.where(new)[0]; self.assertGreater(len(xs), 0, 'nothing selected on that line')
            self.assertLess(xs[0], x0 + self.px(6)); self.assertGreater(xs[-1], x1 - self.px(6)); self.assertGreater(xs[0], x0 - self.px(110)); self.assertLess(xs[-1], x1 + self.px(110))
            out = a.do(a.tap, self.w * .5, self.h * .5)
            S.save(one, f'{self.n}-{tag}-before'); a.shot(f'{self.n}-{tag}-closed')
            # Repainting a strip can leave the faint top row off an f (cairo clips a run to its unhinted size; Lite does it everywhere).
            # Nothing more than that may stay: no spot taller than one row (two on the reMarkable 1 and 2) or wider than an f, none of it dark, few in all.
            left = np.abs(out.astype(int) - one).max(axis=2); on = left > 0; k = S.place(1, 1, 2)
            self.assertFalse((on[k:] & on[:-k]).any(), "the selection didn't close"); self.assertLess(left.max(), 128)
            self.assertLess(max((len(r) for row in on[on.any(axis=1)] for r in ''.join('x' if v else ' ' for v in row).split()), default=0), self.px(12)); self.assertLess(on.sum(), S.area(300))

    def test_the_finger_selects_what_it_touches(self): self.marks(S.TOUCH, 'finger')
    def test_the_pen_selects_what_it_touches(self): self.marks(S.PEN, 'pen')

    def test_two_columns(self):
        c = int(self.w / S.MODEL.scale * .52)
        a = self.reading('two', marginLeftPx=20, marginRightPx=20, maxInlineSize=c, gapPercent=7); a.do(a.tap, *self.fwd()); img = a.shot(f'{self.n}-two-columns')
        mid = img[int(self.h * .15):int(self.h * .85), self.w // 2 - self.px(4):self.w // 2 + self.px(4)]
        self.assertGreater(float((mid > 200).all(axis=(1, 2)).mean()), .99, 'no gutter'); self.assertGreater(len(S.lines(img)), 12)

    def test_a_highlight_is_kept_and_synced(self):
        with Cloud(self.n) as c:
            a = self.reading('sync', env=c.env()); one = a.shot(); y = S.lines(one)[4]; img = a.do(a.drag, self.w * .3, y, self.w * .6, y, hold=1.2); a.shot(f'{self.n}-selection')
            at = S.find(img, SWATCH['green']); self.assertTrue(at, 'no colour swatches'); img = a.do(a.tap, *at); self.assertGreater(hue(img, 'green'), 3000)
            c.wait(lambda c: c.rows('book_notes')); time.sleep(2); self.assertLess(a.term(), 3); self.assertEqual(len(notes(self.d)), 1)
