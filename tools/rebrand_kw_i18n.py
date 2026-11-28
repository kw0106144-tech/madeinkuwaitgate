# Step 3 of the Kuwait conversion: the browser's English dictionary (data/i18n-en.js), the same method as tools/rebrand_qa_i18n.py.
#   1. every key and value goes through the identity replacements of tools/rebrand_kw.py, so a converted Arabic text keeps its English;
#   2. entries whose Arabic no source of this site contains any more (the Qatar data, places, laws, people) are dropped;
#   3. the Kuwait pairs (tools/kw_data/*-en.json from the data builders, tools/kw_data/pairs-*.json written by hand for the new texts) are
#      added; a Kuwait pair replaces a converted Qatar entry with the same Arabic (the new text is the one the owner's site shows).
# Usage (repo root): python3 -I tools/rebrand_kw_i18n.py
import json, os, re, sys, glob
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, B + 'tools')
import rebrand_kw as RK
P = B + 'data/i18n-en.js'
# always from the Qatar dictionary as it was before the conversion (the last Qatar commit), so a re-run never converts twice
import subprocess
QA_COMMIT = '846081e'
head, rest = subprocess.run(['git', '-C', B, 'show', QA_COMMIT + ':data/i18n-en.js'], capture_output=True, check=True).stdout.decode('utf-8').split('\n', 1)
pre = 'window.I18N_EN='
D = json.loads(rest[len(pre):].rstrip().rstrip(';'))
n0 = len(D)
N = {}
for k, v in D.items():
    k2, v2 = RK.convert(k), RK.convert(v)
    if k2 not in N: N[k2] = v2
srcs = [f for f in glob.glob(B + '*.py') + glob.glob(B + '*.html') + glob.glob(B + 'data/*.js') + glob.glob(B + 'config/*')
        if not f.endswith(('i18n-en.js', 'world.js'))]
corpus = '\n'.join(open(f, encoding='utf-8').read() for f in srcs)
corpus = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), corpus)
corpus = re.sub(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*', '{n}', corpus)
corpus = re.sub(r'\s+', ' ', corpus)
K = {}
for k, v in N.items():
    if re.sub(r'\s+', ' ', k) in corpus: K[k] = v
kept = len(K)
AR = re.compile(r'[؀-ۿ]'); NUM = re.compile(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*')
added = replaced = 0
files = sorted(glob.glob(B + 'tools/kw_data/*-en.json')) + sorted(glob.glob(B + 'tools/kw_data/pairs-*.json'))
for f in files:
    for ar, en in json.load(open(f, encoding='utf-8')).items():
        if ar.startswith('_'): continue
        ar, en = re.sub(r'\s+', ' ', ar or '').strip(), re.sub(r'\s+', ' ', en or '').strip()
        if not ar or not en or not AR.search(ar) or AR.search(en): continue
        na, ne = NUM.findall(ar), NUM.findall(en)
        k, v = (NUM.sub('{n}', ar), NUM.sub('{n}', en)) if na and na == ne else ((NUM.sub('{n}', ar), en) if na else (ar, en))
        if k in K:
            if K[k] != v: K[k] = v; replaced += 1
        else:
            K[k] = v; added += 1
open(P, 'w', encoding='utf-8').write('/* Arabic → English dictionary for the English version (numbers as {n}). Made in Kuwait Gate. */\n' + pre + json.dumps(K, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('dictionary: %d Qatar entries → %d converted → %d kept (in use) + %d Kuwait pairs (%d replaced) = %d' % (n0, len(N), kept, added, replaced, len(K)))
