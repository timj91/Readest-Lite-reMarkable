"""Reading features on the tablet's screen, and that they are kept."""
import base64, io, json, re, time, unittest, zipfile
from PIL import Image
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
            a.do(a.tap, *S.at(810, 1080)); a.do(a.tap, *CONTENTS); img = a.do(a.tap, *S.place((242, 2109), (478, 1624), (242, 2109))); a.shot('dots')
        side = img[:, :S.place(150, 110, 150)]; at = [S.np.argwhere((side == VIVID[c]).all(axis=2)) for c in ('green', 'red', 'violet')]
        for p in at: self.assertGreater(len(p), S.area(600)); self.assertLess(S.np.ptp(p[:, 0]), 50 * S.MODEL.scale / 2)
        self.assertLess(at[0][:, 0].max(), at[1][:, 0].min()); self.assertLess(at[1][:, 0].max(), at[2][:, 0].min())

    def test_the_list_has_the_size_of_the_book_and_close_lines(self):
        """Two pixels below Default Font Size, line spacing 1, and four lines; measured in the page, with a long text in place of the highlight's."""
        with open('/tmp/list.js', 'w') as f: f.write("""setInterval(() => { const e = document.querySelector('.sidebar-content .booknote-text'); if (!e || globalThis.told) return; globalThis.told = 1; e.textContent = 'word '.repeat(200);
            console.log('LIST ' + [e, e.parentElement].map((x) => getComputedStyle(x)).map((c) => c.fontSize + ' ' + c.lineHeight).join(' ') + ' ' + Math.round(e.parentElement.getBoundingClientRect().height / parseFloat(getComputedStyle(e).fontSize))); }, 300);""")
        for size in (12, 20):
            d = F.moby(f'list-{size}', isColorEink=True, defaultFontSize=size)
            with S.AppLoad(d, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/list.js'}) as a:
                a.settle(need=3, quiet=4); highlight(a, 830, 'green')
                a.do(a.tap, *S.at(810, 1080)); a.do(a.tap, *CONTENTS); a.do(a.tap, *S.place((242, 2109), (478, 1624), (242, 2109))); a.shot(f'list-{size}')
                self.assertIn('LIST ' + ' '.join([f'{size - 2}px'] * 4) + ' 4\n', a.log())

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
        self.assertGreater(hold[1][0], 1, 'its end left the page after'); self.assertAlmostEqual(hold[0][0], .5, delta=.2); self.assertAlmostEqual(hold[0][1], .6, delta=.04)   # it goes to the start of the word there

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

# Two columns with the end of a chapter on the left and the start of the next one on the right, on the Paper Pro one page on.
SPREAD = S.place('epubcfi(/6/14!/4/2,/24,/28/2/1:10)', 'epubcfi(/6/18!/4/2,/148,/148/1:0)', 'epubcfi(/6/14!/4/2,/24,/28/2/1:10)')
class Spread(unittest.TestCase):
    def test_selecting_where_a_new_chapter_starts_beside_the_last_one_keeps_the_page(self):
        """Up to 0.1.8, with two columns, the page went back as the finger lifted from a selection in the right one."""
        with open('/tmp/handles.js', 'w') as f: f.write(HANDLES)
        home = F.moby('spread', isColorEink=True, **TWO); S.edit(S.config(home), lambda j: j.update(location=SPREAD))
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/handles.js'}) as a:
            pages = lambda: [json.loads(m) for m in re.findall(r'log: PAGE (.*)', a.log())]
            a.settle(need=3, quiet=4); S.place(True, False, True) and a.do(a.tap, *FWD); time.sleep(1); a.shot('spread'); at = pages()[-1]; first = (S.W * .58, S.H * .5, S.W * .85, S.H * .56); green = []
            for name, drag, source in (('new', first, S.TOUCH), ('in the highlight', (S.W * .62, S.H * .53, S.W * .88, S.H * .54), S.TOUCH), ('across its end', (S.W * .6, S.H * .54, S.W * .9, S.H * .65), S.TOUCH), ('with the pen', (S.W * .6, S.H * .53, S.W * .9, S.H * .66), S.PEN), ('in the left column', (S.W * .1, S.H * S.place(.07, .3, .3), S.W * .4, S.H * S.place(.1, .34, .34)), S.TOUCH)):
                img = a.do(a.drag, *drag, hold=1.2, source=source); time.sleep(1.5); img = a.shot(f'spread-{name.split()[-1]}'); self.assertEqual(pages()[-1], at, f'the page turned: {name}'); swatch = S.find(img, SWATCH['green']); self.assertIsNotNone(swatch, f'no menu: {name}')
                if not green: green.append(1); a.do(a.tap, *swatch); time.sleep(1.5); self.assertEqual(len(notes(home)), 1)
                a.do(a.tap, S.W * .5, S.H * .9); time.sleep(1.5); self.assertEqual(pages()[-1], at, name)
            a.do(a.drag, S.W * .85, S.H * .8, S.W * .35, S.H * .8, steps=5); time.sleep(1); self.assertNotEqual(pages()[-1], at, 'a swipe no longer turns the page')

class Pen(unittest.TestCase):
    """Up to 0.1.9-test2 the pen was a finger: a stroke that began to move within half a second was a swipe."""
    LINK = ('p { margin: 0 } a { color: black }', '<p>%s</p><p><a href="#far">The link to the far end of this book is here, in a line of its own.</a></p>%s<p id="far">The far end.</p>' % ('Words before it. ' * 30, '<p>%s</p>' % ('Some words to fill a page. ' * 40) * 14))
    def book(self, name, file=None, loc=None, **view):
        with open('/tmp/handles.js', 'w') as f: f.write(HANDLES)
        self.home = F.moby(name, isColorEink=True, **view); loc and S.edit(S.config(self.home), lambda j: j.update(location=loc)); return S.AppLoad(self.home, [file or F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/handles.js'})
    def pages(self, a): return [json.loads(m) for m in re.findall(r'log: PAGE (.*)', a.log())]
    def stroke(self, a, x0, y0, x1, y1, hold=.02, steps=8, pause=.02):
        a.mark = len(a.updates); a.drag(S.W * x0, S.H * y0, S.W * x1, S.H * y1, hold=hold, steps=steps, pause=pause, source=S.PEN); time.sleep(1); a.settle(need=0, quiet=1.5); return a.shot()
    def pen(self, a, x, y, wobble=0):
        a.mark = len(a.updates); a.ev(S.PEN, x, y); time.sleep(.04); wobble and a.ev(S.PEN + 2, x + wobble, y); time.sleep(.04); a.ev(S.PEN + 1, x + wobble, y); time.sleep(1); a.settle(need=0, quiet=1.5); return a.shot()

    def test_a_stroke_selects_at_once(self):
        """Two columns, a new chapter in the right one."""
        with self.book('pen-stroke', loc=SPREAD, **TWO) as a:
            a.settle(need=3, quiet=4); S.place(True, False, True) and a.do(a.tap, *FWD); time.sleep(1); at = self.pages(a)[-1]; y = [v / S.H for v in S.lines(a.shot()) if .45 * S.H < v < .6 * S.H]; gap = (y[0] + y[1]) / 2; missed = [];
            strokes = dict(down_right=(.6, y[0], .85, y[3]), quick=(.6, y[0], .85, y[3], .0, 3, .01), slow=(.6, y[0], .8, y[1], .02, 12, .12), left=(.85, y[2], .6, y[2]), up=(.8, y[4], .62, y[0]), steep=(.65, y[0], .68, y[5]), short=(.62, y[1], .67, y[1]), between_lines=(.62, gap, .85, y[4]), left_column=(.12, S.place(.051, .073, .051), .38, S.place(.093, .131, .093)), held=(.6, y[0], .85, y[3], 1.2))
            for name, s in strokes.items():
                img = self.stroke(a, *s); self.assertEqual(self.pages(a)[-1], at, f'the page turned: {name}'); found = S.find(img, SWATCH['green'])
                if found: a.do(a.tap, S.W * .5, S.H * .9); time.sleep(1.2)
                else: missed.append(name); a.shot(f'pen-missed-{name}')
                self.assertEqual(self.pages(a)[-1], at)
            self.assertEqual(missed, [], 'nothing selected')

    def test_a_stroke_never_turns_the_page_and_a_tap_does(self):
        with self.book('pen-stays') as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *FWD); time.sleep(1); at = self.pages(a)[-1]; one = a.shot(); W, H = S.W, S.H; k = S.place(2, 2.25, 2); back = S.at(80, 1100)
            for name, s in dict(from_the_left_edge=(.004, .5, .5, .5), quick=(.004, .4, .6, .4, 0, 2, .01), slow=(.004, .6, .4, .6, .02, 12, .12)).items():
                img = self.stroke(a, *s); self.assertEqual(self.pages(a)[-1], at, f'the page turned: {name}'); self.assertIsNone(S.find(img, SWATCH['green']), f'selected: {name}'); self.assertEqual(S.changed(a.shot(f'pen-{name}'), one), 0, name)
            for wobble in (0, 3, 6, 8.5, -8.5):   # CSS px: 8.5 is 1.9 mm
                self.pen(a, *FWD, wobble=wobble * k); two = self.pages(a)[-1]; self.assertGreater(two, at, f'a tap with a wobble of {wobble} did not turn the page'); self.assertIsNone(S.find(a.shot(), SWATCH['green']), f'a tap with a wobble of {wobble} selected')
                self.pen(a, *back, wobble=wobble * k); self.assertEqual(self.pages(a)[-1], at, f'back, {wobble}')
            a.do(a.drag, W * .85, H * .5, W * .3, H * .5); time.sleep(1); self.assertEqual(self.pages(a)[-1], two, 'a swipe of the finger no longer turns the page'); a.do(a.drag, W * .3, H * .5, W * .85, H * .5); time.sleep(1); self.assertEqual(self.pages(a)[-1], at)
            a.do(a.tap, *FWD); time.sleep(1); self.assertEqual(self.pages(a)[-1], two)

    def test_the_hand_on_the_page_leaves_the_menu_open(self):
        """The tablet tells of the hand that holds the pen once the pen is away. Up to 0.1.9-test4 its touch closed the menu of the text just selected."""
        with self.book('pen-hand', **TWO) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *FWD); time.sleep(1); y = [v / S.H for v in S.lines(a.shot())]; px, py = S.W * .62, S.H * .62
            def slides(wait):
                time.sleep(wait); a.ev(S.TOUCH, px, py, 7)
                for j in range(8): a.ev(S.TOUCH + 2, px + 6 * j, py + 3 * j, 7); time.sleep(.03)
                a.ev(S.TOUCH + 1, px + 42, py + 21, 7)
            def rests(wait): time.sleep(wait); a.ev(S.TOUCH, px, py, 7); time.sleep(1.5); a.ev(S.TOUCH + 2, px + 6, py, 7); time.sleep(.05); a.ev(S.TOUCH + 1, px + 6, py, 7)
            def touches(wait): time.sleep(wait); a.ev(S.TOUCH, px, py, 7); time.sleep(.1); a.ev(S.TOUCH + 1, px, py, 7)
            for what, wait in ((slides, .05), (slides, .5), (rests, .3), (touches, .7), (slides, 2)):   # after two seconds it is a finger, whose swipe leaves the selection
                a.drag(S.W * .1, S.H * y[3], S.W * .4, S.H * y[6], hold=.02, source=S.PEN); what(wait); time.sleep(2); a.check(); name = f'{what.__name__} after {wait} s'
                img = a.shot('pen-hand-' + name.replace(' ', '-')); self.assertTrue(S.find(img, SWATCH['green']), f'the menu closed: {name}')
                k = int(4 * S.MODEL.scale); row = img[int(S.H * y[4]) - k:int(S.H * y[4]) + k, int(S.W * .12):int(S.W * .4)]; self.assertGreater(float((row.max(axis=2) < 60).mean()), .5, f'the text is not marked: {name}')
                a.do(a.tap, S.W * .5, S.H * .93); time.sleep(1.5)

    def test_a_stroke_on_blank_page_does_nothing(self):
        """Down marked the page, up showed the bars."""
        with self.book('pen-blank', F.styled(f'{S.OUT}/pen-blank.epub', '', '<p>One line.</p>')) as a:
            a.settle(need=3, quiet=4); one = a.shot('pen-blank')
            for name, s in dict(down=(.5, .4, .5, .8), up=(.5, .8, .5, .4), right=(.3, .6, .7, .6), left=(.7, .6, .3, .6), rested=(.5, .4, .5, .8, 1)).items(): self.assertEqual(S.changed(self.stroke(a, *s), one), 0, name); a.check()

    def test_its_taps_still_open_things(self):
        """The bars, a highlight and its color, with a little wobble too; the highlight's handles; a link."""
        with self.book('pen-taps') as a:
            a.settle(need=3, quiet=4); one = a.shot(); at = self.pages(a)[-1]; mid = (S.W * .5, S.H * .5); bars = self.pen(a, *mid); a.shot('pen-bars'); self.assertGreater(S.changed(bars, one), .003, 'no bars'); self.assertEqual(S.changed(self.pen(a, *mid), one), 0, 'the bars stay'); self.assertGreater(S.changed(self.pen(a, *mid, wobble=4), one), .003, 'no bars after a wobble'); self.pen(a, *mid)
            line = S.line(one, 900); img = self.stroke(a, line[0] / S.W, line[1] / S.H, line[2] / S.W, line[3] / S.H); self.pen(a, *S.find(img, SWATCH['green'])); time.sleep(1); self.assertEqual(len(notes(self.home)), 1)
            if S.find(a.shot(), SWATCH['violet']): a.do(a.tap, S.W * .5, S.H * .9); time.sleep(1.2)
            x = (line[0] + line[2]) / 2; img = self.pen(a, x, line[1], wobble=4); a.shot('pen-highlight'); self.assertIsNotNone(S.find(img, SWATCH['blue']), "a tap doesn't open the highlight"); hold = [json.loads(m) for m in re.findall(r'log: HANDLES (.*)', a.log())][-1]; self.assertEqual(len(hold), 2, 'no handles'); old = notes(self.home)[0]['text']
            self.stroke(a, *hold[1], hold[1][0], hold[1][1] + .05, .1, 12, .05); time.sleep(1); self.assertGreater(len(notes(self.home)[0]['text']), len(old) + 20, "the handle doesn't move"); self.pen(a, *S.find(a.shot(), SWATCH['blue'])); time.sleep(1.5); self.assertEqual(self.pages(a)[-1], at); self.assertEqual(notes(self.home)[0]['color'], 'blue')

    def test_a_link(self):
        with self.book('pen-link', F.styled(f'{S.OUT}/pen-link.epub', *self.LINK)) as a:
            a.settle(need=3, quiet=4); one = a.shot('pen-link'); at = self.pages(a)[-1]; hit = False
            for y in S.lines(one)[:14]:
                self.pen(a, S.W * .5, y)
                if abs(self.pages(a)[-1] - at) > 1: hit = True; break
            self.assertTrue(hit, 'no line opened the link'); self.assertGreater(self.pages(a)[-1], at + 1)

    def test_a_selection_goes_on_to_the_next_page(self):
        with self.book('pen-corner') as a:
            a.settle(need=3, quiet=3); at = self.pages(a)[-1]; x0, y0, *_ = S.line(a.shot(), 1728); x1, y1 = .985 * S.W, .975 * S.H; a.ev(S.PEN, x0, y0)
            for i in range(1, 16): a.ev(S.PEN + 2, x0 + (x1 - x0) * i / 15, y0 + (y1 - y0) * i / 15); time.sleep(.05)
            for i in range(40): a.ev(S.PEN + 2, x1 - i % 2, y1); time.sleep(.05)
            a.ev(S.PEN + 1, x1, y1); time.sleep(2.5); img = a.shot('pen-corner'); self.assertEqual(len(set(self.pages(a))), 2); self.pen(a, *S.find(img, SWATCH['green'])); time.sleep(2)
        self.assertGreater(len(notes(self.home)[0]['text']), 200)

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
            a.settle(need=3, quiet=4); bars = a.do(a.tap, S.W // 2, S.H // 2); img = a.do(a.tap, *S.place((56, 44), (108, 1624), (56, 44)))
            self.assertGreater(S.changed(img, bars), .02); a.do(a.tap, *S.place((250, 1300), (450, 1312), (250, 1300))); time.sleep(3); a.term()
        self.assertNotEqual(json.load(open(S.config(d)))['progress'][0], 22)

# Whether the toolbar is open and the reading progress shows, whenever that changes.
EDGES = """(() => { if (window !== window.top) return; let was = ''; setInterval(() => { const h = document.querySelector('.header-bar'), p = document.querySelector('.progress-strip'); if (!h || !p) return;
    const now = JSON.stringify([!h.className.includes('opacity-0'), !p.className.includes('opacity-0'), !!document.querySelector('.image-viewer, [aria-label="Image viewer"]')]); if (now !== was) console.log('EDGES ' + (was = now)); }, 100); })();"""

class Edges(unittest.TestCase):
    """Up to 0.1.9-test3 a touch at the top of a book opened the toolbar, and on the Paper Pro one at the bottom did too, over the reading progress."""
    def book(self, name, file=None, **view):
        with open('/tmp/edges.js', 'w') as f: f.write(EDGES)
        return S.AppLoad(F.moby(name, isColorEink=True, **view), [file or F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/edges.js'})
    def state(self, a): time.sleep(1.5); a.check(); return json.loads(re.findall(r'log: EDGES (.*)', a.log())[-1])[:2]
    def tap(self, a, x, y, source): a.ev(source, S.W * x, S.H * y); time.sleep(.05); a.ev(source + 1, S.W * x, S.H * y); return self.state(a)

    def test_the_edges_leave_the_toolbar_closed_and_the_middle_opens_it(self):
        for n, view in enumerate(({}, dict(fullscreenClickArea=True), TWO)):
            with self.book(f'edges-{n}', **view) as a:
                a.settle(need=3, quiet=4); a.do(a.tap, *FWD); time.sleep(1); one = a.shot(f'edges-{n}'); self.assertEqual(self.state(a), [False, True])
                for source in (S.TOUCH, S.PEN):
                    for x in (.05, .3, .5, .95): self.assertEqual(self.tap(a, x, .012, source), [False, True], f'a tap at the top, {x}')
                    for x in (.12, .5, .88):
                        self.assertEqual(self.tap(a, x, .975, source), [False, False], f'the progress stays, {x}'); self.assertEqual(self.tap(a, x, .975, source), [False, True], f'the progress is not back, {x}')
                    for y in (.012, .975): a.drag(S.W * .3, S.H * y, S.W * .7, S.H * y, hold=.02, source=source); self.assertFalse(self.state(a)[0], f'a stroke at {y}')
                    if not self.state(a)[1]: self.tap(a, .5, .975, source)
                    self.assertEqual(S.changed(a.shot(), one), 0, 'another page')
                    self.assertTrue(self.tap(a, .5, .5, source)[0], 'the middle does not open the toolbar'); self.assertFalse(self.tap(a, .5, .5, source)[0], 'nor close it')
                self.tap(a, .5, .5, S.TOUCH); bars = a.shot(f'edges-bars-{n}'); self.assertGreater(S.changed(bars, a.do(a.tap, *CONTENTS)), .05, 'the contents button did nothing')

    def test_the_middle_of_a_picture_that_fills_the_page_opens_it_too(self):
        """Readest opens the picture there instead, which left the edges as the only way to the toolbar."""
        im = Image.new('RGB', (900, 1300), (200, 60, 60)); b = io.BytesIO(); im.save(b, 'PNG')
        page = f'<div><img alt="" style="width:100%;height:100%" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/></div>'
        with self.book('edges-picture', F.styled(f'{S.OUT}/edges-picture.epub', 'div{height:95vh}', page)) as a:
            a.settle(need=3, quiet=4); a.shot('edges-picture'); self.assertEqual(self.state(a)[0], False)
            for source in (S.TOUCH, S.PEN): self.assertTrue(self.tap(a, .5, .5, source)[0]); a.shot('edges-picture-bars'); self.assertFalse(self.tap(a, .5, .5, source)[0])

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

# The sidebar closed at the moment the next chapter starts to load; then the column width of every chapter that is loaded.
COLUMNS = """(() => { if (window !== window.top) return; const roots = [document], attach = Element.prototype.attachShadow; Element.prototype.attachShadow = function (o) { const r = attach.call(this, o); roots.push(r); return r; };
  const frames = () => roots.flatMap((r) => [...r.querySelectorAll('iframe')]); let was = '', done = false;
  const close = () => { const b = [...document.querySelectorAll('button[aria-label="Toggle Sidebar"]')].find((e) => e.getBoundingClientRect().width > 1); if (b && frames().length > 1) { done = true; b.click(); console.log('SHUT'); } else setTimeout(close, 5); }; close();
  setInterval(() => { const now = JSON.stringify(frames().map((f) => f.contentDocument?.documentElement?.style.columnWidth)); if (done && now !== was) console.log('COLUMNS ' + (was = now)); }, 200); })();"""

class Sidebar(unittest.TestCase):
    """0.1.8 on a Paper Pro: a chapter that loaded while the sidebar was closed kept the wide column of the page beside it, cut off at the page's edge."""
    def test_a_chapter_that_loads_as_it_closes_fits_the_page(self):
        if S.W < 1000: self.note = 'on the Move the sidebar lies over the page, which keeps its width'; return
        with open('/tmp/columns.js', 'w') as f: f.write(COLUMNS)
        home = F.moby('sidebar', isColorEink=True, maxColumnCount=2, maxInlineSize=600); S.edit(S.settings_path(home), lambda j: j['globalReadSettings'].update(isSideBarPinned=True))
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/columns.js'}) as a:
            a.settle(need=3, quiet=6, timeout=60); self.assertIn('log: SHUT', a.log())
            for _ in range(3): a.do(a.tap, *FWD)
            time.sleep(2); a.shot('sidebar-next-chapter'); wide = json.loads(re.findall(r'log: COLUMNS (.*)', a.log())[-1]); a.check()
        self.assertGreater(len(wide), 2); self.assertEqual(len(set(wide)), 1, wide); self.note = f'{len(wide)} chapters, columns of {wide[0]}'

class Settles(unittest.TestCase):
    """Up to 0.1.9-test8 a chapter whose style follows the shape of its frame, which follows the number of its columns, went back and forth between two layouts, and the screen no longer changed."""
    def turns(self, a, n):
        for i in range(n):
            k = len(a.updates); t = time.time(); a.key_press(S.RIGHT)
            while len(a.updates) == k and time.time() - t < 8: time.sleep(.01)
            self.assertGreater(len(a.updates), k, f'nothing was drawn at turn {i + 1}'); time.sleep(.3)

    def test_a_book_with_a_font_for_each_orientation(self):
        d = F.moby('settles', isColorEink=True, maxColumnCount=2, maxInlineSize=600); S.edit(S.config(d), lambda j: j.update(progress=[340, 872], location='epubcfi(/6/122!/4/2,/2,/2/1:0)'))
        with S.AppLoad(d, [F.MOBY]) as a: a.settle(need=3, quiet=4, timeout=60); self.turns(a, 30); a.shot('settles'); self.assertNotIn('settle on a size', a.log()); a.term()

    def test_a_book_that_never_settles_is_drawn_all_the_same(self):
        css = 'p { font-size: 1.3em; margin: 0 } @media (min-aspect-ratio: 1/1) { p { font-size: .8em } }'; seen = []
        for n in range(3, 9):   # some lengths go back and forth on a Paper Pro, and which ones changes with the time a layout takes
            if seen: break
            book = F.styled(f'{S.OUT}/unsettled.epub', css, f"<p>{'A line of a made-up book, long enough to fill some of the page. ' * 12}</p>" * n)
            with S.AppLoad(F.moby('unsettled', isColorEink=True, maxColumnCount=2, maxInlineSize=600), [book]) as a:
                a.settle(need=2, quiet=3, timeout=40); a.do(a.tap, S.W // 2, S.H // 2); a.do(a.tap, S.W // 2, S.H // 2)
                if 'settle on a size' in a.log(): seen.append(n)
                a.term()
        if S.W == 1620: self.assertTrue(seen, 'no length went back and forth')
        self.note = f'unsettled with {seen or "no number of"} paragraphs'

class Contents(unittest.TestCase):
    def test_contents_rows_stand_close_and_page_whole(self):
        """Up to 0.1.8-test3 a row took 58 px on the Move and 37 px on wide screens, a second line 20 to 24 more."""
        with open('/tmp/rows.js', 'w') as f: f.write(ROWS)
        home = F.moby('contents-rows', isColorEink=True); S.edit(S.config(home), lambda j: j.update(progress=[250, 872], location='epubcfi(/6/92!/4/2,/2,/8/2/1:0)'))
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/rows.js'}) as a:
            def rows(name):
                a.settle(need=0, quiet=2); a.shot(name); wide, high, top, end, all_ = json.loads(re.findall(r'log: ROWS (.*)', a.log())[-1]); self.px = (S.W / wide, S.H / high)
                return top, min(end, high), all_, [r for r in all_ if r[2] >= top - 1 and r[3] <= min(end, high) + 1]   # those whose words are all in view
            a.settle(need=3, quiet=4); a.do(a.tap, *S.at(810, 1080)); a.do(a.tap, *CONTENTS); top, end, all_, page = rows('contents-1')
            one = min(b - t for t, b, *_ in all_); self.assertLess(one, 35); self.assertGreater(one, 28, 'too low for a finger')
            for t, b, wt, wb, name, _ in all_: self.assertGreaterEqual(wt, t, name); self.assertLessEqual(wb, b, name)
            here = [i for i, r in enumerate(page) if r[5] == 'page']; self.assertEqual(len(here), 1, 'the current chapter is not in view'); self.assertIn('Chapter 40', page[here[0]][4])
            self.assertTrue(len(page) * .2 < here[0] < len(page) * .8, f'row {here[0]} of {len(page)}')
            x = S.W * .16 if S.W > S.H * .7 else S.W * .5
            number = lambda r: int(re.match(r'Chapter (\d+)', r[4])[1])
            for n in (2, 3):
                last = number(page[-1]); a.drag(x, (top + (end - top) * .8) * self.px[1], x, (top + (end - top) * .3) * self.px[1], source=S.PEN if n == 3 else S.TOUCH); top, end, all_, page = rows(f'contents-{n}')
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
