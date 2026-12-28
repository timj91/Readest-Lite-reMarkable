"""Readest Cloud sync, against a local server that runs Readest's own sync route. "The Mac" is a
second copy of the app with its own data folder, signed in to the same account."""
import hashlib, json, os, shutil, time, unittest
import standin as S, fixtures as F
from cloud import Cloud
from test_3_reader import SWATCH, highlight, hue, notes

FWD = S.at(1400, 1100); HASH = lambda d: next(b['hash'] for b in S.library(d) if b['title'] == 'Moby-Dick')
live = lambda c: sorted(n['color'] for n in c.rows('book_notes') if not n.get('deleted_at'))
place = lambda d: json.load(open(S.config(d)))['progress'][0]
def server_place(c):
    p = c.rows('book_configs')[0]['progress']; return (json.loads(p) if isinstance(p, str) else p)[0]

class Sync(unittest.TestCase):
    def setUp(self):
        n = self.id().split('.')[-1][:24]; self.c = Cloud(n); self.addCleanup(self.c.__exit__)
        self.tablet, self.mac = F.moby(n + '-tablet', isColorEink=True), F.moby(n + '-mac', isColorEink=True)

    def run_on(self, d, *does, settle=5, after=5):
        """Opens the book on a device, does things, closes it as AppLoad would; returns the last picture."""
        with S.AppLoad(d, [F.MOBY], env=self.c.env()) as a:
            a.settle(need=3, quiet=settle)
            for f in does: f(a)
            time.sleep(after); a.settle(need=0, quiet=1); img = a.shot(); a.term(); return img

    def turn(self, n=1): return lambda a: [a.do(a.tap, *FWD) for _ in range(n)]
    def mark(self, y, colour): return lambda a: highlight(a, y, colour)

    def test_highlights_go_both_ways(self):
        self.run_on(self.tablet, self.mark(700, 'green')); self.c.wait(lambda c: live(c) == ['green'])
        r = self.c.rows('book_notes')[0]; mine = notes(self.tablet)[0]; self.assertEqual((r['text'], r['cfi'], r['style']), (mine['text'], mine['cfi'], 'highlight'))
        img = self.run_on(self.mac, self.mark(1100, 'violet')); self.assertGreater(hue(img, 'green'), S.area(8000), "the tablet's highlight isn't on the Mac")
        img = self.run_on(self.tablet); self.assertGreater(hue(img, 'violet'), S.area(8000), "the Mac's highlight isn't on the tablet"); self.assertGreater(hue(img, 'green'), S.area(8000))
        self.assertEqual(sorted(n['color'] for n in notes(self.tablet)), ['green', 'violet'])

    def test_the_place_goes_both_ways(self):
        self.run_on(self.tablet, self.turn(3)); far = place(self.tablet); self.assertGreater(far, 22); self.c.wait(lambda c: server_place(c) == far)
        self.run_on(self.mac); self.assertEqual(place(self.mac), far, "the Mac didn't follow the tablet")
        self.run_on(self.mac, self.turn(2)); on = place(self.mac); self.assertGreater(on, far); self.run_on(self.tablet); self.assertEqual(place(self.tablet), on, "the tablet didn't follow the Mac")

    def test_a_deleted_highlight_goes_everywhere(self):
        self.run_on(self.tablet, self.mark(700, 'green')); self.run_on(self.mac); self.assertEqual(len(notes(self.mac)), 1)
        n = json.load(open(S.config(self.mac)))['booknotes'][0]; now = int(time.time() * 1000)
        self.c.push(notes=[{**n, 'bookHash': HASH(self.mac), 'metaHash': S.library(self.mac)[0]['metaHash'], 'updatedAt': now, 'deletedAt': now}])
        img = self.run_on(self.tablet); self.assertEqual(notes(self.tablet), []); self.assertLess(hue(img, 'green'), 200)

    def test_a_drawing_from_another_device_stays_as_it_is(self):
        """0.1.9 leaves out Instant Draw. A tap where the ink is turns the page, a highlight goes in with the pen, and the drawing stays, here and on the server."""
        ink = [dict(id='stroke-1', color='#1a1a1a', width=.006, anchor=F.CH1, points=[[.2, .4, .5], [.5, .5, .6], [.8, .5, .5]])]; now = int(time.time() * 1000)
        self.run_on(self.tablet); book = dict(bookHash=HASH(self.tablet), metaHash=S.library(self.tablet)[0]['metaHash'])
        self.c.push(notes=[dict(id='ink0001', type='ink', cfi=F.CH1, text='', note='', ink=ink, createdAt=now, updatedAt=now, **book)])
        drawn = lambda d: [(n['id'], n['ink'], n['updatedAt'], n.get('deletedAt')) for n in json.load(open(S.config(d))).get('booknotes') or [] if n['type'] == 'ink']
        there = lambda: [(r['id'], r['ink'], r.get('deleted_at')) for r in self.c.rows('book_notes') if r['type'] == 'ink']; self.assertEqual(len(there()), 1); was = there()
        self.run_on(self.tablet); self.assertEqual([d[:2] for d in drawn(self.tablet)], [('ink0001', ink)], 'the drawing did not come over'); kept = drawn(self.tablet)
        def pen(a): a.do(a.tap, *at) if (at := S.find(a.do(a.drag, *S.line(a.shot(), 700), hold=1.2, source=S.PEN), SWATCH['green'])) else self.fail('no colour swatches')
        self.run_on(self.tablet, pen, *[self.turn()] * 3); self.assertGreater(place(self.tablet), 24)
        self.assertEqual(drawn(self.tablet), kept); self.assertEqual(there(), was); self.assertEqual([n['color'] for n in notes(self.tablet) if n['type'] == 'annotation'], ['green'])
        self.c.wait(lambda c: [r['color'] for r in c.rows('book_notes') if r['type'] == 'annotation'] == ['green'])

    def test_offline_and_back(self):
        env = self.c.env(); self.c.mode('down')
        with S.AppLoad(self.tablet, [F.MOBY], env=env) as a:
            a.settle(need=3, quiet=5); highlight(a, 700, 'blue'); a.do(a.tap, *FWD); time.sleep(4); self.assertEqual(self.c.rows('book_notes'), [])
            self.c.mode('ok'); a.do(a.tap, *FWD); time.sleep(6); a.do(a.tap, *FWD); time.sleep(6); a.term()
        self.note = 'pushed ' + ('in the same session' if live(self.c) else 'at the next start') + ' once back online'
        if not live(self.c): self.run_on(self.tablet)
        self.assertEqual(live(self.c), ['blue']); self.assertEqual(server_place(self.c), place(self.tablet))

    def test_both_change_things_offline(self):
        self.run_on(self.tablet, after=3); self.run_on(self.mac, after=3); env = self.c.env(); self.c.mode('down')
        for d, y, colour, turns in ((self.tablet, 700, 'green', 1), (self.mac, 1100, 'red', 3)):
            with S.AppLoad(d, [F.MOBY], env=env) as a: a.settle(need=3, quiet=5); highlight(a, y, colour); self.turn(turns)(a); time.sleep(3); a.term()
        self.c.mode('ok'); latest = place(self.mac)   # the Mac read last
        self.run_on(self.tablet); self.run_on(self.mac); self.run_on(self.tablet); self.run_on(self.mac)
        self.assertEqual(live(self.c), ['green', 'red'], 'a highlight was lost')
        for d in (self.tablet, self.mac): self.assertEqual(sorted(n['color'] for n in notes(d)), ['green', 'red'])
        self.assertEqual({place(self.tablet), place(self.mac), server_place(self.c)}, {latest}, 'the devices disagree on the place')

    def test_the_same_highlight_recoloured_on_both(self):
        self.run_on(self.tablet, self.mark(700, 'green')); self.run_on(self.mac)
        base = json.load(open(S.config(self.mac)))['booknotes'][0]; t = int(time.time() * 1000)
        for d, colour, at in ((self.tablet, 'red', t + 1000), (self.mac, 'blue', t + 2000)):
            S.edit(S.config(d), lambda j: j['booknotes'][0].update(color=colour, updatedAt=at)); S.edit(S.config(d), lambda j: j.update(updatedAt=at))
            self.c.push(notes=[{**base, 'color': colour, 'updatedAt': at, 'bookHash': HASH(d), 'metaHash': S.library(d)[0]['metaHash']}])
        self.run_on(self.tablet); self.run_on(self.mac)
        self.assertEqual(live(self.c), ['blue'], 'the later change should win')
        self.assertEqual([[n['color'] for n in notes(d)] for d in (self.tablet, self.mac)], [['blue'], ['blue']])

    def test_a_failing_or_silent_server_never_stops_the_reading(self):
        for mode in ('error', 'slow'):
            env = self.c.env(); self.c.mode(mode)
            with S.AppLoad(self.tablet, [F.MOBY], env=env) as a:
                a.settle(need=3, quiet=4); t = time.time(); one = a.shot(); two = a.do(a.tap, *FWD); self.assertGreater(S.changed(one, two), .02); self.assertLess(a.updates[-1][0] - t, 8, mode)
                highlight(a, 900, 'yellow' if mode == 'error' else 'red'); time.sleep(3)
                a.term(5 if mode == 'error' else 25)   # closing tries to send for up to 15 s; the window is gone by then
            self.c.mode('ok')
        self.assertEqual(sorted(n['color'] for n in notes(self.tablet)), ['red', 'yellow']); self.run_on(self.tablet); self.c.wait(lambda c: live(c) == ['red', 'yellow'])

