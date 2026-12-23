#!/usr/bin/env python3
"""Copies a Readest library from a Mac to Readest Lite on a reMarkable: books, covers, highlights,
notes and the place in each book. After signing in on the tablet, only changes are synced.
Works only with a standard Readest installation on macOS.

    python3 library-to-tablet.py --check             what it would copy; doesn't touch the tablet
    python3 library-to-tablet.py root@10.11.99.1     copies it, over USB. A name from ~/.ssh/config works too

It only reads Readest's folder on the Mac. On the tablet, a library that's already there is set
aside, not deleted. The settings on the tablet stay with the old library; the Import folder and the
Wi-Fi check carry over."""
import argparse, hashlib, io, json, os, shlex, subprocess, sys, tarfile, time

HOME = os.path.expanduser('~')
PLACES = [HOME + '/Library/Containers/com.bilingify.readest/Data/Library/Application Support/com.bilingify.readest',
          HOME + '/Library/Application Support/com.bilingify.readest']
DATA = '/home/root/readest-lite'                                        # Readest Lite's folder on the tablet
LIBRARY = '.local/share/com.bilingify.readest-lite/Readest/Books'       # the library in it
OPENS = {'epub', 'mobi', 'azw', 'azw3', 'fb2', 'fbz', 'cbz', 'txt', 'md', 'zip', 'html'}
SKIP = 'not copied'

def stop(why): sys.exit(f'\nStopped: {why}')
def size(n): return f'{n / 1e9:.2f} GB' if n >= 1e9 else f'{n / 1e6:.0f} MB'

def find_library(given):
    """The folder with library.json in it."""
    tries = [given] if given else []
    if not given:
        for p in PLACES:
            try: root = json.load(open(p + '/settings.json', encoding='utf-8')).get('customRootDir')
            except (OSError, ValueError): root = None
            tries += [root] if root else []
        tries += PLACES
    found = []
    for t in tries:
        for d in (t, t + '/Books', t + '/Readest/Books'):
            if os.path.isfile(d + '/library.json') and os.path.realpath(d) not in found: found.append(os.path.realpath(d))
    if not found:
        stop('no Readest library found. If macOS asked whether Terminal may open data from other apps, allow it and\n'
             "try again. If you keep the library somewhere else, add --from and that folder.")
    if len(found) > 1:
        stop('two Readest libraries found. Run it again with --from and the right one:\n  ' + '\n  '.join(found))
    return found[0]

def safe_name(title):
    """Readest's makeSafeFilename: the name it looks for on the tablet."""
    s = ''.join('_' if c in '<>:%#"/\\|?*' or ord(c) < 32 else c for c in title).strip()
    if s.lower() in {'con', 'prn', 'aux', 'nul'} | {f'{p}{i}' for p in ('com', 'lpt') for i in range(1, 10)}: s += '_'
    while len(s.encode()) > 250: s = s[:-1]
    return s

def book_file(books, b):
    """The book's file on this Mac, or None when it's only in the cloud."""
    ext = b['format'].lower().replace('textbundle', 'zip'); d = f"{books}/{b['hash']}"
    own = [f for f in (os.listdir(d) if os.path.isdir(d) else []) if not f.startswith('.') and f.lower().endswith('.' + ext)]
    if own: return f'{d}/{own[0]}'
    p = b.get('filePath') or ''
    return p if '://' not in p and os.path.isfile(p) else None

def plan(books):
    """(files, count): files are (name in the library, path on the Mac or bytes)."""
    library = json.load(open(books + '/library.json', encoding='utf-8')); files, out = [], []
    n = dict(books=0, highlights=0, notes=0, cloud=0, pdf=0, bytes=0, missing=[])
    for b in library:
        b = dict(b)
        for k in ('filePath', 'altFilePaths', 'coverImageUrl', 'url'): b.pop(k, None)      # only mean something on the Mac
        at, had = b['hash'], b.get('downloadedAt'); b['downloadedAt'] = None
        if not b.get('deletedAt'):
            src = book_file(books, {**b, 'filePath': next(x for x in library if x['hash'] == at).get('filePath')}); ext = src.rsplit('.', 1)[1].lower() if src else ''
            if src and ext in OPENS:
                files.append((f"{at}/{safe_name(b.get('sourceTitle') or b['title'])}.{ext}", src)); n['books'] += 1; n['bytes'] += os.path.getsize(src)
                b['downloadedAt'] = had or b.get('updatedAt') or int(time.time() * 1000)
            elif src: n['pdf'] += 1; b['downloadedAt'] = None
            else: n['cloud'] += 1
            if not src and not b.get('uploadedAt'): n['missing'].append(b['title'])
            if os.path.isfile(f'{books}/{at}/cover.png'): files.append((f'{at}/cover.png', f'{books}/{at}/cover.png')); n['bytes'] += os.path.getsize(f'{books}/{at}/cover.png'); b['coverDownloadedAt'] = b.get('coverDownloadedAt') or int(time.time() * 1000)
            else: b['coverDownloadedAt'] = None
            try: c = json.load(open(f'{books}/{at}/config.json', encoding='utf-8'))
            except (OSError, ValueError): c = None
            if c is not None:
                # Font size and margins set for one book on the Mac don't fit a tablet. Its text corrections do.
                rules = (c.get('viewSettings') or {}).get('proofreadRules'); c['viewSettings'] = {'proofreadRules': rules} if rules else {}
                live = [x for x in c.get('booknotes') or [] if not x.get('deletedAt')]
                n['highlights'] += sum(x.get('type') == 'annotation' for x in live); n['notes'] += sum(bool(x.get('note')) for x in live)
                files.append((f'{at}/config.json', json.dumps(c, ensure_ascii=False).encode()))
        out.append(b)
    if len({b['hash'] for b in out}) != len(out): stop('this library lists a book twice, which I did not expect. Nothing was copied.')
    files.append(('library.json', json.dumps(out, ensure_ascii=False).encode()))     # last: without it there is no library
    return files, n

