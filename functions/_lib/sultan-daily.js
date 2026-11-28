/* «تقرير سلطان اليومي» — Sultan's morning e-mail to every Core Partner / Strategic Partner member whose plan is in force
   (owner request 2026-11-27: «ايوه يبعت»): the platform's open tenders, open RFQs and projects that match the member's products,
   each with an honest match grade and the days left, and a one-click stop link.
     POST /api/sultan/daily-run   — the morning run. Public on purpose (GitHub Actions calls it daily at 06:15 UAE): it cannot be
                                     abused, because it never sends before 06:00 UAE, never twice to a member on one UAE day (the day row is
                                     claimed in D1 BEFORE the mail goes out), only to members of the two partner plans in force, only when
                                     there is something NEW for them, and never to a member who pressed «إيقاف».
     GET  /api/sultan/daily-stop?m=ID&k=SIG — the member's own stop link (SIG = keyHash of the member id; nothing else is accepted).
   Keywords: the products in the member's company profile (what he told Sultan), else the products / activity of his registration.
   Only the platform's own data (functions/_lib/lookup.js); links go to the platform's pages, never to a source. No e-mail address,
   subject or body is ever logged. */
import { lookup } from "./lookup.js";
import { sendMail, bilingual, mailOn } from "./mail.js";
import { keyHash, now, line } from "./db.js";
import { tokens, norm } from "./text.js";
import { SULTAN_PLANS, firstName } from "./sultan.js";

export const SITE = "https://madeinuaegate.ae";
export const DAILY = Object.freeze({ hourUae: 6, maxMembers: 200, perSection: { tenders: 5, rfqs: 3, projects: 3 }, maxKeywords: 6 });
const LBL = { tenders: ["مناقصات مفتوحة", "Open tenders"], rfqs: ["طلبات عروض أسعار مفتوحة", "Open RFQs"], projects: ["مشاريع تحتاج منتجاتك", "Projects that need your products"] };

export const uaeDay = ms => new Date(ms + 4 * 3600e3).toISOString().slice(0, 10);
export const uaeHour = ms => new Date(ms + 4 * 3600e3).getUTCHours();
const jp = (s, d) => { try { return JSON.parse(s || ""); } catch (e) { return d; } };

/* the member's product words: his profile first, else his registration */
export async function memberKeywords(env, m) {
  const out = [];
  const add = v => { for (const x of [].concat(v || [])) for (const p of String(x).split(/[،,;\n]+/)) { const t = line(p, 60); if (t && !out.includes(t)) out.push(t); } };
  try { const r = await env.DB.prepare("SELECT profile_json FROM member_profiles WHERE member_id = ?").bind(m.id).first(); if (r) add(jp(r.profile_json, {}).products); } catch (e) { /* no table yet */ }
  if (!out.length) {
    try {
      const r = await env.DB.prepare("SELECT payload_json FROM inquiries WHERE kind = 'signup' AND email_key = ? ORDER BY created_at DESC LIMIT 1").bind(String(m.email).toLowerCase()).first();
      if (r) { const p = jp(r.payload_json, {}); add(p.products); if (!out.length) add(p.activity); }
    } catch (e) { /* no table yet */ }
  }
  return out.slice(0, DAILY.maxKeywords);
}

