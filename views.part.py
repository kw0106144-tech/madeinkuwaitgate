# The tenders by kind and by sector, the projects by stage and the procurement news, each on its own page and address (khaled 2026-12-22:
# «نزلهم في القطاعات», every list its own page; master list group 16). Same lists as tenders.html / projects.html / news.html, filtered:
# nothing is typed here. A page exists once the data holds at least VIEW_MIN of its kind, and is offered while some are open.
import json as _vj
VIEW_MIN = 2
_IND = ['المعدات الصناعية', 'الصمامات وقطع غيارها', 'أجهزة القياس والتحكم', 'الأنابيب', 'الأنابيب والتجهيزات', 'الأنابيب والمواسير', 'الأنابيب والوصلات', 'المضخات وقطع غيارها', 'المرشحات ومعدات الفصل', 'المبادلات والسخانات الحرارية',
        'الضواغط وقطع غيارها', 'مواد الحشو والإحكام', 'مواد الختم الرصاصي والأسلاك', 'المسامير والمثبتات', 'السخانات والأفران الصناعية', 'التوربينات وقطع غيارها', 'المواد الاستهلاكية الصناعية', 'المواد الكيميائية', 'الكيماويات', 'المحركات الكهربائية']
# key: (icon, Arabic, English, what it holds AR, EN, the filter: g = kind, s = sectors, i = abroad)
VIEWS = [
 ('government-tenders', '🏛️', 'المناقصات الحكومية', 'Government tenders', 'مناقصات الوزارات والهيئات والمؤسسات الحكومية في الكويت، مع الجهة والنشاط وآخر موعد.', 'Tenders of Kuwait ministries, authorities and public institutions, with the sector and the closing date.', {'g': 'gov'}),
 ('semi-government-tenders', '🛢️', 'المناقصات شبه الحكومية', 'Semi-government tenders', 'مناقصات القطاع النفطي والشركات المملوكة للدولة في الكويت، مع النشاط وآخر موعد.', 'Tenders of the Kuwait oil sector and state-owned companies, with the sector and the closing date.', {'g': 'semi-gov'}),
 ('international-opportunities', '🌍', 'فرص دولية للمصانع الكويتية', 'International opportunities for Kuwait factories', 'مناقصات مفتوحة في الأسواق الخليجية والعربية والأفريقية والآسيوية والأوروبية تناسب المصانع الكويتية المصدّرة.', 'Open tenders in Gulf, Arab, African, Asian and European markets for exporting Kuwait factories.', {'i': 1}),
 ('security-tenders', '📹', 'مناقصات الأنظمة الأمنية والحراسة', 'Security systems and guarding tenders', 'مناقصات كاميرات المراقبة وبوابات الكشف والأنظمة الأمنية وخدمات الحراسة في الكويت.', 'Kuwait tenders for surveillance cameras, detection gates, security systems and guarding services.', {'s': ['الأنظمة الأمنية', 'الأمن والحراسة']}),
 ('it-tenders', '💻', 'مناقصات تقنية المعلومات والاتصالات', 'IT and telecom tenders', 'مناقصات الشبكات والخوادم والبرامج والاتصالات في الكويت.', 'Kuwait tenders for networks, servers, software and telecommunications.', {'s': ['تقنية المعلومات', 'معدات الشبكات والاتصالات']}),
 ('construction-tenders', '🏗️', 'مناقصات البناء والمقاولات', 'Construction and contracting tenders', 'مناقصات المباني والطرق والبنية التحتية وأعمال المقاولات في الكويت.', 'Kuwait tenders for buildings, roads, infrastructure and contracting works.', {'s': ['أعمال البناء والمقاولات', 'أعمال البناء', 'البناء والبنية التحتية', 'أعمال الأنابيب والمقاولات الصناعية', 'أعمال الخزانات والمقاولات الصناعية', 'اللوحات الإرشادية وأعمال الألومنيوم']}),
 ('electricity-tenders', '⚡', 'مناقصات الكهرباء والطاقة', 'Electricity and energy tenders', 'مناقصات محطات التحويل والكيبلات والمعدات الكهربائية في الكويت.', 'Kuwait tenders for substations, cables and electrical equipment.', {'s': ['الكهرباء والطاقة', 'الكهرباء', 'الكابلات والأعمال الكهربائية', 'المعدات الكهربائية', 'البطاريات']}),
 ('water-tenders', '💧', 'مناقصات المياه والصرف الصحي', 'Water and sewerage tenders', 'مناقصات خطوط المياه ومحطات الضخ والصرف الصحي ومياه الأمطار في الكويت.', 'Kuwait tenders for water lines, pumping stations, sewerage and storm water.', {'s': ['المياه والصرف الصحي']}),
 ('oil-gas-tenders', '🛢️', 'مناقصات النفط والغاز', 'Oil and gas tenders', 'مناقصات أعمال الحقول والمصافي والغاز في الكويت.', 'Kuwait tenders for oilfield, refinery and gas works.', {'s': ['النفط والغاز']}),
 ('industrial-supply-tenders', '⚙️', 'مناقصات التوريد الصناعي وقطع الغيار', 'Industrial supply and spare parts tenders', 'مناقصات توريد الصمامات والمضخات والأنابيب والمعدات وقطع الغيار الصناعية في الكويت.', 'Kuwait tenders to supply valves, pumps, pipes, equipment and industrial spare parts.', {'s': _IND}),
 ('hvac-tenders', '❄️', 'مناقصات التكييف والتبريد', 'Air conditioning and cooling tenders', 'مناقصات توريد وصيانة أنظمة التكييف والتبريد والتهوية في الكويت.', 'Kuwait tenders to supply and maintain air conditioning, cooling and ventilation.', {'s': ['التكييف والتبريد', 'أجهزة التكييف والتبريد', 'أنظمة التكييف والتهوية']}),
 ('safety-tenders', '🧯', 'مناقصات السلامة ومكافحة الحريق', 'Safety and firefighting tenders', 'مناقصات أنظمة الإنذار ومكافحة الحريق ومعدات السلامة في الكويت.', 'Kuwait tenders for fire alarm, firefighting and safety equipment.', {'s': ['معدات السلامة ومكافحة الحريق', 'معدات السلامة']}),
 ('medical-tenders', '🩺', 'مناقصات المعدات الطبية والمختبرات', 'Medical and laboratory tenders', 'مناقصات المعدات الطبية والأدوية والأجهزة العلمية ومستلزمات المختبرات في الكويت.', 'Kuwait tenders for medical equipment, medicines, scientific instruments and laboratory supplies.', {'s': ['المعدات الطبية', 'الأدوية والمنتجات الطبية', 'الأدوية والطبي', 'المعدات المخبرية', 'الأجهزة العلمية وأجهزة القياس']}),
 ('vehicles-tenders', '🚚', 'مناقصات المركبات والنقل', 'Vehicles and transport tenders', 'مناقصات توريد واستئجار المركبات والقوارب وخدمات النقل في الكويت.', 'Kuwait tenders to supply and lease vehicles, boats and transport services.', {'s': ['المركبات والنقل']}),
 ('cleaning-tenders', '🧹', 'مناقصات النظافة', 'Cleaning tenders', 'مناقصات خدمات التنظيف ونقل النفايات في الكويت.', 'Kuwait tenders for cleaning and waste services.', {'s': ['النظافة']}),
 ('maintenance-tenders', '🔧', 'مناقصات الصيانة والتشغيل والخدمات', 'Maintenance, operation and services tenders', 'مناقصات تشغيل المباني وصيانتها والخدمات المساندة في الكويت.', 'Kuwait tenders for building operation, maintenance and support services.', {'s': ['الصيانة والخدمات']}),
 ('consulting-tenders', '📐', 'مناقصات الاستشارات والتصميم والإشراف', 'Consulting, design and supervision tenders', 'مناقصات الدراسات الاستشارية والتصميم والإشراف في الكويت.', 'Kuwait tenders for studies, design and supervision.', {'s': ['الخدمات الاستشارية والمهنية']}),
 ('general-supply-tenders', '📦', 'مناقصات التوريدات العامة', 'General supply tenders', 'مناقصات القرطاسية والمستهلكات والأغذية والأثاث والتوريدات المتنوعة في الكويت.', 'Kuwait tenders for stationery, consumables, food, furniture and miscellaneous supplies.', {'s': ['توريدات عامة', 'الأغذية والتموين', 'الأثاث', 'الإعلام والطباعة', 'الخدمات التعليمية']}),
 ('agriculture-tenders', '🌿', 'مناقصات الزراعة والري', 'Agriculture and irrigation tenders', 'مناقصات الزراعة والتشجير والري في الكويت.', 'Kuwait tenders for agriculture, landscaping and irrigation.', {'s': ['الزراعة والري']}),
]
def _vhit(f, t, intl):
    if t.get('category') == 'rfq' or bool(f.get('i')) != intl: return False
    return (not f.get('g') or t.get('kind') == f['g']) and (not f.get('s') or t.get('sector_ar') in f['s'])
