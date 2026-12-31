/* «شراكات صناعية» — the members' industrial partnership board (owner 2026-12-31: the board of Made in Egypt Gate, PR 106, on every «Made in»
   platform). A member posts that he looks for a partner — KINDS: an alliance to bid for a tender (tender_alliance: the items one factory
   cannot cover), idle production capacity offered (capacity_offer), capacity needed (capacity_need), an export agent / distributor
   (export_agent), an expansion partner (expansion). The TEAM reviews every post in /admin «شراكات صناعية» before it goes live; other members
   ask to join with a short message; the poster accepts or declines; once he accepts, the team gets an e-mail with both companies and
   introduces the two sides.
   Rules: no phone, e-mail, link or social handle in any text (contacts.js contactIn → 400 contact_in_text); no promise of returns or profit
   percentages (RETURNS_RX → 400 no_returns: the platform never carries investment offers); the board shows the kind, sector and governorate,
   NEVER the company's name, the member id or a contact — the names reach the two sides only after an accepted request, through the team.
   Plans (config/plans.json «partners», the posts a month; POSTS_A_MONTH below holds the same numbers and functions/_tests/partners.test.mjs
   compares them): profile 0, basic 2, premium 5, partner 15, strategic 50. Browsing and asking to join need a paid plan (Basic and up).
   Sign-in: the e-mail code sign-in (auth.js authMember; this platform has no weaker «link» session).
   The owner's switch (partner_settings k = 'on', v = '1'; a missing row = OFF): while OFF every member endpoint answers 503 feature_off;
   without the tables (schema/partners.sql, applied on deploy) 503 partners_off.
   Member routes (functions/api/me/partners/[[path]].js):
     GET    /api/me/partners/state                         → {on} (public, Cache-Control: public, max-age=300: the pages show the UI only when on)
     GET    /api/me/partners/board?kind=&sector=&region=&q= → live posts (anonymous), newest first, 100 max, with own / asked flags
     GET    /api/me/partners                               → {state, posts (mine, each with the requests it received), sent (my requests)}
     POST   /api/me/partners                               {kind, title, body, needs?, offers?, sector?, region?, tender_ref?, closing?} → 201 pending
     POST   /api/me/partners/<id>                          {action: "close"} · DELETE /api/me/partners/<id> (mine only)
     POST   /api/me/partners/<id>/request                  {message} → 201 (one per post per member, 10 a day)
     POST   /api/me/partners/requests/<rid>                {action: "accept" | "decline"} (the poster) · {action: "withdraw"} (the sender)
   Admin routes (functions/_lib/admin.js, the owner's /admin, every write in admin_audit):
     GET  /api/me/admin/partners?status=   · POST /api/me/admin/partners/<id> {status: live | rejected | closed, note}
     POST /api/me/admin/partners/switch {on: true | false}
   Never logs an address or a text. */
import { ApiError, json, errOut, needDb, readJson, sameOrigin, line, lines, now, iso, rateOk } from "./db.js";
import { authMember, bearer, secretOf, effPlan, adminEmails } from "./auth.js";
import { sendMail, bilingual, mailOn } from "./mail.js";
import { contactIn, CONTACT_MSG_TEXT } from "./contacts.js";

/* ---------- the lines of THIS platform (the only block to change when the module is copied to another Gulf platform) ---------- */
export const COUNTRY = Object.freeze({
  brand: { ar: "منصة صنع في الكويت", en: "Made in Kuwait Gate" },
  site: "https://www.madeinkuwaitgate.com/",
  hosts: ["www.madeinkuwaitgate.com", "madeinkuwaitgate.com", "madeinkuwaitgate.pages.dev"],
  currency: "KWD",
  tzHours: 3,                                                     // Asia/Kuwait, UTC+3 all year
  /* the six governorates (functions/_lib/inquiries.js EMIRATES, rfq-route.js EM, data/regions.js) */
  regions: { CAP: ["العاصمة", "Capital"], HAW: ["حولي", "Hawalli"], FAR: ["الفروانية", "Farwaniya"], AHM: ["الأحمدي", "Ahmadi"], JAH: ["الجهراء", "Jahra"], MUB: ["مبارك الكبير", "Mubarak Al-Kabeer"] },
  /* the registration form's sectors (functions/_lib/inquiries.js CATEGORIES, register.part.py) */
  sectors: { steel: ["حديد", "Steel"], wood: ["أخشاب", "Wood"], plastic: ["بلاستيك", "Plastic"], food: ["أغذية", "Food"], paper: ["ورق", "Paper"], chem: ["كيماويات", "Chemicals"], oil: ["نفط وغاز", "Oil & Gas"], other: ["أخرى", "Others"] },
  /* this site's tender / RFQ / project pages a post may name (the record is the #fragment) */
  refPages: ["opportunity", "project"],
});

