# -*- coding: utf-8 -*-
# «دليل الجهات» (khaled 2026-12-22: every group of buyers is a directory of its own, with a profile per organisation):
#   /directory           the hub: every directory with its count, and one search over all of them
#   /<directory>         one page per directory (DIRS below): search, filters, pages of cards
#   /org-<id>            one page per organisation (build_orgs)
#   /dir-index.js        window.MIGDIR: the names only, for the hub and search.html
# Data: data/directory.jsonl (tools/kw_data/build_directory.py; never uploaded). For members only: the phone, e-mail and website, and WHICH
# tenders, awards and projects belong to an organisation (the buyer of a tender is a member's detail, owner 2026-11-28); they go to
# functions/_gen/dir.js (deploy/build.sh) and /api/dir gives them (functions/_lib/directory.js). A visitor sees how many there are.
# A directory with fewer than DIR_MIN organisations has no page, unless its official register has no more (DIR_WHOLE).
import json as _dj, html as _dh
DIR_MIN, DIR_WHOLE = 5, ('public-universities',)
DIR_GROUPS = [('gov', '🏛️', 'الجهات الحكومية', 'Government bodies'), ('oil', '🛢️', 'النفط والشركات الحكومية', 'Oil sector and state companies'), ('biz', '🏢', 'الشركات القابضة والمجموعات', 'Holding companies and groups'),
              ('fin', '🏦', 'البنوك والتمويل والاستثمار', 'Banks, finance and investment'), ('build', '🏗️', 'المقاولات والعقار والمرافق', 'Contracting, real estate and facilities'), ('trade', '🛒', 'التجارة والتجزئة والضيافة', 'Trade, retail and hospitality'),
              ('ind', '🏭', 'الصناعة والأغذية والزراعة', 'Industry, food and farming'), ('health', '🏥', 'الصحة والدواء', 'Health and medicine'), ('move', '🚚', 'النقل والاتصالات والتقنية', 'Transport, telecom and technology'),
              ('edu', '🎓', 'الجامعات والمعاهد', 'Universities and institutes'), ('school', '🏫', 'المدارس ورياض الأطفال والحضانات', 'Schools, kindergartens and nurseries'), ('civil', '🤝', 'الجمعيات والأندية والهيئات الدولية', 'Societies, clubs and international bodies')]
