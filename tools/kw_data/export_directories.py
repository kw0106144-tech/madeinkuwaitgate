# -*- coding: utf-8 -*-
"""One Excel and one CSV per directory, and the coverage report (khaled 2026-12-22). For the owner, never uploaded or committed:
   python3 -I tools/kw_data/export_directories.py <shared folder> <out folder>      (after deploy/build.sh, which writes functions/_gen/dir.js)
The CSV and the first sheet hold what a member may see. Where each fact was read, the check date and the unconfirmed names stand in the
second sheet of the Excel only, for internal review."""
import csv, glob, json, os, re, subprocess, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
SRC, OUT = sys.argv[1], sys.argv[2]; B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(B, 'directory.part.py'), encoding='utf-8').read()
ns = {}; exec(src[src.index('DIR_MIN, DIR_WHOLE'):src.index('_DGOV =')], ns); DIRS = ns['DIRS']
GEN = open(os.path.join(B, 'functions', '_gen', 'dir.js'), encoding='utf-8').read(); GEN = json.loads(GEN[GEN.index('export default') + 14:].strip().rstrip(';'))
GOV = {'cap': 'العاصمة', 'haw': 'حولي', 'frw': 'الفروانية', 'ahm': 'الأحمدي', 'jah': 'الجهراء', 'mub': 'مبارك الكبير'}
TODAY = json.loads(subprocess.check_output(['node', '-p', 'JSON.stringify(new Date(Date.now()+108e5).toISOString().slice(0,10))']))
orgs, files, also = {}, {}, {}
for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'orgs' not in d: continue
    files[d['key']] = d
    for o in d['orgs']: o['_d'] = d['key']; orgs[o['id']] = o
    for a in d.get('also') or []: also.setdefault(a['id'] if isinstance(a, dict) else a, set()).add(d['key'])
def keys(o): return {o['_d']} | set(o.get('cats') or []) | also.get(o['id'], set())
def st(o):
    s = o.get('status'); return {'active': 'مؤكدة', 'unconfirmed': 'غير مؤكدة', 'merged': 'مدمجة', 'dissolved': 'ملغاة'}.get(s, s or '')
def links(i):
    g = GEN.get(i) or {}; t = [x for x in g.get('t') or [] if x[3] > TODAY]; return len(t), min([x[3] for x in t] or ['']), len(g.get('a') or []), len(g.get('j') or [])
H1 = ['الاسم بالعربي', 'الاسم بالإنجليزي', 'الاختصار', 'النشاط', 'المحافظة', 'العنوان', 'الهاتف', 'البريد', 'الموقع', 'الجهة الأم', 'نبذة', 'مناقصات وطلبات مفتوحة', 'أقرب موعد إغلاق', 'ترسيات', 'مشاريع', 'صفحتها على المنصة']
H2 = ['الاسم بالعربي', 'الاسم بالإنجليزي', 'الحالة', 'ملاحظة', 'صفحة المصدر', 'تاريخ المراجعة']
def safe(v):
    v = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(v if v is not None else '')).strip(); return v
