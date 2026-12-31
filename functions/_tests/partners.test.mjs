// node --test functions/_tests/partners.test.mjs — «شراكات صناعية» (functions/_lib/partners.js, schema/partners.sql; owner 2026-12-31: the
// board of Made in Egypt Gate on every «Made in» platform). The owner's switch ships OFF (503 feature_off); the team publishes every post
// from /admin (audited); the board never shows the company, the member id or an e-mail; no contacts and no promised returns in any text;
// the posts a month of each plan (config/plans.json «partners»); an accepted request e-mails the team both companies to introduce them.
// D1 = node:sqlite with every schema/*.sql; Resend mocked (fetch throws on anything else): no real e-mail.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import { D1, envOf, ORIGIN } from "./pay-helpers.mjs";
import { handleAuth, activatePlan } from "../_lib/auth.js";
import { handleAdmin } from "../_lib/admin.js";
import { onRequest as partnersFn } from "../api/me/partners/[[path]].js";
import { handlePartners, RETURNS_RX, tenderRef, toAscii, POSTS_A_MONTH, COUNTRY, KINDS } from "../_lib/partners.js";

const read = f => readFileSync(new URL("../../" + f, import.meta.url), "utf8");
const YEAR = new Date(Date.now() + 365 * 864e5).toISOString();
const ADMIN = "owner@platform-team.kw";
function net() {
  const mail = [], real = globalThis.fetch;
  globalThis.fetch = async (u, init = {}) => {
    if (String(u) === "https://api.resend.com/emails") { mail.push(JSON.parse(init.body)); return new Response(JSON.stringify({ id: "re_" + mail.length }), { status: 200 }); }
    throw new Error("unexpected fetch " + u);
  };
  return { mail, restore() { globalThis.fetch = real; }, to(a) { return mail.filter(m => m.to[0] === a); } };
}
const rq = (path, { method = "GET", token, body } = {}) => new Request(ORIGIN + path, { method,
  headers: { "CF-Connecting-IP": "203.0.113.9", ...(token ? { Authorization: "Bearer " + token } : {}), ...(body !== undefined ? { "Content-Type": "application/json" } : {}) },
  body: body === undefined ? undefined : JSON.stringify(body) });
async function run(fn, req, env) {
  const jobs = [], res = await fn(req, env, { waitUntil(p) { jobs.push(p); } });
  await Promise.all(jobs);
  return { status: res.status, j: await res.clone().json().catch(() => null), headers: res.headers };
}
const api = (env, method, path, o = {}) => run(handlePartners, rq("/api/me/partners" + path, { method, ...o }), env);
const adm = (env, method, path, o = {}) => run(handleAdmin, rq("/api/me/admin" + path, { method, ...o }), env);
async function signIn(env, n, email) {
  await handleAuth(rq("/api/auth/request", { method: "POST", body: { email, lang: "ar" } }), env);
  const code = (/\b(\d{6})\b/.exec(n.mail[n.mail.length - 1].text) || [])[1];
  const v = await (await handleAuth(rq("/api/auth/verify", { method: "POST", body: { email, code } }), env)).json();
  assert.ok(v.token, "signed in " + email);
  return v.token;
}
async function member(env, n, email, plan, company) {
  assert.equal((await activatePlan(env, email, plan, YEAR)).ok, true);
  await env.DB.prepare("UPDATE members SET company = ? WHERE email = ?").bind(company || "Co " + email, email).run();
  return signIn(env, n, email);
}
const setup = () => envOf({ RESEND_API_KEY: "re_test_dummy", ADMIN_EMAILS: ADMIN });
async function switchOn(env, n) { const t = await signIn(env, n, ADMIN); assert.equal((await adm(env, "POST", "/partners/switch", { token: t, body: { on: true } })).j.on, true); return t; }
const POST = { kind: "tender_alliance", title: "تحالف لمناقصة توريد كابلات ومحولات", body: "لدينا الكابلات ونبحث عن مصنع محولات يدخل معنا هذه المناقصة بالبنود التي لا نصنعها.", needs: "محولات توزيع 500 ك.ف.أ", offers: "كابلات جهد منخفض ومتوسط", sector: "steel", region: "AHM", tender_ref: "/opportunity#et-2026-123" };