_vday = (__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + __import__('datetime').timedelta(hours=3)).strftime('%Y-%m-%d')
_vraw = open(B + 'data/real.js', encoding='utf-8').read()
_VR = _vj.JSONDecoder().raw_decode(_vraw[_vraw.index('window.REAL=') + 12:])[0]
_vof = lambda f, day: sum(1 for t in _VR.get('tenders_intl' if f.get('i') else 'tenders', []) if t and _vhit(f, t, bool(f.get('i'))) and (t.get('closing_date') or '') > day)
VIEW_ALL = [v for v in VIEWS if _vof(v[6], '') >= VIEW_MIN]  # an address that went live keeps answering when its last tender closes (its archive shows)
VIEW_ON = [v for v in VIEW_ALL if _vof(v[6], _vday) >= 1]     # offered in the menu and the section row while something is open
VIEW_CSS = '''
.vw { display: flex; flex-direction: column; gap: 8px; }
.vw div { display: flex; flex-wrap: wrap; gap: 6px; }
.vw a { border: 1px solid var(--line); background: var(--surface); border-radius: 99px; padding: 6px 12px; font-size: .84rem; font-weight: 700; color: var(--fg); }
.vw a:hover { border-color: var(--green); } .vw a.on { background: var(--green); color: #fff; border-color: var(--green); }
@media (max-width: 760px) { .vw div { flex-wrap: nowrap; overflow-x: auto; padding-bottom: 4px; } .vw a { flex: none; } }
'''
def _vnav(on):
    a = lambda v: '<a href="%s.html"%s>%s %s</a>' % (v[0], ' class="on" aria-current="page"' if v[0] == on else '', v[1], v[2])
    return ('<nav class="vw" aria-label="أقسام المناقصات"><div><a href="tenders.html"%s>📋 كل المناقصات</a>' % (' class="on" aria-current="page"' if on == 'tenders' else '') + ''.join(a(v) for v in VIEW_ON if 's' not in v[6]) + '<a href="rfqs.html">📝 طلبات عروض الأسعار</a></div>'
            '<div>' + ''.join(a(v) for v in VIEW_ON if 's' in v[6]) + '</div></nav>')