/* an honest grade: how strongly the item's own title / name matches his product words */
export function grade(item, words) {
  const title = norm(item.title || item.name || ""), all = norm(Object.values(item).join(" "));
  const toks = [...new Set(words.flatMap(w => tokens(w)))];
  const inTitle = toks.filter(t => title.includes(t)).length, inAll = toks.filter(t => all.includes(t)).length;
  return inTitle ? { ar: "مطابقة قوية لمنتجاتك", en: "Strong match", rank: 2 } : inAll ? { ar: "مطابقة جزئية", en: "Partial match", rank: 1 } : null;
}
export function daysLeft(deadline, nowMs) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(deadline || "")); if (!m) return null;
  const d = uaeDay(nowMs).split("-").map(Number); // calendar days in UAE time: today = 0
  return Math.round((Date.UTC(+m[1], +m[2] - 1, +m[3]) - Date.UTC(d[0], d[1] - 1, d[2])) / 86400e3);
}
const keyOf = (s, it) => s + ":" + (it.id || it.open_url || it.title || it.name || "");
const abs = u => { const s = String(u || ""); if (/^https?:\/\/([a-z0-9-]+\.)*madeinuaegate\.(ae|pages\.dev)\//i.test(s)) return s; if (/^https?:/i.test(s) || !s) return SITE + "/"; return SITE + "/" + s.replace(/^\/+/, ""); };

/* the matches of one member that he has not been sent before */
export async function memberMatches(env, origin, m, words, nowMs) {
  const q = words.join(" "), seen = new Set(), picked = {};
  try { const rs = await env.DB.prepare("SELECT item_key FROM sultan_daily_items WHERE member_id = ?").bind(m.id).all(); for (const r of rs.results || []) seen.add(r.item_key); } catch (e) { /* first run */ }
  for (const [s, n] of Object.entries(DAILY.perSection)) {
    const r = await lookup(env, origin, { section: s, query: q, limit: 10 }, { full: true });
    const rows = (r.results || []).map(it => ({ s, it, g: grade(it, words), k: keyOf(s, it), d: daysLeft(it.deadline, nowMs) }))
      .filter(x => x.g && !seen.has(x.k) && (s === "projects" || x.d === null || x.d >= 0))
      .sort((a, b) => b.g.rank - a.g.rank);
    picked[s] = rows.slice(0, n);
  }
  return picked;
}

export async function stopSig(env, id) { return (await keyHash(env, "sultan-daily-stop|" + id)).slice(0, 24); }

export function composeDaily(m, picked, stopUrl, day) {
  const fn = firstName(m.name), A = [], E = [];
  A.push(`صباح الخير${fn ? " يا " + fn : ""}، معك سلطان، مستشارك لتطوير الأعمال في منصة صنع في الإمارات.`);
  E.push(`Good morning${fn ? " " + fn : ""}, this is Sultan, your business advisor at Made in UAE Gate.`);
  A.push("هذي الفرص الجديدة اللي لقيتها لك اليوم على المنصة حسب منتجات شركتك:"); E.push("Here are today's new opportunities on the platform that match your company's products:");
  let n = 0;
  for (const s of Object.keys(DAILY.perSection)) {
    const rows = picked[s] || []; if (!rows.length) continue;
    A.push("\n" + LBL[s][0] + ":"); E.push("\n" + LBL[s][1] + ":");
    for (const { it, g, d } of rows) {
      n++;
      const t = it.title || it.name, who = it.buyer || it.owner || "", url = abs(it.open_url);
      const left = d === null ? "" : d === 0 ? " · آخر يوم اليوم" : ` · باقي ${d} يوم`, leftEn = d === null ? "" : d === 0 ? " · last day today" : ` · ${d} days left`;
      A.push(`• ${t}${who ? " — " + who : ""}${it.deadline ? " · آخر موعد " + it.deadline : ""}${left} · ${g.ar}\n  ${url}`);
      E.push(`• ${t}${who ? " — " + who : ""}${it.deadline ? " · deadline " + it.deadline : ""}${leftEn} · ${g.en}\n  ${url}`);
    }
  }
  A.push("\nتبي أحلل لك أي وحدة منها أو أكتب لك إيميل للجهة؟ افتح «مستشارك سلطان» من حسابك وكلمني.");
  E.push("\nWant me to analyse one of them or draft an e-mail to the buyer? Open «Sultan» from your account and talk to me.");
  A.push(`لإيقاف هذا التقرير اليومي: ${stopUrl}`); E.push(`To stop this daily report: ${stopUrl}`);
  const mail = bilingual({ lang: "ar", ar: A.join("\n"), en: E.join("\n"), footAr: "منصة صنع في الإمارات — تقرير سلطان اليومي لأعضاء باقتي الشريك", footEn: "Made in UAE Gate — Sultan's daily report for partner members", button: { url: SITE + "/advisor.html", ar: "كلّم سلطان", en: "Talk to Sultan" } });
  return { n, subject: `سلطان: ${n} فرصة جديدة لك اليوم · ${day}`, ...mail };
}

/* the morning run */
export async function dailyRun(env, origin, nowMs = Date.now()) {
  if (!env.DB) return { status: 503, body: { error: "db_off", code: "db_off" } };
  if (uaeHour(nowMs) < DAILY.hourUae) return { status: 200, body: { ok: true, skipped: "before_6am_uae" } };
  if (!mailOn(env)) return { status: 200, body: { ok: true, skipped: "mail_off" } };
  const day = uaeDay(nowMs), stamp = now();
  const ms = await env.DB.prepare("SELECT id, email, name, company, plan, plan_until FROM members WHERE plan IN (" + SULTAN_PLANS.map(() => "?").join(",") + ") AND plan_until > ? LIMIT " + DAILY.maxMembers).bind(...SULTAN_PLANS, stamp).all();
  const out = { ok: true, day, members: 0, sent: 0, nothing_new: 0, no_products: 0, stopped: 0, already: 0, failed: 0 };
  for (const m of ms.results || []) {
    out.members++;
    const st = await env.DB.prepare("SELECT stopped FROM sultan_daily_prefs WHERE member_id = ?").bind(m.id).first();
    if (st && st.stopped) { out.stopped++; continue; }
    const claim = await env.DB.prepare("INSERT OR IGNORE INTO sultan_daily (member_id, day, status, items, created_at) VALUES (?, ?, 'claimed', 0, ?)").bind(m.id, day, stamp).run();
    if (!claim.meta || !claim.meta.changes) { out.already++; continue; }
    const fin = (status, items, mailId) => env.DB.prepare("UPDATE sultan_daily SET status = ?, items = ?, mail_id = ? WHERE member_id = ? AND day = ?").bind(status, items, mailId || "", m.id, day).run();
    try {
      const words = await memberKeywords(env, m);
      if (!words.length) { out.no_products++; await fin("no_products", 0); continue; }
      const picked = await memberMatches(env, origin, m, words, nowMs);
      const all = Object.values(picked).flat();
      if (!all.length) { out.nothing_new++; await fin("nothing_new", 0); continue; }
      const stopUrl = `${SITE}/api/sultan/daily-stop?m=${encodeURIComponent(m.id)}&k=${await stopSig(env, m.id)}`;
      const c = composeDaily(m, picked, stopUrl, day);
      const r = await sendMail(env, { to: m.email, subject: c.subject, text: c.text, html: c.html, id: "sultan-daily-" + m.id + "-" + day });
      if (!r.sent) { out.failed++; await fin("failed", 0); continue; }
      for (const x of all) await env.DB.prepare("INSERT OR IGNORE INTO sultan_daily_items (member_id, item_key, sent_at) VALUES (?, ?, ?)").bind(m.id, x.k, stamp).run();
      out.sent++; await fin("sent", all.length, r.id);
    } catch (e) { out.failed++; try { await fin("failed", 0); } catch (e2) { /* ignore */ } console.warn("sultan daily: member failed", String(e && e.name)); }
  }
  return { status: 200, body: out };
}

export async function dailyStop(env, url) {
  const id = String(url.searchParams.get("m") || "").slice(0, 64), k = String(url.searchParams.get("k") || "");
  const page = (code, ar, en) => new Response(`<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>تقرير سلطان اليومي</title></head><body style="font-family:Tahoma,Arial,sans-serif;max-width:560px;margin:40px auto;padding:0 16px;line-height:1.8;color:#1F2937"><h2 style="color:#005A2B">${ar}</h2><p dir="ltr" style="text-align:left">${en}</p><p><a href="${SITE}/">madeinuaegate.ae</a></p></body></html>`, { status: code, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
  if (!id || !k || k !== (await stopSig(env, id))) return page(400, "الرابط غير صحيح", "This link is not valid.");
  await env.DB.prepare("INSERT INTO sultan_daily_prefs (member_id, stopped, updated_at) VALUES (?, 1, ?) ON CONFLICT(member_id) DO UPDATE SET stopped = 1, updated_at = excluded.updated_at").bind(id, now()).run();
  return page(200, "تم إيقاف تقرير سلطان اليومي ✓", "Sultan's daily report is stopped. You can still talk to Sultan from your account any time.");
}
