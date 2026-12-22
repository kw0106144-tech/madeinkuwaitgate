# -*- coding: utf-8 -*-
"""The open Kuwait tenders whose sector came from a loose word match («ري» in «البحري», «نقل» in «نقل محول») put under the sector their own
title states (khaled 2026-12-22: every tender under its sector), by title. Safe to run again.   python3 -I tools/kw_data/fix_sectors.py"""
import json, re, datetime
P = 'data/real.js'; TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime('%Y-%m-%d')
EN = {'أعمال البناء والمقاولات': 'Construction and contracting', 'الأنظمة الأمنية': 'Security systems', 'الأمن والحراسة': 'Security and guarding', 'المركبات والنقل': 'Vehicles and transport',
      'الكهرباء والطاقة': 'Electricity and energy', 'النفط والغاز': 'Oil and gas', 'تقنية المعلومات': 'Information technology', 'المياه والصرف الصحي': 'Water and sewerage', 'المعدات الطبية': 'Medical equipment',
      'النظافة': 'Cleaning', 'الصيانة والخدمات': 'Maintenance and services', 'توريدات عامة': 'General supplies', 'الخدمات الاستشارية والمهنية': 'Consulting and professional services', 'الأجهزة العلمية وأجهزة القياس': 'Scientific and measuring instruments',
      'الأغذية والتموين': 'Food and catering', 'معدات السلامة ومكافحة الحريق': 'Safety and firefighting equipment', 'التكييف والتبريد': 'Air conditioning and cooling', 'المعدات الصناعية': 'Industrial equipment', 'المواد الكيميائية': 'Chemicals'}
FIX = [('قارب ألمنيوم', 'المركبات والنقل'), ('الشبكة العامة للمجاري', 'المياه والصرف الصحي'), ('سياج أمني', 'الأنظمة الأمنية'), ('الطرق والجسور', 'أعمال البناء والمقاولات'), ('محطات تحويل رئيسية للضغط العالي', 'الكهرباء والطاقة'),
       ('بدالة مستشفى', 'تقنية المعلومات'), ('طرق ومجاري أمطار', 'أعمال البناء والمقاولات'), ('مبنى المنظومة الأمنية', 'الأنظمة الأمنية'), ('الشاملة لأنظمة المراقبة', 'الأنظمة الأمنية'), ('الحماية والأمن لمباني المسجد', 'الأمن والحراسة'),
       ('مشعبات عن بعد', 'النفط والغاز'), ('مشروع اللقيم البديل', 'النفط والغاز'), ('لمشروع اللقيم', 'النفط والغاز'), ('أنابيب المحفز', 'النفط والغاز'), ('النفايات الاكلينيكية', 'النظافة'), ('قناة مآخذ مياه البحر', 'أعمال البناء والمقاولات'),
       ('الصيانة الميكانيكية ل', 'النفط والغاز'), ('خط أنابيب جديد مقاس', 'النفط والغاز'), ('مياه قناني', 'الأغذية والتموين'), ('فاقد المياه', 'المياه والصرف الصحي'), ('حاميات مطاطية بحرية', 'توريدات عامة'),
       ('محول قدرة (300MVA)', 'الكهرباء والطاقة'), ('البريد السريع', 'الصيانة والخدمات'), ('ستئجار مركبات', 'المركبات والنقل'), ('ستئجار سيارات', 'المركبات والنقل'), ('محطات تحويل ثانوية', 'الكهرباء والطاقة'),
       ('مركز البيانات', 'تقنية المعلومات'), ('مركز بيانات', 'تقنية المعلومات'), ('نظام التخطيط والموازنة', 'تقنية المعلومات'), ('أجهزة الخدمة الرئيسية والبرامج', 'تقنية المعلومات'), ('آلات تصوير المستندات', 'الصيانة والخدمات'),
       ('أنظمة وأجهزة الاتصالات بقوة الإطفاء', 'تقنية المعلومات'), ('كاميرات مراقبة لمحطات تعبئة الوقود', 'الأنظمة الأمنية'), ('خطوط رئيسية للمياه العذبة', 'المياه والصرف الصحي'), ('محطات الضخ والتنقية', 'المياه والصرف الصحي'),
       ('ضخ مياه الأمطار', 'المياه والصرف الصحي'), ('صرف مياه الأمطار لمناطق', 'المياه والصرف الصحي'), ('توزيع مياه الدوحة', 'المياه والصرف الصحي'), ('شبكات المياه و الصرف', 'المياه والصرف الصحي'), ('مرافق المعالجة البرية', 'النفط والغاز'),
       ('مبنى المعهد الديني', 'أعمال البناء والمقاولات'), ('روضة أطفال', 'أعمال البناء والمقاولات'), ('زجاجيات', 'الأجهزة العلمية وأجهزة القياس'), ('أدوات مختبرية', 'الأجهزة العلمية وأجهزة القياس'), ('أجهزة علمية', 'الأجهزة العلمية وأجهزة القياس'),
       ('مولدات طوارئ', 'الكهرباء والطاقة'), ('كلية طب الأسنان', 'المعدات الطبية'), ('الميكروبيولوجي', 'الأجهزة العلمية وأجهزة القياس'), ('التحليل الكيماوي', 'الأجهزة العلمية وأجهزة القياس'), ('توريد كيماويات', 'المواد الكيميائية'),
       ('أرواب تخرج', 'توريدات عامة'), ('مضخات بسعات مختلفة لمحطات الضخ', 'المياه والصرف الصحي'), ('سيارة جولف', 'المركبات والنقل'), ('مراقبة التلفزيونية', 'الأنظمة الأمنية')]
C = lambda t: re.sub(r'\s+', ' ', str(t or ''))
s = open(P, encoding='utf-8').read(); i = s.index('window.REAL=') + 12; R, e = json.JSONDecoder().raw_decode(s[i:])
n = 0
for t in R['tenders']:
    if t.get('category') == 'rfq' or (t.get('closing_date') or '') <= TODAY: continue
    v = next((b for a, b in FIX if a in C(t.get('title_ar'))), None)
    if v and t.get('sector_ar') != v: t['sector_ar'], t['sector_en'] = v, EN[v]; n += 1
# one tender entered twice, once by its short number and once by the buyer's full number: the fuller row stays and takes what it lacks
num = lambda r: (re.search(r'(1\d{3})\s*-\s*2026/ ?2027', C(r)) or [None, None])[1]
drop, by = [], {}
for t in R['tenders']:
    k = num(t.get('ref'))
    if not k or 'سكن' not in C(t.get('entity_ar')): continue
    o = by.get(k)
    if not o: by[k] = t; continue
    a, b = (o, t) if len(C(o['title_ar'])) >= len(C(t['title_ar'])) else (t, o)
    print('twice:', a['ref'], '|', b['ref'], '|', a['closing_date'], b['closing_date'])
    if a['closing_date'] != b['closing_date']: continue
    for f, v in b.items():
        if v and not a.get(f): a[f] = v
    by[k] = a; drop.append(id(b))
R['tenders'] = [t for t in R['tenders'] if id(t) not in drop]
open(P, 'w', encoding='utf-8').write(s[:i] + json.dumps(R, ensure_ascii=False, separators=(',', ':')) + s[i + e:])
print('sector set on %d; entered twice, merged: %d' % (n, len(drop)))