test("schema/partners.sql is additive; config/plans.json «partners» = POSTS_A_MONTH; the page's lists = the server's", () => {
  const sql = read("schema/partners.sql").split("\n").filter(l => !/^\s*--/.test(l)).join("\n");
  assert.doesNotMatch(sql, /\b(DROP|DELETE|UPDATE|REPLACE|ALTER)\b/i);
  assert.equal((sql.match(/CREATE (TABLE|INDEX) IF NOT EXISTS/g) || []).length, 7);
  const cfg = JSON.parse(read("config/plans.json")).plans;
  for (const p of cfg) assert.equal(POSTS_A_MONTH[p.key], p.partners, p.key);
  assert.deepEqual({ profile: 0, basic: 2, premium: 5, partner: 15, strategic: 50 }, Object.fromEntries(cfg.map(p => [p.key, p.partners])));
  /* data/partners.js (ES5) carries the same kinds, sectors and governorates */
  const sb = { window: { PT_TEST: true }, document: { getElementById: () => null } };
  vm.createContext(sb); vm.runInContext(read("data/partners.js"), sb);
  const L = sb.window.MIGPT_LISTS; assert.ok(L, "MIGPT_LISTS");
  assert.deepEqual([...L.kinds], KINDS);
  assert.deepEqual(JSON.parse(JSON.stringify(L.sectors)), Object.entries(COUNTRY.sectors).map(([k, v]) => [k, v[0], v[1]]));
  assert.deepEqual(JSON.parse(JSON.stringify(L.regions)), Object.entries(COUNTRY.regions).map(([k, v]) => [k, v[0], v[1]]));
});

test("the switch ships OFF: state {on:false} (cacheable), members get 503 feature_off; only an admin turns it on, audited; no tables → partners_off", async () => {
  const env = setup(), n = net();
  try {
    let s = await run((r, e) => partnersFn({ request: r, env: e }), rq("/api/me/partners/state"), env); // the Pages route itself
    assert.equal(s.status, 200); assert.equal(s.j.on, false); assert.match(s.headers.get("Cache-Control"), /public, max-age=300/);
    const a = await member(env, n, "a@cables-kw.com", "premium");
    assert.equal((await api(env, "GET", "/board", { token: a })).j.code, "feature_off");
    assert.equal((await api(env, "POST", "", { token: a, body: POST })).j.code, "feature_off");
    assert.equal((await adm(env, "POST", "/partners/switch", { token: a, body: { on: true } })).status, 403); // a member is not an admin
    await switchOn(env, n);
    s = await api(env, "GET", "/state"); assert.equal(s.j.on, true);
    assert.equal((await api(env, "GET", "/board")).status, 401);
    const au = await env.DB.prepare("SELECT * FROM admin_audit WHERE action = 'partners_switch'").all();
    assert.equal(au.results.length, 1); assert.equal(au.results[0].actor, ADMIN);
    /* the tables are not applied yet: fail soft */
    const bare = { ...env, DB: new D1({ schema: false }) };
    assert.equal((await api(bare, "GET", "/state")).j.on, false);
    const off = await api(bare, "GET", "/board", { token: a });
    assert.equal(off.status, 503); assert.equal(off.j.code, "partners_off");
  } finally { n.restore(); }
});

