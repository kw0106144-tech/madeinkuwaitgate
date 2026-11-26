"""Adds ?v=<md5[:8]> to every local data/*.js and data/*.css reference in the built pages, so a changed file
reaches visitors at once (the files are cached for an hour by _headers)."""
import hashlib, os, re, sys

out = sys.argv[1]
memo = {}
def ver(rel):
    if rel not in memo:
        p = os.path.join(out, rel)
        memo[rel] = hashlib.md5(open(p, 'rb').read()).hexdigest()[:8] if os.path.isfile(p) else ''
    return memo[rel]
rx = re.compile(r'((?:src|href)=["\'])/?(data/[\w.-]+\.(?:js|css))(["\'])')
n = 0
for d, _, fs in os.walk(out):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(d, f)
        s = open(p, encoding='utf-8').read()
        def sub(m):
            v = ver(m.group(2))
            return m.group(1) + m.group(2) + ('?v=' + v if v else '') + m.group(3)
        s2 = rx.sub(sub, s)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2); n += 1
print('bust: %d pages, %d files versioned' % (n, sum(1 for v in memo.values() if v)))