_VTOP = '<div class="ol-top" id="olK"></div>'
_vt = PAGES['tenders']; assert _vt[3].count(_VTOP) == 1
for _v in VIEW_ALL:
    _key, _ic, _va, _ve, _da, _dev, _f = _v
    _b = _vt[3].replace(_VTOP, _vnav(_key) + _VTOP).replace('<div id="migWeb" data-kind="tenders" hidden translate="no"></div><script src="data/webopps.js" defer></script>', '')
    PAGES[_key] = (_va + (' – صنع في الكويت' if 'i' in _f else ' في الكويت – صنع في الكويت'), 'rfq', _vt[2] + VIEW_CSS, _b, _vt[4].replace('var VW = null;', 'var VW = ' + _vj.dumps(_f, ensure_ascii=False, separators=(',', ':')) + ';'))
    assert 'var VW = {' in PAGES[_key][4]
    HEROS[_key] = ('m1.jpg', '<a href="tenders.html">المناقصات</a> › ' + _va, _va, _da, '<a class="btn btn-gold" href="register.html#plans">🔔 فعّل تنبيهات المناقصات</a><a class="btn btn-line" style="background:#fff" href="directory.html">دليل الجهات</a>')
    PAGE_SEO[_key] = {'desc': _da, 'kw': _va + ', مناقصات الكويت, ' + _ve, 'parents': [('المناقصات', 'tenders.html')], 'ld': [], 'en': True, 't_en': _ve + ' | Made in Kuwait Gate', 'd_en': _dev, 'src': ['data/real.js', 'views.part.py']}
