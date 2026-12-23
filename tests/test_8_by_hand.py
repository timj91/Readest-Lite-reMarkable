"""Setting up on the tablet by touch alone: importing with the + button, signing in on the
on-screen keyboard."""
import os, time, unittest
import standin as S, fixtures as F
from cloud import Cloud

if S.PRO:
    KEYS = {c: (int((38 + 72.5 * i) / .45), 1709) for i, c in enumerate('qwertyuiop')} | {'.': (1162, 2091)}
    KEYS |= {c: (int((61 + 75.8 * i) / .45), 1836) for i, c in enumerate('asdfghjkl')} | {c: (int((137 + 76 * i) / .45), 1964) for i, c in enumerate('zxcvbnm')}
    AT = [(112, 2091), (76, 1800), (112, 2104)]   # symbols, @, letters
    PLUS, FILE, BOOK, IMPORT, SIGN_IN, EMAIL, PASSWORD, GO = (1076, 44), (1068, 153), (200, 310), (1200, 2078), (810, 1453), (810, 808), (810, 1008), (810, 1135)
elif S.SMALL:
    KEYS = {c: (74 + 139.4 * i, 1422) for i, c in enumerate('qwertyuiop')} | {c: (114 + 146.8 * i, 1550) for i, c in enumerate('asdfghjkl')} | {c: (262 + 146.8 * i, 1677) for i, c in enumerate('zxcvbnm')} | {'.': (1004, 1804)}
    AT = [(98, 1804), (68, 1510), (98, 1816)]
    PLUS, FILE, BOOK, IMPORT, SIGN_IN, EMAIL, PASSWORD, GO = (860, 44), (852, 153), (200, 310), (1039, 1788), (702, 1308), (702, 808), (702, 1008), (702, 1135)
else:
    KEYS = {c: (52 + 94.4 * i, 1190) for i, c in enumerate('qwertyuiop')} | {c: (64 + 103 * i, 1333) for i, c in enumerate('asdfghjkl')} | {c: (174 + 101 * i, 1477) for i, c in enumerate('zxcvbnm')} | {'.': (674, 1620)}
    AT = [(68, 1620), (46, 1290), (68, 1634)]
    PLUS, FILE, BOOK, IMPORT, SIGN_IN, EMAIL, PASSWORD, GO = (450, 58), (440, 186), (200, 346), (700, 1602), (477, 1276), (460, 908), (460, 1074), (460, 514)

def type_(a, text):
    for ch in text:
        if ch == '@': a.tap(*AT[0]); time.sleep(1.2); a.tap(*AT[1]); time.sleep(.6); a.tap(*AT[2]); time.sleep(1.2)
        else: a.tap(*KEYS[ch]); time.sleep(.35)

class ByHand(unittest.TestCase):
    def test_import_from_the_import_folder(self):
        d = F.fresh(None, 'by-hand'); os.makedirs(d + '/Import'); F.epub(d + '/Import/One book.epub', 5, 'One Book')
        with S.AppLoad(d) as a:
            a.settle(need=2, quiet=4); a.do(a.tap, *PLUS); a.do(a.tap, *FILE); a.shot('import-picker'); a.do(a.tap, *BOOK); a.shot('import-picked'); a.tap(*IMPORT)
            time.sleep(8); a.shot('import-done'); a.term()
        self.assertEqual([b['title'] for b in S.library(d)], ['One Book'])

    def sign_in(self, a, password):
        a.settle(need=2, quiet=4); a.do(a.tap, *SIGN_IN); time.sleep(3); a.do(a.tap, *EMAIL); type_(a, 'test@example.com')
        a.do(a.tap, *PASSWORD); type_(a, password); time.sleep(1); a.shot('sign-in-typed'); a.tap(*GO); time.sleep(8)

    def test_sign_in_by_typing_and_get_the_library(self):
        mac = F.moby('hand-mac'); b = S.library(mac)[0]
        with Cloud('hand') as c:
            c.push(books=[{**b, 'uploadedAt': b['createdAt']}]); d = F.fresh(None, 'hand-tablet')
            with S.AppLoad(d, env=c.env(signed_in=False)) as a: self.sign_in(a, 'readingroom'); time.sleep(6); a.shot('signed-in'); a.term()
            self.assertIn('ok POST /auth/v1/token?grant_type=password', c.state()['log']); self.assertEqual([x['title'] for x in S.library(d)], ['Moby-Dick'])
            with S.AppLoad(d, env=c.env(signed_in=False)) as a:   # and it stays signed in
                n = len(c.state()['log']); a.settle(need=2, quiet=6); a.term(); self.assertTrue([l for l in c.state()['log'][n:] if '/api/sync' in l])

    def test_a_wrong_password_says_so(self):
        with Cloud('wrong') as c:
            d = F.fresh(None, 'wrong')
            with S.AppLoad(d, env=c.env(signed_in=False)) as a:
                self.sign_in(a, 'reading'); a.shot('wrong-password'); self.assertIsNone(a.app.poll())
            self.assertTrue([l for l in c.state()['log'] if 'grant_type=password' in l], 'it never asked the server'); self.assertEqual([l for l in c.state()['log'] if '/api/sync' in l], [])
