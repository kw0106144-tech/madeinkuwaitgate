# search.html: one search over everything a visitor may see (khaled 2026-12-22, after a client searched «وزارة» and got products only):
# buyers and organisations (data/directory.js), tenders, RFQs, factories, products, projects and news. #q=<words> carries the search.
# The rule is site.py MIGHIT; a visitor's data files hold the teaser of the locked items only, so nothing locked is found or shown here.
SEARCH_CSS = COMMON_CSS + '''
.srch { display: flex; gap: 8px; } .srch input { flex: 1; min-width: 0; font: inherit; font-size: 1.05rem; border: 2px solid var(--green); border-radius: 12px; padding: 12px 14px; background: var(--surface); color: var(--fg); }
.shint { display: flex; flex-wrap: wrap; gap: 8px; } .shint a { border: 1px solid var(--line); border-radius: 99px; padding: 5px 12px; font-size: .86rem; font-weight: 700; color: var(--fg); background: var(--surface); }
.sg { background: var(--surface); border: 1px solid var(--line); border-radius: 16px; padding: 16px 18px; display: flex; flex-direction: column; gap: 8px; }
.sg .h { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; } .sg h2 { font-size: 1.1rem; margin: 0; } .sg h2 b { color: var(--green); }
.sg a.r { display: flex; flex-direction: column; gap: 2px; padding: 9px 0; border-top: 1px solid var(--line); color: var(--fg); min-width: 0; } .sg a.r b { font-size: .96rem; line-height: 1.6; overflow-wrap: anywhere; } .sg a.r small { color: var(--muted); font-size: .8rem; }
.sg a.r:hover b { color: var(--green); }
'''
PAGES['search'] = ('البحث في المنصة – صنع في الكويت', '', SEARCH_CSS, '''%HERO%
<main class="wrap pbody2" id="top">
  <form class="srch" id="sF" role="search"><input type="search" id="sQ" aria-label="بحث" autocomplete="off" placeholder="وزارة، جامعة، شركة قابضة، كابلات، كاميرات…"><button class="btn btn-green" type="submit">بحث</button></form>
  <p class="muted" id="sC" style="margin:0" aria-live="polite"></p>
  <div id="sR" style="display:flex;flex-direction:column;gap:14px"></div>
</main>
''', r'''
var EN = window.MIGLANG === "en", MAX = 6;
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
function bi(a, e) { return EN && e ? '<span translate="no">' + esc(e) + '</span>' : esc(a || e || ""); }
var RT = (window.REAL && REAL.tenders) || [], RI = (window.REAL && REAL.tenders_intl) || [];
function opp(t, i, intl) { return { cat: t.category === "rfq" ? "r" : "t", loc: !intl, ti: t.title_ar || t.title_en, te: t.title_en || "", close: t.closing_date || "", sub: (intl ? (t.country_ar || "") : (t.region_code ? MIGREG.name(t.region_code) : "على مستوى الدولة")), sec: t.sector_ar || "",
  txt: [t.title_ar, t.title_en, t.title_original, t.sector_ar, t.sector_en, t.entity_ar, t.entity_en, t.country_ar, t.country_en].join(" ") }; }
var OP = RT.map(function (t, i) { return opp(t, i, false); }).concat(RI.map(function (t, i) { return opp(t, i, true); })).filter(function (o) { return MIGOPEN(o.close); });
var FA = (window.MIGFAC || []).map(function (f) { return { u: MIGPROF("x", f.slug), ti: f.name_ar, te: f.name_en, s: [f.sector_ar, f.city], txt: [f.name_ar, f.name_en, f.sector_ar, f.city, (f.main_products_ar || []).join(" ")].join(" ") }; });
var PR = (window.MIGOLDP || []).map(function (p, i) { var x = p[6] || {}; return { u: "market.html#p" + (1000 + i), ti: p[0], te: x.en || "", s: [], txt: [p[0], p[1], x.en, x.d_en].join(" ") }; });
var PJ = (window.MIG && MIG.PROJECTS || []).map(function (p) { return { u: "project.html#" + p[0], ti: p[1], te: "", s: [p[2], p[4], MIG.STAGES[p[5]]], txt: [p[1], p[2], p[3], p[4], p[7]].join(" ") }; });
var NW = (window.REAL && REAL.news || []).map(function (n) { return { u: "news.html", ti: n.title_ar, te: "", s: [n.date], txt: [n.title_ar, n.category_ar].join(" ") }; });
function opn(l) { var n = (l || []).filter(function (d) { return MIGOPEN(d); }).length; return n ? (EN ? "Open opportunities: " : "الفرص المفتوحة: ") + n : ""; }  /* an organisation's open tenders, by their closing days */
var OG = (window.MIGDIR && MIGDIR.orgs || []).map(function (o) { return { u: "org-" + o[0], ti: o[1], te: o[2], s: [MIGDIR.name(o[3]), opn(o[5])], txt: [o[1], o[2], o[4], MIGDIR.name(o[3])].join(" ") }; });
function row(o) { return '<a class="r" href="' + esc(o.u) + '"><b>' + bi(o.ti, o.te) + '</b><small>' + o.s.filter(Boolean).map(function (x) { return "<span>" + esc(x) + "</span>"; }).join(" · ") + '</small></a>'; }
function group(ic, t, l, all, q) { if (!l.length) return ""; return '<section class="sg"><div class="h"><h2>' + ic + ' <span>' + t + '</span> <b class="num">' + l.length.toLocaleString("en-US") + '</b></h2>' + (all ? '<a class="btn btn-line btn-sm" href="' + all + '#q=' + encodeURIComponent(q) + '">عرض الكل ←</a>' : "") + '</div>' + l.slice(0, MAX).map(row).join("") + '</section>'; }
function run() {
  var q = $("#sQ").value.trim();
  if (MIGNRM(q).length < 2) { $("#sC").textContent = "اكتب كلمة للبحث في الجهات والمناقصات والمصانع والمنتجات والمشاريع والأخبار."; $("#sR").innerHTML = ""; return; }
  var hit = function (o) { return MIGHIT(o.txt, q); }, op = OP.filter(hit);
  op.sort(function (a, b) { return a.loc === b.loc ? (a.close < b.close ? -1 : 1) : a.loc ? -1 : 1; });
  op.forEach(function (o) { o.u = (o.cat === "r" ? "rfqs.html" : "tenders.html") + "#q=" + encodeURIComponent(q); o.s = [o.sub, o.sec, "⏳ " + o.close]; });
  var g = [["🏛️", "الجهات والشركات", OG.filter(hit), ""], ["📋", "مناقصات مفتوحة", op.filter(function (o) { return o.cat === "t"; }), "tenders.html"], ["📝", "طلبات عروض أسعار مفتوحة", op.filter(function (o) { return o.cat === "r"; }), "rfqs.html"],
    ["🏭", "مصانع", FA.filter(hit), "factories.html"], ["📦", "منتجات", PR.filter(hit), ""], ["🏗️", "مشاريع", PJ.filter(hit), ""], ["📰", "أخبار", NW.filter(hit), ""]];
  if (OG.length) g[0][3] = "directory.html";
  var n = g.reduce(function (s, x) { return s + x[2].length; }, 0);
  $("#sC").textContent = n ? n.toLocaleString("en-US") + " نتيجة" : "لا توجد نتائج لهذه الكلمة. جرّب كلمة أقصر أو مرادفاً لها.";
  $("#sR").innerHTML = g.map(function (x) { return group(x[0], x[1], x[2], x[3], q); }).join("") || '<div class="shint">' + ["كابلات", "مضخات", "أسمنت", "كاميرات"].map(function (w) { return '<a href="#q=' + encodeURIComponent(w) + '">' + w + '</a>'; }).join("") + '</div>';
}
$("#sF").addEventListener("submit", function (e) { e.preventDefault(); try { history.replaceState(null, "", "#q=" + encodeURIComponent($("#sQ").value.trim())); } catch (x) {} run(); });
var T0; $("#sQ").addEventListener("input", function () { clearTimeout(T0); T0 = setTimeout(run, 180); });
function fromHash() { var q = MIGHQ(); if (q) $("#sQ").value = q; run(); }
window.addEventListener("hashchange", fromHash); fromHash();
''')
HEROS['search'] = ('m0.jpg', 'البحث', 'ابحث في المنصة كلها', 'الجهات والمناقصات وطلبات الأسعار والمصانع والمنتجات والمشاريع والأخبار من مكان واحد.', '')
