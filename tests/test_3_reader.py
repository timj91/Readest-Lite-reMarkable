"""Reading features on the tablet's screen, and that they are kept."""
import json, re, time, unittest, zipfile
import standin as S, fixtures as F
FWD = S.at(1400, 1100)
CONTENTS = S.place((56, 44), (108, 1624), (56, 44))
TWO = dict(gapPercent=7, **S.place(dict(marginLeftPx=36, marginRightPx=36, maxInlineSize=420), dict(marginLeftPx=20, marginRightPx=20, maxInlineSize=220), dict(marginLeftPx=36, marginRightPx=36, maxInlineSize=380)))
SWATCH = VIVID = dict(red=(0xff, 0x62, 0x59), yellow=(0xff, 0xe4, 0x33), green=(0xac, 0xff, 0x85), blue=(0x59, 0xa3, 0xff), violet=(0xa0, 0x00, 0xff))   # what the picker shows and a highlight is drawn in

def highlight(a, y, colour):
    img = a.do(a.drag, *S.line(a.shot(), y), hold=1.2); at = S.find(img, SWATCH[colour])
    assert at, 'no colour swatches'
    a.do(a.tap, *at)

def notes(d): return [n for n in json.load(open(S.config(d))).get('booknotes') or [] if not n.get('deletedAt')]
def hue(img, c):
    """Pixels of a highlight of colour c: its tint over white, whatever the opacity."""
    a = 255 - img.astype(int); t = 255 - S.np.array(VIVID[c]); k = (a @ t) / (t @ t)
    return int(((abs(a - k[..., None] * t).max(axis=2) < 6) & (k > .15)).sum())

def strength(img, c):
    """How much of colour c its highlight shows: 1 is the pure colour."""
    a = 255 - img.astype(int); t = 255 - S.np.array(VIVID[c]); k = (a @ t) / (t @ t); on = (abs(a - k[..., None] * t).max(axis=2) < 6) & (k > .15)
    return float(S.np.median(k[on]))

class Highlights(unittest.TestCase):
    def test_all_five_colours_show_and_survive_a_close_from_appload(self):
        d = F.moby('five', isColorEink=True); ys = [600, 830, 1020, 1240, 1480]
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=4); plain = a.shot()
            for y, c in zip(ys, SWATCH): highlight(a, y, c)
            img = a.shot('five-colours'); ink = (plain < 30).all(axis=2); self.assertGreater((img[ink] < 60).mean(), .99, 'text under a highlight is no longer black'); time.sleep(3); self.assertLess(a.term(), 2 + a.WIPE)
        self.assertEqual([n['color'] for n in notes(d)], list(SWATCH)); self.assertTrue(all(n['text'] for n in notes(d)))
        for c in SWATCH: self.assertGreater(hue(img, c), S.area(8000), c); self.assertGreater(strength(img, c), .97, f'{c} is pale')
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=5); self.assertEqual(S.changed(a.shot(), img), 0, 'the page looks different after a restart')

    def test_the_list_shows_each_colour(self):
        with S.AppLoad(F.moby('dots', isColorEink=True), [F.MOBY]) as a:
            a.settle(need=3, quiet=4)
            for y, c in zip([600, 830, 1020], ['green', 'red', 'violet']): highlight(a, y, c)
            a.do(a.tap, *S.at(810, 30)); a.do(a.tap, *CONTENTS); img = a.do(a.tap, *S.place((242, 2109), (478, 1624), (242, 2109))); a.shot('dots')
        side = img[:, :S.place(150, 110, 150)]; at = [S.np.argwhere((side == VIVID[c]).all(axis=2)) for c in ('green', 'red', 'violet')]
        for p in at: self.assertGreater(len(p), S.area(600)); self.assertLess(S.np.ptp(p[:, 0]), 50 * S.MODEL.scale / 2)
        self.assertLess(at[0][:, 0].max(), at[1][:, 0].min()); self.assertLess(at[1][:, 0].max(), at[2][:, 0].min())

    def test_the_list_has_the_size_of_the_book_and_close_lines(self):
        """Default Font Size, and line spacing 1; measured in the page."""
        with open('/tmp/list.js', 'w') as f: f.write("""setInterval(() => { const e = document.querySelector('.sidebar-content .booknote-text'); if (!e || globalThis.told) return; globalThis.told = 1;
            console.log('LIST ' + [e, e.parentElement].map((x) => getComputedStyle(x)).map((c) => c.fontSize + ' ' + c.lineHeight).join(' ')); }, 300);""")
        for size in (12, 20):
            d = F.moby(f'list-{size}', isColorEink=True, defaultFontSize=size)
            with S.AppLoad(d, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/list.js'}) as a:
                a.settle(need=3, quiet=4); highlight(a, 830, 'green')
                a.do(a.tap, *S.at(810, 30)); a.do(a.tap, *CONTENTS); a.do(a.tap, *S.place((242, 2109), (478, 1624), (242, 2109))); a.shot(f'list-{size}')
                self.assertIn('LIST ' + ' '.join([f'{size}px'] * 4), a.log())

    def test_a_green_picked_elsewhere_shows_in_the_same_one(self):
        """A dark green is hard to read on the tablet's screen; what is kept stays as it was picked."""
        d = F.moby('greens', isColorEink=True)
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=4); highlight(a, 600, 'green'); time.sleep(3); a.term()
        S.edit(S.config(d), lambda j: [n.update(color='#17c138') for n in j['booknotes']])
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=5); self.assertGreater(hue(a.shot(), 'green'), S.area(8000)); self.assertLess(a.term(), 2 + a.WIPE)
        self.assertEqual([n['color'] for n in notes(d)], ['#17c138'])

    def test_without_colour_mode_highlights_are_black_and_white(self):
        with S.AppLoad(F.moby('bw', isColorEink=False), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); img = a.do(a.drag, *S.line(a.shot(), 700), hold=1.2)
            self.assertIsNone(S.find(img, SWATCH['green'])); self.assertEqual(S.tinted(img)[0], 0)

