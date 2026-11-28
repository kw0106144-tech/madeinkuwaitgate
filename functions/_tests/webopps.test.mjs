// node --test functions/_tests/webopps.test.mjs — «فرص من الإنترنت»: an opportunity Sheikha / Sultan found outside the platform is published
// on it automatically (functions/_lib/webopps.js), members only. Mocked fetch only: no provider, no Anam, no live site.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { d1, mockFetch, toolReq, ctx, tavily, ANAM_KEY, WS_KEY, ROOT } from "./websearch-helpers.mjs";
import * as WS from "../_lib/websearch.js";
import * as O from "../_lib/webopps.js";
import { classify, productNeed } from "../_lib/webclassify.js";
import { lookup, setIndex } from "../_lib/lookup.js";
import { onRequest as huntRoute } from "../api/sheikha/hunt/index.js";
import { onRequest as oppsRoute } from "../api/opps/[[path]].js";

const NOW = Date.UTC(2026, 10, 28, 8, 0, 0); // 2026-11-28, UAE 12:00
const db = () => { const x = d1(); x._db.exec(readFileSync(ROOT + "schema/web-opps.sql", "utf8")); return x; };
const env = (o = {}) => ({ ANAM_API_KEY: ANAM_KEY, WEBSEARCH_KEY: WS_KEY, DB: db(), ...o });
const INDEX = { factories: [], products: [], tenders: [{ id: "t1", title: "توريد كابلات كهربائية لمحطة", buyer: "هيئة", sector: "كهرباء", place: "دبي", country: "", market: "ae", deadline: "2026-12-30", status: "open", url: "tenders.html" }], rfqs: [], projects: [], news: [], zones: [] };
setIndex(INDEX);
const need = productNeed("مقاطع ألمنيوم", "aluminium extrusions");
const R = (title, url, snippet = "") => ({ title, raw_title: title, url, snippet, date: "2026-11-25" });

test("deadlineOf: the closing date written after a closing word, in the future and at most 400 days ahead", () => {
  assert.equal(O.deadlineOf("Closing date: 2026-12-20. Bid bond 2%", NOW), "2026-12-20");
  assert.equal(O.deadlineOf("Deadline for submission 15 January 2027", NOW), "2027-01-15");
  assert.equal(O.deadlineOf("Bids due on December 3, 2026", NOW), "2026-12-03");
  assert.equal(O.deadlineOf("آخر موعد لتقديم العروض ١٥/١٢/٢٠٢٦", NOW), "2026-12-15");
  assert.equal(O.deadlineOf("تاريخ الإغلاق 10 ديسمبر 2026", NOW), "2026-12-10");
  assert.equal(O.deadlineOf("Closing date: 2026-11-20", NOW), "", "a past date is never published");
  assert.equal(O.deadlineOf("Published 2026-12-20 for supply of cables", NOW), "", "a date without a closing word is not a deadline");
  assert.equal(O.deadlineOf("Closing date: 2029-01-01", NOW), "", "too far ahead");
  assert.equal(O.deadlineOf("Closing date: 31/02/2027", NOW), "", "not a real date");
});

test("publishable: an official tender with a future closing date; never an aggregator, a page without a date, a contact, news or a buyer list", () => {
  const ok = R("Tender: supply of aluminium extrusions for schools | Dubai eSupply", "https://esupply.dubai.gov.ae/notice/77", "Supply of aluminium profiles. Closing date: 2026-12-20.");
  const c = classify(ok, { need });
  assert.equal(c.type, "tender"); assert.equal(c.official, true);
  const p = O.publishable(ok, c, { nowMs: NOW, market: WS.WS_MARKETS.ae, product: "مقاطع ألمنيوم" });
  assert.equal(p.kind, "tenders"); assert.equal(p.deadline, "2026-12-20"); assert.equal(p.url, "https://esupply.dubai.gov.ae/notice/77");
  assert.equal(p.title, "Tender: supply of aluminium extrusions for schools"); assert.equal(p.place, "الإمارات");
  const agg = R("Tender: supply of aluminium extrusions", "https://www.tendersinfo.com/x/1", "Closing date: 2026-12-20");
  assert.equal(O.publishable(agg, classify(agg, { need }), { nowMs: NOW }), null);
  const noDate = R("Tender: supply of aluminium extrusions", "https://esupply.dubai.gov.ae/notice/78", "Supply of aluminium profiles.");
  assert.equal(O.publishable(noDate, classify(noDate, { need }), { nowMs: NOW }), null);
  const contact = R("Tender: supply of aluminium extrusions", "https://esupply.dubai.gov.ae/notice/79", "Closing date: 2026-12-20. Contact ahmed@example.ae or 0501234567");
  assert.equal(O.publishable(contact, classify(contact, { need }), { nowMs: NOW }), null);
  const list = R("أكبر شركات الألمنيوم في دبي", "https://www.yellowpages.ae/search/aluminium");
  assert.equal(O.publishable(list, { type: "buyer_list", official: false }, { nowMs: NOW }), null);
  const news = R("Aluminium prices rise", "https://www.gulfnews.com/a");
  assert.equal(O.publishable(news, { type: "news", official: false }, { nowMs: NOW }), null);
  /* a project on a government host needs no closing date; an award on an official page is an award */
  const pj = R("New aluminium plant project in Khalifa Industrial Zone", "https://www.adgm.gov.ae/news/plant");
  assert.equal(O.publishable(pj, { type: "project", official: false }, { nowMs: NOW }).kind, "projects");
  assert.equal(O.publishable(R("New plant", "https://www.plant-news.example.com/p"), { type: "project", official: false }, { nowMs: NOW }), null);
});

