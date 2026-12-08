# -*- coding: utf-8 -*-
# «فروع المصانع الخليجية» / "GCC Factory Branches" (owner 2026-12-08, the same section as on Made in UAE, unified across the Gulf): companies
# in KUWAIT that are the trading / distribution / sales-office / branch / retail arm in Kuwait of a manufacturer whose factory is in another
# GCC country (Saudi Arabia, the UAE, Qatar, Oman, Bahrain). They do NOT manufacture in Kuwait and did NOT register on the platform: every card carries the site's public-source label
# («بيانات من مصادر عامة – غير مسجّل في المنصة») and its source pages. Data: data/gccbranches.js MIGGCC (one row per Kuwait entity, each with
# `sources`; official_tel / official_email only as the company's own site publishes them, the same rule as data/factories.js).
# The page (gcc-branches.html) is written here at build time in Arabic and English (two blocks; data/i18n.js shows the visitor's
# language), with a filter by parent country and sector; the factory directory (factories.html#gcc-branches) shows a highlighted band
# that links to it. A row that is the same company as a directory row carries `dir` ({"m": <oldfac row>} or {"x": <factories slug>}):
# its card links that profile instead of being listed twice.
import json as _gjson, html as _gh

def _gload():
    s = open(B + 'data/gccbranches.js', encoding='utf-8').read()
    i = s.index('window.MIGGCC=') + len('window.MIGGCC=')
    return [r for r in _gjson.JSONDecoder().raw_decode(s[i:])[0] if r and r.get('slug')]
GCC_ROWS = _gload()
_ge = lambda t: _gh.escape(str(t if t is not None else ''), quote=True)
GCC_COUNTRY = {  # code: (Arabic, English, flag svg)
    'SA': ('السعودية', 'Saudi Arabia', '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#006C35"/><path d="M8 8.2h14M9 12.6h11.5" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/><path d="M20.5 12.6l2 0" stroke="#fff" stroke-width="1.6"/></svg>'),
    'AE': ('الإمارات', 'UAE', '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#fff"/><rect width="30" height="6.67" fill="#00732F"/><rect y="13.33" width="30" height="6.67" fill="#000"/><rect width="8" height="20" fill="#FF0000"/></svg>'),
    'QA': ('قطر', 'Qatar', '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#8A1538"/><path d="M0 0h9l3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11 3 1.11-3 1.11H0z" fill="#fff"/></svg>'),
    'OM': ('عُمان', 'Oman', '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#DB161B"/><rect x="8" width="22" height="6.67" fill="#fff"/><rect x="8" y="13.33" width="22" height="6.67" fill="#008000"/></svg>'),
    'BH': ('البحرين', 'Bahrain', '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#CE1126"/><path d="M0 0h7l3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1 3 1-3 1H0z" fill="#fff"/></svg>'),
}
GCC_ROLE = {  # role: (Arabic, English)
    'branch': ('فرع / مكتب للشركة الأم', 'Branch / office of the parent'),
    'sales_office': ('مكتب مبيعات', 'Sales office'),
    'trading': ('شركة تجارية تابعة', 'Trading subsidiary'),
    'distributor': ('موزّع معتمد', 'Appointed distributor'),
    'agent': ('وكيل معتمد', 'Appointed agent'),
    'franchise': ('امتياز تجاري', 'Franchise'),
    'retail': ('متاجر ومعارض', 'Stores and showrooms'),
}
GCC_LABEL = ('بيانات من مصادر عامة – غير مسجّل في المنصة', 'Public-source data – not registered on the platform')
_GPEM = {'CAP': ('العاصمة', 'Capital'), 'HAW': ('حولي', 'Hawalli'), 'FAR': ('الفروانية', 'Farwaniya'), 'AHM': ('الأحمدي', 'Ahmadi'), 'JAH': ('الجهراء', 'Jahra'), 'MUB': ('مبارك الكبير', 'Mubarak Al-Kabeer')}
GCC_ORDER = ['SA', 'AE', 'QA', 'OM', 'BH']

def gcc_key(r): return 'company-gcc-' + re.sub(r'[^a-z0-9-]+', '-', r['slug'].lower()).strip('-')

