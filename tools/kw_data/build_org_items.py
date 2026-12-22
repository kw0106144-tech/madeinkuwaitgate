# -*- coding: utf-8 -*-
"""data/org-items.jsonl: what each organisation published besides its open tenders (awarded contracts, projects, supplier registration, investment
offers, planned tenders), from the shared batches the tenders platform verified (khaled 2026-12-22: «كل الجهات لازم يبقي منشور فيها فرص»).
The page each item was read on stays in the shared folder: no source, link or internal field is written here.
   python3 -I tools/kw_data/build_org_items.py <shared folder>/opportunities"""
import glob, hashlib, json, os, re, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ids = {json.loads(l)['id'] for l in open(os.path.join(B, 'data', 'directory.jsonl'), encoding='utf-8') if l.strip()}
KINDS = ('award', 'project', 'expansion', 'registration', 'investment', 'upcoming', 'qualified', 'tender')
WAR = re.compile('هرمز|الحرب|Hormuz|\\bwar\\b', re.I)
C = lambda v: re.sub(r'\s+', ' ', str(v or '')).strip()
def contact(v):
    v = re.sub(r'https?://\S+|\bwww\.\S+', '', C(v)); return re.sub(r'\s*[;,·]\s*$', '', re.sub(r'\s*[;,]\s*(?=[;,]|$)', '', v)).strip()
out, seen, why = [], set(), {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], 'batch-*.json'))):
    for x in json.load(open(f, encoding='utf-8'))['items']:
        no = 'kind' if x['kind'] not in KINDS else 'body not in the directory' if x['org'] not in ids else 'war' if WAR.search(json.dumps(x, ensure_ascii=False)) else 'no title' if not (C(x['ar']) and C(x['en'])) else 'twice' if (x['org'], C(x['ar'])) in seen else ''
        if no: why[no] = why.get(no, 0) + 1; continue
        seen.add((x['org'], C(x['ar'])))
        r = {'id': hashlib.sha1(x['id'].encode()).hexdigest()[:10], 'o': x['org'], 'k': x['kind'], 'a': C(x['ar']), 'e': C(x['en']), 'da': C(x['detail_ar']), 'de': C(x['detail_en']), 'd': C(x['date']), 'c': C(x['closing']), 'v': C(x['value']), 'pa': C(x['party_ar']), 'pe': C(x['party_en']), 'ct': contact(x['contact'])}
        out.append({k: v for k, v in r.items() if v})
assert len({r['id'] for r in out}) == len(out)
out.sort(key=lambda r: (r['o'], r['k'], r['id']))
open(os.path.join(B, 'data', 'org-items.jsonl'), 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in out))
print(len(out), 'items,', len({r['o'] for r in out}), 'bodies; left out', why)
