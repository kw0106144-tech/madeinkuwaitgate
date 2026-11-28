"""The old site's URLs keep working: one 301 for every page of the old WordPress site that the data still names
(data/oldfac.js, oldprod.js, oldrfq.js, oldtend.js, oldsup.js, real.js) to its page or section on this site.
  /factories/<slug>/            → /company#<N>          (N = the company's row in data/oldfac.js; unknown company → /factories)
  /products/<slug>/             → /market#p<1000+N>     (the product's window in the market; N = its row in data/oldprod.js)
  /tenders/<slug>/ (an RFQ)     → /rfqs#no-<number>      (the request's details)
  /tenders/<slug>/ (a tender)   → /tenders#no-<ref>      (the tender's details)
  /supporting-facilitie/<slug>/ → /suppliers
  /<news-slug>/                 → /news
Writes <out>/_redirects (Cloudflare Pages format, static rules first, the four prefix fallbacks last; at most 2,000 static and
100 dynamic rules) and <out>/_legacy.json ({decoded path: target}), which functions/_middleware.js reads: Pages does not apply
_redirects to paths that run Functions, and every page path does (the middleware is the site's gate).
Usage: python3 deploy/old_urls.py <out-dir>"""
import json, os, re, sys
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1]
OWN = re.compile(r'^https?://(www\.)?madeinuaegate\.ae(/[^?#]*)', re.I)


def load(fn, var):
    for ln in open(os.path.join(ROOT, 'data', fn), encoding='utf-8'):
        if ln.startswith('window.' + var + '='):
            return json.loads(ln[len('window.' + var) + 1:].strip().rstrip(';'))
    return []


def key(s):  # the same rule as MIGOPPKEY in site.py: lower case, letters/digits/_/- only
    return re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9_-]+', '-', str(s).lower()))


def path_of(u):
    m = OWN.match(u or '')
    if not m:
        return ''
    p = unquote(m.group(2))
    if not p.endswith('/'):
        p += '/'
    return p if p != '/' else ''


M = {}


def add(u, to):
    p = path_of(u)
    if p and p not in M and not p.startswith('/wp-content/'):
        M[p] = to


FAC = load('oldfac.js', 'MIGOLDFAC')
# a member with its own static page (profiles.part.py → <out>/fac-paths.js): its old address goes there
_FP = {}
try:
    _t = open(os.path.join(OUT, "fac-paths.js"), encoding='utf-8').read()
    _FP = json.loads(_t[_t.index('window.MIGFACURL=') + len('window.MIGFACURL='):].split(';\n', 1)[0]).get('m', {})
except (OSError, ValueError):
    pass
def _mto(i):
    return '/' + _FP[str(i)] if str(i) in _FP else '/company#%d' % i
for i, f in enumerate(FAC):
    if f:  # an emptied slot = a removed duplicate listing (its URL is in MIGOLDFAC_URLMAP)
        add(f[7] if len(f) > 7 else '', _mto(i))
_FI = {f[7]: i for i, f in enumerate(FAC) if f and len(f) > 7}
for u, keep in (load('oldfac.js', 'MIGOLDFAC_URLMAP') or {}).items():  # removed duplicate listing → the company kept
    if keep in _FI:
        add(u, _mto(_FI[keep]))
for u in load('oldprod.js', 'MIGP2F'):
    add(u, '/factories')  # a seller page the directory does not list
_PI = {}
for i, p in enumerate(load('oldprod.js', 'MIGOLDP')):
    if p:  # an emptied slot = a removed duplicate product (its URL is in MIGOLDP_URLMAP)
        add(p[5] if len(p) > 5 else '', '/market#p%d' % (1000 + i)); _PI[p[5] if len(p) > 5 else ''] = i
for u, keep in (load('oldprod.js', 'MIGOLDP_URLMAP') or {}).items():
    if keep in _PI:
        add(u, '/market#p%d' % (1000 + _PI[keep]))
for r in load('oldrfq.js', 'MIGRFQ'):
    add(r[8] if len(r) > 8 else '', '/rfqs#no-' + key(r[0]))
for t in load('oldtend.js', 'MIGTEND'):
    add(t[11] if len(t) > 11 else '', '/tenders#no-' + key(t[0]))
for u, ref in (load('oldtend.js', 'MIGTEND_URLMAP') or {}).items():  # a removed duplicate tender → the copy kept
    add(u, '/tenders#no-' + key(ref))
for s in load('oldsup.js', 'MIGSUP'):
    add(s[4] if len(s) > 4 else '', '/suppliers')
REAL = load('real.js', 'REAL') or {}
for n in (REAL.get('news') or []) if isinstance(REAL, dict) else []:
    add(n.get('url'), '/news')

PREFIX = [('/factories/', '/factories'), ('/products/', '/market'), ('/tenders/', '/tenders'), ('/supporting-facilitie/', '/suppliers')]

lines = []
for p in sorted(M):
    forms = {p}
    if re.search(r'[^\x21-\x7e]', p):  # an Arabic slug: the encoded forms a browser or the old sitemap sends
        from urllib.parse import quote
        e = quote(p, safe='/-_.~')
        forms = {e, e.lower().replace('%2f', '/')}
    for f in sorted(forms):
        lines.append('%s %s 301' % (f, M[p]))
static = len(lines)
for a, b in PREFIX:
    lines.append('%s* %s 301' % (a, b))
if static > 2000 or len(lines) - static > 100:
    sys.exit('old_urls: too many redirects for Cloudflare Pages (%d static, %d dynamic)' % (static, len(lines) - static))
with open(os.path.join(OUT, '_redirects'), 'w', encoding='utf-8') as fh:
    fh.write('# The old site\'s URLs (deploy/old_urls.py): one 301 each to its page or section on this site.\n' + '\n'.join(lines) + '\n')
with open(os.path.join(OUT, '_legacy.json'), 'w', encoding='utf-8') as fh:
    json.dump({'map': M, 'prefix': PREFIX}, fh, ensure_ascii=False, separators=(',', ':'))
print('old_urls: %d old pages → 301 (%d _redirects lines, %d prefix fallbacks)' % (len(M), static, len(PREFIX)))
