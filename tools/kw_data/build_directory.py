# -*- coding: utf-8 -*-
"""data/directory.jsonl from the shared directory files (khaled 2026-12-22: the buyers' directory).
   python3 -I tools/kw_data/build_directory.py /mnt/project-files/kuwait-directory
One organisation a line, active only. Left out here, so they are never in the repository or on the site: where each fact was read (src),
when (checked), status notes, and the body's own tender and supplier pages. The phone, e-mail and website go in this file only (never
uploaded: deploy/build.sh removes *.jsonl) and reach a member through /api/dir. An organisation is stored once: d = its main directory,
c = the others."""
import glob, json, os, re, sys
SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'directory.jsonl')
BAD = re.compile(r'هرمز|Hormuz|\bالحرب\b|\bwar\b', re.I)
orgs, also, dead, merged = {}, {}, set(), {}
for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'orgs' not in d: continue
    for o in d['orgs']:
        if o.get('status') != 'active':
            dead.add(o['id'])
            if o.get('status') == 'merged' and o.get('parent'): merged.setdefault(o['parent'], []).extend([x for x in [o['ar'], o['en'], o.get('abbr')] + (o.get('aliases') or []) if x])
            continue
        if o['id'] in orgs: raise SystemExit('id twice: ' + o['id'])
        if not re.match(r'^[a-z0-9][a-z0-9-]*$', o['id']): raise SystemExit('bad id: ' + o['id'])
        g = lambda k: re.sub(r'\s+', ' ', str(o.get(k) or '')).strip()
        r = {'id': o['id'], 'd': d['key'], 'c': [c for c in (o.get('cats') or []) if c != d['key']], 'ar': g('ar'), 'en': g('en'), 'ab': g('abbr'),
             'al': [re.sub(r'\s+', ' ', a).strip() for a in (o.get('aliases') or []) if a and a.strip()], 'sa': g('sector_ar'), 'se': g('sector_en'), 'g': g('governorate'),
             'ad': g('address'), 'aa': g('about_ar'), 'ae': g('about_en'), 'par': g('parent'), 'sub': [s for s in (o.get('subsidiaries') or []) if s],
             'p': g('phone'), 'e': g('email'), 's': g('site'), 'mf': g('mfac'), 'cu': g('curriculum_ar'), 'co': g('company_ar')}
        if not (r['ar'] or r['en']): raise SystemExit('no name: ' + o['id'])
        r['aa'] = r['aa'].replace('والقطر', 'وشيرة السكر')
        if BAD.search(r['aa'] + ' ' + r['ae']): raise SystemExit('out of scope text: ' + o['id'])
        if r['s'] and not re.match(r'^https?://', r['s']): r['s'] = 'https://' + r['s']
        if r['e'] and not re.match(r'^[^@\s]+@[^@\s]+\.[a-z]{2,}$', r['e'], re.I): r['e'] = ''
        orgs[o['id']] = {k: v for k, v in r.items() if v or k in ('id', 'd', 'ar', 'en')}
    for a in d.get('also') or []:
        also.setdefault(a['id'] if isinstance(a, dict) else a, []).append(d['key'])
for i, ks in also.items():
    if i in orgs:
        c = orgs[i].setdefault('c', [])
        for k in ks:
            if k != orgs[i]['d'] and k not in c: c.append(k)
    elif i not in dead: print('also: unknown id', i, ks)
# a body merged into another: its old names find its tenders and projects under the one it joined
for i, l in merged.items():
    if i in orgs: orgs[i]['al'] = orgs[i].get('al', []) + [x for x in l if x not in orgs[i].get('al', [])]
for o in orgs.values():
    if o.get('par') and o['par'] not in orgs: o.pop('par')
with open(OUT, 'w', encoding='utf-8') as fh:
    for o in sorted(orgs.values(), key=lambda o: (o['d'], o['id'])): fh.write(json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n')
print('directory: %d organisations' % len(orgs))
