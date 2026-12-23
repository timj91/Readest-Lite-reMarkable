"""A library the size of the owner's, and files that aren't what they say."""
import os, shutil, time, unittest, zipfile
import standin as S, fixtures as F

class Big(unittest.TestCase):
    def test_461_books_open_scroll_and_read(self):
        d = F.fresh('461', 'big')
        with S.AppLoad(d) as a:
            a.settle(need=5, quiet=5, timeout=60); top = a.shot('library-461'); ready = a.updates[4][0] - a.t0
            for _ in range(3):
                a.mark = n = len(a.updates)
                for _ in range(3):   # a flick whose moves all reach a busy app at once is ignored (docs/known-gaps.md): flick again
                    a.drag(*S.at(800, 1800), *S.at(800, 500), pause=.01); t = time.time()
                    while len(a.updates) == n and time.time() - t < 8: time.sleep(.1)
                    if len(a.updates) > n: break
                a.settle(quiet=3, timeout=40)
            self.assertGreater(S.changed(top, a.shot('library-461-scrolled')), .05); mem = a.rss()
            t = time.time()
            while S.cover(a.shot()) is None and time.time() - t < 40: time.sleep(1)   # titles stand in for the covers until those are read
            a.shot('library-461-covers'); a.mark = len(a.updates); a.tap(*S.cover(a.shot())); a.settle(need=2, quiet=4, timeout=40); self.assertGreater(S.changed(top, a.shot('library-461-book')), .05)
            self.note = f'books on screen after {ready:.0f} s, {mem:.0f} MB in the library, {a.rss():.0f} MB with a book open (emulated)'
            self.assertLess(a.rss(), 800)
        self.assertEqual(len([b for b in S.library(d) if not b.get('deletedAt')]), 461)

class Files(unittest.TestCase):
    def opens(self, name, make):
        d = F.moby('files'); S.edit(S.settings_path(d), lambda j: j.update(autoImportBooksOnOpen=True)); p = f'{S.OUT}/homes/{name}'; make(p)
        with S.AppLoad(d, [p]) as a: a.settle(need=2, quiet=5); time.sleep(2); a.check(); self.assertIsNone(a.app.poll()); a.term()
        return sorted(b['title'] for b in S.library(d) if not b.get('deletedAt'))

    def test_a_name_with_accents_spaces_and_cjk(self):
        self.assertEqual(self.opens('Señor Ñandú & 白鲸 (1).epub', lambda p: F.epub(p, 7, 'Señor Ñandú 白鲸')), ['Moby-Dick', 'Señor Ñandú 白鲸'])

    def test_broken_books_are_turned_away(self):
        def cut(p): open(p, 'wb').write(open(F.MOBY, 'rb').read()[:200000])
        def junk(p): open(p, 'wb').write(os.urandom(50000))
        def empty(p): open(p, 'wb').close()
        def hollow(p):
            with zipfile.ZipFile(p, 'w') as z: z.writestr('mimetype', 'application/epub+zip')
        for n, f in (('cut.epub', cut), ('junk.epub', junk), ('empty.epub', empty), ('hollow.epub', hollow)):
            self.assertEqual(self.opens(n, f), ['Moby-Dick'], n)

    def test_a_long_book(self):
        d = F.moby('files'); S.edit(S.settings_path(d), lambda j: j.update(autoImportBooksOnOpen=True)); p = f'{S.OUT}/homes/long.epub'; F.epub(p, 3, 'Long One', paragraphs=12000)
        with S.AppLoad(d, [p]) as a:
            a.settle(need=5, quiet=8, timeout=100); shown = a.updates[-1][0] - a.t0; a.shot('long-book'); left = a.term(60)
        self.note = f'on screen after {shown:.0f} s, closed in {left:.0f} s (emulated)'
        self.assertIn('Long One', [b['title'] for b in S.library(d) if not b.get('deletedAt')])