def _gcc_block(L):
    EN = L == 'en'
    T = (lambda a, e: e) if EN else (lambda a, e: a)
    rows = sorted(GCC_ROWS, key=lambda r: (GCC_ORDER.index(r['parent_country']) if r['parent_country'] in GCC_COUNTRY else 9, r['name_en'].lower()))
    countries = [c for c in GCC_ORDER if any(r['parent_country'] == c for r in rows)]
    sectors = []
    for r in rows:
        s = r['sector_en' if EN else 'sector_ar']
        if s not in sectors: sectors.append(s)
    nc = lambda c: sum(1 for r in rows if r['parent_country'] == c)
    chips = '<button type="button" class="on" data-c="">%s <b>%d</b></button>' % (T('كل الدول', 'All countries'), len(rows)) + ''.join(
        '<button type="button" data-c="%s"><i class="gflag">%s</i>%s <b>%d</b></button>' % (c, GCC_COUNTRY[c][2], _ge(GCC_COUNTRY[c][1 if EN else 0]), nc(c)) for c in countries)
    sel = '<select data-s aria-label="%s"><option value="">%s</option>%s</select>' % (T('القطاع', 'Sector'), T('كل القطاعات', 'All sectors'), ''.join('<option>%s</option>' % _ge(s) for s in sectors))
    cards = ''
    for r in rows:
        c = r['parent_country']; cn = GCC_COUNTRY.get(c, ('', '', ''))
        role = GCC_ROLE.get(r.get('role'), GCC_ROLE['branch'])
        nm = r['name_en' if EN else 'name_ar']; par = r['parent_en' if EN else 'parent_ar']
        city = r['city_en' if EN else 'city_ar']; fac = r['factory_en' if EN else 'factory_ar']
        sec = r['sector_en' if EN else 'sector_ar']; desc = r.get('desc_en' if EN else 'desc_ar') or ''
        prods = r.get('products_en' if EN else 'products_ar') or []
        web = ('https://' + re.sub(r'^https?://', '', r['website'])) if r.get('website') else ''
        facts = '<dt>%s</dt><dd>%s</dd>' % (T('الشركة الأم', 'Parent manufacturer'), _ge(par))
        facts += '<dt>%s</dt><dd>%s</dd>' % (T('موقع المصنع', 'Factory location'), _ge(fac))
        facts += '<dt>%s</dt><dd>%s</dd>' % (T('في الكويت', 'In Kuwait'), _ge(city))
        if r.get('address_ar'): facts += '<dt>%s</dt><dd>%s</dd>' % (T('العنوان', 'Address'), _ge(r['address_en' if EN else 'address_ar']))
        oc = ''
        if r.get('official_tel'): oc += '<a href="tel:%s" dir="ltr">☎ %s</a>' % (_ge(re.sub(r'[^\d+]', '', r['official_tel'])), _ge(r['official_tel']))
        if r.get('official_email'): oc += '<a href="mailto:%s" dir="ltr">✉ %s</a>' % (_ge(r['official_email']), _ge(r['official_email']))
        if web: oc += '<a href="%s" target="_blank" rel="nofollow noopener" dir="ltr">🌐 %s</a>' % (_ge(web), _ge(re.sub(r'^https?://(www\.)?', '', r['website']).rstrip('/')))
        srcs = [u for u in (r.get('sources') or []) if re.match(r'^https?://', u)]
        src = '<details class="gsrc"><summary>%s (%d)</summary><ul>%s</ul></details>' % (T('المصادر', 'Sources'), len(srcs), ''.join(
            '<li><a href="%s" target="_blank" rel="nofollow noopener" dir="ltr">%s</a></li>' % (_ge(u), _ge(re.sub(r'^https?://(www\.)?', '', u)[:70])) for u in srcs)) if srcs else ''
        dirl = ''
        if r.get('dir'):
            k, v = list(r['dir'].items())[0]
            dirl = '<a class="gdir" data-pk="%s" data-pv="%s" href="%s">📇 %s</a>' % (_ge(k), _ge(v), _ge('company.html#' + (('x-' + str(v)) if k == 'x' else str(v))), T('هذه الشركة مدرجة أيضاً في دليل المصانع: افتح ملفها', 'This company is also listed in the factory directory: open its profile'))
        cards += ('<article class="gcard" data-c="%s" data-s="%s" id="g-%s"><div class="gtop"><span class="gbadge"><i class="gflag">%s</i>%s</span><span class="grole">%s</span></div>'
                  '<h3><a href="%s">%s</a></h3><p class="gsec">🏷️ %s</p><p class="gdesc">%s</p><dl class="gfacts">%s</dl>%s%s%s%s<p class="glabel">%s</p></article>') % (
            _ge(c), _ge(sec), _ge(r['slug']), cn[2], _ge(T('فرع لمصنع خليجي · ', 'Branch of a GCC factory · ') + cn[1 if EN else 0]), _ge(T(*role)),
            _ge(gcc_key(r)), _ge(nm), _ge(sec), _ge(desc), facts,
            ('<div class="gprods">%s</div>' % ''.join('<span>%s</span>' % _ge(p) for p in prods)) if prods else '',
            ('<div class="goc">%s</div>' % oc) if oc else '', dirl + '<a class="gprof" href="%s">%s</a>' % (_ge(gcc_key(r)), T('📄 ملف الشركة', '📄 Company profile')), src, _ge(T(*GCC_LABEL)))
    hero = ('<section class="phero ghero"><span class="bg" style="background-image:url(img/m0.jpg)"></span><div class="wrap"><nav class="crumb"><a href="home.html">%s</a> › <a href="factories.html">%s</a> › %s</nav>'
            '<span class="gkick">%s</span><h1>%s</h1><p>%s</p><div class="gstats"><span><b>%d</b> %s</span><span><b>%d</b> %s</span><span><b>%d</b> %s</span></div></div></section>') % (
        T('الرئيسية', 'Home'), T('دليل المصانع', 'Factory directory'), T('فروع المصانع الخليجية', 'GCC Factory Branches'),
        T('قسم مميّز في دليل المصانع', 'A highlighted section of the factory directory'), T('فروع المصانع الخليجية', 'GCC Factory Branches'),
        T('جهات في دولة الكويت هي الذراع التجارية أو الموزّع أو الوكيل أو الفرع أو المتاجر لمصانع تقع في دول الخليج الأخرى (السعودية والإمارات وقطر وعُمان والبحرين)، من مصادر عامة.',
          'Entities in Kuwait that are the trading arm, distributor, agent, branch or stores of factories located in the other GCC countries (Saudi Arabia, the UAE, Qatar, Oman and Bahrain), from public sources.'),
        len(rows), T('جهة في الكويت', 'entities in Kuwait'), len(countries), T('دول المصانع الأم', 'parent countries'), len(sectors), T('قطاعات', 'sectors'))
    note = ('<div class="gnote"><b>%s</b> %s</div>') % (T('من مصادر عامة:', 'From public sources:'), T(
        'هذه الجهات لم تسجّل في المنصة وليست أعضاء فيها. جمعنا بياناتها من مواقع الشركات الأم والتقارير السنوية والبيانات الصحفية وأدلة المجمعات التجارية، ولكل بطاقة مصادرها. المصنع نفسه خارج الكويت؛ والجهة في الكويت فرع أو وكيل أو موزّع أو متجر لمنتجاته.',
        'These entities have not registered on the platform and are not members. Their details come from the parent companies\' websites, annual reports, press releases and shopping-mall directories; every card lists its sources. The factory itself is outside Kuwait; the entity in Kuwait is a branch, agent, distributor or store of its products.'))
    cta = ('<div class="gcta"><div><h2>%s</h2><p>%s</p></div><div class="gcta-b"><a class="btn btn-gold" href="register.html" rel="nofollow">%s</a><a class="btn btn-line" href="contact.html#rfq-form">%s</a></div></div>') % (
        T('شركتك فرع أو وكيل لمصنع خليجي في الكويت؟', 'Is your company the Kuwait arm of a GCC factory?'),
        T('سجّل شركتك في المنصة لتظهر بملف كامل ومنتجاتك، وتصلك طلبات الأسعار والفرص.', 'Register your company on the platform to show a full profile and your products, and to receive requests for quotation and opportunities.'),
        T('سجّل شركتك', 'Register your company'), T('📝 اطلب عرض سعر عبر المنصة', '📝 Request a quote through the platform'))
    main = ('<main class="wrap pbody2" id="top">%s<div class="gtools" role="group" aria-label="%s"><div class="gchips">%s</div>%s</div><p class="gcnt muted" aria-live="polite"></p>'
            '<div class="ggrid">%s</div>%s</main>') % (note, T('تصفية', 'Filter'), chips, sel, cards, cta)
    return '<div data-l="%s" class="gblk"%s>%s%s</div>' % (L, ' hidden translate="no"' if EN else '', hero, main)

