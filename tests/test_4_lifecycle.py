"""Starting, closing, and what happens when things go wrong around the app."""
import glob, json, os, random, shutil, signal, subprocess, time, unittest
import standin as S, fixtures as F
from test_3_reader import highlight, notes

class Starting(unittest.TestCase):
    def ends(self, **k):
        with S.AppLoad(F.moby('fails'), **k) as a:
            t = time.time()
            try: a.app.wait(15)
            except subprocess.TimeoutExpired: self.fail('still running with nothing on the screen: ' + a.log()[-300:])
            self.assertIn('no AppLoad window', a.log()); return time.time() - t

    def test_not_started_by_appload(self): self.ends(serve=False, key=False)
    def test_appload_is_gone(self): self.ends(serve=False)
    def test_a_window_number_that_is_not_one(self): self.ends(key='abc')
    def test_appload_refuses(self): self.ends(answer='refuse')
    def test_appload_gives_too_little_memory(self): self.ends(answer='small')

    def test_ten_starts_leave_nothing_behind(self):
        d = F.moby('ten'); size = []
        for i in range(10):
            with S.AppLoad(d) as a: a.settle(need=1, quiet=.5); a.term(); size.append(len(glob.glob(d + '/tmp/*')))
            self.assertEqual(subprocess.run(['pgrep', '-g', str(a.app.pid)], capture_output=True).stdout, b'')
        self.assertLessEqual(size[-1], size[1], 'temporary files pile up'); self.assertEqual(glob.glob('/dev/shm/qtfb_*' ) and [p for p in glob.glob('/dev/shm/qtfb_*') if p == a.path], [])

class Closing(unittest.TestCase):
    def wiped(self, a, end):
        """Ends the app; what it showed must be off the e-ink before its window goes: white, a full refresh, and time for both."""
        a.settle(need=3, quiet=3); self.assertGreater((a.shot() < 255).mean(), .01); end(); code = a.app.wait(8); t = time.time(); time.sleep(.2)
        self.assertEqual([m[0::2] for m in a.messages], [(6, True)]); _, asked, _ = a.messages[0]
        self.assertGreater(asked - a.updates[-1][0], .3, 'the refresh comes before the white does'); self.assertGreater(t - asked, 1, 'the window goes before the refresh is done'); return code

    def test_nothing_stays_on_the_screen(self):
        with S.AppLoad(F.fresh('16', 'wiped')) as a: self.assertEqual(self.wiped(a, lambda: a.tap(*S.place((1564, 44), (890, 58), (1348, 44)))), 0)

    def test_nothing_stays_on_the_screen_after_a_crash(self):
        with S.AppLoad(F.fresh('16', 'wiped-crash')) as a: self.assertNotEqual(self.wiped(a, lambda: os.kill(a.app.pid, signal.SIGSEGV)), 0)

    def test_the_x_button(self):
        with S.AppLoad(F.moby('x')) as a:
            a.settle(need=3, quiet=3); a.tap(*S.place((1564, 44), (890, 58), (1348, 44))); self.assertEqual(a.app.wait(8), 0)

    def test_the_tablets_interface_goes_away(self):
        """xochitl, which AppLoad lives in, crashes or restarts: the app must not run on unseen."""
        with S.AppLoad(F.moby('window'), [F.MOBY]) as a:
            a.settle(need=3, quiet=3); a.conn.shutdown(2); self.assertEqual(a.app.wait(8), 0)

    def test_killed_in_the_middle_of_things(self):
        d = F.moby('killed', isColorEink=True); random.seed(4)
        for i in range(6):
            with S.AppLoad(d, [F.MOBY]) as a:
                a.settle(need=3, quiet=2); a.drag(*S.line(a.shot(), 600 + i * 90), hold=1.2); time.sleep(1.5)
                p = S.find(a.shot(), (0xac, 0xff, 0x85)); p and a.tap(*p); a.tap(*S.at(1400, 2000)); time.sleep(random.random() * 1.5)
                os.killpg(a.app.pid, signal.SIGKILL); a.app.wait()
            self.assertEqual([b['title'] for b in S.library(d)], ['Moby-Dick']); json.load(open(S.config(d))); json.load(open(S.settings_path(d)))
        with S.AppLoad(d, [F.MOBY]) as a: a.settle(need=3, quiet=3)

class Trouble(unittest.TestCase):
    def test_the_tablet_sleeps_and_wakes(self):
        with S.AppLoad(F.moby('sleep'), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); one = a.shot(); os.killpg(a.app.pid, signal.SIGSTOP); time.sleep(8); os.killpg(a.app.pid, signal.SIGCONT); time.sleep(4)
            self.assertEqual(S.changed(a.shot(), one), 0); self.assertGreater(S.changed(one, a.do(a.tap, *S.at(1400, 1100))), .03)

    def test_damaged_settings_and_library_files(self):
        for f in (S.settings_path, lambda d: S.books_dir(d) + '/library.json', S.config):
            d = F.moby('damaged'); p = f(d); shutil.copy(p, p + '.bak'); open(p, 'w').write('{"half a')
            with S.AppLoad(d, [F.MOBY]) as a: a.settle(need=3, quiet=3); time.sleep(2); a.term()
            self.assertEqual([b['title'] for b in S.library(d) if not b.get('deletedAt')], ['Moby-Dick'], p)

    def test_a_full_disk(self):
        d = F.moby('full', isColorEink=True); m = '/tmp/full'; os.makedirs(m)
        n = sum(os.path.getsize(p) for p in glob.glob(d + '/**', recursive=True, include_hidden=True) if os.path.isfile(p)) // 1024 + 3000
        subprocess.run(['mount', '-t', 'tmpfs', '-o', f'size={n}k', 'tmpfs', m], check=True); shutil.copytree(d, m + '/d', dirs_exist_ok=True); d = m + '/d'
        with S.AppLoad(d, [F.MOBY]) as a:
            a.settle(need=3, quiet=4); highlight(a, 700, 'green'); time.sleep(3)
            with open(m + '/fill', 'wb') as f:
                try:
                    while True: f.write(b'x' * 4096); f.flush()
                except OSError: pass
            highlight(a, 1100, 'blue'); a.do(a.tap, *S.at(1400, 1100)); time.sleep(3); a.term()
        os.unlink(m + '/fill')
        self.assertEqual([b['title'] for b in S.library(d)], ['Moby-Dick']); self.assertIn('green', [n['color'] for n in notes(d)])
        with S.AppLoad(d, [F.MOBY]) as a: a.settle(need=3, quiet=4); highlight(a, S.place(1500, 1500, 1250), 'red'); time.sleep(3); a.term()
        self.assertIn('red', [n['color'] for n in notes(d)])
