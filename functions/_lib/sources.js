/* «مصادر المناقصات» — the admin-only page of /admin (khaled 2026-12-23): where each tender was read, the day it was last read there, and
   what is still missing in it. Customers and visitors never see a tender's source (his rule of 2026-12-17), so:
   - functions/_gen/sources.js (tools/sources/admin_rows.py, bundled into the Functions, never a file of the site) holds the sources LOCKED;
   - only the Pages secret SOURCES_KEY (made once by deploy/ci-deploy.sh, kept on Cloudflare) opens them, here, in memory;
   - only functions/_lib/admin.js calls this file, after it has checked the session AND the admin mailbox of every call.
   Every answer is no-store. RFQs are not here: their source is public. Nothing here logs a link. */
import { line } from "./db.js";

export const STALE_DAYS = 14, PAGE = 50;
let GEN, OPEN = null;
export function setSourcesData(d) { GEN = d; OPEN = null; }   // tests
async function gen() {
  if (GEN === undefined) { try { GEN = (await import("../_gen/sources.js")).default || null; } catch (e) { GEN = null; } }
  return GEN || { rows: [], locked: [] };
}
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const hostOf = u => { try { const x = new URL(u); return x.protocol === "https:" || x.protocol === "http:" ? x.hostname.toLowerCase().replace(/^www\./, "") : ""; } catch (e) { return ""; } };

/* the locked lines, opened: {byId, byKey} (kept for this isolate, for this key) or null without the key */
export async function openSources(env) {
  const secret = String((env && env.SOURCES_KEY) || "").replace(/-----[A-Z ]+-----|\s+/g, "");
  if (!secret) return null;
  if (OPEN && OPEN.secret === secret) return OPEN;
  const { locked } = await gen(), byId = new Map(), byKey = new Map();
  const key = await crypto.subtle.importKey("pkcs8", b64(secret), { name: "RSA-OAEP", hash: "SHA-256" }, false, ["decrypt"]);
  let bad = 0;
  for (const l of locked) {
    try {
      const aes = await crypto.subtle.importKey("raw", await crypto.subtle.decrypt({ name: "RSA-OAEP" }, key, b64(l.ek)), "AES-GCM", false, ["decrypt"]);
      const ct = b64(l.ct), tag = b64(l.tag), all = new Uint8Array(ct.length + tag.length); all.set(ct); all.set(tag, ct.length);
      for (const x of JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(l.iv), tagLength: 128 }, aes, all)))) {
        const it = { url: hostOf(x.u) ? x.u : "", name: String(x.n || ""), seen: String(x.s || "") };
        byId.set(x.i, it); for (const k of x.k || []) byKey.set(k, byKey.has(k) ? null : it);   // a page that lists many tenders names none of them
      }
    } catch (e) { bad++; }
  }
  if (bad) console.warn("sources: " + bad + " locked line(s) did not open");
  OPEN = { secret, byId, byKey, bad };
  return OPEN;
}

const kwDay = ms => new Date(ms + 108e5).toISOString().slice(0, 10);
/* every tender with its source; open = the site's own rule (its closing date is after today's Kuwait date) */
export async function sourceRows(env, nowMs = Date.now()) {
  const g = await gen(), o = await openSources(env), today = kwDay(nowMs), stale = kwDay(nowMs - STALE_DAYS * 864e5);
  return { today, unlocked: !!o, bad: o ? o.bad : 0, rows: g.rows.map(r => {
    const s = o ? o.byId.get(r.i) || (r.k || []).map(k => o.byKey.get(k)).find(Boolean) || null : null, open = /^\d{4}-\d\d-\d\d$/.test(r.d) && r.d > today;
    return { ref: r.r, title: r.t, entity: r.e, country_ar: r.c, country_en: r.ce, kuwait: !!r.kw, publish: r.p, closing: r.d, open,
      url: s ? s.url : "", host: s ? hostOf(s.url) : "", source: s ? s.name : "", seen: s ? s.seen : "", stale: !!(s && open && s.seen && s.seen < stale), missing: [...(o && !(s && s.url) ? ["source"] : []), ...(r.m || [])] };
  }) };
}
const FLAGS = { missing: r => r.missing.length > 0, stale: r => r.stale, complete: r => !r.missing.length };
const count = rs => ({ total: rs.length, with_source: rs.filter(r => r.url).length, stale: rs.filter(r => r.stale).length, incomplete: rs.filter(r => r.missing.length).length,
  missing: rs.reduce((m, r) => { for (const k of r.missing) m[k] = (m[k] || 0) + 1; return m; }, {}) });

/* GET /api/me/admin/sources?state=open|all&place=kw|intl&flag=missing|stale|complete&host=&q=&page= */
export async function sources(env, url, nowMs) {
  const P = k => line(url.searchParams.get(k), 100), all = await sourceRows(env, nowMs);
  const scope = all.rows.filter(r => (P("state") === "all" || r.open) && (P("place") === "kw" ? r.kuwait : P("place") === "intl" ? !r.kuwait : true));
  const by = new Map();
  for (const r of scope) { const k = r.host || "—", b = by.get(k) || { host: k, name: "", n: 0, last: "", incomplete: 0 }; b.n++; if (r.source && r.source !== r.host) b.name = b.name || r.source; if (r.seen > b.last) b.last = r.seen; if (r.missing.length) b.incomplete++; by.set(k, b); }
  const q = P("q").toLowerCase(), h = P("host"), f = FLAGS[P("flag")];
  const rs = scope.filter(r => (!h || (r.host || "—") === h) && (!f || f(r)) && (!q || [r.ref, r.title, r.entity, r.source, r.host].join(" ").toLowerCase().includes(q)))
    .sort((a, b) => (a.open === b.open ? 0 : a.open ? -1 : 1) || (a.open ? a.closing.localeCompare(b.closing) : b.closing.localeCompare(a.closing)));
  const pages = Math.max(1, Math.ceil(rs.length / PAGE)), page = Math.min(pages, Math.max(1, parseInt(url.searchParams.get("page"), 10) || 1));
  return { ok: true, today: all.today, unlocked: all.unlocked, unreadable: all.bad, stale_days: STALE_DAYS, all_open: all.rows.filter(r => r.open).length, all_total: all.rows.length,
    counts: count(scope), sources: [...by.values()].sort((a, b) => b.n - a.n), total: rs.length, page, pages, rows: rs.slice((page - 1) * PAGE, page * PAGE), _all: rs };
}