# key in the data: (address, group, icon, Arabic, English, who buys / what they buy AR, EN)
DIRS = {
 'ministries': ('ministries', 'gov', '🏛️', 'الوزارات', 'Ministries', 'وزارات دولة الكويت، وهي من أكبر المشترين للمعدات والمواد والخدمات.', 'The ministries of the State of Kuwait, among the largest buyers of equipment, materials and services.'),
 'authorities': ('authorities', 'gov', '🏛️', 'الهيئات الحكومية', 'Public authorities', 'الهيئات العامة في الكويت واختصاص كل منها.', 'Kuwait\'s public authorities and what each one is responsible for.'),
 'agencies': ('agencies', 'gov', '🏛️', 'المؤسسات والأجهزة الحكومية', 'Public institutions and agencies', 'المؤسسات العامة والأجهزة والمجالس والإدارات الحكومية في الكويت.', 'Public institutions, agencies, councils and departments in Kuwait.'),
 'oil': ('oil-sector', 'oil', '🛢️', 'القطاع النفطي', 'Oil sector', 'مؤسسة البترول الكويتية وشركاتها، صاحبة أكبر حجم مشتريات صناعية في الكويت.', 'Kuwait Petroleum Corporation and its companies, the largest industrial buyers in Kuwait.'),
 'state-companies': ('state-companies', 'oil', '🏢', 'الشركات الحكومية', 'State-owned companies', 'الشركات المملوكة للدولة في الكويت.', 'Companies owned by the State of Kuwait.'),
 'holding': ('holding-companies', 'biz', '🏢', 'الشركات القابضة', 'Holding companies', 'الشركات القابضة في الكويت وأنشطتها وشركاتها التابعة.', 'Holding companies in Kuwait, their activities and their subsidiaries.'),
 'groups': ('company-groups', 'biz', '🏢', 'مجموعات الشركات', 'Corporate groups', 'المجموعات التجارية والصناعية الكبرى في الكويت.', 'The major commercial and industrial groups in Kuwait.'),
 'listed': ('listed-companies', 'biz', '📈', 'الشركات المدرجة في البورصة', 'Listed companies', 'الشركات المدرجة في بورصة الكويت وأنشطتها.', 'Companies listed on Boursa Kuwait and their activities.'),
 'unlisted-shareholding': ('shareholding-companies', 'biz', '🏢', 'الشركات المساهمة غير المدرجة', 'Unlisted shareholding companies', 'شركات مساهمة كويتية غير مدرجة في البورصة.', 'Kuwaiti shareholding companies that are not listed.'),
 'banks': ('banks', 'fin', '🏦', 'البنوك', 'Banks', 'البنوك المحلية وفروع البنوك الأجنبية العاملة في الكويت.', 'Local banks and branches of foreign banks in Kuwait.'),
 'finance': ('finance-companies', 'fin', '💳', 'شركات التمويل', 'Finance companies', 'شركات التمويل العاملة في الكويت.', 'Finance companies in Kuwait.'),
 'investment-companies': ('investment-companies', 'fin', '💼', 'الشركات الاستثمارية', 'Investment companies', 'شركات الاستثمار المرخصة في الكويت.', 'Licensed investment companies in Kuwait.'),
 'insurance': ('insurance-companies', 'fin', '🛡️', 'شركات التأمين', 'Insurance companies', 'شركات التأمين وإعادة التأمين المرخصة في الكويت.', 'Licensed insurance and reinsurance companies in Kuwait.'),
 'contractors': ('contracting-companies', 'build', '🏗️', 'شركات المقاولات', 'Contracting companies', 'شركات المقاولات والإنشاءات في الكويت.', 'Contracting and construction companies in Kuwait.'),
 'consultants': ('engineering-consultants', 'build', '📐', 'المكاتب الاستشارية والهندسية', 'Consulting and engineering offices', 'المكاتب الاستشارية والهندسية في الكويت.', 'Consulting and engineering offices in Kuwait.'),
 'real-estate': ('real-estate-developers', 'build', '🏙️', 'المطورون العقاريون', 'Real estate developers', 'شركات التطوير والاستثمار العقاري في الكويت.', 'Real estate development and investment companies in Kuwait.'),
 'facility-management': ('facility-management', 'build', '🔧', 'شركات إدارة المرافق', 'Facility management companies', 'شركات إدارة المرافق والمباني في الكويت.', 'Facility and building management companies in Kuwait.'),
 'maintenance': ('maintenance-companies', 'build', '🛠️', 'شركات الصيانة والتشغيل', 'Maintenance and operation companies', 'شركات الصيانة والتشغيل في الكويت.', 'Maintenance and operation companies in Kuwait.'),
 'cleaning': ('cleaning-companies', 'build', '🧹', 'شركات النظافة', 'Cleaning companies', 'شركات النظافة في الكويت.', 'Cleaning companies in Kuwait.'),
 'security': ('security-companies', 'build', '🛡️', 'شركات الأمن والحراسة', 'Security companies', 'شركات الأمن والحراسة والأنظمة الأمنية في الكويت.', 'Security, guarding and security-systems companies in Kuwait.'),
 'energy': ('energy-companies', 'oil', '⚡', 'شركات الطاقة وخدمات النفط', 'Energy and oilfield service companies', 'شركات الطاقة وخدمات حقول النفط والغاز في الكويت.', 'Energy and oil and gas field service companies in Kuwait.'),
 'water': ('water-companies', 'build', '💧', 'شركات المياه ومعالجة الصرف', 'Water and wastewater companies', 'شركات المياه ومعالجة الصرف في الكويت.', 'Water and wastewater treatment companies in Kuwait.'),
 'import-export': ('import-export', 'trade', '🚢', 'شركات الاستيراد والتصدير', 'Import and export companies', 'شركات الاستيراد والتصدير في الكويت.', 'Import and export companies in Kuwait.'),
 'commercial-agents': ('commercial-agents', 'trade', '🤝', 'الوكلاء التجاريون', 'Commercial agents', 'وكلاء العلامات التجارية في الكويت.', 'Agents of international brands in Kuwait.'),
 'distributors': ('distributors', 'trade', '🚚', 'الموزعون', 'Distributors', 'شركات التوزيع في الكويت.', 'Distribution companies in Kuwait.'),
 'wholesalers': ('wholesalers', 'trade', '📦', 'تجار الجملة', 'Wholesalers', 'تجار الجملة في الكويت.', 'Wholesalers in Kuwait.'),
 'retail-chains': ('retail-chains', 'trade', '🛍️', 'سلاسل التجزئة', 'Retail chains', 'سلاسل متاجر التجزئة في الكويت.', 'Retail store chains in Kuwait.'),
 'hypermarkets': ('hypermarkets', 'trade', '🛒', 'الهايبرماركت والسوبرماركت', 'Hypermarkets and supermarkets', 'الهايبرماركت والسوبرماركت في الكويت.', 'Hypermarkets and supermarkets in Kuwait.'),
 'malls': ('malls', 'trade', '🏬', 'المراكز والمجمعات التجارية', 'Malls and commercial complexes', 'المراكز والمجمعات التجارية في الكويت.', 'Malls and commercial complexes in Kuwait.'),
 'coops': ('cooperative-societies', 'trade', '🧺', 'الجمعيات التعاونية', 'Cooperative societies', 'الجمعيات التعاونية في محافظات الكويت، وهي منفذ البيع الأول للمنتج الغذائي والاستهلاكي المحلي.', 'The cooperative societies of Kuwait\'s governorates, the main outlet for local food and consumer products.'),
 'hotels': ('hotels', 'trade', '🏨', 'الفنادق والمنتجعات', 'Hotels and resorts', 'الفنادق والمنتجعات في الكويت.', 'Hotels and resorts in Kuwait.'),
 'restaurants': ('restaurants', 'trade', '🍽️', 'المطاعم', 'Restaurant companies', 'شركات وسلاسل المطاعم في الكويت.', 'Restaurant companies and chains in Kuwait.'),
 'catering': ('catering-companies', 'trade', '🍱', 'شركات الإعاشة والتموين', 'Catering companies', 'شركات الإعاشة والتموين في الكويت.', 'Catering companies in Kuwait.'),
 'advertising': ('advertising-companies', 'trade', '📣', 'شركات الدعاية والإعلان', 'Advertising companies', 'شركات الدعاية والإعلان في الكويت.', 'Advertising companies in Kuwait.'),
 'exhibitions': ('exhibition-organizers', 'trade', '🎪', 'شركات تنظيم المعارض والمؤتمرات', 'Exhibition and conference organizers', 'شركات تنظيم المعارض والمؤتمرات في الكويت.', 'Exhibition and conference organizers in Kuwait.'),
 'industrial': ('industrial-companies', 'ind', '🏭', 'الشركات الصناعية', 'Industrial companies', 'المجموعات والشركات الصناعية الكبرى في الكويت.', 'The larger industrial groups and companies in Kuwait.'),
 'food-beverage': ('food-companies', 'ind', '🥫', 'شركات الأغذية والمشروبات', 'Food and beverage companies', 'شركات الأغذية والمشروبات في الكويت.', 'Food and beverage companies in Kuwait.'),
 'farms': ('farms', 'ind', '🌱', 'المزارع والشركات الزراعية', 'Farms and agricultural companies', 'المزارع والشركات الزراعية في الكويت.', 'Farms and agricultural companies in Kuwait.'),
 'livestock-fish': ('livestock-fisheries', 'ind', '🐟', 'شركات الثروة الحيوانية والسمكية', 'Livestock and fisheries companies', 'شركات الثروة الحيوانية والسمكية في الكويت.', 'Livestock and fisheries companies in Kuwait.'),
 'government-hospitals': ('government-hospitals', 'health', '🏥', 'المستشفيات الحكومية', 'Government hospitals', 'المستشفيات الحكومية في الكويت.', 'Government hospitals in Kuwait.'),
 'private-hospitals': ('private-hospitals', 'health', '🏥', 'المستشفيات الخاصة', 'Private hospitals', 'المستشفيات الخاصة في الكويت.', 'Private hospitals in Kuwait.'),
 'medical-centers': ('medical-centers', 'health', '🩺', 'المراكز الطبية', 'Medical centres', 'المراكز الطبية والعيادات المتخصصة في الكويت.', 'Medical centres and specialised clinics in Kuwait.'),
 'pharma': ('pharmaceutical-companies', 'health', '💊', 'شركات الأدوية', 'Pharmaceutical companies', 'شركات الأدوية في الكويت.', 'Pharmaceutical companies in Kuwait.'),
 'medical-supplies': ('medical-supplies', 'health', '🩹', 'شركات المستلزمات الطبية', 'Medical supplies companies', 'شركات المستلزمات والمعدات الطبية في الكويت.', 'Medical supplies and equipment companies in Kuwait.'),
 'shipping': ('shipping-companies', 'move', '🚢', 'شركات الشحن', 'Shipping and freight companies', 'شركات الشحن في الكويت.', 'Shipping and freight companies in Kuwait.'),
 'logistics': ('logistics-companies', 'move', '📦', 'شركات الخدمات اللوجستية', 'Logistics companies', 'شركات الخدمات اللوجستية والتخزين في الكويت.', 'Logistics and storage companies in Kuwait.'),
 'land-transport': ('land-transport', 'move', '🚛', 'شركات النقل البري', 'Land transport companies', 'شركات النقل البري في الكويت.', 'Land transport companies in Kuwait.'),
 'aviation': ('aviation-companies', 'move', '✈️', 'شركات الطيران', 'Airlines and aviation companies', 'شركات الطيران وخدماته في الكويت.', 'Airlines and aviation service companies in Kuwait.'),
 'telecom': ('telecom-companies', 'move', '📡', 'شركات الاتصالات', 'Telecom companies', 'شركات الاتصالات والإنترنت المرخصة في الكويت.', 'Licensed telecom and internet companies in Kuwait.'),
 'technology': ('technology-companies', 'move', '💻', 'شركات التكنولوجيا', 'Technology companies', 'شركات التكنولوجيا في الكويت.', 'Technology companies in Kuwait.'),
 'public-universities': ('public-universities', 'edu', '🎓', 'الجامعات الحكومية', 'Public universities', 'الجامعات الحكومية في الكويت.', 'Public universities in Kuwait.'),
 'private-universities': ('private-universities', 'edu', '🎓', 'الجامعات والكليات الخاصة', 'Private universities and colleges', 'الجامعات والكليات الخاصة في الكويت.', 'Private universities and colleges in Kuwait.'),
 'applied-colleges': ('applied-colleges', 'edu', '🎓', 'الكليات التطبيقية والأكاديميات', 'Applied colleges and academies', 'الكليات التطبيقية والأكاديميات في الكويت.', 'Applied colleges and academies in Kuwait.'),
 'institutes': ('institutes', 'edu', '🔬', 'المعاهد والمراكز البحثية', 'Institutes and research centres', 'المعاهد التدريبية والمراكز البحثية في الكويت.', 'Training institutes and research centres in Kuwait.'),
 'schools-international': ('international-schools', 'school', '🏫', 'المدارس الأجنبية وثنائية اللغة', 'International and bilingual schools', 'المدارس الأجنبية وثنائية اللغة في الكويت ومناهجها.', 'International and bilingual schools in Kuwait and their curricula.'),
 'schools-private': ('private-schools', 'school', '🏫', 'المدارس الأهلية العربية', 'Private Arabic schools', 'المدارس الأهلية العربية في الكويت.', 'Private Arabic schools in Kuwait.'),
 'schools-public-primary-boys': ('primary-schools-boys', 'school', '🏫', 'المدارس الابتدائية الحكومية للبنين', 'Government primary schools for boys', 'المدارس الابتدائية الحكومية للبنين في الكويت.', 'Government primary schools for boys in Kuwait.'),
 'schools-public-primary-girls': ('primary-schools-girls', 'school', '🏫', 'المدارس الابتدائية الحكومية للبنات', 'Government primary schools for girls', 'المدارس الابتدائية الحكومية للبنات في الكويت.', 'Government primary schools for girls in Kuwait.'),
 'schools-public-intermediate-boys': ('intermediate-schools-boys', 'school', '🏫', 'المدارس المتوسطة الحكومية للبنين', 'Government intermediate schools for boys', 'المدارس المتوسطة الحكومية للبنين في الكويت.', 'Government intermediate schools for boys in Kuwait.'),
 'schools-public-intermediate-girls': ('intermediate-schools-girls', 'school', '🏫', 'المدارس المتوسطة الحكومية للبنات', 'Government intermediate schools for girls', 'المدارس المتوسطة الحكومية للبنات في الكويت.', 'Government intermediate schools for girls in Kuwait.'),
 'schools-public-secondary-boys': ('secondary-schools-boys', 'school', '🏫', 'المدارس الثانوية الحكومية للبنين', 'Government secondary schools for boys', 'المدارس الثانوية الحكومية للبنين في الكويت.', 'Government secondary schools for boys in Kuwait.'),
 'schools-public-secondary-girls': ('secondary-schools-girls', 'school', '🏫', 'المدارس الثانوية الحكومية للبنات', 'Government secondary schools for girls', 'المدارس الثانوية الحكومية للبنات في الكويت.', 'Government secondary schools for girls in Kuwait.'),
 'schools-public-joint': ('joint-stage-schools', 'school', '🏫', 'المدارس الحكومية المشتركة المراحل', 'Government joint-stage schools', 'المدارس الحكومية التي تجمع أكثر من مرحلة.', 'Government schools with more than one stage.'),
 'schools-religious': ('religious-schools', 'school', '🕌', 'المدارس والمعاهد الدينية', 'Religious schools and institutes', 'المدارس والمعاهد الدينية في الكويت.', 'Religious schools and institutes in Kuwait.'),
 'schools-special': ('special-needs-schools', 'school', '🏫', 'مدارس ذوي الاحتياجات الخاصة', 'Special needs schools', 'مدارس ذوي الاحتياجات الخاصة في الكويت.', 'Special needs schools in Kuwait.'),
 'kindergartens': ('kindergartens', 'school', '🧸', 'رياض الأطفال الحكومية', 'Government kindergartens', 'رياض الأطفال الحكومية في الكويت.', 'Government kindergartens in Kuwait.'),
 'nurseries': ('nurseries', 'school', '🧸', 'الحضانات', 'Nurseries', 'حضانات الأطفال في الكويت.', 'Children\'s nurseries in Kuwait.'),
 'charities': ('charities', 'civil', '🤲', 'الجمعيات الخيرية والمبرات', 'Charities', 'الجمعيات الخيرية والمبرات في الكويت.', 'Charities and charitable foundations in Kuwait.'),
 'associations': ('associations', 'civil', '🤝', 'جمعيات النفع العام والاتحادات والنقابات', 'Public benefit associations and unions', 'جمعيات النفع العام والاتحادات والنقابات في الكويت.', 'Public benefit associations, federations and unions in Kuwait.'),
 'sports-clubs': ('sports-clubs', 'civil', '⚽', 'الأندية الرياضية', 'Sports clubs', 'الأندية الرياضية في الكويت.', 'Sports clubs in Kuwait.'),
 'cultural-centers': ('cultural-centers', 'civil', '🏛️', 'المراكز الثقافية والمتاحف', 'Cultural centres and museums', 'المراكز الثقافية والمتاحف في الكويت.', 'Cultural centres and museums in Kuwait.'),
 'embassies': ('embassies', 'civil', '🏳️', 'السفارات والبعثات', 'Embassies and missions', 'السفارات والبعثات في الكويت.', 'Embassies and missions in Kuwait.'),
 'international-organizations': ('international-organizations', 'civil', '🌐', 'المنظمات الدولية', 'International organizations', 'المنظمات الدولية في الكويت.', 'International organizations in Kuwait.'),
}
_DGOV = {'cap': ('العاصمة', 'Capital'), 'haw': ('حولي', 'Hawalli'), 'frw': ('الفروانية', 'Farwaniya'), 'ahm': ('الأحمدي', 'Ahmadi'), 'jah': ('الجهراء', 'Jahra'), 'mub': ('مبارك الكبير', 'Mubarak Al-Kabeer')}
_de = lambda t: _dh.escape(str(t if t is not None else ''), quote=True)
def _dnn(t):
    """the names' key: the same spelling rules as MIGNRM (site.py), and the company form words out"""
    t = re.sub(r'[\u064B-\u0652\u0640]', '', str(t or '').lower()); t = re.sub(r'[أإآ]', 'ا', t); t = t.replace('ة', 'ه').replace('ى', 'ي')
    t = re.sub(r'[^0-9a-z\u0621-\u064a]+', ' ', t)
    return re.sub(r'\s+', ' ', re.sub(r'\b(ش م ك ع?|ش م ك م|ش م ك|w l l|k s c p?|k p s c|k s c c|co|company|the|شركه)\b', ' ', t)).strip()

