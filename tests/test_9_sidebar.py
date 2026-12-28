"""The sidebar of a book stays built while it is out of sight (since 0.1.9-test9): it must show soon and never over the page, follow what changed meanwhile, and be nothing a tap or a page turn meets. The same with 381 highlights in the book."""
import json, re, time, unittest
import standin as S, fixtures as F
from test_3_reader import highlight, notes, FWD
from test_9_closing import cover

# What the panel holds, whether it shows, the page in the footer; larger text with the zoom key once the panel has been hidden LARGER times.
SAY = """(() => { if (window !== window.top) return; let was = '', shown = false, hides = 0, id = 0;
  setInterval(() => { const p = document.querySelector('.sidebar-container'), r = p && p.getBoundingClientRect(), now = !!r && r.left >= 0 && r.width > 1 && p.getAttribute('aria-hidden') !== 'true';
    if (p && !p.__id) p.__id = ++id;
    if (shown && !now && ++hides === LARGER) setTimeout(() => window.dispatchEvent(new KeyboardEvent('keydown', { key: '=', code: 'Equal', ctrlKey: true, bubbles: true })), 1500); shown = now;
    const rows = p ? [...p.querySelectorAll('[role="treeitem"]')].map((e) => e.getAttribute('aria-label')) : [], quotes = p ? [...p.querySelectorAll('.booknote-item, [data-index] li')].length : 0;
    const seen = (e) => !e.closest('.header-bar')?.classList.contains('pointer-events-none');
    const icon = [...document.querySelectorAll('button[aria-label="Toggle Sidebar"]')].filter(seen).map((e) => e.getBoundingClientRect()).find((b) => b.width > 1 && b.left >= 0 && b.top >= 0);
    const s = JSON.stringify({ shown: now, panel: p ? p.__id : 0, rows, quotes, foot: document.querySelector('.progressinfo')?.getAttribute('aria-label') || '', icon: icon ? [icon.x + icon.width / 2, icon.y + icon.height / 2] : 0, wide: innerWidth,
      left: (document.querySelector('foliate-view')?.getBoundingClientRect().left ?? 0) / innerWidth,
      over: !!p && now && (document.querySelector('foliate-view')?.getBoundingClientRect().left ?? 1e6) < r.right - 1 });
    if (s !== was) console.log('SIDE ' + (was = s)); }, 250); })();"""

