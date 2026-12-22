#!/usr/bin/env python3
# The governorate a tender's own title names: «بمنطقة العقيلة» -> AHM. Only when every place in the title is in ONE governorate; a title that
# names none, or places of two, stays nation-wide. Nothing is guessed from the buyer's address.
#   python3 -I tools/places.py          fills region_code of the local tenders / RFQs in data/real.js that have none
import json, os, re, sys
P = {
 'CAP': 'الشويخ|الدسمة|الشامية|الخالدية|الفيحاء|القادسية|المنصورية|العديلية|كيفان|الصليبخات|غرناطة|القيروان|شرق|الصوابر|بنيد القار|جزيرة فيلكا|ميناء الدوحة|محطة الدوحة|محطة الدوحة الغربية|محطة الدوحة الشرقية|مجمع توزيع مياه الدوحة|مستشفى الأميري|مستشفى الاميري|مجمع الوزارات|المسجد الكبير|مجلس الأمة|محافظة العاصمة|العاصمة',
 'HAW': 'سلوى|السالمية|الجابرية|الرميثية|الشعب البحري|بيان|مشرف|حولي|مستشفى مبارك الكبير|محافظة حولي',
 'FAR': 'الفروانية|جليب الشيوخ|العارضية|خيطان|الأندلس|الرقعي|استاد جابر|مطار الكويت الدولي|مطار الكويت|محافظة الفروانية',
 'AHM': 'الأحمدي|الاحمدي|المنقف|الفحيحيل|الفنطاس|أبو حليفة|المهبولة|العقيلة|الصباحية|الرقة|الظهر|الوفرة|الخيران|الزور|الشعيبة|ميناء عبدالله|ميناء عبد الله|صباح الأحمد السكنية|صباح الأحمد البحرية|صباح الأحمد الصحية|صباح الأحمد',
 'JAH': 'الجهراء|كبد|الصليبية|المطلاع|العبدلي|الصبية|الصبيه|سعد العبدالله|أمغرة|محافظة الجهراء',
 'MUB': 'صبحان|القرين|العدان|القصور|المسايل|أبو فطيرة|الفنيطيس|محافظة مبارك الكبير',
}
PL = sorted(((p, g) for g, s in P.items() for p in s.split('|')), key=lambda x: -len(x[0]))
B, A = r'(?<![ء-ي])(?:و|ب|ل|لل|بال|وال|ال)?', r'(?![ء-ي])'
ALONE = {'شرق': None, 'بيان': None, 'الظهر': None, 'العاصمة': None}   # ordinary words too: counted only after «منطقة / بمنطقة / محافظة»
def gov(title):
    t = re.sub(r'\s+', ' ', title or ''); found = set()
    for p, g in PL:
        # «لمحافظات حولي والأحمدي ومبارك الكبير»: the governorate's own name counts anywhere
        pre = r'(?:منطقة|بمنطقة|لمنطقة|محافظة|لمحافظة|بمحافظة)\s+' if p in ALONE else B
        r = re.compile(pre + re.escape(p) + A)
        if r.search(t):
            found.add(g); t = r.sub(' ', t)
    if re.search(r'محافظات|محافظتي|المناطق|انحاء|أنحاء', title or '') and len(found) != 1: return None
    if re.search(r'لمحافظات|محافظتي|جميع', title or ''): return None
    return found.pop() if len(found) == 1 else None
def fill(items):
    n = 0
    for t in items:
        if t.get('region_code'): continue
        g = gov(t.get('title_ar') or t.get('title_original'))
        if g: t['region_code'] = g; n += 1
    return n
if __name__ == '__main__':
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'real.js')
    s = open(f, encoding='utf-8').read(); i = s.index('window.REAL=') + len('window.REAL=')
    R, e = json.JSONDecoder().raw_decode(s[i:])
    before = {id(t) for t in R['tenders'] if t.get('region_code')}
    n = fill(R['tenders'])
    for t in R['tenders']:
        if t.get('region_code') and id(t) not in before: print(t['region_code'], '|', (t.get('title_ar') or '')[:150])
    print(n, file=sys.stderr)
    if '--dry' not in sys.argv: open(f, 'w', encoding='utf-8').write(s[:i] + json.dumps(R, ensure_ascii=False, separators=(',', ':')) + s[i + e:])
