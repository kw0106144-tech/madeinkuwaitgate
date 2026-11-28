# Step 4 of the Qatar conversion: the browser's English dictionary (data/i18n-en.js).
#   1. every key and value goes through the same identity replacements as the sources (tools/rebrand_qa.py), so a converted
#      Arabic text keeps its English;
#   2. entries whose Arabic no source of this site contains any more (the UAE data, places, laws, people) are dropped;
#   3. the Qatar pairs (research/*.json: zones, factories, news …, and hand-written pairs) are added without overriding.
# Usage (repo root): python3 -I tools/rebrand_qa_i18n.py [pairs.json …]
import json, os, re, sys, glob
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, B + 'tools')
import rebrand_qa as RQ
P = B + 'data/i18n-en.js'
head, rest = open(P, encoding='utf-8').read().split('\n', 1)
pre = 'window.I18N_EN='
D = json.loads(rest[len(pre):].rstrip().rstrip(';'))
n0 = len(D)
conv = lambda t: RQ.convert(t, 'data/x.js')
N = {}
for k, v in D.items():
    k2, v2 = conv(k), conv(v)
    if k2 not in N: N[k2] = v2
# the corpus: every source that the site's pages or data files are made of (not the dictionary itself)
srcs = [f for f in glob.glob(B + '*.py') + glob.glob(B + '*.html') + glob.glob(B + 'data/*.js') + glob.glob(B + 'config/*')
        if not f.endswith(('i18n-en.js', 'rebrand_qa.py', 'world.js'))]
corpus = '\n'.join(open(f, encoding='utf-8').read() for f in srcs)
corpus = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), corpus)
corpus = re.sub(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*', '{n}', corpus)
corpus = re.sub(r'\s+', ' ', corpus)
K = {}
for k, v in N.items():
    kk = re.sub(r'\s+', ' ', k)
    if kk in corpus: K[k] = v
added = 0
AR = re.compile(r'[؀-ۿ]'); NUM = re.compile(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*')
for f in sys.argv[1:]:
    for ar, en in json.load(open(f, encoding='utf-8')).items():
        ar, en = re.sub(r'\s+', ' ', ar or '').strip(), re.sub(r'\s+', ' ', en or '').strip()
        if not ar or not en or not AR.search(ar) or AR.search(en): continue
        na, ne = NUM.findall(ar), NUM.findall(en)
        k, v = (NUM.sub('{n}', ar), NUM.sub('{n}', en)) if na and na == ne else ((NUM.sub('{n}', ar), en) if na else (ar, en))
        if k not in K: K[k] = v; added += 1
open(P, 'w', encoding='utf-8').write('/* Arabic → English dictionary for the English version (numbers as {n}). Made in Qatar Gate. */\n' + pre + json.dumps(K, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('dictionary: %d UAE entries → %d converted → %d kept (in use) + %d Qatar pairs = %d' % (n0, len(N), len(K) - added, added, len(K)))
