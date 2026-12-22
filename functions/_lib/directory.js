/* «دليل الجهات»: the members' part of an organisation's page (directory.part.py; khaled 2026-12-22). The pages show a visitor how many open
   opportunities an organisation has and which contact details are held; the details themselves are in functions/_gen/dir.js, written by the
   build (deploy/build.sh) and never served as a file.
   GET /api/dir?id=<id>   (Authorization: Bearer <member session token>)
     200 {ok, id, p, e, s, t, a, j}   phone, e-mail, website; its open tenders, awards and projects
     400 bad_id · 401 members only · 404 not_found · 405 method · 429 rate_limited · 503 dir_off
   The plan rule is the opportunities' one (oppsMember: a session whose plan in force is Basic or above). A source is never in the answer. */
import { oppsMember, NEED, REGISTER } from "./opps.js";
import { err } from "./auth.js";
import { rateOk, ipHash, keyHash } from "./db.js";

let DATA, LOADED = false;
export function setDirData(d) { DATA = d || null; LOADED = true; }
async function dirData() {
  if (!LOADED) { LOADED = true; try { DATA = (await import("../_gen/dir.js")).default || null; } catch (e) { DATA = null; } }
  return DATA;
}
export async function handleDir(request, env) {
  env = env || {};
  if (request.method !== "GET") return err(405, "method", "GET فقط / GET only");
  const id = new URL(request.url).searchParams.get("id") || "";
  if (!/^[a-z0-9][a-z0-9-]{1,120}$/.test(id)) return err(400, "bad_id", "عنوان غير صحيح / bad id");
  const who = await oppsMember(request, env);
  if (!who) return err(401, "unauthorized", "التفاصيل للأعضاء — سجّل الدخول / Details are for members — sign in", { register: REGISTER, need: NEED });
  try {
    if (!(await rateOk(env, "dir|m|" + (await keyHash(env, who.m.id)), 120, 3600)) || !(await rateOk(env, "dir|ip|" + (await ipHash(request, env)), 300, 3600)))
      return err(429, "rate_limited", "طلبات كثيرة، حاول بعد قليل / too many requests, try again later");
  } catch (e) { /* the limiter needs the schema */ }
  const D = await dirData();
  if (!D) return err(503, "dir_off", "التفاصيل غير متاحة مؤقتاً / details temporarily unavailable");
  const o = Object.prototype.hasOwnProperty.call(D, id) ? D[id] : null;
  if (!o) return err(404, "not_found", "الجهة غير موجودة / not found");
  return new Response(JSON.stringify({ ok: true, id, ...o }), { status: 200, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "private, max-age=900", Vary: "Authorization", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "X-Robots-Tag": "noindex, nofollow" } });
}
