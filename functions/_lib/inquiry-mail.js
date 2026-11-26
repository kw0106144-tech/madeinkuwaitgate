// E-mails after a request reaches the platform (POST /api/inquiries → 201):
//   - to the sender: signup → the invoice, the bank details (bank transfer only) and the link to upload the receipt; rfq / contact → the reference and what happens next;
//   - to the platform's team (TEAM_EMAIL, default info@madeinuaegate.ae): the request itself, so it is followed up.
// Sent in the background (waitUntil) after the answer; a send that fails never changes the request. Without RESEND_API_KEY nothing is
// sent (mail.js answers mail_off). Only what the request already holds is used: never card data, never other members' data.
import { sendMail, bilingual, mailOn } from "./mail.js";
import { validate, fromMinor, PLANS } from "./inquiries.js";
import { bankLines } from "./bank.js";
const pname = (inv, l) => (PLANS[inv.plan] || {})[l] || "";

const FOOT_AR = "منصة صنع في الإمارات · info@madeinuaegate.ae", FOOT_EN = "Made in UAE Gate · info@madeinuaegate.ae";
const money = m => fromMinor(Math.round(m)).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " AED";
const KIND = { signup: ["طلب تسجيل", "Registration request"], rfq: ["طلب عرض سعر", "Request for quotation"], contact: ["رسالة", "Message"] };

export function messagesFor(origin, v, answer) {
  const out = [], ref = answer.ref, inv = answer.invoice, lang = v.lang === "en" ? "en" : "ar";
  if (v.email) {
    if (v.kind === "signup" && inv) {
      const link = origin + inv.pay_url;
      const ar = `مرحباً ${v.name || ""}،\n\nاستلمنا طلب تسجيل ${v.company || "شركتكم"} في منصة صنع في الإمارات (رقم الطلب ${ref}).\n\nالفاتورة ${inv.no} — ${pname(inv, "ar")}\nالرسوم: ${money(inv.net * 100)}\nضريبة القيمة المضافة 5٪: ${money(inv.vat * 100)}\nالإجمالي: ${money(inv.total * 100)}\n\nالدفع بالتحويل البنكي فقط. حوّلوا مبلغ الإجمالي كاملاً بالدرهم الإماراتي إلى الحساب التالي:\n${bankLines("ar")}\n\nاكتبوا رقم الفاتورة ${inv.no} مرجعاً للتحويل، ثم ارفعوا صورة إيصال التحويل أو ملف PDF من صفحة الفاتورة:\n${link}\n\nيتفعّل حسابكم بعد أن يتأكد فريق المنصة من وصول المبلغ، ويصلكم بريد بالتفعيل، والدخول بكود يصل على هذا البريد.`;
      const en = `Hello ${v.name || ""},\n\nWe received the registration request of ${v.company || "your company"} on Made in UAE Gate (reference ${ref}).\n\nInvoice ${inv.no} — ${pname(inv, "en")}\nFee: ${money(inv.net * 100)}\nVAT 5%: ${money(inv.vat * 100)}\nTotal: ${money(inv.total * 100)}\n\nPayment is by bank transfer only. Transfer the full total in UAE dirhams to this account:\n${bankLines("en")}\n\nWrite the invoice number ${inv.no} as the transfer reference, then upload a photo or PDF of the transfer receipt on the invoice page:\n${link}\n\nYour account is activated once the platform team confirms the money has arrived; you receive an activation e-mail and sign in with a code sent to this e-mail.`;
      out.push({ to: v.email, id: "inq-" + ref + "-payer", subject: lang === "en" ? `Your invoice ${inv.no} — Made in UAE Gate` : `فاتورتكم ${inv.no} — منصة صنع في الإمارات`, ...bilingual({ lang, ar, en, footAr: FOOT_AR, footEn: FOOT_EN, button: { url: link, ar: "رفع إيصال التحويل", en: "Upload the transfer receipt" } }) });
    } else if (v.kind !== "signup") {
      const k = KIND[v.kind] || KIND.contact;
      const ar = `مرحباً ${v.name || ""}،\n\nوصلنا ${k[0]} منكم، ورقمه ${ref}. فريق المنصة يتابعه ويرد عليكم على هذا البريد.`;
      const en = `Hello ${v.name || ""},\n\nWe received your ${k[1].toLowerCase()}, reference ${ref}. The platform's team follows it up and replies to this e-mail.`;
      out.push({ to: v.email, id: "inq-" + ref + "-sender", subject: lang === "en" ? `${k[1]} ${ref} received — Made in UAE Gate` : `وصلنا ${k[0]} ${ref} — منصة صنع في الإمارات`, ...bilingual({ lang, ar, en, footAr: FOOT_AR, footEn: FOOT_EN }) });
    }
  }
  return out;
}

export function teamMessage(env, v, answer) {
  const to = String((env && env.TEAM_EMAIL) || "info@madeinuaegate.ae").trim();
  const k = KIND[v.kind] || KIND.contact, inv = answer.invoice;
  const lines = [`${k[0]} / ${k[1]}: ${answer.ref}`, `الاسم / Name: ${v.name || "-"}`, `الشركة / Company: ${v.company || "-"}`, `البريد / E-mail: ${v.email || "-"}`, `الهاتف / Phone: ${v.phone || "-"}`, `الإمارة / Emirate: ${v.emirate || "-"}`];
  if (inv) lines.push(`الباقة / Plan: ${pname(inv, "ar")} / ${pname(inv, "en")}`, `الفاتورة / Invoice: ${inv.no} — ${money(inv.total * 100)}`);
  if (v.subject) lines.push(`الموضوع / Subject: ${v.subject}`);
  if (v.message) lines.push("", v.message);
  const text = lines.join("\n");
  return { to, id: "inq-" + answer.ref + "-team", replyTo: v.email || undefined, subject: `[${answer.ref}] ${k[0]} / ${k[1]}${v.company ? " — " + v.company : ""}`, text, html: `<pre style="font-family:Arial,Tahoma,sans-serif;white-space:pre-wrap">${text.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c])}</pre>` };
}

export async function mailInquiry(env, origin, body, answer) {
  if (!mailOn(env) || !answer || !answer.ref || answer.repeated) return { sent: 0 };
  let v; try { v = validate(body); v.lang = body.lang === "en" ? "en" : "ar"; } catch (e) { return { sent: 0 }; }
  const msgs = [...messagesFor(origin, v, answer), teamMessage(env, v, answer)];
  let sent = 0;
  for (const m of msgs) { const r = await sendMail(env, m); if (r.sent) sent++; }
  return { sent };
}