ORGS = [_dj.loads(l) for l in open(B + 'data/directory.jsonl', encoding='utf-8') if l.strip()]
_dkeys = lambda o: [o['d']] + (o.get('c') or [])
_dn = {}
for _o in ORGS:
    for _k in _dkeys(_o): _dn[_k] = _dn.get(_k, 0) + 1
DIR_ON = [k for k in DIRS if _dn.get(k, 0) >= DIR_MIN or (k in DIR_WHOLE and _dn.get(k))]
ORGS = [o for o in ORGS if any(k in DIR_ON for k in _dkeys(o))]
ORGBY = {o['id']: o for o in ORGS}
def _dmain(o): return next(k for k in _dkeys(o) if k in DIR_ON)
def _dhref(k): return DIRS[k][0] + '.html'
def _dlist(k): return sorted((o for o in ORGS if k in _dkeys(o)), key=lambda o: (0 if o.get('ar') else 1, -(1 if o.get('p') or o.get('e') else 0) if k in ('schools-international',) else 0, _dnn(o.get('ar') or o['en'])))

# ---- which tenders, awards and projects belong to which organisation: by its names, aliases and abbreviation, whole names only
def _dir_links():
    by = {}
    for o in ORGS:
        for n in [o.get('ar'), o.get('en'), o.get('ab')] + (o.get('al') or []):
            k = _dnn(n)
            if len(k) >= 3: by.setdefault(k, set()).add(o['id'])
    def find(*names):
        for n in names:
            n = str(n or '')
            for c in [n, re.sub(r'\([^)]*\)', ' ', n)] + re.findall(r'\(([^)]+)\)', n):
                for x in (c, re.sub(r'\s+(وشركاتها التابعة|and subsidiaries).*$', '', c.strip(), flags=re.I)):
                    h = by.get(_dnn(x))
                    if h and len(h) == 1: return next(iter(h))
        return ''
    L, miss = {}, {}
    def add(i, kind, row, name):
        if i: L.setdefault(i, {'t': [], 'a': [], 'j': []})[kind].append(row)
        elif name: miss[name] = miss.get(name, 0) + 1
    for t in _R.get('tenders', []):
        if not t: continue
        add(find(t.get('entity_ar'), t.get('entity_en')), 't', [t.get('ref') or '', t.get('title_ar') or '', t.get('title_en') or '', t.get('closing_date') or '', 'r' if t.get('category') == 'rfq' else 't', t.get('sector_ar') or ''], t.get('entity_ar'))
    for a in _R.get('awards', []):
        if not a or (a.get('market') or 'local') != 'local': continue
        add(find(a.get('awarding_entity_ar'), a.get('awarding_entity_en')), 'a', [a.get('title_ar') or '', a.get('title_en') or '', a.get('date') or '', a.get('winner_ar') or '', a.get('winner_en') or ''], a.get('awarding_entity_ar'))
        w = find(a.get('winner_ar'), a.get('winner_en'))
        if w: L.setdefault(w, {'t': [], 'a': [], 'j': []})['a'].append([a.get('title_ar') or '', a.get('title_en') or '', a.get('date') or '', a.get('winner_ar') or '', a.get('winner_en') or ''])
    for p in _json.loads(_pj[0][len('MIG.PROJECTS_REAL = '):].strip().rstrip(';')) if _pj else []:
        add(find(p[7]), 'j', [p[0], p[1]], p[7])
        for x in (p[8], p[9]):
            i = find(x)
            if i and [p[0], p[1]] not in L.get(i, {}).get('j', []): L.setdefault(i, {'t': [], 'a': [], 'j': []})['j'].append([p[0], p[1]])
    return L, miss
