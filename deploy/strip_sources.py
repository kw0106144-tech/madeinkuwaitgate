#!/usr/bin/env python3
"""The last step of deploy/build.sh: the pages the directory's facts were read on never reach a visitor (khaled 2026-12-17 and 2026-12-22:
«العميل ما يشوفش المصدر»). deploy/check.py has verified them; the repository's data/factories.js and data/gccbranches.js keep them.
  python3 deploy/strip_sources.py <built site>"""
import json, os, sys
OUT = sys.argv[1]; KEYS = ('sources', 'source_url', 'official_email_src', 'official_tel_src')
for f, var in (('factories.js', 'window.MIGFAC='), ('gccbranches.js', 'window.MIGGCC=')):
    p = os.path.join(OUT, 'data', f)
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read(); i = s.index(var) + len(var); d, e = json.JSONDecoder().raw_decode(s[i:]); n = 0
    for x in d:
        for k in KEYS:
            if x and x.pop(k, None) is not None: n += 1
    open(p, 'w', encoding='utf-8').write(s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + e:])
    print('sources: %d fields kept out of data/%s' % (n, f))