GCC_CSS = '''
.ghero .wrap { padding-block: 40px 34px; }
.ghero .gkick { align-self: flex-start; background: var(--gold); color: #fff; border-radius: 999px; padding: 3px 12px; font-size: .78rem; font-weight: 800; }
.ghero p { max-width: 54em; }
.gstats { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
.gstats span { background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); border-radius: 12px; padding: 6px 12px; font-size: .86rem; }
.gstats b { font-size: 1.15rem; font-weight: 800; color: #fff; margin-inline-end: 4px; }
.gnote { background: #FFF8E6; border: 1px solid #F1D9A0; border-inline-start: 4px solid var(--gold); border-radius: 14px; padding: 12px 14px; font-size: .88rem; line-height: 1.7; color: #5C4310; }
[data-theme="dark"] .gnote { background: rgba(198,150,52,.12); color: var(--fg); border-color: rgba(198,150,52,.4); }
.gtools { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }
.gchips { display: flex; flex-wrap: wrap; gap: 6px; }
.gchips button { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--line); background: var(--surface); color: var(--fg); border-radius: 999px; padding: 6px 12px; font: inherit; font-size: .86rem; font-weight: 700; cursor: pointer; }
.gchips button b { background: var(--sunken); border-radius: 999px; padding: 0 7px; font-size: .76rem; }
.gchips button.on { background: var(--green); border-color: var(--green); color: #fff; } .gchips button.on b { background: rgba(255,255,255,.22); }
.gtools select { border: 1px solid var(--line); border-radius: 10px; padding: 8px 10px; font: inherit; background: var(--surface); color: var(--fg); max-width: 100%; }
.gflag { display: inline-flex; width: 21px; height: 14px; border-radius: 2px; overflow: hidden; box-shadow: 0 0 0 1px rgba(0,0,0,.12); flex: none; }
.gflag svg { width: 100%; height: 100%; display: block; }
.ggrid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.gcard { background: var(--surface); border: 1px solid var(--line); border-top: 4px solid var(--gold); border-radius: 16px; padding: 14px; display: flex; flex-direction: column; gap: 8px; min-width: 0; box-shadow: 0 10px 26px -22px rgba(0,0,0,.5); }
.gcard[hidden] { display: none; }
.gtop { display: flex; flex-wrap: wrap; gap: 6px; justify-content: space-between; align-items: center; }
.gbadge { display: inline-flex; align-items: center; gap: 6px; background: #FFF4DB; color: #7A5410; border-radius: 999px; padding: 3px 10px 3px 8px; font-size: .76rem; font-weight: 800; }
[data-theme="dark"] .gbadge { background: rgba(198,150,52,.18); color: #F3D58E; }
.grole { background: var(--green-soft); color: var(--green); border-radius: 999px; padding: 3px 10px; font-size: .74rem; font-weight: 800; }
.gcard h3 { font-size: 1rem; font-weight: 800; line-height: 1.45; overflow-wrap: anywhere; }
.gsec { font-size: .8rem; color: var(--muted); }
.gdesc { font-size: .86rem; line-height: 1.7; }
.gfacts { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 4px 10px; margin: 0; font-size: .82rem; background: var(--sunken); border-radius: 12px; padding: 10px; }
.gfacts dt { color: var(--muted); font-weight: 700; } .gfacts dd { margin: 0; overflow-wrap: anywhere; }
.gprods { display: flex; flex-wrap: wrap; gap: 5px; } .gprods span { background: var(--sunken); border-radius: 999px; padding: 2px 9px; font-size: .74rem; }
.goc { display: flex; flex-direction: column; gap: 3px; font-size: .82rem; } .goc a { overflow-wrap: anywhere; align-self: flex-start; }
.gcard h3 a { color: var(--fg); } .gcard h3 a:hover { color: var(--green); }
.gprof { align-self: flex-start; background: var(--green); color: #fff; border-radius: 10px; padding: 6px 12px; font-size: .82rem; font-weight: 800; }
.gprof:hover { color: #fff; opacity: .92; }
.gdir { font-size: .8rem; font-weight: 800; color: var(--green); }
.gsrc { font-size: .78rem; } .gsrc summary { cursor: pointer; color: var(--muted); font-weight: 700; }
.gsrc ul { margin: 4px 0 0; padding-inline-start: 18px; display: flex; flex-direction: column; gap: 2px; } .gsrc a { overflow-wrap: anywhere; }
.glabel { margin-top: auto; align-self: flex-start; background: var(--sunken); color: var(--muted); border-radius: 999px; padding: 3px 10px; font-size: .72rem; font-weight: 700; }
.gcta { display: flex; flex-wrap: wrap; gap: 14px; justify-content: space-between; align-items: center; background: linear-gradient(135deg, var(--green-deep), var(--green)); color: #fff; border-radius: 18px; padding: 20px; }
.gcta h2 { font-size: 1.15rem; font-weight: 800; } .gcta p { opacity: .9; font-size: .9rem; } .gcta-b { display: flex; flex-wrap: wrap; gap: 8px; }
.gcta .btn-line { background: rgba(255,255,255,.12); color: #fff; border-color: rgba(255,255,255,.4); }
@media (max-width: 1000px) { .ggrid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) { .ggrid { grid-template-columns: 1fr; } .gtools select { width: 100%; } .gcta-b, .gcta-b .btn { width: 100%; justify-content: center; } }
'''
# language blocks + the filter (ES5: it runs in every visitor's browser)
GCC_JS = '''
var EN = window.MIGLANG === "en";
$$(".gblk").forEach(function (b) { b.hidden = b.getAttribute("data-l") !== (EN ? "en" : "ar"); });
$$("a.gdir").forEach(function (a) { if (window.MIGPROF) a.href = MIGPROF(a.getAttribute("data-pk"), a.getAttribute("data-pv")); });
$$(".gblk").forEach(function (b) {
  var c = "", sel = b.querySelector("select[data-s]"), cnt = b.querySelector(".gcnt"), en = b.getAttribute("data-l") === "en";
  function show() {
    var s = sel ? sel.value : "", n = 0;
    Array.prototype.forEach.call(b.querySelectorAll(".gcard"), function (g) { var ok = (!c || g.getAttribute("data-c") === c) && (!s || g.getAttribute("data-s") === s); g.hidden = !ok; if (ok) n++; });
    if (cnt) cnt.textContent = en ? n + " shown" : "المعروض: " + n;
  }
  Array.prototype.forEach.call(b.querySelectorAll(".gchips button"), function (x) { x.addEventListener("click", function () {
    c = x.getAttribute("data-c") || ""; Array.prototype.forEach.call(b.querySelectorAll(".gchips button"), function (y) { y.className = y === x ? "on" : ""; }); show(); }); });
  if (sel) sel.addEventListener("change", show);
  show();
});
if (/^#g-/.test(location.hash)) { var g = document.getElementById(location.hash.slice(1)); if (g && g.scrollIntoView) g.scrollIntoView(); }
'''
PAGES['gcc-branches'] = ('فروع المصانع الخليجية في الكويت – صنع في الكويت', 'factories', COMMON_CSS + GCC_CSS, _gcc_block('ar') + _gcc_block('en'), GCC_JS)

