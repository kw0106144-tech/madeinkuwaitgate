// node --test — «مصادر المناقصات» in /admin (khaled 2026-12-23): only an admin mailbox gets a tender's source; a visitor, a signed-in
// member and a paying member get 401 / 403 and no link at all; the sources stay locked in the build and open only with SOURCES_KEY.
import { test } from "node:test";
import assert from "node:assert/strict";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { envOf, ORIGIN } from "./pay-helpers.mjs";
import { handleAuth } from "../_lib/auth.js";
import { handleAdmin } from "../_lib/admin.js";
import { setSourcesData, sources } from "../_lib/sources.js";
import { SETTINGS } from "../_lib/content.js";

const ADMIN = SETTINGS.find(s => s[0] === "email")[4], NOW = Date.now(), D = n => new Date(NOW + 108e5 + n * 864e5).toISOString().slice(0, 10);
const { publicKey, privateKey } = crypto.generateKeyPairSync("rsa", { modulusLength: 2048 });
const SOURCES_KEY = privateKey.export({ type: "pkcs8", format: "der" }).toString("base64");
const dir = mkdtempSync(join(tmpdir(), "src-")), vault = join(dir, "admin.jsonl");
writeFileSync(join(dir, "admin.pub"), publicKey.export({ type: "spki", format: "pem" }));
const lock = items => execFileSync("node", [new URL("../../tools/sources/seal.mjs", import.meta.url).pathname, vault, join(dir, "admin.pub")], { input: JSON.stringify(items) });
lock([{ i: "a1", k: ["k1"], u: "https://portal.example/notice/1", n: "Portal One", s: D(-20) }, { i: "old-id", k: ["k2"], u: "https://two.example/2", n: "two.example", s: D(-1) }]);
lock([{ i: "a1", k: ["k1"], u: "https://portal.example/notice/1", n: "Portal One", s: D(-16) }, { i: "x1", k: ["kx"], u: "javascript:alert(1)", n: "bad", s: D(0) }, { i: "l1", k: ["kl"], u: "https://list.example/", n: "l", s: D(0) }, { i: "l2", k: ["kl"], u: "https://list.example/", n: "l", s: D(0) }]);
const row = (i, o) => ({ i, k: [], kw: 1, r: "R-" + i, t: "مناقصة " + i, e: "جهة", c: "الكويت", ce: "Kuwait", g: "gov", p: D(-30), d: D(5), m: [], ...o });
const DATA = { rows: [row("a1"), row("b1", { k: ["k2"], m: ["details"] }), row("c1", { d: D(0) }), row("x1", { kw: 0, d: D(9) }), row("n1", { k: ["kl"], d: D(7) })], locked: readFileSync(vault, "utf8").trim().split("\n").map(l => JSON.parse(l)) };

