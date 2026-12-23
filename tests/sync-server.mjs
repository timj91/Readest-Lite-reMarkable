// Built from readest/readest (AGPL-3.0) src/pages/api/sync.ts and the test server beside it.
import{createRequire}from"node:module";const require=createRequire(import.meta.url);

// server.ts
import http from "node:http";

// ../../../src/readest_readest/apps/readest-app/src/utils/ttsPacks.ts
var namesOf = (value) => Array.isArray(value) ? value.filter((name) => typeof name === "string") : [];
var mergeTTSPacks = (a, b) => {
  if (!a && !b) return void 0;
  const merged = {};
  for (const side of [a, b]) {
    if (!side || typeof side !== "object") continue;
    for (const [dest, names] of Object.entries(side)) {
      if (!Array.isArray(names)) continue;
      merged[dest] = [.../* @__PURE__ */ new Set([...merged[dest] ?? [], ...namesOf(names)])];
    }
  }
  return merged;
};

// fake:next/server
var NextResponse = Response;

// db.ts
var tables = {};
var T = (t) => tables[t] ??= [];
var last = 0;
var stamp = () => new Date(last = Math.max(Date.now(), last + 1)).toISOString();
var iso = (v) => typeof v === "string" && /^\d{4}-\d\d-\d\dT/.test(v) ? new Date(v).getTime() : v;
var cmp = (a, op, b) => {
  if (a == null) return op === "is" ? b === null : false;
  const [x, y] = [iso(a), iso(b)];
  return op === "eq" ? String(x) === String(y) : op === "gt" ? x > y : op === "lt" ? x < y : op === "is" ? false : (() => {
    throw Error("op " + op);
  })();
};
var split = (s) => {
  const out = [];
  let d = 0, c = "";
  for (const ch of s) {
    if (ch === "(") d++;
    if (ch === ")") d--;
    if (ch === "," && !d) {
      out.push(c);
      c = "";
    } else c += ch;
  }
  out.push(c);
  return out;
};
var term = (r, s) => {
  if (s.startsWith("and(")) return split(s.slice(4, -1)).every((x) => term(r, x));
  const [, k, op, v] = s.match(/^(\w+)\.(\w+)\.(.*)$/);
  return cmp(r[k], op, v === "null" ? null : v);
};
var Query = class {
  constructor(t) {
    this.t = t;
  }
  t;
  tests = [];
  sorts = [];
  span;
  act = null;
  select() {
    return this;
  }
  eq(k, v) {
    this.tests.push((r) => cmp(r[k], "eq", v));
    return this;
  }
  gt(k, v) {
    this.tests.push((r) => cmp(r[k], "gt", v));
    return this;
  }
  lt(k, v) {
    this.tests.push((r) => cmp(r[k], "lt", v));
    return this;
  }
  in(k, v) {
    this.tests.push((r) => v.includes(r[k]));
    return this;
  }
  not(k, _op, _v) {
    this.tests.push((r) => r[k] != null);
    return this;
  }
  or(s) {
    this.tests.push((r) => split(s).some((x) => term(r, x)));
    return this;
  }
  order(k, o) {
    this.sorts.push([k, o?.ascending !== false]);
    return this;
  }
  range(a, b) {
    this.span = [a, b];
    return this;
  }
  insert(rows) {
    this.act = ["insert", [rows].flat()];
    return this;
  }
  upsert(rows, o) {
    this.act = ["upsert", [rows].flat(), o.onConflict.split(",")];
    return this;
  }
  update(v) {
    this.act = ["update", v];
    return this;
  }
  run() {
    const all = T(this.t);
    const touch = (r) => {
      if (this.t === "books") r.synced_at = stamp();
      return r;
    };
    const hit = () => all.filter((r) => this.tests.every((f) => f(r)));
    if (this.act?.[0] === "insert") {
      const n2 = this.act[1].map((r) => touch({ ...r }));
      all.push(...n2);
      return n2;
    }
    if (this.act?.[0] === "upsert") {
      const [, rows, keys] = this.act;
      const cols = new Set(rows.flatMap(Object.keys));
      return rows.map((r) => {
        const full = Object.fromEntries([...cols].map((c) => [c, r[c] ?? null]));
        const old = all.find((x) => keys.every((k) => x[k] === r[k]));
        if (old) return touch(Object.assign(old, full));
        all.push(touch(full));
        return full;
      });
    }
    if (this.act?.[0] === "update") return hit().map((r) => touch(Object.assign(r, this.act[1])));
    let out = hit();
    for (const [k, up] of [...this.sorts].reverse()) out = out.sort((a, b) => (iso(a[k]) > iso(b[k]) ? 1 : iso(a[k]) < iso(b[k]) ? -1 : 0) * (up ? 1 : -1));
    return this.span ? out.slice(this.span[0], this.span[1] + 1) : out;
  }
  then(ok, no) {
    return new Promise((res) => {
      try {
        res({ data: this.run().map((r) => structuredClone(r)), error: null });
      } catch (e) {
        res({ data: null, error: { message: String(e) } });
      }
    }).then(ok, no);
  }
};
var client = (user2) => ({
  from: (t) => new Query(t),
  rpc: async (f, { p_rows }) => {
    if (f !== "upsert_stat_pages") return { error: { message: "no function " + f } };
    for (const p of p_rows) {
      const old = T("stat_pages").find((r) => r.user_id === user2 && r.book_hash === p.book_hash && r.page === p.page && r.start_time === p.start_time);
      if (!old) T("stat_pages").push({ ...p, user_id: user2, updated_at: stamp() });
      else if (p.duration > old.duration) Object.assign(old, p, { updated_at: stamp() });
    }
    return { error: null };
  }
});

// fake:@/utils/supabase
var U = "11111111-1111-4111-8111-111111111111";
var createSupabaseClient = () => client(U);
var supabase = client(U);