PAGES['tenders'] = (_vt[0], _vt[1], _vt[2] + VIEW_CSS, _vt[3].replace(_VTOP, _vnav('tenders') + _VTOP), _vt[4])

# ---- the projects by stage (data/projects.js: MIG.STAGES)
STAGE_VIEWS = [
 ('planned-projects', '📐', 'مشاريع في التخطيط والتصميم', 'Projects in planning and design', 'مشاريع الكويت المعلنة التي ما زالت في مرحلة التخطيط أو التصميم.', 'Announced Kuwait projects still in planning or design.', [0, 1]),
 ('projects-in-tender', '📋', 'مشاريع في مرحلة الطرح', 'Projects in tender', 'مشاريع الكويت المعلنة التي تُطرح عقودها الآن.', 'Announced Kuwait projects whose contracts are now being tendered.', [2]),
 ('awarded-projects', '🏆', 'مشاريع تمت ترسيتها', 'Awarded projects', 'مشاريع الكويت المعلنة التي تمت ترسية عقودها.', 'Announced Kuwait projects whose contracts have been awarded.', [3]),
 ('projects-under-execution', '🏗️', 'مشاريع قيد التنفيذ', 'Projects under execution', 'مشاريع الكويت المعلنة التي بدأ تنفيذها أو وصلت إلى التشطيبات.', 'Announced Kuwait projects under execution or finishing.', [4, 5]),
]
_vpjs = open(B + 'data/projects.js', encoding='utf-8').read()
_vi = _vpjs.index('MIG.PROJECTS_REAL = ') + 20
_VP = _vj.JSONDecoder().raw_decode(_vpjs[_vi:])[0]
SVIEW_ON = [v for v in STAGE_VIEWS if sum(1 for p in _VP if p[5] in v[6]) >= VIEW_MIN]
def _snav(on):
    return '<nav class="vw" aria-label="المشاريع حسب المرحلة"><div><a href="projects.html"%s>📋 كل المشاريع</a>' % (' class="on" aria-current="page"' if on == 'projects' else '') + ''.join(
        '<a href="%s.html"%s>%s %s</a>' % (v[0], ' class="on" aria-current="page"' if v[0] == on else '', v[1], v[2]) for v in SVIEW_ON) + '</div></nav>'
_pt = PAGES['projects']; _PTOP = '<div class="pstats" id="pstats"></div>'; _PV = 'var P = MIG.PROJECTS;'
assert _pt[3].count(_PTOP) == 1 and _pt[4].count(_PV) == 1
for _key, _ic, _va, _ve, _da, _dev, _st in SVIEW_ON:
    PAGES[_key] = (_va + ' في الكويت – صنع في الكويت', 'projects', _pt[2] + VIEW_CSS, _pt[3].replace(_PTOP, _snav(_key) + _PTOP).replace('<div id="migWeb" data-kind="projects" hidden translate="no"></div><script src="data/webopps.js" defer></script>', ''),
        _pt[4].replace(_PV, 'var P = MIG.PROJECTS.filter(function (p) { return %s.indexOf(p[5]) > -1; });' % _vj.dumps(_st)))
    HEROS[_key] = (HEROS['projects'][0], '<a href="projects.html">المشاريع</a> › ' + _va, _va, _da, '')
    PAGE_SEO[_key] = {'desc': _da, 'kw': _va + ', مشاريع الكويت, ' + _ve, 'parents': [('المشاريع', 'projects.html')], 'ld': [], 'en': True, 't_en': _ve + ' in Kuwait | Made in Kuwait Gate', 'd_en': _dev, 'src': ['data/projects.js', 'views.part.py']}
