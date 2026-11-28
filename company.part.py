# Member company profile page: company.html#<index in MIGOLDFAC> (factories & suppliers registered on the platform)
PAGES['company'] = ('ملف المصنع – صنع في الإمارات', 'factories', COMMON_CSS + '''
.cph .lgx { width: 112px; height: 112px; border-radius: 22px; background: #fff; box-shadow: 0 14px 30px -14px rgba(0,0,0,.6); display: grid; place-items: center; overflow: hidden; flex: none; border: 3px solid #fff; }
.cph .lgx i { display: block; width: 100%; height: 100%; background-size: 1000% 1000%; background-repeat: no-repeat; }
.cph .lgx b { font-size: 2.6rem; color: var(--green); }
.cph .row { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; }
.cph .chips { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
.cph .chips span { background: rgba(255,255,255,.16); color: #fff; border-radius: 999px; padding: 4px 12px; font-size: .82rem; font-weight: 700; }
.cpg { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 18px; align-items: start; }
.cpg .card2 h2 { font-size: 1.12rem; margin-bottom: 10px; }
.cpg .desc { line-height: 1.95; font-size: .98rem; }
.pgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
.pgrid .pi { border: 1px solid var(--line); border-radius: 14px; overflow: hidden; background: var(--surface); display: flex; flex-direction: column; color: var(--fg); }
.pgrid .pi .im { aspect-ratio: 1; background-size: cover; background-position: center; background-color: #fff; }
.pgrid .pi .im.sp { background-size: 1000% 1000%; background-repeat: no-repeat; }
.pgrid .pi .im.lgf { display: grid; place-items: center; background: #fff; border-bottom: 1px solid var(--line); }
.pgrid .pi .im.lgf i { display: block; width: 58%; aspect-ratio: 1; background-size: 1000% 1000%; background-repeat: no-repeat; }
.pgrid .pi b { padding: 8px 10px 10px; font-size: .84rem; line-height: 1.5; }
.cpf { display: grid; grid-template-columns: auto 1fr; gap: 8px 14px; margin: 0; font-size: .9rem; }
.cpf dt { color: var(--muted); } .cpf dd { margin: 0; font-weight: 700; }
.cpa { display: flex; flex-direction: column; gap: 8px; margin-top: 14px; }
.cpa .btn { width: 100%; justify-content: center; }
.sim { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }
.sim a { display: flex; gap: 10px; align-items: center; border: 1px solid var(--line); border-radius: 14px; padding: 10px; background: var(--surface); color: var(--fg); transition: border-color .2s ease, transform .2s ease; }
.sim a:hover { border-color: var(--green); transform: translateY(-2px); }
.sim .l { width: 52px; height: 52px; border-radius: 10px; flex: none; background-size: 1000% 1000%; background-repeat: no-repeat; background-color: #fff; border: 1px solid var(--line); display: grid; place-items: center; font-weight: 900; color: var(--green); }
.sim b { font-size: .86rem; line-height: 1.45; display: block; } .sim small { color: var(--muted); font-size: .76rem; }
.vbadge { display: inline-flex; gap: 6px; align-items: center; background: var(--green-soft, #e8f5ee); color: var(--green); border-radius: 999px; padding: 4px 12px; font-weight: 800; font-size: .82rem; }
@media (max-width: 900px) { .cpg { grid-template-columns: 1fr; } .cph .lgx { width: 84px; height: 84px; } }
''', '''
<section class="phero cph"><span class="bg" id="cpBg" style="background-image:url(img/m0.jpg)"></span><div class="wrap"><nav class="crumb"><a href="home.html">الرئيسية</a> › <a href="factories.html">دليل المصانع</a></nav>
  <div class="row"><span class="lgx" id="cpLg"><b>م</b></span><div style="min-width:0"><h1 id="cpT" style="margin:0">ملف المصنع</h1><div class="chips" id="cpC"></div></div></div>
</div></section>
<main class="wrap pbody2" id="top"><div id="cpD"></div></main>
''', r'''
var F = window.MIGOLDFAC || [], id = parseInt((location.hash || "").slice(1), 10), TO_ = window.MIGOLDFAC_TO || {};
/* a removed duplicate listing (data/oldfac.js MIGOLDFAC_TO): its old company#N opens the record that was kept */
if (!F[id] && TO_[id] != null) { id = TO_[id]; try { history.replaceState(null, "", "#" + id); } catch (e) {} }
var o = F[id];
var EMN = { AUH: "أبوظبي", DXB: "دبي", SHJ: "الشارقة", AJM: "عجمان", UAQ: "أم القيوين", RAK: "رأس الخيمة", FUJ: "الفجيرة" };
var COVER = [["الغذائية", "m2"], ["الأغذية", "m2"], ["مواد البناء", "m3"], ["الأسمنت", "m3"], ["الحديد", "m4"], ["الألمنيوم", "m4"], ["المعادن", "m4"], ["البتروكيماويات", "m1"], ["الكيماويات", "m1"], ["النفط", "m1"], ["الأدوية", "e1"], ["الطبية", "e1"], ["الكهرباء", "e2"], ["التكييف", "e2"], ["الإلكترونيات", "e2"], ["البلاستيك", "m3"], ["الأثاث", "m0"], ["الزجاج", "m0"]];
function cover(s) { for (var i = 0; i < COVER.length; i++) if ((s || "").indexOf(COVER[i][0]) > -1) return COVER[i][1]; return "e3"; }
function pos(c) { return (c % 10) * 100 / 9 + "% " + Math.floor(c / 10) * 100 / 9 + "%"; }
function lgStyle(x) { return x[5] >= 0 ? "background-image:url(img/old/lg" + x[5] + ".jpg);background-position:" + pos(x[6]) : ""; }
function esc(t) { return String(t || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
if (!o) { $("#cpD").innerHTML = '<div class="card2">لم يُعثر على المنشأة. <a href="factories.html">ارجع إلى دليل المصانع ←</a></div>'; }
else {
  var em = EMN[o[10]] || "", city = o[2] || "الإمارات العربية المتحدة";
  document.title = o[0] + " – دليل المصانع | صنع في الإمارات";
  $("#cpT").textContent = o[0];
  $("#cpBg").style.backgroundImage = "url(img/" + cover(o[1]) + ".jpg)";
  $("#cpLg").innerHTML = o[5] >= 0 ? '<i role="img" aria-label="شعار ' + esc(o[0]) + '" style="' + lgStyle(o) + '"></i>' : '<b>' + esc(o[0].replace(/^(مصنع|شركة|الشركة|مؤسسة)\s+/, "").charAt(0)) + '</b>';
  $("#cpC").innerHTML = '<span>🏷️ ' + esc(o[1]) + '</span><span>' + (o[3] === "مصنع" ? "🏭 مصنع" : "🏢 " + esc(o[3])) + '</span><span>📍 ' + esc(em || city) + '</span><span>✓ عضو في منصة صنع في الإمارات</span>';
  /* product photos: match the member's product names with the platform's product listings */
  var PIMG = {}; (window.MIGOLDP || []).forEach(function (p) { if (p[3] >= 0 && !PIMG[p[0]]) PIMG[p[0]] = p; });
  var own = (window.MIGOLDP || []).map(function (p, i) { return [p, i]; }).filter(function (a) { return window.MIGP2F && MIGP2F[a[1]] && MIGP2F[a[1]] === o[7] && a[0][3] >= 0; });
  var prods = own.length ? own.map(function (a) { return [a[0][0], a[0]]; }) : (o[9] || []).map(function (n) { var p = PIMG[n], k; if (!p) for (k in PIMG) { if (k.indexOf(n) > -1 || n.indexOf(k) > -1) { p = PIMG[k]; break; } } return [n, p]; });
  var cv = cover(o[1]);
  var pHtml = prods.length ? '<div class="pgrid">' + prods.map(function (x) { var p = x[1]; return '<a class="pi" href="market.html" data-q="' + esc(x[0]) + '"><span class="im' + (p ? ' sp" style="background-image:url(img/old/pr' + p[3] + '.jpg);background-position:' + pos(p[4]) + '"' : o[5] >= 0 ? ' lgf"><i style="' + lgStyle(o) + '"></i' : '" style="background-image:url(img/' + cv + '.jpg)"') + '></span><b>' + esc(x[0]) + '</b></a>'; }).join("") + '</div>' : '<p class="muted">تُضاف منتجات المنشأة من لوحة المصنع.</p>';
  var sim = F.map(function (x, i) { return [x, i]; }).filter(function (a) { return a[1] !== id && a[0][1] === o[1]; }).sort(function (a, b) { return (b[0][5] >= 0) - (a[0][5] >= 0); }).slice(0, 8);
  var sHtml = sim.length ? '<div class="sim">' + sim.map(function (a) { var x = a[0]; return '<a href="company.html#' + a[1] + '"><span class="l" style="' + lgStyle(x) + '">' + (x[5] >= 0 ? "" : esc(x[0].charAt(0))) + '</span><span style="min-width:0"><b>' + esc(x[0]) + '</b><small>' + esc(EMN[x[10]] || x[2]) + '</small></span></a>'; }).join("") + '</div>' : '';
  $("#cpD").innerHTML = '<div class="cpg"><div style="display:flex;flex-direction:column;gap:16px;min-width:0">'
    + '<div class="card2"><h2>عن المنشأة</h2><p class="desc">' + esc(o[8] || "منشأة مسجّلة في منصة صنع في الإمارات.") + '</p></div>'
    + '<div class="card2"><h2>المنتجات والخدمات</h2>' + pHtml + '</div>'
    + (sHtml ? '<div class="card2"><h2>منشآت في نفس القطاع</h2>' + sHtml + '</div>' : '')
    + '</div><aside style="display:flex;flex-direction:column;gap:14px">'
    + '<div class="card2"><span class="vbadge">✓ عضو مسجّل</span><dl class="cpf" style="margin-top:12px"><dt>القطاع</dt><dd>' + esc(o[1]) + '</dd><dt>النوع</dt><dd>' + esc(o[3]) + '</dd><dt>الموقع</dt><dd>' + esc(city) + '</dd>' + (em ? '<dt>الإمارة</dt><dd>' + em + '</dd>' : '') + '<dt>المنتجات</dt><dd>' + (o[9] || []).length + '</dd></dl>'
    + '<div class="cpa"><a class="btn btn-green" href="contact.html#rfq-form" id="cpRfq">📝 اطلب عرض سعر من المنشأة</a>' + (o[7] && !(window.MIGOWN && MIGOWN(o[7])) ? '<a class="btn btn-line" href="' + esc(o[7]) + '" target="_blank" rel="noopener">الصفحة على موقع المنصة ↗</a>' : '') + '<button class="btn btn-line" type="button" id="cpShare">🔗 نسخ رابط الملف</button></div></div>'
    + '<div class="card2"><h2>هل هذه منشأتك؟</h2><p class="muted" style="font-size:.88rem">ادخل إلى لوحة المصنع لتحديث البيانات وإضافة المنتجات والشهادات والصور.</p><a class="btn btn-gold" style="width:100%;justify-content:center;margin-top:8px" href="dashboard.html">دخول المصانع</a></div>'
    + '</aside></div>';
  $("#cpRfq").addEventListener("click", function () { try { sessionStorage.setItem("mig-rfq-to", o[0]); } catch (x) {} });
  $("#cpShare").addEventListener("click", function () { var u = location.href; try { navigator.clipboard.writeText(u); } catch (x) {} this.textContent = "✓ تم نسخ الرابط"; });
  document.addEventListener("click", function (e) { var a = e.target.closest(".pi[data-q]"); if (a) try { sessionStorage.setItem("mig-mq", a.dataset.q); } catch (x) {} });
  window.__seoDone = 1; setTimeout(function () { if (window.MIGSEO) MIGSEO(document.title, (o[8] || o[0]).slice(0, 155), { "@context": "https://schema.org", "@type": "Organization", name: o[0], address: { "@type": "PostalAddress", addressLocality: city, addressCountry: "AE" } }); }, 0);
}
window.addEventListener("hashchange", function () { location.reload(); window.scrollTo(0, 0); });
''')