DLINK, _dmiss = _dir_links()
_dopen = lambda i: sorted(t[3] for t in DLINK.get(i, {}).get('t', []) if t[3] > _td)
# what an organisation published besides its open tenders (data/org-items.jsonl, tools/kw_data/build_org_items.py): awarded contracts, projects,
# supplier registration, investment offers, planned tenders. ITEMS: row by id; DITEM: rows by organisation
_ditw = lambda t: set(w for w in _dnn(t).split() if len(w) > 3)
ITEMS, DITEM = {}, {}
for _l in open(B + 'data/org-items.jsonl', encoding='utf-8'):
    if not _l.strip(): continue
    _x = _dj.loads(_l)
    if _x['o'] not in ORGBY: continue
    if _x['k'] == 'tender':  # an open tender another body issued for this one: the same tender, under this body too
        for _t in _R.get('tenders', []):
            if _t and _dnn(_t.get('title_ar')) == _dnn(_x['a']): DLINK.setdefault(_x['o'], {'t': [], 'a': [], 'j': []})['t'].append([_t.get('ref') or '', _t.get('title_ar') or '', _t.get('title_en') or _x['e'], _t.get('closing_date') or '', 't', _t.get('sector_ar') or '']); break
        continue
    if _x['k'] == 'award' and any(len(_ditw(_a[0]) & _ditw(_x['a'])) >= max(2, .6 * len(_ditw(_x['a']))) for _a in DLINK.get(_x['o'], {}).get('a', [])): continue
    ITEMS[_x['id']] = _x; DITEM.setdefault(_x['o'], []).append(_x)
for _v in DITEM.values(): _v.sort(key=lambda x: x.get('d', ''), reverse=True)
_DXK = {'award': 'a', 'project': 'j', 'expansion': 'g', 'qualified': 'j', 'registration': 'r', 'investment': 'i', 'upcoming': 'u'}
def _dxn(i):
    n = {}
    for x in DITEM.get(i, []): n[_DXK[x['k']]] = n.get(_DXK[x['k']], 0) + 1
    return n
_dxrow = lambda x: [_DXK[x['k']], x['a'], x['e'], x.get('d', ''), x.get('c', ''), x.get('v', ''), x.get('pa', ''), x.get('pe', ''), x.get('da', ''), x.get('de', ''), x.get('ct', '')]
COUNTS['N_ORGS'] = len(ORGS); COUNTS['N_DIRS'] = len(DIR_ON)

DIR_CSS = COMMON_CSS + '''
.dg { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.dc { background: var(--surface); border: 1px solid var(--line); border-radius: 16px; padding: 16px; color: var(--fg); display: flex; flex-direction: column; gap: 8px; min-width: 0; transition: transform .2s ease, border-color .2s ease; }
.dc:hover { transform: translateY(-3px); border-color: var(--green); }
.dc .top { display: flex; gap: 12px; align-items: flex-start; } .dc .av { width: 44px; height: 44px; border-radius: 12px; background: var(--green-soft); display: grid; place-items: center; font-size: 1.25rem; flex: none; }
.dc b { line-height: 1.6; overflow-wrap: anywhere; } .dc small { color: var(--muted); display: block; line-height: 1.6; overflow-wrap: anywhere; }
.dc .tg { display: flex; flex-wrap: wrap; gap: 6px; margin-top: auto; } .dc .tg span { font-size: .76rem; font-weight: 700; border-radius: 99px; padding: 3px 10px; background: var(--sunken); color: var(--muted); } .dc .tg .op { background: var(--green); color: #fff; }
.dpg { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; } .dpg button { min-width: 40px; border: 1px solid var(--line); background: var(--surface); color: var(--fg); border-radius: 10px; padding: 7px 11px; font: inherit; font-weight: 700; cursor: pointer; } .dpg .on { background: var(--green); color: #fff; border-color: var(--green); }
.dsib { display: flex; flex-wrap: wrap; gap: 8px; } .dsib a { border: 1px solid var(--line); border-radius: 99px; padding: 6px 14px; font-size: .86rem; font-weight: 700; color: var(--fg); background: var(--surface); } .dsib a.on { background: var(--green); color: #fff; border-color: var(--green); }
.dh2 { font-size: 1.25rem; font-weight: 800; margin: 6px 0 0; } .dt { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.dt a { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 14px; color: var(--fg); display: flex; gap: 10px; align-items: center; min-width: 0; } .dt a:hover { border-color: var(--green); } .dt i { font-style: normal; font-size: 1.35rem; } .dt span { min-width: 0; font-weight: 700; line-height: 1.5; flex: 1; } .dt b { color: var(--green); font-size: 1.15rem; }
@media (max-width: 960px) { .dg, .dt { grid-template-columns: repeat(2, minmax(0, 1fr)); } } @media (max-width: 600px) { .dg, .dt { grid-template-columns: 1fr; } }
'''
_DBL = 'if(window.MIGLANG==="en"){var _a=document.querySelectorAll("[data-l]");for(var _i=0;_i<_a.length;_i++)_a[_i].hidden=_a[_i].getAttribute("data-l")!=="en";}'
def _d2(fn): return '<div data-l="ar" class="dl2">%s</div><div data-l="en" class="dl2" hidden translate="no">%s</div>' % (fn(lambda a, e: a), fn(lambda a, e: e))
DIR_CSS += '.dl2 { display: flex; flex-direction: column; gap: 22px; } .dl2[hidden] { display: none; }\n'
def _dhero(img, crumbs, h1, p, acts=''):
    return '<section class="phero"><span class="bg" style="background-image:url(img/%s)"></span><div class="wrap"><nav class="crumb">%s</nav><h1>%s</h1><p>%s</p>%s</div></section>' % (img, ' › '.join(crumbs), h1, p, '<div class="acts">%s</div>' % acts if acts else '')
_DIMG = {'gov': 'm1.jpg', 'oil': 'm0.jpg', 'biz': 'm3.jpg', 'fin': 'm3.jpg', 'build': 'm3.jpg', 'trade': 'm2.jpg', 'ind': 'm4.jpg', 'health': 'm1.jpg', 'move': 'm0.jpg', 'edu': 'm1.jpg', 'school': 'm1.jpg', 'civil': 'm1.jpg'}
_dgrp = {g[0]: g for g in DIR_GROUPS}

