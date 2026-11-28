/* The customer's INVOICE (PDF; a tax invoice once a VAT applies) once the invoice is paid: the values come only from the invoice row and the company's own
   registration form (inquiries.payload_json); functions/_lib/invoice-pdf.js draws them on the invoice page.
   - invoiceDocument(env, inv) -> {filename, bytes} | null (null while the invoice is not paid);
   - GET /api/pay/invoice-pdf?t=<payment token> (the customer's invoice page) or ?i=&k= (the owner's review page). */
import { ApiError, needDb, line, rateOk, ipHash, TOKEN_RX } from "./db.js";
import { invoicePdf, toBase64 } from "./invoice-pdf.js";
import { activationState } from "./pay-activate.js";

const EMIRATE = { DOH: ["Doha", "الدوحة"], RAY: ["Al Rayyan", "الريان"], WAK: ["Al Wakrah", "الوكرة"], KHO: ["Al Khor and Al Thakhira", "الخور والذخيرة"], SHA: ["Al Shamal", "الشمال"], USL: ["Umm Salal", "أم صلال"], DAA: ["Al Daayen", "الضعاين"], SHH: ["Al Shahaniya", "الشحانية"] };  // the 8 municipalities of Qatar
const AR = /[؀-ۿ]/;
const amt = m => (Math.round(Number(m) || 0) / 100).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const day = (d, long) => { try { return new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Qatar" }).format(d).replace(/^(\d+) (\w+) (\d+)$/, long ? "$1 $2 $3" : "$1 $2, $3"); } catch (e) { return ""; } };

export async function invoiceValues(env, inv) {
  if (!inv || inv.status !== "paid") return null;
  let q = null; try { q = inv.inquiry_ref ? await env.DB.prepare("SELECT company, email, phone, municipality, payload_json FROM inquiries WHERE ref = ?").bind(inv.inquiry_ref).first() : null; } catch (e) { q = null; }
  let p = {}; try { p = JSON.parse((q && q.payload_json) || "{}") || {}; } catch (e) { p = {}; }
  const ar = AR.test(String(p.address || "")), em = EMIRATE[String(p.municipality || (q && q.municipality) || "").toUpperCase()];
  const address = [p.address, em ? em[ar ? 1 : 0] : "", p.pob ? (ar ? "ص.ب " : "P.O. Box ") + p.pob : ""].filter(Boolean).join(ar ? "، " : ", ");
  const paid = new Date(inv.paid_at || inv.updated_at || Date.now());
  const st = await activationState(env, inv).catch(() => null);
  let period = "";
  if (st && st.status === "done" && st.plan_until) {
    const end = new Date(st.plan_until), start = new Date(end.getTime() - (Number(inv.period_days) || 365) * 86400000);
    period = `Subscription period: ${day(start, true)} - ${day(new Date(end.getTime() - 86400000), true)}`;
  } else {
    period = `Subscription period: ${Number(inv.period_days) || 365} days from activation`;
  }
  const rate = (Number(inv.vat_bp) || 0) / 100;
  return {
    no: inv.no, date: day(paid),
    company: p.company || inv.company || (q && q.company) || "", address, tel: p.tel || (q && q.phone) || "", email: inv.email || p.email || "", trn: p.trn || "",
    package: inv.plan_name_en || inv.plan, description: "Annual registration in MADE IN QATAR GATE (madeinqatar.qa)", period,
    qty: "1", unit: amt(inv.net_minor), vat: amt(inv.vat_minor), amount: amt(inv.total_minor),
    subtotal: amt(inv.net_minor) + " QAR", vatTotal: amt(inv.vat_minor) + " QAR", total: amt(inv.total_minor) + " QAR",
    taxable: amt(inv.net_minor), tax: amt(inv.vat_minor), taxableTotal: amt(inv.net_minor) + " QAR", taxTotal: amt(inv.vat_minor) + " QAR",
    rate,
  };
}

/* Qatar (owner 2026-11-28): the invoice template waits for the issuer's data (legal name, CR, address, bank or gateway, stamp:
   docs/OWNER-TODO.md), as the Saudi one did. Until then no PDF is issued: the customer's page and the e-mails say the invoice is sent
   by the platform team (503 invoice_pending); nothing of another platform's template is ever printed. */
export const TEMPLATE_READY = false;
// o.ready: the tests only (to check the PDF drawing while the template is pending); every caller in the code passes nothing
export async function invoiceDocument(env, inv, o = {}) {
  if (!(o.ready != null ? o.ready : TEMPLATE_READY)) return null;
  const v = await invoiceValues(env, inv);
  if (!v) return null;
  return { filename: `Tax-Invoice-${String(inv.no).replace(/[^A-Za-z0-9-]/g, "")}.pdf`, bytes: invoicePdf(v) };
}
export const asAttachment = doc => ({ filename: doc.filename, content: toBase64(doc.bytes) });

/* GET /api/pay/invoice-pdf: the paid invoice, for the customer (payment token) or the owner (review key) */
export async function invoicePdfResponse(env, request, url, byKey) {
  needDb(env);
  if (!(await rateOk(env, "invpdf|" + await ipHash(request, env), 30, 600))) throw new ApiError(429, "rate_limited", "طلبات كثيرة، حاول بعد قليل. / Too many requests, please try again shortly.");
  let inv = null;
  const t = line(url.searchParams.get("t"), 64);
  if (t) inv = TOKEN_RX.test(t) ? await env.DB.prepare("SELECT * FROM invoices WHERE pay_token = ?").bind(t).first() : null;
  else inv = await byKey(url.searchParams.get("i"), url.searchParams.get("k"));
  if (!inv) throw new ApiError(404, "not_found", "الفاتورة غير موجودة. / Invoice not found.");
  if (inv.status !== "paid") throw new ApiError(409, "not_paid", "الفاتورة الضريبية تصدر بعد تأكيد وصول المبلغ. / The tax invoice is issued once the payment is confirmed.");
  const doc = await invoiceDocument(env, inv);
  if (!doc) throw new ApiError(503, "invoice_pending", "الفاتورة تصلكم من فريق المنصة. / The invoice is sent to you by the platform team.");
  return new Response(doc.bytes, { status: 200, headers: { "Content-Type": "application/pdf", "Content-Disposition": `${url.searchParams.get("dl") === "1" ? "attachment" : "inline"}; filename="${doc.filename}"`,
    "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer" } });
}
