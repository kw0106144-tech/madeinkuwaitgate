# -*- coding: utf-8 -*-
"""The open Kuwait tenders our tenders platform holds and this site lacks → new-tenders.json for tools/daily_media/merge.py (which checks,
de-duplicates and locks every source), and details.json for --details, which puts the description, the work, the fee / bond lines and the
buyer's contacts on the merged rows (members only: tools/opps_split.mjs LOCK.rt). khaled 2026-12-22: every body with its opportunities.
   python3 -I tools/kw_data/import_tenders.py <export.json> <dir>            then merge.py . <dir>
   python3 -I tools/kw_data/import_tenders.py --details <dir>"""
import json, re, sys, os, datetime
P = 'data/real.js'; TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime('%Y-%m-%d')
def load():
    s = open(P, encoding='utf-8').read(); i = s.index('window.REAL=') + 12; d, e = json.JSONDecoder().raw_decode(s[i:]); return s, i, e, d
def save(s, i, e, d): open(P, 'w', encoding='utf-8').write(s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + e:])
C = lambda t: re.sub(r'\s+', ' ', str(t or '')).strip()
K = lambda t: re.sub(r'[\W_]+', '', re.sub('[أإآ]', 'ا', C(t).lower()).replace('ة', 'ه').replace('ى', 'ي'))
if sys.argv[1] == '--details':
    det = json.load(open(os.path.join(sys.argv[2], 'details.json'), encoding='utf-8')); s, i, e, R = load(); n = 0
    for t in R['tenders']:
        x = det.get(K(t.get('ref')) + '|' + K(t.get('entity_ar')))
        if x and 'details_ar' not in t: t.update({k: v for k, v in x.items() if v}); n += 1
    save(s, i, e, R); print('details on %d tenders of %d' % (n, len(det))); sys.exit()
SEC = {'energy': ('الكهرباء والطاقة', 'Electricity and energy'), 'technology': ('تقنية المعلومات', 'Information technology'), 'operations': ('الصيانة والخدمات', 'Maintenance and services'), 'construction': ('أعمال البناء والمقاولات', 'Construction and contracting'),
       'trade': ('توريدات عامة', 'General supplies'), 'manufacturing': ('المعدات الصناعية', 'Industrial equipment'), 'logistics': ('المركبات والنقل', 'Vehicles and transport'), 'professional': ('الخدمات الاستشارية والمهنية', 'Consulting and professional services'),
       'health': ('المعدات الطبية', 'Medical equipment'), 'agriculture': ('الزراعة والري', 'Agriculture and irrigation'), 'education': ('الخدمات التعليمية', 'Education services'), 'media': ('الإعلام والطباعة', 'Media and printing')}
WORD = [(r'كاميرا|كشف معادن|المتفجرات|مراقبة تلفزيون|CCTV|أنظمة أمنية|الأنظمة الأمنية|بوابات أمنية|كشف المعادن', ('الأنظمة الأمنية', 'Security systems')), (r'حراسة|أمن وحراسة', ('الأمن والحراسة', 'Security and guarding')), (r'نظافة|تنظيف', ('النظافة', 'Cleaning')),
        (r'أثاث', ('الأثاث', 'Furniture')), (r'تكييف|تبريد', ('التكييف والتبريد', 'Air conditioning and cooling')), (r'أدوية|دواء', ('الأدوية والطبي', 'Medicines and medical')), (r'حريق|إطفاء', ('معدات السلامة ومكافحة الحريق', 'Safety and firefighting equipment')),
        (r'مضخ', ('المضخات وقطع غيارها', 'Pumps and spare parts')), (r'كابل|كيبل', ('الكابلات والأعمال الكهربائية', 'Cables and electrical works')), (r'زراع|تشجير|ري ', ('الزراعة والري', 'Agriculture and irrigation')), (r'أغذية|غذائية|تغذية|وجبات', ('الأغذية والتموين', 'Food and catering'))]
GOV = {'العاصمة': 'CAP', 'حولي': 'HAW', 'الفروانية': 'FAR', 'الأحمدي': 'AHM', 'الجهراء': 'JAH', 'مبارك الكبير': 'MUB'}
SEMI = re.compile(r'نفط|بترول|البترولية')
s, i, e, R = load(); T = R['tenders']; have = set()
for t in T:
    have.update(re.findall(r'\d{6,}', '%s %s' % (t.get('ref'), t.get('title_original')))); have.add(K(t.get('ref')) + '|' + K(t.get('entity_ar'))); have.add(K(t.get('title_ar')))
out, det, why = [], {}, {}
def no(x): why[x] = why.get(x, 0) + 1
for r in json.load(open(sys.argv[1], encoding='utf-8'))['records']:
    if r.get('duplicate_of'): no('duplicate there'); continue
    if r['closing'] <= TODAY: no('closes today or closed'); continue
    if r['type'] != 'government': no('oil portal rows (read here daily)'); continue
    num, ent = C(r['number']), C(r['buyer_ar']).replace('القصّر', 'القصر')
    if not num: no('no number'); continue
    if any(x in have for x in re.findall(r'\d{6,}', num)) or K(num) + '|' + K(ent) in have or K(r['title_ar']) in have: no('already here'); continue
    src = next((u for u in r['internal_source'] if u.startswith('https://') and ' ' not in u), '')
    if not src: src = 'https://capt.gov.kw/ar/tenders/opening-tenders/' if any('CAPT' in str(c[1]) for c in r['contacts']) else ''
    if not src: no('no source page'); continue
    ta, te = C(r['title_ar']).strip(' .'), C(r['title_en']).strip(' .')
    sec = next((v for k, v in WORD if re.search(k, ta)), SEC[r['sector']])
    g = re.search(r'(?:محافظة|بمنطقة|منطقة)\s+(العاصمة|حولي|الفروانية|الأحمدي|الجهراء|مبارك الكبير)', ta)
    out.append({'ref': num, 'kind': 'semi-gov' if SEMI.search(ent) else 'gov', 'title_ar': ta, 'title_en': te, 'title_original': ta, 'entity_ar': ent, 'entity_en': C(r['buyer_en']), 'region_code': GOV[g.group(1)] if g else '',
                'sector_ar': sec[0], 'sector_en': sec[1], 'publish_date': r['published'], 'closing_date': r['closing'], 'procurement_type': '', 'source_url': src, 'category': 'tender'})
    c = {k: C(v) for k, v in r['contacts']}; f = lambda t: re.sub(r'https?://\S+', '', C(t)).strip()
    w, we = f(r['work_ar']), f(r['work_en'])
    det[K(num) + '|' + K(ent)] = {'details_ar': w, 'details_en': we, 'contact_docs': f(c.get('Documents & Enquiries') or c.get('Submission & Enquiries')), 'contact_phone': f(c.get('Phone')), 'contact_email': f(c.get('Email')), 'contact_address': f(c.get('Address'))}
    have.add(K(num) + '|' + K(ent)); have.add(K(ta))
os.makedirs(sys.argv[2], exist_ok=True)
json.dump(out, open(os.path.join(sys.argv[2], 'new-tenders.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(det, open(os.path.join(sys.argv[2], 'details.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ready %d; left out: %s' % (len(out), why))
