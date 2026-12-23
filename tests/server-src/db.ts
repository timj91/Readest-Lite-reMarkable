// An in-memory stand-in for the Supabase client, with what Readest's sync route asks of it.
// `books` rows get synced_at = now on every write, as the books_set_synced_at trigger does.
type Row = Record<string, any>;
export const tables: Record<string, Row[]> = {};
const T = (t: string) => (tables[t] ??= []);
let last = 0;
const stamp = () => new Date((last = Math.max(Date.now(), last + 1))).toISOString();
const iso = (v: any) => (typeof v === 'string' && /^\d{4}-\d\d-\d\dT/.test(v) ? new Date(v).getTime() : v);
const cmp = (a: any, op: string, b: any) => {
  if (a == null) return op === 'is' ? b === null : false;
  const [x, y] = [iso(a), iso(b)];
  return op === 'eq' ? String(x) === String(y) : op === 'gt' ? x > y : op === 'lt' ? x < y : op === 'is' ? false : (() => { throw Error('op ' + op); })();
};
// or(): `a.eq.1,b.gt.2` or `and(a.eq.1,b.eq.2),and(...)`
const split = (s: string) => { const out: string[] = []; let d = 0, c = ''; for (const ch of s) { if (ch === '(') d++; if (ch === ')') d--; if (ch === ',' && !d) { out.push(c); c = ''; } else c += ch; } out.push(c); return out; };
const term = (r: Row, s: string): boolean => {
  if (s.startsWith('and(')) return split(s.slice(4, -1)).every((x) => term(r, x));
  const [, k, op, v] = s.match(/^(\w+)\.(\w+)\.(.*)$/)!;
  return cmp(r[k!], op!, v === 'null' ? null : v);
};
class Query implements PromiseLike<any> {
  tests: ((r: Row) => boolean)[] = []; sorts: [string, boolean][] = []; span?: [number, number]; act: any = null;
  constructor(public t: string) {}
  select() { return this; }
  eq(k: string, v: any) { this.tests.push((r) => cmp(r[k], 'eq', v)); return this; }
  gt(k: string, v: any) { this.tests.push((r) => cmp(r[k], 'gt', v)); return this; }
  lt(k: string, v: any) { this.tests.push((r) => cmp(r[k], 'lt', v)); return this; }
  in(k: string, v: any[]) { this.tests.push((r) => v.includes(r[k])); return this; }
  not(k: string, _op: string, _v: any) { this.tests.push((r) => r[k] != null); return this; }
  or(s: string) { this.tests.push((r) => split(s).some((x) => term(r, x))); return this; }
  order(k: string, o?: any) { this.sorts.push([k, o?.ascending !== false]); return this; }
  range(a: number, b: number) { this.span = [a, b]; return this; }
  insert(rows: any) { this.act = ['insert', [rows].flat()]; return this; }
  upsert(rows: any, o: any) { this.act = ['upsert', [rows].flat(), o.onConflict.split(',')]; return this; }
  update(v: any) { this.act = ['update', v]; return this; }
  run() {
    const all = T(this.t); const touch = (r: Row) => { if (this.t === 'books') r.synced_at = stamp(); return r; };
    const hit = () => all.filter((r) => this.tests.every((f) => f(r)));
    if (this.act?.[0] === 'insert') { const n = this.act[1].map((r: Row) => touch({ ...r })); all.push(...n); return n; }
    if (this.act?.[0] === 'upsert') {
      const [, rows, keys] = this.act; const cols = new Set(rows.flatMap(Object.keys));
      return rows.map((r: Row) => { // a bulk upsert writes every column any row names
        const full = Object.fromEntries([...cols].map((c: any) => [c, r[c] ?? null]));
        const old = all.find((x) => keys.every((k: string) => x[k] === r[k]));
        if (old) return touch(Object.assign(old, full)); all.push(touch(full)); return full; });
    }
    if (this.act?.[0] === 'update') return hit().map((r) => touch(Object.assign(r, this.act[1])));
    let out = hit();
    for (const [k, up] of [...this.sorts].reverse()) out = out.sort((a, b) => (iso(a[k]) > iso(b[k]) ? 1 : iso(a[k]) < iso(b[k]) ? -1 : 0) * (up ? 1 : -1));
    return this.span ? out.slice(this.span[0], this.span[1] + 1) : out;
  }
  then(ok: any, no: any): any {
    return new Promise((res) => { try { res({ data: this.run().map((r: Row) => structuredClone(r)), error: null }); } catch (e: any) { res({ data: null, error: { message: String(e) } }); } }).then(ok, no);
  }
}
export const client = (user: string) => ({
  from: (t: string) => new Query(t),
  rpc: async (f: string, { p_rows }: any) => {
    if (f !== 'upsert_stat_pages') return { error: { message: 'no function ' + f } };
    for (const p of p_rows) {
      const old = T('stat_pages').find((r) => r.user_id === user && r.book_hash === p.book_hash && r.page === p.page && r.start_time === p.start_time);
      if (!old) T('stat_pages').push({ ...p, user_id: user, updated_at: stamp() });
      else if (p.duration > old.duration) Object.assign(old, p, { updated_at: stamp() });
    }
    return { error: null };
  },
});
