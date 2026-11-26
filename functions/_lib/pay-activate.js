// After a LIVE payment: the member's plan for the paid period, through activatePlan() of the accounts module (functions/_lib/auth.js).
// A sandbox payment moves no money and never activates anything (anyone could pay with a test card while the gateway is in sandbox).
// Durable and idempotent: one ledger row per invoice in pay_events (event_key "activate:<invoice id>"): "activating" →
// "activated:<ISO end>" or "error:<code>"; an unfinished or failed activation is retried on the next return / webhook / invoice view.
import { activatePlan } from "./auth.js";
import { line, now, iso } from "./db.js";

const DAY_MS = 86400000;
export const activationKey = inv => "activate:" + inv.id;

export async function activationState(env, inv) {
  if (!inv || inv.status !== "paid" || inv.paid_mode !== "live") return null;
  let r = null; try { r = await env.DB.prepare("SELECT result FROM pay_events WHERE provider = 'ngenius' AND event_key = ?").bind(activationKey(inv)).first("result"); } catch (e) { r = null; }
  const m = /^activated:(.+)$/.exec(r || "");
  return m ? { status: "done", plan_until: m[1] } : { status: "pending", plan_until: "" };
}

/* → "activated:<iso>" | "error:<code>" | "skipped:<why>" (never throws: the payment itself is already recorded) */
export async function activate(env, inv) {
  if (!inv || inv.status !== "paid") return "skipped:not_paid";
  if (inv.paid_mode !== "live") return "skipped:sandbox";
  const key = activationKey(inv);
  try {
    const cur = await env.DB.prepare("SELECT result FROM pay_events WHERE provider = 'ngenius' AND event_key = ?").bind(key).first("result");
    if (/^activated:/.test(cur || "")) return cur;
    if (!cur) await env.DB.prepare("INSERT INTO pay_events (provider, event_key, kind, invoice_id, payment_id, result, created_at) VALUES ('ngenius', ?, 'activate', ?, '', 'activating', ?) ON CONFLICT(provider, event_key) DO NOTHING").bind(key, inv.id, now()).run();
    const from = Math.max(Date.parse(inv.paid_at) || Date.now(), Date.now() - DAY_MS);
    const until = iso(from + (+inv.period_days || 365) * DAY_MS);
    let r; try { r = await activatePlan(env, inv.email, inv.plan, until); } catch (e) { r = { ok: false, code: /no such table/i.test(String(e && e.message)) ? "accounts_off" : "exception" }; }
    const result = r && r.ok ? "activated:" + until : "error:" + line((r && r.code) || "failed", 40);
    await env.DB.prepare("UPDATE pay_events SET result = ? WHERE provider = 'ngenius' AND event_key = ? AND result NOT LIKE 'activated:%'").bind(result, key).run();
    return result;
  } catch (e) { console.warn("pay activation", inv.no, (e && e.message) || e); return "error:exception"; }
}