PAGES['projects'] = (_pt[0], _pt[1], _pt[2] + VIEW_CSS, _pt[3].replace(_PTOP, _snav('projects') + _PTOP), _pt[4])

# ---- the procurement news on its own page
_nt = PAGES['news']; _NM = '$("#ngrid").innerHTML = NEWS.map('
assert _nt[4].count(_NM) == 1
PAGES['procurement-news'] = ('أخبار المناقصات والمشتريات في الكويت – صنع في الكويت', 'media', _nt[2], _nt[3].replace('<div id="migWeb" data-kind="news" hidden translate="no"></div><script src="data/webopps.js" defer></script>', '').replace('<h2>البوابة الإخبارية</h2>', '<h2>أخبار المناقصات والمشتريات</h2>'),
    _nt[4].replace(_NM, 'NEWS = NEWS.filter(function (n) { return n[0] === "مشتريات"; }); ' + _NM))
HEROS['procurement-news'] = ('e0.jpg', '<a href="media-center.html">المركز الإعلامي</a> › أخبار المناقصات والمشتريات', 'أخبار المناقصات والمشتريات', 'أخبار الترسيات والطرح والمشتريات في الكويت والمنطقة.', '')
PAGE_SEO['procurement-news'] = {'desc': 'أخبار الترسيات والطرح والمشتريات في الكويت والمنطقة، محدّثة باستمرار.', 'kw': 'أخبار المناقصات, ترسيات الكويت, مشتريات', 'parents': [('المركز الإعلامي', 'media-center.html')], 'ld': [], 'en': True, 't_en': 'Tender and procurement news | Made in Kuwait Gate', 'd_en': 'News of awards, tenders and procurement in Kuwait and the region.', 'src': ['data/real.js', 'views.part.py']}

