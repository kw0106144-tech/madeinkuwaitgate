"""Writes the assistants' names (config/assistants.mjs, THE one place) wherever the sources carry a name token:
@@ASSISTANT_AR@@, @@ASSISTANT_EN@@, @@ADVISOR_AR@@, @@ADVISOR_EN@@ (pages, data/*.js, llms.txt, sitemaps, JSON) in the built folder, and in
the build's generated Functions data (functions/_gen). Refuses a build where any @@…@@ token is left.
Usage: python3 deploy/names.py <out-dir> [<more dirs> …]"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = open(os.path.join(ROOT, 'config', 'assistants.mjs'), encoding='utf-8').read()
C = json.loads(cfg[cfg.index('{', cfg.index('export default')):cfg.rindex('}') + 1])
VAL = {'ASSISTANT_AR': C['assistant']['ar'], 'ASSISTANT_EN': C['assistant']['en'], 'ADVISOR_AR': C['advisor']['ar'], 'ADVISOR_EN': C['advisor']['en']}
RX = re.compile(r'@@(ASSISTANT_AR|ASSISTANT_EN|ADVISOR_AR|ADVISOR_EN)@@')
LEFT = re.compile(r'@@[A-Z][A-Z_]{2,30}@@')
EXT = ('.html', '.js', '.mjs', '.json', '.txt', '.xml', '.css', '.webmanifest')
n_files = n_tok = 0; left = []
for d in sys.argv[1:]:
    for root, _, files in os.walk(d):
        for f in files:
            if not f.endswith(EXT): continue
            p = os.path.join(root, f)
            if os.path.islink(p): continue
            s = open(p, encoding='utf-8', errors='surrogateescape').read()
            o, k = RX.subn(lambda m: VAL[m.group(1)], s)
            if k:
                open(p, 'w', encoding='utf-8', errors='surrogateescape').write(o); n_files += 1; n_tok += k
            if LEFT.search(o): left.append(os.path.relpath(p, d) + ': ' + LEFT.search(o).group(0))
if left:
    sys.exit('names: tokens left unwritten:\n  ' + '\n  '.join(left[:20]))
print('names: %s / %s, %s / %s — %d names written in %d files' % (VAL['ASSISTANT_AR'], VAL['ASSISTANT_EN'], VAL['ADVISOR_AR'], VAL['ADVISOR_EN'], n_tok, n_files))
