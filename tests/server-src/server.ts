// A local Readest server for the tests: Readest's own sync route (src/pages/api/sync.ts, unchanged)
// over the in-memory tables of db.ts, a sign-in that takes one test account, and file storage in
// memory. Control: GET /_test/state, POST /_test/mode {"mode":"ok|down|error|slow"}, POST /_test/book.
import http from 'node:http';
import { GET, POST } from '@/pages/api/sync';
import { tables } from './db';
const [port] = process.argv.slice(2); const B = `http://localhost:${port}`;
const ACCOUNT = { email: 'test@example.com', password: 'readingroom', id: '11111111-1111-4111-8111-111111111111' };
const files = new Map<string, Buffer>(); const log: string[] = []; const replicas: any[] = []; let mode = 'ok'; let n = 0;
const enc = (o: any) => Buffer.from(JSON.stringify(o)).toString('base64url');
const user = { id: ACCOUNT.id, aud: 'authenticated', role: 'authenticated', email: ACCOUNT.email, app_metadata: { provider: 'email', providers: ['email'] }, user_metadata: {}, identities: [], created_at: '2026-01-01T00:00:00Z', updated_at: '2026-01-01T00:00:00Z' };
const session = () => { const exp = Math.floor(Date.now() / 1000) + 3600; return { access_token: `${enc({ alg: 'HS256', typ: 'JWT' })}.${enc({ sub: user.id, email: user.email, role: 'authenticated', aud: 'authenticated', exp, iat: exp - 3600, session_id: 's', plan: 'free' })}.c2ln`, token_type: 'bearer', expires_in: 3600, expires_at: exp, refresh_token: 'refresh-' + ++n, user }; };
http.createServer(async (req, res) => {
  const chunks: Buffer[] = []; for await (const c of req) chunks.push(c as Buffer); const raw = Buffer.concat(chunks);
  const u = new URL(req.url!, B); const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*' };
  const send = (s: number, o: any) => { res.writeHead(s, { 'Content-Type': 'application/json', ...cors }); res.end(JSON.stringify(o)); };
  const p = u.pathname; const body = () => { try { return JSON.parse(raw.toString()); } catch { return {}; } };
  if (p === '/_test/state') return send(200, { tables, files: [...files].map(([k, v]) => [k, v.length]), log, replicas });
  if (p === '/_test/mode') { mode = body().mode; return send(200, {}); }
  if (p === '/_test/backdate') { const at = new Date(Date.now() - 40 * 86400e3).toISOString(); (tables.books ?? []).slice(0, -1).forEach((r) => (r.synced_at = at)); return send(200, {}); }
  if (p === '/_test/file') { files.set(u.searchParams.get('key')!, raw); return send(200, {}); }
  if (req.method === 'OPTIONS') return send(200, {});
  log.push(`${mode} ${req.method} ${p}${u.search}`);
  if (mode === 'down') return req.socket.destroy();
  if (mode === 'error') return send(500, { error: 'test error' });
  if (mode === 'slow') await new Promise((r) => setTimeout(r, 25000));
  if (p === '/auth/v1/token') { const b = body();
    if (u.searchParams.get('grant_type') === 'refresh_token') return send(200, session());
    if (b.email === ACCOUNT.email && b.password === ACCOUNT.password) return send(200, session());
    return send(400, { code: 400, error_code: 'invalid_credentials', msg: 'Invalid login credentials' }); }
  if (p === '/auth/v1/user') return send(200, user);
  if (p.startsWith('/auth/v1/')) return send(200, {});
  if (p.startsWith('/files/')) { const k = decodeURIComponent(p.slice(7));
    if (req.method === 'PUT') { files.set(k, raw); return send(200, {}); }
    const f = files.get(k); if (!f) return send(404, {}); res.writeHead(200, { 'Content-Length': f.length, ...cors }); return res.end(req.method === 'HEAD' ? undefined : f); }
  if (!req.headers.authorization?.includes('.c2ln')) return send(403, { error: 'Not authenticated' });
  const key = (f: string) => (f.startsWith(ACCOUNT.id) ? f : `${ACCOUNT.id}/${f}`); const url = (k: string) => `${B}/files/${encodeURIComponent(k)}`;
  if (p === '/api/storage/upload') { const k = key(body().fileName); return send(200, { uploadUrl: url(k), fileKey: k, usage: 0, quota: 1e9 }); }
  if (p === '/api/storage/download') { if (req.method === 'POST') return send(200, { downloadUrls: Object.fromEntries(body().fileKeys.map((k: string) => [k, files.has(k) ? url(k) : undefined])) });
    const k = key(u.searchParams.get('fileKey')!); return files.has(k) ? send(200, { downloadUrl: url(k) }) : send(404, { error: 'File not found' }); }
  if (p === '/api/storage/stats') return send(200, { totalFiles: files.size, totalSize: 0, usage: 0, quota: 1e9, usagePercentage: 0, byBookHash: [] });
  if (p === '/api/sync/replicas') { if (req.method === 'POST') { const rows = body().rows ?? []; replicas.push(...rows); return send(200, { rows }); } return send(200, { rows: [] }); }
  if (p === '/api/sync') {
    const r = new Request(u, { method: req.method, headers: req.headers as any, body: req.method === 'POST' ? raw : undefined });
    const out = await (req.method === 'POST' ? POST : GET)(r as any); return send(out.status, await out.json()); }
  send(404, { error: 'not in the test server' });
}).listen(+port!, '127.0.0.1', () => console.log('up'));
