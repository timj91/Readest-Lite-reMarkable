"""Reading features on the tablet's screen, and that they are kept."""
import json, time, unittest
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
            img = a.shot('five-colours'); ink = (plain < 30).all(axis=2); self.assertGreater((img[ink] < 60).mean(), .99, 'text under a highlight is no longer black'); time.sleep(3); self.assertLess(a.term(), 2)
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
            a.settle(need=3, quiet=5); self.assertGreater(hue(a.shot(), 'green'), S.area(8000)); self.assertLess(a.term(), 2)
        self.assertEqual([n['color'] for n in notes(d)], ['#17c138'])

    def test_without_colour_mode_highlights_are_black_and_white(self):
        with S.AppLoad(F.moby('bw', isColorEink=False), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); img = a.do(a.drag, *S.line(a.shot(), 700), hold=1.2)
            self.assertIsNone(S.find(img, SWATCH['green'])); self.assertEqual(S.tinted(img)[0], 0)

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
