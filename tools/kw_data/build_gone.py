"""Addresses of organisation pages that were taken off the site → their directory page (functions/_lib/gone.js).
Cloudflare Pages keeps serving a removed page from the earlier deployment for a while, so a closed school stayed readable;
the middleware sends these addresses to the directory with a 301 instead. Nothing is deleted from the source files.
Usage (repo root, after a build): python3 -I tools/kw_data/build_gone.py <stage dir>"""
import json, os, re, subprocess, sys
stage = sys.argv[1]
src = open('directory.part.py', encoding='utf-8').read()
slug = dict(re.findall(r"""['"]([a-z0-9-]+)['"]\s*:\s*\(\s*['"]([a-z0-9-]+)['"]""", src))
seen = {}
for h in reversed(subprocess.run(['git', 'log', '--format=%H', '--', 'data/directory.jsonl'], capture_output=True, text=True).stdout.split()):
    for l in subprocess.run(['git', 'show', h + ':data/directory.jsonl'], capture_output=True, text=True).stdout.splitlines():
        if l.strip():
            o = json.loads(l); seen[o['id']] = o['d']
gone, miss = {}, set()
now = {json.loads(l)['id'] for l in open('data/directory.jsonl', encoding='utf-8') if l.strip()}
for i, d in sorted(seen.items()):
    if i in now: continue
    t = slug.get(d)
    if not t or not os.path.exists('%s/%s.html' % (stage, t)): miss.add(d); t = 'directory'
    gone['/org-' + i] = '/' + t
open('functions/_lib/gone.js', 'w', encoding='utf-8').write(
    '/* organisation pages taken off the site → their directory (tools/kw_data/build_gone.py) */\nexport const GONE = '
    + json.dumps(gone, ensure_ascii=False, indent=0) + ';\n')
print('gone', len(gone), 'directories without a page', sorted(miss))
