// Sheikha's search over the platform's public data (/data/sheikha-index.json, built by tools/build_index.mjs).
import { norm, tokens } from "./text.js";

let CACHE = null, CACHE_AT = 0;
async function index(env, origin) {
  if (CACHE && Date.now() - CACHE_AT < 10 * 60e3) return CACHE;
  const r = await env.ASSETS.fetch(new Request(origin + "/data/sheikha-index.json"));
  if (!r.ok) throw new Error("index " + r.status);
  CACHE = await r.json(); CACHE_AT = Date.now();
  return CACHE;
}
const FIELDS = {
  factories: ["name", "en", "sector", "products", "place", "about"],
  products: ["name", "about", "cat"],
  tenders: ["title", "buyer", "sector", "place", "country", "type"],
  rfqs: ["title", "about", "place"],
  projects: ["name", "place", "type", "owner", "materials"],
  news: ["title", "about", "cat"],
  zones: ["name", "place", "sectors", "type"],
};
const ALIAS = { companies: "factories", suppliers: "factories", tender: "tenders", rfq: "rfqs", project: "projects", zone: "zones", cities: "zones", product: "products" };
const MARKETS = { ae: ["ae", ""], uae: ["ae", ""], gcc: ["gcc", "gulf"], gulf: ["gcc", "gulf"], africa: ["africa"], asia: ["asia"], europe: ["europe", "eu"], intl: null, all: null };
const LABEL = { factories: "شركة", products: "منتج", tenders: "مناقصة", rfqs: "طلب عرض سعر", projects: "مشروع", news: "خبر", zones: "منطقة صناعية" };
const STATUS_AR = { open: "مفتوحة", closing_soon: "قربت تقفل", closed: "مقفولة", unknown: "الموعد غير منشور" };

export async function lookup(env, origin, body) {
  const sectionIn = String(body.section || "").toLowerCase().trim();
  const section = FIELDS[sectionIn] ? sectionIn : ALIAS[sectionIn] || "";
  const q = String(body.query || "").slice(0, 200);
  if (!section) return { ok: false, text: "حدّد القسم: factories, products, tenders, rfqs, projects, news, zones.", results: [] };
  const idx = await index(env, origin);
  const rows = idx[section] || [];
  const toks = tokens(q), place = norm(body.emirate || body.place || "");
  const limit = Math.min(10, Math.max(1, parseInt(body.limit, 10) || 6)), page = Math.max(1, parseInt(body.page, 10) || 1);
  const mk = MARKETS[String(body.market || "").toLowerCase()];
  const withClosed = body.include_closed === true || body.include_closed === "true";
  const scored = [];
  for (const r of rows) {
    if ((section === "tenders" || section === "rfqs") && !withClosed && r.status === "closed") continue; // an expired one is never offered as open
    if (section === "tenders" && mk && !mk.includes(r.market || "")) continue;
    let sc = 0;
    if (toks.length) {
      const hay = FIELDS[section].map(f => norm(r[f])).join(" ");
      const title = norm(r.name || r.title);
      for (const t of toks) { if (title.includes(t)) sc += 3; else if (hay.includes(t)) sc += 1; }
      if (!sc) continue;
    } else sc = 1;
    if (place) { if (norm(r.place).includes(place) || norm(r.country).includes(place)) sc += 2; else if (toks.length) sc -= 1; else continue; }
    if (r.status === "open" || r.status === "closing_soon") sc += 0.5;
    scored.push([sc, r]);
  }
  scored.sort((a, b) => b[0] - a[0] || String(b[1].deadline || b[1].date || "").localeCompare(String(a[1].deadline || a[1].date || "")));
  const from = (page - 1) * limit, pick = scored.slice(from, from + limit).map(x => shape(section, x[1]));
  const n = scored.length;
  const text = n
    ? `في المنصة ${n} ${LABEL[section]} مطابقة${section === "tenders" || section === "rfqs" ? " (المفتوحة فقط)" : ""}. هذه ${pick.length} منها.`
    : `ما لقيت في بيانات المنصة ${LABEL[section]} بهذي الكلمات. جرّب كلمة ثانية، أو سجّل طلبك والفريق يتابعه.`;
  return { ok: true, section, total: n, page, has_more: from + limit < n, text, results: pick,
    note: "Platform data. Say only what is here. Never read links aloud, never name a source; kind=public_source means NOT registered on the platform. Status comes from the deadline: never call a closed one open." };
}

function shape(section, r) {
  const o = { id: r.id || "", open_url: r.url };
  if (section === "factories") Object.assign(o, { name: r.name, sector: r.sector, products: r.products, place: r.place, kind: r.kind });
  else if (section === "tenders") Object.assign(o, { title: r.title, buyer: r.buyer, place: r.place || r.country, sector: r.sector, deadline: r.deadline || "", status: STATUS_AR[r.status] || "" });
  else if (section === "rfqs") Object.assign(o, { title: r.title, about: r.about, place: r.place, quantity: r.qty, deadline: r.deadline || "", status: STATUS_AR[r.status] || "" });
  else if (section === "projects") Object.assign(o, { name: r.name, place: r.place, type: r.type, owner: r.owner, materials: r.materials });
  else if (section === "news") Object.assign(o, { title: r.title, summary: r.about, date: r.date });
  else if (section === "products") Object.assign(o, { name: r.name, about: r.about });
  else Object.assign(o, { name: r.name, place: r.place, sectors: r.sectors });
  return o;
}