// ../../../src/readest_readest/apps/readest-app/src/utils/transform.ts
var sanitizeString = (str) => {
  if (!str) return str;
  return str.replace(/\u0000/g, "");
};
var transformBookConfigToDB = (bookConfig, userId) => {
  const {
    bookHash,
    metaHash,
    progress,
    location,
    xpointer,
    rsvpPosition,
    searchConfig,
    viewSettings,
    ttsPacks,
    updatedAt
  } = bookConfig;
  return {
    user_id: userId,
    book_hash: bookHash,
    meta_hash: metaHash,
    location,
    xpointer,
    progress: progress && JSON.stringify(progress),
    rsvp_position: rsvpPosition && JSON.stringify(rsvpPosition),
    search_config: searchConfig && JSON.stringify(searchConfig),
    view_settings: viewSettings && JSON.stringify(viewSettings),
    // Only a book with Read Aloud history writes the column.
    ...ttsPacks ? { tts_packs: JSON.stringify(ttsPacks) } : {},
    updated_at: new Date(updatedAt ?? Date.now()).toISOString()
  };
};
var transformBookToDB = (book, userId) => {
  const {
    hash,
    metaHash,
    format,
    title,
    sourceTitle,
    originalFilename,
    author,
    groupId,
    groupName,
    groupUpdatedAt,
    tags,
    progress,
    readingStatus,
    readingStatusUpdatedAt,
    coverHash,
    coverUpdatedAt,
    pageCount,
    metadata,
    metadataUpdatedAt,
    createdAt,
    updatedAt,
    deletedAt,
    uploadedAt
  } = book;
  return {
    user_id: userId,
    book_hash: hash,
    meta_hash: metaHash,
    format,
    title: sanitizeString(title),
    author: sanitizeString(author),
    group_id: groupId,
    group_name: sanitizeString(groupName),
    group_updated_at: groupUpdatedAt ? new Date(groupUpdatedAt).toISOString() : null,
    tags,
    progress,
    reading_status: readingStatus,
    reading_status_updated_at: readingStatusUpdatedAt ? new Date(readingStatusUpdatedAt).toISOString() : null,
    cover_hash: coverHash ?? null,
    cover_updated_at: coverUpdatedAt ? new Date(coverUpdatedAt).toISOString() : null,
    page_count: pageCount ?? null,
    source_title: sanitizeString(sourceTitle),
    original_filename: sanitizeString(originalFilename),
    metadata: metadata ? sanitizeString(JSON.stringify(metadata)) : null,
    metadata_updated_at: metadataUpdatedAt ? new Date(metadataUpdatedAt).toISOString() : null,
    created_at: new Date(createdAt ?? Date.now()).toISOString(),
    updated_at: new Date(updatedAt ?? Date.now()).toISOString(),
    deleted_at: deletedAt ? new Date(deletedAt).toISOString() : null,
    uploaded_at: uploadedAt ? new Date(uploadedAt).toISOString() : null
  };
};
var transformBookNoteToDB = (bookNote, userId) => {
  const {
    bookHash,
    metaHash,
    id,
    type,
    cfi,
    xpointer0,
    xpointer1,
    page,
    text,
    style,
    color,
    note,
    global,
    ink,
    crosspoint,
    createdAt,
    updatedAt,
    deletedAt
  } = bookNote;
  return {
    user_id: userId,
    book_hash: bookHash,
    meta_hash: metaHash,
    id,
    type,
    cfi,
    xpointer0,
    xpointer1,
    page,
    text: sanitizeString(text),
    style,
    color,
    note,
    global,
    // Absent for other notes, so an upsert never clears stored strokes.
    ink,
    // Absent until a reader or app anchors the highlight for CrossPoint.
    crosspoint,
    created_at: new Date(createdAt ?? Date.now()).toISOString(),
    updated_at: new Date(updatedAt ?? Date.now()).toISOString(),
    // note that only null deleted_at is updated to the database, undefined is not
    deleted_at: deletedAt ? new Date(deletedAt).toISOString() : null
  };
};

// fake:@/utils/access
var validateUserAndToken = async (h) => h ? { user: { id: "11111111-1111-4111-8111-111111111111" }, token: h } : {};

// fake:@/libs/syncThrottle
var throttleSync = async () => null;
var chargeSyncPull = async () => {
};

// fake:@/libs/statsArchive
var getStatsArchiveEnv = () => ({});
var readSegment = null;
var takePage = null;
var toWireStatPage = null;
var SegmentUnavailableError = class extends Error {
};

