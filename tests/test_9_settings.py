"""The Settings pages: they scroll, and their scrollbar stays on the screen, and they use its height."""
import json, os, re, shutil, time, unittest
import numpy as np
import standin as S, fixtures as F
from PIL import ImageFont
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

# Every drop-down of every Settings page, one after another: where it is, the list once a tap opened it, and what it holds after a choice.
PICK = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1;
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e)), until = async (f) => { for (let i = 0; i < 100 && !f(); i++) await wait(100); return f(); };
  const mid = (e) => [(box(e).left + box(e).width / 2) / innerWidth, (box(e).top + box(e).height / 2) / innerHeight], list = () => document.querySelector('.lite-select-picker > div'), done = new Set();
  while (!page()) await wait(300);
  for (let i = 0; i < all('.dialog-tabs button').length; i++) {
    all('.dialog-tabs button')[i].click(); await wait(1200); const tab = page().getAttribute('aria-label');
    for (let e; (e = all('select', page()).find((e) => seen(e) && !e.disabled && !done.has(e))); ) {
      done.add(e); e.scrollIntoView({ block: 'center' }); await wait(700); const name = e.getAttribute('aria-label') || '?', was = e.value, o = [...e.options];
      console.log('AT ' + JSON.stringify([tab, name, ...mid(e)])); if (!(await until(list))) { console.log('SHUT ' + name); continue; }
      const now = e.selectedIndex, to = o.some((x) => x.value === 'zh-CN') ? now : o.findIndex((x, k) => k !== now && !x.disabled && !/Login Required/.test(x.textContent)), rows = all('[role=option]', list()), r = box(list());
      rows[to < 0 ? now : to].scrollIntoView({ block: 'nearest' }); await wait(600);
      console.log('LIST ' + JSON.stringify([rows.length === o.length, r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight, ...mid(rows[to < 0 ? now : to])]));
      await until(() => !list()); await wait(800); console.log('NOW ' + JSON.stringify([!list(), e.isConnected ? e.value : null, o[to < 0 ? now : to].value, was])); await wait(300); } }
  console.log('PICKED ALL'); })();"""

# The font lists of Settings > Font, one after another: where each button is, the list it opens, and the settings beside it.
FONTS = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1 && getComputedStyle(e).visibility === 'visible';
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e)), until = async (f) => { for (let i = 0; i < 100 && !f(); i++) await wait(100); return f(); };
  const r4 = (e) => { const b = box(e); return [b.left, b.top, b.right, b.bottom]; }, mid = (e) => [(box(e).left + box(e).width / 2) / innerWidth, (box(e).top + box(e).height / 2) / innerHeight];
  while (!page()) await wait(300); all('.dialog-tabs button')[0].click(); await wait(1500);
  for (const id of ['serifFont', 'sansSerifFont', 'monospaceFont']) {
    const row = page().querySelector(`[data-setting-id="settings.font.${id}"]`), frame = row.closest('.divide-y').parentElement, button = row.querySelector('button');
    row.scrollIntoView({ block: 'center' }); await wait(700); if (!button) { console.log('FONT ' + JSON.stringify([id, row.lastElementChild.textContent])); continue; }
    console.log('AT ' + JSON.stringify([id, ...mid(button)])); const list = row.querySelector('[role=listbox]'); if (!(await until(() => seen(list)))) { console.log('SHUT ' + id); continue; }
    await wait(600); const l = box(list), lines = (e) => { const g = document.createRange(); g.selectNodeContents(e.querySelector('[title]')); return new Set([...g.getClientRects()].map((b) => Math.round(b.top))).size; }, cut = all('[role=option]', list).filter((e) => lines(e) > 1).map((e) => e.textContent), half = all('button, input, select', page()).filter((e) => seen(e) && !row.contains(e) && ((box(e).top < l.top - 2 && box(e).bottom > l.top + 2) || (box(e).top < l.bottom - 2 && box(e).bottom > l.bottom + 2)) && box(e).right > l.left && box(e).left < l.right).map((e) => e.getAttribute('aria-label') || e.textContent);
    console.log('FONT ' + JSON.stringify([id, all('[role=option]', list).map((e) => e.textContent), r4(button), r4(list), r4(frame), innerWidth, half, cut])); await wait(1500); const last = all('[role=option]', list).at(-1); console.log('AT ' + JSON.stringify([id, ...mid(last)])); await until(() => !seen(list)); await wait(800); console.log('TOOK ' + JSON.stringify([id, last.textContent, row.querySelector('button').textContent, !seen(list)])); }
  console.log('FONTS DONE'); })();"""

