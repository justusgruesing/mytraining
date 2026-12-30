// mytraining – storage for the sync code.
//
// One row per code: a parcel that was encrypted on the phone, and a counter for its version. The key never gets here,
// so neither this program nor the database can read what is inside. Whoever knows the id may read the parcel,
// only somebody who also knows the write token may replace or delete it. The app derives all of that from the code.
//
//   GET    /v1/<id>?rev=<n>   200 parcel (header x-rev) · 204 nothing newer than n · 404 unknown
//   PUT    /v1/<id>           headers x-rev (version it is based on, 0 = new) and x-write; body = parcel
//                             200 {rev} · 409 somebody was faster · 403 wrong token · 404 deleted · 413 too big · 507 full
//   DELETE /v1/<id>           header x-write; 200 · 403 · 404

const MAX = 1_800_000;   // characters per parcel; a row in D1 may hold 2 MB
const ROOMS = 4000;      // parcels in total (one per code, two per friendship), so that nobody can fill the free storage
let ready = null;        // the table is created with the first request

const table = db => ready || (ready = db.prepare('CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, rev INTEGER NOT NULL, token TEXT NOT NULL, data TEXT NOT NULL, at INTEGER NOT NULL)').run().catch(e => { ready = null; throw e; }));
const sha = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(b => b.toString(16).padStart(2, '0')).join('');

export default {
  async fetch(req, env) {
    const origin = req.headers.get('origin') || '', known = (env.ORIGINS || '').split(',').map(s => s.trim()).includes(origin);
    const head = {'cache-control':'no-store', 'x-content-type-options':'nosniff', vary:'origin', ...(known ? {'access-control-allow-origin':origin, 'access-control-expose-headers':'x-rev'} : {})};
    const reply = (status, body = null, more = {}) => new Response(body, {status, headers:{...head, ...more}});
    const json = (status, o) => reply(status, JSON.stringify(o), {'content-type':'application/json'});
    if (origin && !known) return json(403, {error:'origin'});
    if (req.method === 'OPTIONS') return reply(204, null, {'access-control-allow-methods':'GET, PUT, DELETE', 'access-control-allow-headers':'x-rev, x-write, content-type', 'access-control-max-age':'86400'});

    const url = new URL(req.url), m = /^\/v1\/([0-9a-f]{32})$/.exec(url.pathname);
    if (!m) return json(404, {error:'path'});
    const id = m[1], db = env.DB;
    try {
      await table(db);
      if (req.method === 'GET') {
        const rev = Math.max(0, parseInt(url.searchParams.get('rev') || '0', 10) || 0);
        const row = await db.prepare('SELECT rev, CASE WHEN rev = ?2 THEN NULL ELSE data END AS data FROM rooms WHERE id = ?1').bind(id, rev).first();
        if (!row) return json(404, {error:'unknown'});
        return row.data === null ? reply(204) : reply(200, row.data, {'content-type':'text/plain', 'x-rev':String(row.rev)});
      }
      const write = req.headers.get('x-write') || '';
      if (!/^[0-9a-f]{64}$/.test(write)) return json(403, {error:'token'});
      const token = await sha(write);
      if (req.method === 'DELETE') {
        const r = await db.prepare('DELETE FROM rooms WHERE id = ? AND token = ?').bind(id, token).run();
        if (r.meta.changes) return json(200, {ok:true});
        return (await db.prepare('SELECT 1 FROM rooms WHERE id = ?').bind(id).first()) ? json(403, {error:'token'}) : json(404, {error:'unknown'});
      }
      if (req.method !== 'PUT') return json(405, {error:'method'});
      if (+(req.headers.get('content-length') || 0) > MAX) return json(413, {error:'size'});
      const base = parseInt(req.headers.get('x-rev') || '', 10), data = await req.text();
      if (!(base >= 0)) return json(400, {error:'rev'});
      if (data.length > MAX) return json(413, {error:'size'});
      if (data.length < 24 || !/^[A-Za-z0-9+/=]+$/.test(data)) return json(400, {error:'data'});
      if (base === 0) {
        const {n} = await db.prepare('SELECT COUNT(*) AS n FROM rooms').first();
        if (n >= ROOMS) return json(507, {error:'full'});
        const r = await db.prepare('INSERT INTO rooms (id, rev, token, data, at) VALUES (?, 1, ?, ?, ?) ON CONFLICT (id) DO NOTHING').bind(id, token, data, Date.now()).run();
        return r.meta.changes ? json(200, {rev:1}) : json(409, {error:'rev'});
      }
      const r = await db.prepare('UPDATE rooms SET data = ?, rev = rev + 1, at = ? WHERE id = ? AND rev = ? AND token = ?').bind(data, Date.now(), id, base, token).run();
      if (r.meta.changes) return json(200, {rev:base + 1});
      const row = await db.prepare('SELECT token FROM rooms WHERE id = ?').bind(id).first();
      return !row ? json(404, {error:'unknown'}) : row.token !== token ? json(403, {error:'token'}) : json(409, {error:'rev'});
    } catch (e) {
      console.error(e && e.message);
      return json(503, {error:'storage'});
    }
  }
};
