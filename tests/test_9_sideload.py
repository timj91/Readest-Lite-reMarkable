"""library-to-tablet.py: a whole library copied from the Mac's Readest, and then signing in."""
import json, os, shutil, subprocess, sys, time, unittest
import standin as S, fixtures as F
from cloud import Cloud
from test_3_reader import SWATCH, highlight, hue, notes
SCRIPT = os.environ.get('LITE_LIBRARY') or next(p for p in (f'{S.HERE}/../scripts/library-to-tablet.py', f'{S.HERE}/library-to-tablet.py') if os.path.exists(p))
TABLET = '/home/root/readest-lite'

class Sideload(unittest.TestCase):
    def setUp(self):
        subprocess.run(['mount', '-t', 'tmpfs', 'tmpfs', '/home'], check=True); os.makedirs('/home/root/xovi/exthome/appload/readest-lite')
        open('/home/root/xovi/exthome/appload/readest-lite/run.sh', 'w').close(); os.makedirs('/tmp/bin')
        subprocess.run(['busybox', '--install', '-s', '/tmp/bin'], check=True)   # the tablet's own small tools
        open('/tmp/ssh', 'w').write('#!/bin/sh\nshift\nPATH=/tmp/bin exec /tmp/bin/sh -c "$*"\n'); os.chmod('/tmp/ssh', 0o755)
        self.c = Cloud(self.id().split('.')[-1][:24]); self.addCleanup(self.c.__exit__); self.mac = F.moby('mac', isColorEink=True)

    def copy(self, *a, answer='y\n'):
        r = subprocess.run([sys.executable, SCRIPT, '--from', S.books_dir(self.mac), *a], input=answer, capture_output=True, text=True, env={**os.environ, 'LIBRARY_SSH': '/tmp/ssh'})
        return r.returncode, r.stdout + r.stderr

    def full(self, d): return {p: open(os.path.join(r, f), 'rb').read() for r, _, fs in os.walk(d) for f in fs for p in [os.path.relpath(os.path.join(r, f), d)]}

    def test_461_books_and_highlights_arrive_and_signing_in_downloads_nothing(self):
        with S.AppLoad(self.mac, [F.MOBY], env=self.c.env()) as a:
            a.settle(need=3, quiet=5); highlight(a, 700, 'green'); a.do(a.tap, *S.at(1400, 1100)); a.do(a.tap, *S.at(200, 1100)); time.sleep(5); a.term()
        self.assertEqual(len(notes(self.mac)), 1); B = S.books_dir(self.mac); lib = S.library(self.mac); moby = lib[0]; more = S.library(F.seeded(461)); src = S.books_dir(F.seeded(461))
        for b in more: shutil.copytree(f"{src}/{b['hash']}", f"{B}/{b['hash']}")
        # as Readest on a Mac has them: one book read where it lies, one with odd letters, one only in the cloud, one PDF, one deleted
        shutil.move(next(f"{B}/{moby['hash']}/{f}" for f in os.listdir(f"{B}/{moby['hash']}") if f.endswith('.epub')), '/tmp/On my disk.epub'); moby.update(filePath='/tmp/On my disk.epub', altFilePaths=['/tmp/copy.epub'])
        odd, cloud, pdf, gone = more[1], more[2], more[3], more[4]; name = 'Ré: naïve “quotes” / 百年孤独?'; old = f"{B}/{odd['hash']}/{odd['title']}.epub"
        os.rename(old, f"{B}/{odd['hash']}/" + 'Ré_ naïve “quotes” _ 百年孤独_.epub'); odd.update(title=name, sourceTitle=name)
        os.unlink(f"{B}/{cloud['hash']}/{cloud['title']}.epub"); cloud['downloadedAt'] = None; pdf['format'] = 'PDF'; os.rename(f"{B}/{pdf['hash']}/{pdf['title']}.epub", f"{B}/{pdf['hash']}/{pdf['title']}.pdf"); gone['deletedAt'] = gone['updatedAt'] + 1
        S.edit(f"{B}/{odd['hash']}/config.json", lambda j: j.update(viewSettings={'defaultFontSize': 31, 'proofreadRules': [{'id': 'r', 'scope': 'book'}]}))
        now = int(time.time() * 1000); lib = [{**b, 'uploadedAt': b['createdAt'], 'syncedAt': now} for b in [moby, *more]]; json.dump(lib, open(f'{B}/library.json', 'w'))
        for i in range(0, 462, 100): self.c.push(books=[{k: v for k, v in b.items() if k not in ('filePath', 'altFilePaths')} for b in lib[i:i + 100]])
        self.c.backdate(); before = {r['book_hash']: r for r in self.c.rows('books')}; mac = self.full(self.mac)
        # what a tablet that was tested first has
        os.makedirs(TABLET + '/Import'); open(TABLET + '/Import/mine.epub', 'w').write('x'); open(TABLET + '/flight-sign', 'w').write('s'); open(TABLET + '/old', 'w').close()

        code, said = self.copy('--check'); self.assertEqual(code, 0, said); self.assertIn('459 books to copy', said); self.assertIn('1 highlights', said); self.assertIn('Nothing was copied', said)
        code, said = self.copy('move', answer='n\n'); self.assertEqual((code, os.path.exists(TABLET + '/old')), (0, True)); self.assertFalse(os.path.exists(TABLET + '.new'))
        code, said = self.copy('move'); self.assertEqual(code, 0, said); self.assertEqual(self.full(self.mac), mac, 'it changed something on the Mac')
        aside = [d for d in os.listdir('/home/root') if d.startswith('readest-lite.before-')]; self.assertEqual(len(aside), 1); self.assertTrue(os.path.exists(f'/home/root/{aside[0]}/old'))
        self.assertTrue(os.path.exists(TABLET + '/Import/mine.epub') and os.path.exists(TABLET + '/flight-sign')); self.assertFalse(os.path.exists(TABLET + '/old'))
        there = {b['hash']: b for b in S.library(TABLET)}; self.assertEqual(len(there), 462); self.assertNotIn('filePath', there[moby['hash']])
        self.assertEqual(json.load(open(f"{S.books_dir(TABLET)}/{odd['hash']}/config.json"))['viewSettings'], {'proofreadRules': [{'id': 'r', 'scope': 'book'}]})
        self.assertEqual([there[b['hash']]['downloadedAt'] for b in (cloud, pdf)], [None, None])

        env = self.c.env(); mark = len(self.c.state()['log'])
        if S.SMALL: os.makedirs(os.path.dirname(S.settings_path(TABLET)), exist_ok=True); json.dump({'globalViewSettings': {'isEink': True, 'isColorEink': True, 'stablePageNumbers': False}, 'telemetryEnabled': False}, open(S.settings_path(TABLET), 'w'))   # its own setting draws highlights in black, which the checks below can't tell from text
        with S.AppLoad(TABLET, env=env) as a:
            t = time.time(); a.settle(need=3, quiet=6, timeout=90); time.sleep(20); a.shot('sideload-shelf')
            log = self.c.state()['log'][mark:]; self.assertTrue([l for l in log if 'type=books' in l], 'it never synced')
            self.assertEqual([l for l in log if '/files/' in l or 'storage/download' in l], [], 'it downloaded something')
            self.assertEqual({r['book_hash']: r for r in self.c.rows('books')}, before, 'signing in changed the account'); self.assertEqual(len(S.library(TABLET)), 462)
            a.tap(*S.at(150, 250)); a.settle(need=2, quiet=6, timeout=60); time.sleep(5); img = a.shot('sideload-book'); self.assertGreater(hue(img, 'green'), S.area(8000), "the Mac's highlight isn't there")
            img[:, :int(S.W * .32)] = 255   # wide screens open a book from the shelf with its contents beside it
            a.do(a.tap, *S.find(a.do(a.drag, *S.line(img, 1300, 700, 1300), hold=1.2), SWATCH['violet'])); time.sleep(6); a.term()
        self.c.wait(lambda c: sorted(n['color'] for n in c.rows('book_notes') if not n.get('deleted_at')) == ['green', 'violet'])
        self.assertEqual([l for l in self.c.state()['log'][mark:] if '/files/' in l or 'storage/download' in l or 'delete' in l.lower()], [])

    def test_it_stops_before_it_can_do_harm(self):
        ran = []
        def why(change, *a):
            undo = change(); code, said = self.copy(*(a or ('move',))); undo and undo(); self.assertNotEqual(code, 0, said); self.assertFalse(os.path.exists(TABLET), 'it left something on the tablet'); return said
        def broken(): shutil.copy('/tmp/ssh', '/tmp/ok'); open('/tmp/ssh', 'w').write('#!/bin/sh\nexit 255\n'); return lambda: shutil.copy('/tmp/ok', '/tmp/ssh')
        self.assertIn("couldn't reach the tablet", why(broken))
        def cut(): shutil.copy('/tmp/ssh', '/tmp/ok'); open('/tmp/ssh', 'w').write('#!/bin/sh\ncase "$*" in *tar*) exec head -c 200000 > /dev/null; exit 1;; esac\nexec /tmp/ok "$@"\n'); return lambda: shutil.copy('/tmp/ok', '/tmp/ssh')
        self.assertIn('as it was', why(cut))
        def bad(): shutil.copy('/tmp/ssh', '/tmp/ok'); open('/tmp/ssh', 'w').write('#!/bin/sh\n/tmp/ok "$@"; r=$?\ncase "$*" in *"tar -x"*) for f in /home/root/readest-lite.new/.local/share/*/Readest/Books/*/cover.png; do echo x >> "$f"; done;; esac\nexit $r\n'); return lambda: shutil.copy('/tmp/ok', '/tmp/ssh')
        self.assertIn("didn't arrive whole", why(bad))
        gone = '/home/root/xovi/exthome/appload/readest-lite/run.sh'
        def none(): os.unlink(gone); return lambda: open(gone, 'w').close()
        self.assertIn("isn't installed", why(none)); self.assertIn('no Readest library', why(lambda: None, 'move', '--from', '/tmp/nowhere'))
        os.makedirs('/tmp/x/readest-lite'); shutil.copy('/bin/sleep', '/tmp/x/readest-lite/readest-lite')
        def runs(): p = subprocess.Popen(['/tmp/x/readest-lite/readest-lite', '60']); return p.kill
        self.assertIn('is open on the tablet', why(runs))