test("a post waits for the team; the admin sees the company; a rejection needs its reason; once live the board shows it without the company", async () => {
  const env = setup(), n = net();
  try {
    const at = await switchOn(env, n);
    const a = await member(env, n, "poster@cables-kw.com", "premium", "Cable Works KSC"), b = await member(env, n, "reader@metal-kw.com", "basic", "Metal Co");
    const r = await api(env, "POST", "", { token: a, body: POST });
    assert.equal(r.status, 201); assert.equal(r.j.post.status, "pending"); assert.equal(r.j.state.used, 1); assert.equal(r.j.post.tender_ref, "/opportunity#et-2026-123");
    assert.ok(n.to(ADMIN).some(m => /إعلان شراكة جديد/.test(m.subject)), "the team is alerted");
    assert.equal((await api(env, "GET", "/board", { token: b })).j.items.length, 0);
    const q = await adm(env, "GET", "/partners?status=pending", { token: at });
    assert.equal(q.status, 200); assert.equal(q.j.items.length, 1); assert.equal(q.j.items[0].member.company, "Cable Works KSC"); assert.equal(q.j.on, true);
    const id = r.j.post.id;
    assert.equal((await adm(env, "POST", "/partners/" + id, { token: at, body: { status: "rejected", note: "x" } })).status, 400);
    assert.equal((await adm(env, "POST", "/partners/" + id, { token: b, body: { status: "live" } })).status, 403);
    assert.equal((await adm(env, "POST", "/partners/" + id, { token: at, body: { status: "live" } })).status, 200);
    assert.ok(n.to("poster@cables-kw.com").some(m => /نُشر إعلان الشراكة/.test(m.subject)));
    const board = await api(env, "GET", "/board", { token: b });
    assert.equal(board.j.items.length, 1);
    assert.doesNotMatch(JSON.stringify(board.j), /Cable Works|poster@|member_id/);
    assert.equal(board.j.items[0].own, false); assert.equal(board.j.items[0].region, "AHM");
    assert.equal((await api(env, "GET", "/board?kind=capacity_offer", { token: b })).j.items.length, 0);
    assert.equal((await api(env, "GET", "/board?region=JAH", { token: b })).j.items.length, 0);
    assert.equal((await api(env, "GET", "/board?q=" + encodeURIComponent("محولات"), { token: b })).j.items.length, 1);
    assert.equal((await api(env, "GET", "/board", { token: a })).j.items[0].own, true);
    const au = await env.DB.prepare("SELECT * FROM admin_audit WHERE action = 'partner_review'").all();
    assert.equal(au.results.length, 1); assert.equal(au.results[0].target, id);
    /* a rejection with its reason: the member sees it */
    const r2 = await api(env, "POST", "", { token: a, body: { ...POST, title: "تحالف ثان لمناقصة محطات التحويل" } });
    assert.equal((await adm(env, "POST", "/partners/" + r2.j.post.id, { token: at, body: { status: "rejected", note: "الإعلان مكرر مع إعلان منشور" } })).status, 200);
    const mine = await api(env, "GET", "", { token: a });
    assert.equal(mine.j.posts.find(p => p.id === r2.j.post.id).review_note, "الإعلان مكرر مع إعلان منشور");
  } finally { n.restore(); }
});

test("contacts, links and promised returns are refused; another site's link is not a tender reference; a past closing day is refused", async () => {
  const env = setup(), n = net();
  try {
    await switchOn(env, n);
    const a = await member(env, n, "c@chem-kw.com", "strategic");
    for (const [field, v, code] of [["body", "تواصلوا معنا على 55123456 لنتفق على الشراكة بسرعة وبكل التفاصيل اللازمة", "contact_in_text"], ["offers", "sales@cables-kw.com", "contact_in_text"],
      ["body", "شراكة في مصنع ألبان بعائد سنوي 40% مضمون للشريك وأرباح شهرية ثابتة لكل المستثمرين", "no_returns"], ["needs", "أرباح مضمونة", "no_returns"], ["title", "واتساب 99887766 للتحالف", "contact_in_text"]]) {
      const r = await api(env, "POST", "", { token: a, body: { ...POST, [field]: v } });
      assert.equal(r.status, 400, field + " " + v); assert.equal(r.j.code, code, field + " " + v);
    }
    let r = await api(env, "POST", "", { token: a, body: { ...POST, tender_ref: "https://other.example.com/opportunity#x1" } });
    assert.equal(r.status, 400); assert.equal(r.j.field, "tender_ref");
    r = await api(env, "POST", "", { token: a, body: { ...POST, closing: "2001-01-01" } });
    assert.equal(r.status, 400); assert.equal(r.j.field, "closing");
    assert.equal((await api(env, "POST", "", { token: a, body: { ...POST, region: "DXB" } })).j.field, "region");
    /* a closing day: the post ends at the end of that day, Kuwait time */
    r = await api(env, "POST", "", { token: a, body: { ...POST, closing: "2099-03-10" } });
    assert.equal(r.status, 201); assert.equal(r.j.post.expires_at, "2099-03-10T20:59:59.999Z");
    assert.equal((await env.DB.prepare("SELECT COUNT(*) AS n FROM partner_posts").first("n")), 1); // the refused ones stored nothing
  } finally { n.restore(); }
});

