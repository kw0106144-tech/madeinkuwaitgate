// node --test functions/_tests/*.test.mjs — the automatic TAX INVOICE (PDF) of a paid invoice: attached to the «activated» e-mail,
// downloadable from the customer's invoice page (payment token) and the owner's review page (review key), never before the payment
// is confirmed; Arabic names are shaped; nothing from another customer and nothing invented. Resend is mocked.
import test from "node:test";
import assert from "node:assert/strict";
import { onRequest as inquiries } from "../api/inquiries/[[path]].js";
import { onRequest as pay } from "../api/pay/[[path]].js";
import { reviewKey } from "../_lib/pay-bank.js";
import { invoicePdf, shapeArabic, visualRtl } from "../_lib/invoice-pdf.js";
import { invoiceValues } from "../_lib/invoice-doc.js";
import { envOf, call, signupBody } from "./pay-helpers.mjs";

const PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";
function mockResend() {
  const sent = [], real = globalThis.fetch; let n = 0;
  globalThis.fetch = async (url, init = {}) => {
    if (String(url) !== "https://api.resend.com/emails") throw new Error("unexpected fetch " + url);
    sent.push(JSON.parse(init.body));
    return new Response(JSON.stringify({ id: "mail-" + (++n) }), { status: 200, headers: { "Content-Type": "application/json" } });
  };
  return { sent, restore() { globalThis.fetch = real; } };
}
async function paidInvoice(env, plan = "premium") {
  const r = await call(inquiries, env, "/api/inquiries", { method: "POST", body: signupBody({ plan, lang: "ar" }) });
  const inv = env.DB.rows("SELECT * FROM invoices WHERE no = ?", r.data.invoice.no)[0];
  const t = r.data.invoice.pay_url.split("#inv=")[1], k = await reviewKey(env, inv.id);
  return { t, k, id: inv.id, no: inv.no };
}
const latin1 = b => Buffer.from(b).toString("latin1");

test("Arabic shaping: contextual forms, lam-alef, right-to-left order with Latin and numbers kept", () => {
  assert.deepEqual(shapeArabic("مصنع"), [0xFEE3, 0xFEBC, 0xFEE8, 0xFECA]);
  assert.deepEqual(shapeArabic("الإمارات"), [0xFE8D, 0xFEF9, 0xFEE3, 0xFE8E, 0xFEAD, 0xFE8D, 0xFE95], "lam + alef with hamza below = one ligature");
  const v = visualRtl(shapeArabic("مصنع ABC 12"));
  assert.equal(String.fromCodePoint(...v), "ABC 12 " + String.fromCodePoint(0xFECA, 0xFEE8, 0xFEBC, 0xFEE3), "like the Unicode bidi order: the Latin run on the left of the Arabic");
});

test("the PDF: one A4 page, the template's background, the values as text in embedded fonts", () => {
  const b = invoicePdf({ no: "INV-2026-000001", date: "1 Dec, 2026", company: "شركة الاختبار ذ.م.م", total: "10,500.00 AED", qty: "1" });
  const s = latin1(b);
  assert.ok(s.startsWith("%PDF-1.7")); assert.ok(s.trimEnd().endsWith("%%EOF"));
  assert.match(s, /\/MediaBox \[0 0 595\.276 841\.89\]/); assert.equal((s.match(/\/Type \/Page /g) || []).length, 1);
  assert.match(s, /\/Filter \/DCTDecode/); assert.match(s, /\/FontFile2/); assert.match(s, /\/ToUnicode/);
  assert.match(s, /DejaVu/, "an Arabic value uses the Arabic font");
  const xref = Number(/startxref\n(\d+)/.exec(s)[1]);
  assert.equal(s.slice(xref, xref + 4), "xref", "the cross-reference offset is right");
  assert.ok(b.length < 600 * 1024, "small enough for an e-mail: " + b.length);
});

test("not paid → no tax invoice; paid → attached to the «activated» e-mail and downloadable by token and by review key", async () => {
  const env = envOf({ RESEND_API_KEY: "re_test_not_real", TEAM_EMAIL: "team@example.com" }), rs = mockResend();
  try {
    const s = await paidInvoice(env);
    const before = await call(pay, env, "/api/pay/invoice-pdf?t=" + s.t);
    assert.equal(before.status, 409); assert.equal(before.data.code, "not_paid");
    await call(pay, env, "/api/pay/proof", { method: "POST", body: { t: s.t, file: PNG, type: "image/png", name: "r.png" } });
    rs.sent.length = 0;
    const a = await call(pay, env, "/api/pay/activate", { method: "POST", body: { i: s.id, k: s.k } });
    assert.equal(a.status, 200); assert.equal(a.data.mailed, true);
    const m = rs.sent[0];
    assert.equal(m.attachments.length, 1);
    assert.equal(m.attachments[0].filename, `Tax-Invoice-${s.no}.pdf`);
    const pdf = latin1(Buffer.from(m.attachments[0].content, "base64"));
    assert.ok(pdf.startsWith("%PDF-")); assert.match(m.text, /الفاتورة الضريبية مرفقة/); assert.match(m.text, /tax invoice is attached/);

    const byToken = await call(pay, env, "/api/pay/invoice-pdf?t=" + s.t + "&dl=1");
    assert.equal(byToken.status, 200); assert.equal(byToken.headers.get("Content-Type"), "application/pdf");
    assert.match(byToken.headers.get("Content-Disposition"), /^attachment; filename="Tax-Invoice-INV-/);
    assert.match(byToken.headers.get("Cache-Control"), /no-store/);
    assert.ok(latin1(new Uint8Array(await byToken.res.arrayBuffer())).startsWith("%PDF-"));
    assert.equal((await call(pay, env, `/api/pay/invoice-pdf?i=${s.id}&k=${s.k}`)).status, 200);
    assert.equal((await call(pay, env, `/api/pay/invoice-pdf?i=${s.id}&k=${"0".repeat(s.k.length)}`)).status, 403, "a wrong review key");
    assert.equal((await call(pay, env, "/api/pay/invoice-pdf?t=" + "x".repeat(32))).status, 404);
    assert.equal((await call(pay, env, "/api/pay/invoice-pdf?t=" + s.t, { method: "POST", body: {} })).status, 405);
  } finally { rs.restore(); }
});

test("the values come from the invoice and the company's own form only", async () => {
  const env = envOf(), s = await paidInvoice(env, "basic");
  env.DB.db.exec("UPDATE invoices SET status = 'paid', paid_at = '2026-12-01T08:00:00.000Z', paid_mode = 'live'");
  const inv = env.DB.rows("SELECT * FROM invoices")[0];
  const v = await invoiceValues(env, inv);
  assert.equal(v.no, s.no); assert.equal(v.date, "1 Dec, 2026");
  assert.equal(v.company, "مصنع الاختبار للصناعات"); assert.equal(v.trn, "100123456700003"); assert.equal(v.tel, "+971 4 123 4567");
  assert.equal(v.email, "info@example.ae"); assert.equal(v.address, "المنطقة الصناعية، دبي، دبي، ص.ب 12345");
  assert.equal(v.package, "Basic package"); assert.deepEqual([v.unit, v.vat, v.amount], ["10,000.00", "500.00", "10,500.00"]);
  assert.equal(v.total, "10,500.00 AED"); assert.equal(v.taxableTotal, "10,000.00 AED"); assert.equal(v.taxTotal, "500.00 AED");
  assert.equal(await invoiceValues(env, { ...inv, status: "open" }), null);
});
