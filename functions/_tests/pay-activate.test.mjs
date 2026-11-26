// node --test functions/_tests/*.test.mjs — a LIVE payment activates the member's plan (activatePlan of functions/_lib/auth.js) once;
// a sandbox payment never does; a failed activation is retried by the invoice view.
import test from "node:test";
import assert from "node:assert/strict";
import { onRequest as inquiries } from "../api/inquiries/[[path]].js";
import { onRequest as pay } from "../api/pay/[[path]].js";
import { _clearTokenCache } from "../_lib/pay-ngenius.js";
import { payEnv, call, signupBody, mockNgenius } from "./pay-helpers.mjs";

async function paidFlow(env, ng, plan = "partner") {
  const r = await call(inquiries, env, "/api/inquiries", { method: "POST", body: signupBody({ plan }) });
  const t = r.data.invoice.pay_url.split("#inv=")[1];
  await call(pay, env, "/api/pay/checkout", { method: "POST", body: { t } });
  const ref = env.DB.rows("SELECT provider_ref FROM payments ORDER BY created_at DESC LIMIT 1")[0].provider_ref;
  await call(pay, env, `/api/pay/return/ngenius?t=${t}?ref=${ref}`);
  return { t, ref };
}
test.beforeEach(() => _clearTokenCache());

test("live payment → the member gets the plan for a year, exactly once", async () => {
  const env = payEnv({ NGENIUS_ENV: "live" }), ng = mockNgenius({ state: "PURCHASED" });
  try {
    const { t, ref } = await paidFlow(env, ng, "partner");
    const [m] = env.DB.rows("SELECT * FROM members");
    assert.equal(m.email, "info@example.ae"); assert.equal(m.plan, "partner");
    const days = (Date.parse(m.plan_until) - Date.now()) / 86400000;
    assert.ok(days > 364 && days < 366, "about one year: " + days);
    const v = await call(pay, env, "/api/pay/invoice?t=" + t);
    assert.equal(v.data.activation.status, "done"); assert.equal(v.data.activation.plan_until, m.plan_until);
    await call(pay, env, "/api/pay/webhook/ngenius", { method: "POST", body: { order: { reference: ref } } });
    assert.equal(env.DB.rows("SELECT * FROM members").length, 1);
    assert.equal(env.DB.rows("SELECT * FROM members")[0].plan_until, m.plan_until);
  } finally { ng.restore(); }
});

test("sandbox payment → paid, but no plan is activated", async () => {
  const env = payEnv(), ng = mockNgenius({ state: "PURCHASED" });
  try {
    const { t } = await paidFlow(env, ng);
    assert.equal(env.DB.rows("SELECT status FROM invoices")[0].status, "paid");
    assert.equal(env.DB.rows("SELECT * FROM members").length, 0);
    assert.equal((await call(pay, env, "/api/pay/invoice?t=" + t)).data.activation, null);
  } finally { ng.restore(); }
});

test("activation that fails (accounts table missing) stays pending and is retried by the invoice view", async () => {
  const env = payEnv({ NGENIUS_ENV: "live" }), ng = mockNgenius({ state: "PURCHASED" });
  try {
    env.DB.db.exec("ALTER TABLE members RENAME TO members_x");
    const { t } = await paidFlow(env, ng);
    assert.equal(env.DB.rows("SELECT status FROM invoices")[0].status, "paid", "the payment counts even if the activation failed");
    assert.match(env.DB.rows("SELECT result FROM pay_events WHERE event_key LIKE 'activate:%'")[0].result, /^error:/);
    assert.equal((await call(pay, env, "/api/pay/invoice?t=" + t)).data.activation.status, "pending");
    env.DB.db.exec("ALTER TABLE members_x RENAME TO members");
    const v = await call(pay, env, "/api/pay/invoice?t=" + t);
    assert.equal(v.data.activation.status, "done");
    assert.equal(env.DB.rows("SELECT plan FROM members")[0].plan, "partner");
  } finally { ng.restore(); }
});