# the highlighted band on the factory directory (factories.html#gcc-branches)
_GCC_FLAGS = ''.join('<i class="gflag">%s</i>' % GCC_COUNTRY[c][2] for c in GCC_ORDER if any(r['parent_country'] == c for r in GCC_ROWS))
GCC_BAND = ('<a class="gband" id="gcc-branches" href="gcc-branches.html"><span class="gb-k">قسم مميّز</span><span class="gb-t"><b>فروع المصانع الخليجية</b>'
            '<span>جهات في الكويت هي الذراع التجارية أو الوكيل أو الموزّع أو الفرع لمصانع في السعودية والإمارات وقطر وعُمان والبحرين، من مصادر عامة.</span></span>'
            '<span class="gb-f">' + _GCC_FLAGS + '</span><span class="gb-go">تصفّح القسم ←</span></a>')
GCC_BAND_CSS = '''
.gband { display: flex; align-items: center; gap: 12px 16px; flex-wrap: wrap; background: linear-gradient(135deg, #0A2416, #0F4A2B); color: #fff; border-radius: 18px; padding: 16px 18px; border: 1px solid rgba(198,150,52,.55); box-shadow: 0 16px 34px -24px rgba(0,0,0,.6); scroll-margin-top: 120px; transition: transform .2s ease; }
.gband:hover { transform: translateY(-2px); color: #fff; }
.gb-k { background: var(--gold); color: #fff; border-radius: 999px; padding: 3px 11px; font-size: .74rem; font-weight: 800; flex: none; }
.gb-t { display: flex; flex-direction: column; gap: 2px; flex: 1 1 300px; min-width: 0; } .gb-t b { font-size: 1.08rem; } .gb-t span { font-size: .84rem; opacity: .88; line-height: 1.6; }
.gb-f { display: flex; gap: 5px; } .gb-f .gflag { width: 24px; height: 16px; display: inline-flex; border-radius: 2px; overflow: hidden; box-shadow: 0 0 0 1px rgba(255,255,255,.3); } .gb-f svg { width: 100%; height: 100%; display: block; }
.gb-go { background: #fff; color: #0A2416; border-radius: 10px; padding: 7px 14px; font-weight: 800; font-size: .86rem; flex: none; }
@media (max-width: 640px) { .gb-go { width: 100%; text-align: center; } }
'''
_t = PAGES['factories']
PAGES['factories'] = (_t[0], _t[1], _t[2] + GCC_BAND_CSS, _t[3].replace('<div class="tools2">', GCC_BAND + '\n  <div class="tools2">', 1), _t[4])
if GCC_BAND not in PAGES['factories'][3]: raise SystemExit('gccbranches.part.py: the factory directory has no tools bar to put the band before')