class FontLists(unittest.TestCase):
    """0.1.8-test3 opened them past the edge of the box and half over the setting above."""
    def lists(self, name, own):
        home = F.moby(name, isColorEink=True)
        if own:
            d = os.path.dirname(S.books_dir(home)) + '/Fonts'; os.makedirs(d, exist_ok=True); shutil.copy(f'{S.HERE}/../package/fonts/Serif-EBGaramond12-Regular.otf', d + '/Own Font.otf')
            S.edit(S.settings_path(home), lambda j: j.update(customFonts=[dict(id='ownfont', name='Own Font', family='Own Font', path='Own Font.otf', style='normal', weight=400, variable=False)]))
        with open('/tmp/fonts.js', 'w') as f: f.write(FONTS)
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/fonts.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1]); t = time.time(); at = 0
            while 'FONTS DONE' not in (log := a.log()) and time.time() - t < 60:
                said = re.findall(r'log: (AT|SHUT|FONT) (.*)', log)
                if at == len(said): time.sleep(.1); continue
                kind, what = said[at]; at += 1; self.assertNotEqual(kind, 'SHUT', f'{what} did not open')
                if kind == 'AT': _, x, y = json.loads(what); a.tap(S.W * x, S.H * y)
                elif '[' in what[1:]: time.sleep(.5); a.shot(f'{name}-{at}')
            a.shot(name)
            for k, picked, now, shut in map(json.loads, re.findall(r'log: TOOK (.*)', a.log())): self.assertEqual((now, shut), (picked, True), f'{k}: a tap on a font takes it and closes the list')
            return {k: rest for k, *rest in map(json.loads, re.findall(r'log: FONT (.*)', a.log()))}

    def test_a_font_list_opens_at_its_button_inside_the_box(self):
        for name, own in (('fonts-built-in', False), ('fonts-own', True)):
            got = self.lists(name, own); self.assertEqual(len(got), 3, got); mine = ['Own Font'] if own else []
            want = dict(serifFont=mine + ['Noto Serif', 'EB Garamond', 'Libron', 'Sourcerer'], sansSerifFont=mine + ['Noto Sans', 'Open Sans', 'Roboto'], monospaceFont=mine + ['Noto Sans Mono'])
            for k, (fonts, *where) in got.items():
                if len(want[k]) == 1: self.assertEqual(([fonts], where), (want[k], [])); continue   # one font: its name, and no list
                self.assertEqual(fonts, want[k]); button, box, frame, width, half, cut = where; self.assertEqual(cut, [], 'names cut off')
                self.assertAlmostEqual(box[2], button[2], delta=1.5, msg=f'{k}: the list and its button end at the same place')
                self.assertLessEqual(box[0], button[0] + 1, f'{k}: the list is at least as wide as its button')
                self.assertGreaterEqual(box[0], frame[0], k); self.assertLessEqual(box[2], frame[2], k); own or self.assertEqual(half, [], f'{k} covers a setting by half')   # five fonts and more reach past the box

