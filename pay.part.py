# -*- coding: utf-8 -*-
# Invoice payment page: pay.html#inv=<pay_token>[&done=1]. The token lives only in the address hash (never in a page URL's query, never
# in a Referer); the page reads the invoice with GET /api/pay/invoice?t=<token> (functions/api/pay/[[path]].js):
#   open                → the invoice + «ادفع الآن» → POST /api/pay/checkout {t} → N-Genius's hosted page (no card field here, ever);
#                         503 pay_off (keys not set yet) → «صفحة الدفع الآمنة تفتح قريباً جداً، ورابط فاتورتك يبقى صالحاً»
#   back from N-Genius  → #…&done=1 → «جارٍ تأكيد الدفع…», polling every 3 s for up to 60 s → paid / failed / still waiting
#   paid · void · refunded → final messages;  unknown token → «رابط الدفع غير صحيح»
# Every visible string is bilingual in the code (T(ar, en), window.MIGLANG); the containers carry translate="no". noindex: deploy/build.sh.
PAGES['pay'] = ('دفع الفاتورة – صنع في الإمارات', '', COMMON_CSS + '''
.payh { background: linear-gradient(120deg, #003d1d 0%, var(--green-deep) 55%, var(--green) 100%); color: #fff; }
.payh .wrap { padding-block: 26px 24px; display: flex; flex-direction: column; gap: 6px; }
.payh .crumb { font-size: .8rem; opacity: .85; } .payh .crumb a { color: #fff; }
.payh h1 { font-size: clamp(1.3rem, 3vw, 1.9rem); font-weight: 800; color: #fff; margin: 0; }
.payh p { opacity: .92; max-width: 60em; margin: 0; }
.payw { padding-block: 24px 70px; display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 20px; align-items: start; }
.payc { background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 20px; display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.payc h2 { font-size: 1.15rem; font-weight: 800; margin: 0; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
.payinv { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 8px 16px; margin: 0; font-size: .95rem; }
.payinv dt { color: var(--muted); } .payinv dd { margin: 0; font-weight: 700; text-align: end; overflow-wrap: anywhere; font-variant-numeric: tabular-nums; }
.payinv dd.tot { font-size: 1.25rem; color: var(--green); font-weight: 800; }
.payst { border-radius: 14px; padding: 12px 14px; font-weight: 700; font-size: .95rem; line-height: 1.8; }
.payst.warn { background: #FFF4D6; color: #6B4E00; } .payst.err { background: #FDECEE; color: #9B1020; } .payst.ok { background: #E3F7EA; color: #0B6B35; } .payst.info { background: #E8F1FB; color: #0B3B66; }
.paybtn { font: inherit; font-weight: 800; font-size: 1.1rem; border: 0; border-radius: 14px; padding: 15px 26px; background: var(--green); color: #fff; cursor: pointer; display: inline-flex; gap: 8px; align-items: center; justify-content: center; text-decoration: none; min-height: 52px; }
.paybtn:hover { background: var(--green-deep); } .paybtn[disabled] { background: #9fb5ae; cursor: not-allowed; }
.paya { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.paytag { display: inline-block; border-radius: 99px; padding: 2px 10px; font-size: .78rem; font-weight: 800; background: #FFF4D6; color: #6B4E00; }
.paytag.open { background: var(--gold-soft); color: #9B1020; } .paytag.paid { background: #E3F7EA; color: #0B6B35; }
.paynote { margin: 0; font-size: .86rem; color: var(--muted); line-height: 1.8; }
.paysp { width: 20px; height: 20px; border-radius: 50%; border: 3px solid currentColor; border-inline-end-color: transparent; display: inline-block; vertical-align: middle; animation: paysp .9s linear infinite; }
@keyframes paysp { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .paysp { animation: none; } }
.pays { display: flex; flex-direction: column; gap: 12px; }
.pays .payc { padding: 16px; gap: 8px; } .pays h3 { font-size: .98rem; font-weight: 800; margin: 0; }
.pays ul { margin: 0; padding-inline-start: 18px; font-size: .86rem; color: var(--muted); display: flex; flex-direction: column; gap: 4px; line-height: 1.7; }
.paysk { height: 18px; border-radius: 8px; background: linear-gradient(90deg, var(--line), transparent, var(--line)); background-size: 200% 100%; animation: paysk 1.2s linear infinite; }
@keyframes paysk { to { background-position: -200% 0; } }
@media (max-width: 900px) { .payw { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 520px) { .payinv { grid-template-columns: 1fr auto; } .paybtn { width: 100%; } .paya .btn { flex: 1 1 auto; text-align: center; } }
''', '''
<section class="payh" translate="no"><div class="wrap"><nav class="crumb" id="payCr"><a href="home.html">الرئيسية</a> › دفع الفاتورة</nav><h1 id="payH">دفع الفاتورة</h1><p id="payP">صفحة دفع اشتراك منصة صنع في الإمارات.</p></div></section>
<main class="wrap payw" id="top" translate="no"><section class="payc" id="payBox" aria-live="polite"><div class="paysk"></div><div class="paysk" style="width:60%"></div></section><aside class="pays" id="paySide"></aside></main>
''', r'''
var W = window, EN = W.MIGLANG === "en", T = function (a, e) { return EN ? e : a; };
var TOKEN = "", DONE = false, POLL = 0, T0 = 0, POLL_MS = W.MIGPAY_POLL_MS || 3000, POLL_MAX = W.MIGPAY_POLL_MAX || 60000;
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"'`]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;", "`": "&#96;" }[c]; }); }
function money(minor, cur) { var v = (+minor || 0) / 100, s = v.toLocaleString("en-US", { minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2 }); return EN ? (cur || "AED") + " " + s : s + " " + (!cur || cur === "AED" ? "درهم" : cur); }
function day(s) { if (!s) return ""; try { return new Intl.DateTimeFormat(EN ? "en-GB" : "ar-AE-u-ca-gregory-nu-latn", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Dubai" }).format(new Date(s)); } catch (e) { return String(s).slice(0, 10); } }
function readHash() {
  var h = (location.hash || "").slice(1), q = {};
  h.split("&").forEach(function (p) { var i = p.indexOf("="); if (i > 0) q[p.slice(0, i)] = p.slice(i + 1); else if (p) q[p] = "1"; });
  TOKEN = /^[A-Za-z0-9_\-]{32}$/.test(q.inv || "") ? q.inv : ""; DONE = q.done === "1";
}
function hero(h, p) { $("#payH").textContent = h; $("#payP").textContent = p || ""; }
function box(html) { $("#payBox").innerHTML = html; }
function msg(kind, icon, title, text) { return '<div class="payst ' + kind + '" role="status">' + (icon ? icon + " " : "") + "<b>" + esc(title) + "</b>" + (text ? '<br><span style="font-weight:600">' + esc(text) + "</span>" : "") + "</div>"; }
function link(href, cls, label) { return '<a class="btn ' + cls + '" href="' + href + '">' + label + "</a>"; }
function contact() { return link("contact.html", "btn-line", "💬 " + T("تواصل معنا", "Contact us")); }
function side() {
  $("#paySide").innerHTML = '<div class="payc"><h3>🔒 ' + T("الدفع الآمن", "Secure payment") + "</h3><ul><li>" + T("يتم الدفع في صفحة الدفع الآمنة لبوابة N-Genius من Network International.", "Payment happens on the secure payment page of N-Genius by Network International.") + "</li><li>"
    + T("لا تطلب المنصة بيانات بطاقتك ولا تحفظها.", "The platform never asks for or stores your card details.") + "</li><li>" + T("يُؤكَّد الدفع من البوابة مباشرة قبل اعتماده.", "The payment is confirmed with the gateway itself before it counts.") + "</li></ul></div>"
    + '<div class="payc"><h3>💬 ' + T("تحتاج مساعدة؟", "Need help?") + '</h3><p class="paynote">' + T("فريق المنصة يرد عليك من صفحة التواصل.", "The platform team answers you from the contact page.") + "</p>" + contact() + "</div>";
  $("#payCr").innerHTML = '<a href="home.html">' + T("الرئيسية", "Home") + "</a> › " + T("دفع الفاتورة", "Invoice payment");
  document.title = T("دفع الفاتورة – صنع في الإمارات", "Invoice payment – Made in UAE Gate");
}
/* JSON from the API; a static host (no Functions) answers HTML → offline */
function req(path, o) {
  o = o || {};
  return new Promise(function (res, rej) {
    if (!W.fetch) { rej({ code: "offline" }); return; }
    var done = false, tm = setTimeout(function () { if (!done) { done = true; rej({ code: "offline" }); } }, 20000);
    fetch("/api" + path, { method: o.method || "GET", headers: o.body ? { Accept: "application/json", "Content-Type": "application/json" } : { Accept: "application/json" }, body: o.body ? JSON.stringify(o.body) : undefined, credentials: "same-origin", cache: "no-store" }).then(function (r) {
      var ct = (r.headers.get("content-type") || "").toLowerCase();
      if (ct.indexOf("json") < 0) throw { code: "offline", status: r.status };
      return r.json().then(function (j) { return { st: r.status, ok: r.ok, j: j || {} }; });
    }).then(function (x) {
      if (done) return; done = true; clearTimeout(tm);
      if (x.ok) res(x.j); else rej({ code: x.j.code || "http_" + x.st, status: x.st, pcode: String(x.j.provider_code || "").replace(/[^A-Za-z0-9_.:-]/g, "").slice(0, 60) });
    }).catch(function (e) { if (done) return; done = true; clearTimeout(tm); rej(e && e.code ? e : { code: "offline" }); });
  });
}
function bad() { hero(T("رابط الدفع غير صحيح", "Invalid payment link"), ""); box(msg("err", "⚠️", T("رابط الدفع هذا غير صحيح أو ناقص.", "This payment link is not valid or is incomplete."), T("افتح الرابط كما وصلك بعد التسجيل، أو تواصل معنا.", "Open the link exactly as you received it after registering, or contact us.")) + '<div class="paya">' + contact() + link("register.html", "btn-green", T("التسجيل والباقات", "Registration and plans")) + "</div>"); }
function offline() { box(msg("warn", "📡", T("تعذّر الوصول إلى خادم المنصة الآن", "We could not reach the platform's server right now"), T("لم يتم أي دفع. حاول مرة أخرى بعد قليل.", "No payment was made. Please try again shortly.")) + '<div class="paya"><button class="btn btn-line" type="button" id="payRe">↻ ' + T("حاول مرة أخرى", "Try again") + "</button></div>"); $("#payRe").onclick = load; }
function card(i) {
  var vat = (+i.vat_bp || 0) / 100, st = String(i.status || ""), stl = st === "paid" ? T("مدفوعة", "Paid") : st === "open" ? T("بانتظار الدفع", "Awaiting payment") : st === "void" ? T("ملغاة", "Cancelled") : st === "refunded" ? T("مستردة", "Refunded") : st;
  var name = EN ? i.plan_name_en || i.plan_name : i.plan_name || i.plan_name_en;
  return "<h2>🧾 " + T("فاتورة رقم", "Invoice") + ' <span class="num" dir="ltr">' + esc(i.no) + '</span> <span class="paytag ' + (st === "paid" ? "paid" : st === "open" ? "open" : "") + '">' + esc(stl) + "</span>" + (i.sandbox ? ' <span class="paytag">' + T("دفعة تجريبية (Sandbox)", "Test payment (Sandbox)") + "</span>" : "") + "</h2>"
    + '<dl class="payinv">' + (i.company ? "<dt>" + T("الشركة", "Company") + '</dt><dd dir="auto">' + esc(i.company) + "</dd>" : "")
    + "<dt>" + T("الباقة", "Plan") + '</dt><dd dir="auto">' + esc(name) + "</dd><dt>" + T("المدة", "Period") + "</dt><dd>" + ((+i.period_days || 365) === 365 ? T("سنة واحدة", "One year") : esc(i.period_days) + T(" يوماً", " days")) + "</dd>"
    + "<dt>" + T("رسوم الاشتراك", "Subscription fee") + '</dt><dd class="num">' + esc(money(i.net_minor, i.currency)) + "</dd>"
    + "<dt>" + T("ضريبة القيمة المضافة", "VAT") + " " + esc(vat + "%") + '</dt><dd class="num">' + esc(money(i.vat_minor, i.currency)) + "</dd>"
    + "<dt><b>" + T("الإجمالي", "Total") + '</b></dt><dd class="num tot">' + esc(money(i.total_minor, i.currency)) + "</dd>"
    + (i.issued_at ? "<dt>" + T("تاريخ الإصدار", "Issued on") + "</dt><dd>" + esc(day(i.issued_at)) + "</dd>" : "")
    + (i.paid_at ? "<dt>" + T("تاريخ الدفع", "Paid on") + "</dt><dd>" + esc(day(i.paid_at)) + "</dd>" : "") + "</dl>";
}
function copyBtn() { return '<button class="btn btn-line" type="button" id="payCopy">🔗 ' + T("انسخ رابط الدفع", "Copy the payment link") + "</button>"; }
function wireCopy() {
  var b = $("#payCopy"); if (!b) return;
  b.onclick = function () {
    var u = location.href.split("#")[0] + "#inv=" + TOKEN, ok = function () { b.textContent = "✓ " + T("تم نسخ الرابط", "Link copied"); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(ok, function () { W.prompt(T("انسخ الرابط:", "Copy the link:"), u); });
    else W.prompt(T("انسخ الرابط:", "Copy the link:"), u);
  };
}
function show(j) {
  var i = j && j.invoice; if (!i || !i.no) { bad(); return; }
  var st = String(i.status || ""), g = j.gateway || {};
  hero(T("دفع الفاتورة", "Invoice payment") + " " + i.no, i.company || "");
  if (st === "paid") { hero(T("تم الدفع", "Payment received"), i.company || ""); box(card(i) + paidMsg(i, j)); return; }
  if (st === "void") { box(card(i) + msg("warn", "⛔", T("هذه الفاتورة ملغاة", "This invoice was cancelled"), T("تواصل معنا إن كنت تحتاج فاتورة جديدة.", "Contact us if you need a new invoice.")) + '<div class="paya">' + contact() + "</div>"); return; }
  if (st === "refunded") { box(card(i) + msg("warn", "↩", T("تم رد مبلغ هذه الفاتورة", "This invoice was refunded"), "") + '<div class="paya">' + contact() + "</div>"); return; }
  if (st !== "open") { bad(); return; }
  var la = j.last_attempt, warn = la && /^(redirected|pending)$/.test(la.status) && Date.now() - Date.parse(la.at) < 172800000;
  var failed = la && la.status === "failed";
  box(card(i)
    + (failed ? msg("err", "✕", T("لم تكتمل محاولة الدفع السابقة", "The previous payment attempt did not go through"), T("لم يُخصم أي مبلغ. يمكنك المحاولة مرة أخرى.", "No amount was taken. You can try again.")) : "")
    + (warn ? msg("warn", "⏳", T("هناك محاولة دفع لهذه الفاتورة لم تُؤكَّد بعد", "A payment attempt for this invoice is not confirmed yet"), T("إذا خُصم المبلغ من حسابك فلا تدفع مرة أخرى؛ سيظهر الدفع هنا فور تأكيده من البوابة.", "If the amount was already taken, do not pay again; the payment shows here as soon as the gateway confirms it.")) : "")
    + (g.ready && g.mode === "sandbox" ? msg("info", "🧪", T("بوابة الدفع في وضع الاختبار (Sandbox)", "The payment gateway is in test mode (Sandbox)"), T("لا يُخصم أي مبلغ فعلي في هذا الوضع.", "No real money is taken in this mode.")) : "")
    + '<div class="paya"><button class="paybtn" type="button" id="payGo">💳 ' + T("ادفع الآن", "Pay now") + " " + esc(money(i.total_minor, i.currency)) + "</button></div>"
    + '<p class="paynote">🔒 ' + esc(T("ستنتقل إلى صفحة الدفع الآمنة لبوابة N-Genius (Network International). لا تطلب المنصة بيانات بطاقتك ولا تحفظها.", "You will be taken to the secure payment page of N-Genius (Network International). The platform never asks for or stores your card details.")) + "</p>"
    + '<div id="payEr" role="alert"></div><div class="paya">' + copyBtn() + "</div>");
  $("#payGo").onclick = checkout; wireCopy();
}
function paidMsg(i, j) {
  var a = j && j.activation, t = i.sandbox ? T("هذه دفعة تجريبية في وضع الاختبار (Sandbox)؛ لم يُخصم أي مبلغ فعلي ولا تُفعَّل بها باقة.", "This is a test payment in Sandbox mode; no real money was taken and it activates no plan.")
    : a && a.status === "done" ? T("تم تفعيل باقتك حتى ", "Your plan is active until ") + day(a.plan_until) + T(". ادخل إلى حسابك ببريد الشركة الذي سجّلت به.", ". Sign in with the company e-mail you registered with.")
    : a && a.status === "pending" ? T("يكتمل تفعيل باقتك قريباً؛ حدّث هذه الصفحة بعد قليل.", "Your plan activation completes shortly; refresh this page in a little while.")
    : T("تم تسجيل الدفع على فاتورتك. احتفظ برقم الفاتورة للرجوع إليه.", "The payment is recorded on your invoice. Keep the invoice number for reference.");
  return msg("ok", "✓", T("تم استلام الدفع، شكراً لك", "Payment received, thank you"), t)
    + '<div class="paya">' + link("home.html", "btn-green", "🏠 " + T("الصفحة الرئيسية", "Home page")) + contact() + "</div>";
}
function checkout() {
  var b = $("#payGo"), er = $("#payEr"), label = b.innerHTML; b.disabled = true; er.innerHTML = "";
  b.innerHTML = '<span class="paysp" aria-hidden="true"></span> ' + T("جارٍ تجهيز صفحة الدفع…", "Preparing the payment page…");
  req("/pay/checkout", { method: "POST", body: { t: TOKEN, lang: EN ? "en" : "ar" } }).then(function (j) {
    var u = String((j && j.redirect_url) || "");
    if (!/^https:\/\/([a-z0-9-]+\.){1,4}ngenius-payments\.com\//i.test(u)) throw { code: "provider_error" };
    (W.MIGPAYGO || function (x) { location.assign(x); })(u);
  }).catch(function (e) {
    b.disabled = false; b.innerHTML = label;
    var c = e && e.code;
    if (c === "state") { load(); return; }
    er.innerHTML = c === "pay_off" ? msg("warn", "⏳", T("صفحة الدفع الآمنة تفتح قريباً جداً", "The secure payment page opens very soon"), T("رابط فاتورتك يبقى صالحاً؛ احفظه وعُد إليه للدفع. لم يتم أي خصم.", "Your invoice link stays valid; keep it and come back to pay. Nothing was charged."))
      : msg("err", "⚠️", c === "offline" ? T("تعذّر الوصول إلى خادم المنصة الآن", "We could not reach the platform's server right now") : c === "rate_limited" ? T("محاولات كثيرة متتالية", "Too many attempts in a row") : T("بوابة الدفع لا تستجيب الآن", "The payment gateway is not responding right now"), T("لم يتم أي خصم. حاول مرة أخرى بعد قليل.", "Nothing was charged. Please try again shortly."));
    if (e && e.pcode) er.innerHTML += '<p class="paycode" dir="ltr" style="font-size:.78rem;color:#6B7280;margin:6px 0 0">' + T("رمز الخطأ للدعم الفني: ", "Error code for support: ") + e.pcode + "</p>";
  });
}
function waiting() { hero(T("جارٍ تأكيد الدفع…", "Confirming the payment…"), ""); box(msg("info", '<span class="paysp" aria-hidden="true"></span>', T("جارٍ تأكيد الدفع مع البوابة…", "Confirming the payment with the gateway…"), T("أبقِ الصفحة مفتوحة، قد يستغرق ذلك حتى دقيقة.", "Please keep this page open; this can take up to a minute."))); }
function poll() {
  clearTimeout(POLL);
  req("/pay/invoice?t=" + encodeURIComponent(TOKEN)).then(function (j) {
    var i = j && j.invoice; if (!i) { bad(); return; }
    if (i.status === "paid") { hero(T("تم الدفع", "Payment received"), i.company || ""); box(card(i) + paidMsg(i, j)); return; }
    if (i.status !== "open") { show(j); return; }
    var la = j.last_attempt;
    if (la && /^(failed|cancelled)$/.test(la.status)) {
      hero(T("لم يكتمل الدفع", "Payment not completed"), i.company || "");
      box(card(i) + msg("err", "✕", la.status === "cancelled" ? T("أُلغيت عملية الدفع", "The payment was cancelled") : T("لم يكتمل الدفع", "The payment did not go through"), T("لم يُخصم أي مبلغ. يمكنك المحاولة مرة أخرى.", "No amount was taken. You can try again.")) + '<div class="paya"><button class="paybtn" type="button" id="payAgain">💳 ' + T("حاول مرة أخرى", "Try again") + "</button>" + contact() + "</div>");
      $("#payAgain").onclick = again; return;
    }
    if (Date.now() - T0 >= POLL_MAX) { box(card(i) + msg("warn", "⌛", T("لم يصل تأكيد البوابة بعد", "The gateway's confirmation has not arrived yet"), T("إذا خُصم المبلغ فلا تدفع مرة أخرى؛ حدّث الصفحة بعد قليل.", "If the amount was taken, do not pay again; refresh this page in a little while.")) + '<div class="paya"><button class="btn btn-line" type="button" id="payRe2">↻ ' + T("تحديث", "Refresh") + "</button>" + contact() + "</div>"); $("#payRe2").onclick = function () { T0 = Date.now(); waiting(); poll(); }; return; }
    POLL = setTimeout(poll, POLL_MS);
  }, function (e) {
    if (e && e.status === 404) { bad(); return; }
    if (Date.now() - T0 >= POLL_MAX) { offline(); return; }
    POLL = setTimeout(poll, POLL_MS);
  });
}
function again() { try { history.replaceState(null, "", location.pathname + location.search + "#inv=" + TOKEN); } catch (e) { /* old browsers */ } DONE = false; load(); }
function load() {
  clearTimeout(POLL); readHash();
  if (!TOKEN) { bad(); return; }
  if (DONE) { T0 = Date.now(); waiting(); poll(); return; }
  box('<div class="paysk"></div><div class="paysk" style="width:60%"></div>');
  req("/pay/invoice?t=" + encodeURIComponent(TOKEN)).then(show, function (e) { if (e && e.status === 404) bad(); else offline(); });
}
W.addEventListener("hashchange", load);
side(); load();
''')