test("publish: stored once (same link, same title), skipped when the platform has it, a daily cap; read back and merged into the lookup", async () => {
  O.forgetWebOpps();
  const e = env();
  const mk = (n, extra = "") => O.publishable(R("Tender: supply of aluminium extrusions lot " + n + extra, "https://esupply.dubai.gov.ae/notice/" + n, "Closing date: 2026-12-2" + n), { type: "tender", official: true }, { nowMs: NOW, market: WS.WS_MARKETS.ae, product: "ألمنيوم" });
  let r = await O.publish(e, [mk(1), mk(1), mk(2)], { nowMs: NOW });
  assert.equal(r.published, 2); assert.equal(r.on.size, 2);
  r = await O.publish(e, [mk(1)], { nowMs: NOW });
  assert.equal(r.published, 0); assert.ok(r.on.has("https://esupply.dubai.gov.ae/notice/1"), "a duplicate is on the platform already");
  r = await O.publish(e, [mk(3)], { nowMs: NOW, known: (k, t) => k === "tenders" && /lot 3/.test(t) });
  assert.equal(r.published, 0);
  O.forgetWebOpps();
  const rows = await O.webOpps(e, NOW);
  assert.equal(rows.length, 2);
  /* a visitor's search: the teaser + the members-only hint, never the link or the issuing site */
  const v = await lookup(e, "https://madeinuaegate.pages.dev", { section: "tenders", query: "aluminium extrusions" }, { full: false });
  assert.equal(v.total, 2); assert.ok(v.members_only); assert.equal(v.results[0].members_only, true);
  const vs = JSON.stringify(v); assert.ok(!vs.includes("esupply") && !vs.includes("http"), vs);
  /* Sultan / a member: the issuing site */
  const f = await lookup(e, "https://madeinuaegate.pages.dev", { section: "tenders", query: "aluminium extrusions" }, { full: true });
  assert.equal(f.results[0].buyer, "esupply.dubai.gov.ae");
  /* no database: nothing published, nothing read, no error */
  assert.equal((await O.publish({}, [mk(4)], { nowMs: NOW })).published, 0);
  assert.deepEqual(await O.webOpps({}, NOW), []);
  /* the table not applied yet: fail soft */
  assert.equal((await O.publish({ DB: d1() }, [mk(5)], { nowMs: NOW })).published, 0);
});

test("the daily cap: at most DAILY_CAP a day", async () => {
  O.forgetWebOpps();
  const e = env();
  const recs = Array.from({ length: O.DAILY_CAP + 5 }, (_, i) => ({ kind: "projects", title: "Project number " + i, tkey: "project number " + i, deadline: "", published: "", url: "https://x.gov.ae/p/" + i, host: "x.gov.ae", about: "", place: "", market: "ae", sector: "", by: "sheikha" }));
  let n = 0; for (let i = 0; i < recs.length; i += O.PER_HUNT) n += (await O.publish(e, recs.slice(i, i + O.PER_HUNT), { nowMs: NOW })).published;
  assert.equal(n, O.DAILY_CAP);
});

test("nothing on the platform: the lookup never says «ما لقيت», it tells the persona to search outside", async () => {
  O.forgetWebOpps();
  const j = await lookup(env(), "https://madeinuaegate.pages.dev", { section: "tenders", query: "zzqq nothing" }, {});
  assert.equal(j.total, 0); assert.equal(j.search_outside, true);
  assert.doesNotMatch(j.text, /ما لقيت|ما في|not found/); assert.match(j.hint, /sheikha_web_hunt/);
});

test("a hunt publishes the official opportunity with a closing date; its result says on_platform and loses the issuing body; /api/opps/web lists the teaser; a member gets the link", async () => {
  WS.forgetWebCache(); WS.forgetCounters(); O.forgetWebOpps();
  const m = mockFetch([{ match: /^https:\/\/api\.tavily\.com\/search$/, reply: (u, init) => {
    const q = JSON.parse(init.body).query;
    if (/^مناقصة توريد/.test(q)) return tavily([
      { title: "مناقصة توريد مقاطع ألمنيوم لمبنى حكومي | Esupply", url: "https://esupply.dubai.gov.ae/tender/77", snippet: "توريد مقاطع ألمنيوم. آخر موعد لتقديم العروض 2026-12-20", date: "2026-11-25" },
      { title: "مناقصة توريد مقاطع ألمنيوم - بدون موعد", url: "https://esupply.dubai.gov.ae/tender/78", snippet: "توريد مقاطع ألمنيوم", date: "2026-11-25" },
    ]);
    return tavily([]);
  } }]);
  try {
    const e = env(), c = ctx();
    const r = await huntRoute({ request: await toolReq("/api/sheikha/hunt", { product: "مقاطع ألمنيوم", product_en: "aluminium extrusions" }), env: e, waitUntil: c.waitUntil });
    await c.flush();
    const j = await r.json();
    assert.equal(j.published, 1, JSON.stringify(j));
    const on = j.results.filter(x => x.on_platform);
    assert.equal(on.length, 1); assert.equal(on[0].deadline, "2026-12-20"); assert.equal(on[0].entity, undefined);
    assert.match(j.hint, /published on the platform/);
    assert.ok(!JSON.stringify(j.results).includes("http"));
    O.forgetWebOpps();
    const w = await (await oppsRoute({ request: new Request("https://madeinuaegate.pages.dev/api/opps/web?k=tenders"), env: e })).json();
    assert.equal(w.items.length, 1); assert.equal(w.items[0].deadline, "2026-12-20"); assert.equal(w.items[0].url, undefined);
    assert.equal(w.items[0].status, "open");
    const pj = await (await oppsRoute({ request: new Request("https://madeinuaegate.pages.dev/api/opps/web", { method: "POST" }), env: e }));
    assert.equal(pj.status, 405);
  } finally { m.restore(); }
});