// ../../../src/readest_readest/apps/readest-app/src/pages/api/sync.ts
var ms = (s) => s ? new Date(s).getTime() : 0;
var readingStatusChanged = (client2, server) => (client2 ?? null) !== (server ?? null);
function resolveReadingStatusMerge(client2, server) {
  return ms(client2.reading_status_updated_at) >= ms(server.reading_status_updated_at) ? {
    reading_status: client2.reading_status,
    reading_status_updated_at: client2.reading_status_updated_at
  } : {
    reading_status: server.reading_status,
    reading_status_updated_at: server.reading_status_updated_at
  };
}
function buildStatusPropagationRow(serverBook, status) {
  return {
    ...serverBook,
    reading_status: status.reading_status,
    reading_status_updated_at: status.reading_status_updated_at
  };
}
function resolveCoverMerge(client2, server) {
  return (client2.cover_hash || client2.cover_updated_at) && ms(client2.cover_updated_at) >= ms(server.cover_updated_at) ? { cover_hash: client2.cover_hash, cover_updated_at: client2.cover_updated_at } : { cover_hash: server.cover_hash, cover_updated_at: server.cover_updated_at };
}
function resolvePageCountMerge(client2, server, clientIsNewer) {
  const [winner, loser] = clientIsNewer ? [client2, server] : [server, client2];
  return winner.page_count ?? loser.page_count ?? null;
}
function keepOmittedNoteColumns(client2, server) {
  const sameText = client2.text === server.text;
  const keptAnchor = sameText ? server.crosspoint : null;
  const keptCfi = sameText && !client2.xpointer0 ? server.cfi : void 0;
  return {
    ...client2,
    cfi: client2.cfi === void 0 ? keptCfi : client2.cfi,
    global: client2.global === void 0 ? server.global : client2.global,
    ink: client2.ink === void 0 ? server.ink : client2.ink,
    crosspoint: client2.crosspoint === void 0 ? keptAnchor : client2.crosspoint
  };
}
function keepOmittedConfigColumns(client2, server) {
  return {
    ...client2,
    rsvp_position: client2.rsvp_position === void 0 ? server.rsvp_position : client2.rsvp_position,
    search_config: client2.search_config === void 0 ? server.search_config : client2.search_config,
    view_settings: client2.view_settings === void 0 ? server.view_settings : client2.view_settings
  };
}
function takesNoteAnchor(client2, server) {
  return !!client2.crosspoint && !server.crosspoint && !server.deleted_at && client2.text === server.text && (!server.cfi || client2.cfi === server.cfi);
}
var parseTTSPacks = (value) => {
  if (!value) return void 0;
  try {
    return typeof value === "string" ? JSON.parse(value) : value;
  } catch {
    return void 0;
  }
};
function resolveTTSPacksMerge(client2, server) {
  const serverPacks = parseTTSPacks(server.tts_packs);
  const merged = mergeTTSPacks(serverPacks, parseTTSPacks(client2.tts_packs));
  const value = merged ? JSON.stringify(merged) : null;
  return { value, changed: value !== (serverPacks ? JSON.stringify(serverPacks) : null) };
}
var pickMetadataFields = (b) => ({
  title: b.title,
  author: b.author,
  tags: b.tags,
  metadata: b.metadata,
  metadata_updated_at: b.metadata_updated_at
});
function resolveMetadataMerge(client2, server, clientRowWins) {
  const clientMs = ms(client2.metadata_updated_at);
  const serverMs = ms(server.metadata_updated_at);
  const clientWins = clientMs === serverMs ? clientRowWins : clientMs > serverMs;
  const winner = clientWins ? client2 : server;
  const loser = clientWins ? server : client2;
  const fields = pickMetadataFields(winner);
  fields.metadata = fields.metadata ?? loser.metadata;
  return fields;
}
var bookMetadataChanged = (a, b) => a.title !== b.title || a.author !== b.author || (a.metadata ?? null) !== (b.metadata ?? null) || JSON.stringify(a.tags ?? null) !== JSON.stringify(b.tags ?? null);
var pickGroupFields = (b) => ({
  group_id: b.group_id,
  group_name: b.group_name,
  group_updated_at: b.group_updated_at
});
var hasGroup = (b) => !!b.group_id || !!b.group_name;
function resolveGroupMerge(client2, server, clientRowWins) {
  const clientMs = ms(client2.group_updated_at);
  const serverMs = ms(server.group_updated_at);
  if (clientMs !== serverMs) return pickGroupFields(clientMs > serverMs ? client2 : server);
  if (hasGroup(client2) !== hasGroup(server)) {
    return pickGroupFields(hasGroup(client2) ? client2 : server);
  }
  return pickGroupFields(clientRowWins ? client2 : server);
}
var bookGroupChanged = (a, b) => (a.group_id ?? null) !== (b.group_id ?? null) || (a.group_name ?? null) !== (b.group_name ?? null);
var latestChangeMs = (rec) => Math.max(ms(rec.updated_at), ms(rec.deleted_at));
function dedupeLatest(records, keys) {
  const keyOf = (rec) => keys.map((k) => rec[k]).filter(Boolean).join("|");
  const latest = /* @__PURE__ */ new Map();
  for (const rec of records) {
    const key = keyOf(rec);
    if (!key) continue;
    const at = latestChangeMs(rec);
    const best = latest.get(key);
    if (!best || at > best.at || at === best.at && !!rec.deleted_at && !best.rec.deleted_at) {
      latest.set(key, { rec, at });
    }
  }
  return records.filter((rec) => {
    const key = keyOf(rec);
    return !key || latest.get(key)?.rec === rec;
  });
}
function outranksCopy(client2, copy) {
  const at = latestChangeMs(client2);
  const copyAt = latestChangeMs(copy);
  return at > copyAt || at === copyAt && !!client2.deleted_at && !copy.deleted_at;
}
var transformsToDB = {
  books: transformBookToDB,
  book_notes: transformBookNoteToDB,
  book_configs: transformBookConfigToDB
};
var DBSyncTypeMap = {
  books: "books",
  book_notes: "notes",
  book_configs: "configs"
};
async function GET(req) {
  const { user: user2, token } = await validateUserAndToken(req.headers.get("authorization"));
  if (!user2 || !token) {
    return NextResponse.json({ error: "Not authenticated" }, { status: 403 });
  }
  const throttled = await throttleSync(user2.id, "pull");
  if (throttled) return throttled;
  const supabase2 = createSupabaseClient(token);
  const { searchParams } = new URL(req.url);
  const sinceParam = searchParams.get("since");
  const typeParam = searchParams.get("type");
  const bookParam = searchParams.get("book");
  const metaHashParam = searchParams.get("meta_hash");
  const limitParam = searchParams.get("limit");
  const limit = limitParam ? Math.max(1, Math.floor(Number(limitParam))) : 0;
  if (!sinceParam) {
    return NextResponse.json({ error: '"since" query parameter is required' }, { status: 400 });
  }
  const since = new Date(Number(sinceParam));
  if (isNaN(since.getTime())) {
    return NextResponse.json({ error: 'Invalid "since" timestamp' }, { status: 400 });
  }
  const sinceIso = since.toISOString();
  try {
    const results = { books: [], configs: [], notes: [], statBooks: [], statPages: [] };
    const errors = {
      books: null,
      book_notes: null,
      book_configs: null
    };
    const queryTables = async (table, dedupeKeys) => {
      const PAGE_SIZE = 1e3;
      let allRecords = [];
      let offset = 0;
      let hasMore = true;
      const cursorColumn = table === "books" ? "synced_at" : "updated_at";
      while (hasMore) {
        let query = supabase2.from(table).select("*").eq("user_id", user2.id).range(offset, offset + PAGE_SIZE - 1);
        if (bookParam && metaHashParam) {
          query = query.or(`book_hash.eq.${bookParam},meta_hash.eq.${metaHashParam}`);
        } else if (bookParam) {
          query = query.eq("book_hash", bookParam);
        } else if (metaHashParam) {
          query = query.eq("meta_hash", metaHashParam);
        }
        if (cursorColumn === "synced_at") {
          query = query.gt("synced_at", sinceIso);
        } else {
          query = query.or(`updated_at.gt.${sinceIso},deleted_at.gt.${sinceIso}`);
        }
        query = query.order(cursorColumn, { ascending: false });
        console.log("Querying table:", table, "since:", sinceIso, "offset:", offset);
        const { data, error } = await query;
        if (error) throw { table, error };
        if (data && data.length > 0) {
          allRecords = allRecords.concat(data);
          offset += PAGE_SIZE;
          hasMore = data.length === PAGE_SIZE;
        } else {
          hasMore = false;
        }
      }
      const records = dedupeKeys && dedupeKeys.length > 0 ? dedupeLatest(allRecords, dedupeKeys) : allRecords;
      results[DBSyncTypeMap[table]] = records;
    };
    const fetchPagedBooks = async () => {
      const bookFilters = (q) => {
        if (bookParam && metaHashParam) {
          return q.or(`book_hash.eq.${bookParam},meta_hash.eq.${metaHashParam}`);
        } else if (bookParam) {
          return q.eq("book_hash", bookParam);
        } else if (metaHashParam) {
          return q.eq("meta_hash", metaHashParam);
        }
        return q;
      };
      const { data, error } = await bookFilters(
        supabase2.from("books").select("*").eq("user_id", user2.id).gt("synced_at", sinceIso).order("synced_at", { ascending: true }).range(0, limit - 1)
      );
      if (error) throw { table: "books", error };
      const rows = data ?? [];
      if (rows.length === limit) {
        const lastSynced = rows[rows.length - 1].synced_at;
        const { data: extra, error: extraError } = await bookFilters(
          supabase2.from("books").select("*").eq("user_id", user2.id).eq("synced_at", lastSynced)
        );
        if (extraError) throw { table: "books", error: extraError };
        const seen = new Set(rows.map((r) => r.book_hash));
        for (const r of extra ?? []) {
          if (!seen.has(r.book_hash)) {
            seen.add(r.book_hash);
            rows.push(r);
          }
        }
      }
      results.books = rows;
    };
    if (!typeParam || typeParam === "books") {
      const booksQuery = limit > 0 && typeParam === "books" ? fetchPagedBooks : () => queryTables("books");
      await booksQuery().catch((err) => errors["books"] = err);
      if (results.books?.length === 0 && since.getTime() < 1e3) {
        const dummyHash = "00000000000000000000000000000000";
        const now = Date.now();
        results.books.push({
          user_id: user2.id,
          id: dummyHash,
          book_hash: dummyHash,
          deleted_at: now,
          updated_at: now,
          hash: dummyHash,
          title: "Dummy Book",
          format: "EPUB",
          author: "",
          createdAt: now,
          updatedAt: now,
          deletedAt: now
        });
      }
    }
    if (!typeParam || typeParam === "configs") {
      await queryTables("book_configs").catch((err) => errors["book_configs"] = err);
    }
    if (!typeParam || typeParam === "notes") {
      await queryTables("book_notes", ["id"]).catch((err) => errors["book_notes"] = err);
    }
    if (!typeParam || typeParam === "stats") {
      const PAGE = 1e3;
      const fetchAll = async (table, filterBook) => {
        const all = [];
        let offset = 0;
        for (; ; ) {
          let q = supabase2.from(table).select("*").eq("user_id", user2.id).gt("updated_at", sinceIso).order("updated_at", { ascending: true }).range(offset, offset + PAGE - 1);
          if (filterBook && bookParam) q = q.eq("book_hash", bookParam);
          const { data, error } = await q;
          if (error) return { error };
          const rows = data ?? [];
          all.push(...rows);
          if (rows.length < PAGE) break;
          offset += PAGE;
        }
        return { data: all };
      };
      const fetchPagedPages = async () => {
        let q = supabase2.from("stat_pages").select("*").eq("user_id", user2.id).gt("updated_at", sinceIso).order("updated_at", { ascending: true }).range(0, limit - 1);
        if (bookParam) q = q.eq("book_hash", bookParam);
        const { data, error } = await q;
        if (error) return { error };
        const rows = data ?? [];
        if (rows.length === limit) {
          const lastUpdated = rows[rows.length - 1]["updated_at"];
          let eq = supabase2.from("stat_pages").select("*").eq("user_id", user2.id).eq("updated_at", lastUpdated);
          if (bookParam) eq = eq.eq("book_hash", bookParam);
          const { data: extra, error: extraErr } = await eq;
          if (extraErr) return { error: extraErr };
          const keyOf = (r) => `${r["book_hash"]}|${r["page"]}|${r["start_time"]}`;
          const seen = new Set(rows.map(keyOf));
          for (const r of extra ?? []) {
            const k = keyOf(r);
            if (!seen.has(k)) {
              seen.add(k);
              rows.push(r);
            }
          }
        }
        return { data: rows };
      };
      const sb = await fetchAll("stat_books", false);
      const sp = limit > 0 ? await fetchPagedPages() : await fetchAll("stat_pages", true);
      if (sb.error)
        return NextResponse.json(
          { error: `stat_books: ${sb.error.message || "Unknown error"}` },
          { status: 500 }
        );
      if (sp.error)
        return NextResponse.json(
          { error: `stat_pages: ${sp.error.message || "Unknown error"}` },
          { status: 500 }
        );
      const withMs = (rows) => rows.map((r) => ({
        ...r,
        updated_at_ms: r.updated_at ? new Date(r.updated_at).getTime() : 0
      }));
      const hotRows = withMs(sp.data ?? []);
      let pageRows = hotRows;
      const MANIFEST_PAGE = 1e3;
      const archived = [];
      let segmentsRead = 0;
      let anySegments = false;
      const archiveEnv = getStatsArchiveEnv();
      const sinceMs = since.getTime();
      for (let manifestOffset = 0; ; manifestOffset += MANIFEST_PAGE) {
        const { data: manifest, error: manErr } = await supabase2.from("stat_archives").select("*").eq("user_id", user2.id).gt("updated_to", sinceIso).order("updated_to", { ascending: true }).range(manifestOffset, manifestOffset + MANIFEST_PAGE - 1);
        if (manErr)
          return NextResponse.json(
            { error: `stat_archives: ${manErr.message || "Unknown error"}` },
            { status: 500 }
          );
        const segments = manifest ?? [];
        if (segments.length === 0) break;
        anySegments = true;
        const bucket = archiveEnv.STATS_ARCHIVE_R2;
        try {
          if (!bucket) {
            throw new SegmentUnavailableError(segments[0].id, "archive storage not configured");
          }
          for (const m of segments) {
            const segment = await readSegment(bucket, m);
            segmentsRead++;
            const kept = takePage(segment.rows, sinceMs, 0, bookParam);
            archived.push(...kept.map((r) => toWireStatPage(r, user2.id)));
            if (limit > 0 && archived.length >= limit) break;
          }
        } catch (e) {
          if (e instanceof SegmentUnavailableError) {
            console.error("stats pull:", e.message);
            return NextResponse.json({ error: `stat_pages: ${e.message}` }, { status: 500 });
          }
          throw e;
        }
        if (limit > 0 && archived.length >= limit) break;
        if (segments.length < MANIFEST_PAGE) break;
      }
      if (anySegments) {
        const combined = limit > 0 && archived.length >= limit ? archived : [...archived, ...hotRows];
        if (limit > 0 && combined.length > limit) {
          const edge = combined[limit - 1].updated_at_ms;
          let end = limit;
          while (end < combined.length && combined[end].updated_at_ms === edge) end++;
          pageRows = combined.slice(0, end);
        } else {
          pageRows = combined;
        }
        archiveEnv.STATS_COMPACT_AE?.writeDataPoint({
          indexes: ["pull"],
          blobs: [limit > 0 ? "paged" : "full"],
          doubles: [segmentsRead, Math.min(archived.length, pageRows.length), limit]
        });
      }
      const statBooks = new Map(
        (sb.data ?? []).map((b) => [b.book_hash, b])
      );
      if (pageRows.length > 0) {
        const quote = (h) => `"${h.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
        const pageHashes = [...new Set(pageRows.map((r) => r.book_hash))];
        const HASH_CHUNK = 100;
        const filters = [];
        for (let i = 0; i < pageHashes.length; i += HASH_CHUNK) {
          const chunk = pageHashes.slice(i, i + HASH_CHUNK).map(quote);
          filters.push(`book_hash.in.(${chunk.join(",")})`);
        }
        filters[0] = `${filters[0]},updated_at.gt.${sinceIso}`;
        const deletions = [];
        for (const filter of filters) {
          for (let offset = 0; ; offset += PAGE) {
            const { data, error: delErr } = await supabase2.from("stat_books").select("*").eq("user_id", user2.id).not("deleted_at", "is", null).or(filter).order("book_hash", { ascending: true }).range(offset, offset + PAGE - 1);
            if (delErr)
              return NextResponse.json(
                { error: `stat_books: ${delErr.message || "Unknown error"}` },
                { status: 500 }
              );
            const rows = data ?? [];
            deletions.push(...rows);
            if (rows.length < PAGE) break;
          }
        }
        const deletedAt = /* @__PURE__ */ new Map();
        for (const d of deletions) {
          if (d.deleted_at) deletedAt.set(d.book_hash, ms(d.deleted_at));
          if (ms(d.updated_at) > since.getTime()) statBooks.set(d.book_hash, d);
        }
        if (deletedAt.size > 0) {
          pageRows = pageRows.map((r) => {
            const at = deletedAt.get(r.book_hash);
            return at && r.start_time * 1e3 < at ? { ...r, deleted_at: new Date(at).toISOString(), deleted_at_ms: at } : r;
          });
        }
      }
      results.statBooks = withMs([...statBooks.values()]).map(
        (b) => b.deleted_at ? { ...b, deleted_at_ms: ms(b.deleted_at) } : b
      );
      results.statPages = withMs(pageRows);
    }
    const dbErrors = Object.values(errors).filter((err) => err !== null);
    if (dbErrors.length > 0) {
      console.error("Errors occurred:", dbErrors);
      const errorMsg = dbErrors.map((err) => `${err.table}: ${err.error.message || "Unknown error"}`).join("; ");
      return NextResponse.json({ error: errorMsg }, { status: 500 });
    }
    const body = new TextEncoder().encode(JSON.stringify(results));
    await chargeSyncPull(user2.id, body.byteLength);
    const response = new NextResponse(body, {
      status: 200,
      headers: { "Content-Type": "application/json" }
    });
    response.headers.set("Cache-Control", "no-store");
    response.headers.set("Pragma", "no-cache");
    response.headers.delete("ETag");
    return response;
  } catch (error) {
    console.error(error);
    const errorMessage = error.message || "Unknown error";
    return NextResponse.json({ error: errorMessage }, { status: 500 });
  }
}
async function POST(req) {
  const { user: user2, token } = await validateUserAndToken(req.headers.get("authorization"));
  if (!user2 || !token) {
    return NextResponse.json({ error: "Not authenticated" }, { status: 403 });
  }
  const throttled = await throttleSync(user2.id, "other");
  if (throttled) return throttled;
  const supabase2 = createSupabaseClient(token);
  const body = await req.json();
  const { books = [], configs = [], notes = [], statBooks = [], statPages = [] } = body;
  const BATCH_SIZE = 100;
  const upsertRecords = async (table, primaryKeys, records) => {
    if (records.length === 0) return { data: [] };
    const allAuthoritativeRecords = [];
    for (let i = 0; i < records.length; i += BATCH_SIZE) {
      const batch = records.slice(i, i + BATCH_SIZE);
      const dbRecords = batch.map((rec) => {
        const dbRec = transformsToDB[table](rec, user2.id);
        rec.user_id = user2.id;
        rec.book_hash = dbRec.book_hash;
        return { original: rec, db: dbRec };
      });
      const matchConditions = dbRecords.map(({ original }) => {
        const conditions = { user_id: user2.id };
        for (const pk of primaryKeys) {
          conditions[pk] = original[pk];
        }
        return conditions;
      });
      const orConditions = matchConditions.map((cond) => {
        const parts = Object.entries(cond).map(([key, val]) => `${key}.eq.${val}`);
        return `and(${parts.join(",")})`;
      }).join(",");
      const { data: serverRecords, error: fetchError } = await supabase2.from(table).select().or(orConditions);
      if (fetchError) {
        return { error: fetchError.message };
      }
      const serverRecordsMap = /* @__PURE__ */ new Map();
      (serverRecords || []).forEach((record) => {
        const key = primaryKeys.map((pk) => record[pk]).join("|");
        serverRecordsMap.set(key, record);
      });
      const otherCopies = /* @__PURE__ */ new Map();
      if (table === "book_notes") {
        const ids = dbRecords.filter(
          ({ original }) => !serverRecordsMap.has(primaryKeys.map((pk) => original[pk]).join("|"))
        ).map(({ original }) => original.id);
        if (ids.length > 0) {
          const { data, error } = await supabase2.from(table).select().eq("user_id", user2.id).in("id", ids);
          if (error) return { error: error.message };
          const rows = (data ?? []).filter((row) => row.meta_hash);
          for (const row of dedupeLatest(rows, ["id", "meta_hash"])) {
            otherCopies.set(`${row.id}|${row.meta_hash}`, row);
          }
        }
      }
      const toInsert = [];
      const toUpdate = [];
      const batchAuthoritativeRecords = [];
      for (const { original, db: dbRec } of dbRecords) {
        const key = primaryKeys.map((pk) => original[pk]).join("|");
        const serverData = serverRecordsMap.get(key);
        if (!serverData) {
          const otherCopy = otherCopies.get(`${original.id}|${dbRec.meta_hash}`);
          if (otherCopy && !outranksCopy(dbRec, otherCopy)) {
            batchAuthoritativeRecords.push(otherCopy);
            continue;
          }
          const packOnly = table === "book_configs" && original.updatedAt === 0 && dbRec.tts_packs;
          const now = Date.now();
          const stamp2 = table === "books" ? Math.min(ms(dbRec.updated_at) || now, now) : now;
          dbRec.updated_at = new Date(packOnly ? 1 : stamp2).toISOString();
          toInsert.push(dbRec);
        } else {
          const clientUpdatedAt = dbRec.updated_at ? new Date(dbRec.updated_at).getTime() : 0;
          const serverUpdatedAt = serverData.updated_at ? new Date(serverData.updated_at).getTime() : 0;
          const clientDeletedAt = dbRec.deleted_at ? new Date(dbRec.deleted_at).getTime() : 0;
          const serverDeletedAt = serverData.deleted_at ? new Date(serverData.deleted_at).getTime() : 0;
          const clientIsNewer = clientDeletedAt > serverDeletedAt || clientUpdatedAt > serverUpdatedAt;
          if (table === "books") {
            const clientBook = dbRec;
            const serverBook = serverData;
            const status = resolveReadingStatusMerge(clientBook, serverBook);
            const cover = resolveCoverMerge(clientBook, serverBook);
            const meta = resolveMetadataMerge(clientBook, serverBook, clientIsNewer);
            const group = resolveGroupMerge(clientBook, serverBook, clientIsNewer);
            const pageCount = resolvePageCountMerge(clientBook, serverBook, clientIsNewer);
            const originalFilename = serverBook.original_filename || clientBook.original_filename;
            if (clientIsNewer) {
              clientBook.reading_status = status.reading_status;
              clientBook.reading_status_updated_at = status.reading_status_updated_at;
              clientBook.cover_hash = cover.cover_hash;
              clientBook.cover_updated_at = cover.cover_updated_at;
              clientBook.title = meta.title;
              clientBook.author = meta.author;
              clientBook.tags = meta.tags;
              clientBook.metadata = meta.metadata;
              clientBook.metadata_updated_at = meta.metadata_updated_at;
              clientBook.group_id = group.group_id;
              clientBook.group_name = group.group_name;
              clientBook.group_updated_at = group.group_updated_at;
              clientBook.page_count = pageCount;
              clientBook.original_filename = originalFilename;
              toUpdate.push(clientBook);
            } else {
              const statusChanged = readingStatusChanged(
                status.reading_status,
                serverBook.reading_status
              );
              const coverChanged = (cover.cover_hash ?? null) !== (serverBook.cover_hash ?? null);
              const metadataChanged = bookMetadataChanged(meta, serverBook);
              const groupChanged = bookGroupChanged(group, serverBook);
              const pageCountChanged = pageCount !== (serverBook.page_count ?? null);
              const originalFilenameChanged = (originalFilename ?? null) !== (serverBook.original_filename ?? null);
              if (statusChanged || coverChanged || metadataChanged || groupChanged || pageCountChanged || originalFilenameChanged) {
                const propagated = buildStatusPropagationRow(
                  serverBook,
                  status
                );
                propagated.cover_hash = cover.cover_hash;
                propagated.cover_updated_at = cover.cover_updated_at;
                propagated.title = meta.title;
                propagated.author = meta.author;
                propagated.tags = meta.tags;
                propagated.metadata = meta.metadata;
                propagated.metadata_updated_at = meta.metadata_updated_at;
                propagated.group_id = group.group_id;
                propagated.group_name = group.group_name;
                propagated.group_updated_at = group.group_updated_at;
                propagated.page_count = pageCount;
                propagated.original_filename = originalFilename;
                toUpdate.push(propagated);
              } else {
                batchAuthoritativeRecords.push(serverData);
              }
            }
          } else if (table === "book_configs") {
            const ttsPacks = resolveTTSPacksMerge(
              dbRec,
              serverData
            );
            const known = original.baseUpdatedAts;
            const staleBase = Array.isArray(known) && !known.includes(serverUpdatedAt);
            if (clientIsNewer && !staleBase) {
              if (ttsPacks.value) dbRec.tts_packs = ttsPacks.value;
              toUpdate.push(
                keepOmittedConfigColumns(
                  dbRec,
                  serverData
                )
              );
            } else if (ttsPacks.changed) {
              toUpdate.push({
                ...serverData,
                tts_packs: ttsPacks.value ?? void 0
              });
            } else {
              batchAuthoritativeRecords.push(serverData);
            }
          } else if (table === "book_notes") {
            const clientNote = dbRec;
            const serverNote = serverData;
            if (clientIsNewer) {
              toUpdate.push(keepOmittedNoteColumns(clientNote, serverNote));
            } else if (takesNoteAnchor(clientNote, serverNote)) {
              toUpdate.push({ ...serverNote, crosspoint: clientNote.crosspoint });
            } else {
              batchAuthoritativeRecords.push(serverData);
            }
          } else if (clientIsNewer) {
            toUpdate.push(dbRec);
          } else {
            batchAuthoritativeRecords.push(serverData);
          }
        }
      }
      if (toInsert.length > 0) {
        const { data: inserted, error: insertError } = await supabase2.from(table).insert(toInsert).select();
        if (insertError) {
          console.log(`Failed to insert ${table} records:`, JSON.stringify(toInsert));
          return { error: insertError.message };
        }
        batchAuthoritativeRecords.push(...inserted || []);
      }
      if (toUpdate.length > 0) {
        const { data: updated, error: updateError } = await supabase2.from(table).upsert(toUpdate, {
          onConflict: ["user_id", ...primaryKeys].join(",")
        }).select();
        if (updateError) {
          console.log(`Failed to update ${table} records:`, JSON.stringify(toUpdate));
          return { error: updateError.message };
        }
        batchAuthoritativeRecords.push(...updated || []);
      }
      allAuthoritativeRecords.push(...batchAuthoritativeRecords);
    }
    return { data: allAuthoritativeRecords };
  };
  try {
    const [booksResult, configsResult, notesResult] = await Promise.all([
      upsertRecords("books", ["book_hash"], books),
      upsertRecords("book_configs", ["book_hash"], configs),
      upsertRecords("book_notes", ["book_hash", "id"], notes)
    ]);
    if (booksResult?.error) throw new Error(booksResult.error);
    if (configsResult?.error) throw new Error(configsResult.error);
    if (notesResult?.error) throw new Error(notesResult.error);
    const bookProgressUpdates = [];
    for (const rec of configsResult.data ?? []) {
      if (!rec.book_hash || !rec.updated_at || rec.progress == null) continue;
      let parsed;
      try {
        parsed = typeof rec.progress === "string" ? JSON.parse(rec.progress) : rec.progress;
      } catch {
        continue;
      }
      if (!Array.isArray(parsed) || parsed.length !== 2 || typeof parsed[0] !== "number" || typeof parsed[1] !== "number") {
        continue;
      }
      bookProgressUpdates.push({
        book_hash: rec.book_hash,
        progress: [parsed[0], parsed[1]],
        updated_at: rec.updated_at
      });
    }
    if (bookProgressUpdates.length > 0) {
      await Promise.all(
        bookProgressUpdates.map(async (u) => {
          const { error } = await supabase2.from("books").update({ progress: u.progress, updated_at: u.updated_at }).eq("user_id", user2.id).eq("book_hash", u.book_hash).lt("updated_at", u.updated_at);
          if (error) {
            console.warn("books.progress piggyback failed for", u.book_hash, error.message);
          }
        })
      );
    }
    if (statBooks.length > 0) {
      const now = (/* @__PURE__ */ new Date()).toISOString();
      const toRow = (b) => ({
        user_id: user2.id,
        book_hash: b.book_hash,
        // KOReader's statistics database can hold a NUL in a title (#8095).
        title: sanitizeString(b.title),
        authors: sanitizeString(b.authors),
        updated_at: now
      });
      const live = statBooks.filter((b) => !b.deleted_at).map(toRow);
      const deleted = statBooks.filter((b) => b.deleted_at).map((b) => ({ ...toRow(b), deleted_at: now }));
      for (const rows of [live, deleted]) {
        if (rows.length === 0) continue;
        const { error } = await supabase2.from("stat_books").upsert(rows, { onConflict: "user_id,book_hash" });
        if (error) return NextResponse.json({ error: error.message }, { status: 500 });
      }
    }
    if (statPages.length > 0) {
      const BATCH = 500;
      for (let off = 0; off < statPages.length; off += BATCH) {
        const rows = statPages.slice(off, off + BATCH).map((p) => ({
          book_hash: p.book_hash,
          page: p.page,
          start_time: p.start_time,
          duration: p.duration,
          total_pages: p.total_pages,
          ext: p.ext ?? null,
          deleted_at: p.deleted_at ?? null
        }));
        const { error } = await supabase2.rpc("upsert_stat_pages", { p_rows: rows });
        if (error) return NextResponse.json({ error: error.message }, { status: 500 });
      }
    }
    return NextResponse.json(
      {
        books: booksResult?.data || [],
        configs: configsResult?.data || [],
        notes: notesResult?.data || []
      },
      { status: 200 }
    );
  } catch (error) {
    console.error(error);
    const errorMessage = error.message || "Unknown error";
    return NextResponse.json({ error: errorMessage }, { status: 500 });
  }
}

// server.ts
var [port] = process.argv.slice(2);
var B = `http://localhost:${port}`;
var ACCOUNT = { email: "test@example.com", password: "readingroom", id: "11111111-1111-4111-8111-111111111111" };
var files = /* @__PURE__ */ new Map();
var log = [];
var replicas = [];
var mode = "ok";
var n = 0;
var enc = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
var user = { id: ACCOUNT.id, aud: "authenticated", role: "authenticated", email: ACCOUNT.email, app_metadata: { provider: "email", providers: ["email"] }, user_metadata: {}, identities: [], created_at: "2026-01-01T00:00:00Z", updated_at: "2026-01-01T00:00:00Z" };
var session = () => {
  const exp = Math.floor(Date.now() / 1e3) + 3600;
  return { access_token: `${enc({ alg: "HS256", typ: "JWT" })}.${enc({ sub: user.id, email: user.email, role: "authenticated", aud: "authenticated", exp, iat: exp - 3600, session_id: "s", plan: "free" })}.c2ln`, token_type: "bearer", expires_in: 3600, expires_at: exp, refresh_token: "refresh-" + ++n, user };
};
http.createServer(async (req, res) => {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const raw = Buffer.concat(chunks);
  const u = new URL(req.url, B);
  const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*" };
  const send = (s, o) => {
    res.writeHead(s, { "Content-Type": "application/json", ...cors });
    res.end(JSON.stringify(o));
  };
  const p = u.pathname;
  const body = () => {
    try {
      return JSON.parse(raw.toString());
    } catch {
      return {};
    }
  };
  if (p === "/_test/state") return send(200, { tables, files: [...files].map(([k, v]) => [k, v.length]), log, replicas });
  if (p === "/_test/mode") {
    mode = body().mode;
    return send(200, {});
  }
  if (p === "/_test/backdate") {
    const at = new Date(Date.now() - 40 * 864e5).toISOString();
    (tables.books ?? []).slice(0, -1).forEach((r) => r.synced_at = at);
    return send(200, {});
  }
  if (p === "/_test/file") {
    files.set(u.searchParams.get("key"), raw);
    return send(200, {});
  }
  if (req.method === "OPTIONS") return send(200, {});
  log.push(`${mode} ${req.method} ${p}${u.search}`);
  if (mode === "down") return req.socket.destroy();
  if (mode === "error") return send(500, { error: "test error" });
  if (mode === "slow") await new Promise((r) => setTimeout(r, 25e3));
  if (p === "/auth/v1/token") {
    const b = body();
    if (u.searchParams.get("grant_type") === "refresh_token") return send(200, session());
    if (b.email === ACCOUNT.email && b.password === ACCOUNT.password) return send(200, session());
    return send(400, { code: 400, error_code: "invalid_credentials", msg: "Invalid login credentials" });
  }
  if (p === "/auth/v1/user") return send(200, user);
  if (p.startsWith("/auth/v1/")) return send(200, {});
  if (p.startsWith("/files/")) {
    const k = decodeURIComponent(p.slice(7));
    if (req.method === "PUT") {
      files.set(k, raw);
      return send(200, {});
    }
    const f = files.get(k);
    if (!f) return send(404, {});
    res.writeHead(200, { "Content-Length": f.length, ...cors });
    return res.end(req.method === "HEAD" ? void 0 : f);
  }
  if (!req.headers.authorization?.includes(".c2ln")) return send(403, { error: "Not authenticated" });
  const key = (f) => f.startsWith(ACCOUNT.id) ? f : `${ACCOUNT.id}/${f}`;
  const url = (k) => `http://${req.headers.host}/files/${encodeURIComponent(k)}`;
  if (p === "/api/storage/upload") {
    const k = key(body().fileName);
    return send(200, { uploadUrl: url(k), fileKey: k, usage: 0, quota: 1e9 });
  }
  if (p === "/api/storage/download") {
    if (req.method === "POST") return send(200, { downloadUrls: Object.fromEntries(body().fileKeys.map((k2) => [k2, files.has(k2) ? url(k2) : void 0])) });
    const k = key(u.searchParams.get("fileKey"));
    return files.has(k) ? send(200, { downloadUrl: url(k) }) : send(404, { error: "File not found" });
  }
  if (p === "/api/storage/stats") return send(200, { totalFiles: files.size, totalSize: 0, usage: 0, quota: 1e9, usagePercentage: 0, byBookHash: [] });
  if (p === "/api/sync/replicas") {
    if (req.method === "POST") {
      const rows = body().rows ?? [];
      replicas.push(...rows);
      return send(200, { rows });
    }
    return send(200, { rows: [] });
  }
  if (p === "/api/sync") {
    const r = new Request(u, { method: req.method, headers: req.headers, body: req.method === "POST" ? raw : void 0 });
    const out = await (req.method === "POST" ? POST : GET)(r);
    return send(out.status, await out.json());
  }
  send(404, { error: "not in the test server" });
}).listen(+port, "127.0.0.1", () => console.log("up"));
