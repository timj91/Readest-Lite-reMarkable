import path from 'node:path'; import { createRequire } from 'node:module';
const A = process.argv[2]; const req = createRequire(path.join(A, 'node_modules/x.js'));
const esbuild = (await import(process.argv[3])).default; const here = import.meta.dirname;
const fake = {
  '@/utils/supabase': `import {client} from ${JSON.stringify(here + '/db.ts')}; const U='11111111-1111-4111-8111-111111111111'; export const createSupabaseClient=()=>client(U); export const createSupabaseAdminClient=()=>client(U); export const supabase=client(U);`,
  '@/utils/access': `export const validateUserAndToken=async(h)=>h?{user:{id:'11111111-1111-4111-8111-111111111111'},token:h}:{};`,
  '@/libs/syncThrottle': `export const throttleSync=async()=>null; export const chargeSyncPull=async()=>{};`,
  '@/utils/cors': `export const runMiddleware=async()=>{}; export const corsAllMethods={};`,
  '@/libs/statsArchive': `export const getStatsArchiveEnv=()=>({}); export const readSegment=null, takePage=null, toWireStatPage=null; export class SegmentUnavailableError extends Error{}`,
  'next/server': `export const NextRequest=Request; export const NextResponse=Response;`,
};
await esbuild.build({ entryPoints: [here + '/server.ts'], bundle: true, platform: 'node', format: 'esm', outfile: process.argv[4], tsconfig: A + '/tsconfig.json', logLevel: 'error',
  banner: { js: '// Built from readest/readest (AGPL-3.0) src/pages/api/sync.ts and the test server beside it.\nimport{createRequire}from"node:module";const require=createRequire(import.meta.url);' },
  plugins: [{ name: 'fake', setup(b) { b.onResolve({ filter: /^(@\/|next\/server)/ }, (a) => fake[a.path] ? { path: a.path, namespace: 'fake' } : a.path.startsWith('@/') ? b.resolve('./' + a.path.slice(2), { resolveDir: A + '/src', kind: a.kind }) : null);
    b.onLoad({ filter: /.*/, namespace: 'fake' }, (a) => ({ contents: fake[a.path], loader: 'ts', resolveDir: A })); } }] });
