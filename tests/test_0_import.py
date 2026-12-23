"""First start and importing. Leaves the data folder the later tests copy."""
import os, shutil, unittest
import standin as S, fixtures as F

class FirstStart(unittest.TestCase):
    def test_1_first_start_shows_an_empty_library_and_sets_colour(self):
        d = F.fresh(None, 'first')
        with S.AppLoad(d) as a:
            a.settle(); img = a.shot('first-start')
            self.assertLess(a.connected, 5, 'slow to reach AppLoad')
            self.assertGreater((img < 128).any(axis=2).mean(), .001, 'a blank screen')
            a.term()
        import json
        j = json.load(open(S.settings_path(d))); self.assertIs(j['telemetryEnabled'], False, 'usage statistics are on'); v = j['globalViewSettings']
        self.assertTrue(v['isEink']); self.assertIs(v['isColorEink'], S.MODEL.color)
        self.assertIs(v['stablePageNumbers'], False)

    def test_2_a_book_imports_and_opens(self):
        d = F.fresh(None, 'import')
        with S.AppLoad(d) as a: a.settle(); a.term()
        S.edit(S.settings_path(d), lambda j: j.update(autoImportBooksOnOpen=True))
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=4, quiet=4); a.shot('import'); a.term()
        self.assertEqual([b['title'] for b in S.library(d)], ['Moby-Dick'])
        S.edit(S.settings_path(d), lambda j: j['globalReadSettings'].update(isSideBarPinned=False))
        os.makedirs(F.FIX, exist_ok=True); shutil.rmtree(F.FIX + '/home-moby', ignore_errors=True)
        shutil.copytree(d, F.FIX + '/home-moby')

    def test_3_seeded_libraries(self):
        for n in (1, 16, 461): self.assertEqual(len(S.library(F.seeded(n))), n)