test("the plan: profile → 403 plan and a locked board; basic: 2 posts a month, the third is 429", async () => {
  const env = setup(), n = net();
  try {
    await switchOn(env, n);
    const pr = await member(env, n, "p@profile-kw.com", "profile");
    assert.equal((await api(env, "POST", "", { token: pr, body: POST })).j.code, "plan");
    const lb = await api(env, "GET", "/board", { token: pr });
    assert.equal(lb.j.locked, true); assert.equal(lb.j.items, undefined);
    const bs = await member(env, n, "b@basic-kw.com", "basic");
    assert.equal((await api(env, "POST", "", { token: bs, body: POST })).status, 201);
    assert.equal((await api(env, "POST", "", { token: bs, body: { ...POST, title: "تحالف ثان لمناقصة محطات التحويل" } })).status, 201);
    const third = await api(env, "POST", "", { token: bs, body: { ...POST, title: "تحالف ثالث لمناقصة مختلفة تماماً" } });
    assert.equal(third.status, 429); assert.equal(third.j.code, "partners_limit");
  } finally { n.restore(); }
});

test("ask → the poster sees the message without the name → accept → the requester is told, the team gets both companies to introduce them", async () => {
  const env = setup(), n = net();
  try {
    const at = await switchOn(env, n);
    const a = await member(env, n, "poster@trafo-kw.com", "premium", "Poster Co"), b = await member(env, n, "asker@trafo-two.com", "premium", "Asker Co"), pr = await member(env, n, "pp@profile-two.com", "profile");
    const id = (await api(env, "POST", "", { token: a, body: POST })).j.post.id;
    const MSG = { message: "لدينا خط محولات جاهز ونستطيع تغطية هذه البنود" };
    assert.equal((await api(env, "POST", `/${id}/request`, { token: b, body: MSG })).status, 404); // not live yet
    await adm(env, "POST", "/partners/" + id, { token: at, body: { status: "live" } });
    assert.equal((await api(env, "POST", `/${id}/request`, { token: pr, body: MSG })).j.code, "plan");
    assert.equal((await api(env, "POST", `/${id}/request`, { token: a, body: { message: "هذا إعلاني ولا ينبغي أن أطلب الانضمام" } })).j.code, "own_post");
    assert.equal((await api(env, "POST", `/${id}/request`, { token: b, body: { message: "كلمني واتساب 99887766 ونتفق" } })).j.code, "contact_in_text");
    assert.equal((await api(env, "POST", `/${id}/request`, { token: b, body: { message: "قصير" } })).status, 400);
    const r = await api(env, "POST", `/${id}/request`, { token: b, body: MSG });
    assert.equal(r.status, 201);
    assert.equal((await api(env, "POST", `/${id}/request`, { token: b, body: { message: "مرة ثانية لنفس الإعلان نفسه" } })).j.code, "already_asked");
    const toPoster = n.to("poster@trafo-kw.com").find(m => /طلب انضمام جديد/.test(m.subject));
    assert.ok(toPoster); assert.doesNotMatch(toPoster.text, /Asker Co|asker@/);
    let mine = await api(env, "GET", "", { token: a });
    assert.equal(mine.j.posts[0].requests.length, 1); assert.equal(mine.j.posts[0].requests[0].company, ""); assert.equal(mine.j.posts[0].requests[0].message, MSG.message);
    const rid = r.j.request.id;
    assert.equal((await api(env, "POST", `/requests/${rid}`, { token: b, body: { action: "accept" } })).status, 404); // only the poster accepts
    n.mail.length = 0;
    assert.equal((await api(env, "POST", `/requests/${rid}`, { token: a, body: { action: "accept" } })).j.status, "accepted");
    const intro = n.to(ADMIN).find(m => /عرّف شريكين/.test(m.subject));
    assert.ok(intro, "the team's introduction e-mail"); assert.match(intro.text, /Poster Co/); assert.match(intro.text, /Asker Co/); assert.match(intro.text, /asker@trafo-two\.com/);
    assert.ok(n.to("asker@trafo-two.com").some(m => /وافق على طلبك/.test(m.subject)));
    mine = await api(env, "GET", "", { token: a });
    assert.equal(mine.j.posts[0].requests[0].company, "Asker Co");
    const sent = await api(env, "GET", "", { token: b });
    assert.equal(sent.j.sent[0].status, "accepted");
    assert.equal((await api(env, "POST", `/requests/${rid}`, { token: a, body: { action: "decline" } })).status, 409);
    assert.equal((await api(env, "POST", `/requests/${rid}`, { token: b, body: { action: "withdraw" } })).status, 409);
  } finally { n.restore(); }
});