# The page shown, and the middles of a highlight's two handles, as shares of the screen, whenever they change.
HANDLES = """(() => { if (window !== window.top) return; let was = '', view = null; const mid = (e) => { const b = e.getBoundingClientRect(); return [(b.left + b.width / 2) / innerWidth, (b.top + b.height / 2) / innerHeight]; };
  setInterval(() => { const v = document.querySelector('foliate-view'); if (v && v !== view) (view = v).addEventListener('relocate', (e) => console.log('PAGE ' + JSON.stringify(e.detail.location.current)));
    const now = JSON.stringify([...document.querySelectorAll('[data-testid=selection-handle]')].map(mid)); if (now !== was) console.log('HANDLES ' + (was = now)); }, 100); })();"""

class PageBreaks(unittest.TestCase):
    """Up to 0.1.8-test4 a handle dragged past the page lost the highlight as the page turned, and could throw the book back by chapters."""
    def carry(self, name, end, corner, to, y=1728, x=(300, 900), loc=None, forward=0, again=False, **view):
        """A highlight in the line at y; its end (or start) handle is held in the corner until the page turns, then dragged to `to`, all shares of the screen."""
        with open('/tmp/handles.js', 'w') as f: f.write(HANDLES)
        home = F.moby(name, isColorEink=True, **view); env = {'BLITZ_TAURI_INIT': '/tmp/handles.js'}
        if loc: S.edit(S.config(home), lambda j: j.update(location=loc))
        with S.AppLoad(home, [F.MOBY], env=env) as a:
            said = lambda what: [json.loads(m) for m in re.findall(rf'log: {what} (.*)', a.log())]
            a.settle(need=3, quiet=3)
            for _ in range(abs(forward)): a.do(a.tap, *(FWD if forward > 0 else S.at(80, 1100)))
            line = S.line(a.shot(), y, *x); a.do(a.tap, *S.find(a.do(a.drag, *line, hold=1.2), SWATCH['green'])); time.sleep(1)
            if not said('HANDLES')[-1]: a.do(a.tap, (line[0] + line[2]) / 2, line[1]); time.sleep(1)
            a.shot(f'{name}-1'); time.sleep(1.5); self.assertEqual(len(notes(home)), 1); old = notes(home)[0]; pages = said('PAGE'); at = said('HANDLES')[-1][-1 if end else 0]
            path = [(x * S.W, y * S.H) for x, y in (at, corner, to)]; a.ev(S.TOUCH, *path[0]); time.sleep(.2)
            for (x0, y0), (x1, y1) in zip(path, path[1:]):
                for i in range(1, 16): a.ev(S.TOUCH + 2, x0 + (x1 - x0) * i / 15, y0 + (y1 - y0) * i / 15); time.sleep(.05)
                for i in range(30): a.ev(S.TOUCH + 2, x1 - i % 2, y1); time.sleep(.05)
            a.shot(f'{name}-2'); a.ev(S.TOUCH + 1, *path[-1]); time.sleep(2.5); a.shot(f'{name}-3'); turned = said('PAGE')[len(pages):]; hold = said('HANDLES')[-1]; self.assertLess(a.term(), 4)
        self.assertEqual(len(notes(home)), 1); new = notes(home)[0]
        with zipfile.ZipFile(F.MOBY) as z: book = re.sub(r'<[^>]+>|\s', '', z.read('OPS/chapter_001.xhtml').decode())
        self.assertIn(re.sub(r'\s', '', new['text']), book, 'the highlight is not one passage of the chapter')
        self.assertTrue(new['text'].startswith(old['text']) if end else new['text'].endswith(old['text']), 'the other end moved'); self.assertEqual(new['color'], old['color'])
        with S.AppLoad(home, [F.MOBY], env=env) as a: a.settle(need=3, quiet=4); again and a.do(a.tap, *S.at(80, 1100)); self.assertGreater(hue(a.shot(f'{name}-4'), 'green'), S.area(8000), 'not there when the book is opened again')
        self.note = f"{len(old['text'])} letters became {len(new['text'])}, page {pages[-1] + 1} to {[p + 1 for p in turned]}"
        return pages[-1], turned, hold, old['text'], new['text']

    def test_a_highlight_goes_on_to_the_next_page(self):
        page, turned, hold, old, new = self.carry('break-next', True, (.985, .975), (.5, .3))
        self.assertEqual(len(turned), 1, 'pages turned'); self.assertGreater(turned[0], page); self.assertGreater(len(new), len(old) + 200)
        self.assertLess(hold[0][0], 0, 'its start left the page before'); self.assertAlmostEqual(hold[1][0], .5, delta=.15); self.assertAlmostEqual(hold[1][1], .3, delta=.04)

    def test_a_highlight_goes_back_to_the_page_before(self):
        page, turned, hold, old, new = self.carry('break-back', False, (.015, .02), (.5, .6), y=900, forward=1)
        self.assertEqual(len(turned), 1, 'pages turned'); self.assertLess(turned[0], page); self.assertGreater(len(new), len(old) + 200)
        self.assertGreater(hold[1][0], 1, 'its end left the page after'); self.assertAlmostEqual(hold[0][0], .5, delta=.15); self.assertAlmostEqual(hold[0][1], .6, delta=.04)

    def test_a_highlight_let_go_in_the_corner_ends_on_that_page(self):
        """Two columns, text not justified. In the corner under the text it took in a line of the page after."""
        page, turned, hold, old, new = self.carry('break-corner', True, (.985, .975), (.98, .97), x=(900, 1400), fullJustification=False, **TWO)
        self.assertEqual(len(turned), 1, 'pages turned'); self.assertGreater(turned[0], page); self.assertGreater(len(new), len(old) + 200); self.assertTrue(.5 < hold[1][0] < 1 and hold[1][1] > .7, f'it ends at {hold[1]}')

    def test_a_new_selection_let_go_in_the_corner_ends_on_that_page(self):
        home = F.moby('break-new', isColorEink=True)
        with S.AppLoad(home, [F.MOBY]) as a:
            a.settle(need=3, quiet=3); x0, y0, *_ = S.line(a.shot(), 1728); x1, y1 = .985 * S.W, .975 * S.H; a.ev(S.TOUCH, x0, y0); time.sleep(.9)
            for i in range(1, 16): a.ev(S.TOUCH + 2, x0 + (x1 - x0) * i / 15, y0 + (y1 - y0) * i / 15); time.sleep(.05)
            for i in range(40): a.ev(S.TOUCH + 2, x1 - i % 2, y1); time.sleep(.05)
            a.ev(S.TOUCH + 1, x1, y1); time.sleep(2.5); img = a.shot('break-new-1'); a.do(a.tap, *S.find(img, SWATCH['green'])); time.sleep(3); self.assertLess(a.term(), 4)
        text = notes(home)[0]['text']; config = json.load(open(S.config(home))); self.note = f"{len(text)} letters, page {config['progress'][0]}"
        self.assertGreater(config['progress'][0], 22, 'the page did not turn'); self.assertGreater(len(text), 200)
        last = re.search(r',([^,]+)\)$', config['location'])[1]; end = re.search(r',([^,]+)\)$', notes(home)[0]['cfi'])[1]
        steps = lambda c: [int(n) for n in re.findall(r'[/:](\d+)', c)]; self.assertLessEqual(steps(end), steps(last), f'it ends at {end}, the page at {last}')

    def test_a_highlight_at_a_chapters_end_stops_there(self):
        page, turned, hold, old, new = self.carry('break-chapter', True, (.985, .975), (.5, .6), y=600, loc='epubcfi(/6/16!/4/2,/2,/4/2/1:0)', forward=-1, again=True)
        self.assertEqual(len(turned), 1, 'pages turned'); self.assertTrue(new.endswith('snow hill in the air.'), new[-60:])

