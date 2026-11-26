import test from "node:test";
import assert from "node:assert/strict";
import { messagesFor, teamMessage, mailInquiry } from "../_lib/inquiry-mail.js";

const v = { kind: "signup", name: "Ali", company: "ACME Steel", email: "ali@example.com", phone: "", emirate: "DXB", subject: "", message: "", lang: "ar" };
const ans = { ref: "MUAE-2026-000001", invoice: { no: "INV-2026-000001", plan: "basic", net: 10000, vat: 500, total: 10500, currency: "AED", pay_url: "/pay.html#inv=abc" } };

test("signup: the payer gets the invoice with the full payment link and the amounts", () => {
  const [m] = messagesFor("https://madeinuaegate.pages.dev", v, ans);
  assert.equal(m.to, "ali@example.com");
  assert.match(m.text, /https:\/\/madeinuaegate\.pages\.dev\/pay\.html#inv=abc/);
  assert.match(m.text, /10,500\.00 AED/);
  assert.match(m.text, /الباقة الأساسية/);
  assert.match(m.text, /Basic package/);
  assert.match(m.subject, /INV-2026-000001/);
  // bank transfer only (owner decision 2026-11-26): the bank details, the reference to write, the upload button; no online payment
  for (const x of ["AE860030012861407920001", "12861407920001", "ETENDER GATE PORTAL", "ADCBAEAAXXX", "الدفع بالتحويل البنكي فقط", "bank transfer only"]) assert.ok(m.text.includes(x), x);
  assert.match(m.html, /رفع إيصال التحويل/); assert.match(m.html, /Upload the transfer receipt/);
  assert.doesNotMatch(m.text + m.html, /ادفع الآن|Pay now|online only|إلكتروني فقط/);
});

test("rfq: the sender gets the reference, no invoice", () => {
  const [m] = messagesFor("https://x", { ...v, kind: "rfq" }, { ref: "MUAE-2026-000002" });
  assert.match(m.text, /MUAE-2026-000002/);
  assert.doesNotMatch(m.text, /pay\.html/);
});

test("team copy goes to TEAM_EMAIL with reply-to the sender", () => {
  const t = teamMessage({ TEAM_EMAIL: "team@example.com" }, v, ans);
  assert.equal(t.to, "team@example.com");
  assert.equal(t.replyTo, "ali@example.com");
  assert.match(t.subject, /MUAE-2026-000001/);
});

test("no e-mail key → nothing sent, no fetch", async () => {
  let called = 0; const f = globalThis.fetch; globalThis.fetch = async () => { called++; return new Response("{}"); };
  try { assert.deepEqual(await mailInquiry({}, "https://x", { kind: "contact" }, ans), { sent: 0 }); assert.equal(called, 0); }
  finally { globalThis.fetch = f; }
});