class Library(unittest.TestCase):
    def setUp(self):
        self.c = Cloud(self.id().split('.')[-1][:24]); self.addCleanup(self.c.__exit__)

    def test_a_book_from_the_mac_downloads_and_opens(self):
        mac = F.moby('dl-mac'); b = S.library(mac)[0]; h = b['hash']; now = int(time.time() * 1000); u = '11111111-1111-4111-8111-111111111111'
        import urllib.request
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for name, p in ((f'{h}.epub', F.MOBY), ('cover.png', f'{S.books_dir(mac)}/{h}/cover.png')):
            op.open(urllib.request.Request(f'http://127.0.0.1:{self.c.PORT}/_test/file?key={u}/Readest/Books/{h}/{name}', data=open(p, 'rb').read()))
        self.c.push(books=[{**b, 'uploadedAt': now, 'updatedAt': now}])
        d = F.fresh(None, 'dl-tablet')
        with S.AppLoad(d, env=self.c.env()) as a:
            a.settle(need=3, quiet=6); time.sleep(3); a.shot('synced-library'); self.assertEqual([x['title'] for x in S.library(d)], ['Moby-Dick'])
            a.tap(*S.at(150, 250)); a.settle(need=2, quiet=6, timeout=45); time.sleep(3); a.shot('synced-book'); a.term()
        import glob
        self.assertEqual([os.path.getsize(p) for p in glob.glob(f'{S.books_dir(d)}/{h}/*.epub')], [os.path.getsize(F.MOBY)])

    def big(self, name):
        lib = S.library(F.seeded(461))
        for i in range(0, 461, 100): self.c.push(books=[{**b, 'uploadedAt': b['createdAt']} for b in lib[i:i + 100]])
        self.c.backdate(); self.before = self.rows(); self.assertEqual(len(self.before), 461); return F.fresh(None, name)

    def rows(self): return {r['book_hash']: r for r in self.c.rows('books')}
    def listed(self, d): return len([b for b in S.library(d) if not b.get('deletedAt')]) if os.path.exists(S.books_dir(d) + '/library.json') else 0

    def until(self, d, n, timeout):
        """Runs the app until n books are listed; returns the seconds it took."""
        with S.AppLoad(d, env=self.c.env()) as a:
            t = time.time()
            while self.listed(d) < n:
                self.assertLess(time.time() - t, timeout, f'{self.listed(d)} books listed'); self.assertIsNone(a.app.poll()); time.sleep(1)
            took = time.time() - t; time.sleep(4); a.check(); a.shot(f'synced-{n}'); a.term(); return took

    def test_signing_in_an_empty_tablet_leaves_a_461_book_library_whole(self):
        """The one that matters most before the real account: nothing is deleted or changed."""
        d = self.big('empty-tablet'); self.note = f'all listed after {self.until(d, 461, 900):.0f} s (emulated, no covers on the server)'
        self.until(d, 461, 60); self.assertEqual(self.rows(), self.before)
        self.assertEqual([l for l in self.c.state()['log'] if 'DELETE' in l or 'storage/delete' in l or 'purge' in l], [])

    def test_closing_during_the_first_listing_loses_no_books(self):
        d = self.big('cut-short'); self.until(d, 20, 120); n = self.listed(d); self.assertLess(n, 461, 'closed too late to test it')
        self.until(d, 461, 900); self.note = f'closed at {n} books, all 461 there after the next start'; self.assertEqual(self.rows(), self.before)