class Reading(unittest.TestCase):
    def test_the_place_is_kept(self):
        d = F.moby('place')
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=4)
            for _ in range(3): img = a.do(a.tap, *FWD)
            time.sleep(3); a.term()
        self.assertGreater(json.load(open(S.config(d)))['progress'][0], 22)
        with S.AppLoad(d, [F.MOBY]) as a: a.settle(need=3, quiet=5); self.assertEqual(S.changed(a.shot(), img), 0)

    def test_two_columns_with_wider_margins(self):
        def gutter(img): return float((img[S.at(0, 300)[1]:S.at(0, 1900)[1], S.at(780, 0)[0]:S.at(840, 0)[0]] > 200).all(axis=(1, 2)).mean())   # rows blank down the middle
        with S.AppLoad(F.moby('one-col'), [F.MOBY]) as a: a.settle(need=3, quiet=4); a.do(a.tap, *FWD); one = a.shot()
        with S.AppLoad(F.moby('two-col', **TWO), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *FWD); two = a.shot('two-columns')
        self.assertLess(gutter(one), .6); self.assertGreater(gutter(two), .99)
        self.assertTrue((two[S.at(0, 300)[1]:S.at(0, 1900)[1], :S.place(60, 40, 60)] > 200).all(), 'text in the margin')

    def test_contents_panel_jumps_to_a_chapter(self):
        d = F.moby('contents')
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=4); bars = a.do(a.tap, S.W // 2, 60); img = a.do(a.tap, *S.place((56, 44), (108, 1624), (56, 44)))
            self.assertGreater(S.changed(img, bars), .02); a.do(a.tap, *S.place((250, 1300), (450, 1312), (250, 1300))); time.sleep(3); a.term()
        self.assertNotEqual(json.load(open(S.config(d)))['progress'][0], 22)

# The rows of the contents list whenever they have moved: the list's top and bottom, and each row's, with its words' and name.
ROWS = """(async () => { if (window !== window.top) return; let was = ''; const seen = (e) => e.getBoundingClientRect(); setInterval(() => {
  const list = document.querySelector('.toc-list'); if (!list) return; const v = seen(list), rows = [...list.querySelectorAll('[role=treeitem]')].map((e) => { const b = seen(e.parentElement), g = document.createRange(); g.selectNodeContents(e.querySelector('.ms-2')); const w = seen(g);
    return [b.top, b.bottom, w.top, w.bottom, e.getAttribute('aria-label'), e.getAttribute('aria-current')]; });
  const now = JSON.stringify([innerWidth, innerHeight, v.top, v.bottom, rows]); if (rows.length && now !== was) console.log('ROWS ' + (was = now)); }, 400); })();"""

class BookLayout(unittest.TestCase):
    """0.1.8-test6: a book that holds every paragraph in a blockquote with a left margin stood off center with Override Book Layout on."""
    SAY = 'They would, perchance, be carried off by slaves, like precious stones, to adorn the heads of emperors; but being liquid, and ample, we disregard them. ' * 4
    def edges(self, name, css, body, **view):
        """Left and right end of the text over the height of the page, in rows of ink."""
        book = F.styled(f'{S.OUT}/{name}.epub', css, body)
        with S.AppLoad(F.moby(name, isColorEink=True, fullJustification=True, marginLeftPx=40, marginRightPx=40, **view), [book]) as a: a.settle(need=3, quiet=3); img = a.shot(name)
        ink = img[int(S.H * .06):int(S.H * .94)].min(axis=2) < 140; rows = ink.any(axis=1); return [(int(r.nonzero()[0].min()), int(S.W - 1 - r.nonzero()[0].max())) for r in ink[rows]]

    def test_an_indent_of_the_whole_book_goes_with_the_override(self):
        css = '.b { display: block; margin: 0 0 0 2em } .p { margin: 1em 0 0 } h2 { text-align: center }'; page = f'<blockquote class="b"><p class="p">{self.SAY}</p></blockquote><div> </div>' * 12
        head = '<h2><blockquote class="b">The Ponds</blockquote></h2>'; ends = lambda rows: (min(l for l, _ in rows), min(r for _, r in rows))
        left, right = ends(self.edges('layout-book', css, head + page, overrideLayout=False)); self.assertGreater(left - right, 12 * S.MODEL.scale, "without the override the book's own indent stays")
        rows = self.edges('layout-override', css, head + page, overrideLayout=True); left, right = ends(rows); self.assertLessEqual(abs(left - right), 6, 'off center')
        l, r = ends(rows[:int(12 * S.MODEL.scale)]); self.assertLessEqual(abs(l - r), 4 * S.MODEL.scale, 'the title is off center'); self.note = f'{left} px left, {right} px right'

    def test_quotes_and_lists_in_a_book_keep_theirs(self):
        body = f'<p>{self.SAY[:300]}</p><blockquote id="q"><p>{self.SAY[:300]}</p></blockquote><p>{self.SAY[:300]}</p><div style="margin-left: 3em"><p>{self.SAY[:300]}</p></div><p>{self.SAY * 12}</p>'
        rows = self.edges('layout-quote', '', body, overrideLayout=True); lefts = [l for l, _ in rows]; page = min(lefts); far = sum(l > page + 20 * S.MODEL.scale for l in lefts)
        self.assertGreater(far, 60 * S.MODEL.scale / 2, 'the quotes lost their indent')

class Contents(unittest.TestCase):
    def test_contents_rows_stand_close_and_page_whole(self):
        """Up to 0.1.8-test3 a row took 58 px on the Move and 37 px on wide screens, a second line 20 to 24 more."""
        with open('/tmp/rows.js', 'w') as f: f.write(ROWS)
        home = F.moby('contents-rows', isColorEink=True); S.edit(S.config(home), lambda j: j.update(progress=[250, 872], location='epubcfi(/6/92!/4/2,/2,/8/2/1:0)'))
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/rows.js'}) as a:
            def rows(name):
                a.settle(need=0, quiet=2); a.shot(name); wide, high, top, end, all_ = json.loads(re.findall(r'log: ROWS (.*)', a.log())[-1]); self.px = (S.W / wide, S.H / high)
                return top, min(end, high), all_, [r for r in all_ if r[2] >= top - 1 and r[3] <= min(end, high) + 1]   # those whose words are all in view
            a.settle(need=3, quiet=4); a.do(a.tap, *S.at(810, 30)); a.do(a.tap, *CONTENTS); top, end, all_, page = rows('contents-1')
            one = min(b - t for t, b, *_ in all_); self.assertLess(one, 35); self.assertGreater(one, 28, 'too low for a finger')
            for t, b, wt, wb, name, _ in all_: self.assertGreaterEqual(wt, t, name); self.assertLessEqual(wb, b, name)
            here = [i for i, r in enumerate(page) if r[5] == 'page']; self.assertEqual(len(here), 1, 'the current chapter is not in view'); self.assertIn('Chapter 40', page[here[0]][4])
            self.assertTrue(len(page) * .2 < here[0] < len(page) * .8, f'row {here[0]} of {len(page)}')
            x = S.W * .16 if S.W > S.H * .7 else S.W * .5
            number = lambda r: int(re.match(r'Chapter (\d+)', r[4])[1])
            for n in (2, 3):
                last = number(page[-1]); a.drag(x, (top + (end - top) * .8) * self.px[1], x, (top + (end - top) * .3) * self.px[1]); top, end, all_, page = rows(f'contents-{n}')
                self.assertGreater(number(page[-1]), last, 'a swipe did not turn the list'); self.assertLessEqual(number(page[0]), last + 1, f'chapter {last + 1} was skipped')
            pick = page[len(page) // 2]; a.do(a.tap, x, (pick[0] + pick[1]) / 2 * self.px[1]); time.sleep(3); a.shot('contents-tapped'); a.term()
        self.note = f'a row is {one:.0f} px high, {len(page)} of them on a page'
        self.assertGreater(json.load(open(S.config(home)))['progress'][0], 250, f'a tap on {pick[4]}')

class Soak(unittest.TestCase):
    def test_150_page_turns(self):
        with S.AppLoad(F.moby('soak'), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); mem, slow = [], []; prev = a.shot()
            for i in range(150):
                a.mark = len(a.updates); t = time.time(); a.tap(*FWD); a.settle(quiet=.7); slow.append(a.updates[-1][0] - t); img = a.shot()
                self.assertGreater(S.changed(prev, img), .001, f'turn {i} did nothing'); prev = img
                if i in (49, 149): mem.append(a.rss())
            self.note = f'memory {mem[0]:.0f} to {mem[1]:.0f} MB between turns 50 and 150, turn {sorted(slow)[75]:.2f} s in the middle, {max(slow):.2f} s at worst (emulated)'
            self.assertLess(mem[1] - mem[0], 60)
