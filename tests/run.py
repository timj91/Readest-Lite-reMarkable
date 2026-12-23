#!/usr/bin/env python3
"""Runs the suite: python3 run.py [--app DIR] [--out DIR] [--jobs N] [-k TEXT] [--skip TEXT] [--model NAME] [--again]
--model picks the tablet; the Move is the default.
Needs root (each test gets its own /tmp and no network), qemu-aarch64-static, Node, Xvfb,
ImageMagick, and Python with numpy and Pillow. Writes OUT/results.json and OUT/results.md."""
import argparse, concurrent.futures as cf, json, os, re, subprocess, sys, time, unittest
H = os.path.dirname(os.path.abspath(__file__))
p = argparse.ArgumentParser(); p.add_argument('--app', default=os.path.join(os.path.dirname(H), 'readest-lite'))
p.add_argument('--out', default=os.path.expanduser('~/lite-tests')); p.add_argument('--jobs', type=int, default=3)
p.add_argument("-k", default=""); p.add_argument('--skip'); p.add_argument('--again', action='store_true', help='only what failed last time in OUT, or is new since'); p.add_argument('--model', default='Paper Pro Move'); p.add_argument('--one')
a = p.parse_args()
os.environ.update(LITE_MODEL=a.model, LITE_APP=os.path.abspath(a.app), LITE_OUT=os.path.abspath(a.out))
sys.path.insert(0, H)

class R(unittest.TestResult):
    def __init__(s): super().__init__(); s.rows = []
    def startTest(s, t): super().startTest(t); s.t = time.time(); s.n = {}
    def add(s, t, how, why=''): s.rows.append([t.id(), how, round(time.time() - s.t, 1), why, getattr(t, 'note', '')])
    def addSuccess(s, t): s.add(t, 'pass')
    def addSkip(s, t, why): s.add(t, 'skip', why)
    def addFailure(s, t, e): s.add(t, 'FAIL', s._exc_info_to_string(e, t)[-900:])
    addError = addFailure

if a.one:   # inside its own namespace
    r = R(); unittest.defaultTestLoader.loadTestsFromName(a.one).run(r)
    print('RESULT ' + json.dumps(r.rows)); sys.exit()

os.makedirs(a.out, exist_ok=True)
groups = []   # every test on its own, but the first file's, which build on each other
for f in sorted(os.listdir(H)):
    if re.match(r'test_.*\.py$', f):
        ids = [t.id() for c in unittest.defaultTestLoader.loadTestsFromName(f[:-3]) for t in c]
        groups += [i.rsplit('.', 1)[0] for i in ids[:1]] if f.startswith('test_0') else ids
groups = list(dict.fromkeys(groups))   # one file may borrow another's tests
slow = ('150_page', 'both_change', 'killed', 'both_ways', 'recoloured', 'closing_during', 'signing_in_an', 'five', 'broken')   # these first
groups.sort(key=lambda g: (not g.startswith('test_0'), not any(x in g for x in slow)))
def go(g):
    cmd = f'mount -t tmpfs tmpfs /tmp && exec {sys.executable} {H}/run.py --app {a.app!r} --out {a.out!r} --model {a.model!r} --one {g}'
    o = subprocess.run(['unshare', '-mn', 'sh', '-c', cmd], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    m = re.search(r'^RESULT (.*)$', o.stdout, re.M)
    rows = json.loads(m[1]) if m else [[g, 'FAIL', 0, (o.stdout + o.stderr)[-900:], '']]
    for r in rows: print(f'{r[1]:4} {r[2]:6.1f}s {r[0]} {r[4]}' + ('\n' + r[3] if r[1] == 'FAIL' else ''), flush=True)
    return rows
t = time.time(); rows = []; first = [g for g in groups if g.startswith('test_0')]; rest = [g for g in groups if g not in first]
need = not os.path.exists(f'{a.out}/fixtures/home-461')
if need or not a.k or a.k in 'test_0_import':
    for g in first: rows += go(g)
last = []
if a.again:
    last = json.load(open(f'{a.out}/results.json'))['tests']; failed = {r[0] for r in last if r[1] == 'FAIL'}; bad = [r[0] for r in last if r[1] == 'FAIL'] + [g for g in rest if g not in {r[0] for r in last}]; last = [r for r in last if r[1] != 'FAIL']; rest = bad; rows = []
with cf.ThreadPoolExecutor(a.jobs) as ex:
    for r in ex.map(go, [g for g in rest if a.k in g and not (a.skip and a.skip in g)]): rows += r
rows = [r[:4] + [(r[4] + (' second run' if r[0] in failed else '')).strip()] for r in rows] + last if a.again else rows
c = {k: sum(r[1] == k for r in rows) for k in ('pass', 'FAIL', 'skip')}
rows.sort()
json.dump({'counts': c, 'seconds': round(time.time() - t), 'tests': rows}, open(f'{a.out}/results.json', 'w'), indent=1)
open(f'{a.out}/results.md', 'w').write(f"# Results: {a.model}\n\n{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}: {c['pass']} passed, {c['FAIL']} failed, {c['skip']} skipped\n\n" + '\n'.join(f'- {r[1]}: {r[0]} ({r[2]} s) {r[4]}' for r in rows) + '\n')
print(c, f'{time.time() - t:.0f} s'); sys.exit(c['FAIL'] > 0)
