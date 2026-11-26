// /api/pay — invoice payment through N-Genius (logic: functions/_lib/pay.js, adapter: functions/_lib/pay-ngenius.js).
//   GET invoice?t= · POST checkout {t, lang} · GET|POST return/ngenius · POST webhook/ngenius · GET health
import { json, errOut, readJson, sameOrigin } from "../../_lib/db.js";
import { invoiceView, checkout, providerReturn, webhook, payHealth } from "../../_lib/pay.js";

export async function onRequest(context) {
  const { request, env } = context, url = new URL(request.url), p = url.pathname.replace(/\/+$/, ""), m = request.method;
  try {
    if (p === "/api/pay/health") return json(200, payHealth(env));
    if (p === "/api/pay/return/ngenius" && (m === "GET" || m === "POST")) return await providerReturn(env, request, url);
    if (p === "/api/pay/invoice") { if (m !== "GET") return json(405, { error: "GET only", code: "method" }); return json(200, await invoiceView(env, request, url)); }
    if (p === "/api/pay/checkout") {
      if (m !== "POST") return json(405, { error: "POST only", code: "method" });
      sameOrigin(request, url);
      return json(200, await checkout(env, request, url, await readJson(request, 4096)));
    }
    if (p === "/api/pay/webhook/ngenius") {
      if (m !== "POST") return json(405, { error: "POST only", code: "method" });
      return json(200, await webhook(env, request, await readJson(request, 65536)));
    }
    return json(404, { error: "not found", code: "not_found" });
  } catch (e) { return errOut(e, "pay"); }
}