# ---- what the organisations published besides open tenders (directory.part.py ITEMS), one page per kind. An awarded contract shows its title and
# date to everyone and its parties to members, as on winners.html; supplier registration, planned tenders and investment offers name their body
ITEM_VIEWS = [
 ('awarded-contracts', 'a', '📝', 'العقود الممنوحة', 'Awarded contracts', 'عقود معلنة أرستها جهات وشركات في الكويت، والطرف الفائز وقيمة العقد للمشتركين.', 'Announced contracts awarded in Kuwait; the winner and the value are for members.', 'rfq'),
 ('supplier-registration', 'r', '🗂️', 'تسجيل الموردين لدى الجهات', 'Supplier registration', 'جهات وشركات في الكويت تستقبل تسجيل الموردين والمقاولين، وطريقة التسجيل وجهة التواصل للمشتركين.', 'Organisations in Kuwait that take supplier and contractor registrations; how to register and whom to contact is for members.', 'rfq'),
 ('upcoming-tenders', 'u', '🗓️', 'المناقصات القادمة', 'Upcoming tenders', 'مناقصات مخططة أعلنتها جهات في الكويت ولم تُطرح بعد.', 'Tenders planned by organisations in Kuwait and not issued yet.', 'rfq'),
 ('investment-opportunities', 'i', '🤝', 'فرص الاستثمار والشراكة', 'Investment and partnership opportunities', 'عروض استثمار وشراكة وتأجير أعلنتها جهات وشركات في الكويت.', 'Investment, partnership and leasing offers announced by organisations in Kuwait.', 'projects'),
]
_IV_JS = r'''
var EN = window.MIGLANG === "en", T = function (a, e) { return EN ? e : a; }, PER = 24, PG = 1, tok = "", can = false;
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
try { tok = localStorage.getItem("mig-tok") || ""; } catch (e) {} can = !!(tok && window.MIGPLAN && MIGPLAN.can && MIGPLAN.can("tenders"));
$("#iQ").placeholder = T("ابحث في العناوين…", "Search the titles…"); if (MIGHQ()) $("#iQ").value = MIGHQ();
/* row: 0 id, 1 title ar, 2 title en, 3 date, 4 closing, 5 body id, 6 body ar, 7 body en (5-7 empty on the awarded contracts) */
function render() {
  var q = $("#iQ").value.trim(), l = D.filter(function (o) { return !q || MIGHIT([o[1], o[2], o[6], o[7]].join(" "), q); }), P = Math.max(1, Math.ceil(l.length / PER)); if (PG > P) PG = P;
  $("#iC").textContent = l.length ? l.length.toLocaleString("en-US") + " " + T("نتيجة", l.length === 1 ? "result" : "results") : T("لا توجد نتائج مطابقة. جرّب كلمة أقصر.", "No matches. Try a shorter word.");
  $("#iL").innerHTML = l.slice((PG - 1) * PER, PG * PER).map(function (o) { var b = T(o[6] || o[7], o[7] || o[6]);
    return '<div class="dc" data-i="' + o[0] + '" role="button" tabindex="0" style="cursor:pointer"><div class="top"><span class="av">' + IC + '</span><div style="min-width:0"><b>' + esc(T(o[1], o[2])) + "</b>" + (b ? "<small>" + esc(b) + "</small>" : "") + '</div></div><div class="tg">' + (o[3] ? "<span>📅 " + o[3] + "</span>" : "") + (o[4] ? "<span>⏳ " + o[4] + (String(o[4]).slice(0, 10) < new Date().toISOString().slice(0, 10) ? " · " + T("انتهى التقديم", "Closed") : "") + "</span>" : "") + (can ? '<span class="op">' + T("التفاصيل", "Details") + "</span>" : "<span>🔒 " + T("التفاصيل للأعضاء", "Details for members") + "</span>") + (o[5] ? '<a href="org-' + o[5] + '" style="font-size:.8rem;font-weight:700;color:var(--green)">' + T("صفحة الجهة", "Organisation page") + "</a>" : "") + '</div><div class="ix" hidden></div></div>'; }).join("");
  var h = ""; for (var i = 1; i <= P && P > 1; i++) h += '<button type="button" data-p="' + i + '"' + (i === PG ? ' class="on" aria-current="page"' : "") + ">" + i + "</button>"; $("#iP").innerHTML = h;
}
function show(c) {
  var b = c.querySelector(".ix"); if (!can) { if (window.MIGOPP) MIGOPP.go("tenders", (c.querySelector("b") || {}).textContent || ""); else location.href = "register.html#plans"; return; }
  if (!b.hidden) { b.hidden = true; return; } b.hidden = false; if (b.innerHTML) return; b.innerHTML = "<small>…</small>";
  var x = new XMLHttpRequest(); x.open("GET", "/api/dir?id=x-" + c.getAttribute("data-i"), true); x.setRequestHeader("Authorization", "Bearer " + tok); x.timeout = 20000;
  x.onerror = x.ontimeout = function () { b.innerHTML = "<small>" + T("تعذّر فتح التفاصيل الآن، حاول بعد قليل.", "The details could not be opened now, try again shortly.") + "</small>"; };
  x.onload = function () { var j = null; try { j = JSON.parse(x.responseText); } catch (e) {} if (x.status !== 200 || !j || !j.ok) return x.onerror(); var r = j.x[0], o = j.o, p = T(r[6], r[7] || r[6]);
    b.innerHTML = '<a href="org-' + o[0] + '" style="font-weight:700;color:var(--green)">' + esc(T(o[1] || o[2], o[2] || o[1])) + "</a>" + (p ? "<small>" + T("الطرف الآخر: ", "Other party: ") + esc(p) + "</small>" : "") + (r[5] ? "<small>" + T("القيمة: ", "Value: ") + esc(r[5]) + "</small>" : "") + (T(r[8], r[9]) ? "<small>" + esc(T(r[8], r[9] || r[8])) + "</small>" : "") + (r[10] && r[0] !== "a" ? '<small dir="ltr" style="text-align:start">' + esc(r[10]) + "</small>" : ""); };
  x.send();
}
$("#iL").addEventListener("click", function (e) { if (e.target.closest("a")) return; var c = e.target.closest("[data-i]"); if (c) show(c); });
$("#iL").addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.getAttribute("data-i")) show(e.target); });
$("#iP").addEventListener("click", function (e) { var b = e.target.closest("[data-p]"); if (!b) return; PG = +b.getAttribute("data-p"); render(); window.scrollTo({ top: $("#iQ").getBoundingClientRect().top + window.scrollY - 90, behavior: "smooth" }); });
$("#iQ").addEventListener("input", function () { PG = 1; render(); }); render();
'''
_ivl = {v[0]: sorted((x for x in ITEMS.values() if _DXK[x['k']] == v[1]), key=lambda x: x.get('d', ''), reverse=True) for v in ITEM_VIEWS}
# the awards page is Kuwait's: a contract a Kuwait company won abroad stays on its own page; one contract told by two bodies shows once
_ab, _aw = re.compile('قطر|مصر|الرياض|السعودية|الإمارات|العراق|البحرين|عُمان'), {}
for _x in _ivl['awarded-contracts']:
    if not _ab.search(_x['a']): _aw.setdefault(_dnn(_x['a']), _x)
