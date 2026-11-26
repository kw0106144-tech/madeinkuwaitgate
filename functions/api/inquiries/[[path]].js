// /api/inquiries — requests sent to the platform (signup registration with its invoice, rfq, contact). Logic: functions/_lib/inquiries.js.
//   POST /api/inquiries {kind, fields, plan?, lang, idem} → 201 {ref, invoice?} · GET /api/inquiries/health
// Pages sends /api/inquiries* here before the catch-all functions/api/[[path]].js.
import { json, errOut, readJson, sameOrigin, needDb } from "../../_lib/db.js";
import { createInquiry } from "../../_lib/inquiries.js";
import { mailInquiry } from "../../_lib/inquiry-mail.js";

export async function onRequest(context) {
  const { request, env } = context, url = new URL(request.url), p = url.pathname.replace(/\/+$/, "");
  try {
    if (p === "/api/inquiries/health") return json(200, { ok: true, db: !!(env && env.DB) });
    if (p !== "/api/inquiries") return json(404, { error: "not found", code: "not_found" });
    if (request.method !== "POST") return json(405, { error: "POST only", code: "method" }, { Allow: "POST" });
    sameOrigin(request, url);
    needDb(env);
    const body = await readJson(request, 32768);
    const r = await createInquiry(env, request, body);
    /* the sender's e-mail (signup: the invoice and its payment link) and the team's copy, after the answer */
    if (r.status === 201 && context.waitUntil) context.waitUntil(mailInquiry(env, url.origin, body, r.body).catch(() => {}));
    return json(r.status, r.body);
  } catch (e) { return errOut(e, "inquiries"); }
}
