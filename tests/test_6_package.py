"""The folder that goes on the tablet."""
import json, os, struct, subprocess, unittest
from PIL import Image
import standin as S

class Package(unittest.TestCase):
    def test_the_program_is_static(self):
        b = open(S.APP + '/readest-lite', 'rb').read(4096); big = S.MODEL.arm == 64
        self.assertEqual(b[:5], b'\x7fELF\x02' if big else b'\x7fELF\x01'); self.assertEqual(struct.unpack_from('<H', b, 18)[0], 183 if big else 40)
        off, size, n = (struct.unpack_from('<Q', b, 32)[0], *struct.unpack_from('<HH', b, 54)) if big else (struct.unpack_from('<I', b, 28)[0], *struct.unpack_from('<HH', b, 42))
        kinds = [struct.unpack_from('<I', b, off + i * size)[0] for i in range(n)]; self.assertNotIn(3, kinds, 'needs a loader the tablet may lack'); self.assertNotIn(2, kinds)

    def test_the_manifest_is_what_appload_reads(self):
        m = json.load(open(S.APP + '/external.manifest.json')); self.assertIs(m['qtfb'], True); self.assertTrue(m['name'])
        p = os.path.join(S.APP, m['application']); self.assertTrue(os.access(p, os.X_OK)); Image.open(S.APP + '/icon.png').verify()
        for f in ('run.sh', 'readest-lite'): self.assertTrue(os.access(f'{S.APP}/{f}', os.X_OK))

    def test_the_start_script(self):
        t = open(S.APP + '/run.sh').read(); self.assertTrue(t.startswith('#!/bin/sh\n')); self.assertNotIn('\r', t)
        self.assertEqual(subprocess.run(['dash', '-n', S.APP + '/run.sh']).returncode, 0)
        self.assertRegex(t, r'(?m)^exec ', 'AppLoad would close the script and leave the app')

    def test_a_second_start_keeps_the_settings(self):
        d = '/tmp/keep'; e = {'PATH': os.environ['PATH'], 'READEST_LITE_DATA': d, 'READEST_LITE_MODEL': '/tmp/m', 'READEST_LITE_RUNNER': 'true'}; open('/tmp/m', 'w').write('reMarkable Ferrari')
        for _ in range(2):
            subprocess.run([S.APP + '/run.sh'], env=e, check=True); p = S.settings_path(d)
            if _ == 0: self.assertTrue(json.load(open(p))['globalViewSettings']['isColorEink']); open(p, 'w').write('{"mine": 1}')
        self.assertEqual(open(p).read(), '{"mine": 1}')

    def test_the_start_script_knows_every_model(self):
        for name, kernel in [(n, m.kernel) for n, m in S.MODELS.items()]:
            m = S.MODELS[name]; d = '/tmp/model-' + kernel.replace(' ', '-'); f = d + '.txt'; open(f, 'w').write(kernel + '\n')
            e = {'PATH': os.environ['PATH'], 'READEST_LITE_DATA': d, 'READEST_LITE_MODEL': f, 'READEST_LITE_RUNNER': 'sh -c env'}
            subprocess.run([S.APP + '/run.sh'], env=e, check=True); got = dict(l.split('=', 1) for l in open(d + '/readest-lite.log').read().splitlines() if '=' in l)
            self.assertEqual((got['BLITZ_TAURI_SIZE'], float(got['BLITZ_TAURI_SCALE'])), (f'{m.w}x{m.h}', m.scale), name)
            self.assertIs(json.load(open(S.settings_path(d)))['globalViewSettings']['isColorEink'], m.color, name)

    def test_messages_match_apploads_header(self):
        h = os.environ.get('APPLOAD_SRC', '')
        if not os.path.exists(h + '/src/qtfb/common.h'): self.skipTest('set APPLOAD_SRC to a checkout of rm-appload v0.6.0')
        open('/tmp/o.cpp', 'w').write('''#include <cstdio>
#include <cstddef>
#include "common.h"
using namespace qtfb; int main(){ClientMessage c{};c.type=2;c.customInit={7,2,1620,2160};fwrite(&c,1,sizeof c,stdout);c={};c.type=1;c.update={1,10,20,30,40};fwrite(&c,1,sizeof c,stdout);
ServerMessage s{};s.type=4;s.userInput={0x10,5,1,2,3};fwrite(&s,1,sizeof s,stdout);s={};s.type=0;s.init={9,99};fwrite(&s,1,sizeof s,stdout);}''')
        arm = S.MODEL.arm == 32   # a size_t is shorter there
        subprocess.run([*(['arm-linux-gnueabihf-g++', '-static'] if arm else ['g++']), '-I', h + '/src/qtfb', '/tmp/o.cpp', '-o', '/tmp/o'], check=True, capture_output=True); o = subprocess.run([S.QEMU, '/tmp/o'] if arm else ['/tmp/o'], capture_output=True).stdout
        self.assertEqual(o, struct.pack('=B3xiBxHH10x', 2, 7, 2, 1620, 2160) + struct.pack('=B3x5i', 1, 1, 10, 20, 30, 40)
                         + (struct.pack('=B3x5i', 4, 0x10, 5, 1, 2, 3) + struct.pack('=B3xiI12x', 0, 9, 99) if arm else
                            struct.pack('=B7x5i4x', 4, 0x10, 5, 1, 2, 3) + struct.pack('=B7xi4xQ8x', 0, 9, 99)))