_ivl['awarded-contracts'] = list(_aw.values())
IVIEW_ON = [v for v in ITEM_VIEWS if len(_ivl[v[0]]) >= VIEW_MIN]
for _key, _kd, _ic, _va, _ve, _da, _dev, _nv in IVIEW_ON:
    _op = _kd == 'a'
    _rows = [[x['id'], x['a'], x['e'], x.get('d', ''), x.get('c', '')] + (['', '', ''] if _op else [x['o'], ORGBY[x['o']].get('ar', ''), ORGBY[x['o']].get('en', '')]) for x in _ivl[_key]]
    _more = lambda T: '<nav class="vw"><div>' + ''.join('<a href="%s.html"%s>%s %s</a>' % (v[0], ' class="on" aria-current="page"' if v[0] == _key else '', v[2], T(v[3], v[4])) for v in IVIEW_ON) + '<a href="winners.html">🏆 %s</a><a href="tenders.html">📋 %s</a></div></nav>' % (T('الشركات الفائزة', 'Winning companies'), T('كل المناقصات', 'All tenders')) 
    PAGES[_key] = (_va + ' في الكويت – صنع في الكويت', _nv, DIR_CSS + VIEW_CSS + '.ix{display:flex;flex-direction:column;gap:6px;border-top:1px solid var(--line);padding-top:10px}.ix[hidden]{display:none}',
        _d2(lambda T: _dhero('m3.jpg', ['<a href="home.html">%s</a>' % T('الرئيسية', 'Home'), '<a href="tenders.html">%s</a>' % T('المناقصات', 'Tenders'), T(_va, _ve)], T(_va, _ve), T(_da, _dev))) +
        '<main class="wrap pbody2" id="top" translate="no">' + _d2(_more) + '<div class="tools2"><input type="search" id="iQ" aria-label="بحث"></div><p class="muted" id="iC" style="margin:0" aria-live="polite"></p><div class="dg" id="iL"></div><nav class="dpg" id="iP"></nav></main>',
        _DBL + 'var IC=' + _djs(_ic) + ',D=' + _djs(_rows) + ';' + _IV_JS)
    PAGE_SEO[_key] = {'desc': _da, 'kw': _va + ', الكويت, ' + _ve, 'parents': [('المناقصات', 'tenders.html')], 'ld': [], 'en': True, 't_en': _ve + ' in Kuwait | Made in Kuwait Gate', 'd_en': _dev, 'src': ['data/org-items.jsonl', 'views.part.py']}