# ---- one page per directory
_DL_JS = r'''
var EN = window.MIGLANG === "en", T = function (a, e) { return EN ? e : a; }, PER = 24, PG = 1, TD = MIGTODAY();
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
/* row: 0 id, 1 name ar, 2 name en, 3 sector ar, 4 sector en, 5 governorate, 6 contacts (1 phone, 2 e-mail, 4 website), 7 closing days of its open tenders, 8 other names, 9 address */
function nm(o) { return T(o[1] || o[2], o[2] || o[1]); } function nm2(o) { return T(o[1] ? o[2] : "", o[2] ? o[1] : ""); }
function open(o) { var n = 0; (o[7] || []).forEach(function (d) { if (d > TD) n++; }); return n; }
/* an organisation can have several activities («عقار، استثمار»): each is one choice of the filter, shown when at least two organisations share it */
function acts(o) { return String((EN ? (o[4] || o[3]) : (o[3] || o[4])) || "").split(/[،,؛;:]/).map(function (x) { return x.trim().replace(/^و(?=ال)/, "").replace(/^and /, ""); }).filter(Boolean); }
var AC = {}; D.forEach(function (o) { var u = {}; acts(o).forEach(function (x) { if (!u[x]) { u[x] = 1; AC[x] = (AC[x] || 0) + 1; } }); });
var S = Object.keys(AC).filter(function (x) { return AC[x] > 1 && AC[x] < D.length; }).sort(function (a, b) { return AC[b] - AC[a] || (a < b ? -1 : 1); }); if (S.length > 1) { $("#dS").innerHTML = '<option value="">' + T("كل الأنشطة", "All activities") + "</option>" + S.map(function (x) { return "<option>" + esc(x) + "</option>"; }).join(""); $("#dS").hidden = false; }
var GK = ["cap", "haw", "frw", "ahm", "jah", "mub"].filter(function (g) { return D.some(function (o) { return o[5] === g; }); });
if (GK.length > 1) { $("#dG").innerHTML = '<option value="">' + T("كل المحافظات", "All governorates") + "</option>" + GK.map(function (g) { return '<option value="' + g + '">' + GV[g][EN ? 1 : 0] + "</option>"; }).join(""); $("#dG").hidden = false; }
if (D.some(open)) $("#dO").hidden = false;
$("#dQ").placeholder = T("ابحث بالاسم أو النشاط…", "Search by name or activity…"); $("#dO").options[0].text = T("كل الجهات", "All organisations"); $("#dO").options[1].text = T("لديها فرص مفتوحة", "With open opportunities");
if (MIGHQ()) $("#dQ").value = MIGHQ();
function render() {
  var q = $("#dQ").value.trim(), g = $("#dG").value, s = $("#dS").value, op = $("#dO").value;
  var l = D.filter(function (o) { return (!g || o[5] === g) && (!s || acts(o).indexOf(s) > -1) && (!op || open(o)) && (!q || MIGHIT([o[1], o[2], o[3], o[4], o[8], o[9]].join(" "), q)); });
  l = l.map(function (o, i) { return [open(o) ? 0 : 1, i, o]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
  var P = Math.max(1, Math.ceil(l.length / PER)); if (PG > P) PG = P;
  $("#dC").textContent = l.length ? l.length.toLocaleString("en-US") + " " + T("جهة", l.length === 1 ? "organisation" : "organisations") : T("لا توجد نتائج مطابقة. جرّب كلمة أقصر.", "No matches. Try a shorter word.");
  $("#dL").innerHTML = l.slice((PG - 1) * PER, PG * PER).map(function (o) { var n = open(o), c = o[6];
    return '<a class="dc" href="org-' + o[0] + '"><div class="top"><span class="av">' + IC + '</span><div style="min-width:0"><b>' + esc(nm(o)) + "</b>" + (nm2(o) ? "<small>" + esc(nm2(o)) + "</small>" : "") + "</div></div>" + (T(o[3], o[4] || o[3]) ? "<small>" + esc(T(o[3], o[4] || o[3])) + "</small>" : "") +
      '<div class="tg">' + (n ? '<span class="op">' + T("الفرص المفتوحة: ", "Open opportunities: ") + n + "</span>" : "") + (o[5] ? "<span>📍 " + GV[o[5]][EN ? 1 : 0] + "</span>" : "") + (c ? "<span>" + (c & 1 ? "📞 " : "") + (c & 2 ? "✉️ " : "") + (c & 4 ? "🌐 " : "") + T("بيانات التواصل متاحة", "Contact details available") + "</span>" : "") + "</div></a>"; }).join("");
  var b = []; for (var i = 1; i <= P; i++) if (i === 1 || i === P || Math.abs(i - PG) < 3) b.push(i); else if (b[b.length - 1] !== 0) b.push(0);
  $("#dP").innerHTML = P > 1 ? b.map(function (i) { return i ? '<button type="button" data-p="' + i + '"' + (i === PG ? ' class="on" aria-current="page"' : "") + ">" + i + "</button>" : "<span>…</span>"; }).join("") : "";
}
$("#dP").addEventListener("click", function (e) { var b = e.target.closest("[data-p]"); if (!b) return; PG = +b.getAttribute("data-p"); render(); window.scrollTo({ top: $("#dF").getBoundingClientRect().top + window.scrollY - 90, behavior: "smooth" }); });
$("#dQ").addEventListener("input", function () { PG = 1; render(); }); ["#dG", "#dS", "#dO"].forEach(function (i) { $(i).addEventListener("change", function () { PG = 1; render(); }); });
window.addEventListener("hashchange", function () { if (MIGHQ()) { $("#dQ").value = MIGHQ(); PG = 1; render(); } });
render();
'''
def _dflag(o): return (1 if o.get('p') else 0) | (2 if o.get('e') else 0) | (4 if o.get('s') else 0)
_djs = lambda v: _dj.dumps(v, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
for _k in DIR_ON:
    _a, _g, _ic, _dA, _dE, _la, _le = DIRS[_k]
    if _a in PAGES and _a != 'agencies': raise SystemExit('directory address already used: ' + _a)
    _l = _dlist(_k); _sib = [x for x in DIR_ON if DIRS[x][1] == _g]
    _rows = [[o['id'], o.get('ar', ''), o.get('en', ''), o.get('sa', ''), o.get('se', ''), o.get('g', ''), _dflag(o), _dopen(o['id']), ' '.join([o.get('ab', '')] + (o.get('al') or [])).strip(), o.get('ad', '')] for o in _l]
    _head = _d2(lambda T: _dhero(_DIMG[_g], ['<a href="home.html">%s</a>' % T('الرئيسية', 'Home'), '<a href="directory.html">%s</a>' % T('دليل الجهات', 'Directory'), T(_dA, _dE)], T(_dA, _dE), T(_la, _le),
        '<a class="btn btn-gold" href="tenders.html">%s</a><a class="btn" style="background:rgba(255,255,255,.14);color:#fff" href="directory.html">%s</a>' % (T('المناقصات المفتوحة', 'Open tenders'), T('كل الأدلة', 'All directories'))))
    PAGES[_a] = (_dA + ' في الكويت – دليل الجهات | صنع في الكويت', 'dir', DIR_CSS, _head + '<main class="wrap pbody2" id="top" translate="no">' + (_d2(lambda T: '<nav class="dsib">%s</nav>' % ''.join('<a href="%s"%s>%s %s</a>' % (_dhref(x), ' class="on"' if x == _k else '', DIRS[x][2], T(DIRS[x][3], DIRS[x][4])) for x in _sib)) if len(_sib) > 1 else '') +
        '<div class="tools2" id="dF"><input type="search" id="dQ" aria-label="بحث"><select id="dG" aria-label="المحافظة" hidden></select><select id="dS" aria-label="النشاط" hidden></select><select id="dO" aria-label="الفرص" hidden><option value=""></option><option value="1"></option></select></div>'
        '<p class="muted" id="dC" style="margin:0" aria-live="polite"></p><div class="dg" id="dL">' + ''.join('<a class="dc" href="org-%s.html"><b>%s</b></a>' % (o['id'], _de(o.get('ar') or o['en'])) for o in _l) + '</div><nav class="dpg" id="dP"></nav></main>',
        _DBL + 'var IC=' + _djs(_ic) + ',GV=' + _djs(_DGOV) + ',D=' + _djs(_rows) + ';' + _DL_JS)
    PAGE_GATES.pop(_a, None); HEROS.pop(_a, None)
    PAGE_SEO[_a] = {'desc': '%s عدد الجهات: %d.' % (_la, len(_l)), 'kw': _dA + ', دليل الجهات في الكويت, ' + _dE, 'parents': [('دليل الجهات', 'directory.html')], 'ld': [{"@type": "ItemList", "name": _dA, "numberOfItems": len(_l), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": PURL('org-' + o['id']), "name": o.get('ar') or o['en']} for i, o in enumerate(_l[:50])]}],
                    'en': True, 't_en': _dE + ' in Kuwait – Directory | Made in Kuwait Gate', 'd_en': _le, 'src': ['data/directory.jsonl', 'directory.part.py']}

# ---- the hub
def _dhub(T):
    s = ''
    for g, ic, ga, ge in DIR_GROUPS:
        ks = [k for k in DIR_ON if DIRS[k][1] == g]
        if not ks: continue
        ti = ''.join('<a href="%s"><i>%s</i><span>%s</span><b class="num">%d</b></a>' % (_dhref(k), DIRS[k][2], T(DIRS[k][3], DIRS[k][4]), _dn[k]) for k in ks)
        if g == 'ind': ti = '<a href="factories.html"><i>🏭</i><span>%s</span><b class="num">{{N_DIR}}</b></a>' % T('المصانع الكويتية', 'Kuwaiti factories') + ti
        s += '<section style="display:flex;flex-direction:column;gap:12px" id="%s%s"><h2 class="dh2">%s %s</h2><div class="dt">%s</div></section>' % (g, T('', '-en'), ic, T(ga, ge), ti)
    return s
PAGES['directory'] = ('دليل الجهات والشركات في الكويت – صنع في الكويت', 'dir', DIR_CSS, _d2(lambda T: _dhero('m1.jpg', ['<a href="home.html">%s</a>' % T('الرئيسية', 'Home'), T('دليل الجهات', 'Directory')], T('دليل الجهات والشركات في الكويت', 'Directory of organisations in Kuwait'),
    T('الوزارات والهيئات والقطاع النفطي والشركات القابضة والبنوك والجمعيات التعاونية والجامعات والمدارس والمستشفيات وغيرها، ولكل جهة ملفها وفرصها المفتوحة.', 'Ministries, authorities, the oil sector, holding companies, banks, cooperative societies, universities, schools, hospitals and more, each with its profile and its open opportunities.'))) +
    '<main class="wrap pbody2" id="top" translate="no"><div class="tools2"><input type="search" id="hQ" aria-label="بحث"></div><p class="muted" id="hC" style="margin:0" aria-live="polite"></p><div class="dg" id="hL"></div><div id="hG">' + _d2(_dhub) + '</div></main>',
    _DBL + r'''
var EN = window.MIGLANG === "en"; $("#hQ").placeholder = EN ? "Search every directory: ministry, university, bank…" : "ابحث في كل الأدلة: وزارة، جامعة، بنك…";
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
function run() {
  var q = $("#hQ").value.trim(), on = MIGNRM(q).length > 1, l = on ? MIGDIR.orgs.filter(function (o) { return MIGHIT([o[1], o[2], o[4], MIGDIR.name(o[3])].join(" "), q); }) : [];
  $("#hG").hidden = on; $("#hC").textContent = !on ? "" : l.length ? l.length.toLocaleString("en-US") + (EN ? " results" : " نتيجة") + (l.length > 60 ? (EN ? ", the first 60 shown" : "، المعروض أول 60") : "") : (EN ? "No matches. Try a shorter word." : "لا توجد نتائج مطابقة. جرّب كلمة أقصر.");
  $("#hL").innerHTML = l.slice(0, 60).map(function (o) { return '<a class="dc" href="org-' + o[0] + '"><b>' + esc(EN ? o[2] || o[1] : o[1] || o[2]) + "</b><small>" + esc(MIGDIR.name(o[3])) + "</small></a>"; }).join("");
}
$("#hQ").addEventListener("input", run); if (MIGHQ()) $("#hQ").value = MIGHQ(); run(); window.addEventListener("hashchange", function () { if (MIGHQ()) { $("#hQ").value = MIGHQ(); run(); } });
''')
PAGE_SEO['directory'] = {'desc': 'دليل الجهات والشركات في الكويت: %d جهة في %d دليلاً، من الوزارات والهيئات إلى الشركات القابضة والبنوك والجمعيات التعاونية والجامعات والمستشفيات.' % (len(ORGS), len(DIR_ON)), 'kw': 'دليل الجهات الحكومية الكويت, الوزارات, الشركات القابضة, الجامعات', 'parents': [], 'ld': [], 'en': True,
                         't_en': 'Directory of organisations in Kuwait | Made in Kuwait Gate', 'd_en': '%d organisations in %d directories: ministries, authorities, holding companies, banks, cooperative societies, universities and hospitals in Kuwait.' % (len(ORGS), len(DIR_ON)), 'src': ['data/directory.jsonl', 'directory.part.py']}

# the home page's tiles (home2.part.html <!--DIRTILES-->)
DIR_HOME = '<style>.dt{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.dt a{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px;color:var(--fg);display:flex;gap:10px;align-items:center;min-width:0}.dt a:hover{border-color:var(--green)}.dt i{font-style:normal;font-size:1.35rem}.dt span{min-width:0;font-weight:700;line-height:1.5;flex:1}.dt b{color:var(--green);font-size:1.15rem}@media (max-width:960px){.dt{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:420px){.dt{gap:8px}.dt a{padding:11px;gap:7px;font-size:.86rem}}</style><div class="dt">%s</div>' % ''.join(
    '<a href="%s"><i>%s</i><span>%s</span><b class="num">%d</b></a>' % (_dhref(k), DIRS[k][2], DIRS[k][3], _dn[k]) for k in ('ministries', 'authorities', 'agencies', 'oil', 'holding', 'listed', 'banks', 'coops', 'private-universities', 'private-hospitals', 'hotels', 'schools-international') if k in DIR_ON)
if '<!--DIRTILES-->' not in pages['home'][3]: raise SystemExit('home: no place for the directory tiles')
t = pages['home']; pages['home'] = (t[0], t[1], t[2], t[3].replace('<!--DIRTILES-->', DIR_HOME), t[4])

# ---- one page per organisation, /dir-index.js, and the members' part (OUT/_dir.json → functions/_gen/dir.js in deploy/build.sh)
_DO_JS = r'''
(function () { var EN = window.MIGLANG === "en", T = function (a, e) { return EN ? e : a; }, B = document.getElementById("dM"), ID = B.getAttribute("data-id"), tok = "";
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
var td = MIGTODAY(), cd = (B.getAttribute("data-c") || "").split(",").filter(function (d) { return d && d > td; }), X = JSON.parse(B.getAttribute("data-x") || "{}"), na = +B.getAttribute("data-a") + (X.a || 0), nj = +B.getAttribute("data-j") + (X.j || 0), fl = +B.getAttribute("data-f");
function card(t, h) { return '<div class="card2"><h2>' + t + "</h2>" + h + "</div>"; }
var have = [fl & 1 ? "📞 " + T("هاتف", "Phone") : "", fl & 2 ? "✉️ " + T("بريد إلكتروني", "E-mail") : "", fl & 4 ? "🌐 " + T("موقع إلكتروني", "Website") : ""].filter(Boolean);
var reg = (window.MIGOPP ? MIGOPP.href("tenders") : "register.html#plans");
function locked() {
  var h = "";
  if (cd.length) h += card(T("المناقصات وطلبات الأسعار المفتوحة", "Open tenders and requests for quotation") + ' <b class="num" style="color:var(--green)">' + cd.length + "</b>", "<p>" + T("أقرب موعد إغلاق: ", "Nearest closing date: ") + '<b class="num">' + cd[0] + "</b></p>");
  if (na) h += card(T("ترسيات معلنة", "Announced awards") + ' <b class="num" style="color:var(--green)">' + na + "</b>", "<p>" + T("العقود المعلنة المرتبطة بهذه الجهة.", "Announced contracts linked to this organisation.") + "</p>");
  if (nj) h += card(T("مشاريع", "Projects") + ' <b class="num" style="color:var(--green)">' + nj + "</b>", "<p>" + T("مشاريع مرتبطة بهذه الجهة.", "Projects linked to this organisation.") + "</p>");
  if (X.u) h += card(T("مناقصات قادمة", "Planned tenders"), "<p>" + T("أعلنت الجهة عن مناقصات مخططة لم تُطرح بعد.", "The organisation has announced planned tenders not issued yet.") + "</p>");
  if (X.r) h += card(T("تسجيل الموردين", "Supplier registration"), "<p>" + T("تستقبل الجهة طلبات تسجيل الموردين.", "The organisation takes supplier registrations.") + "</p>");
  if (X.i) h += card(T("فرص استثمار وشراكة", "Investment and partnership offers") + ' <b class="num" style="color:var(--green)">' + X.i + "</b>", "<p>" + T("عروض أعلنتها الجهة.", "Offers the organisation has announced.") + "</p>");
  if (X.g) h += card(T("توسعات واستثمارات", "Expansion and investments") + ' <b class="num" style="color:var(--green)">' + X.g + "</b>", "<p>" + T("توسعات أعلنتها الجهة.", "Expansion the organisation has announced.") + "</p>");
  h += card(T("بيانات التواصل", "Contact details"), have.length ? '<div class="gpchips">' + have.map(function (x) { return "<span>" + x + "</span>"; }).join("") + "</div>" : '<p class="muted">' + T("لا توجد بيانات تواصل منشورة مؤكدة لهذه الجهة حتى الآن.", "No confirmed published contact details for this organisation yet.") + "</p>");
  if (cd.length || na || nj || X.u || X.r || X.i || X.g || have.length) h += '<div class="card2" style="background:var(--green-soft)"><b>🔒 ' + T("التفاصيل لأعضاء المنصة", "Details are for members") + "</b><p>" + T("يفتح الاشتراك عناوين الفرص وتفاصيلها وبيانات التواصل مع الجهة.", "Membership opens the opportunities, their details and the organisation's contact details.") + '</p><a class="btn btn-gold" style="align-self:flex-start" href="' + reg + '">' + T("سجّل الآن", "Register now") + "</a></div>";
  B.innerHTML = h;
}
function list(l) { return '<div style="display:flex;flex-direction:column">' + l.join("") + "</div>"; }
function li(href, t, s) { return '<a class="drow"' + (href ? ' href="' + href + '"' : "") + "><b>" + esc(t) + "</b>" + (s ? "<small>" + esc(s) + "</small>" : "") + "</a>"; }
/* a title the source gave in Arabic only: its English from the site's dictionary */
function TR(s) { return EN && s && window.MIGTR ? MIGTR(s) : s; }
function full(j) {
  var h = "", t = (j.t || []).filter(function (x) { return x[3] > td; }).sort(function (a, b) { return a[3] < b[3] ? -1 : 1; });
  var c = ""; if (j.p) c += "<dt>" + T("الهاتف", "Phone") + '</dt><dd dir="ltr" style="text-align:start">' + esc(j.p) + "</dd>"; if (j.e) c += "<dt>" + T("البريد", "E-mail") + '</dt><dd><a href="mailto:' + esc(j.e) + '" dir="ltr">' + esc(j.e) + "</a></dd>";
  if (j.s) c += "<dt>" + T("الموقع", "Website") + '</dt><dd><a href="' + esc(j.s) + '" target="_blank" rel="nofollow noopener" dir="ltr" style="word-break:break-all">' + esc(j.s.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "")) + "</a></dd>";
  h += card(T("بيانات التواصل", "Contact details"), c ? '<dl class="cpf">' + c + "</dl>" : '<p class="muted">' + T("لا توجد بيانات تواصل منشورة مؤكدة لهذه الجهة حتى الآن.", "No confirmed published contact details for this organisation yet.") + "</p>");
  if (t.length) h += card(T("المناقصات وطلبات الأسعار المفتوحة", "Open tenders and requests for quotation") + ' <b class="num" style="color:var(--green)">' + t.length + "</b>", list(t.slice(0, 40).map(function (x) { return li((x[4] === "r" ? "rfqs.html" : "tenders.html") + (x[0] ? "#no-" + encodeURIComponent(x[0]) : "#q=" + encodeURIComponent(x[1])), T(x[1], x[2] || TR(x[1])), "⏳ " + x[3]); })) + (t.length > 40 ? '<p class="muted">' + T("المعروض أقرب 40 موعداً.", "The 40 nearest closing dates are shown.") + "</p>" : ""));
  var xs = function (k) { return (j.x || []).filter(function (x) { return x[0] === k; }).map(function (x) { var pt = T(x[6], x[7] || TR(x[6])), dt = T(x[8], x[9] || TR(x[8]));
    return '<div class="drow"><b>' + esc(T(x[1], x[2])) + "</b>" + ([x[3], pt, x[5]].filter(Boolean).length ? "<small>" + esc([x[3], pt, x[5]].filter(Boolean).join(" · ")) + "</small>" : "") + (dt ? "<small>" + esc(dt) + "</small>" : "") + (x[4] ? "<small>⏳ " + esc(x[4]) + "</small>" : "") + (x[10] && k !== "a" ? '<small dir="ltr" style="text-align:start">' + esc(x[10]) + "</small>" : "") + "</div>"; }); };
  var xr = xs("r"), xu = xs("u"), xi = xs("i"), xa = xs("a"), xj = xs("j");
  if (xr.length) h += card(T("تسجيل الموردين", "Supplier registration"), list(xr)); if (xu.length) h += card(T("مناقصات قادمة", "Planned tenders"), list(xu)); if (xi.length) h += card(T("فرص استثمار وشراكة", "Investment and partnership offers"), list(xi));
  if ((j.a || []).length + xa.length) h += card(T("ترسيات معلنة", "Announced awards") + ' <b class="num" style="color:var(--green)">' + ((j.a || []).length + xa.length) + "</b>", list((j.a || []).map(function (x) { return li("", T(x[0], x[1] || TR(x[0])), [x[2], T(x[3], x[4] || TR(x[3]))].filter(Boolean).join(" · ")); }).concat(xa)));
  if ((j.j || []).length + xj.length) h += card(T("مشاريع", "Projects") + ' <b class="num" style="color:var(--green)">' + ((j.j || []).length + xj.length) + "</b>", list((j.j || []).map(function (x) { return li("project.html#" + x[0], TR(x[1]), ""); }).concat(xj)));
  var xg = xs("g"); if (xg.length) h += card(T("توسعات واستثمارات", "Expansion and investments"), list(xg));
  B.innerHTML = h;
}
locked();
try { tok = localStorage.getItem("mig-tok") || ""; } catch (e) {}
if (tok && window.MIGPLAN && MIGPLAN.can && MIGPLAN.can("tenders")) { var x = new XMLHttpRequest(); x.open("GET", "/api/dir?id=" + encodeURIComponent(ID), true); x.setRequestHeader("Authorization", "Bearer " + tok); x.timeout = 20000;
  x.onload = function () { var j = null; try { j = JSON.parse(x.responseText); } catch (e) {} if (x.status === 200 && j && j.ok) full(j); }; x.send(); }
})();
'''
def build_orgs(OUT):
    css = pages['company'][2] + DIR_CSS + '''.gpchips { display: flex; flex-wrap: wrap; gap: 6px; } .gpchips span, .gpchips a { background: var(--sunken); border-radius: 999px; padding: 5px 12px; font-size: .86rem; color: var(--fg); } .gpchips a { color: var(--green); font-weight: 700; }
.drow { display: flex; flex-direction: column; gap: 2px; padding: 10px 0; border-top: 1px solid var(--line); color: var(--fg); } .drow:first-child { border-top: 0; } .drow b { line-height: 1.7; font-size: .95rem; } .drow small { color: var(--muted); } a.drow[href]:hover b { color: var(--green); } .cph .lgx { background: #fff; font-size: 2rem; }
.cph .dl2 { display: block; } .cph .dl2[hidden] { display: none; }
'''
    js = '<script>(function(){' + _DBL + '})();' + _DO_JS + '</script>'
    kids = {}
    for o in ORGS:
        if o.get('par') in ORGBY: kids.setdefault(o['par'], []).append(o)
    byname = {}
    for o in ORGS:
        for n in (o.get('ar'), o.get('en')):
            if n: byname.setdefault(_dnn(n), o['id'])
    gen, idx = {}, []
    for o in ORGS:
        i, k = o['id'], _dmain(o); key = 'org-' + i; D_ = DIRS[k]; L = DLINK.get(i) or {}
        cd = _dopen(i); ks = [x for x in _dkeys(o) if x in DIR_ON]
        nm = lambda EN: (o.get('en') or o.get('ar')) if EN else (o.get('ar') or o['en'])
        def block(lng):
            EN = lng == 'en'; T = (lambda a, e: e) if EN else (lambda a, e: a)
            other = (o.get('ar') if o.get('en') else '') if EN else (o.get('en') if o.get('ar') else '')
            f = ''.join('<dt>%s</dt><dd>%s</dd>' % (a, b) for a, b in [
                (T('نوع الجهة', 'Type'), ' · '.join('<a href="%s">%s</a>' % (_dhref(x), _de(T(DIRS[x][3], DIRS[x][4]))) for x in ks)),
                (T('الاختصار', 'Abbreviation'), _de(o.get('ab'))), (T('النشاط', 'Activity'), _de(T(o.get('sa'), o.get('se') or o.get('sa')))), (T('المنهج', 'Curriculum'), _de(o.get('cu')) if not EN else ''), (T('الشركة المالكة', 'Owning company'), _de(o.get('co'))),
                (T('المحافظة', 'Governorate'), _de(T(*_DGOV[o['g']])) if o.get('g') else ''), (T('العنوان', 'Address'), _de(o.get('ad'))),
                (T('الجهة الأم', 'Parent organisation'), '<a href="org-%s.html">%s</a>' % (o['par'], _de((ORGBY[o['par']].get('en') if EN else ORGBY[o['par']].get('ar')) or ORGBY[o['par']].get('ar') or ORGBY[o['par']]['en'])) if o.get('par') in ORGBY else '')] if b)
            about = T(o.get('aa'), o.get('ae')) or ''
            sub = ''
            if o.get('sub') or kids.get(i):
                seen, ch = set(), ''
                for c in kids.get(i, []):
                    seen.add(_dnn(c.get('en'))); seen.add(_dnn(c.get('ar'))); ch += '<a href="org-%s.html">%s</a>' % (c['id'], _de((c.get('en') if EN else c.get('ar')) or c.get('ar') or c['en']))
                for s in o.get('sub') or []:
                    if _dnn(s) in seen: continue
                    j = byname.get(_dnn(s)); ch += '<a href="org-%s.html">%s</a>' % (j, _de((ORGBY[j].get('en') if EN else ORGBY[j].get('ar')) or s)) if j and j != i else '<span>%s</span>' % _de(s)
                sub = '<div class="card2"><h2>%s</h2><div class="gpchips">%s</div></div>' % (T('الجهات والشركات التابعة', 'Subsidiaries and affiliated bodies'), ch)
            sim = [x for x in _dby[k] if x is not o]; at = _dpos[k].get(i, 0); sim = list({x['id']: x for x in sim[at:at + 6] + sim[:6]}.values())[:6]
            simh = '<div class="card2"><h2>%s</h2><div class="gpchips">%s</div><a class="btn btn-line btn-sm" style="align-self:flex-start" href="%s">%s</a></div>' % (T('جهات أخرى في ', 'More in ') + _de(T(D_[3], D_[4])), ''.join('<a href="org-%s.html">%s</a>' % (x['id'], _de((x.get('en') if EN else x.get('ar')) or x.get('ar') or x['en'])) for x in sim), _dhref(k), T('الدليل كاملاً', 'The full directory')) if sim else ''
            claim = 'register.html?claim=%s&n=%s#form' % (_up.quote('/' + key, safe=''), _up.quote(nm(EN)[:160], safe=''))
            hero = '<section class="phero cph"><span class="bg" style="background-image:url(img/%s)"></span><div class="wrap"><nav class="crumb"><a href="home.html">%s</a> › <a href="directory.html">%s</a> › <a href="%s">%s</a></nav><div class="row"><span class="lgx">%s</span><div style="min-width:0"><h1 style="margin:0">%s</h1>%s</div></div></div></section>' % (
                _DIMG[D_[1]], T('الرئيسية', 'Home'), T('دليل الجهات', 'Directory'), _dhref(k), _de(T(D_[3], D_[4])), D_[2], _de(nm(EN)), '<p>%s</p>' % _de(other) if other else '')
            body = ('<div class="card2"><h2>%s</h2><p class="desc">%s</p></div>' % (T('عن الجهة', 'About'), _de(about)) if about else '') + '<div class="card2"><h2>%s</h2><dl class="cpf">%s</dl></div>' % (T('بيانات الجهة', 'Details'), f) + sub
            tail = simh + '<div class="card2"><h2>%s</h2><p class="muted" style="font-size:.9rem">%s</p><a class="btn btn-line" style="align-self:flex-start" href="%s" rel="nofollow">%s</a></div>' % (T('هل تمثّل هذه الجهة؟', 'Do you represent this organisation?'), T('سجّل في المنصة لتحديث بياناتها.', 'Register on the platform to update its details.'), _de(claim), T('تحديث البيانات', 'Update the details'))
            return hero, body, tail
        a, e = block('ar'), block('en')
        w = lambda n: '<div data-l="ar" class="dl2" style="gap:16px">%s</div><div data-l="en" class="dl2" style="gap:16px" hidden translate="no">%s</div>' % (a[n], e[n])
        body = '<div data-l="ar">%s</div><div data-l="en" hidden translate="no">%s</div>' % (a[0], e[0]) + ('<main class="wrap pbody2" id="top"><div class="cpg"><div style="display:flex;flex-direction:column;gap:16px;min-width:0">%s</div><aside id="dM" translate="no" style="display:flex;flex-direction:column;gap:14px" data-id="%s" data-c="%s" data-a="%d" data-j="%d" data-f="%d" data-x="%s"></aside></div>%s</main>' % (w(1), i, ','.join(cd), len(L.get('a', [])), len(L.get('j', [])), _dflag(o), _de(_dj.dumps(_dxn(i), separators=(',', ':'))), w(2)))
        thin = not (o.get('aa') or o.get('ad') or cd or DITEM.get(i) or _dflag(o) or o.get('ab') or o.get('par'))
        org = {"@type": "GovernmentOrganization" if D_[1] == 'gov' else "School" if D_[1] == 'school' else "Organization", "@id": PURL(key) + '#org', "name": o.get('ar') or o['en'], "alternateName": o.get('en') if o.get('ar') and o.get('en') else None, "description": o.get('aa') or None, "address": {"@type": "PostalAddress", "addressCountry": "KW"}}
        PAGE_SEO[key] = {'desc': ('%s — %s' % (nm(False), o.get('aa') or D_[5]))[:300], 'kw': ', '.join(x for x in (o.get('ar'), o.get('en'), o.get('ab'), D_[3]) if x), 'parents': [('دليل الجهات', 'directory.html'), (D_[3], _dhref(k))], 'ld': [{x: y for x, y in org.items() if y}], 'main': PURL(key) + '#org', 'en': True,
                         't_en': '%s – %s in Kuwait | Made in Kuwait Gate' % (nm(True), D_[4]), 'd_en': ('%s. %s' % (nm(True), o.get('ae') or D_[6]))[:300], 'src': ['data/directory.jsonl', 'directory.part.py'], 'noindex': thin}
        open(OUT + key + '.html', 'w', encoding='utf-8').write(fill_counts(page('%s – %s | صنع في الكويت' % (_de(nm(False)), D_[3]), 'dir', css, body, js, main=False, key=key), key))
        PROFILE_KEYS.append(key)
        m = {x: o[x] for x in 'pes' if o.get(x)}
        for x in 'taj':
            v = [r for r in L.get(x, []) if x != 't' or r[3] > _td]
            if v: m[x] = v
        if DITEM.get(i): m['x'] = [_dxrow(x) for x in DITEM[i]]
        for x in DITEM.get(i, []): gen['x-' + x['id']] = {'x': [_dxrow(x)], 'o': [i, o.get('ar', ''), o.get('en', '')]}
        gen[i] = m; idx.append([i, o.get('ar', ''), o.get('en', ''), k, ' '.join([o.get('ab', '')] + (o.get('al') or [])).strip()] + ([sorted(r[3] for r in m['t'])] if m.get('t') else []))
    _dj.dump(gen, open(OUT + '_dir.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    open(OUT + 'dir-index.js', 'w', encoding='utf-8').write('/* generated by directory.part.py: the names of the directory, for the hub and the search page */\nwindow.MIGDIR={orgs:' + _djs(idx) + ',dirs:' + _djs({k: [DIRS[k][3], DIRS[k][4], DIRS[k][0]] for k in DIR_ON}) + ',name:function(k){var d=this.dirs[k];return d?d[window.MIGLANG==="en"?1:0]:""}};\n')
    print('directory: %d organisations, %d directories; linked: %d bodies, %d tenders, %d awards, %d projects; no body found for %s' % (len(ORGS), len(DIR_ON), len(DLINK), sum(len(x['t']) for x in DLINK.values()), sum(len(x['a']) for x in DLINK.values()), sum(len(x['j']) for x in DLINK.values()), sorted(_dmiss.items(), key=lambda x: -x[1])[:12]))
_dby = {k: _dlist(k) for k in DIR_ON}
_dpos = {k: {o['id']: n for n, o in enumerate(v)} for k, v in _dby.items()}