const mail = [];
globalThis.fetch = async (u, init = {}) => { if (String(u) === "https://api.resend.com/emails") { mail.push(JSON.parse(init.body)); return new Response(JSON.stringify({ id: "re_" + mail.length }), { status: 200 }); } throw new Error("unexpected fetch " + u); };
const rq = (path, { method = "GET", token, body } = {}) => new Request(ORIGIN + path, { method, headers: { "CF-Connecting-IP": "203.0.113.7", ...(token ? { Authorization: "Bearer " + token } : {}), ...(body !== undefined ? { "Content-Type": "application/json", Origin: ORIGIN } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) });
async function signIn(env, email) {
  await handleAuth(rq("/api/auth/request", { method: "POST", body: { email, lang: "ar" } }), env);
  return (await (await handleAuth(rq("/api/auth/verify", { method: "POST", body: { email, code: (/\b(\d{6})\b/.exec(mail[mail.length - 1].text) || [])[1] } }), env)).json()).token;
}

test("nothing of the build names a source without the key", () => { assert.doesNotMatch(JSON.stringify(DATA), /portal\.example|two\.example|Portal One/); });

test("a visitor and a paying member get nothing; an admin gets the sources", async () => {
  setSourcesData(DATA);
  const env = envOf({ RESEND_API_KEY: "re_test_dummy", SOURCES_KEY });
  env.DB.db.prepare("INSERT INTO members (id, email, plan, plan_until, created_at) VALUES ('mpay', 'buyer@company.example', 'strategic', ?, ?)").run(new Date(NOW + 9e9).toISOString(), new Date(NOW).toISOString());
  const member = await signIn(env, "buyer@company.example"); assert.ok(member);
  for (const p of ["/api/me/admin/sources", "/api/me/admin/sources?state=all", "/api/me/admin/sources.csv"]) {
    for (const [token, status] of [[undefined, 401], ["v2.bad.token", 401], [member, 403]]) {
      const r = await handleAdmin(rq(p, { token }), env), t = await r.text();
      assert.equal(r.status, status, p); assert.doesNotMatch(t, /portal\.example|two\.example|Portal One|مناقصة a1/);
    }
  }
  const t = await signIn(env, ADMIN), r = await handleAdmin(rq("/api/me/admin/sources", { token: t }), env), j = await r.json();
  assert.equal(r.status, 200); assert.match(r.headers.get("Cache-Control"), /no-store/);
  assert.equal(j.unlocked, true); assert.equal(j._all, undefined);
  assert.deepEqual(j.rows.map(x => x.ref), ["R-a1", "R-b1", "R-n1", "R-x1"], "open only, the nearest closing first; one that closes today is closed");
  const [a, b, n, x] = j.rows;
  assert.equal(a.url, "https://portal.example/notice/1"); assert.equal(a.seen, D(-16)); assert.equal(a.stale, true, "the newest reading counts, older than 14 days");
  assert.equal(b.url, "https://two.example/2", "found by the hash of its source page"); assert.deepEqual(b.missing, ["details"]); assert.equal(b.stale, false);
  assert.equal(n.url, "", "a page that lists many tenders is never guessed as this one's"); assert.ok(n.missing.includes("source"));
  assert.equal(x.url, "", "only http(s) links"); assert.ok(x.missing.includes("source"));
  assert.equal(j.counts.total, 4); assert.equal(j.counts.with_source, 2); assert.equal(j.counts.stale, 1); assert.equal(j.counts.incomplete, 3);
  const g = async q => (await handleAdmin(rq("/api/me/admin/sources" + q, { token: t }), env)).json();
  assert.equal((await g("?state=all")).total, 5); assert.equal((await g("?place=intl")).total, 1); assert.equal((await g("?flag=stale")).total, 1); assert.equal((await g("?host=two.example")).total, 1); assert.equal((await g("?q=r-b1")).total, 1); assert.equal((await g("?page=99")).page, 1);
  const c = await handleAdmin(rq("/api/me/admin/sources.csv?flag=stale", { token: t }), env), csv = await c.text();
  assert.match(csv, /portal\.example/); assert.doesNotMatch(csv, /two\.example/);
  assert.equal(env.DB.db.prepare("SELECT COUNT(*) AS n FROM admin_audit WHERE action = 'export' AND target = 'sources.csv'").get().n, 1);
});

test("without the key, or with another one, the page says so and shows no link", async () => {
  setSourcesData(DATA);
  const u = new URL(ORIGIN + "/api/me/admin/sources");
  const none = await sources({}, u); assert.equal(none.unlocked, false); assert.equal(none.counts.total, 4); assert.ok(none.rows.every(r => !r.url)); assert.ok(!none.rows[0].missing.includes("source"));
  const other = crypto.generateKeyPairSync("rsa", { modulusLength: 2048 }).privateKey.export({ type: "pkcs8", format: "der" }).toString("base64");
  const bad = await sources({ SOURCES_KEY: other }, u); assert.equal(bad.unreadable, 2); assert.ok(bad.rows.every(r => !r.url));
});