# SEO: its own description, English title and an ItemList of the Kuwait entities (official values only); seo.part.py reads PAGE_SEO
PAGE_SEO = globals().get('PAGE_SEO') or {}
_gurl = 'https://www.madeinkuwaitgate.com/gcc-branches'
PAGE_SEO['gcc-branches'] = {
    "desc": 'فروع المصانع الخليجية في الكويت: وكلاء وموزّعون وفروع ومتاجر في دولة الكويت لمصانع تقع في السعودية والإمارات وقطر وعُمان والبحرين، مع الشركة الأم وموقع المصنع والمنتجات ومصادر عامة لكل جهة.',
    "kw": 'فروع المصانع الخليجية, وكلاء في الكويت, موزعون في الكويت, شركات سعودية في الكويت, مصانع خليجية, GCC factory branches Kuwait',
    "parents": [('دليل المصانع', 'factories.html')],
    "ld": [{"@type": "ItemList", "@id": _gurl + "#list", "name": "GCC Factory Branches in Kuwait", "numberOfItems": len(GCC_ROWS),
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Organization", "name": r['name_en'], "alternateName": r['name_ar'],
                                 "address": {"@type": "PostalAddress", "addressCountry": "KW", **({"addressRegion": _GPEM[r['region_code']][1]} if r.get('region_code') in _GPEM else {})},
                                 "parentOrganization": {"@type": "Organization", "name": r['parent_en'], "address": {"@type": "PostalAddress", "addressCountry": r['parent_country']}}}}
                                for i, r in enumerate(GCC_ROWS)]}],
    "main": _gurl + "#list", "en": True,
    "t_en": 'GCC Factory Branches in Kuwait – Made in Kuwait Gate',
    "d_en": 'GCC factory branches in Kuwait: agents, distributors, branches and stores in Kuwait of factories located in Saudi Arabia, the UAE, Qatar, Oman and Bahrain, with the parent company, factory location, products and public sources for each.',
    "src": ['data/gccbranches.js', 'gccbranches.part.py'],
}

