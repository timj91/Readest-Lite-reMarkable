"""A library the size of the owner's, and files that aren't what they say."""
import glob, json, os, re, shutil, time, unittest, zipfile
import numpy as np
import standin as S, fixtures as F
from test_9_wifi import to_library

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

# After a flick, each turn of the app takes 600 ms, as when it draws a large library.
SLOW = """(() => { if (window !== window.top || globalThis.told) return; globalThis.told = 1; let at = -1, until = 0;
  setInterval(() => { const e = document.querySelector('[data-virtuoso-scroller]'); if (!e) return; const y = e.scrollTop;
    if (y !== at) { if (at >= 0) { console.log('SHELF ' + Math.round(y)); until = performance.now() + 4000; } at = y; }
    if (performance.now() < until) for (const t = performance.now(); performance.now() - t < 600; ); }, 20); })();"""

class Flick(unittest.TestCase):
    def test_a_flick_in_a_slow_library_goes_one_way(self):
        """It went back to the top, or to the end, when the app took over a third of a second for one picture. With E-ink Mode off, a flick still scrolls: without a glide."""
        with open('/tmp/slow.js', 'w') as f: f.write(SLOW)
        d = F.fresh('461', 'flick'); S.edit(S.settings_path(d), lambda j: j['globalViewSettings'].update(isEink=False))
        with S.AppLoad(d, env={'BLITZ_TAURI_INIT': '/tmp/slow.js'}) as a:
            a.settle(need=5, quiet=5, timeout=60); a.drag(S.W * .5, S.H * .8, S.W * .5, S.H * .4, steps=12, pause=.02); t = time.time(); n = 0
            while time.time() - t < 6: time.sleep(.5); m = len(a.updates); t = time.time() if m > n else t; n = m
            at = [int(y) for y in re.findall(r'SHELF (\d+)', a.log())]; a.shot('library-flicked')
        self.assertGreater(len(at), 0); self.assertEqual(at, sorted(at), 'it turned round'); self.assertGreater(at[-1], 500); self.assertLess(at[-1], 6000, 'it flew off')

# What a page of the library holds and its bar says, each time that changes; `NEXTS` presses Next that often by itself first.
PAGER = """(() => { if (window !== window.top) return; let was, shown = '[]', nexts = NEXTS; const box = (e) => { const r = e.getBoundingClientRect(); return [r.left / innerWidth, r.top / innerHeight, r.right / innerWidth, r.bottom / innerHeight, r.width / r.height]; };
  document.addEventListener('click', (e) => { const p = e.target.closest?.('[data-page]'); if (p) console.log('HIT ' + p.dataset.page); }, true);
  setInterval(() => { const modes = JSON.stringify([...document.querySelectorAll('.view-menu [role=menuitem]')].map((e) => [...(e.getAttribute('aria-label') || '').split(' - '), box(e)]).filter(([name]) => /^(List|Grid|Masonry|Compact)$/.test(name)).map(([name, on, [l, t, r, b]]) => [name, on, (l + r) / 2, (t + b) / 2]));
    if (modes !== shown) console.log('MODES ' + (shown = modes));
    const view = document.querySelector('[data-paged]'), bar = document.querySelector('nav[aria-label=Pagination]'), page = view?.querySelector(`[data-page="${view.dataset.paged}"]`); if (!bar || !page) return;
    if (nexts-- > 0) { bar.querySelector('[aria-label="Next page"]').click(); return; }
    const items = [...page.querySelectorAll('[data-book-hash], [data-group-name]')], say = JSON.stringify({ page: +view.dataset.paged, says: bar.querySelector('[role=status]').textContent, view: box(view), bar: box(bar),
      buttons: [...bar.querySelectorAll('button')].map((e) => [...box(e).slice(0, 4), e.disabled]), cards: items.map(box), covers: [...page.querySelectorAll('.bookitem-main, .groupitem-main')].map(box), names: items.map((e) => e.dataset.bookHash || e.dataset.groupName) });
    if (say !== was) console.log('PAGE ' + (was = say)); }, 250); })();"""