# ---- suppliers.html and outlets.html were empty until a company registers: the directory's own companies of that kind stand there, each with its page
def _dunion(page, ks, ha, he, ic):
    seen, l = set(), []
    for k in ks:
        for o in (_dlist(k) if k in DIRS else []):
            if o['id'] not in seen and o['id'] in ORGBY: seen.add(o['id']); l.append(o)
    if len(l) < 5: return
    rows = [[o['id'], o.get('ar', ''), o.get('en', ''), o.get('sa', ''), o.get('se', ''), o.get('g', ''), _dflag(o), _dopen(o['id']), ' '.join([o.get('ab', '')] + (o.get('al') or [])).strip(), o.get('ad', '')] for o in l]
    t = PAGES[page]; assert t[3].count('</main>') == 1
    sec = '<section style="display:flex;flex-direction:column;gap:14px;margin-top:8px" translate="no">' + _d2(lambda T: '<h2 class="dh2">%s</h2>' % T(ha, he)) + '<div class="tools2" id="dF"><input type="search" id="dQ" aria-label="بحث"><select id="dG" aria-label="المحافظة" hidden></select><select id="dS" aria-label="النشاط" hidden></select><select id="dO" aria-label="الفرص" hidden><option value=""></option><option value="1"></option></select></div><p class="muted" id="dC" style="margin:0" aria-live="polite"></p><div class="dg" id="dL"></div><nav class="dpg" id="dP"></nav></section>'
    PAGES[page] = (t[0], t[1], t[2] + DIR_CSS, (t[3].replace('  <div class="ostore" id="ost"></div>', sec + '  <div class="ostore" id="ost"></div>') if page == 'outlets' else t[3].replace('</main>', sec + '</main>')), t[4] + ';(function(){' + _DBL + 'var IC=' + _djs(ic) + ',GV=' + _djs(_DGOV) + ',D=' + _djs(rows) + ';' + _DL_JS + '})();')
_dunion('suppliers', ('distributors', 'commercial-agents', 'import-export', 'wholesalers', 'medical-supplies', 'pharma'), 'شركات التوزيع والوكالات والتوريد في الكويت', 'Distributors, agents and supply companies in Kuwait', '📦')
_dunion('outlets', ('coops', 'hypermarkets', 'retail-chains'), 'الجمعيات التعاونية وسلاسل التجزئة في الكويت', 'Cooperative societies and retail chains in Kuwait', '🛒')

# ---- the menu
_vl = lambda ks: [(v[2], v[0] + '.html') for v in VIEW_ON + SVIEW_ON if v[0] in ks]
_il = lambda nv: [(v[3], v[0] + '.html') for v in IVIEW_ON if v[7] == nv]
for _n, (_k, _t, _h, _subs) in enumerate(NAV):
    if _k == 'rfq':
        NAV[_n] = (_k, _t, _h, [('كل المناقصات', 'tenders.html')] + _vl(('government-tenders', 'semi-government-tenders', 'security-tenders', 'it-tenders', 'construction-tenders', 'electricity-tenders', 'industrial-supply-tenders', 'medical-tenders', 'international-opportunities')) + _il('rfq') + [x for x in _subs if x[1] not in ('tenders.html', 'directory.html#gov')])
    elif _k == 'projects':
        NAV[_n] = (_k, _t, _h, _subs[:1] + _vl([v[0] for v in SVIEW_ON]) + _il('projects') + _subs[1:])
    elif _k == 'media':
        NAV[_n] = (_k, _t, _h, _subs[:2] + [('أخبار المناقصات والمشتريات', 'procurement-news.html')] + _subs[2:])
