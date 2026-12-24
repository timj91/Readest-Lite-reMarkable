"""The Settings pages: they scroll, and their scrollbar stays on the screen, and they use its height."""
import json, re, time, unittest
import numpy as np
import standin as S, fixtures as F
from test_9_wifi import BAR, MENU
SETTINGS = S.place((.698, .397), (.59, .604), (.652, .458))

def panel(img):
    """Top and bottom of the Settings panel: how far its left and right edges, two long dark lines, reach."""
    dark = img.astype(int).max(axis=2) < 110; best = (0, 0, 0)
    for x in np.where(dark.sum(axis=0) > S.H * .3)[0]:
        e = np.where(np.diff(np.r_[0, dark[:, x], 0]))[0]; n = e[1::2] - e[::2]; i = int(n.argmax()); best = max(best, (int(n[i]), int(e[2 * i]), int(e[2 * i + 1])))
    return best[1:]

def bar(img):
    """Top and bottom of the scrollbar's handle: the one long, narrow stretch of its gray."""
    a = img.astype(int); g = (abs(a - a[..., :1]).max(axis=2) < 3) & (a[..., 0] > 100) & (a[..., 0] < 200)
    best = (0, 0, 0)
    for x in np.where(g.sum(axis=0) > S.H * .1)[0]:
        e = np.where(np.diff(np.r_[0, g[:, x], 0]))[0]; n = e[1::2] - e[::2]; i = int(n.argmax()); best = max(best, (int(n[i]), int(e[2 * i]), int(e[2 * i + 1])))
    return best[1:] if best[0] > S.H * .1 else None

WALK = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1;
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e));
  while (!page()) await wait(300);
  for (let i = 0; i < all('.dialog-tabs button').length; i++) {
    all('.dialog-tabs button')[i].click(); await wait(1500); const rows = [], out = [], cut = [];
    for (const list of all('.divide-y', page())) for (const row of [...list.children].filter(seen)) {
      const r = box(row); if (!row.querySelector('.divide-y, textarea, .grid')) rows.push(Math.round(r.height));
      for (const e of all('*', row)) if (seen(e) && !e.closest('svg, option, .dropdown-content') && (box(e).top < r.top - 1 || box(e).bottom > r.bottom + 1)) out.push(row.textContent.slice(0, 30)); }
    for (const e of all('.divide-y *', page())) { if (!seen(e) || e.closest('svg, select, .dropdown-content, .sr-only') || !/hidden|clip/.test(getComputedStyle(e).overflowX) || e.querySelector('*')) continue;
      const g = document.createRange(); g.selectNodeContents(e); const r = box(e); if ([...g.getClientRects()].some((b) => b.right > r.right + 1.5 || b.bottom > r.bottom + 3)) cut.push(e.textContent); }
    console.log('PAGE ' + JSON.stringify([page().getAttribute('aria-label'), rows, out, cut])); }
  all('.dialog-tabs button')[1].click(); await wait(1500);
  const state = () => all('.divide-y input[type=checkbox]', page()).map((e) => +e.checked).join(''), spots = all('.divide-y input[type=checkbox]', page()).slice(1, 3).map((e) => [(box(e).left + box(e).width / 2) / innerWidth, (box(e).top + box(e).height / 2) / innerHeight]);
  console.log('TAP ' + JSON.stringify(spots)); let was = ''; setInterval(() => { const s = state(); if (s !== was) console.log('STATE ' + (was = s)); }, 200); })();"""

BOXES = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1;
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e));
  while (!page()) await wait(300); all('.dialog-tabs button')[1].click(); await wait(1500);
  let s = page(); while (s && !(s.scrollHeight > s.clientHeight + 4 && getComputedStyle(s).overflowY !== 'visible')) s = s.parentElement;
  for (let y = 0, n = 0; ; y += s.clientHeight * .6) { s.scrollTop = y; await wait(700); const v = box(s);
    const b = all('.divide-y', page()).filter(seen).map((e, i) => { const r = box(e.parentElement); return [i, r.left, r.top, r.right, r.bottom, r.top >= v.top, r.bottom <= v.bottom]; }).filter((r) => r[5] || r[6]);
    console.log('BOXES ' + JSON.stringify([++n, innerWidth, v.top, v.bottom, b, y >= s.scrollHeight - s.clientHeight])); await wait(3000); if (y >= s.scrollHeight - s.clientHeight) break; } })();"""

