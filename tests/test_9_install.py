"""install.sh, on a made-up tablet: what it checks, and that it installs only when all is well."""
import hashlib, os, shutil, subprocess, tarfile, unittest
import standin as S
SCRIPT = f'{S.HERE}/../scripts/install.sh'
APPS, DATA, VELLUM = '/home/root/xovi/exthome/appload', '/home/root/readest-lite', '/home/root/.vellum/lib/apk/db'
FILE = S.place('readest-lite-paper-pro.tar.gz', 'readest-lite-paper-pro.tar.gz', 'readest-lite-rm1-rm2.tar.gz')

class Install(unittest.TestCase):
    def setUp(self):
        for d in ('/home', '/sys'): subprocess.run(['mount', '-t', 'tmpfs', 'tmpfs', d], check=True)
        for d in (APPS, VELLUM, '/home/root/xovi/extensions.d', '/sys/devices/soc0', '/tmp/bin', '/tmp/pid', '/tmp/mac'): os.makedirs(d)
        subprocess.run(['busybox', '--install', '-s', '/tmp/bin'], check=True)   # the tablet's own small tools
        self.write('/tmp/ssh', '''#!/bin/sh
# with /tmp/lock: "NAME KEY" is the only name the tablet connected answers to, and the key it knows
key=none batch=
while :; do
	case $1 in
	-G) echo "user root"; case $2 in move | paperpro) echo "hostname 10.11.99.1" ;; *) echo "hostname $2" ;; esac; exit ;;
	-o) [ "$2" != BatchMode=yes ] || batch=1; shift 2 ;;
	-i) key=$2; shift 2 ;;
	*) break ;;
	esac
done
name=$1; shift
[ ! -e /tmp/away ] || exit 255
if [ -e /tmp/lock ]; then
	read -r right known < /tmp/lock
	case $name in root@10.11.99.1 | "$right") ;; *) exit 255 ;; esac
	if [ "$name $key" != "$right none" ] && [ "$key" != "$known" ]; then [ -z "$batch" ] || exit 255; echo "asked $name" >> /tmp/asked; fi
fi
PATH=/tmp/bin /tmp/bin/sh -c "pidof() { cat /tmp/pid/\\$1 2>/dev/null; }; $*"
r=$?
cat > /dev/null   # as ssh does: it takes all the input there is
exit $r
''', 0o755)
        self.write('/tmp/os', ''); subprocess.run(['mount', '--bind', '/tmp/os', '/etc/os-release'], check=True)
        self.write('/sys/devices/soc0/machine', S.MODEL.kernel + '\n'); self.os('3.29.0.148'); self.appload('0.6.0-r2')
        # AppLoad is running: its file is loaded into the tablet's own interface
        shutil.copy(subprocess.run(['gcc', '-print-file-name=libm.so.6'], capture_output=True, text=True).stdout.strip(), '/tmp/appload.so')
        x = subprocess.Popen(['/bin/sleep', '300'], env={'LD_PRELOAD': '/tmp/appload.so'}); self.addCleanup(x.wait); self.addCleanup(x.kill); self.write('/tmp/pid/xochitl', str(x.pid))
        shutil.copy(SCRIPT, '/tmp/mac'); self.package()

    def write(self, p, text, mode=0o644): open(p, 'w').write(text); os.chmod(p, mode)
    def os(self, v): self.write('/tmp/os', f'ID=codex\nIMG_VERSION="{v}"\n')
    def appload(self, v):
        self.write('/home/root/xovi/extensions.d/appload.so', 'x'); self.write(VELLUM + '/installed', f'C:Q1\nP:xovi\nV:1.0-r0\n\nC:Q2\nP:appload\nV:{v}\n\nP:zig\nV:9.9-r0\n' if v else '')

    def package(self):
        """The real download, but with a small file in place of the program."""
        d = '/tmp/p/readest-lite'; shutil.rmtree('/tmp/p', ignore_errors=True); shutil.copytree(S.APP, d, ignore=shutil.ignore_patterns('readest-lite', 'fonts')); self.write(d + '/readest-lite', 'new', 0o755)
        self.write(d + '/SHA256SUMS', ''.join(f"{hashlib.sha256(open(f'{d}/{f}', 'rb').read()).hexdigest()}  {f}\n" for f in sorted(os.listdir(d)) if f != 'SHA256SUMS'))
        with tarfile.open(f'/tmp/mac/{FILE}', 'w:gz') as t: t.add(d, 'readest-lite')
        self.write('/tmp/mac/SHA256SUMS', f"{hashlib.sha256(open(f'/tmp/mac/{FILE}', 'rb').read()).hexdigest()}  {FILE}\n")

    def run_it(self, *a, answer='y\n', shell='dash'):
        r = subprocess.run([shell, '/tmp/mac/install.sh', *a], input=answer, capture_output=True, text=True, env={'PATH': os.environ['PATH'], 'HOME': '/tmp/mac', 'INSTALL_SSH': '/tmp/ssh', 'INSTALL_SITE': 'file:///tmp/site'})
        return r.returncode, r.stdout + r.stderr

    def stops(self, *words):
        code, said = self.run_it(); self.assertEqual(code, 1, said); [self.assertIn(w, said) for w in words]; self.assertFalse(os.path.exists(APPS + '/readest-lite'), said); self.assertFalse(os.path.exists('/home/root/readest-lite.install'))

    def test_it_stops_when_the_tablet_is_not_ready(self):
        for shell in ('dash', 'bash'):
            code, said = self.run_it('--check', shell=shell); self.assertEqual(code, 0, said); self.assertIn('The tablet is ready', said); self.assertNotIn('UNSURE', said); self.assertIn('OK       AppLoad: 0.6.0', said)
        self.assertEqual(os.listdir(APPS), [])
        self.appload('0.5.10-r1'); self.stops('STOP     AppLoad: 0.5.10, and this app needs 0.6.0', 'Nothing was installed')
        self.appload(None); code, said = self.run_it('--check'); self.assertIn("UNSURE   AppLoad: installed, but the version wasn't found", said)
        self.appload('0.10.0-r0'); code, said = self.run_it('--check'); self.assertEqual(code, 0); self.assertIn('UNSURE   AppLoad: 0.10.0', said); self.appload('0.6.0-r2')
        os.unlink('/home/root/xovi/extensions.d/appload.so'); self.stops('STOP     AppLoad: not installed', 'reManager'); self.appload('0.6.0-r2')
        self.os('3.30.1.2'); code, said = self.run_it('--check'); self.assertIn('UNSURE   OS: 3.30.1.2', said); self.os('3.28.0.9')
        self.write('/tmp/pid/readest-lite', '1'); self.stops('STOP     Readest Lite is open'); os.unlink('/tmp/pid/readest-lite')
        self.write('/tmp/pid/xochitl', ''); code, said = self.run_it('--check'); self.assertIn("UNSURE   AppLoad isn't running", said)
        self.write('/sys/devices/soc0/machine', 'toaster\n'); self.stops('not one this app knows'); self.write('/tmp/away', ''); self.stops("The tablet didn't answer"); os.unlink('/tmp/away')
        shutil.move('/home/root/xovi', '/tmp/xovi'); code, said = self.run_it(); self.assertEqual(code, 1); self.assertIn('STOP     XOVI and AppLoad: not installed', said); self.assertFalse(os.path.exists('/home/root/xovi'))

    def test_it_uses_an_ssh_key(self):
        os.makedirs('/tmp/mac/.ssh'); self.write('/tmp/mac/.ssh/config', 'Host *\n  ServerAliveInterval 5\nHost github.com jeeves\n  User me\nHost move paperpro   # the tablets\n  HostName 10.11.99.1\n  IdentityFile ~/.ssh/rm\n'); self.write('/tmp/mac/key', 'k')
        asked = lambda: os.path.exists('/tmp/asked') and (open('/tmp/asked').read(), os.unlink('/tmp/asked'))[0]
        for shell in ('dash', 'bash'):
            for name in ('move', 'paperpro'):   # both share the address, and only the one connected answers to its name
                self.write('/tmp/lock', f'{name} /tmp/mac/key\n'); code, said = self.run_it('--check', shell=shell); self.assertEqual((code, asked()), (0, False), said); self.assertIn(f'at {name}, with your SSH key', said); self.assertNotIn('password', said)
        code, said = self.run_it('--check', 'paperpro'); self.assertEqual((code, asked()), (0, False), said); self.assertIn('at paperpro, with your SSH key', said)
        os.unlink('/tmp/mac/.ssh/config'); code, said = self.run_it('-i', '/tmp/mac/key'); self.assertEqual((code, asked()), (0, False), said); self.assertIn('Installed.', said)
        code, said = self.run_it('--check'); self.assertEqual(code, 0, said); self.assertIn("If it asks for a password", said); self.assertIn('asked root@10.11.99.1', asked())
        code, said = self.run_it('-i', '/tmp/mac/nokey'); self.assertEqual(code, 2); self.assertIn('no key file /tmp/mac/nokey', said)
        self.write('/tmp/away', ''); code, said = self.run_it(); self.assertEqual(code, 1); self.assertIn('sh install.sh NAME', said)

    def test_it_installs_and_updates(self):
        code, said = self.run_it(answer='n\n'); self.assertEqual((code, os.listdir(APPS)), (0, [])); self.assertIn('Install Readest Lite', said)
        code, said = self.run_it(); self.assertEqual(code, 0, said); self.assertIn('Installed.', said); self.assertEqual(open(APPS + '/readest-lite/readest-lite').read(), 'new'); self.assertTrue(os.access(APPS + '/readest-lite/run.sh', os.X_OK))
        # an update takes the old files away and leaves the library, other apps, and nothing else
        self.write(APPS + '/readest-lite/readest-lite', 'old'); self.write(APPS + '/readest-lite/gone', ''); os.makedirs(APPS + '/other'); os.makedirs(DATA); self.write(DATA + '/book', 'b')
        good = open(f'/tmp/mac/{FILE}', 'rb').read(); open(f'/tmp/mac/{FILE}', 'wb').write(good[:-9]); code, said = self.run_it(); self.assertEqual(code, 1); self.assertIn('checksum is wrong', said); self.assertEqual(open(APPS + '/readest-lite/readest-lite').read(), 'old')
        # AppLoad without any apps yet has no folder for them
        shutil.move(APPS, '/tmp/apps'); open(f'/tmp/mac/{FILE}', 'wb').write(good); code, said = self.run_it('--check'); self.assertEqual(code, 0, said); self.assertFalse(os.path.exists(APPS)); self.assertIn('no apps yet', said)
        code, said = self.run_it(); self.assertEqual(code, 0, said); self.assertEqual(open(APPS + '/readest-lite/readest-lite').read(), 'new'); shutil.rmtree(APPS); shutil.move('/tmp/apps', APPS)
        # without the download beside it, it gets it from the release
        os.unlink(f'/tmp/mac/{FILE}'); code, said = self.run_it(); self.assertEqual(code, 1); self.assertIn('The download failed', said); self.assertEqual(open(APPS + '/readest-lite/readest-lite').read(), 'old')
        os.makedirs('/tmp/site'); open(f'/tmp/site/{FILE}', 'wb').write(good); shutil.move('/tmp/mac/SHA256SUMS', '/tmp/site'); code, said = self.run_it(shell='bash'); self.assertEqual(code, 0, said); self.assertIn('Replace the installed', said)
        self.assertEqual(open(APPS + '/readest-lite/readest-lite').read(), 'new'); self.assertFalse(os.path.exists(APPS + '/readest-lite/gone')); self.assertEqual(sorted(os.listdir(APPS)), ['other', 'readest-lite']); self.assertEqual(open(DATA + '/book').read(), 'b'); self.assertEqual(sorted(os.listdir('/home/root')), ['.vellum', 'readest-lite', 'xovi'])