class Kept(unittest.TestCase):
    def start(self, name, larger=0, pinned=True, tab='toc'):
        with open('/tmp/side.js', 'w') as f: f.write(SAY.replace('LARGER', str(larger or 99)))
        self.d = F.moby(name, isColorEink=True, maxColumnCount=2, maxInlineSize=600); S.edit(S.settings_path(self.d), lambda j: j['globalReadSettings'].update(isSideBarPinned=pinned))
        S.edit(S.config(self.d), lambda j: (j.update(progress=[250, 872], location='epubcfi(/6/92!/4/2,/2,/8/2/1:0)'), j.setdefault('viewSettings', {}).update(sideBarTab=tab)))
        return S.AppLoad(self.d, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/side.js'})
    def now(self, a): time.sleep(.5); return json.loads(re.findall(r'SIDE (\{.*\})', a.log())[-1])
    def toggle(self, a, want):
        """Shows or hides it by its button; returns how long the first update took."""
        if not self.now(a)['icon']: a.do(a.tap, S.W // 2, S.H // 2)
        pos = len(a.log()); x, y = self.now(a)['icon']; k = S.W / self.now(a)['wide']; a.mark = n = len(a.updates); t = time.time(); a.tap(x * k, y * k); a.settle(need=1, quiet=2.5); self.assertEqual(self.now(a)['shown'], want); self.assertNotIn('"over":true', a.log()[pos:], 'the sidebar lay over the page'); return a.updates[n][0] - t, len(a.updates) - n
    def here(self, s):
        """The current position in the list, and the chapter it stands under."""
        rows = s['rows']; at = [i for i, r in enumerate(rows) if r.startswith('Current position')]; self.assertEqual(len(at), 1, rows[:5]); page = int(rows[at[0]].split(', ')[-1])
        return page, int(re.match(r'Chapter (\d+)', rows[at[0] - 1])[1])

    def test_it_follows_the_page_and_the_text_size(self):
        if S.W < 1000: self.note = 'the Move builds it anew each time'; return
        with self.start('kept', larger=3) as a:
            a.settle(need=3, quiet=5, timeout=60); s = self.now(a); self.assertTrue(s['shown']); panel = s['panel']
            self.toggle(a, False); self.assertEqual(self.now(a)['panel'], panel, 'the panel was thrown away'); self.toggle(a, True); page, chapter = self.here(self.now(a)); self.toggle(a, False)
            for _ in range(10): a.do(a.key_press, S.RIGHT)
            took, n = self.toggle(a, True); s = self.now(a); later, new = self.here(s); a.shot('kept-follows'); self.assertEqual(s['panel'], panel, 'the panel was built anew'); self.assertGreater(new, chapter); self.assertGreater(later, page); self.assertLessEqual(n, 4)
            self.toggle(a, False); time.sleep(6); self.toggle(a, True); large, still = self.here(self.now(a)); a.shot('kept-larger'); self.assertIn(still, (new - 1, new)); self.assertGreater(large, later, 'larger text, the same page numbers'); a.check(); a.term()
        self.note = f'shown after {took:.2f} s (emulated), {n} refreshes; chapter {chapter} page {page}, then {new} {later}, with larger text {large}'

    def test_the_pin_decides_whether_the_page_moves_over(self):
        """Not pinned, the sidebar lies over the page, a tap beside it puts it away, and the page stays as it is. Its pin moves the page over, and it opens with the next book."""
        if S.W < 1000: self.note = 'the Move shows it over the whole screen'; return
        with self.start('kept-free', pinned=False) as a:
            a.settle(need=3, quiet=5, timeout=60); s = self.now(a); self.assertFalse(s['shown'], 'it opened with the book'); a.do(a.tap, S.W // 2, S.H // 2); alone = a.shot('kept-free-alone')
            x, y = self.now(a)['icon']; k = S.W / self.now(a)['wide']; a.do(a.tap, x * k, y * k); s = self.now(a); self.assertTrue(s['shown']); self.assertTrue(s['over']); self.assertEqual(s['left'], 0); img = a.shot('kept-free-over'); right = slice(int(S.W * .4), None); self.assertLess(S.changed(img[S.H // 10:-S.H // 10, right], alone[S.H // 10:-S.H // 10, right]), .001, 'the page changed beneath it')
            at = s['foot']; a.do(a.tap, *S.at(1500, 1100)); s = self.now(a); self.assertFalse(s['shown'], 'a tap beside it leaves it there'); self.assertEqual(s['foot'], at)
            if not s['icon']: a.do(a.tap, S.W // 2, S.H // 2)
            a.do(a.tap, x * k, y * k); self.assertTrue(self.now(a)['shown']); a.do(a.tap, *S.at(427, 42)); time.sleep(1); s = self.now(a); a.shot('kept-free-pinned'); self.assertTrue(s['shown']); self.assertFalse(s['over'], 'the pin does not move the page over'); self.assertGreater(s['left'], .2)
            self.assertFalse(a.errors); a.term()
        self.assertTrue(json.load(open(S.settings_path(self.d)))['globalReadSettings']['isSideBarPinned'])

    def test_the_page_moves_over_at_once(self):
        """0.1.9-test11 on a Paper Pro: in a book with 381 annotations the pinned sidebar took 5 seconds to open or close, as the page was laid out anew first. Now the page moves over as it is, at once with the sidebar, and is laid out after that."""
        if S.W < 1000: self.note = 'the Move shows it over the whole screen'; return
        with self.start('kept-moves') as a:
            def first(name):
                """The picture of the first large refresh after a tap on the button, when it came, and the last picture."""
                n = len(a.updates); t = time.time(); a.tap(x * k, y * k); big = lambda: [u for u in a.updates[n:] if u[3] * u[4] > S.W * S.H / 3]
                while not big() and time.time() - t < 20: time.sleep(.01)
                img = a.shot(name); took = big()[0][0] - t; a.mark = n; a.settle(need=2, quiet=2.5); return img, took, a.shot(name + '-after')
            a.settle(need=3, quiet=5, timeout=60); self.toggle(a, False); a.do(a.key_press, S.RIGHT); a.do(a.tap, S.W // 2, S.H // 2); s = self.now(a); x, y = s['icon']; k = S.W / s['wide']; alone = a.shot('kept-moves-alone')
            moved, t1, laid = first('kept-moves-open'); left = round(self.now(a)['left'] * S.W); ys = slice(S.H // 10, -S.H // 10); half = S.W // 2
            self.assertLess(S.changed(moved[ys, left + 4:left + half - 8], alone[ys, 4:half - 8]), .002, 'the page did not move over as it was'); self.assertGreater(moved[ys, left + half + 8:].min(), 250, 'a column cut off beside it'); self.assertGreater(S.changed(laid[ys, left + 4:], moved[ys, left + 4:]), .02, 'the page was not laid out anew')
            back, t2, again = first('kept-moves-close'); self.assertLess(S.changed(back[ys, 4:S.W - left - 8], laid[ys, left + 4:S.W - 8]), .002); self.assertLess(S.changed(again[ys], alone[ys]), .002, 'the page is not as it was before')
            for _ in range(3): a.tap(x * k, y * k); time.sleep(.35)   # in a hurry: it ends open, beside a page of the right width
            a.settle(need=1, quiet=4); s = self.now(a); self.assertTrue(s['shown']); self.assertFalse(s['over']); self.assertLess(S.changed(a.shot('kept-moves-hurry')[ys, left + 4:], laid[ys, left + 4:]), .002)
            self.assertNotIn('"over":true', a.log()); self.assertFalse(a.errors); a.term()
        self.note = f'the page moved after {t1:.1f} s, and back after {t2:.1f} s (emulated)'

    def test_a_new_highlight_is_in_the_list(self):
        if S.W < 1000: self.note = 'the Move builds it anew each time'; return
        with self.start('kept-notes', tab='annotations') as a:
            a.settle(need=3, quiet=5, timeout=60); self.toggle(a, False); highlight(a, 1100, 'green'); time.sleep(2); self.toggle(a, True); img = a.shot('kept-notes'); s = self.now(a); time.sleep(2); a.term()
        side = img[:, :int(S.W * .24)]; self.assertGreater(int((side.astype(int).max(axis=2) - side.astype(int).min(axis=2) > 60).sum()), S.area(40), 'no green dot in the list'); self.assertEqual(len(notes(self.d)), 1)

    def test_taps_and_turns_do_not_meet_it(self):
        if S.W < 1000: self.note = 'the Move builds it anew each time'; return
        with self.start('kept-taps') as a:
            a.settle(need=3, quiet=5, timeout=60); self.toggle(a, False); at = self.now(a)['foot']; a.do(a.key_press, S.RIGHT); one = self.now(a)['foot']; self.assertNotEqual(at, one)
            for y in (.2, .5, .8): a.do(a.tap, S.W * .1, S.H * y); a.do(a.tap, S.W * .9, S.H * y); s = self.now(a); self.assertEqual((s['foot'], s['shown']), (one, False), f'a tap at the left edge did not go one page back, at {y}')
            self.assertFalse(a.errors); a.term()

    def test_a_book_with_hundreds_of_annotations(self):
        with open('/tmp/side.js', 'w') as f: f.write(SAY.replace('LARGER', '99'))
        self.d = F.annotated('kept-many', maxColumnCount=2, maxInlineSize=600); S.edit(S.settings_path(self.d), lambda j: j['globalReadSettings'].update(isSideBarPinned=True)); took = []
        with S.AppLoad(self.d, env={'BLITZ_TAURI_INIT': '/tmp/side.js'}) as a:
            a.settle(need=2, quiet=4, timeout=60); a.mark = len(a.updates); a.tap(*cover(0)); a.settle(need=2, quiet=6, timeout=60); s = self.now(a); self.assertTrue(s['foot']); a.shot('many-notes')
            if S.W > 1000:   # the Move shows it over the page, on a tap, and it goes with the next
                self.assertTrue(s['shown']); self.assertGreater(s['quotes'], 10); self.assertFalse(s['over'])
                for want in (False, True, False, True): took.append(self.toggle(a, want)[0])
            before = self.now(a)['foot']; a.do(a.drag, S.W * .85, S.H * .8, S.W * .4, S.H * .8); self.assertNotEqual(self.now(a)['foot'], before); a.shot('many-notes-after')
            time.sleep(12); a.check(); self.assertFalse(a.errors); a.term(60)
        paged = sum('page' in n for n in notes(self.d)); self.assertEqual(len(notes(self.d)), 381); self.assertGreater(paged, 20, 'the annotations get no page numbers')
        self.note = f'381 annotations; {paged} have a page number after half a minute' + (f'; sidebar and page after {took[1]:.1f} and {took[3]:.1f} s (emulated)' if took else '')

    def test_highlights_made_while_the_pages_are_looked_up_stay(self):
        """0.1.9-test10: a few seconds after a book opens, the annotations without a page number get one, and the list as it was at the start was then written over the new one."""
        self.d = F.annotated('kept-early', notes=132); S.edit(S.config(self.d), lambda j: j.update(booknotes=[n for n in j['booknotes'] if not n['cfi'].startswith('epubcfi(/6/14!')])); before = {n['id'] for n in notes(self.d)}; self.assertEqual(len(before), 121)
        with S.AppLoad(self.d) as a:
            a.settle(need=2, quiet=4, timeout=60); a.mark = len(a.updates); a.tap(*cover(0)); a.settle(need=2, quiet=2, timeout=60)
            for y, colour in ((600, 'green'), (830, 'blue'), (1020, 'violet')): highlight(a, y, colour)
            time.sleep(1); early = sum('page' in n for n in notes(self.d)); self.assertLess(early, 100, 'the search was all but over before the last highlight'); time.sleep(40); a.shot('kept-early'); a.term(60)
        after = notes(self.d); new = [n['color'] for n in after if n['id'] not in before]; self.assertEqual(sorted(new), ['blue', 'green', 'violet']); self.assertEqual(before - {n['id'] for n in after}, set()); self.assertEqual(sum('page' in n for n in after if n['id'] in before), 121, 'some got no page number')
        self.note = f'{early} of 121 annotations had their page number when the third highlight was made'

