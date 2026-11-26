/* Package-based feature access. The plan is the signed-in member's plan as the server returned it (functions/_lib/auth.js: GET /api/me,
   kept by data/mig-api.js in localStorage "mig-me" next to the session token "mig-tok"); everybody else is a "visitor".
   Nothing in the browser can grant a plan: MIGPLAN.set() is kept for old callers and does nothing; a paid invoice activates the plan on
   the server (activatePlan), and data/mig-api.js then calls MIGPLAN.update() with the member the server returned. */
(function () {
  var PL = {
    visitor:  { lv: 0, n: "زائر", en: "Visitor", products: 0, markets: [] },
    profile:  { lv: 1, n: "تسجيل بيانات الشركة فقط", en: "Company data only", products: 0, markets: [] },
    basic:    { lv: 2, n: "الباقة الأساسية", en: "Basic", products: 30, markets: ["local"] },
    premium:  { lv: 3, n: "الباقة المميزة", en: "Premium", products: 80, markets: ["local", "gulf"] },
    partner:  { lv: 4, n: "باقة الشريك الأساسي", en: "Core Partner", products: 200, markets: ["local", "gulf", "africa"] },
    strategic:{ lv: 5, n: "باقة الشريك الاستراتيجي", en: "Strategic Partner", products: Infinity, markets: ["local", "gulf", "africa", "asia", "europe"] }
  };
  var FEAT = { tenders: 2, rfq: 2, products: 2, intl: 3, awards: 4, winners: 4, projects: 4, procurement: 4, export: 4, leads: 4, radar: 4 };
  /* the member the server returned last (only while a session token exists); a plan whose period ended is a visitor's */
  function fromCache() {
    try {
      if (!localStorage.getItem("mig-tok")) return "visitor";
      var c = JSON.parse(localStorage.getItem("mig-me") || "null"), m = c && c.member;
      if (!m || !PL[m.plan]) return "visitor";
      if (m.plan !== "visitor" && m.plan_until && Date.parse(m.plan_until) < new Date().getTime()) return "visitor";
      return m.plan;
    } catch (e) { return "visitor"; }
  }
  try { localStorage.removeItem("mig-plan"); } catch (e) {} // the old browser-only plan of the prototype grants nothing any more
  var key = fromCache(), used = false;
  window.MIGPLAN = {
    PL: PL, key: key, plan: PL[key],
    set: function () {},
    can: function (f) { used = true; return PL[MIGPLAN.key].lv >= (FEAT[f] || 0); },
    market: function (m) { used = true; return PL[MIGPLAN.key].markets.indexOf(m) > -1; },
    name: function (k) { var p = PL[k || MIGPLAN.key] || PL.visitor; return window.MIGLANG === "en" ? p.en : p.n; },
    /* data/mig-api.js: the plan the server confirmed. A page that already decided by the old plan is reloaded once so it decides again */
    update: function (k, member) {
      k = PL[k] ? k : "visitor";
      if (k !== "visitor" && member && member.plan_until && Date.parse(member.plan_until) < new Date().getTime()) k = "visitor";
      var was = MIGPLAN.key; MIGPLAN.key = k; MIGPLAN.plan = PL[k];
      if (was === k) return;
      try { window.dispatchEvent(new CustomEvent("mig:plan", { detail: { plan: k, was: was } })); } catch (e) {}
      var again = false; try { again = sessionStorage.getItem("mig-plan-rl") === k; sessionStorage.setItem("mig-plan-rl", k); } catch (e) { again = true; }
      if (used && !again) location.reload();
    },
    needName: function (f) { var lv = FEAT[f] || 0; return lv >= 4 ? "باقة الشريك الأساسي أو الشريك الاستراتيجي" : lv >= 3 ? "الباقة المميزة فأعلى" : "إحدى الباقات المدفوعة"; },
    lockHTML: function (f, title) {
      used = true;
      return '<div class="lockbox"><div class="lk-ic">🔒</div><h2>' + (title || "هذا القسم متاح للأعضاء") + '</h2><p>متاح لمشتركي <b>' + MIGPLAN.needName(f) + '</b>. باقتك الحالية: <b>' + MIGPLAN.plan.n + '</b>.</p><div class="lk-acts"><a class="btn btn-gold" href="register.html#' + ((FEAT[f] || 0) >= 4 ? "partner" : "premium") + '">ترقية الباقة</a><a class="btn btn-line" href="register.html#plans">قارن الباقات</a></div></div>';
    }
  };
  var css = '.lockbox{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:34px 20px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px;margin:20px auto;max-width:640px}.lockbox .lk-ic{width:70px;height:70px;border-radius:50%;background:var(--gold-soft);display:grid;place-items:center;font-size:2rem}.lockbox h2{font-size:1.25rem;font-weight:800}.lockbox p{color:var(--muted)}.lk-acts{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}.lk-blur{position:relative}.lk-blur>.lk-inner{filter:blur(6px);pointer-events:none;user-select:none;opacity:.6}.lk-blur>.lockbox{position:absolute;inset:0;margin:auto;height:fit-content;z-index:5;box-shadow:0 20px 40px -20px rgba(0,0,0,.4)}';
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
})();