# ---- one static page per Kuwait entity, like the directory's company pages (profiles.part.py): company-gcc-<slug>, Arabic + English blocks,
# Organization JSON-LD with official values only (parentOrganization = the GCC manufacturer), in the sitemap (PROFILE_KEYS). Called by site.py
# after build_profiles (it needs pages['company']'s styles, page(), PURL and fill_counts).

def build_gcc_profiles(OUT):
    css = pages['company'][2] + GCC_CSS + '''
.cph .lgx .gflag { width: 84px; height: 56px; border-radius: 6px; } .cph .lgx { background: #fff; }
.gpchips { display: flex; flex-wrap: wrap; gap: 6px; } .gpchips span { background: var(--sunken); border-radius: 999px; padding: 4px 11px; font-size: .84rem; }
.plinks { display: flex; flex-wrap: wrap; gap: 8px; } .plinks a { background: var(--green-soft); color: var(--green); border-radius: 999px; padding: 5px 12px; font-weight: 700; font-size: .84rem; }
'''
    js = ('<script>(function(){if(window.MIGLANG!=="en")return;var a=document.querySelectorAll("[data-l]");for(var i=0;i<a.length;i++)a[i].hidden=a[i].getAttribute("data-l")!=="en";})();'
          '(function(){var a=document.querySelectorAll("a.gdir");for(var i=0;i<a.length;i++)if(window.MIGPROF)a[i].href=MIGPROF(a[i].getAttribute("data-pk"),a[i].getAttribute("data-pv"));'
          'document.addEventListener("click",function(e){var x=e.target&&e.target.closest?e.target.closest("[data-rfq]"):null;if(!x)return;try{sessionStorage.setItem("mig-rfq-to",x.getAttribute("data-rfq"))}catch(y){}})})();</script>')
    n = 0
    for r in GCC_ROWS:
        key = gcc_key(r); url = PURL(key)
        cn = GCC_COUNTRY.get(r['parent_country'], ('', '', ''))
        def block(L):
            EN = L == 'en'
            T = (lambda a, e: e) if EN else (lambda a, e: a)
            g = lambda k: r.get(k + ('_en' if EN else '_ar')) or ''
            nm = r['name_en' if EN else 'name_ar']; role = T(*GCC_ROLE.get(r.get('role'), GCC_ROLE['branch']))
            web = ('https://' + re.sub(r'^https?://', '', r['website'])) if r.get('website') else ''
            pweb = r.get('parent_website') or ''
            facts = '<dt>%s</dt><dd>%s</dd>' % (T('دور الجهة في الكويت', 'Role in Kuwait'), _ge(role))
            facts += '<dt>%s</dt><dd>%s</dd>' % (T('الموقع في الكويت', 'Location in Kuwait'), _ge(g('city')))
            if r.get('address_ar'): facts += '<dt>%s</dt><dd>%s</dd>' % (T('العنوان', 'Address'), _ge(g('address')))
            if r.get('founded'): facts += '<dt>%s</dt><dd>%s</dd>' % (T('سنة التأسيس في الكويت', 'Founded in Kuwait'), _ge(r['founded']))
            facts += '<dt>%s</dt><dd>%s</dd>' % (T('القطاع', 'Sector'), _ge(g('sector')))
            par = '<dl class="cpf"><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd><i class="gflag">%s</i> %s</dd><dt>%s</dt><dd>%s</dd>%s</dl>' % (
                T('الشركة الأم', 'Parent manufacturer'), _ge(g('parent')), T('دولة المصنع', 'Factory country'), cn[2], _ge(cn[1 if EN else 0]),
                T('موقع المصنع', 'Factory location'), _ge(g('factory')),
                ('<dt>%s</dt><dd><a href="%s" target="_blank" rel="nofollow noopener" dir="ltr" style="word-break:break-all">%s</a></dd>' % (T('موقع الشركة الأم', 'Parent website'), _ge(pweb), _ge(re.sub(r'^https?://(www\.)?', '', pweb).rstrip('/')))) if pweb else '')
            prods = r.get('products_en' if EN else 'products_ar') or []
            oc = ''
            if r.get('official_tel'): oc += '<dt>%s</dt><dd><a href="tel:%s" dir="ltr">%s</a></dd>' % (T('الهاتف', 'Phone'), _ge(re.sub(r'[^\d+]', '', r['official_tel'])), _ge(r['official_tel']))
            if r.get('official_email'): oc += '<dt>%s</dt><dd><a href="mailto:%s" dir="ltr">%s</a></dd>' % (T('البريد', 'E-mail'), _ge(r['official_email']), _ge(r['official_email']))
            if web: oc += '<dt>%s</dt><dd><a href="%s" target="_blank" rel="nofollow noopener" dir="ltr" style="word-break:break-all">%s</a></dd>' % (T('الموقع', 'Website'), _ge(web), _ge(re.sub(r'^https?://(www\.)?', '', r['website']).rstrip('/')))
            side = '<div class="card2"><h2>%s</h2>%s</div>' % (T('بيانات التواصل الرسمية', 'Official contact details'),
                    ('<dl class="cpf">%s</dl><p class="muted" style="font-size:.78rem;margin-top:8px">%s</p>' % (oc, T('كما تنشرها الشركة على موقعها الرسمي (هاتف المقسم والبريد العام للشركة فقط).', 'As the company publishes them on its official website (switchboard and general company e-mail only).'))) if oc else
                    '<p class="muted" style="font-size:.88rem">%s</p>' % T('لم نجد بيانات تواصل رسمية منشورة نستطيع تأكيدها. تواصل عبر المنصة.', 'No published official contact details we could confirm. Contact through the platform.'))
            srcs = [u for u in (r.get('sources') or []) if re.match(r'^https?://', u)]
            side += '<div class="card2"><h2>%s</h2><p class="muted" style="font-size:.82rem;margin-bottom:6px">%s</p><ul style="margin:0;padding-inline-start:18px;display:flex;flex-direction:column;gap:4px;font-size:.84rem">%s</ul></div>' % (
                T('المصادر', 'Sources'), T('كل معلومة في هذا الملف من هذه الصفحات العامة.', 'Every item on this profile comes from these public pages.'),
                ''.join('<li><a href="%s" target="_blank" rel="nofollow noopener" dir="ltr" style="word-break:break-all">%s</a></li>' % (_ge(u), _ge(re.sub(r'^https?://(www\.)?', '', u).rstrip('/'))) for u in srcs))
            side += ('<div class="card2"><span class="vbadge" style="background:var(--sunken);color:var(--muted)">%s</span><div class="cpa"><a class="btn btn-green" href="contact.html#rfq-form" data-rfq="%s">📝 %s</a></div></div>'
                     % (T(*GCC_LABEL), _ge(r['name_ar']), T('اطلب عرض سعر عبر المنصة', 'Request a quote through the platform')))
            claim = 'register.html?claim=%s&n=%s#form' % (_up.quote('/' + key, safe=''), _up.quote(nm[:160], safe=''))
            side += '<div class="card2"><h2>%s</h2><p class="muted" style="font-size:.88rem">%s</p><a class="btn btn-gold" style="width:100%%;justify-content:center;margin-top:8px" href="%s" rel="nofollow">%s</a></div>' % (
                T('هل هذه منشأتك؟', 'Is this your company?'),
                T('سجّل شركتك واختر باقتك وادفع الرسوم؛ يُفتح حسابك بعد الدفع، ويتحقق فريق المنصة من ملكيتك للملف، ثم تحدّث بياناتك وتضيف منتجاتك وشهاداتك وصورك حسب باقتك.', 'Register your company, choose a package and pay; your account opens after payment and the platform team verifies that the profile is yours, then you update your data and add products, certificates and photos as your package allows.'),
                _ge(claim), T('سجّل منشأتك', 'Register your company'))
            dirl = ''
            if r.get('dir'):
                k, v = list(r['dir'].items())[0]
                dirl = '<p style="margin-top:10px"><a class="gdir" data-pk="%s" data-pv="%s" href="%s">📇 %s</a></p>' % (_ge(k), _ge(v), _ge('company.html#' + (('x-' + str(v)) if k == 'x' else str(v))), T('هذه الشركة مدرجة أيضاً في دليل المصانع: افتح ملفها', 'This company is also listed in the factory directory: open its profile'))
            sim = [x for x in GCC_ROWS if x is not r and x['parent_country'] == r['parent_country']][:8]
            simh = ('<div class="card2"><h2>%s</h2><div class="sim">%s</div></div>' % (T('فروع أخرى لمصانع من ', 'Other branches of factories from ') + _ge(cn[1 if EN else 0]), ''.join(
                '<a href="%s"><span class="l">%s</span><span style="min-width:0"><b>%s</b><small>%s</small></span></a>' % (gcc_key(x), _ge(x['name_en' if EN else 'name_ar'][:1]), _ge(x['name_en' if EN else 'name_ar']), _ge(x['sector_en' if EN else 'sector_ar'])) for x in sim))) if sim else ''
            hubs = '<div class="plinks"><a href="gcc-branches.html">🏭 %s</a><a href="gcc-branches.html#g-%s">🔎 %s</a><a href="factories.html">📚 %s</a></div>' % (
                T('فروع المصانع الخليجية', 'GCC Factory Branches'), _ge(r['slug']), T('بطاقتها في القسم', 'Its card in the section'), T('دليل المصانع', 'Factory directory'))
            chips = '<span><i class="gflag" style="vertical-align:-2px">%s</i> %s</span><span>%s</span><span>📍 %s</span><span>%s</span>' % (
                cn[2], _ge(T('فرع لمصنع خليجي · ', 'Branch of a GCC factory · ') + cn[1 if EN else 0]), _ge(role), _ge(g('city')), _ge(T(*GCC_LABEL)))
            hero = ('<section class="phero cph"><span class="bg" style="background-image:url(img/m0.jpg)"></span><div class="wrap"><nav class="crumb"><a href="home.html">%s</a> › <a href="factories.html">%s</a> › <a href="gcc-branches.html">%s</a> › %s</nav>'
                    '<div class="row"><span class="lgx"><i class="gflag">%s</i></span><div style="min-width:0"><h1 style="margin:0">%s</h1><div class="chips">%s</div></div></div></div></section>') % (
                T('الرئيسية', 'Home'), T('دليل المصانع', 'Factory directory'), T('فروع المصانع الخليجية', 'GCC Factory Branches'), _ge(nm), cn[2], _ge(nm), chips)
            main = ('<main class="wrap pbody2"><div class="cpg"><div style="display:flex;flex-direction:column;gap:16px;min-width:0">'
                    '<div class="card2"><h2>%s</h2><p class="desc">%s</p>%s</div><div class="card2"><h2>%s</h2>%s</div><div class="card2"><h2>%s</h2>%s</div>'
                    '<div class="card2"><h2>%s</h2><dl class="cpf">%s</dl></div><div class="card2"><h2>%s</h2>%s</div>%s</div><aside style="display:flex;flex-direction:column;gap:14px">%s</aside></div></main>') % (
                T('عن الشركة', 'About the company'), _ge(g('desc')), dirl, T('الشركة الأم والمصنع', 'Parent manufacturer and factory'), par,
                T('المنتجات', 'Products'), ('<div class="gpchips">%s</div>' % ''.join('<span>%s</span>' % _ge(p) for p in prods)) if prods else '<span class="muted">—</span>',
                T('معلومات الجهة في الكويت', 'The entity in Kuwait'), facts, T('روابط ذات صلة', 'Related pages'), hubs, simh, side)
            return '<div data-l="%s"%s>%s%s</div>' % (L, ' hidden translate="no"' if EN else '', hero, main)
        body = block('ar') + block('en')
        org = {"@type": "Organization", "@id": url + "#org", "name": r['name_en'], "alternateName": r['name_ar'], "description": r.get('desc_en') or None,
               "url": ('https://' + re.sub(r'^https?://', '', r['website'])) if r.get('website') else url,
               "address": {"@type": "PostalAddress", "addressCountry": "KW", "addressLocality": r.get('city_en') or None, "streetAddress": r.get('address_en') or None,
                           "addressRegion": _GPEM[r['region_code']][1] if r.get('region_code') in _GPEM else None},
               "parentOrganization": {"@type": "Organization", "name": r['parent_en'], "url": r.get('parent_website') or None, "address": {"@type": "PostalAddress", "addressCountry": r['parent_country']}},
               "telephone": r.get('official_tel') or None, "email": r.get('official_email') or None, "foundingDate": r.get('founded') or None,
               "knowsAbout": (r.get('products_en') or [])[:20] or None}
        org = {a: b for a, b in org.items() if b is not None}
        org['address'] = {a: b for a, b in org['address'].items() if b is not None}
        org['parentOrganization'] = {a: b for a, b in org['parentOrganization'].items() if b is not None}
        d_ar = '%s — %s' % (r['name_ar'], r.get('desc_ar') or '')
        PAGE_SEO[key] = {"desc": d_ar[:300], "kw": ', '.join(x for x in (r['name_ar'], r['name_en'], r['parent_ar'], r['sector_ar'], 'فروع المصانع الخليجية') if x),
                         "parents": [('دليل المصانع', 'factories.html'), ('فروع المصانع الخليجية', 'gcc-branches.html')],
                         "ld": [org], "main": url + "#org", "en": True,
                         "t_en": '%s – GCC Factory Branches | Made in Kuwait Gate' % r['name_en'], "d_en": (r.get('desc_en') or '')[:300],
                         "src": ['data/gccbranches.js', 'gccbranches.part.py']}
        h = page('%s – فروع المصانع الخليجية | صنع في الكويت' % r['name_ar'], 'factories', css, body, js, main=False, key=key)
        open(OUT + key + '.html', 'w', encoding='utf-8').write(fill_counts(h, key))
        PROFILE_KEYS.append(key); n += 1
    print('gcc-branches: %d Kuwait entities of GCC factories, %d profile pages' % (len(GCC_ROWS), n))