export const KINDS = ["tender_alliance", "capacity_offer", "capacity_need", "export_agent", "expansion"];
export const KIND_NAME = { tender_alliance: ["تحالف لدخول مناقصة", "Tender alliance"], capacity_offer: ["طاقة إنتاجية متاحة", "Capacity available"],
  capacity_need: ["مطلوب طاقة إنتاجية", "Capacity needed"], export_agent: ["وكيل أو موزّع للتصدير", "Export agent / distributor"], expansion: ["شريك توسعة", "Expansion partner"] };
/* posts a month by plan: the same numbers as config/plans.json «partners» (a test compares them); 0 = not in the plan */
export const POSTS_A_MONTH = Object.freeze({ visitor: 0, profile: 0, basic: 2, premium: 5, partner: 15, strategic: 50 });
const PAID = ["basic", "premium", "partner", "strategic"];       // browsing and join requests: a paid plan (lv ≥ 2)
export const POST_DAYS = 60;                                      // a post without a closing day stays up 60 days
export const REQ_PER_DAY = 10, POSTS_PER_HOUR = 4;
const LIM = { title: [8, 120], body: [30, 2000], needs: 600, offers: 600, message: [10, 800] };
const ID_RX = /^pp-[0-9a-f]{10}$/, DAY_RX = /^\d{4}-\d{2}-\d{2}$/;
const TABLES = ["partner_settings", "partner_posts", "partner_requests"];

/* a public promise of returns («عائد 30%», «أرباح مضمونة», "ROI 40%") is an investment offer: never on this board (Made in Egypt Gate's rule, as is) */
export const RETURNS_RX = /(عائد|أرباح|ارباح|ربح|ربحية|عوائد|فايدة|فائدة|return|roi|profit|yield)[^.\n]{0,40}?(\d+\s*(%|٪|في\s*المية|بالمائة|percent))|(\d+\s*(%|٪)\s*[^.\n]{0,20}?(عائد|أرباح|ارباح|ربح|سنوي|شهري|return|roi|profit))|(أرباح|عائد|ربح)\s*(مضمون|مضمونة|ثابت|ثابتة)|guaranteed\s+(return|profit)/i;
export const RETURNS_ERR = "ماتكتبش نسب أرباح أو عائد مضمون: المنصة مابتعرضش عروض استثمار. اكتب إنت محتاج إيه وبتقدّم إيه / no profit percentages or guaranteed returns: the platform does not carry investment offers — write what you need and what you bring";
export const toAscii = s => String(s || "").replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(/[۰-۹]/g, d => "۰۱۲۳۴۵۶۷۸۹".indexOf(d));
const CONTACT_ERR = `${CONTACT_MSG_TEXT.ar} / ${CONTACT_MSG_TEXT.en}`;

const err = (s, c, m, x) => new ApiError(s, c, m, x);
const hex = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, "0")).join("");
export const localDay = (ms = Date.now()) => new Date(ms + COUNTRY.tzHours * 3600e3).toISOString().slice(0, 10);
/* the end of a closing day, local time (23:59:59.999 in Kuwait) */
const dayEnd = d => iso(Date.parse(d + "T23:59:59.999Z") - COUNTRY.tzHours * 3600e3);
const monthStart = (ms = Date.now()) => iso(Date.parse(localDay(ms).slice(0, 8) + "01T00:00:00Z") - COUNTRY.tzHours * 3600e3);
const bg = (ctx, p) => (ctx && typeof ctx.waitUntil === "function" ? (ctx.waitUntil(p.catch(() => null)), null) : p.catch(() => null));

async function hasTables(env) {
  try { const r = (await env.DB.prepare(`SELECT name FROM sqlite_master WHERE type = 'table' AND name IN (${TABLES.map(() => "?").join(",")})`).bind(...TABLES).all()).results || []; return r.length === TABLES.length; }
  catch (e) { return false; }
}
/* the owner's switch: OFF unless partner_settings says '1' */
export async function switchOn(env) {
  try { return (await env.DB.prepare("SELECT v FROM partner_settings WHERE k = 'on'").first("v")) === "1"; } catch (e) { return false; }
}

