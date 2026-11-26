/* E-mail delivery for Made in UAE Gate (Resend, https://resend.com). Reused from Made in Egypt Gate's worker/src/email-center.js
   (viaResend): one POST https://api.resend.com/emails with an Idempotency-Key, a text AND an HTML body.
   Key: the Pages secret RESEND_API_KEY (copied from the repository's GitHub secrets by the deploy workflow). Without it mailOn() is
   false and nothing is sent (functions/_lib/auth.js answers 503 mail_off).
   Sender: «منصة صنع في الإمارات» <no-reply@madeinuaegate.ae> — the owner must verify madeinuaegate.ae in his Resend account
   (Resend → Domains: the SPF / DKIM records it shows go into the domain's DNS), else Resend refuses every message (403).
   Never logs an address, a subject or a body: only the provider's status. */
export const SENDER = Object.freeze({ name: "منصة صنع في الإمارات", email: "no-reply@madeinuaegate.ae" });
const RESEND_URL = "https://api.resend.com/emails";

export const mailOn = env => !!String((env && env.RESEND_API_KEY) || "").trim();
const clip = (s, n) => String(s == null ? "" : s).slice(0, n);
export const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
/* RFC 5322 display name: quoted when it holds a special character */
export const fmtFrom = f => { const n = String((f && f.name) || "").replace(/["\\\r\n]/g, "").trim(); return n ? `${/[()<>\[\]:;@\\,."]/.test(n) ? `"${n}"` : n} <${f.email}>` : f.email; };

/* m = {to, subject, text, html, id?, replyTo?} → {sent:true, id} | {sent:false, error} (never throws) */
export async function sendMail(env, m) {
  if (!mailOn(env)) return { sent: false, error: "mail_off" };
  if (!m || !m.to || !m.subject) return { sent: false, error: "bad_message" };
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 10000);
  try {
    const r = await fetch(RESEND_URL, {
      method: "POST", signal: ctl.signal,
      headers: { Authorization: "Bearer " + String(env.RESEND_API_KEY).trim(), "Content-Type": "application/json", ...(m.id ? { "Idempotency-Key": clip(m.id, 200) } : {}) },
      body: JSON.stringify({ from: fmtFrom(SENDER), to: [m.to], reply_to: m.replyTo || String((env && env.MAIL_REPLY_TO) || "info@madeinuaegate.ae"), subject: clip(m.subject, 200), text: m.text, html: m.html }),
    });
    let j = {}; try { j = (await r.json()) || {}; } catch (e) { /* empty body */ }
    if (!r.ok || !j.id) { console.warn("mail: resend refused", r.status, clip(j.name || "", 60)); return { sent: false, error: "resend " + r.status }; }
    return { sent: true, id: clip(j.id, 100) };
  } catch (e) {
    console.warn("mail: resend unreachable", clip(e && e.name, 40));
    return { sent: false, error: "resend unreachable" };
  } finally { clearTimeout(tm); }
}

/* a bilingual message: the visitor's language first, the other one under a line (text and HTML) */
export function bilingual({ lang, ar, en, footAr, footEn }) {
  const first = lang === "en" ? en : ar, second = lang === "en" ? ar : en;
  const foot = "—\n" + footAr + "\n" + footEn;
  const text = `${first}\n\n—\n\n${second}\n\n${foot}`;
  const block = (s, dir) => `<div dir="${dir}" style="text-align:${dir === "rtl" ? "right" : "left"}">${esc(s).replace(/\r?\n/g, "<br>")}</div>`;
  const html = `<div style="font-family:Arial,Tahoma,sans-serif;font-size:15px;line-height:1.8;color:#222">${block(first, lang === "en" ? "ltr" : "rtl")}<hr style="border:none;border-top:1px solid #ddd;margin:20px 0">${block(second, lang === "en" ? "rtl" : "ltr")}<div style="color:#777;font-size:12px;margin-top:24px">${block(footAr, "rtl")}${block(footEn, "ltr")}</div></div>`;
  return { text, html };
}
