// The /api/mubarak/* router (functions/api/mubarak/[[path]].js) — Mubarak, the business-development advisor of the partner / strategic members (functions/_lib/mubarak*.js).
// More specific than functions/api/[[path]].js, so Pages routes these paths here first.
//   GET  /api/mubarak/health                      → {ok, db, anam, mail}   (booleans only)
//   POST /api/mubarak/session  {lang}             → {sessionToken, persona, ctx, max_session_sec}   (mubarak.js)
//   GET  /api/mubarak/profile · POST /api/mubarak/profile {…}                                        (mubarak-profile.js)
//   POST /api/mubarak/mail/draft · /mail/approve · /mail/send                                       (mubarak-mail.js)
//   POST /api/mubarak/lookup {section, query, …}  → the platform's data with the full records (mubarak-lookup.js: tool secret or member)
//   POST /api/mubarak/daily-run (public, idempotent) · GET /api/mubarak/daily-stop?m&k              (mubarak-daily.js)
// All but health need a signed-in partner / strategic member (Bearer); POSTs must come from this site (Origin) when a browser sends them.
import { json, errOut, readJson, sameOrigin, ApiError, rateOk, keyHash } from "./db.js";
import { mubarakSession, mubarakMember } from "./mubarak.js";
import { saveProfile, readProfileRow, profileOut, StoreOff } from "./mubarak-profile.js";
import { mailDraft, mailApprove, mailSend, noTable } from "./mubarak-mail.js";
import { mailOn } from "./mail.js";
import { dailyRun, dailyStop } from "./mubarak-daily.js";
import { mubarakLookup } from "./mubarak-lookup.js";

const PROFILE_OFF = { error: "حفظ ملف الشركة غير مفعّل بعد / saving the company profile is not switched on yet", code: "profile_store_off" };
const MAIL_OFF_DB = { error: "مسودات الإيميل غير مفعّلة بعد / e-mail drafts are not switched on yet", code: "mail_store_off" };

export async function handleMubarak(request, env) {
  env = env || {};
  const url = new URL(request.url), p = url.pathname.replace(/\/+$/, ""), M = request.method;
  try {
    if (p === "/api/mubarak/health") return json(200, { ok: true, db: !!env.DB, anam: !!String(env.ANAM_API_KEY || "").trim(), mail: mailOn(env) });
    /* the morning report (mubarak-daily.js): the run is public and idempotent; the stop link carries the member's own signature */
    if (p === "/api/mubarak/daily-run") { if (M !== "POST") return json(405, { error: "POST only", code: "method" }, { Allow: "POST" }); const r = await dailyRun(env, url.origin); return json(r.status, r.body); }
    if (p === "/api/mubarak/daily-stop") { if (M !== "GET" && M !== "POST") return json(405, { error: "GET / POST only", code: "method" }, { Allow: "GET, POST" }); return await dailyStop(env, url); } // POST = a mail app's one-click stop (RFC 8058)
    /* Mubarak's search with the full records: his Anam tool (its own secret) or a member with the plan (mubarak-lookup.js) */
    if (p === "/api/mubarak/lookup") return await mubarakLookup(request, env);
    const known = ["/api/mubarak/session", "/api/mubarak/profile", "/api/mubarak/mail/draft", "/api/mubarak/mail/approve", "/api/mubarak/mail/send"];
    if (!known.includes(p)) return json(404, { error: "غير موجود / not found", code: "not_found" });
    if (M !== "POST" && !(M === "GET" && p === "/api/mubarak/profile")) return json(405, { error: "POST only", code: "method" }, { Allow: p === "/api/mubarak/profile" ? "GET, POST" : "POST" });
    if (M === "POST") sameOrigin(request, url);
    if (p === "/api/mubarak/session") { const r = await mubarakSession(env, request); return json(r.status, r.json); }
    const g = await mubarakMember(request, env);
    if (!g.member) return json(g.status, g.json);
    const member = g.member;
    if (p === "/api/mubarak/profile") {
      try {
        if (M === "GET") return json(200, profileOut(await readProfileRow(env, member.id)));
        const b = await readJson(request, 16384);
        await readProfileRow(env, member.id); // the table exists before the counter moves
        if (!(await rateOk(env, "mubarak|prof|" + (await keyHash(env, member.id)), 30, 600))) return json(429, { error: "تغييرات كثيرة ورا بعض، حاول بعد دقائق / too many changes — try again in a few minutes", code: "rate_limited", retry_after: 600 });
        const r = await saveProfile(env, member.id, b);
        return json(r.status, r.body);
      } catch (e) { if (e instanceof StoreOff) return json(503, PROFILE_OFF); throw e; }
    }
    const b = await readJson(request, 32768);
    try {
      const r = p === "/api/mubarak/mail/draft" ? await mailDraft(env, member, b) : p === "/api/mubarak/mail/approve" ? await mailApprove(env, request, member, b) : await mailSend(env, member, b);
      return json(r.status, r.body);
    } catch (e) { if (!(e instanceof ApiError) && noTable(e)) return json(503, MAIL_OFF_DB); throw e; }
  } catch (e) { return errOut(e, "mubarak"); }
}