def ssh(host, command, **k):
    return subprocess.run([*HOW, host, command], stdout=subprocess.PIPE, stderr=None, **k)
HOW = shlex.split(os.environ.get('LIBRARY_SSH', 'ssh'))

def ask(host, command, why):
    r = ssh(host, command)
    if r.returncode: stop(why)
    return r.stdout.decode().strip()

def send(host, files, total):
    new = f'{DATA}.new'; said = time.time(); done = 0; sums = []
    p = subprocess.Popen([*HOW, host, f"rm -rf {new} && mkdir -p '{new}/{LIBRARY}' && cd '{new}/{LIBRARY}' && tar -x -f -"], stdin=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=p.stdin, mode='w|', format=tarfile.GNU_FORMAT) as t:
            for name, src in files:
                data = src if isinstance(src, bytes) else open(src, 'rb').read()
                i = tarfile.TarInfo(name); i.size, i.mode, i.mtime = len(data), 0o644, int(time.time()); t.addfile(i, io.BytesIO(data))
                sums.append(f'{hashlib.sha256(data).hexdigest()}  {name}\n'); done += len(data)
                if time.time() - said > 1: said = time.time(); print(f'\r  {size(done)} of {size(total)}', end='', flush=True)
        p.stdin.close()
    except BrokenPipeError: pass
    if p.wait(): stop('the connection broke. The library on the tablet is as it was. Run it again.')
    print(f'\r  {size(done)} copied. Checking every file...')
    if ssh(host, f"cd '{new}/{LIBRARY}' && sha256sum -c - > /tmp/library-check", input=''.join(sums).encode()).returncode:
        print(ssh(host, "grep -v ': OK$' /tmp/library-check | head -5").stdout.decode()); stop("some files didn't arrive whole. The library on the tablet is as it was. Run it again.")

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('tablet', nargs='?', help="the tablet's name in ~/.ssh/config, or root@10.11.99.1"); a.add_argument('--check', action='store_true')
    a.add_argument('--from', dest='source', help="Readest's folder, if you moved it"); a = a.parse_args()
    if not a.check and not a.tablet: stop('which tablet? For example: python3 library-to-tablet.py root@10.11.99.1')
    if sys.platform != 'darwin' and not a.source: stop('this works only on a Mac, with a standard Readest installation.')
    books = find_library(a.source); files, n = plan(books)
    print(f"Readest library on this Mac: {books}\n")
    print(f"  {n['books']} books to copy, {size(n['bytes'])}\n  {n['highlights']} highlights, {n['notes']} with a note")
    if n['cloud']: print(f"  {n['cloud']} books aren't downloaded on this Mac: they show on the tablet, and download when you tap them")
    if n['pdf']: print(f"  {n['pdf']} PDFs or other files that Readest Lite can't open: listed, {SKIP}")
    if n['missing']: print(f"  {len(n['missing'])} books have no file here or in the cloud: " + ', '.join(n['missing'][:5]))
    if a.check: return print('\nNothing was copied.')
    if subprocess.run(['pgrep', '-xi', 'readest'], stdout=subprocess.DEVNULL).returncode == 0: stop('Readest is open on this Mac. Let it finish syncing, quit it, and run this again.')
    there = ask(a.tablet, f"for p in /proc/[0-9]*/cmdline; do tr '\\0' ' ' < $p 2>/dev/null | grep -q '^[^ ]*/readest-lite/readest-lite' && echo running && break; done; "
                f"[ -e /home/root/xovi/exthome/appload/readest-lite/run.sh ] && echo installed; [ -e {DATA} ] && echo old; df -Pk /home | awk 'NR>1 {{print \"free\", $(NF-2)}}'",
                f"I couldn't reach the tablet. Is it plugged in and awake, and does `ssh {a.tablet}` work?").split('\n')
    if 'running' in there: stop("Readest Lite is open on the tablet. Close it from AppLoad's bar, wait a minute, and run this again.")
    if 'installed' not in there: stop("Readest Lite isn't installed on the tablet yet. Install it first.")
    free = int(next(x for x in there if x.startswith('free ')).split()[1]) * 1024
    if free < n['bytes'] + 300e6: stop(f"the tablet has {size(free)} free, and this needs {size(n['bytes'] + 300e6)}.")
    old = f"{DATA}.before-{time.strftime('%Y-%m-%d-%H%M')}" if 'old' in there else ''
    print(f'\nThe tablet has {size(free)} free.' + (f"\nWhat Readest Lite has there now moves to {old}." if old else ''))
    if input('Copy the library? (y/n) ').strip().lower() not in ('y', 'yes'): return print('Nothing was copied.')
    send(a.tablet, files, n['bytes'])
    keep = f"for f in Import flight-sign; do [ -e {DATA}/$f ] && cp -a {DATA}/$f {DATA}.new/; done; mv {DATA} {old} && " if old else ''
    ask(a.tablet, f'{keep}mv {DATA}.new {DATA} && sync', f'the last step failed. The books are in {DATA}.new on the tablet.' + (f' The old library is in {DATA} or {old}.' if old else ''))
    print(f"""
Done. Now on the tablet:
  1. Open Readest Lite from AppLoad. Your shelf should be there already.
  2. In the library, open the menu, tap Sign In, and use the same account as on this Mac.
Books that are here won't download again.""")

if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt: stop('you stopped it. The library on the tablet is as it was.')