/* a tender / RFQ / project page of THIS site only (never another site's link: that is a contact route) → "/opportunity#<id>" | "" | null */
export function tenderRef(v) {
  let s = line(v, 300);
  if (!s) return "";
  const m = /^https?:\/\/([^/?#]+)(.*)$/i.exec(s);
  if (m) { if (!COUNTRY.hosts.includes(m[1].toLowerCase())) return null; s = m[2] || "/"; }
  const r = new RegExp(`^/(${COUNTRY.refPages.join("|")})(?:\\.html)?/?(?:\\?[^#]*)?#([A-Za-z0-9_-]{1,80})$`).exec(s);
  return r ? `/${r[1]}#${r[2].toLowerCase()}` : null;
}
/* the post's checks: lengths, the lists, no contacts, no promised returns */
export function checkPost(b) {
  const kind = line(b.kind, 30), title = line(b.title, LIM.title[1]), text = lines(b.body, LIM.body[1]), needs = lines(b.needs, LIM.needs), offers = lines(b.offers, LIM.offers);
  const sector = line(b.sector, 20).toLowerCase(), region = line(b.region, 5).toUpperCase(), closing = line(toAscii(b.closing), 10);
  const errors = [];
  if (!KINDS.includes(kind)) errors.push({ field: "kind", code: "invalid" });
  if (title.length < LIM.title[0]) errors.push({ field: "title", code: "short", min: LIM.title[0] });
  if (text.length < LIM.body[0]) errors.push({ field: "body", code: "short", min: LIM.body[0] });
  if (sector && !Object.prototype.hasOwnProperty.call(COUNTRY.sectors, sector)) errors.push({ field: "sector", code: "invalid" });
  if (region && !Object.prototype.hasOwnProperty.call(COUNTRY.regions, region)) errors.push({ field: "region", code: "invalid" });
  if (closing && (!DAY_RX.test(closing) || isNaN(Date.parse(closing + "T00:00:00Z")))) errors.push({ field: "closing", code: "invalid" });
  else if (closing && closing < localDay()) errors.push({ field: "closing", code: "past" });
  const ref = tenderRef(b.tender_ref);
  if (ref === null) errors.push({ field: "tender_ref", code: "invalid" });
  if (errors.length) throw err(400, "validation", "راجع البيانات المطلوبة / check the fields", { field: errors[0].field, errors });
  for (const [f, v] of [["title", title], ["body", text], ["needs", needs], ["offers", offers]]) {
    if (contactIn(v)) throw err(400, "contact_in_text", CONTACT_ERR, { field: f, errors: [{ field: f, code: "contact_in_text" }] });
    if (RETURNS_RX.test(toAscii(v))) throw err(400, "no_returns", RETURNS_ERR, { field: f, errors: [{ field: f, code: "no_returns" }] });
  }
  return { kind, title, body: text, needs, offers, sector, region, tender_ref: ref || "", closing };
}
const liveNow = (r, t = now()) => r.status === "live" && String(r.expires_at) > t;
/* the board's view: never the company, never the member id */
const boardOut = r => ({ id: r.id, kind: r.kind, title: r.title, body: r.body, needs: r.needs, offers: r.offers, sector: r.sector, region: r.region, tender_ref: r.tender_ref, closing: r.closing, created_at: r.created_at, expires_at: r.expires_at });
const mineOut = r => ({ ...boardOut(r), status: liveNow(r) ? "live" : (r.status === "live" ? "expired" : r.status), review_note: r.status === "rejected" ? r.review_note : "" });
async function usedThisMonth(env, mid) { return Number(await env.DB.prepare("SELECT COUNT(*) AS n FROM partner_posts WHERE member_id = ? AND created_at >= ?").bind(mid, monthStart()).first("n")) || 0; }

/* ---------- e-mail (functions/_lib/mail.js: Resend; nothing is sent without RESEND_API_KEY) ---------- */
const FOOT = { ar: COUNTRY.brand.ar + " · «شراكات صناعية»", en: COUNTRY.brand.en + " · «Industrial partnerships»" };
async function mailTo(env, to, id, subject, ar, en, button, what) {
  if (!mailOn(env) || !to) return false;
  const m = bilingual({ lang: "ar", ar, en, footAr: FOOT.ar, footEn: FOOT.en, button });
  const r = await sendMail(env, { to, id, subject, text: m.text, html: m.html, log: { kind: "partners", what: line(what || subject, 200) } });
  return !!r.sent;
}
/* a member is told (his own mailbox), with the link to his posts */
async function tell(env, mid, id, subject, ar, en) {
  const m = await env.DB.prepare("SELECT email FROM members WHERE id = ?").bind(mid).first();
  return mailTo(env, m && m.email, id, subject, ar, en, { url: COUNTRY.site + "partners#mine", ar: "شراكات صناعية", en: "Industrial partnerships" });
}
/* the team (the admin mailboxes: ADMIN_EMAILS, else TEAM_EMAIL) */
async function alertTeam(env, id, subject, ar, en) {
  let n = 0;
  for (const to of adminEmails(env)) if (await mailTo(env, to, `${id}-${n}`, subject, ar, en, { url: COUNTRY.site + "admin#partners", ar: "لوحة الإدارة", en: "Admin panel" })) n++;
  return n;
}

/* ---------- the member: /api/me/partners* ---------- */
export async function handlePartners(request, env, ctx) {
  env = env || {};
  const url = new URL(request.url), path = url.pathname.replace(/^\/api\/me\/partners/, "").replace(/\/+$/, "") || "/", M = request.method;
  try {
    if (path === "/state" && (M === "GET" || M === "HEAD")) {
      const on = !!(env.DB && typeof env.DB.prepare === "function" && (await hasTables(env)) && (await switchOn(env)));
      return json(200, { on }, { "Cache-Control": "public, max-age=300" });
    }
    if (M !== "GET" && M !== "POST" && M !== "DELETE") return json(405, { error: "GET / POST / DELETE only", code: "method" });
    if (M !== "GET") sameOrigin(request, url);
    needDb(env);
    if (!secretOf(env)) throw err(503, "auth_off", "الحسابات غير متاحة بعد / accounts are not available yet");
    if (!(await hasTables(env))) throw err(503, "partners_off", "الشراكات الصناعية غير متاحة بعد / industrial partnerships are not available yet");
    if (!(await switchOn(env))) throw err(503, "feature_off", "الشراكات الصناعية غير متاحة الآن / industrial partnerships are not available right now");
    const m = bearer(request) ? await authMember(request, env) : null;
    if (!m) throw err(401, "unauthorized", "سجّل الدخول أولاً / sign in first");
    const plan = effPlan(m), allow = POSTS_A_MONTH[plan] || 0, paid = PAID.includes(plan);
    const state = async () => { const used = await usedThisMonth(env, m.id); return { plan, paid, allowance: allow, used, left: Math.max(0, allow - used), post_days: POST_DAYS }; };

    if (path === "/board" && M === "GET") {
      if (!paid) return json(200, { locked: true, count: Number(await env.DB.prepare("SELECT COUNT(*) AS n FROM partner_posts WHERE status = 'live' AND expires_at > ?").bind(now()).first("n")) || 0, state: await state() });
      const w = ["status = 'live'", "expires_at > ?"], a = [now()];
      const kind = line(url.searchParams.get("kind"), 30), sector = line(url.searchParams.get("sector"), 20).toLowerCase(), region = line(url.searchParams.get("region"), 5).toUpperCase(), q = line(url.searchParams.get("q"), 80);
      if (KINDS.includes(kind)) { w.push("kind = ?"); a.push(kind); }
      if (Object.prototype.hasOwnProperty.call(COUNTRY.sectors, sector)) { w.push("sector = ?"); a.push(sector); }
      if (Object.prototype.hasOwnProperty.call(COUNTRY.regions, region)) { w.push("region = ?"); a.push(region); }
      if (q.length >= 2) { const like = "%" + q.replace(/[%_\\]/g, "") + "%"; w.push("(title LIKE ? OR body LIKE ? OR needs LIKE ? OR offers LIKE ?)"); a.push(like, like, like, like); }
      const rows = (await env.DB.prepare(`SELECT * FROM partner_posts WHERE ${w.join(" AND ")} ORDER BY created_at DESC LIMIT 100`).bind(...a).all()).results || [];
      const asked = new Set(((await env.DB.prepare("SELECT post_id FROM partner_requests WHERE from_member = ?").bind(m.id).all()).results || []).map(r => r.post_id));
      return json(200, { items: rows.map(r => ({ ...boardOut(r), own: r.member_id === m.id, asked: asked.has(r.id) })), state: await state() });
    }
    if (path === "/" && M === "GET") {
      const posts = (await env.DB.prepare("SELECT * FROM partner_posts WHERE member_id = ? AND status != 'deleted' ORDER BY created_at DESC LIMIT 50").bind(m.id).all()).results || [];
      const ids = posts.map(p => p.id);
      const got = ids.length ? ((await env.DB.prepare(`SELECT r.*, x.company AS company FROM partner_requests r LEFT JOIN members x ON x.id = r.from_member WHERE r.post_id IN (${ids.map(() => "?").join(",")}) AND r.status != 'withdrawn' ORDER BY r.created_at DESC`).bind(...ids).all()).results || []) : [];
      const sent = (await env.DB.prepare("SELECT r.*, p.title AS p_title, p.kind AS p_kind, p.status AS p_status, p.expires_at AS p_exp FROM partner_requests r LEFT JOIN partner_posts p ON p.id = r.post_id WHERE r.from_member = ? ORDER BY r.created_at DESC LIMIT 50").bind(m.id).all()).results || [];
      return json(200, { state: await state(),
        posts: posts.map(p => ({ ...mineOut(p), requests: got.filter(r => r.post_id === p.id).map(r => ({ id: r.id, message: r.message, status: r.status, created_at: r.created_at, company: r.status === "accepted" ? (r.company || "") : "" })) })),
        sent: sent.map(r => ({ id: r.id, post_id: r.post_id, title: r.p_title || "", kind: r.p_kind || "", status: r.status, message: r.message, created_at: r.created_at, post_open: !!r.p_title && liveNow({ status: r.p_status, expires_at: r.p_exp }) })) });
    }
    if (path === "/" && M === "POST") {
      if (allow === 0) throw err(403, "plan", "الشراكات الصناعية متاحة في الباقات المدفوعة — اطّلع على الباقات / industrial partnerships come with the paid plans — see the plans", { plan });
      const used = await usedThisMonth(env, m.id);
      if (used >= allow) throw err(429, "partners_limit", `استخدمت إعلانات هذا الشهر (${allow}) — يتجدد الرصيد أول الشهر / you used this month's posts (${allow}) — they renew on the 1st`, { allowance: allow, used });
      const p = checkPost(await readJson(request, 16384));         // a refused text costs nothing: the hourly limit counts valid posts only
      if (!(await rateOk(env, "pt|post|" + m.id, POSTS_PER_HOUR, 3600))) throw err(429, "rate_limited", "طلبات كثيرة، حاول بعد قليل / too many requests, try again later");
      const id = "pp-" + hex(5), t = now(), exp = p.closing ? dayEnd(p.closing) : iso(Date.now() + POST_DAYS * 864e5);
      await env.DB.prepare("INSERT INTO partner_posts (id, member_id, kind, title, body, needs, offers, sector, region, tender_ref, closing, status, created_at, updated_at, expires_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?, ?)")
        .bind(id, m.id, p.kind, p.title, p.body, p.needs, p.offers, p.sector, p.region, p.tender_ref, p.closing, t, t, exp).run();
      await bg(ctx, alertTeam(env, "ptnew-" + id, `[مطلوب رد الإدارة] إعلان شراكة جديد للمراجعة ${id} / [Action needed] new partnership post to review ${id}`,
        `إعلان «${KIND_NAME[p.kind][0]}» جديد بانتظار المراجعة: «${p.title}».\nافتح «شراكات صناعية» في لوحة الإدارة وانشره أو ارفضه مع ذكر السبب.`,
        `A new «${KIND_NAME[p.kind][1]}» post is waiting for review: «${p.title}».\nOpen «Industrial partnerships» in the admin panel and publish it or reject it with a reason.`));
      return json(201, { ok: true, post: mineOut(await env.DB.prepare("SELECT * FROM partner_posts WHERE id = ?").bind(id).first()), state: await state() });
    }
    let mm = /^\/(pp-[0-9a-f]{10})$/.exec(path);
    if (mm && (M === "POST" || M === "DELETE")) {
      const p = await env.DB.prepare("SELECT * FROM partner_posts WHERE id = ? AND member_id = ?").bind(mm[1], m.id).first();
      if (!p || p.status === "deleted") throw err(404, "not_found", "الإعلان غير موجود / post not found");
      if (M === "POST" && (await readJson(request, 1024)).action !== "close") throw err(400, "validation", "action: close", { field: "action" });
      const to = M === "DELETE" ? "deleted" : "closed";
      await env.DB.prepare("UPDATE partner_posts SET status = ?, updated_at = ? WHERE id = ?").bind(to, now(), p.id).run();
      return json(200, { ok: true, id: p.id, status: to });
    }
    mm = /^\/(pp-[0-9a-f]{10})\/request$/.exec(path);
    if (mm && M === "POST") {
      if (!paid) throw err(403, "plan", "طلبات الانضمام متاحة في الباقات المدفوعة / join requests come with the paid plans", { plan });
      const p = await env.DB.prepare("SELECT * FROM partner_posts WHERE id = ?").bind(mm[1]).first();
      if (!p || !liveNow(p)) throw err(404, "not_found", "هذا الإعلان غير متاح / this post is not available");
      if (p.member_id === m.id) throw err(409, "own_post", "هذا إعلانك / this is your own post");
      const msg = lines((await readJson(request, 4096)).message, LIM.message[1]);
      if (msg.length < LIM.message[0]) throw err(400, "validation", "اكتب رسالة قصيرة: ماذا تقدّم شركتك لهذه الشراكة؟ / write a short message: what does your company bring to this partnership?", { field: "message", errors: [{ field: "message", code: "short", min: LIM.message[0] }] });
      if (contactIn(msg)) throw err(400, "contact_in_text", CONTACT_ERR, { field: "message", errors: [{ field: "message", code: "contact_in_text" }] });
      if (RETURNS_RX.test(toAscii(msg))) throw err(400, "no_returns", RETURNS_ERR, { field: "message", errors: [{ field: "message", code: "no_returns" }] });
      if (await env.DB.prepare("SELECT id FROM partner_requests WHERE post_id = ? AND from_member = ?").bind(p.id, m.id).first()) throw err(409, "already_asked", "أرسلت طلباً لهذا الإعلان من قبل / you already asked to join this post");
      if (!(await rateOk(env, "pt|req|" + m.id, REQ_PER_DAY, 86400))) throw err(429, "rate_limited", `الحد ${REQ_PER_DAY} طلبات في اليوم / ${REQ_PER_DAY} requests a day`);
      const id = "pr-" + hex(5), t = now();
      const ins = await env.DB.prepare("INSERT INTO partner_requests (id, post_id, from_member, message, status, created_at) VALUES (?, ?, ?, ?, 'sent', ?) ON CONFLICT DO NOTHING").bind(id, p.id, m.id, msg, t).run();
      if (!ins.meta || !ins.meta.changes) throw err(409, "already_asked", "أرسلت طلباً لهذا الإعلان من قبل / you already asked to join this post");
      await bg(ctx, tell(env, p.member_id, "ptreq-" + id, "طلب انضمام جديد لإعلان الشراكة / A new join request for your partnership post",
        `وصل طلب انضمام جديد لإعلانك «${p.title}».\nافتحه من «شراكات صناعية ← إعلاناتي وطلباتي» واقبله أو اعتذر عنه. اسم الشركة يظهر لك بعد القبول.`,
        `A new join request arrived for your post «${p.title}».\nOpen it in «Industrial partnerships → My posts & requests» and accept or decline it. The company's name is shown to you once you accept.`));
      return json(201, { ok: true, request: { id, post_id: p.id, status: "sent", created_at: t } });
    }
    mm = /^\/requests\/(pr-[0-9a-f]{10})$/.exec(path);
    if (mm && M === "POST") {
      const act = line((await readJson(request, 1024)).action, 20);
      const r = await env.DB.prepare("SELECT r.*, p.member_id AS owner, p.title AS p_title, p.id AS p_id FROM partner_requests r JOIN partner_posts p ON p.id = r.post_id WHERE r.id = ?").bind(mm[1]).first();
      if (!r) throw err(404, "not_found", "الطلب غير موجود / request not found");
      if (act === "withdraw") {
        if (r.from_member !== m.id) throw err(404, "not_found", "الطلب غير موجود / request not found");
        if (r.status !== "sent") throw err(409, "state", "هذا الطلب أُغلق / this request is already closed", { status: r.status });
        await env.DB.prepare("UPDATE partner_requests SET status = 'withdrawn', decided_at = ? WHERE id = ? AND status = 'sent'").bind(now(), r.id).run();
        return json(200, { ok: true, id: r.id, status: "withdrawn" });
      }
      if (act !== "accept" && act !== "decline") throw err(400, "validation", "action: accept | decline | withdraw", { field: "action" });
      if (r.owner !== m.id) throw err(404, "not_found", "الطلب غير موجود / request not found");
      if (r.status !== "sent") throw err(409, "state", "هذا الطلب أُغلق / this request is already closed", { status: r.status });
      const to = act === "accept" ? "accepted" : "declined";
      const up = await env.DB.prepare("UPDATE partner_requests SET status = ?, decided_at = ? WHERE id = ? AND status = 'sent'").bind(to, now(), r.id).run();
      if (!up.meta || !up.meta.changes) throw err(409, "state", "هذا الطلب أُغلق / this request is already closed");
      if (to === "accepted") {
        await bg(ctx, tell(env, r.from_member, "ptacc-" + r.id, "صاحب إعلان الشراكة وافق على طلبك / The partnership poster accepted your request",
          `وافق صاحب إعلان «${r.p_title}» على طلب انضمامك.\nسيتواصل معكم فريق المنصة ليعرّف الطرفين ببعضهما.`,
          `The poster of «${r.p_title}» accepted your join request.\nThe platform team will contact you both to introduce you.`));
        const who = (await env.DB.prepare("SELECT id, company, email FROM members WHERE id IN (?, ?)").bind(r.owner, r.from_member).all()).results || [];
        const nm = id => { const x = who.find(w => w.id === id) || {}; return `${x.company || "—"} <${x.email || "—"}>`; };
        await bg(ctx, alertTeam(env, "ptintro-" + r.id, `[مطلوب رد الإدارة] عرّف شريكين ببعضهما ${r.id} / [Action needed] introduce two partners ${r.id}`,
          `وافق صاحب الإعلان «${r.p_title}» (${r.p_id}) على طلب انضمام. عرّف الطرفين ببعضهما:\nصاحب الإعلان: ${nm(r.owner)}\nصاحب الطلب: ${nm(r.from_member)}\nرسالة الطلب: ${r.message}`,
          `The poster of «${r.p_title}» (${r.p_id}) accepted a join request. Introduce them:\nPoster: ${nm(r.owner)}\nRequester: ${nm(r.from_member)}\nRequest message: ${r.message}`));
      } else {
        await bg(ctx, tell(env, r.from_member, "ptdec-" + r.id, "صاحب إعلان الشراكة اعتذر عن طلبك / The partnership poster declined your request",
          `اعتذر صاحب إعلان «${r.p_title}» عن طلب انضمامك.\nفي «شراكات صناعية» إعلانات أخرى قد تناسبك.`,
          `The poster of «${r.p_title}» declined your join request.\nThere are other posts in «Industrial partnerships» that may suit you.`));
      }
      return json(200, { ok: true, id: r.id, status: to });
    }
    throw err(404, "not_found", "غير موجود / not found");
  } catch (e) { return errOut(e, "partners"); }
}

/* ---------- the owner's /admin (functions/_lib/admin.js routes; it has checked the session and the admin mailbox) ---------- */
const STATUSES = ["pending", "live", "rejected", "closed"];
export async function listPartners(env, url) {
  if (!(await hasTables(env))) return { ok: true, available: false, on: false, items: [] };
  const st = line(url.searchParams.get("status"), 20), args = [];
  let where = "p.status != 'deleted'";
  if (STATUSES.includes(st)) { where += " AND p.status = ?"; args.push(st); }
  const rows = (await env.DB.prepare(`SELECT p.*, m.company AS m_company, m.email AS m_email, m.plan AS m_plan, (SELECT COUNT(*) FROM partner_requests r WHERE r.post_id = p.id) AS n_req,
    (SELECT COUNT(*) FROM partner_requests r WHERE r.post_id = p.id AND r.status = 'accepted') AS n_acc FROM partner_posts p LEFT JOIN members m ON m.id = p.member_id
    WHERE ${where} ORDER BY CASE p.status WHEN 'pending' THEN 0 ELSE 1 END, p.created_at DESC LIMIT 200`).bind(...args).all()).results || [];
  const t = now(), sw = await env.DB.prepare("SELECT v, updated_at, updated_by FROM partner_settings WHERE k = 'on'").first();
  return { ok: true, available: true, on: !!(sw && sw.v === "1"), switched_at: (sw && sw.updated_at) || "", switched_by: (sw && sw.updated_by) || "",
    pending: Number(await env.DB.prepare("SELECT COUNT(*) AS n FROM partner_posts WHERE status = 'pending'").first("n")) || 0,
    kinds: KINDS.map(k => ({ key: k, ar: KIND_NAME[k][0], en: KIND_NAME[k][1] })),
    items: rows.map(r => ({ ...boardOut(r), status: r.status, expired: r.status === "live" && String(r.expires_at) <= t, review_note: r.review_note, reviewed_by: r.reviewed_by, reviewed_at: r.reviewed_at || "",
      member: { company: r.m_company || "", email: r.m_email || "", plan: r.m_plan || "" }, requests: Number(r.n_req) || 0, accepted: Number(r.n_acc) || 0 })) };
}
/* POST /api/me/admin/partners/<id> {status: live | rejected | closed, note} — a rejection states its reason (the member sees it) */
export async function reviewPartner(env, adm, id, b, ctx) {
  const status = line(b && b.status, 20), note = line(b && b.note, 500);
  if (!["live", "rejected", "closed"].includes(status)) throw err(400, "validation", "status: live | rejected | closed", { field: "status" });
  if (status === "rejected" && note.length < 5) throw err(400, "validation", "اكتب سبب الرفض (يراه العضو) / write why it is rejected (the member sees it)", { field: "note" });
  if (!(await hasTables(env))) throw err(503, "partners_off", "جداول الشراكات غير مفعّلة بعد / the partnership tables are not applied yet");
  if (!ID_RX.test(String(id))) throw err(404, "not_found", "الإعلان غير موجود / post not found");
  const p = await env.DB.prepare("SELECT * FROM partner_posts WHERE id = ?").bind(id).first();
  if (!p || p.status === "deleted") throw err(404, "not_found", "الإعلان غير موجود / post not found");
  if (p.status === status) return { ok: true, unchanged: true, id, status };
  if (status === "live" && String(p.expires_at) <= now()) throw err(409, "expired", "انتهى موعد هذا الإعلان / this post has expired");
  const t = now();
  await env.DB.prepare("UPDATE partner_posts SET status = ?, review_note = ?, reviewed_by = ?, reviewed_at = ?, updated_at = ? WHERE id = ?").bind(status, note, line(adm.actor, 254), t, t, id).run();
  await adm.audit(env, adm.actor, "partner_review", id, { status: p.status }, { status, ...(note ? { note } : {}) }, adm.ih);
  if (status === "live") await bg(ctx, tell(env, p.member_id, "ptlive-" + id, "نُشر إعلان الشراكة / Your partnership post is live",
    `نشر فريق المنصة إعلانك «${p.title}» في «شراكات صناعية». سيصلك بريد عند كل طلب انضمام.`, `The platform team published your post «${p.title}» in «Industrial partnerships». You get an e-mail with every join request.`));
  if (status === "rejected") await bg(ctx, tell(env, p.member_id, "ptrej-" + id, "لم يُنشر إعلان الشراكة / Your partnership post was not published",
    `لم ينشر فريق المنصة إعلانك «${p.title}».\nالسبب: ${note}\nتستطيع نشر إعلان معدّل من «شراكات صناعية».`, `The platform team did not publish your post «${p.title}».\nReason: ${note}\nYou can post a revised one in «Industrial partnerships».`));
  return { ok: true, id, status };
}
/* POST /api/me/admin/partners/switch {on: true | false} — the owner's switch (OFF by default) */
export async function setSwitch(env, adm, b) {
  if (!b || typeof b.on !== "boolean") throw err(400, "invalid_field", "on: true / false", { field: "on" });
  if (!(await hasTables(env))) throw err(503, "partners_off", "جداول الشراكات غير مفعّلة بعد / the partnership tables are not applied yet");
  const before = await switchOn(env), v = b.on ? "1" : "0", t = now();
  await env.DB.prepare("INSERT INTO partner_settings (k, v, updated_at, updated_by) VALUES ('on', ?, ?, ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v, updated_at = excluded.updated_at, updated_by = excluded.updated_by").bind(v, t, line(adm.actor, 254)).run();
  await adm.audit(env, adm.actor, "partners_switch", "partners", { on: before }, { on: b.on }, adm.ih);
  return { ok: true, on: b.on };
}