class Paging(unittest.TestCase):
    """In E-ink Mode the library comes in pages of whole rows, with a bar that says where you are: 0.1.8."""
    def library(self, name, nexts=0, kind='461', change=None):
        with open('/tmp/pager.js', 'w') as f: f.write(PAGER.replace('NEXTS', str(nexts)))
        d = F.grouped(name) if kind == 'grouped' else F.fresh(kind, name)
        if change: S.edit(S.settings_path(d), change)
        return S.AppLoad(d, env={'BLITZ_TAURI_INIT': '/tmp/pager.js'})

    def now(self, a, page=None):
        """The page as it says it is, once it says so."""
        t = time.time(); at = None
        while time.time() - t < 100:
            said = re.findall(r'log: PAGE (.*)', a.log())
            if said and (page is None or json.loads(said[-1])['page'] == page):
                if at == len(said): break
                at = len(said); time.sleep(1); continue
            time.sleep(.1)
        self.assertIsNotNone(at, f'not on page {page}'); time.sleep(1); at = json.loads(said[-1]); self.whole(at); return at

    def whole(self, p):
        (_, top, _, end, _), eps = p['view'], .002; self.assertLessEqual(p['bar'][3], 1 + eps); self.assertGreaterEqual(p['bar'][1], end - eps); self.assertLess(p['bar'][3] - p['bar'][1], .075)
        for c in p['cards'] + p['covers']: self.assertGreaterEqual(c[1], top - eps, 'cut off at the top'); self.assertLessEqual(c[3], end + eps, 'under the bar')
        for c, n in zip(p['covers'], p['names']): len(n) == 32 and self.assertAlmostEqual(c[4], 28 / 41, delta=.02)

    def press(self, a, b): a.tap(S.W * (b[0] + b[2]) / 2, S.H * (b[1] + b[3]) / 2)
    def swipe(self, a, y0, y1): x = S.W // 2; a.drag(x, S.H * y0, x, S.H * y1, hold=.1)

    def test_pages_of_whole_rows_by_swipe_and_by_button(self):
        with self.library('paging') as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); n = len(one['covers']); total = -(-461 // n); a.shot('library-page-1')
            self.assertEqual(one['says'], f'Page 1 of {total}1 to {n} of 461 books'); self.assertEqual([b[4] for b in one['buttons']], [True, False])
            self.press(a, one['buttons'][1]); two = self.now(a, 1); a.shot('library-page-2'); self.assertEqual(two['says'], f'Page 2 of {total}{n + 1} to {2 * n} of 461 books'); self.assertEqual([b[4] for b in two['buttons']], [False, False])
            x = S.W // 2; still = a.shot(); a.drag(x, S.H * .75, x, S.H * .45, hold=.1, lift=False); time.sleep(1.5); self.assertLess(S.changed(a.shot(), still), .0005, 'the page followed the finger')   # a finger on a book shows its (i)
            time.sleep(1); a.mark = m = len(a.updates); a.ev(S.TOUCH + 1, x, S.H * .45); three = self.now(a, 2); a.shot('library-page-3'); self.note = f'{n} books on a page, {total} pages, {len(a.updates) - m} refreshes for a page'
            self.assertEqual(len(set(one['names'] + two['names'] + three['names'])), 3 * n)
            self.swipe(a, .45, .75); self.assertEqual(self.now(a, 1)['names'], two['names']); self.press(a, two['buttons'][0]); self.assertEqual(self.now(a, 0)['names'], one['names'])
            a.check()

    def test_the_pen_turns_pages_and_opens_a_book(self):
        """Its strokes select only in a book."""
        with self.library('paging-pen') as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); x = S.W // 2; a.drag(x, S.H * .75, x, S.H * .45, hold=.02, source=S.PEN); two = self.now(a, 1); self.assertNotEqual(one['names'], two['names'])
            a.drag(x, S.H * .45, x, S.H * .75, hold=.02, source=S.PEN); self.assertEqual(self.now(a, 0)['names'], one['names'])
            c = one['covers'][0]; shelf = a.shot(); a.mark = len(a.updates); a.tap(S.W * (c[0] + c[2]) / 2, S.H * (c[1] + c[3]) / 2, source=S.PEN); a.settle(need=2, quiet=4, timeout=40); self.assertGreater(S.changed(a.shot('library-pen'), shelf), .1, 'no book opened'); a.check()

    def test_the_last_page_and_back_to_it_from_a_book(self):
        with self.library('paging-last', nexts=200) as a:
            a.settle(need=5, quiet=6, timeout=60); t = time.time(); last = self.now(a); a.shot('library-page-last')
            n = len(last['covers']); self.assertRegex(last['says'], r'^Page (\d+) of \1.*of 461 books$'); self.assertEqual([b[4] for b in last['buttons']], [False, True])
            c = last['covers'][0]; a.mark = len(a.updates); self.press(a, c); a.settle(need=2, quiet=4, timeout=40); self.assertEqual(re.findall(r'log: HIT (.*)', a.log())[-1], str(last['page']), 'a page out of sight took the tap')
            to_library(a); time.sleep(8); again = self.now(a, last['page']); self.assertEqual(len(again['covers']), n); a.shot('library-page-back'); a.check()

    def test_a_group_has_pages_of_its_own(self):
        with self.library('paging-groups', kind='grouped') as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a); a.shot('library-groups'); shown = one['names']; self.assertRegex(one['says'], r'of 251 groups and books$')
            group = lambda name: one['cards'][shown.index(name)]
            self.press(a, group('Biblical Studies')); t = time.time()
            while '174' not in (p := self.now(a, 0))['says'] and time.time() - t < 20: pass
            n = len(p['covers']); self.assertEqual(p['says'], f'Page 1 of {-(-174 // n)}1 to {n} of 174 books'); a.shot('library-group-first')
            for i in range(-(-174 // n) - 1): self.press(a, p['buttons'][1]); p = self.now(a, i + 1); a.shot('library-group-middle') if i == 3 else None
            a.shot('library-group-last'); self.assertEqual((p['buttons'][1][4], len(p['names'])), (True, (174 - 1) % n + 1)); a.check()

    def test_covers_stand_close_together(self):
        """0.1.8-test6 left half a cover's width between the books of the Move."""
        with self.library('paging-close', kind='grouped') as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); self.close(one, S.place(6, 4, 3), S.place(4, 3, 3)); a.shot('library-close')

    def close(self, p, columns, rows):
        lefts = sorted({round(c[0], 3) for c in p['covers']}); tops = sorted({round(c[1], 2) for c in p['covers']}); w = S.W / S.MODEL.scale
        self.assertEqual((len(lefts), len(tops)), (columns, rows)); first, second = sorted(c for c in p['covers'] if round(c[1], 2) == tops[-1])[:2]
        self.assertLess((second[0] - first[2]) * w, 20, 'space between two books'); self.assertLess(first[0] * w, 21, 'space at the side'); self.assertLess((1 - max(c[2] for c in p['covers'])) * w, 21)
        self.note = f'{columns} by {rows}, {(second[0] - first[2]) * w:.1f} px between, {first[0] * w:.1f} px at the side'

    def test_compact(self):
        """Covers alone, with a bar attached to each that says how far it has been read."""
        def on(j): j.update(libraryViewMode='compact')
        with self.library('paging-compact', change=on) as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); self.close(one, S.place(7, 4, 4), S.place(6, 4, 4)); img = a.shot('library-compact')
            book = one['covers'][0]; x0, y0, x1, y1 = [int(round(v * (S.W, S.H)[i % 2])) for i, v in enumerate(book[:4])]
            k = S.MODEL.scale; dark = img.max(axis=2) < 90; bar = slice(int(y1 + 2 * k), int(y1 + 3.5 * k)); cover = slice(int(y0 + 20 * k), int(y0 + 30 * k)); near = lambda rows, x: [n for n in range(x - 4, x + 5) if dark[rows, n].all()]
            for x in (x0, x1): self.assertTrue(near(bar, x), 'no outline at the bar'); self.assertEqual(near(bar, x), near(cover, x), 'the sides of the cover and of its bar are not one line')
            self.press(a, book); a.settle(need=2, quiet=4, timeout=40); self.assertRegex(a.log(), r'log: HIT 0'); a.check()

    def test_the_name_of_a_group_stands_under_its_box(self):
        """0.1.8-test8 had it inside, in a strip of its own. Pages of only groups, of both, and of only books hold as many rows."""
        NAMES = """(() => { if (window !== window.top) return; let was; setInterval(() => { const at = document.querySelector('[data-paged]'), page = at?.querySelector(`[data-page="${at.dataset.paged}"]`); if (!page) return; const r = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
          const say = JSON.stringify([+at.dataset.paged, r(at), [...page.querySelectorAll('.group-item')].map((e) => [r(e.querySelector('.groupitem-main')), r(e.querySelector('h4'))]), [...page.querySelectorAll('.compact-cover')].map(r)]); if (say !== was) console.log('NAMES ' + (was = say)); }, 250); })();"""
        columns, rows = S.place((7, 6), (4, 4), (6, 4))
        for name, groups in (('mixed', 4), ('groups', columns * rows + 2)):
            d = F.grouped('names-' + name); S.edit(S.settings_path(d), lambda j: j.update(libraryViewMode='compact'))
            def split(books):
                if groups > 4:
                    for i, b in enumerate(books): b['groupName'] = f'Group {i % groups:02}'; b['groupId'] = f'group-{i % groups:02}'
            S.edit(glob.glob(d + '/**/Books/library.json', recursive=True, include_hidden=True)[0], split)
            with open('/tmp/names.js', 'w') as f: f.write(NAMES)
            with S.AppLoad(d, env={'BLITZ_TAURI_INIT': '/tmp/names.js'}) as a:
                a.settle(need=5, quiet=6, timeout=60); a.shot('compact-' + name); _, view, boxes, books = json.loads(re.findall(r'log: NAMES (.*)', a.log())[-1])
                self.assertEqual(len(boxes) + len(books), columns * rows); self.assertEqual(len(boxes), min(groups, columns * rows))
                for box, label in boxes: self.assertGreaterEqual(label[1], box[3]); self.assertLessEqual(label[3], view[3] + .5); self.assertAlmostEqual(label[0], box[0], delta=1.5)
                for r in books: self.assertLessEqual(r[3], view[3] + .5)
                first = boxes[0][0]; beside = [r for r in books if r[1] < first[3]] + [b for b, _ in boxes[:columns]]; self.assertEqual(len(beside), columns)
                for r in beside: self.assertAlmostEqual(r[1], first[1], delta=1); self.assertAlmostEqual(r[3], first[3], delta=1)   # in one line, above and below
                a.check()

    def menu(self, a): a.do(a.tap, *S.place((S.W * .852, S.H * .0204), (S.W * .754, S.H * .035), (S.W * .8, S.H * .03))); time.sleep(1)
    def modes(self, a, on=None):
        """The view menu's display modes, the one that is on, and where each is. Waits for `on`: a mode picked while the one before still loads comes after it."""
        t = time.time()
        while True:
            shown = json.loads(re.findall(r'log: MODES (.*)', a.log())[-1]); is_on = [m[0] for m in shown if m[1] == 'ON']
            if on is None or is_on == [on] or time.time() - t > 40: return [m[0] for m in shown], is_on, {m[0]: (S.W * m[2], S.H * m[3]) for m in shown}
            time.sleep(.2)

    def test_compact_is_a_display_mode(self):
        """0.1.8-test7 had a switch of its own for it, beside a ticked Grid."""
        ALL = ['List', 'Grid', 'Masonry', 'Compact']; view = lambda: json.load(open(S.settings_path(a.data)))['libraryViewMode']
        with self.library('paging-modes') as a:
            a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); first = a.shot(); self.menu(a); names, on, at = self.modes(a); a.shot('library-menu'); self.assertEqual((names, on), (ALL, ['Grid']))
            a.do(a.tap, *at['Compact']); time.sleep(5); self.modes(a, 'Compact'); two = self.now(a, 0); a.shot('library-switched'); self.assertEqual(view(), 'compact'); self.assertGreater(len(two['covers']), len(one['covers'])); self.close(two, S.place(7, 4, 4), S.place(6, 4, 4))
            names, on, at = self.modes(a); self.assertEqual((names, on), (ALL, ['Compact']))
            a.do(a.tap, *at['Masonry']); time.sleep(5); names, on, at = self.modes(a, 'Masonry'); a.settle(need=0, quiet=2, timeout=30); a.shot('library-masonry'); self.assertEqual((names, on), (ALL, ['Masonry']))
            a.do(a.tap, *at['Grid']); time.sleep(5); self.assertEqual(self.modes(a, 'Grid')[1], ['Grid']); a.settle(need=0, quiet=2, timeout=30); self.menu(a); self.assertLess(S.changed(a.shot('library-grid-again'), first), .02); self.assertEqual(view(), 'grid'); a.check()
        def off(j): j.update(libraryViewMode='compact'); j['globalViewSettings'].update(isEink=False)
        with self.library('paging-no-eink', change=off) as a: a.settle(need=5, quiet=6, timeout=60); self.menu(a); names, on, _ = self.modes(a); a.shot('library-menu-no-eink'); self.assertEqual((names, on), (ALL[:3], ['Grid']))

    def test_compact_with_columns_of_your_own(self):
        with self.library('paging-compact-3', change=lambda j: j.update(libraryViewMode='compact', libraryAutoColumns=False, libraryColumns=3)) as a:
            a.settle(need=5, quiet=6, timeout=60); p = self.now(a, 0); a.shot('library-compact-3'); self.assertEqual(sum(abs(c[1] - p['covers'][0][1]) < .01 for c in p['covers']), 3); self.press(a, p['buttons'][1]); self.assertIn('Page 2', self.now(a, 1)['says']); a.check()

    def test_a_list_and_other_columns(self):
        for name, change in (('list', dict(libraryViewMode='list')), ('two', dict(libraryAutoColumns=False, libraryColumns=2)), ('one', dict(libraryAutoColumns=False, libraryColumns=1))):
            with self.library('paging-' + name, change=lambda j: (j.update(change), 'libraryColumns' in change or j['bookshelves']['rows']['default']['fields_jsonb']['definition']['v'].update(layout='list'))) as a:
                a.settle(need=5, quiet=6, timeout=60); one = self.now(a, 0); a.shot('library-' + name); self.press(a, one['buttons'][1]); two = self.now(a, 1)
                self.assertEqual(len(set(one['names'] + two['names'])), 2 * len(one['names'])); self.assertEqual(len({round(c[0], 3) for c in one['cards']}), change.get('libraryColumns', 1))
                if name != 'list': self.assertEqual(len({round(c[0], 3) for c in one['covers']}), change['libraryColumns'])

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
