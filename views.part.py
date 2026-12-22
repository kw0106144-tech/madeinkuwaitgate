# The tenders by kind and by sector, the projects by stage and the procurement news, each on its own page and address (khaled 2026-12-22:
# «نزلهم في القطاعات», every list its own page; master list group 16). Same lists as tenders.html / projects.html / news.html, filtered:
# nothing is typed here. A page exists once the data holds at least VIEW_MIN of its kind, and is offered while some are open.
import json as _vj
VIEW_MIN = 3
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

# ---- the menu
_vl = lambda ks: [(v[2], v[0] + '.html') for v in VIEW_ON + SVIEW_ON if v[0] in ks]
for _n, (_k, _t, _h, _subs) in enumerate(NAV):
    if _k == 'rfq':
        NAV[_n] = (_k, _t, _h, [('كل المناقصات', 'tenders.html')] + _vl(('government-tenders', 'semi-government-tenders', 'security-tenders', 'it-tenders', 'construction-tenders', 'electricity-tenders', 'industrial-supply-tenders', 'medical-tenders', 'international-opportunities')) + [x for x in _subs if x[1] not in ('tenders.html', 'directory.html#gov')])
    elif _k == 'projects':
        NAV[_n] = (_k, _t, _h, _subs[:1] + _vl([v[0] for v in SVIEW_ON]) + _subs[1:])
    elif _k == 'media':
        NAV[_n] = (_k, _t, _h, _subs[:2] + [('أخبار المناقصات والمشتريات', 'procurement-news.html')] + _subs[2:])