def sheet(w, title, head, rows, widths):
    w.title = title; w.sheet_view.rightToLeft = True; w.append(head)
    for r in rows: w.append([x if isinstance(x, int) else safe(x) for x in r])
    for row in w.iter_rows():
        for c in row:
            if c.data_type == 'f': c.data_type = 's'                    # a phone that starts with + or a name with = is text
            c.alignment = Alignment(vertical='top', wrap_text=True, horizontal='right')
    for c in w[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F5C35')
    for i, x in enumerate(widths, 1): w.column_dimensions[get_column_letter(i)].width = x
    w.freeze_panes = 'B2'; w.auto_filter.ref = w.dimensions
ALL = {}  # every directory in one workbook as well
def write(name, main, inner):
    ALL[name] = main
    wb = Workbook(); sheet(wb.active, 'الدليل', H1, main, [34, 34, 11, 26, 14, 34, 18, 28, 30, 26, 44, 12, 14, 9, 9, 44])
    sheet(wb.create_sheet(), 'مراجعة داخلية', H2, inner, [34, 34, 13, 40, 60, 14]); wb.save(os.path.join(OUT, name + '.xlsx'))
    with open(os.path.join(OUT, name + '.csv'), 'w', encoding='utf-8-sig', newline='') as fh: csv.writer(fh).writerows([H1] + [[("'" + safe(x)) if safe(x)[:1] in '=@' and safe(x) else safe(x) for x in r] for r in main])
cov = []
def complete(r): return bool(r[0] and r[1] and (r[3] or r[10]) and (r[6] or r[7] or r[8]))
for k, D in DIRS.items():
    l = [o for o in orgs.values() if k in keys(o)]; act = [o for o in l if o.get('status') == 'active']
    act.sort(key=lambda o: (0 if o.get('ar') else 1, o.get('ar') or o.get('en')))
    live = len(act) >= ns['DIR_MIN'] or (k in ns['DIR_WHOLE'] and act)
    main = []
    for o in act:
        n, c, a, j = links(o['id']); p = orgs.get(o.get('parent') or '', {})
        main.append([o.get('ar'), o.get('en'), o.get('abbr'), o.get('sector_ar'), GOV.get(o.get('governorate'), ''), o.get('address'), o.get('phone'), o.get('email'), o.get('site'), p.get('ar') or p.get('en') or '', (o.get('about_ar') or '').replace('والقطر', 'وشيرة السكر'), n, c, a, j, 'https://www.madeinkuwaitgate.com/org-' + o['id'] if o['id'] in GEN else ''])
    main = [[x if isinstance(x, int) else safe(x) for x in r] for r in main]
    inner = [[o.get('ar'), o.get('en'), st(o), o.get('status_note'), o.get('src') if isinstance(o.get('src'), str) else ' '.join(o.get('src') or []), o.get('checked')] for o in sorted(l, key=lambda o: (o.get('status') != 'active', o.get('ar') or o.get('en') or ''))]
    if l: write(D[0], main, inner)
    f = files.get(k, {}); av = f.get('available'); av = av if isinstance(av, int) else None
    cov.append([D[3], D[4], av if av else 'غير معلن', len(l), len(act), sum(1 for o in l if o.get('status') == 'unconfirmed'), max(0, av - len(act)) if av else 'غير معلن', sum(map(complete, main)), sum(1 for r in main if r[6] or r[7] or r[8]), sum(1 for r in main if not r[0]), sum(1 for r in main if not r[1]),
                sum(1 for r in main if r[11] or r[13] or r[14]), sum(r[11] for r in main), sum(r[13] for r in main), sum(r[14] for r in main), f.get('updated') or max([o.get('checked') or '' for o in l] or ['']), 'على الموقع' if live else 'لسه مانزلش', 'https://www.madeinkuwaitgate.com/' + D[0] if live else ''])
# the factories have their own data and pages
F = json.loads(subprocess.check_output(['node', '-e', 'global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(window.MIGFAC))', os.path.abspath(os.path.join(B, 'data', 'factories.js'))]))
RC = {'CAP': 'العاصمة', 'HAW': 'حولي', 'FAR': 'الفروانية', 'AHM': 'الأحمدي', 'JAH': 'الجهراء', 'MUB': 'مبارك الكبير'}
main = [[safe(f['name_ar']), safe(f['name_en']), '', safe(f['sector_ar']), RC.get(f['region_code'], ''), safe(f['city']), safe(f.get('official_tel')), safe(f.get('official_email')), safe(f['website']), '', safe(f['description_ar']), 0, '', 0, 0, 'https://www.madeinkuwaitgate.com/company-' + f['slug']] for f in F]
write('factories', main, [[f['name_ar'], f['name_en'], 'مؤكدة', '', ' '.join(f.get('sources') or [])[:900], ''] for f in F])
av = files['factories'].get('available')
cov.insert(0, ['المصانع الكويتية', 'Kuwaiti factories', av, len(F), len(F), 0, max(0, av - len(F)), sum(map(complete, main)), sum(1 for r in main if r[6] or r[7] or r[8]), 0, 0, 0, 0, 0, 0, files['factories']['updated'], 'على الموقع', 'https://www.madeinkuwaitgate.com/factories'])
HC = ['الدليل', 'Directory', 'المتاح في المصدر الرسمي', 'اتجمع', 'مؤكد ومنشور', 'لسه مش مؤكد', 'ناقص عن المصدر', 'ملفات مكتملة', 'ليها تليفون أو بريد أو موقع', 'من غير اسم عربي', 'من غير اسم إنجليزي', 'جهات مربوط بيها فرص', 'مناقصات وطلبات مفتوحة', 'ترسيات', 'مشاريع', 'آخر تحديث', 'الحالة', 'الصفحة']
wb = Workbook(); sheet(wb.active, 'تقرير التغطية', HC, cov, [34, 32, 14, 9, 11, 11, 12, 11, 14, 11, 12, 13, 13, 9, 9, 13, 13, 52]); wb.save(os.path.join(OUT, '_coverage.xlsx'))
with open(os.path.join(OUT, '_coverage.csv'), 'w', encoding='utf-8-sig', newline='') as fh: csv.writer(fh).writerows([HC] + cov)
wb = Workbook(); sheet(wb.active, 'تقرير التغطية', HC, cov, [34, 32, 14, 9, 11, 11, 12, 11, 14, 11, 12, 13, 13, 9, 9, 13, 13, 52]); used = set()
for k, t in [('factories', 'المصانع الكويتية')] + [(D[0], D[3]) for D in DIRS.values()]:
    if k not in ALL or not ALL[k]: continue
    t = re.sub(r'[\\/*?:\[\]]', ' ', t)[:28]; n, u = 2, t
    while u in used: u = '%s %d' % (t, n); n += 1
    used.add(u); sheet(wb.create_sheet(), u, H1, ALL[k], [34, 34, 11, 26, 14, 34, 18, 28, 30, 26, 44, 12, 14, 9, 9, 44])
wb.save(os.path.join(OUT, '_all-directories.xlsx'))
print('directories: %d with a file, %d live' % (sum(1 for c in cov if c[3]), sum(1 for c in cov if c[17])))
for c in cov: print(' | '.join(str(x) for x in c[1:16]))
