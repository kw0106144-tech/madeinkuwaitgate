"""Checks a built folder before it is uploaded to Cloudflare Pages.
Refuses: too many files, a file over 25 MiB, a secret-looking value, an empty home page, a hand-typed or disagreeing count."""
import os, re, sys

out = sys.argv[1]
LIMIT_FILES, LIMIT_BYTES = 20000, 25 * 1024 * 1024
SECRET = re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|cfut_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')
errors, n = [], 0
for d, _, fs in os.walk(out):
    for f in fs:
        p = os.path.join(d, f); n += 1
        size = os.path.getsize(p)
        if size > LIMIT_BYTES:
            errors.append('too big (%d MiB): %s' % (size // 1048576, os.path.relpath(p, out)))
        if f.endswith(('.html', '.js', '.json', '.txt', '.xml', '.css', '.webmanifest')):
            with open(p, 'rb') as fh:
                if SECRET.search(fh.read()):
                    errors.append('secret-looking value: ' + os.path.relpath(p, out))

# ---- counts (owner 2026-11-28): «every number on the home page and sub-pages is computed from the data and agrees across pages».
# site.py fills every count from the data files ({{N_<KEY>}}) and writes _counts.json; here every built page is read as a visitor
# sees it (a number animated by data-count / data-n is that number) and a number in front of a directory / product / tender /
# opportunity / RFQ / award / project / news word must be one of the computed counts of that kind, or an approved figure of
# COUNT_ALLOW (the owner's registered total, plan limits, a sourced fact about a zone or a programme). The same words with two
# different numbers on two pages is refused too.
import html as _html, json as _json
_COUNT_KIND = [  # (kind, the word after the number), first match wins
    ('rfq', r'طلبات? عروض? (?:ال)?أسعار|طلبات? عرض سعر|طلبات? سعر|طلباً'),
    ('tend', r'مناقصات|مناقصتان|مناقصة|فرصة(?! عمل| وظيف)|فرص(?! عمل| العمل| وظيف)'),
    ('award', r'ترسيات|ترسية'),
    ('proj', r'مشروعات|مشاريع|مشروعاً|مشروع(?! قانون)'),
    ('prod', r'منتجات|منتجاً|منتج'),
    ('news', r'أخبار|خبراً|خبر'),
    ('zones', r'منطقة صناعية وحرة|مناطق صناعية وحرة'),
    ('dir', r'منشآت|منشأة|مصانع|مصنعاً|مصنع|شركات|شركة'),
]
_COUNT_KEYS = {'dir': ('N_DIR', 'N_DIR_FLOOR', 'N_FAC', 'N_PUB'), 'prod': ('N_PROD', 'N_PROD_FLOOR', 'N_XPROD', 'N_MPROD'),
               'tend': ('N_TEND', 'N_TEND_FLOOR', 'N_ALL', 'N_OPEN'), 'rfq': ('N_RFQ', 'N_RFQ_FLOOR', 'N_RFQPUB', 'N_ALL', 'N_OPEN'),
               'award': ('N_AWARDS',), 'proj': ('N_PROJ',), 'news': ('N_NEWS',), 'zones': ('N_ZONES',)}
_CNUM = r'(?<![\w.,/:\-])([0-9٠-٩][0-9٠-٩,٬]*)(\s*ألف)?(\s*\+)?\s*'
_CRX = re.compile(_CNUM + '(' + '|'.join('(?:%s)' % w for _, w in _COUNT_KIND) + r')(?![\u0621-\u0652])((?:\s+(?![0-9\u0660-\u0669])[^\s<>|·،,.:;!؟?()«»"\'\[\]{}]+){0,3})')
_CKIND = [(k, re.compile('^(?:%s)' % w)) for k, w in _COUNT_KIND]
_ANIM = re.compile(r'(<(\w+)\b[^>]*?\bdata-(?:count|n)="([0-9,]+)"[^>]*>)[^<]*(</\2>)')

def _page_text(h):
    h = re.sub(r'<style\b[^>]*>.*?</style>', ' ', h, flags=re.S | re.I)
    h = _ANIM.sub(lambda m: m.group(1) + m.group(3) + m.group(4), h)   # the number the visitor sees once it has counted up
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', _html.unescape(h))

def check_counts(out, pages, allow, errors):
    """pages: [(relative path, Arabic page html)]; allow: [(page regex, text regex, why)]"""
    cp = os.path.join(out, '_counts.json')
    if not os.path.exists(cp):
        errors.append('counts: _counts.json is missing (site.py writes it: the counts were not computed)'); return
    C = _json.load(open(cp, encoding='utf-8'))
    ok = dict((k, set(C[x] for x in keys if isinstance(C.get(x), int))) for k, keys in _COUNT_KEYS.items())
    seen, used, found = {}, set(), 0
    for rel, h in pages:
        t = _page_text(h)
        for m in _CRX.finditer(t):
            num, thou, word = m.group(1), m.group(2), m.group(4)
            n = int(num.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')).replace(',', '').replace('٬', '') or 0) * (1000 if thou else 1)
            if n == 0 or (1990 <= n <= 2100 and not thou and ',' not in num):
                continue   # a placeholder the page's script fills, or a year
            kind = next(k for k, rx in _CKIND if rx.match(word))
            ctx = t[max(0, m.start() - 40):m.end()]
            found += 1
            hit = [i for i, (pg, rx, _) in enumerate(allow) if re.search(pg, rel) and re.search(rx, ctx)]
            if hit:
                used.update(hit); continue
            if n not in ok[kind]:
                errors.append('counts: %s shows «%s» — not a count computed from the data (%s: %s); compute it in site.py ({{N_…}}) or, for an '
                              'approved figure, add it to COUNT_ALLOW' % (rel, m.group(0).strip(), kind, ', '.join(str(x) for x in sorted(ok[kind])) or 'none'))
                continue
            label = re.sub(r'\s+', ' ', (word + m.group(5)).strip())
            seen.setdefault((kind, label), {}).setdefault(n, set()).add(rel)
    for (kind, label), vals in sorted(seen.items()):
        per = {}
        for v, ps in vals.items():
            for pg in ps: per.setdefault(pg, set()).add(v)
        if len(vals) > 1 and all(len(x) < 3 for x in per.values()):   # a label with 3+ numbers on one page is a table (per region, per sector)
            errors.append('counts: «%s» shows different numbers on different pages: %s' % (label, '; '.join('%s on %s' % (v, ', '.join(sorted(p)[:3])) for v, p in sorted(vals.items()))))
    for i, (pg, rx, why) in enumerate(allow):
        if i not in used:
            print('check: note: COUNT_ALLOW entry %r matches no page today (%s)' % (rx, why))
    print('check: counts: %d numbers next to count words, all computed or approved' % found if not [e for e in errors if e.startswith('counts:')] else 'check: counts: REFUSED')

# approved figures and words that are not platform counts (page regex, text regex, why); a stale entry is reported, never silently kept
COUNT_ALLOW = [
    (r'^(home|index|register)\.html$', r'(?:حتى |["«] *)\d+ منتج', 'plan limits of the plan cards (data/plan.js), not a count'),
    (r'^(cities|region)\.html$', r'(?:أكثر من|نحو|تستضيف أكثر من|عبر) [\d,]+(?: ألف)? (?:شركة|مصنع)', "a zone's or a governorate's own published figure, not a platform count"),
    (r'^company-[a-z0-9-]+\.html$', r'.', "a company's own figure in its profile (data/factories.js, data/oldfac.js: its description and products), not a platform count"),
]
check_counts(out, [(f, open(os.path.join(out, f), encoding='utf-8', errors='replace').read()) for f in sorted(os.listdir(out)) if f.endswith('.html')], COUNT_ALLOW, errors)
# ---- official contacts of the public-source directory companies (owner decision 2026-11-28): data/factories.js MIGFAC may carry
# official_tel (a Kuwait landline / switchboard, a company hotline or a toll-free number, never a mobile) and official_email (a generic
# company mailbox, never a person's address or a free-mail / internet-provider mailbox) with official_email_src, the https page it was
# read on: a page of the company's own website (the mailbox is on that website's domain), or an official government source
# (_OFFICIAL_SOURCES: the Public Authority for Industry's Industrial Directory 2023, owner decision 2026-11-29: the mailbox the directory
# prints for the establishment, on the domain of its website when the row has one). Each with the pages it comes from (sources).
# Anything else is refused. The same rules as tools/dir_contacts.py and officialEmail() in functions/_lib/dir-contacts.js.
# _GEN: the SAME list as GEN in tools/dir_contacts.py and GENERIC_MAILBOXES in functions/_lib/dir-contacts.js (a test compares the three)
_GEN = set("info sales contact contactus contact-us enquiry enquiries inquiry inquiries office export exports marketing procurement purchasing business bd trade orders order customerservice customer.service customercare cs support hello mail admin reception general kuwait q8 connect".split())
_FREE = re.compile(r'(^|\.)(gmail|googlemail|hotmail|outlook|live|msn|yahoo|ymail|icloud|me|mac|aol|proton|protonmail|gmx|mail|yandex|zoho|qualitynet|kems|fasttelco|zajil|governorates\.net)\.[a-z.]+$', re.I)
_OFFICIAL_SOURCES = ('pai.gov.kw',)
# Kuwait numbers (+965): a landline is 8 digits starting with 2; a company hotline is 7 digits starting with 18; toll-free 800…; mobiles (5, 6, 9) never
_TEL = re.compile(r'^(?:(?:00)?965)?(?:2\d{7}|18\d{5}|800\d{4,8})$')
def _dom(u):
    return re.sub(r'^www\d*\.', '', re.sub(r'^[a-z]+://', '', str(u or '').strip().lower())).split('/')[0].split('?')[0].split('#')[0].split(':')[0]
def check_contacts(out, errors):
    p = os.path.join(out, 'data', 'factories.js')
    if not os.path.exists(p):
        return
    s = open(p, encoding='utf-8').read()
    rows = _json.loads(s[s.index('window.MIGFAC=') + len('window.MIGFAC='):s.rindex(';')])
    n = gov_n = 0
    for f in rows:
        if not f:
            continue
        nm = f.get('name_en') or f.get('name_ar')
        t, e = f.get('official_tel') or '', (f.get('official_email') or '').lower()
        if (t or e) and not [u for u in (f.get('sources') or []) if str(u).startswith('http')]:
            errors.append('contacts: %s has official contacts without the pages they come from (sources)' % nm)
        if t:
            n += 1
            if not _TEL.match(re.sub(r'\D', '', t)):
                errors.append('contacts: %s official_tel %r is not a Kuwait landline (+965 2…), company hotline (18…) or toll-free number (mobiles never)' % (nm, t))
        if e:
            n += 1
            m = re.match(r'^([a-z0-9._-]+)@([a-z0-9.-]+\.[a-z]{2,})$', e)
            site, src = _dom(f.get('website')), str(f.get('official_email_src') or '')
            gov = src.lower().startswith('https://') and any(_dom(src) == h or _dom(src).endswith('.' + h) for h in _OFFICIAL_SOURCES)
            gov_n += 1 if gov else 0
            if not m or m.group(1) not in _GEN:
                errors.append('contacts: %s official_email %r is not a generic company mailbox' % (nm, e))
            elif _FREE.search(m.group(2)):
                errors.append('contacts: %s official_email %r is a free-mail or internet-provider mailbox' % (nm, e))
            elif site and not (m.group(2) == site or m.group(2).endswith('.' + site) or site.endswith('.' + m.group(2))):
                errors.append("contacts: %s official_email %r is not on the company's own website domain (%s)" % (nm, e, site))
            elif not gov and not (site and src.lower().startswith('https://') and (_dom(src) == site or _dom(src).endswith('.' + site))):
                errors.append("contacts: %s official_email %r: official_email_src %r is neither an https page of the company's own website nor an official source (%s)" % (nm, e, src, ', '.join(_OFFICIAL_SOURCES)))
            elif src not in (f.get('sources') or []):
                errors.append('contacts: %s official_email %r: its source page is not among the row\'s sources' % (nm, e))
    print('check: official contacts: %d values (%d mailboxes as printed by an official source), all landline / generic company mailbox' % (n, gov_n) if not [x for x in errors if x.startswith('contacts:')] else 'check: official contacts: REFUSED')
check_contacts(out, errors)
# ---- private mailboxes (owner decision 2026-12-03): the free-mail / internet-provider mailboxes the Industrial Directory 2023 prints for
# some establishments (tools/kw_data/invite_mail.json → INVITE_ONLY in functions/_lib/dir-contacts.js, the Functions' bundle) may be an
# owner's personal mailbox: they are for the request invitations only and never public. Any of them, or ANY e-mail address on a free-mail /
# internet-provider domain (_FREE), in a page, a data file, JSON-LD, a sitemap or any other file of the site is refused; so is the
# Functions' source itself (dir-contacts.js, invite_mail.json) as a file of the site.
_ADDR = re.compile(r'[A-Za-z0-9][A-Za-z0-9._%+-]{0,63}@((?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,24})')
def _invite_only():
    got, _root = set(), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        got |= set(x['email'].strip().lower() for x in _json.load(open(os.path.join(_root, 'tools', 'kw_data', 'invite_mail.json'), encoding='utf-8'))['entries'])
    except (OSError, ValueError, KeyError):
        pass
    try:
        js = open(os.path.join(_root, 'functions', '_lib', 'dir-contacts.js'), encoding='utf-8').read()
        m = re.search(r'export const INVITE_ONLY = Object\.freeze\(\[(.*?)\]\);', js, re.S)
        got |= set(e.lower() for e in re.findall(r'"email": "([^"]+)"', m.group(1) if m else ''))
    except OSError:
        pass
    return got
def check_private_mail(out, errors):
    inv, hits, free = _invite_only(), [], []
    for d, _, fs in os.walk(out):
        for f in fs:
            fp = os.path.join(d, f); rel = os.path.relpath(fp, out)
            if f in ('dir-contacts.js', 'invite_mail.json'):
                hits.append(rel + ' (the private source itself)'); continue
            if not re.search(r'\.(html|js|mjs|json|txt|xml|css|webmanifest|md|csv|svg|map)$', f): continue
            t = open(fp, encoding='utf-8', errors='replace').read()
            if '@' not in t: continue
            low = t.lower()
            for e in inv:
                if e in low: hits.append('%s: %s' % (rel, e))
            for m in _ADDR.finditer(t):
                if _FREE.search(m.group(1)): free.append('%s: %s' % (rel, m.group(0)))
    if hits: errors.append('private mail: an invite-only mailbox of the Industrial Directory 2023 is in the site (%d): %s' % (len(hits), ' | '.join(sorted(hits)[:10])))
    if free: errors.append('private mail: a free-mail / internet-provider address is in the site (%d): %s' % (len(free), ' | '.join(sorted(free)[:10])))
    print('check: private mailboxes: none of the %d invite-only addresses and no free-mail / ISP address in the site' % len(inv) if not hits and not free else 'check: private mailboxes: REFUSED')
check_private_mail(out, errors)
# ---- search engines (owner 2026-11-28: «تظهر في جوجل ونسق البيانات زي ما جوجل طالب»): every JSON-LD block parses and has a
# schema.org context, no rating / review is claimed, the sitemap lists each indexable page once at its clean address (never a
# redirecting .html address, a noindex page or a missing one), robots.txt names the sitemap, llms.txt exists.
def check_seo(out, errors):
    ld_rx = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
    built = {}
    for f in sorted(os.listdir(out)):
        if not f.endswith('.html'): continue
        h = open(os.path.join(out, f), encoding='utf-8', errors='replace').read()
        built[f[:-5]] = h
        # one <title>, in the <head> (functions/_middleware.js enHead gives ?lang=en its English title there; a title in the body is ignored by it)
        _he = h.find('</head>')
        if _he < 0 or h[:_he].count('<title>') != 1:   # (a <title> later in the page is an SVG tooltip inside a script)
            errors.append('seo: %s: the page needs exactly one <title>, inside its <head>' % f)
        for blk in ld_rx.findall(h):
            try:
                j = _json.loads(blk)
            except ValueError as e:
                errors.append('seo: %s: JSON-LD does not parse (%s)' % (f, e)); continue
            if 'schema.org' not in str(j.get('@context', '')):
                errors.append('seo: %s: JSON-LD without the schema.org @context' % f)
            if re.search(r'"(aggregateRating|reviewRating|review)"|"@type": ?"(Review|AggregateRating)"', blk):
                errors.append('seo: %s: a rating or review in JSON-LD (none exists)' % f)
    sm = os.path.join(out, 'sitemap.xml')
    locs = re.findall(r'<loc>([^<]+)</loc>', open(sm, encoding='utf-8').read()) if os.path.exists(sm) else []
    if not locs: errors.append('seo: the sitemap is missing or empty')
    if len(locs) != len(set(locs)): errors.append('seo: the sitemap lists an address twice')
    for u in locs:
        k = re.sub(r'^https://www\.madeinkuwaitgate\.com/', '', u) or 'home'
        if k.endswith('.html') or '#' in u or '?' in u: errors.append('seo: sitemap address that redirects or carries a fragment: ' + u); continue
        h = built.get(k)
        if h is None: errors.append('seo: sitemap address without a page: ' + u); continue
        if re.search(r'<meta name="robots" content="noindex', h): errors.append('seo: noindex page in the sitemap: ' + u)
        c = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        if not c or c.group(1) != u: errors.append('seo: %s: canonical %s is not its sitemap address' % (k, c.group(1) if c else 'missing'))
    rb = os.path.join(out, 'robots.txt')
    if not os.path.exists(rb) or 'Sitemap: https://www.madeinkuwaitgate.com/sitemap.xml' not in open(rb, encoding='utf-8').read(): errors.append('seo: robots.txt without the sitemap line')
    if not os.path.exists(os.path.join(out, 'llms.txt')): errors.append('seo: llms.txt is missing')
    print('check: seo: %d sitemap addresses, %d pages with JSON-LD' % (len(locs), sum(1 for h in built.values() if 'application/ld+json' in h)) if not [e for e in errors if e.startswith('seo:')] else 'check: seo: REFUSED')
check_seo(out, errors)
# ---- the platform's bank account (owner 2026-11-28): only on the invoice (a PDF made by the Functions, never a file here) and the
# payment page, which reads it from data/bank.js (generated by tools/invoice/build_assets.py). Any other page, data file, llms.txt or
# sitemap that carries the IBAN or the account number is refused.
def check_bank(out, errors):
    p = os.path.join(out, 'data', 'bank.js')
    if not os.path.exists(p):
        errors.append('bank: data/bank.js is missing (the payment page shows the account from it)'); return
    s = open(p, encoding='utf-8').read()
    vals = [v for v in re.findall(r'"(?:iban|account_no)": "([^"]+)"', s) if v]
    vals += [v.replace('-', '') for v in vals if '-' in v]
    hits = []
    for root, _, files in os.walk(out):
        for f in files:
            fp = os.path.join(root, f)
            if fp == p or not re.search(r'\.(html|js|json|txt|xml|css|md)$', f): continue
            t = open(fp, encoding='utf-8', errors='replace').read()
            if any(v in t for v in vals): hits.append(os.path.relpath(fp, out))
    if hits: errors.append('bank: the bank account is outside the payment page and the invoice: ' + ', '.join(sorted(hits)[:10]))
    print('check: bank account: only data/bank.js (the payment page)' if not hits else 'check: bank account: REFUSED')
check_bank(out, errors)

# ---- Qatar leftovers (the platform is the Qatar one converted, 2026-11-28): no Qatar name, currency, bank, operator or domain may be
# left on a page or in a data file. A Gulf list that names Qatar next to other GCC states (the Gulf market, the platforms of the «صنع في»
# family, the official GCC references) is the one justified use; data/world.js is the world map's country list.
_QA = [re.compile(r'(?<![ء-ي])(?:[وبلف])?(?:ال|لل)?قطر(?:ي|ية|يين|يون|يا|ياً)?(?![ء-ي])'),
       re.compile(r'\bQatar(?:i|is)?\b'), re.compile(r'\bQAR\b'), re.compile(r'\bQNB\b'), re.compile(r'Alethadi', re.I),
       re.compile(r'الاتحادي'), re.compile(r'madeinqatar', re.I)]
_GCC = re.compile(r'السعودية|الإمارات|الامارات|عُمان|عمان|البحرين|Saudi|UAE|Emirates|Oman|Bahrain|madeinsaudigate|madesaudi|madeinbahraingate|madeinomangate|"sa"|"ae"|"om"|"bh"')
_QA_SKIP = {os.path.join('data', 'world.js')}
_QA_ALLOW = [  # (file, context, why): the official GCC references name each state's ministry (legal.part.py REFS 'gcc')
    (r'^useful-links\.html$', r'قطر – وزارة التجارة والصناعة|في دولة قطر\.|سوق قطر', "the GCC official references (Qatar's ministry)"),
    (r'^data/i18n-en\.js$', r'"قطر":"Qatar"|في دولة قطر\.":"|"قطر – وزارة التجارة والصناعة":"Qatar|State of Qatar\.|"Qatar – Ministry|"سوق قطر":"Qatar market"', 'the English of those GCC names'),
]
# ---- the data items' own texts (owner 2026-11-28): a news item, award, tender, event, project or video that the daily update took from
# its source (it keeps its https source URL: tools/daily_media/merge.py) may name Qatar as a COUNTRY — a Gulf tender or award in Qatar,
# a national campaign held in Doha … — so the leftover check does not count a Qatar name inside such an item's text, wherever that text
# stands (the data file, the Functions' generated data, a page) and in the dictionary entry that translates it. Only the country name:
# Qatar's operator, bank, account, currency code and domain stay refused everywhere, inside data items too, and so does a Qatar name in
# the platform's own texts.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_NUMK = re.compile(r'[0-9٠-٩][0-9٠-٩,.:%/\-]*')
def _js_value(rel, prefix):
    try:
        for l in open(os.path.join(_ROOT, rel), encoding='utf-8').read().split('\n'):
            if l.startswith(prefix): return _json.loads(l[len(prefix):].rstrip().rstrip(';'))
    except (OSError, ValueError):
        pass
    return None
def _strings(x, out):
    if isinstance(x, str): out.append(x)
    elif isinstance(x, list):
        for y in x: _strings(y, out)
    elif isinstance(x, dict):
        for y in x.values(): _strings(y, out)
    return out
def _sourced_texts():
    """every text of every data item that has its https source (the repository's FULL data files, not the built teasers)"""
    https = lambda u: isinstance(u, str) and u.startswith('https://')
    items = []
    R = _js_value('data/real.js', 'window.REAL=') or {}
    items += [x for x in R.get('news') or [] if isinstance(x, dict) and https(x.get('url'))]
    for k in ('awards', 'tenders', 'tenders_intl'):
        # a row whose source is locked (tools/sources/sealing.py) keeps its `source_key` in its place: it is still a sourced item
        items += [x for x in R.get(k) or [] if isinstance(x, dict) and (https(x.get('source_url')) or 'source_key' in x)]
    items += [x for x in R.get('events') or [] if isinstance(x, dict) and (https(x.get('url')) or https(x.get('source_url')))]
    items += [p for p in _js_value('data/projects.js', 'MIG.PROJECTS_REAL = ') or [] if isinstance(p, list) and len(p) > 15]   # (its source is locked: tools/sources/sealing.py seal_projects)
    items += [v for v in _js_value('data/videos.js', 'window.MIGVIDS=') or [] if isinstance(v, dict) and https(v.get('url'))]
    texts = set(re.sub(r'\s+', ' ', t).strip() for t in _strings(items, []))
    return set(t for t in texts if t), set(_NUMK.sub('{n}', t) for t in texts if t)
_ITEM_TEXTS, _ITEM_KEYS = _sourced_texts()
_ITEM_BLOB = '\x00'.join(sorted(_ITEM_TEXTS))
_STOP = '"<>&\\\n\x00'
_DATA_FILE = re.compile(r'(^|/)(real|projects|videos|opps)\.js$|-index\.js$')   # the data files and the Functions' generated data
def _entry_key(t, pos):
    """the Arabic key of the dictionary entry ("key":"value") that holds t[pos]"""
    i, j = t.rfind('","', 0, pos), t.rfind('{"', 0, pos)
    k = max(i + 3 if i >= 0 else -1, j + 2 if j >= 0 else -1)
    e = t.find('":"', k) if k >= 0 else -1
    return t[k:e] if e >= 0 else None
def _in_item(t, start, end, rel):
    """True when the Qatar name t[start:end] stands inside a sourced data item's text (or the dictionary entry that translates it)"""
    if rel.endswith('i18n-en.js'):
        return _entry_key(t, start) in _ITEM_KEYS
    a, b = start, end
    while a > 0 and start - a < 80 and t[a - 1] not in _STOP: a -= 1
    while b < len(t) and b - end < 80 and t[b] not in _STOP: b += 1
    run = re.sub(r'\s+', ' ', t[a:b]).strip()
    if not run: return False
    if run in _ITEM_TEXTS and _DATA_FILE.search(rel.replace(os.sep, '/')): return True   # a whole field («قطر» / "Qatar": a Gulf item's country)
    return len(run) >= 12 and run in _ITEM_BLOB           # a stretch of a longer item text (a title, a summary, a cut summary)
def _dir_names():
    """the organisations' own names, addresses and descriptions in the directory (data/directory.jsonl: a Kuwait insurer called Kuwait Qatar, the
    Kuwait branch of Qatar National Bank, the Doha area of Kuwait …): a real name of a Kuwait body is not a leftover"""
    try: rows = [_json.loads(l) for l in open(os.path.join(_ROOT, 'data', 'directory.jsonl'), encoding='utf-8') if l.strip()]
    except OSError: return []
    import urllib.parse
    t = {t for t in _strings(rows, []) if any(rx.search(t) for rx in _QA)}
    return sorted(t | {urllib.parse.quote(x, safe='') for x in t}, key=len, reverse=True)
def check_leaks(out, errors):
    dirs = _dir_names()
    hits, allowed = [], 0
    for d, _, fs in os.walk(out):
        for f in fs:
            if not f.endswith(('.html', '.js', '.json', '.txt', '.xml', '.css', '.webmanifest')): continue
            rel = os.path.relpath(os.path.join(d, f), out)
            if rel in _QA_SKIP: continue
            t = open(os.path.join(d, f), encoding='utf-8', errors='replace').read()
            for x in dirs: t = t.replace(x, '')
            for rx in _QA:
                for m in rx.finditer(t):
                    if rx in _QA[:2] and _in_item(t, m.start(), m.end(), rel):   # a sourced data item names the country (Qatar's name only)
                        allowed += 1; continue
                    ctx = t[max(0, m.start() - 160):m.end() + 160]
                    if len(set(x.group(0) for x in _GCC.finditer(ctx))) >= 2 or any(re.search(fr, rel) and re.search(cr, t[max(0, m.start() - 60):m.end() + 60]) for fr, cr, _ in _QA_ALLOW):
                        allowed += 1; continue
                    hits.append('%s: «%s»' % (rel, re.sub(r'\s+', ' ', t[max(0, m.start() - 40):m.end() + 40])))
    if hits:
        errors.append('leaks: Qatar leftovers on the site (%d): ' % len(hits) + ' | '.join(hits[:15]))
    print('check: Qatar leftovers: none (%d in Gulf lists next to the other GCC states or in a sourced data item)' % allowed if not hits else 'check: Qatar leftovers: REFUSED (%d)' % len(hits))
check_leaks(out, errors)
# ---- the source of a tender / award (owner khaled 2026-12-17 «شيل المصادر من الملفات»): never readable in this public repository's data;
# tools/daily_media/merge.py locks it into data/sources-vault.jsonl (tools/sources/sealing.py). RFQs keep theirs.
def check_sources(out, errors):
    sys.path.insert(0, os.path.join(_ROOT, 'tools', 'sources'))
    import sealing
    R = _js_value('data/real.js', 'window.REAL=') or {}
    hits = sealing.readable(R)
    T = _js_value('data/oldtend.js', 'window.MIGTEND=') or []
    hits += [('oldtend', r[0] if r else '', 'column 11') for r in T if isinstance(r, list) and len(r) > 11 and r[11]]
    for f in ('sources-vault.jsonl', 'sources-admin.jsonl'):
        if os.path.exists(os.path.join(out, 'data', f)): errors.append('sources: data/%s is in the site (deploy/build.sh removes it)' % f)
    if hits:
        errors.append('sources: a tender / award source is readable in the data (%d; lock it: python3 -I tools/sources/sealing.py .): %s'
                      % (len(hits), ' | '.join('%s %s %s' % h for h in hits[:10])))
    print('check: tender / award sources readable in the data: %d' % len(hits))
check_sources(out, errors)
if n > LIMIT_FILES:
    errors.append('too many files: %d' % n)
# no page address shows a file extension (khaled 2026-12-22, a standing rule): deploy/clean_urls.py cleaned the links of this build
_pg = {f[:-5] for f in os.listdir(out) if f.endswith('.html')}
_ext = re.compile(r'(?:href|action)=\\?["\'](?:https://(?:www\.)?madeinkuwaitgate\.com)?/?([a-z0-9-]+)\.html?(?=[#?"\'\\])')
for r, _, fs in os.walk(out):
    for f in fs:
        if f.endswith(('.html', '.js')):
            for m in _ext.finditer(open(os.path.join(r, f), encoding='utf-8', errors='replace').read()):
                if m.group(1) in _pg: errors.append('address with a file extension in %s: %s' % (f, m.group(0))); break
idx = os.path.join(out, 'index.html')
if not os.path.exists(idx) or os.path.getsize(idx) < 5000:
    errors.append('index.html is missing or empty')
if errors:
    print('check: REFUSED\n  ' + '\n  '.join(errors)); sys.exit(1)
print('check: OK, %d files' % n)