# Each selector of the Font and Behavior pages: tapped, tapped again, once more, and with its list open a tap beside it and one on the next selector.
TOGGLE = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1 && getComputedStyle(e).visibility === 'visible';
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e)), lists = () => all('[role=listbox]').filter(seen), mid = (e) => [box(e).left + box(e).width / 2, box(e).top + box(e).height / 2];
  while (!page()) await wait(300);
  for (const tab of [0, 1, 3]) { all('.dialog-tabs button')[tab].click(); await wait(1500);
    const picks = [...['serifFont', 'sansSerifFont', 'monospaceFont'].map((id) => page().querySelector(`[data-setting-id="settings.font.${id}"] button`)), ...all('select', page())].filter((e) => e && seen(e) && !e.disabled), held = () => JSON.stringify(picks.map((e) => e.value || e.textContent)), was = held();
    for (const [i, e] of picks.entries()) {
      const name = e.closest('[data-setting-id]')?.dataset.settingId || e.getAttribute('aria-label') || e.textContent; e.scrollIntoView({ block: 'center' }); await wait(700);
      const tap = async (what, [x, y], want) => { if (lists().some((l) => { const b = box(l); return x > b.left && x < b.right && y > b.top && y < b.bottom; })) return; console.log('TAP ' + JSON.stringify([x / innerWidth, y / innerHeight])); for (let i = 0; i < 40 && lists().length !== want && want > 0; i++) await wait(100); await wait(1300); console.log('GOT ' + JSON.stringify([name, what, lists().length, want, held() === was])); };
      await tap('opens', mid(e), 1); await tap('closes', mid(e), 0); await tap('opens again', mid(e), 1); await tap('beside', [innerWidth / 2, box(all('.dialog-tabs')[0]).bottom + 4], 0);
      const next = picks[i + 1]; if (next && mid(next)[1] < innerHeight * .9) { await tap('opens', mid(e), 1); await tap('the next one', mid(next), -1); if (lists().length) await tap('shuts', [innerWidth / 2, box(all('.dialog-tabs')[0]).bottom + 4], 0); } } }
  console.log('TOGGLED ALL'); })();"""

class Toggle(unittest.TestCase):
    """0.1.8-test6: a second tap on the selector of an open list opened it again."""
    def taps(self, source):
        with open('/tmp/toggle.js', 'w') as f: f.write(TOGGLE)
        with S.AppLoad(F.moby('toggle', isColorEink=True), [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/toggle.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1]); t = time.time(); at = 0
            while 'TOGGLED ALL' not in (log := a.log()) and time.time() - t < 200:
                said = re.findall(r'log: TAP (.*)', log)
                if at == len(said): time.sleep(.05); continue
                x, y = json.loads(said[at]); at += 1; a.tap(S.W * x, S.H * y, source=source)
            self.assertIn('TOGGLED ALL', a.log()); got = [json.loads(m) for m in re.findall(r'log: GOT (.*)', a.log())]
        self.assertGreater(sum(what == 'closes' for _, what, *_ in got), 6, got)
        wrong = [g for g in got if not g[4] or (g[2] > 1 if g[3] < 0 else g[2] != g[3])]; self.assertEqual(wrong, []); self.note = f'{len(got)} taps'
    def test_a_second_tap_of_the_finger_closes_the_list(self): self.taps(S.TOUCH)
    def test_a_second_tap_of_the_pen_closes_the_list(self): self.taps(S.PEN)

# The five highlight colors on the Color page: Violet opened, a color tapped and one dragged to, then Violet tapped again.
COLOR = """(async () => { if (window !== window.top) return;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), all = (s, e = document) => [...e.querySelectorAll(s)], box = (e) => e.getBoundingClientRect(), seen = (e) => box(e).width > 1 && box(e).height > 1;
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e)), until = async (f) => { for (let i = 0; i < 80 && !f(); i++) await wait(100); return f(); };
  while (!page()) await wait(300); all('.dialog-tabs button')[2].click(); await wait(1500);
  const violet = () => all('button[aria-label="Edit color"]', page()).filter(seen)[4], picker = () => document.querySelector('.react-colorful__saturation'), color = () => getComputedStyle(violet()).backgroundColor;
  violet().scrollIntoView({ block: 'start' }); await wait(700); const say = (what, ...xy) => console.log(what + ' ' + JSON.stringify(xy.map((v, i) => v / (i % 2 ? innerHeight : innerWidth))));
  const at = (e, x = .5, y = .5) => [box(e).left + box(e).width * x, box(e).top + box(e).height * y], seenColors = [color()];
  const swatch = at(violet()); say('TAP', ...swatch); if (!(await until(picker))) return console.log('NO PICKER'); await wait(900); const area = picker();
  say('TAP', ...at(area, .8, .3)); await wait(1200); seenColors.push(color()); say('DRAG', ...at(area, .3, .3), ...at(area, .9, .6)); await wait(2500); seenColors.push(color());
  say('TAP', ...swatch); await wait(2000); console.log('END ' + JSON.stringify([!!picker(), !!page(), /Oops/.test(document.body.textContent), ...seenColors, page() && color()])); })();"""

class Colors(unittest.TestCase):
    """0.1.8-test6: with a color changed, a second tap on the color replaced the whole app with its error page."""
    def test_a_color_is_picked_and_the_picker_closes(self):
        with open('/tmp/color.js', 'w') as f: f.write(COLOR)
        home = F.moby('colors', isColorEink=True)
        with S.AppLoad(home, [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/color.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1]); t = time.time(); at = 0
            while not re.search(r'log: (END|NO PICKER)', log := a.log()) and time.time() - t < 60:
                said = re.findall(r'log: (TAP|DRAG) (.*)', log)
                if at == len(said): time.sleep(.05); continue
                kind, xy = said[at]; at += 1; xy = [v * (S.H if i % 2 else S.W) for i, v in enumerate(json.loads(xy))]
                if kind == 'TAP': a.tap(*xy)
                else: a.shot('color-picker'); a.drag(*xy, steps=12, pause=.04)
            a.shot('color-closed'); open_, page, oops, first, tapped, dragged, last = json.loads(re.search(r'log: END (.*)', a.log())[1]); a.term()
        self.assertFalse(oops, 'the app gave way to its error page'); self.assertTrue(page); self.assertFalse(open_, 'the picker is still open')
        self.assertNotEqual(first, tapped); self.assertNotEqual(tapped, dragged, 'a drag in the picker changed nothing'); self.assertEqual(last, dragged)
        rgb = [int(v) for v in re.findall(r'\d+', last)[:3]]; kept = json.load(open(S.settings_path(home)))['globalReadSettings']['customHighlightColors']['violet']; self.assertEqual([int(kept[i:i + 2], 16) for i in (1, 3, 5)], rgb, 'the color was not kept')

# A fault made on purpose, once in each of the first FAULTS loads of the page: the first change of page in Settings throws. Then where each button of the error page is.
OOPS = """(async () => { if (window !== window.top) return; const n = +(localStorage.getItem('test-loads') ?? 0) + 1; localStorage.setItem('test-loads', n); console.log('LOAD ' + n); if (n > 1) return;
  if (KEPT) sessionStorage.setItem('lastErrorReload', String(Date.now())); const wait = (ms) => new Promise((r) => setTimeout(r, ms)); let armed = 1;
  while (!document.querySelector('.dialog-tabs')) await wait(300); await wait(1500);
  const remove = EventTarget.prototype.removeEventListener; EventTarget.prototype.removeEventListener = function (...a) { if (armed) { armed = 0; throw new Error('A fault made for the test, with a message long enough to need a second line on a small screen'); } return remove.apply(this, a); };
  document.querySelectorAll('.dialog-tabs button')[2].click(); while (!/Oops/.test(document.body.textContent)) await wait(200); await wait(1000);
  const out = [...document.querySelectorAll('.hero *')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && (r.left < -1 || r.right > innerWidth + 1); }).map((e) => e.localName), at = (name) => { const r = [...document.querySelectorAll('.hero button')].find((e) => e.textContent.includes(name)).getBoundingClientRect(); return [(r.left + r.width / 2) / innerWidth, (r.top + r.height / 2) / innerHeight]; };
  console.log('OOPS ' + JSON.stringify([out, at('Try Again'), at('Your Library')])); })();"""

class ErrorPage(unittest.TestCase):
    def fault(self, name, kept, button=None, books=(F.MOBY,)):
        """The picture once the app has started again, after the fault or from a button of the error page."""
        with open('/tmp/oops.js', 'w') as f: f.write(OOPS.replace('KEPT', str(int(kept))))
        def until(a, what, s=40):
            t = time.time()
            while what not in a.log() and time.time() - t < s: time.sleep(.2)
            self.assertIn(what, a.log())
        with S.AppLoad(F.moby(name, isColorEink=True), list(books), env={'BLITZ_TAURI_INIT': '/tmp/oops.js'}) as a:
            a.settle(need=3, quiet=4)
            shelf = a.shot()
            if not books: a.tap(S.W * .1, S.H * .16); a.settle(need=2, quiet=5, timeout=40)
            book = a.shot(); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
            if button: until(a, 'log: OOPS'); time.sleep(1); a.shot('error-page'); out, *at = json.loads(re.search(r'log: OOPS (.*)', a.log())[1]); self.assertEqual(out, [], 'cut off'); a.tap(at[button - 1][0] * S.W, at[button - 1][1] * S.H)
            until(a, 'log: LOAD 2'); a.settle(need=2, quiet=5, timeout=40); img = a.shot(name); self.assertNotIn('LOAD 3', a.log()); a.do(a.tap, *(S.at(1400, 2000) if books else (S.W * .1, S.H * .16))); a.check(); self.assertLess(a.term(), 2 + a.WIPE); return book if books else shelf, img

    def test_a_fault_starts_the_app_again_at_the_book(self): book, img = self.fault('oops-once', False); self.assertLess(S.changed(img, book), .02)
    def test_try_again_leads_back_to_the_book(self): book, img = self.fault('oops-again', True, 1); self.assertLess(S.changed(img, book), .02)
    def test_your_library_leads_to_the_library(self): shelf, img = self.fault('oops-library', True, 2, books=()); self.assertLess(S.changed(img, shelf), .02)

# How wide the lines of `F.specimen` are drawn, in the size of their letters.
WIDE = """(async () => { if (window !== window.top) return; const roots = [document], attach = Element.prototype.attachShadow; Element.prototype.attachShadow = function (o) { const r = attach.call(this, o); roots.push(r); return r; };
  const lines = () => roots.flatMap((r) => [...r.querySelectorAll('iframe')]).flatMap((f) => [...(f.contentDocument?.querySelectorAll('.specimen span') ?? [])]); let was = '';
  setInterval(() => { const now = JSON.stringify(lines().map((e) => e.getBoundingClientRect().width / parseFloat(getComputedStyle(e).fontSize))); if (now !== was && now !== '[]') console.log('WIDE ' + (was = now)); }, 300); })();"""

class BookFonts(unittest.TestCase):
    """The fonts that come with the app, in a book: each in its own regular, bold, italic and bold italic."""
    FONTS = {'Libron': ('Serif-Libron-Regular', 'Serif-Libron-Bold', 'Serif-Libron-Italic', 'Serif-Libron-BoldItalic'),
             'Sourcerer': ('Serif-Sourcerer-Regular', 'Serif-Sourcerer-Bold', 'Serif-Sourcerer-Italic', 'Serif-Sourcerer-BoldItalic'),
             'Noto Sans': ('NotoSans-Regular', 'NotoSans-Bold', 'NotoSans-Italic', 'NotoSans-BoldItalic'),
             'Open Sans': (('OpenSans', 400), ('OpenSans', 700), ('OpenSans-Italic', 400), ('OpenSans-Italic', 700)), 'Roboto': (('Roboto', 400), ('Roboto', 700), ('Roboto-Italic', 400), ('Roboto-Italic', 700))}
    def width(self, face, text):
        name, weight = (face, 0) if isinstance(face, str) else face; f = ImageFont.truetype(f'{S.APP}/fonts/{name}.ttf', 1000)
        if weight: f.set_variation_by_axes([weight if a['maximum'] > 200 else a['maximum'] for a in f.get_variation_axes()])
        return f.getlength(text, features=['-liga', '-calt']) / 1000
    def test_a_book_is_drawn_in_each_font_with_its_bold_and_italic(self):
        with open('/tmp/wide.js', 'w') as f: f.write(WIDE)
        book = F.specimen(f'{S.OUT}/font-sample.epub')
        for font in ('Libron', 'Sourcerer', 'Noto Sans', 'Open Sans', 'Roboto'):
            kind = dict(serifFont=font, defaultFont='Serif') if font in ('Libron', 'Sourcerer') else dict(sansSerifFont=font, defaultFont='Sans-serif'); home = F.moby('font-' + font.replace(' ', ''), overrideFont=True, **kind)
            with S.AppLoad(home, [book], env={'BLITZ_TAURI_INIT': '/tmp/wide.js'}) as a:
                a.settle(need=3, quiet=4); a.shot('book-' + font.replace(' ', '')); got = json.loads(re.findall(r'log: WIDE (.*)', a.log())[-1])
            want = [self.width(face, text) for face in self.FONTS[font] for text in F.SPECIMEN]
            for w, g in zip(want, got): self.assertAlmostEqual(g / w, 1, delta=.004, msg=f'{font}: {got} instead of {want}')
            for g, text in zip(got[-2:], F.SPECIMEN): self.assertAlmostEqual(g, .6 * len(text), delta=.02, msg='code is not drawn in a monospaced font')

    def test_a_font_that_is_not_there_gives_way_to_one_of_its_kind(self):
        """0.1.8-test4 to test9 had PT Sans, Fira Code and PT Mono; and a font can be chosen on another device."""
        with open('/tmp/wide.js', 'w') as f: f.write(WIDE)
        book = F.specimen(f'{S.OUT}/font-sample.epub')
        for font, code in (('PT Sans', 'PT Mono'), ('PT Sans', 'Fira Code')):
            home = F.moby('font-gone', sansSerifFont=font, monospaceFont=code, defaultFont='Sans-serif', overrideFont=True)
            with S.AppLoad(home, [book], env={'BLITZ_TAURI_INIT': '/tmp/wide.js'}) as a: a.settle(need=3, quiet=4); a.shot('book-gone'); got = json.loads(re.findall(r'log: WIDE (.*)', a.log())[-1])
            for w, g in zip([self.width(face, text) for face in self.FONTS['Roboto'] for text in F.SPECIMEN], got): self.assertAlmostEqual(g / w, 1, delta=.004, msg=f'{font}: {got}')
            for g, text in zip(got[-2:], F.SPECIMEN): self.assertAlmostEqual(g, .6 * len(text), delta=.02, msg=f'{code} is not drawn in a monospaced font')

class Settings(unittest.TestCase):
    def test_every_drop_down_opens_and_takes_a_choice(self):
        """None answered a tap up to 0.1.7: Readest Lite had no list to open."""
        with open('/tmp/pick.js', 'w') as f: f.write(PICK)
        with S.AppLoad(F.moby('settings-pick', isColorEink=True), [F.MOBY], env={'BLITZ_TAURI_INIT': '/tmp/pick.js'}) as a:
            a.settle(need=3, quiet=4); a.do(a.tap, *BAR); a.do(a.tap, *MENU); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
            t = time.time(); at = 0; names = []
            while 'PICKED ALL' not in (log := a.log()) and time.time() - t < 240:
                said = re.findall(r'log: (AT|LIST|NOW|SHUT) (.*)', log)
                if at == len(said): time.sleep(.1); continue
                kind, what = said[at]; at += 1; self.assertNotEqual(kind, 'SHUT', f'{what} did not open'); what = json.loads(what)
                if kind == 'AT': names.append(' > '.join(what[:2])); a.tap(S.W * what[2], S.H * what[3])
                elif kind == 'LIST':
                    self.assertEqual(what[:2], [True, True], f'{names[-1]}: the list is not all on the screen'); time.sleep(.5)
                    if len(names) in (3, 6): a.shot(f'settings-list-{len(names)}')
                    a.tap(S.W * what[2], S.H * what[3])
                else: self.assertTrue(what[0], names[-1]); self.assertIn(what[1], (what[2], None), f'{names[-1]} kept {what[3]}')
            self.assertIn('PICKED ALL', a.log()); self.assertGreater(len(names), 8); self.note = f'{len(names)}: ' + ', '.join(names); a.check()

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
            pages = [json.loads(m) for m in re.findall(r'PAGE (.*)', a.log())]; self.assertEqual(len(pages), 7)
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

# What the page says about sound, wherever it stands: every text, name and choice on the screen, looked over again and again; and a walk through the menus and pages.
SOUND = """(() => { if (window !== window.top) return; const told = new Set(), wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const all = (s, e = document) => [...e.querySelectorAll(s)], seen = (e) => { const b = e.getBoundingClientRect(); return b.width > 1 && b.height > 1; };
  const look = () => { for (const e of all('body *')) { if (!e.closest || e.closest('foliate-view, script, style')) continue;
    const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.data).join(''), at = e.localName === 'option' ? e.parentElement : e;
    for (const t of [own, e.getAttribute('aria-label'), e.getAttribute('title')]) if (t && /WORDS/i.test(t) && !told.has(t) && seen(at)) { told.add(t); console.log('SOUND ' + t); } } };
  setInterval(look, 400);
  const by = (n) => all('button, [role=button], [role=menuitem], summary').find((e) => seen(e) && (e.getAttribute('aria-label') === n || e.textContent.trim().startsWith(n)));
  const open = async (n) => { for (let i = 0; i < 20 && !by(n); i++) await wait(200); if (!by(n)) { console.log('NO ' + n); return false; } by(n).click(); await wait(1500); look(); console.log('SAW ' + n); return true; };
  const page = () => all('[role=group]').find((e) => /Settings$/.test(e.getAttribute('aria-label') || '') && seen(e));
  globalThis.walkSettings = async () => { while (!page()) await wait(300);
    const inside = [['Customize Toolbar'], ['Keyboard Shortcuts'], ['Manage Dictionaries']], tabs = () => all('.dialog-tabs button');
    for (let i = 0; i < tabs().length; i++) { tabs()[i].click(); await wait(1200); look(); console.log('SAW ' + page().getAttribute('aria-label')); }
    for (const [tab, name] of [[3, 'Customize Toolbar'], [3, 'Keyboard Shortcuts'], [4, 'Manage Dictionaries']]) { tabs()[tab].click(); await wait(900); await open(name); tabs()[0].click(); await wait(900); }
    console.log('WALKED'); };
  globalThis.walkLibrary = async () => { while (!by('Settings Menu')) await wait(300); for (const n of ['Import Books', 'View Menu', 'Settings Menu']) { await open(n); document.body.click(); await wait(300); by(n)?.click(); await wait(500); }
    await open('Select Books'); all('[role=button][aria-label], .book-item').filter(seen)[0]?.click(); await wait(1500); look(); console.log('WALKED'); };
  WALKER })();"""

# From the library's menu to the About window, and what stands in it.
ABOUT = """(() => { if (window !== window.top) return; const wait = (ms) => new Promise((r) => setTimeout(r, ms)), by = (t) => [...document.querySelectorAll('button, [role=menuitem], [role=button]')].find((e) => (e.getAttribute('aria-label') || e.textContent).trim().startsWith(t));
  (async () => { for (const n of ['Settings Menu', 'About']) { while (!by(n)) await wait(200); by(n).click(); await wait(1000); }
    let e; while (!(e = [...document.querySelectorAll('body *')].find((x) => !x.children.length && /for reMarkable/.test(x.textContent)))) await wait(200); await wait(800); console.log('ABOUT ' + e.textContent.trim()); })(); })();"""

class About(unittest.TestCase):
    def test_the_about_window_names_the_build(self):
        """The version, and for a test build its number. scripts/stage-release.sh refuses a download with one."""
        with open(S.APP + '/readest-lite', 'rb') as f: build = set(re.findall(rb'Readest Lite for reMarkable [0-9.]+(?:-test[0-9]+)?', f.read()))
        self.assertEqual(len(build), 1, build)
        with open('/tmp/about.js', 'w') as f: f.write(ABOUT)
        with S.AppLoad(F.moby('about', isColorEink=True), [], env={'BLITZ_TAURI_INIT': '/tmp/about.js'}) as a:
            t = time.time()
            while 'log: ABOUT' not in a.log() and time.time() - t < 60: time.sleep(.3)
            time.sleep(1); a.shot('about'); self.note = re.search(r'log: ABOUT (.*)', a.log())[1]; self.assertIn(build.pop().decode(), self.note); a.check()

class NoSound(unittest.TestCase):
    WORDS = r'\bTTS\b|to speech|audio|podcast|speak|aloud|\bvoices?\b|narrat|pronunciation'
    def walk(self, d, books, walker, reach=None):
        with open('/tmp/sound.js', 'w') as f: f.write(SOUND.replace('WALKER', walker).replace('WORDS', self.WORDS))
        with S.AppLoad(d, books, env={'BLITZ_TAURI_INIT': '/tmp/sound.js'}) as a:
            a.settle(need=3, quiet=4)
            if reach: reach(a)
            t = time.time()
            while 'WALKED' not in a.log() and time.time() - t < 90: time.sleep(.3)
            self.seen = re.findall(r'log: SAW (.*)', a.log()); self.said = re.findall(r'log: SOUND (.*)', a.log())
            self.assertIn('WALKED', a.log()); self.assertNotIn('log: NO ', a.log()); a.shot('no-sound'); a.check()

    def test_a_book_and_its_settings_offer_nothing_with_sound(self):
        """No speaker in a reMarkable: nothing to press for it, and what other devices set stays as it was."""
        kept = dict(ttsRate=1.35, ttsVoice='a-voice', annotationQuickAction='tts', enableAnnotationQuickActions=False, annotationToolbarItems=['copy', 'tts', 'highlight'])
        d = F.moby('no-sound', isColorEink=True, **kept)
        def reach(a):
            a.do(a.drag, *S.line(a.shot(), 1600), hold=1.2); time.sleep(3); a.shot('no-sound-selection'); a.tap(*BAR); time.sleep(4); img = a.shot(); x, y = map(int, MENU)   # the tap that lets go of the text may bring the bars too
            if img[y - 20:y + 20, x - 20:x + 20].min() > 100: a.tap(*BAR); time.sleep(4)
            a.shot('no-sound-bars')
            a.do(a.tap, *MENU); time.sleep(1); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
        self.walk(d, [F.MOBY], 'walkSettings();', reach)
        self.assertEqual(self.said, []); self.assertEqual(len(self.seen), 10, self.seen)
        with open(S.settings_path(d)) as f: now = json.load(f)['globalViewSettings']
        self.assertEqual({k: now.get(k) for k in kept}, kept)

    def test_the_library_offers_nothing_with_sound(self):
        self.walk(F.moby('no-sound-library', isColorEink=True), [], 'walkLibrary();')
        self.assertEqual(self.said, []); self.assertGreater(len(self.seen), 3, self.seen)

class NoDrawing(unittest.TestCase):
    """0.1.8 saved what Instant Draw drew, and the screen could not show it."""
    WORDS, walk = r'\bdraw|handwrit|(?<!-)\bink\b|stylus', NoSound.walk
    def test_the_bars_of_a_book_and_the_quick_actions(self):
        def reach(a): a.tap(*BAR); time.sleep(4); a.shot('no-drawing-bars')
        self.walk(F.moby('no-drawing', isColorEink=True, showInstantDrawButton=True, enableAnnotationQuickActions=True, annotationQuickAction='highlight'), [F.MOBY], "(async () => { const quick = () => all('button').find((e) => seen(e) && /Quick Action/.test(e.getAttribute('aria-label') || '')); for (let i = 0; i < 60 && !quick(); i++) await wait(200); if (!quick()) return console.log('NO Quick Action'); quick().click(); await wait(1500); look(); console.log('SAW ' + all('[role=menuitem], .menu-item, li').filter(seen).map((e) => e.textContent.trim()).join(', ')); console.log('WALKED'); })();", reach)
        self.assertEqual(self.said, []); self.assertIn('Instant Highlight', self.seen[0]); self.note = self.seen[0]

    def test_the_settings(self):
        def reach(a): a.do(a.tap, *BAR); a.do(a.tap, *MENU); time.sleep(1); a.do(a.tap, S.W * SETTINGS[0], S.H * SETTINGS[1])
        kept = dict(showInstantDrawButton=True); d = F.moby('no-drawing-settings', isColorEink=True, **kept); self.walk(d, [F.MOBY], 'walkSettings();', reach)
        self.assertEqual(self.said, []); self.assertEqual(len(self.seen), 10, self.seen); self.assertIs(json.load(open(S.settings_path(d)))['globalViewSettings']['showInstantDrawButton'], True)
