"""Makes what the tests start from, in LITE_OUT/fixtures: sample books and data folders."""
import colorsys, hashlib, io, json, os, random, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont
import standin as S

FIX = os.path.join(S.OUT, 'fixtures')
MOBY = os.path.join(S.HERE, 'books', 'moby-dick.epub')
CH1 = 'epubcfi(/6/14!/4/2,/2,/8/2/1:0)'
COLORS = [tuple(int(255 * x) for x in colorsys.hls_to_rgb((i * .137) % 1, .42, .45)) for i in range(461)]

def title(i):
    return f"{['River','Mountain','Harbor','Orchard','Lantern'][i % 5]} {['Notes','Stories','Studies'][i % 3]} {i:03}"

def epub(path, i, name=None, paragraphs=60):
    t = name or title(i); x = '<?xml version="1.0" encoding="utf-8"?>'
    im = Image.new('RGB', (400, 600), COLORS[i]); f = ImageFont.truetype(f'{S.APP}/fonts/NotoSerif-Regular.ttf', 60)
    for n, w in enumerate(t.split()): ImageDraw.Draw(im).text((200, 150 + n * 90), w, font=f, fill='white', anchor='mm')
    cover = io.BytesIO(); im.save(cover, 'PNG')
    body = ''.join(f'<p>Paragraph {n} of {t}. This is filler text for a library test, long enough to fill a line or two.</p>' for n in range(paragraphs))
    ns = 'xmlns="http://www.w3.org/1999/xhtml"'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('mimetype', 'application/epub+zip', zipfile.ZIP_STORED)
        z.writestr('META-INF/container.xml', x + '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="c.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr('c.opf', x + f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="i"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="i">sample-{t}</dc:identifier><dc:title>{t}</dc:title><dc:creator>Sample Author {i % 40}</dc:creator><dc:language>en</dc:language></metadata><manifest><item id="n" href="n.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="a" href="a.xhtml" media-type="application/xhtml+xml"/><item id="cv" href="c.png" media-type="image/png" properties="cover-image"/></manifest><spine><itemref idref="a"/></spine></package>')
        z.writestr('n.xhtml', x + f'<html {ns} xmlns:epub="http://www.idpf.org/2007/ops"><head><title>n</title></head><body><nav epub:type="toc"><ol><li><a href="a.xhtml">Chapter 1</a></li></ol></nav></body></html>')
        z.writestr('a.xhtml', x + f'<html {ns}><head><title>{t}</title></head><body><h1>Chapter 1</h1>{body}</body></html>')
        z.writestr('c.png', cover.getvalue())
    return cover.getvalue()

def seeded(n):
    """A data folder with n books already in the library, `home-n`."""
    d = f'{FIX}/home-{n}'
    if os.path.exists(d): return d
    rec = json.load(open(f'{S.HERE}/book-record.json')); t = rec['book']; lib = []; tmp = d + '.new'
    shutil.rmtree(tmp, ignore_errors=True); B = S.books_dir(tmp); os.makedirs(B)
    shutil.copytree(f'{FIX}/home-moby/.config', f'{tmp}/.config')
    for i in range(n):
        p = f'{tmp}/x.epub'; cover = epub(p, i); name = title(i); h = hashlib.md5(name.encode()).hexdigest()
        b = json.loads(json.dumps(t).replace(t['hash'], h))
        b.update(hash=h, metaHash=h[::-1], title=name, sourceTitle=name, originalFilename=name + '.epub',
                 author=f'Sample Author {i % 40}', coverHash=hashlib.md5(cover).hexdigest())
        b['metadata'].update(title=name, identifier=name)
        for k in ('createdAt', 'updatedAt', 'downloadedAt', 'groupUpdatedAt'):
            if b.get(k): b[k] += i * 1000
        os.makedirs(f'{B}/{h}'); os.rename(p, f'{B}/{h}/{name}.epub'); open(f'{B}/{h}/cover.png', 'wb').write(cover)
        json.dump(rec['config'], open(f'{B}/{h}/config.json', 'w')); lib.append(b)
    json.dump(lib, open(f'{B}/library.json', 'w')); os.rename(tmp, d); return d

def fresh(kind, name):
    """A private copy of a data folder for one test."""
    d = f'{S.OUT}/homes/{name}-{os.getpid()}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(os.path.dirname(d), exist_ok=True)
    if kind: shutil.copytree(f'{FIX}/home-{kind}', d, ignore=shutil.ignore_patterns('pid'))   # else run.sh stops whatever has that number now
    else: os.makedirs(d)
    return d

def moby(name, **view):
    """Moby-Dick in the library, to open at chapter 1; `view` are reading settings."""
    d = fresh('moby', name)
    S.edit(S.settings_path(d), lambda j: j['globalViewSettings'].update(view))
    S.edit(S.config(d), lambda j: j.update(progress=[22, 872], location=CH1))
    return d
