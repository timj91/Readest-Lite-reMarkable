#!/usr/bin/env python3
"""Writes THIRD_PARTY_LICENSES.txt: every package in the program, its license, and the license texts.
Run it after scripts/build-frontend.sh and scripts/build-app.sh have fetched everything:
    scripts/licenses.py [readest/]"""
import collections, glob, hashlib, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READEST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ROOT + '/readest')
FILES = re.compile(r'^(licen[cs]e|copying|notice|copyright|ofl)', re.I)
texts, users, rows = {}, collections.defaultdict(list), []

def add(kind, name, version, lic, home, folder):
    rows.append((kind, name, version, lic or 'see its text below', home or ''))
    for f in sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []:
        p = os.path.join(folder, f)
        if FILES.match(f) and os.path.isfile(p):
            t = open(p, errors='replace').read().replace('\r', '').strip()
            k = hashlib.sha256(re.sub(r'\s+', ' ', t).encode()).hexdigest(); texts[k] = t
            if f'{name} {version}' not in users[k]: users[k].append(f'{name} {version}')

lite = READEST + '/apps/readest-lite'
for target in ('aarch64-unknown-linux-musl', 'armv7-unknown-linux-musleabihf'):
    m = json.loads(subprocess.check_output(['cargo', 'metadata', '--format-version', '1', '--filter-platform', target,
                                            '--no-default-features', '--features', 'readest-lite/window'], cwd=lite))
    pk = {p['id']: p for p in m['packages']}; deps = {n['id']: n for n in m['resolve']['nodes']}
    todo = [p['id'] for p in m['packages'] if p['name'] == 'readest-lite']; seen = set()
    while todo:   # what is linked in, without build scripts' and tests' own needs
        i = todo.pop()
        if i in seen: continue
        seen.add(i); todo += [d['pkg'] for d in deps[i]['deps'] if any(k['kind'] is None for k in d['dep_kinds'])]
    for i in seen:
        p = pk[i]; folder = os.path.dirname(p['manifest_path'])
        if any(r[:3] == ('Rust', p['name'], p['version']) for r in rows): continue
        up = folder
        if not any(FILES.match(f) for f in os.listdir(up)) and '/registry/' not in up: up = os.path.dirname(os.path.dirname(up)) if '/vendor/' in up else up
        add('Rust', p['name'], p['version'], p['license'], p['repository'], up)

js = json.loads(subprocess.check_output(['pnpm', '--filter', '@readest/readest-app', 'licenses', 'list', '--prod', '--json'], cwd=READEST))
for lic, ps in js.items():
    for p in ps:
        for v, d in zip(p['versions'], p['paths']): add('JavaScript', p['name'], v, lic, p.get('homepage'), d)

rows.sort(key=lambda r: (r[0] != 'Rust', r[1].lower(), r[2]))
out = ['Packages inside Readest Lite for reMarkable, with their licenses.',
       'The JavaScript list is everything Readest installs to build its interface, so it also',
       'holds packages that only Readest\'s website uses. CREDITS.md names the main projects.', '']
for kind in ('Rust', 'JavaScript'):
    out += ['', f'{kind} packages', '=' * 78] + [f'{n} {v}  |  {l}  |  {h}' for k, n, v, l, h in rows if k == kind]
out += ['', '', 'License texts', '=' * 78]
for k in sorted(texts, key=lambda k: -len(users[k])): out += ['', '-' * 78, 'Used by: ' + ', '.join(users[k]), '-' * 78, '', texts[k]]
extra = [('FreeType', f'{ROOT}/build/*/src/freetype/docs/FTL.TXT'), ('cairo', f'{ROOT}/build/*/src/cairo/COPYING*'), ('pixman', f'{ROOT}/build/*/src/pixman/COPYING'),
         ('musl', f'{ROOT}/build/*/src/musl/COPYRIGHT')]
for name, pat in extra:
    got = sorted(glob.glob(pat)); assert got, name; done = set()
    for f in got:
        if os.path.basename(f) not in done: done.add(os.path.basename(f)); out += ['', '-' * 78, f'Used by: {name}', '-' * 78, '', open(f, errors='replace').read().strip()]
open(ROOT + '/THIRD_PARTY_LICENSES.txt', 'w').write('\n'.join(out) + '\n')
none = [f'{n} {v}' for _, n, v, l, _ in rows if l.startswith('see')]
print(len(rows), 'packages,', len(texts), 'texts; no license named:', none)
print(collections.Counter(r[3] for r in rows).most_common(60))
