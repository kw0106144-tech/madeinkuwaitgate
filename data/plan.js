/* Package-based feature access (prototype). Plan is kept per viewer after registration; a preview switcher lets you view the site as each package. */
(function () {
  var PL = {
    visitor:  { lv: 0, n: "زائر", products: 0, markets: [] },
    profile:  { lv: 1, n: "تسجيل بيانات الشركة فقط", products: 0, markets: [] },
    basic:    { lv: 2, n: "الباقة الأساسية", products: 30, markets: ["local"] },
    premium:  { lv: 3, n: "الباقة المميزة", products: 80, markets: ["local", "gulf"] },
    partner:  { lv: 4, n: "باقة الشريك الأساسي", products: 200, markets: ["local", "gulf", "africa"] },
    strategic:{ lv: 5, n: "باقة الشريك الاستراتيجي", products: Infinity, markets: ["local", "gulf", "africa", "asia", "europe"] }
  };
  var FEAT = { tenders: 2, rfq: 2, products: 2, intl: 3, awards: 4, winners: 4, projects: 4, procurement: 4, export: 4, leads: 4, radar: 4 };
  var key = "visitor";
  try { key = localStorage.getItem("mig-plan") || "visitor"; } catch (e) {}
  if (!PL[key]) key = "visitor";
  window.MIGPLAN = {
    PL: PL, key: key, plan: PL[key],
    set: function (k) { try { localStorage.setItem("mig-plan", k); } catch (e) {} },
    can: function (f) { return PL[key].lv >= (FEAT[f] || 0); },
    market: function (m) { return PL[key].markets.indexOf(m) > -1; },
    needName: function (f) { var lv = FEAT[f] || 0; return lv >= 4 ? "باقة الشريك الأساسي أو الشريك الاستراتيجي" : lv >= 3 ? "الباقة المميزة فأعلى" : "إحدى الباقات المدفوعة"; },
    lockHTML: function (f, title) {
      return '<div class="lockbox"><div class="lk-ic">🔒</div><h2>' + (title || "هذا القسم متاح للأعضاء") + '</h2><p>متاح لمشتركي <b>' + MIGPLAN.needName(f) + '</b>. باقتك الحالية: <b>' + PL[key].n + '</b>.</p><div class="lk-acts"><a class="btn btn-gold" href="register.html#' + ((FEAT[f] || 0) >= 4 ? "partner" : "premium") + '">ترقية الباقة</a><a class="btn btn-line" href="register.html#plans">قارن الباقات</a></div></div>';
    }
  };
  var css = '.lockbox{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:34px 20px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px;margin:20px auto;max-width:640px}.lockbox .lk-ic{width:70px;height:70px;border-radius:50%;background:var(--gold-soft);display:grid;place-items:center;font-size:2rem}.lockbox h2{font-size:1.25rem;font-weight:800}.lockbox p{color:var(--muted)}.lk-acts{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}.lk-blur{position:relative}.lk-blur>.lk-inner{filter:blur(6px);pointer-events:none;user-select:none;opacity:.6}.lk-blur>.lockbox{position:absolute;inset:0;margin:auto;height:fit-content;z-index:5;box-shadow:0 20px 40px -20px rgba(0,0,0,.4)}' +
    '.planpv{position:fixed;bottom:calc(16px + env(safe-area-inset-bottom,0px));left:50%;transform:translateX(-50%);z-index:44;background:var(--green-deep);color:#fff;border-radius:99px;padding:6px 8px 6px 14px;display:flex;align-items:center;gap:8px;font-size:.8rem;box-shadow:0 12px 30px -10px rgba(0,0,0,.5)}.planpv select{font:inherit;font-size:.8rem;border:0;border-radius:99px;padding:4px 10px;background:#fff;color:#0F172A}.planpv .x{background:none;border:0;color:#fff;cursor:pointer;opacity:.7}';
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  document.addEventListener("DOMContentLoaded", function () {
    var hidden = false; try { hidden = sessionStorage.getItem("mig-pv-off") === "1"; } catch (e) {}
    if (hidden) return;
    var d = document.createElement("div"); d.className = "planpv"; d.setAttribute("role", "region"); d.setAttribute("aria-label", "معاينة الموقع حسب الباقة");
    d.innerHTML = '<span>👁 معاينة كـ</span><select aria-label="الباقة">' + Object.keys(PL).map(function (k) { return '<option value="' + k + '"' + (k === key ? " selected" : "") + '>' + PL[k].n + '</option>'; }).join("") + '</select><button class="x" type="button" aria-label="إخفاء">✕</button>';
    document.body.appendChild(d);
    d.querySelector("select").onchange = function () { MIGPLAN.set(this.value); location.reload(); };
    d.querySelector(".x").onclick = function () { try { sessionStorage.setItem("mig-pv-off", "1"); } catch (e) {} d.remove(); };
  });
})();
