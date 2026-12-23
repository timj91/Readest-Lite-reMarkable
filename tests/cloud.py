"""The local Readest server (sync-server.mjs) and what an app needs to use it."""
import array, fcntl, json, os, shutil, socket, struct, subprocess, time, urllib.request
import standin as S

def loopback_up():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); r = struct.pack('16sH14x', b'lo', 0)
    f = struct.unpack('16sH14x', fcntl.ioctl(s, 0x8913, r))[1]; fcntl.ioctl(s, 0x8914, struct.pack('16sH14x', b'lo', f | 1))

class Cloud:
    PORT = 8010
    def __init__(self, name):
        loopback_up(); self.url = f'http://localhost:{self.PORT}'
        self.p = subprocess.Popen(['node', f'{S.HERE}/sync-server.mjs', str(self.PORT)], stdout=open(f'{S.OUT}/{name}-server.log', 'w'), stderr=subprocess.STDOUT)
        for _ in range(100):
            try: self.state(); break
            except OSError: time.sleep(.1)
        self.name = name
    def _req(self, path, body=None):
        r = urllib.request.Request(f'http://127.0.0.1:{self.PORT}{path}', data=body, method='POST' if body is not None else 'GET')
        return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=40).read())
    def state(self): return self._req('/_test/state')
    def mode(self, m): self._req('/_test/mode', json.dumps({'mode': m}).encode())
    def backdate(self):
        """All books but the newest were last touched 40 days ago, as in a library in use."""
        self._req('/_test/backdate', b'{}')
    def sign_in(self): return self._req('/auth/v1/token?grant_type=password', b'{"email":"test@example.com","password":"readingroom"}')
    def rows(self, table): return self.state()['tables'].get(table, [])
    def push(self, **body):
        """Another device's push, through the same sync route."""
        r = urllib.request.Request(f'http://127.0.0.1:{self.PORT}/api/sync', data=json.dumps(body).encode(), headers={'Authorization': 'Bearer a.b.c2ln', 'Content-Type': 'application/json'})
        return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r).read())
    def env(self, signed_in=True):
        """Points the app at this server; signed in as its own sign-in leaves it (readest-lite's parity/backend.py)."""
        rt = dict(supabaseUrl=self.url, supabaseAnonKey='anon', apiBaseUrl=self.url, objectStorageType='s3', selfHosted=True)
        js = f'window.__READEST_RUNTIME_CONFIG = {json.dumps(rt)};\n'
        if signed_in:
            s = self.sign_in(); k = {'sb-localhost-auth-token': json.dumps(s), 'token': s['access_token'], 'refresh_token': s['refresh_token'], 'user': json.dumps(s['user'])}
            js += "try { if (window === window.top && !localStorage.getItem('sb-localhost-auth-token')) for (const [k, v] of Object.entries(%s)) localStorage.setItem(k, v); } catch {}\n" % json.dumps(k)
        p = f'{S.OUT}/{self.name}-init.js'; open(p, 'w').write(js); return {'BLITZ_TAURI_INIT': p}
    def wait(self, what, timeout=40):
        t = time.time()
        while time.time() - t < timeout:
            v = what(self)
            if v: return v
            time.sleep(.3)
        raise AssertionError('the server never got there: ' + '\n'.join(self.state()['log'][-12:]))
    def __enter__(self): return self
    def __exit__(self, *a): self.p.kill(); self.p.wait()
