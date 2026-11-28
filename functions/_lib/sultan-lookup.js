/* POST /api/sultan/lookup — Sultan's search over the platform's data with the FULL records (buyer, official link, RFQ details,
   project owner and materials), the same search and answer as Sheikha's /api/sheikha/lookup (functions/_lib/lookup.js), which gives a
   visitor the teaser only (owner decision 2026-11-28). Sultan talks only to signed-in partner / strategic members (functions/_lib/sultan.js
   mints his calls), so his Anam tool «sultan_lookup» carries its own secret:
     header X-Sultan-Tool = HMAC-SHA256(ANAM_API_KEY, "sultan-lookup-v1") — set in the tool by /api/sheikha/web/connect, server to Anam;
     different from Sheikha's tool secret, so her tools never open the details.
   A member's own Bearer whose plan includes the opportunities is accepted too (the browser). Anything else: 401 unauthorized (a JSON a
   tool can say: «التفاصيل للأعضاء»). Rate limit: 600 calls an hour in all (the tool) / the member's share of /api/opps. */
import { hmacHex, safeEq } from "./websearch.js";
import { lookup } from "./lookup.js";
import { oppsMember } from "./opps.js";

export const SULTAN_HEADER = "X-Sultan-Tool", SULTAN_LABEL = "sultan-lookup-v1";
let MEMO = { k: "", v: "" };
export async function sultanToolSecret(env) {
  const k = String((env && env.ANAM_API_KEY) || "").trim();
  if (!k) return "";
  if (MEMO.k !== k) MEMO = { k, v: await hmacHex(k, SULTAN_LABEL) };
  return MEMO.v;
}
export async function sultanToolOk(request, env) {
  const s = await sultanToolSecret(env), got = request.headers.get(SULTAN_HEADER) || "";
  return !!(s && got && safeEq(got, s));
}
let win = 0, n = 0;
const H = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" };
const out = (status, body) => new Response(JSON.stringify(body), { status, headers: H });
async function readBody(request) {
  const raw = await request.text();
  if (raw.length > 20000) return null;
  if (!raw) return {};
  try { let v = JSON.parse(raw); if (typeof v === "string") v = JSON.parse(v); if (v && typeof v === "object") return v.arguments && typeof v.arguments === "object" ? v.arguments : v; } catch (e) { /* not JSON */ }
  try { return Object.fromEntries(new URLSearchParams(raw)); } catch (e) { return {}; }
}
export async function sultanLookup(request, env) {
  if (request.method !== "POST") return out(405, { error: "POST only", code: "method" });
  const tool = await sultanToolOk(request, env);
  if (!tool && !(await oppsMember(request, env))) return out(401, { ok: false, code: "unauthorized", error: "التفاصيل للأعضاء / members only", text: "هذي الأداة لأعضاء المنصة فقط.", results: [] });
  const h = Math.floor(Date.now() / 3600e3); if (h !== win) { win = h; n = 0; }
  if (++n > 600) return out(429, { ok: false, code: "rate_limited", text: "طلبات كثيرة، خلني أجرّب بعد شوي.", results: [] });
  const body = await readBody(request);
  if (!body) return out(413, { ok: false, code: "too_large", results: [] });
  try { return out(200, await lookup(env, new URL(request.url).origin, body, { full: true })); }
  catch (e) { console.error("sultan lookup", e && e.message); return out(200, { ok: false, text: "صار خلل بسيط، خلني أجرّب مرة ثانية بعد شوي.", results: [] }); }
}