test("decline → the requester is told; withdraw while sent; close and delete my own post; another member's post is not found", async () => {
  const env = setup(), n = net();
  try {
    const at = await switchOn(env, n);
    const a = await member(env, n, "d1@plast-kw.com", "premium"), b = await member(env, n, "d2@plast-two.com", "premium"), c = await member(env, n, "d3@plast-three.com", "basic");
    const id = (await api(env, "POST", "", { token: a, body: { ...POST, kind: "capacity_offer" } })).j.post.id;
    await adm(env, "POST", "/partners/" + id, { token: at, body: { status: "live" } });
    const rb = (await api(env, "POST", `/${id}/request`, { token: b, body: { message: "نحتاج تصنيع خمسة آلاف قطعة شهرياً" } })).j.request.id;
    const rc = (await api(env, "POST", `/${id}/request`, { token: c, body: { message: "نريد خط تعبئة لمدة ثلاثة أشهر" } })).j.request.id;
    assert.equal((await api(env, "POST", `/requests/${rb}`, { token: a, body: { action: "decline" } })).j.status, "declined");
    assert.ok(n.to("d2@plast-two.com").some(m => /اعتذر عن طلبك/.test(m.subject)));
    assert.equal((await api(env, "POST", `/requests/${rc}`, { token: c, body: { action: "withdraw" } })).j.status, "withdrawn");
    assert.equal((await api(env, "GET", "", { token: a })).j.posts[0].requests.length, 1); // a withdrawn request leaves the poster's list
    assert.equal((await api(env, "DELETE", `/${id}`, { token: b })).status, 404);
    assert.equal((await api(env, "POST", `/${id}`, { token: a, body: { action: "close" } })).j.status, "closed");
    assert.equal((await api(env, "GET", "/board", { token: b })).j.items.length, 0);
    assert.equal((await api(env, "DELETE", `/${id}`, { token: a })).j.status, "deleted");
    assert.equal((await api(env, "GET", "", { token: a })).j.posts.length, 0);
    assert.equal((await adm(env, "GET", "/partners", { token: at })).j.items.length, 0);
  } finally { n.restore(); }
});

test("RETURNS_RX catches promised returns, not ordinary numbers (Made in Egypt Gate's cases)", () => {
  for (const s of ["عائد متوقع 30-50% سنوياً", "ROI 40%", "أرباح مضمونة", "20% أرباح شهرية", "guaranteed return", "ربح 25 في المية", "عائد ٣٠٪ سنوي"]) assert.ok(RETURNS_RX.test(toAscii(s)), s);
  for (const s of ["محولات 500 ك.ف.أ", "خصم 10% على الكميات الكبيرة", "نسبة المكون المحلي 40%", "طاقة 70% متاحة"]) assert.ok(!RETURNS_RX.test(toAscii(s)), s);
});

test("tenderRef keeps this site's tender / RFQ / project pages only", () => {
  assert.equal(tenderRef("https://www.madeinkuwaitgate.com/opportunity#ET-2026-1"), "/opportunity#et-2026-1");
  assert.equal(tenderRef("https://madeinkuwaitgate.pages.dev/opportunity.html#md3"), "/opportunity#md3");
  assert.equal(tenderRef("/project#p12"), "/project#p12");
  assert.equal(tenderRef("https://evil.example/opportunity#x"), null);
  assert.equal(tenderRef("https://www.madeinkuwaitgate.com.evil.example/opportunity#x"), null);
  assert.equal(tenderRef("/admin#x"), null);
  assert.equal(tenderRef("/opportunity"), null);
  assert.equal(tenderRef("/opportunity#<script>"), null);
  assert.equal(tenderRef(""), "");
});
