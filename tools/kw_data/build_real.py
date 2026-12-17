"""Writes data/real.js (window.REAL): every item from an official page that was read, with its source URL; nothing typed by hand.
  - news: the Public Authority for Industry's announcements (tools/kw_data/pai-news-2026.json);
  - tenders (Kuwait): the running tenders of the KPC and subsidiaries K-Tendering portal (tools/kw_data/kpc-tenders-2026-11-28.json),
    only those still open on the build day;
  - tenders_intl: the international notices the Qatar platform researched on 2026-11-28 that were checked again here on their official
    source (World Bank notices: the deadline in the World Bank procurement API; Bahrain Tender Board: the notice page shows its number),
    still open (tools/kw_data/intl-tenders-2026-11-28.json);
  - events, market closes and awards: empty until an official source is read (the daily update, tools/daily_media/).
Usage (repo root): python3 -I tools/kw_data/build_real.py [YYYY-MM-DD]"""
import json, os, re, sys, datetime
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
TODAY = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
KT = 'https://ktendering.com.kw/esop/kuw-kpc-host/public/report/runningTenders.jsp?ipc='
PAI_NEWS = 'https://www.pai.gov.kw/ar/web/guest/news-list/-/asset_publisher/zqcw/content/'
SEC_EN = {'المعدات الصناعية': 'Industrial equipment', 'الصيانة والخدمات': 'Maintenance and services', 'النفط والغاز': 'Oil and gas',
          'الأدوية والمنتجات الطبية': 'Pharmaceuticals and medical products', 'الكيماويات': 'Chemicals', 'الكهرباء': 'Electricity',
          'تقنية المعلومات': 'Information technology', 'معدات السلامة': 'Safety equipment', 'زيوت التشحيم': 'Lubricants', 'الأنابيب': 'Pipes'}

def iso(d):
    dd, mm, yy = d.split('/'); return '%s-%s-%s' % (yy, mm, dd)

def place(title):
    t = title.upper()
    if re.search(r'\bMAA\b|-MAA|MAA-', t): return ('ميناء الأحمدي، الأحمدي', 'Mina Al-Ahmadi, Ahmadi', 'AHM')
    if re.search(r'\bMAB\b|MAB-|- MAB', t): return ('ميناء عبدالله، الأحمدي', 'Mina Abdullah, Ahmadi', 'AHM')
    if re.search(r'\bZOR\b|-ZOR', t): return ('الزور، الأحمدي', 'Al-Zour, Ahmadi', 'AHM')
    return ('', '', None)

def main():
    # retired: the one-time first fill of 2026-11-28; the daily update (tools/daily_media/merge.py) owns data/real.js now, and the sources
    # of its inputs are locked in data/sources-vault.jsonl (owner 2026-12-17), so running it again would only overwrite the live data
    raise SystemExit('build_real.py is retired (2026-12-17): data/real.js is kept by tools/daily_media/merge.py')
    EN = {}
    K = json.load(open(B + 'tools/kw_data/kpc-tenders-2026-11-28.json', encoding='utf-8'))['tenders']
    tenders = []
    for r in K:
        close = iso(r['closing'])
        if close < TODAY: continue
        c_ar, c_en, reg = place(r['title_original'])
        ref = re.sub(r'^(RFQ|RFP)#', r'\1 ', r['title_original'].split('_')[0]) if re.match(r'^(RFQ|RFP)#\d+_', r['title_original']) else (r['title_original'].split(' - ')[0] if re.match(r'^[\d/A-Z]+ - ', r['title_original']) else r['event'])
        title_en = re.sub(r'^(RFQ|RFP)#\d+_', '', r['title_original'])
        title_en = re.sub(r'^[\d/A-Z]+ - ', '', title_en).strip()
        typ = ('Public' if r['access'] == 'Public' else 'Limited') + (' – ' + r['type'] if r['type'] not in ('null', '') else '')
        t = {'ref': ref, 'category': 'rfq' if r['title_original'].startswith('RFQ#') else 'tender', 'kind': 'semi-gov',
             'title_ar': r['title_ar'], 'title_en': title_en, 'title_original': r['title_original'],
             'entity_ar': 'مؤسسة البترول الكويتية وشركاتها التابعة (بوابة K-Tendering)', 'entity_en': 'Kuwait Petroleum Corporation and subsidiaries (K-Tendering portal)',
             'region_code': reg, 'city': c_ar, 'city_en': c_en, 'sector_ar': r['sector_ar'], 'sector_en': SEC_EN[r['sector_ar']],
             'publish_date': iso(r['published']), 'closing_date': close, 'procurement_type': typ, 'estimated_value': None, 'currency': None,
             'source_url': KT + r['list'].split('=')[1], 'source_name': 'KPC and subsidiaries K-Tendering Portal – Running Tenders', 'via': 'ktendering.com.kw'}
        tenders.append(t)
        EN[t['title_ar']] = t['title_en']; EN[t['sector_ar']] = t['sector_en']; EN[t['entity_ar']] = t['entity_en']
        if c_ar: EN[c_ar] = c_en
    N = json.load(open(B + 'tools/kw_data/pai-news-2026.json', encoding='utf-8'))['news']
    news = []
    for n in sorted(N, key=lambda x: x['date'], reverse=True):
        news.append({'title_ar': n['title_ar'], 'summary_ar': n['summary_ar'], 'source_name': 'الهيئة العامة للصناعة', 'date': n['date'], 'category_ar': n['category_ar'],
                     'region_code': 'AHM' if 'ميناء عبدالله' in n['title_ar'] and 'الجهراء' not in n['title_ar'] else '', 'url': PAI_NEWS + n['id'], 'image_file': ''})
        EN[n['title_ar']] = n['title_en']; EN[n['summary_ar']] = n['summary_en']
    EN['الهيئة العامة للصناعة'] = 'Public Authority for Industry'
    I = json.load(open(B + 'tools/kw_data/intl-tenders-2026-11-28.json', encoding='utf-8'))['tenders']
    intl = [t for t in I if (t.get('closing_date') or '') >= TODAY]
    for t in intl:
        if t.get('title_en'): EN[t['title_ar']] = t['title_en']
    real = {'news': news, 'events': [], 'market': [], 'awards': [], 'tenders': tenders, 'tenders_intl': intl}
    head = ('/* Researched public data for Made in Kuwait Gate — every item has its source URL. news: the Public Authority for Industry\'s announcements;\n'
            '   tenders (Kuwait): the running tenders of the KPC and subsidiaries K-Tendering portal (read 2026-11-28); tenders_intl: international\n'
            '   notices checked on their official source (World Bank, Bahrain Tender Board); events, market closes and awards: empty until the daily\n'
            '   update adds verified items. Generated by tools/kw_data/build_real.py: do not edit by hand. Amounts in KWD. */\n')
    open(B + 'data/real.js', 'w', encoding='utf-8').write(head + 'window.REAL=' + json.dumps(real, ensure_ascii=False, separators=(',', ':')) + ';\n')
    json.dump(EN, open(B + 'tools/kw_data/real-en.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('real.js: news %d, tenders %d (open on %s), tenders_intl %d' % (len(news), len(tenders), TODAY, len(intl)))

if __name__ == '__main__':
    main()
