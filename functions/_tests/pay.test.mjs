// node --test functions/_tests/  — /api/pay: the public invoice view, online checkout refused (bank transfer only, owner decision
// 2026-11-26), the former N-Genius return / webhook unreachable, fail soft without D1; the N-Genius adapter helpers (code kept, unused).
import test from "node:test";
import assert from "node:assert/strict";
import { onRequest as inquiries } from "../api/inquiries/[[path]].js";
import { onRequest as pay } from "../api/pay/[[path]].js";
import { ngClassify, okPayPage, ngConfig } from "../_lib/pay-ngenius.js";
import { returnQuery } from "../_lib/pay.js";
import { envOf, payEnv, call, signupBody, mockNgenius, OUTLET } from "./pay-helpers.mjs";

async function signup(env, plan = "basic") {
  const r = await call(inquiries, env, "/api/inquiries", { method: "POST", body: signupBody({ plan }) });
  assert.equal(r.status, 201);
  return { ...r.data, t: r.data.invoice.pay_url.split("#inv=")[1] };
}
const view = (env, t, ip) => call(pay, env, "/api/pay/invoice?t=" + t, ip ? { ip } : {});
const checkout = (env, t, lang = "ar") => call(pay, env, "/api/pay/checkout", { method: "POST", body: { t, lang } });

test("public invoice view: amounts and status, bank transfer, no personal data beyond the company", async () => {
  const env = envOf(), s = await signup(env, "premium");
  const r = await view(env, s.t);
  assert.equal(r.status, 200);
  const i = r.data.invoice;
  assert.deepEqual([i.no, i.status, i.plan, i.net_minor, i.vat_minor, i.total_minor, i.currency, i.vat_bp], [s.invoice.no, "open", "premium", 2500000, 125000, 2625000, "AED", 500]);
  assert.equal(i.company, "مصنع الاختبار للصناعات");
  assert.equal(r.data.method, "bank_transfer"); assert.equal(r.data.review.state, "open");
  const txt = JSON.stringify(r.data);
  for (const pii of ["example.ae", "+971", "أحمد", "100123456700003", "CN-1234567"]) assert.ok(!txt.includes(pii), "no " + pii);
  assert.equal((await view(env, "x".repeat(32))).status, 404);
  assert.equal((await view(env, "short")).status, 404);
});

test("online checkout is refused with the bank-transfer answer, even with the N-Genius keys set; nothing reaches the gateway", async () => {
  for (const env of [envOf(), payEnv({ NGENIUS_ENV: "live" })]) {
    const s = await signup(env), ng = mockNgenius({ state: "PURCHASED" });
    try {
      const r = await checkout(env, s.t);
      assert.equal(r.status, 410); assert.equal(r.data.code, "bank_transfer_only");
      assert.match(r.data.error, /الدفع بالتحويل البنكي فقط/); assert.match(r.data.error, /bank transfer only/);
      assert.equal(ng.calls.length, 0);
      assert.equal(env.DB.rows("SELECT * FROM payments").length, 0);
      assert.equal(env.DB.rows("SELECT status FROM invoices")[0].status, "open");
      assert.equal(env.DB.rows("SELECT action FROM pay_audit")[0].action, "checkout_refused");
      // the former gateway paths: the return lands on the invoice page without any query; the webhook is refused
      const back = await call(pay, env, `/api/pay/return/ngenius?t=${s.t}?ref=ord-1`);
      assert.equal(back.status, 303); assert.equal(back.headers.get("Location"), "/pay.html#inv=" + s.t);
      const w = await call(pay, env, "/api/pay/webhook/ngenius", { method: "POST", body: { order: { reference: "ord-0001-aaaa-bbbb" } } });
      assert.equal(w.status, 410);
      assert.equal(ng.calls.length, 0);
      assert.equal((await call(pay, env, "/api/pay/checkout")).status, 405);
    } finally { ng.restore(); }
  }
});

test("fail soft without D1: 503 db_off; health says bank transfer", async () => {
  const t = "A".repeat(32);
  assert.equal((await view({}, t)).data.code, "db_off");
  assert.equal((await checkout({}, t)).data.code, "db_off");
  assert.equal((await call(pay, {}, "/api/pay/proof", { method: "POST", body: { t } })).data.code, "db_off");
  assert.deepEqual((await call(pay, {}, "/api/pay/health")).data, { ok: true, db: false, method: "bank_transfer", review: false });
});

test("adapter helpers", () => {
  assert.equal(ngClassify({ _embedded: { payment: [{ state: "FAILED" }, { state: "CAPTURED", _id: "x" }] } }).status, "paid");
  assert.equal(ngClassify({ _embedded: { payment: [{ state: "DECLINED" }] } }).status, "failed");
  assert.equal(ngClassify({ _embedded: { payment: [{ state: "AWAIT_3DS" }] } }).status, "pending");
  assert.equal(ngClassify({}).status, "pending");
  assert.ok(okPayPage("https://paypage.ngenius-payments.com/?code=1"));
  for (const u of ["http://paypage.ngenius-payments.com/", "https://ngenius-payments.com.evil.io/", "https://user:pw@paypage.ngenius-payments.com/", "https://paypage.ngenius-payments.com:8443/", "javascript:alert(1)"]) assert.equal(okPayPage(u), false, u);
  assert.equal(ngConfig({ NGENIUS_API_KEY: "short", NGENIUS_OUTLET_REF: OUTLET }).ready, false);
  assert.equal(ngConfig({ NGENIUS_API_KEY: "k".repeat(20), NGENIUS_OUTLET_REF: "not-a-uuid" }).ready, false);
  assert.equal(ngConfig({ NGENIUS_ENV: "LIVE" }).host, "api-gateway.ngenius-payments.com");
  assert.equal(ngConfig({ NGENIUS_ENV: "prod" }).mode, "sandbox");
  const q = returnQuery(new URL("https://x/api/pay/return/ngenius?t=abc?ref=r1"));
  assert.deepEqual([q.get("t"), q.get("ref")], ["abc", "r1"]);
});
