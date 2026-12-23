"""The Settings pages: they scroll, and their scrollbar stays on the screen."""
import time, unittest
import numpy as np
import standin as S, fixtures as F
from test_9_wifi import BAR, MENU
SETTINGS = S.place((.698, .397), (.59, .604), (.652, .458))

def bar(img):
    """Top and bottom of the scrollbar's handle: the one long, narrow stretch of its gray."""
    a = img.astype(int); g = (abs(a - a[..., :1]).max(axis=2) < 3) & (a[..., 0] > 100) & (a[..., 0] < 200)
    best = (0, 0, 0)
    for x in np.where(g.sum(axis=0) > S.H * .1)[0]:
        e = np.where(np.diff(np.r_[0, g[:, x], 0]))[0]; n = e[1::2] - e[::2]; i = int(n.argmax()); best = max(best, (int(n[i]), int(e[2 * i]), int(e[2 * i + 1])))
    return best[1:] if best[0] > S.H * .1 else None

class Settings(unittest.TestCase):
    def test_the_scrollbar_stays_and_follows(self):
        with S.AppLoad(F.moby('settings', isColorEink=True), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
            time.sleep(6); img = a.shot('settings-top'); top = bar(img); self.assertTrue(top, 'no scrollbar')
            x = S.W * .5; img = a.do(a.drag, x, S.H * .7, x, S.H * .4, steps=30, hold=.1); time.sleep(6); img = a.shot('settings-scrolled')
            down = bar(img); self.assertTrue(down, 'the scrollbar went away'); self.assertGreater(down[0], top[0] + S.H * .03); a.check()
