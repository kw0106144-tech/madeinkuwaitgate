# -*- coding: utf-8 -*-
"""The verified factories of the shared directory files into data/factories.js (khaled 2026-12-22): the main activity, website, switchboard
of the rows already listed (mfac = the row's slug), and the factories the list did not have yet.
   python3 -I tools/kw_data/enrich_factories.py /mnt/project-files/kuwait-directory
A contact goes in only under deploy/check.py's own rules (landline or hotline, generic company mailbox on the company's domain, with its page)."""
import glob, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); P = os.path.join(R, 'data', 'factories.js')
ck = open(os.path.join(R, 'deploy', 'check.py'), encoding='utf-8').read(); ns = {'re': re}
for n in ('_GEN', '_FREE', '_TEL'): exec(re.search(r'^%s = .*$' % n, ck, re.M).group(0), ns)
dom = lambda u: re.sub(r'^www\d*\.', '', re.sub(r'^[a-z]+://', '', str(u or '').strip().lower())).split('/')[0]
s = open(P, encoding='utf-8').read(); i = s.index('window.MIGFAC=') + 14; D, e = json.JSONDecoder().raw_decode(s[i:]); by = {x['slug']: x for x in D if x}
O = [o for f in sorted(glob.glob(sys.argv[1] + '/*.json')) for o in json.load(open(f, encoding='utf-8')).get('orgs', []) if o.get('status') == 'active' and 'factories' in (o.get('cats') or [])]
REG = {'cap': ('CAP', 'العاصمة', 'Capital'), 'frw': ('FAR', 'الفروانية', 'Farwaniya'), 'ahm': ('AHM', 'الأحمدي', 'Ahmadi'), 'jah': ('JAH', 'الجهراء', 'Jahra'), 'mub': ('MUB', 'مبارك الكبير', 'Mubarak Al-Kabeer'), 'haw': ('HAW', 'حولي', 'Hawalli')}
AREA = [('Amghara', 'أمغرة الصناعية', 'Amghara Industrial', 'jah'), ('Western Shuaiba', 'الشعيبة الصناعية الغربية', 'Western Shuaiba Industrial', 'ahm'), ('Sulaibiya', 'الصليبية الصناعية', 'Sulaibiya Industrial', 'frw'), ('Jahra Industrial', 'امتداد الجهراء الصناعية', 'Jahra Industrial Extension', 'jah'),
        ('Shuwaikh', 'الشويخ الصناعية', 'Shuwaikh Industrial', 'cap'), ('Salmi', 'السالمي', 'Salmi', 'jah'), ('East Ahmadi', 'شرق الأحمدي', 'East Ahmadi', 'ahm'), ('Mina Abdullah', 'ميناء عبدالله', 'Mina Abdullah', 'ahm'), ('Alrai', 'الري الصناعية', 'Al-Rai Industrial', 'frw'), ('Sabhan', 'صبحان الصناعية', 'Sabhan Industrial', 'mub'),
        ('Wafra', 'الوفرة', 'Wafra', 'ahm'), ('AlAbdali', 'العبدلي', 'Al-Abdali', 'jah'), ('Doha', 'الدوحة', 'Doha (Kuwait)', 'cap'), ('Kabd', 'كبد', 'Kabd', 'jah')]
SEC = {'أخشاب وأثاث': 'الأخشاب والأثاث', 'إصلاح سفن وشباك صيد': 'الحديد والصلب والمنتجات المعدنية', 'منسوجات وملابس وجلود': 'المنسوجات والملابس والجلود', 'إعادة تدوير': 'إعادة التدوير والخدمات الصناعية', 'ورق': 'الورق والطباعة', 'أغذية ومشروبات': 'الأغذية والمشروبات', 'ثروة حيوانية وسمكية': 'الأغذية والمشروبات'}
SAY = lambda t: t.replace('والقطر', 'وشيرة السكر')  # «القطر» (syrup) reads as the country
def contacts(x, o):
    n = 0; src = o.get('src') or ''
    if src.startswith('https://') and src not in x['sources']: x['sources'].append(src)
    if not x.get('website') and o.get('site') and not (x.get('official_email') and not x['official_email'].endswith(dom(o['site']))): x['website'] = dom(o['site']); n += 1
    t = next((t.strip() for t in re.split(r'[/,،]', o.get('phone') or '') if ns['_TEL'].match(re.sub(r'\D', '', t))), '')
    if t and not x.get('official_tel') and src.startswith('https://'): x['official_tel'] = t; n += 1
    # e-mails are not added here: a new official mailbox also joins the buyers' request invitations (functions/_lib/dir-contacts.js)
    return n
c = act = new = 0
for o in O:
    a, b = re.search(r'نشاطه الأساسي: (.+?)\.?$', o.get('about_ar') or ''), re.search(r'main activity: (.+?)\.?$', o.get('about_en') or '')
    if o.get('mfac'):
        x = by.get(o['mfac'])
        if not x: continue
        c += contacts(x, o)
        if a and b and 'النشاط الأساسي' not in x['description_ar']:
            x['description_ar'] += ' النشاط الأساسي: %s.' % SAY(a.group(1)); x['description_en'] += ' Main activity: %s.' % b.group(1); act += 1
        continue
    ar = next((q for q in AREA if q[0].lower() in (o.get('address') or '').lower()), None); g = o.get('governorate') or (ar[3] if ar else '')
    if o['id'] in by or not (o['ar'] and o['en'] and a and b and ar and g and o['sector_ar'] in SEC): continue
    r = REG[g]; x = {'name_ar': o['ar'], 'name_en': o['en'], 'city': '%s، %s' % (ar[1], r[1]), 'region_code': r[0], 'sector_ar': SEC[o['sector_ar']], 'main_products_ar': [], 'website': '', 'source_url': o['src'], 'notes': '', 'slug': o['id'],
        'description_ar': 'منشأة صناعية في %s (محافظة %s). النشاط الأساسي: %s.' % (ar[1], r[1], a.group(1)), 'description_en': 'An industrial establishment in %s (%s Governorate). Main activity: %s.' % (ar[2], r[2], b.group(1)), 'sources': [o['src']]}
    contacts(x, o); D.append(x); by[o['id']] = x; new += 1
open(P, 'w', encoding='utf-8').write(s[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i + e:])
print('factories: %d contacts added, %d activities, %d new; %d in all' % (c, act, new, len(D)))