class Settings(unittest.TestCase):
    def test_the_scrollbar_stays_and_follows(self):
        with S.AppLoad(F.moby('settings', isColorEink=True), [F.MOBY]) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
            if S.PRO or S.SMALL:   # a panel over the page there, as tall as the screen allows; the Move gives Settings the whole screen
                time.sleep(6); box = panel(a.shot('settings-panel')); self.assertLess(box[0], S.H * .06, box); self.assertGreater(box[1], S.H * .94, box)
            a.do(a.tap, S.W * S.place(.262, .19, .281), S.H * S.place(.053, .102, .057))   # Layout: the first page, Font, fits without scrolling
            time.sleep(6); img = a.shot('settings-top'); top = bar(img); self.assertTrue(top, 'no scrollbar')
            x = S.W * .5; img = a.do(a.drag, x, S.H * .7, x, S.H * .4, steps=30, hold=.1); time.sleep(6); img = a.shot('settings-scrolled')
            down = bar(img); self.assertTrue(down, 'the scrollbar went away'); self.assertGreater(down[0], top[0] + S.H * .03); a.check()

    def test_rows_stand_close_and_each_switch_takes_its_own_taps(self):
        """Rows were 56 px high, about 12 mm: few fit on a page."""
        with open('/tmp/walk.js', 'w') as f: f.write(WALK)
        with S.AppLoad(F.moby('settings-rows', isColorEink=True), [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/walk.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1]); t = time.time()
            while 'STATE ' not in a.log() and time.time() - t < 60: time.sleep(.3)
            pages = [json.loads(m) for m in re.findall(r'PAGE (.*)', a.log())]; self.assertEqual(len(pages), 8)
            for name, rows, out, cut in pages: self.assertEqual(out, [], f'{name}: past its row'); self.assertEqual(cut, [], f'{name}: text cut off')
            rows = sorted(n for _, r, _, _ in pages for n in r); self.assertGreater(len(rows), 90); self.assertLessEqual(rows[len(rows) // 2], 41); self.assertGreaterEqual(rows[0], 32)
            time.sleep(3); was = re.findall(r'STATE (\d+)', a.log())[-1]
            for i, (x, y) in enumerate(json.loads(re.findall(r'TAP (.*)', a.log())[-1])):   # Full Justification and Hyphenation, one under the other
                a.do(a.tap, S.W * x, S.H * y); now = re.findall(r'STATE (\d+)', a.log())[-1]
                self.assertEqual([k for k in range(len(was)) if was[k] != now[k]], [i + 1], 'another switch moved'); was = now
            self.note = f'{len(rows)} rows, {rows[0]} to {rows[-1]} px, half of them {rows[len(rows) // 2]} or less'; a.check()

    def test_a_box_has_as_much_space_above_and_below_as_at_its_sides(self):
        """Seen from what is drawn, buttons and words; the Layout page has every common kind of row."""
        with open('/tmp/boxes.js', 'w') as f: f.write(BOXES)
        gaps = {}
        with S.AppLoad(F.moby('settings-boxes', isColorEink=True), [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/boxes.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1]); n, last, t = 0, False, time.time()
            while not last and time.time() - t < 60:
                time.sleep(.2); got = re.findall(r'BOXES (.*)', a.log())
                if len(got) <= n: continue
                n = len(got); time.sleep(1.5); _, wide, top, end, boxes, last = json.loads(got[-1]); img = a.shot(f'settings-boxes-{n}'); k = img.shape[1] / wide
                for i, x0, y0, x1, y1, above, below in boxes:
                    if min(y1, end) - max(y0, top) < 60: continue
                    ink = img[int((max(y0, top) + 2) * k):int((min(y1, end) - 2) * k), int((x0 + 15) * k):int((x1 - 15) * k)].min(axis=2) < 215; rows = np.where(ink.any(axis=1))[0]
                    if above: gaps[i, 'top'] = rows[0] / k + 1
                    if below: gaps[i, 'bottom'] = (len(ink) - 1 - rows[-1]) / k + 1
        self.assertEqual(len(gaps), 6, gaps)   # Paragraph, Page, Header & Footer; the sides have 16 px
        for g, v in gaps.items(): self.assertGreater(v, 13.5, g); self.assertLess(v, 20.5, g)
        self.note = f'{min(gaps.values()):.0f} to {max(gaps.values()):.0f} px above and below, 16 at the sides'
