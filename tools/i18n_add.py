"""Add Arabic → English pairs to data/i18n-en.js (the browser's dictionary) without overriding an existing entry.
Numbers follow the dictionary's rule: when the Arabic and the English carry the same numbers in the same order, both get {n}
(the browser looks numbers up as {n}); otherwise the Arabic key gets {n} and the English keeps its numbers as written.
Usage (repo root): python3 -I tools/i18n_add.py <pairs.json> [<pairs.json> ...]   — each file is {arabic: english}."""
import json, re, sys
AR = re.compile(r'[؀-ۿ]')
NUM = re.compile(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*')
P = 'data/i18n-en.js'
s = open(P, encoding='utf-8').read()
head, rest = s.split('\n', 1)
pre = 'window.I18N_EN='
assert rest.startswith(pre)
D = json.loads(rest[len(pre):].rstrip().rstrip(';'))
west = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
added = skipped = 0
for f in sys.argv[1:]:
    for ar, en in json.load(open(f, encoding='utf-8')).items():
        ar, en = re.sub(r'\s+', ' ', ar or '').strip(), re.sub(r'\s+', ' ', en or '').strip()
        if not ar or not en or not AR.search(ar) or AR.search(en):
            skipped += 1; continue
        na, ne = [x.translate(west) for x in NUM.findall(ar)], NUM.findall(en)
        if na and na == ne: k, v = NUM.sub('{n}', ar), NUM.sub('{n}', en)
        elif na: k, v = NUM.sub('{n}', ar), en
        else: k, v = ar, en
        if k in D:
            continue
        D[k] = v; added += 1
open(P, 'w', encoding='utf-8').write(head + '\n' + pre + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('added', added, 'skipped', skipped, 'dictionary', len(D))
