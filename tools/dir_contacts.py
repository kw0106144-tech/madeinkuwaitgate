"""Writes the DIRECTORY_CONTACTS list of functions/_lib/dir-contacts.js from data/factories.js (MIGFAC), so the two never disagree.
A row goes in only when its official_email is a generic company mailbox (never a person's address, never a free-mail or an internet
provider's mailbox) and official_email_src is the https page it was read on, one of two kinds (the same rules as officialEmail() in
dir-contacts.js and check_contacts() in deploy/check.py):
  - a page of the company's own website: the mailbox is on that website's domain;
  - an official government source (OFFICIAL_SOURCES: the Public Authority for Industry's Industrial Directory 2023 on pai.gov.kw, owner
    decision 2026-11-29): the mailbox is the one the directory prints for the establishment; when the row has a website, the mailbox is on
    that website's domain.
One mailbox, one entry: when several establishments of one group publish the same mailbox, the entry is the first row and its "units"
lists every row (name, sector, products, governorate), so a request is matched against each of them and the mailbox still gets one notice.
Usage (repo root): python3 -I tools/dir_contacts.py [--check]"""
import json, re, sys
P, J = 'data/factories.js', 'functions/_lib/dir-contacts.js'
# the generic mailboxes: the SAME list as GENERIC_MAILBOXES in functions/_lib/dir-contacts.js and _GEN in deploy/check.py (a test compares the three)
GEN = set("info sales contact contactus contact-us enquiry enquiries inquiry inquiries office export exports marketing procurement purchasing business bd trade orders order customerservice customer.service customercare cs support hello mail admin reception general kuwait q8 connect".split())
FREE = re.compile(r'(^|\.)(gmail|googlemail|hotmail|outlook|live|msn|yahoo|ymail|icloud|me|mac|aol|proton|protonmail|gmx|mail|yandex|zoho|qualitynet|kems|fasttelco|zajil|governorates\.net)\.[a-z.]+$', re.I)
OFFICIAL_SOURCES = ('pai.gov.kw',)   # the same list as OFFICIAL_SOURCE_HOSTS in dir-contacts.js and _OFFICIAL_SOURCES in deploy/check.py


def dom(w):
    return re.sub(r'^www\d*\.', '', re.sub(r'^[a-z]+://', '', str(w or '').strip().lower())).split('/')[0].split('?')[0].split('#')[0].split(':')[0]


def official_source(src):
    return src.lower().startswith('https://') and any(dom(src) == h or dom(src).endswith('.' + h) for h in OFFICIAL_SOURCES)


def ok(e, site, src):
    m = re.match(r'^([a-z0-9][a-z0-9._-]{0,40})@([a-z0-9.-]+\.[a-z0-9-]{1,63})$', e)
    if not m or m.group(1) not in GEN or FREE.search(m.group(2)):
        return False
    d, gov = m.group(2), official_source(src)
    if site and not (d == site or d.endswith('.' + site) or site.endswith('.' + d)):
        return False
    if gov:
        return True
    return bool(site) and src.lower().startswith('https://') and (dom(src) == site or dom(src).endswith('.' + site))


s = open(P, encoding='utf-8').read()
rows = json.loads(s[s.index('window.MIGFAC=') + len('window.MIGFAC='):s.rindex(';')])
out, by = [], {}
for f in rows:
    if not f or not f.get('official_email'):
        continue
    e, site, src = f['official_email'].strip().lower(), dom(f.get('website')), f.get('official_email_src') or ''
    if not ok(e, site, src):
        continue
    unit = {'name': f['name_en'], 'name_ar': f['name_ar'], 'sector': f.get('sector_ar', ''), 'products': ', '.join(f.get('main_products_ar') or []), 'governorate': f.get('region_code', '')}
    if e in by:
        by[e].append(unit)
        continue
    by[e] = [unit]
    out.append({'name': f['name_en'], 'name_ar': f['name_ar'], 'email': e, 'website': site, 'source_url': src, 'sector': unit['sector'], 'products': unit['products'], 'governorate': unit['governorate']})
for x in out:
    if len(by[x['email']]) > 1:
        x['units'] = by[x['email']]
body = 'export const DIRECTORY_CONTACTS = Object.freeze([\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in out) + '\n]);'
j = open(J, encoding='utf-8').read()
new = re.sub(r'export const DIRECTORY_CONTACTS = Object\.freeze\(\[.*?\]\);', lambda m: body, j, count=1, flags=re.S)
n_units = sum(len(v) for v in by.values())
if '--check' in sys.argv:
    print('dir-contacts: %d entries (%d establishments), %s' % (len(out), n_units, 'current' if new == j else 'STALE: run python3 -I tools/dir_contacts.py'))
    sys.exit(0 if new == j else 1)
open(J, 'w', encoding='utf-8').write(new)
print('dir-contacts: %d entries (%d establishments) written' % (len(out), n_units))
