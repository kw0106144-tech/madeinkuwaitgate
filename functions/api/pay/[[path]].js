// /api/pay — invoice payment by BANK TRANSFER (owner decision 2026-11-26; logic: functions/_lib/pay.js, functions/_lib/pay-bank.js).
//   GET invoice?t= · POST proof {t, file, type, name, note} · GET review?i=&k= · GET proof-file?i=&k=&n= · POST activate {i, k}
//   POST reject {i, k, reason} · GET invoice-pdf?t= | ?i=&k= (the paid TAX INVOICE as a PDF) · POST checkout → 410 bank_transfer_only · GET health
// Online card payment is off: the N-Genius return and webhook are not routed (functions/_lib/pay-ngenius.js stays, unused).
import { json, errOut, readJson, sameOrigin } from "../../_lib/db.js";
import { invoiceView, checkout, payHealth, siteOrigin } from "../../_lib/pay.js";
import { submitProof, review, proofFile, activateInvoice, rejectInvoice, checkKey, PROOF_BODY_MAX } from "../../_lib/pay-bank.js";
import { invoicePdfResponse } from "../../_lib/invoice-doc.js";

const BANK_ONLY_OLD = { error: "الدفع الإلكتروني متوقف؛ الدفع بالتحويل البنكي فقط. / Online payment is off; payment is by bank transfer only.", code: "bank_transfer_only" };

export async function onRequest(context) {
  const { request, env } = context, url = new URL(request.url), p = url.pathname.replace(/\/+$/, ""), m = request.method;
  const post = () => { if (m !== "POST") return json(405, { error: "POST only", code: "method" }, { Allow: "POST" }); sameOrigin(request, url); return null; };
  const get = () => (m !== "GET" ? json(405, { error: "GET only", code: "method" }, { Allow: "GET" }) : null);
  try {
    if (p === "/api/pay/health") return json(200, payHealth(env));
    if (p === "/api/pay/invoice") return get() || json(200, await invoiceView(env, request, url));
    if (p === "/api/pay/review") return get() || json(200, await review(env, request, url));
    if (p === "/api/pay/proof-file") return get() || (await proofFile(env, request, url));
    if (p === "/api/pay/invoice-pdf") return get() || (await invoicePdfResponse(env, request, url, (i, k) => checkKey(env, request, i, k)));
    if (p === "/api/pay/proof") return post() || json(200, await submitProof(env, request, siteOrigin(env, url), await readJson(request, PROOF_BODY_MAX), context.waitUntil ? x => context.waitUntil(x) : null));
    if (p === "/api/pay/activate") return post() || json(200, await activateInvoice(env, request, siteOrigin(env, url), await readJson(request, 4096)));
    if (p === "/api/pay/reject") return post() || json(200, await rejectInvoice(env, request, siteOrigin(env, url), await readJson(request, 8192)));
    if (p === "/api/pay/checkout") return post() || json(200, await checkout(env, request, url, await readJson(request, 4096)));
    // the former N-Genius return: the payer lands on the invoice page (nothing is queried); the webhook is refused
    if (p === "/api/pay/return/ngenius") {
      const t = /^[A-Za-z0-9_-]{32}$/.exec(String(url.searchParams.get("t") || "").split("?")[0]);
      return new Response(null, { status: 303, headers: { Location: "/pay.html" + (t ? "#inv=" + t[0] : ""), "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });
    }
    if (p === "/api/pay/webhook/ngenius") return json(410, BANK_ONLY_OLD);
    return json(404, { error: "not found", code: "not_found" });
  } catch (e) { return errOut(e, "pay"); }
}
