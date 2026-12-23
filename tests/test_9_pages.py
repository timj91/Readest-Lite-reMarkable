"""The page number at the foot of the page."""
import unittest
import numpy as np
import standin as S, fixtures as F

class PageNumbers(unittest.TestCase):
    def turns(self, tag, n=20, **view):
        """How many of n turns left the number as it was."""
        fwd = S.W * .87, S.H * .5; h = int(S.H * .05); feet = []
        with S.AppLoad(F.moby(tag, **view), [F.MOBY]) as a:
            a.settle(need=3, quiet=5, timeout=45); feet.append(a.shot()[-h:])
            for _ in range(n): feet.append(a.do(a.tap, *fwd)[-h:])
        S.save(np.concatenate(feet), tag); return sum(S.changed(x, y) == 0 for x, y in zip(feet, feet[1:]))

    def test_every_turn_changes_it(self): self.assertEqual(self.turns('page-numbers'), 0)
    def test_every_turn_changes_it_in_two_columns(self):
        c = int(S.W / S.MODEL.scale * .52)
        self.assertEqual(self.turns('page-numbers-two', marginLeftPx=20, marginRightPx=20, maxInlineSize=c, gapPercent=7), 0)
