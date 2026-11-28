// The /api/jassim/* router (functions/api/jassim/[[path]].js) — Jassim, the business-development advisor of the partner / strategic members (functions/_lib/jassim*.js).
// More specific than functions/api/[[path]].js, so Pages routes these paths here first.
//   GET  /api/jassim/health                      → {ok, db, anam, mail}   (booleans only)
//   POST /api/jassim/session  {lang}             → {sessionToken, persona, ctx, max_session_sec}   (jassim.js)
//   GET  /api/jassim/profile · POST /api/jassim/profile {…}                                        (jassim-profile.js)
//   POST /api/jassim/mail/draft · /mail/approve · /mail/send                                       (jassim-mail.js)
//   POST /api/jassim/lookup {section, query, …}  → the platform's data with the full records (jassim-lookup.js: tool secret or member)
//   POST /api/jassim/daily-run (public, idempotent) · GET /api/jassim/daily-stop?m&k              (jassim-daily.js)
// All but health need a signed-in partner / strategic member (Bearer); POSTs must come from this site (Origin) when a browser sends them.
import { json, errOut, readJson, sameOrigin, ApiError, rateOk, keyHash } from "./db.js";
import { jassimSession, jassimMember } from "./jassim.js";
import { saveProfile, readProfileRow, profileOut, StoreOff } from "./jassim-profile.js";
import { mailDraft, mailApprove, mailSend, noTable } from "./jassim-mail.js";
import { mailOn } from "./mail.js";
import { dailyRun, dailyStop } from "./jassim-daily.js";
import { jassimLookup } from "./jassim-lookup.js";

const PROFILE_OFF = { error: "حفظ ملف الشركة غير مفعّل بعد / saving the company profile is not switched on yet", code: "profile_store_off" };
const MAIL_OFF_DB = { error: "مسودات الإيميل غير مفعّلة بعد / e-mail drafts are not switched on yet", code: "mail_store_off" };

export async function handleJassim(request, env) {
  env = env || {};
  const url = new URL(request.url), p = url.pathname.replace(/\/+$/, ""), M = request.method;
  try {
    if (p === "/api/jassim/health") return json(200, { ok: true, db: !!env.DB, anam: !!String(env.ANAM_API_KEY || "").trim(), mail: mailOn(env) });
    /* the morning report (jassim-daily.js): the run is public and idempotent; the stop link carries the member's own signature */
    if (p === "/api/jassim/daily-run") { if (M !== "POST") return json(405, { error: "POST only", code: "method" }, { Allow: "POST" }); const r = await dailyRun(env, url.origin); return json(r.status, r.body); }
    if (p === "/api/jassim/daily-stop") { if (M !== "GET" && M !== "POST") return json(405, { error: "GET / POST only", code: "method" }, { Allow: "GET, POST" }); return await dailyStop(env, url); } // POST = a mail app's one-click stop (RFC 8058)
    /* Jassim's search with the full records: his Anam tool (its own secret) or a member with the plan (jassim-lookup.js) */
    if (p === "/api/jassim/lookup") return await jassimLookup(request, env);
    const known = ["/api/jassim/session", "/api/jassim/profile", "/api/jassim/mail/draft", "/api/jassim/mail/approve", "/api/jassim/mail/send"];
    if (!known.includes(p)) return json(404, { error: "غير موجود / not found", code: "not_found" });
    if (M !== "POST" && !(M === "GET" && p === "/api/jassim/profile")) return json(405, { error: "POST only", code: "method" }, { Allow: p === "/api/jassim/profile" ? "GET, POST" : "POST" });
    if (M === "POST") sameOrigin(request, url);
    if (p === "/api/jassim/session") { const r = await jassimSession(env, request); return json(r.status, r.json); }
    const g = await jassimMember(request, env);
    if (!g.member) return json(g.status, g.json);
    const member = g.member;
    if (p === "/api/jassim/profile") {
      try {
        if (M === "GET") return json(200, profileOut(await readProfileRow(env, member.id)));
        const b = await readJson(request, 16384);
        await readProfileRow(env, member.id); // the table exists before the counter moves
        if (!(await rateOk(env, "jassim|prof|" + (await keyHash(env, member.id)), 30, 600))) return json(429, { error: "تغييرات كثيرة ورا بعض، حاول بعد دقائق / too many changes — try again in a few minutes", code: "rate_limited", retry_after: 600 });
        const r = await saveProfile(env, member.id, b);
        return json(r.status, r.body);
      } catch (e) { if (e instanceof StoreOff) return json(503, PROFILE_OFF); throw e; }
    }
    const b = await readJson(request, 32768);
    try {
      const r = p === "/api/jassim/mail/draft" ? await mailDraft(env, member, b) : p === "/api/jassim/mail/approve" ? await mailApprove(env, request, member, b) : await mailSend(env, member, b);
      return json(r.status, r.body);
    } catch (e) { if (!(e instanceof ApiError) && noTable(e)) return json(503, MAIL_OFF_DB); throw e; }
  } catch (e) { return errOut(e, "jassim"); }
}
