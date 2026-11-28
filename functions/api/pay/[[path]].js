// /api/pay — invoice payment ONLINE through N-Genius (owner 2026-11-28: «Genius»; functions/_lib/pay.js, pay-ngenius.js) or by BANK
// TRANSFER (functions/_lib/pay-bank.js). Both end with the plan activated and the «تم تفعيل حسابك» e-mail with the invoice attached.
//   GET invoice?t= · POST checkout {t, lang} → {redirect_url} | 410 bank_transfer_only (no gateway keys) · GET|POST return/ngenius
//   POST webhook/ngenius · POST proof {t, file, type, name, note} · GET review?i=&k= · GET proof-file?i=&k=&n= · POST activate {i, k}
//   POST reject {i, k, reason} · GET invoice-pdf?t= | ?i=&k= (the paid INVOICE as a PDF) · GET health
import { json, errOut, readJson, sameOrigin } from "../../_lib/db.js";
import { invoiceView, checkout, payHealth, siteOrigin, providerReturn, webhook } from "../../_lib/pay.js";
import { submitProof, review, proofFile, activateInvoice, rejectInvoice, checkKey, PROOF_BODY_MAX } from "../../_lib/pay-bank.js";
import { invoicePdfResponse } from "../../_lib/invoice-doc.js";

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
    // N-Genius sends the payer back here (GET, or POST from some card flows); the order is re-queried server-side, then the invoice page
    if (p === "/api/pay/return/ngenius") return m === "GET" || m === "POST" ? await providerReturn(env, request, url) : json(405, { error: "GET only", code: "method" }, { Allow: "GET, POST" });
    // the webhook is never same-origin: it carries no authority of its own (NGENIUS_WEBHOOK_SECRET when set), the order is re-queried
    if (p === "/api/pay/webhook/ngenius") { if (m !== "POST") return json(405, { error: "POST only", code: "method" }, { Allow: "POST" }); return json(200, await webhook(env, request, await readJson(request, 65536), siteOrigin(env, url))); }
    return json(404, { error: "not found", code: "not_found" });
  } catch (e) { return errOut(e, "pay"); }
}
