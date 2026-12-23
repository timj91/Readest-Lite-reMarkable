"""What reaches the screen, and what it costs in e-ink refreshes."""
import os, subprocess, time, unittest
import numpy as np
from PIL import Image
import standin as S, fixtures as F

class Screen(unittest.TestCase):
    def test_same_picture_as_the_x11_window(self):
        """Pixel for pixel what Lite's existing X11 output draws, on a page with a colour cover."""
        d = F.fresh('16', 'x11a')
        with S.AppLoad(d) as a: a.settle(need=5, quiet=5); mine = a.shot('library'); a.term()
        x = subprocess.Popen(['Xvfb', ':17', '-screen', '0', f'{S.W}x{S.H}x24', '-nolisten', 'tcp'], stderr=subprocess.DEVNULL); time.sleep(1.5)
        try:
            e = {'PATH': os.environ['PATH'], 'HOME': d, 'TMPDIR': d + '/tmp', 'DISPLAY': ':17', 'QEMU_CPU': S.MODEL.cpu, 'BLITZ_TAURI_WINDOW': '1',
                 'BLITZ_TAURI_SIZE': f'{S.W}x{S.H}', 'BLITZ_TAURI_SCALE': str(S.MODEL.scale), 'BLITZ_FONTS': S.APP + '/fonts', 'READEST_LITE_EINK': '1', 'READEST_LITE_DEVICE': 'reMarkable'}
            p = subprocess.Popen([S.QEMU, S.APP + '/readest-lite'], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(14); f = S.OUT + '/library-x11.png'
            subprocess.run(['import', '-window', 'root', f], env={**os.environ, 'DISPLAY': ':17'}, check=True); p.kill(); p.wait()
        finally: x.kill(); x.wait()
        theirs = np.array(Image.open(f).convert('RGB'))
        self.assertGreater(S.tinted(mine)[0], S.area(100000), 'no colour on the page')
        self.assertEqual(S.changed(mine, theirs), 0)

    def test_every_pixel_is_opaque(self):
        with S.AppLoad(F.moby('opaque'), [F.MOBY]) as a:
            a.settle(need=3, quiet=3); self.assertTrue((a.shm[:, :, 3] == 255).all())

    def test_an_open_page_at_rest_refreshes_nothing(self):
        with S.AppLoad(F.moby('rest'), [F.MOBY]) as a:
            a.settle(need=3, quiet=5); n = len(a.updates); time.sleep(20)
            self.assertEqual(a.updates[n:], [], 'the e-ink screen would refresh on its own')

    def test_a_page_turn_costs_few_refreshes(self):
        with S.AppLoad(F.moby('cost'), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); big = []
            for _ in range(5):
                n = len(a.updates); a.do(a.tap, *S.at(1400, 1100))
                big.append(sum(w * h > S.W * S.H * .5 for _, x, y, w, h in a.updates[n:]))
            self.note = f'near-full refreshes per turn: {big}'; self.assertLessEqual(max(big), 2)

    def test_refresh_mode_is_asked_for_and_a_wrong_name_is_not(self):
        for name, want in (('content', [(5, 3)]), ('nonsense', [])):
            with S.AppLoad(F.moby('mode'), env={'BLITZ_TAURI_QTFB_REFRESH': name}) as a:
                a.settle(need=2); self.assertEqual(a.messages, want)

    def test_a_rotated_tablet_still_gets_a_picture(self):
        with S.AppLoad(F.moby('rotated'), rotation=2) as a: a.settle(need=2)

# Lines of text that start on the screen, each with a word past one edge, which changes colour alone.
OFF = """(() => { if (window !== window.top) return; let n = 0;
  const make = (at, html) => { const e = document.createElement('div'); e.style.cssText = 'position:fixed;white-space:nowrap;font-size:20px;line-height:30px;' + at; e.innerHTML = html; document.body.appendChild(e); return e.querySelector('b'); };
  const on = ' on the screen and then on past its edge, further and further ';
  setTimeout(() => {
    const w = innerWidth, h = innerHeight;
    const off = [make(`left:${w - 100}px;top:100px`, on + '<b>off</b>'), make('left:-150px;top:200px', '<b>off</b>' + on), make(`left:100px;top:${h - 20}px`, 'on<br><b>off</b>'), make('left:100px;top:-40px', '<b>off</b><br>on')];
    setInterval(() => { const b = off[(n >> 1) % 4]; b.style.color = n++ % 2 ? 'black' : 'gray'; console.log('off an edge ' + n); }, 500);
  }, 6000); })();"""

class PastTheEdge(unittest.TestCase):
    def test_a_change_past_an_edge_of_the_screen(self):
        """What changes on the next page while it is out of sight: 0.1.5 ended there, with a book on a Paper Pro."""
        with open('/tmp/off.js', 'w') as f: f.write(OFF)
        with S.AppLoad(F.moby('past-the-edge'), [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/off.js'}) as a:
            t = time.time()
            while 'off an edge 16' not in a.log() and time.time() - t < 60:
                self.assertIsNone(a.app.poll(), a.log()[-300:]); time.sleep(.2)
            self.assertIn('off an edge 16', a.log()); a.check(); time.sleep(1); self.assertIsNone(a.app.poll()); self.assertLess(a.term(), 5)
