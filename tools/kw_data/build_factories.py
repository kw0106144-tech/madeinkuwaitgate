"""Writes data/factories.js (window.MIGFAC, the directory's public-source manufacturers) from tools/kw_data/pai-2016-firms.json (the
Public Authority for Industry's survey of industrial establishments, 2016) and tools/kw_data/majors.json (the official websites of
manufacturers: a few large ones read 2026-11-28, and the websites the Authority's Industrial Directory 2023 lists, each with the general
company mailbox its own site publishes, read 2026-11-29, or, owner decision 2026-11-29, the general company mailbox the directory itself
prints for the establishment). Every row keeps its source; nothing is invented:
  - city / governorate: the industrial area the survey gives (the area → governorate table below, from the Areas of Kuwait list);
  - sector: the survey's sector, split into the platform's sector labels by the words of the establishment's own registered name;
  - main products: the product words of the establishment's registered name (e.g. «Ice Factory» → الثلج), never guessed beyond it;
  - description: the survey's facts only (area, sector, labour force, number of products recorded).
No phone or WhatsApp. official_email is a general company mailbox only (never a person's address, never free mail), with the page it was
read on in official_email_src: a page of the company's own website (the mailbox is on that site's domain), or the Authority's Industrial
Directory 2023 (the mailbox the directory prints for the establishment; on the domain of its website when the directory prints one).
The rule is enforced by tools/dir_contacts.py, functions/_lib/dir-contacts.js and deploy/check.py.
Usage (repo root): python3 -I tools/kw_data/build_factories.py"""
import json, os, re
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
SRC = 'https://www.pai.gov.kw/documents/d/guest/industerial_statistical_report'
PAGE = 'https://www.pai.gov.kw/ar/web/guest/industerial_statistical_report'
AREAS_SRC = 'https://en.wikipedia.org/wiki/Areas_of_Kuwait'
DIR_2023 = 'https://www.pai.gov.kw/documents/d/guest/dalil2023'  # the Authority's Industrial Directory 2023 (the websites of majors.json entries with pai_directory_2023)

# survey area (English, as printed) → (Arabic place, English place, governorate code)
AREA = [
    (r'shuwa?ikh? industrial-?\s*1|industrial shuwa?ikh?-1', ('الشويخ الصناعية 1', 'Shuwaikh Industrial 1', 'CAP')),
    (r'shuwa?ikh? industrial-?\s*2|industrial shuwa?ikh?-2', ('الشويخ الصناعية 2', 'Shuwaikh Industrial 2', 'CAP')),
    (r'shuwa?ikh? industrial-?\s*3|industrial shuwa?ikh?-3', ('الشويخ الصناعية 3', 'Shuwaikh Industrial 3', 'CAP')),
    (r'shuwa?ikh? port', ('ميناء الشويخ', 'Shuwaikh Port', 'CAP')),
    (r'doha port', ('ميناء الدوحة', 'Doha Port', 'CAP')),
    (r'industrial doha', ('الدوحة الصناعية', 'Doha Industrial', 'CAP')),
    (r'mirgab', ('المرقاب', 'Mirqab', 'CAP')),
    (r'south amgh?arah?', ('جنوب أمغرة الصناعية', 'South Amghara Industrial', 'JAH')),
    (r'amgh?ara?h?', ('أمغرة الصناعية', 'Amghara Industrial', 'JAH')),
    (r'kabd', ('كبد', 'Kabd', 'JAH')),
    (r'sulaibiya agricultural', ('الصليبية الزراعية', 'Sulaibiya Agricultural', 'JAH')),
    (r'sula?ibi?y?a?h?', ('الصليبية الصناعية', 'Sulaibiya Industrial', 'FAR')),
    (r'western shu?a?iba', ('الشعيبة الصناعية الغربية', 'West Shuaiba Industrial', 'AHM')),
    (r'eastern shuaiba', ('الشعيبة الصناعية الشرقية', 'East Shuaiba Industrial', 'AHM')),
    (r'e?st ahmadi|east ahmadi', ('شرق الأحمدي', 'East Ahmadi', 'AHM')),
    (r'ahmadi', ('الأحمدي', 'Ahmadi', 'AHM')),
    (r'fahaheel', ('الفحيحيل', 'Fahaheel', 'AHM')),
    (r'wafra', ('الوفرة', 'Wafra', 'AHM')),
    (r'abdullah port', ('ميناء عبدالله', 'Mina Abdullah', 'AHM')),
    (r'sabhan|subhan', ('صبحان الصناعية', 'Sabhan Industrial', 'MUB')),
    (r'al-?\s*rai|alrai', ('الري الصناعية', 'Al-Rai Industrial', 'FAR')),
    (r'andalus', ('الأندلس', 'Andalus', 'FAR')),
    (r'shegaya', ('الشقايا', 'Shaqaya', 'JAH')),
    (r'raw?d?atain|rawdatain', ('الروضتين', 'Rawdatain', 'JAH')),
    (r'abdali', ('العبدلي', 'Abdali', 'JAH')),
    (r'naayem', ('النعايم', 'Al-Naayem', 'JAH')),
    (r'jahra', ('الجهراء', 'Jahra', 'JAH')),
]
GOV = {'CAP': ('العاصمة', 'Capital'), 'HAW': ('حولي', 'Hawalli'), 'FAR': ('الفروانية', 'Farwaniya'), 'AHM': ('الأحمدي', 'Ahmadi'),
       'JAH': ('الجهراء', 'Jahra'), 'MUB': ('مبارك الكبير', 'Mubarak Al-Kabeer')}

def area(a):
    s = a.lower()
    for rx, v in AREA:
        if re.search(rx, s): return v
    raise SystemExit('unknown area: ' + a)

PAI_SEC = {'food': ('الأغذية والمشروبات والتبغ', 'Food, Beverages and Tobacco'), 'textile': ('المنسوجات والملابس والجلود', 'Textiles, Garments and Leather'),
           'wood': ('الصناعات الخشبية ومنتجاتها', 'Wood Industries and Products'), 'paper': ('منتجات الورق والطباعة والنشر', 'Paper Products, Printing and Publishing'),
           'chem': ('المنتجات الكيماوية ومشتقات البترول', 'Chemical Products and Petroleum Derivatives'), 'nonmetal': ('منتجات التعدين غير المعدنية', 'Non-Metal Mining Products'),
           'metal': ('المنتجات المعدنية الأساسية المصنعة', 'Manufactured Basic Metal Products'), 'other': ('منتجات مصنعة أخرى', 'Other Manufactured Products')}

def sector(sec, n):
    s = n.lower()
    if sec == 'food': return 'الأغذية والمشروبات'
    if sec == 'textile': return 'المنسوجات والملابس والجلود'
    if sec == 'wood': return 'الأخشاب والأثاث'
    if sec == 'paper': return 'الورق والطباعة'
    if sec == 'other': return 'إعادة التدوير والخدمات الصناعية'
    if sec == 'chem':
        if re.search(r'pharma|medical', s): return 'الأدوية والمنتجات الطبية'
        if re.search(r'petro|petroleum|oil|lubric|asphalt|catalyst|paraxylene|olefin|grease|calcined|gas|oxygen|fertili', s): return 'البتروكيماويات والنفط والغاز'
        if re.search(r'plastic|sponge|fiberglass|fibre|glass fiber|polystyrene|polyurethane|packing|packaging|pack |pack$|bags|polymer|mattress|insulat|foam|form factory|granules', s): return 'البلاستيك والتغليف والعزل'
        return 'الكيماويات والدهانات والمنظفات'
    if sec == 'nonmetal':
        if re.search(r'glass|marble|tile|mosaic|gypsum|decorat|ceramic|stone|mirror', s): return 'الزجاج والرخام والجبس'
        return 'الأسمنت والخرسانة والطابوق'
    if sec == 'metal':
        if re.search(r'alumin', s): return 'الألمنيوم'
        if re.search(r'electric|cable|panel|boards|lighting|air condition|cooling|refriger|heater|elevator|escalator|control|air duct|heating|power supply|energy', s): return 'الكهرباء والتكييف والتبريد'
        return 'الحديد والصلب والمنتجات المعدنية'
    raise SystemExit(sec)

# the product words of a registered name → the product, in Arabic and English (first match of each group wins; order = priority)
PROD = [
    (r'\bice\b', 'الثلج', 'Ice'), (r'biscuit', 'البسكويت', 'Biscuits'), (r'chocolate', 'الشوكولاتة', 'Chocolate'),
    (r'sweets|confection|halwaji', 'الحلويات', 'Sweets'), (r'pastr|cake|saracake', 'المعجنات والكيك', 'Pastries and cakes'),
    (r'dairy|danish', 'الألبان', 'Dairy products'), (r'poultry', 'الدواجن', 'Poultry'), (r'\begg', 'البيض', 'Eggs'),
    (r'flour|mills\b|\bmills', 'الدقيق', 'Flour'), (r'bakeries|bread|bake\b', 'المخبوزات', 'Bakery products'),
    (r'water bottling|\bwater\b', 'المياه المعبأة', 'Bottled water'), (r'soft drink|beverage|coca', 'المشروبات', 'Beverages'),
    (r'juice', 'العصائر', 'Juices'), (r'\bmeat', 'اللحوم', 'Meat'), (r'fish|shrimp', 'الأسماك والروبيان', 'Fish and shrimp'),
    (r'fodder|animal feed|animal food', 'الأعلاف', 'Animal feed'), (r'canned', 'الأغذية المعلبة', 'Canned food'), (r'chips', 'رقائق البطاطس', 'Potato chips'),
    (r'dates', 'التمور', 'Dates'), (r'protein|fat\b', 'البروتين والدهون', 'Protein and fats'), (r'livestock', 'المواشي', 'Livestock'),
    (r'filling|packing food|packaging food', 'تعبئة وتغليف المواد الغذائية', 'Food filling and packing'),
    (r'tents', 'الخيام', 'Tents'), (r'footwear|shoes', 'الأحذية', 'Footwear'), (r'carpet', 'السجاد', 'Carpets'), (r'leather', 'المنتجات الجلدية', 'Leather products'),
    (r'garment', 'الملابس', 'Garments'), (r'cotton', 'المنتجات القطنية', 'Cotton products'), (r'textile|gulftex', 'المنسوجات', 'Textiles'),
    (r'upholster', 'التنجيد', 'Upholstery'), (r'\bbags\b(?!.*plastic)', 'الحقائب', 'Bags'), (r'quilts|pillows', 'اللحف والوسائد', 'Quilts and pillows'),
    (r'woven labels|embroider', 'الملصقات المنسوجة والتطريز', 'Woven labels and embroidery'),
    (r'shipbuilding|marine boat|\bboat', 'القوارب والسفن', 'Boats and ships'), (r'pallets', 'المنصات الخشبية', 'Wooden pallets'),
    (r'compressed wood', 'الخشب المضغوط', 'Compressed wood'), (r'wood recycling', 'إعادة تدوير الأخشاب', 'Wood recycling'),
    (r'furniture', 'الأثاث', 'Furniture'), (r'carpent|wood', 'الأعمال الخشبية', 'Woodwork'),
    (r'tissue', 'المناديل الورقية', 'Paper tissues'), (r'envelop', 'الأظرف والملفات', 'Envelopes and files'),
    (r'carton|cardboard|boxes', 'الكرتون والعلب الكرتونية', 'Cartons and boxes'), (r'carbonated paper', 'الورق الكربوني', 'Carbon paper'),
    (r'business forms|paper models', 'النماذج الورقية', 'Business forms'), (r'press|printing|print\b', 'الطباعة', 'Printing'),
    (r'publish|journalism|times', 'النشر', 'Publishing'), (r'paper', 'المنتجات الورقية', 'Paper products'),
    (r'plastic pipe|pipes \(poliglass\)|poliglass', 'الأنابيب البلاستيكية', 'Plastic pipes'), (r'plastic bags', 'الأكياس البلاستيكية', 'Plastic bags'),
    (r'spoons|forks|knives', 'أدوات المائدة البلاستيكية', 'Plastic cutlery'), (r'pigment', 'أصباغ البلاستيك', 'Plastic pigments'),
    (r'granules', 'الحبيبات البلاستيكية', 'Plastic granules'), (r'polystyrene', 'منتجات البوليسترين', 'Polystyrene products'),
    (r'polyurethane', 'البولي يوريثين', 'Polyurethane'), (r'fiberglass|glass fiber|g\.r\.c', 'منتجات الألياف الزجاجية', 'Fiberglass products'),
    (r'polyethylene', 'منتجات البولي إيثيلين', 'Polyethylene products'), (r'plastic', 'المنتجات البلاستيكية', 'Plastic products'),
    (r'sponge|mattress', 'الإسفنج والمراتب', 'Sponge and mattresses'), (r'polyester', 'البوليستر', 'Polyester'),
    (r'insulat|leakage barrier|light form', 'مواد العزل', 'Insulation materials'), (r'powder coating', 'دهانات البودرة', 'Powder coatings'),
    (r'paint', 'الدهانات', 'Paints'), (r'shampoo', 'الشامبو', 'Shampoo'), (r'cream', 'الكريمات', 'Creams'),
    (r'detergent|disinfect', 'المنظفات', 'Detergents'), (r'perfume', 'العطور', 'Perfumes'), (r'cosmetic', 'مستحضرات التجميل', 'Cosmetics'),
    (r'soap', 'الصابون', 'Soap'), (r'aerosol', 'منتجات الأيروسول', 'Aerosol products'), (r'adhesive', 'المواد اللاصقة', 'Adhesives'),
    (r'salt|chlorine', 'الملح والكلور', 'Salt and chlorine'), (r'pharma', 'الأدوية', 'Pharmaceuticals'), (r'medical', 'المنتجات الطبية', 'Medical products'),
    (r'gas cylinder', 'تعبئة اسطوانات الغاز', 'Gas cylinder filling'), (r'oxygen|industries gases|industrial gas', 'الغازات الصناعية', 'Industrial gases'),
    (r'asphalt', 'الأسفلت', 'Asphalt'), (r'lubric|oils|\boil company|grease|dana company', 'زيوت التشحيم والزيوت', 'Lubricants and oils'),
    (r'paraxylene', 'البارازايلين', 'Paraxylene'), (r'olefin', 'الأوليفينات', 'Olefins'), (r'fertili', 'الأسمدة', 'Fertilisers'),
    (r'catalyst', 'العوامل الحفازة', 'Catalysts'), (r'calcined coal', 'فحم الكوك المكلس', 'Calcined coke'), (r'national petroleum company', 'المشتقات النفطية المكررة', 'Refined petroleum products'),
    (r'petrochemical', 'البتروكيماويات', 'Petrochemicals'), (r'air filter', 'فلاتر الهواء', 'Air filters'), (r'optic', 'البصريات', 'Optics'),
    (r'electrolyte', 'سوائل البطاريات', 'Battery electrolyte'), (r'batter', 'إعادة تدوير البطاريات', 'Battery recycling'),
    (r'tires|tyres', 'إعادة تدوير الإطارات', 'Tyre recycling'), (r'waste', 'معالجة النفايات وإعادة التدوير', 'Waste treatment and recycling'),
    (r'white spirit', 'الوايت سبيريت', 'White spirit'), (r'drilling fluid', 'سوائل الحفر', 'Drilling fluids'),
    (r'oil well|oilfield|petroleum service|oil service|oil pipelines', 'خدمات النفط', 'Oilfield services'),
    (r'black and white cement', 'الأسمنت الأسود والأبيض', 'Grey and white cement'), (r'ready.?-? ?mix|concrete mixing', 'الخرسانة الجاهزة', 'Ready-mix concrete'),
    (r'precast|prefabricated', 'الخرسانة مسبقة الصب', 'Precast concrete'), (r'cement brick|cement block|\bbricks?\b', 'الطابوق', 'Blocks and bricks'),
    (r'cement', 'الأسمنت ومنتجاته', 'Cement and cement products'), (r'mosaic', 'الموزاييك', 'Mosaic'), (r'tile', 'البلاط', 'Tiles'),
    (r'marble|natural stone', 'الرخام والحجر', 'Marble and stone'), (r'industrial stone', 'الحجر الصناعي', 'Industrial stone'),
    (r'tempered glass', 'الزجاج المقسّى', 'Tempered glass'), (r'mirror', 'المرايا', 'Mirrors'), (r'ceramic', 'السيراميك', 'Ceramics'),
    (r'glass', 'الزجاج', 'Glass'), (r'gypsum ceiling', 'الأسقف الجبسية', 'Gypsum ceilings'), (r'gypsum', 'الجبس', 'Gypsum'),
    (r'decorat', 'مواد وأعمال الديكور', 'Decoration materials'), (r'building materials|bldg', 'مواد البناء', 'Building materials'),
    (r'water heater', 'سخانات المياه', 'Water heaters'), (r'water cooler|refrigerators', 'الثلاجات وبرادات المياه', 'Refrigerators and water coolers'),
    (r'electrical panel|control panel|distribution board|electrical boards|panels', 'اللوحات الكهربائية', 'Electrical panels'),
    (r'power supply box', 'صناديق التغذية الكهربائية', 'Power supply boxes'), (r'cable', 'الكابلات الكهربائية', 'Electric cables'),
    (r'lighting', 'وحدات الإنارة', 'Lighting fixtures'), (r'elevator|escalator', 'المصاعد', 'Elevators'),
    (r'air duct', 'مجاري الهواء', 'Air ducts'), (r'air condition', 'أنظمة التكييف', 'Air-conditioning systems'),
    (r'cooling room|refrigeration|cooling|heating', 'أنظمة التبريد', 'Refrigeration systems'), (r'control unit', 'وحدات التحكم', 'Control units'),
    (r'tin can', 'العلب المعدنية', 'Tin cans'), (r'metal container|containers', 'الحاويات المعدنية', 'Metal containers'),
    (r'household utensil', 'الأدوات المنزلية', 'Household utensils'), (r'kitchen', 'المطابخ والمعدات', 'Kitchens and equipment'),
    (r'ladder', 'السلالم الألمنيوم', 'Aluminium ladders'), (r'extrusion', 'مقاطع الألمنيوم المبثوقة', 'Aluminium extrusions'), (r'brass', 'النحاس', 'Brass'),
    (r'alumin', 'منتجات الألمنيوم', 'Aluminium products'), (r'stainless', 'منتجات الفولاذ المقاوم للصدأ', 'Stainless-steel products'),
    (r'pipe industr|\bpipes?\b', 'الأنابيب', 'Pipes'), (r'valve', 'الصمامات', 'Valves'), (r'foundry', 'المسبوكات المعدنية', 'Metal castings'),
    (r'ferroalloy', 'السبائك الحديدية', 'Ferroalloys'), (r'tanks', 'الخزانات', 'Tanks'), (r'fenc', 'الأسوار', 'Fencing'),
    (r'profile', 'المقاطع المعدنية', 'Metal profiles'), (r'expanded metal', 'المعادن الممددة', 'Expanded metal'),
    (r'k-span|quick span|building systems|steel panel', 'المباني المعدنية الجاهزة', 'Pre-engineered metal buildings'),
    (r'transport vehicle|transport equipment|car stores|cooling transport', 'معدات النقل', 'Transport equipment'),
    (r'container refrigeration', 'تبريد الحاويات', 'Container refrigeration'), (r'cassette', 'أشرطة الكاسيت', 'Cassette tapes'),
    (r'advertising banner|publicity', 'اللوحات الإعلانية', 'Advertising signs'), (r'fire protection', 'معدات الحماية من الحريق', 'Fire-protection equipment'),
    (r'lathe|precision machin', 'أعمال الخراطة والتشغيل الدقيق', 'Machining'), (r'metal furniture|steel furniture|sitting rooms|bedrooms', 'الأثاث المعدني', 'Metal furniture'),
    (r'steel|iron', 'منتجات الحديد والصلب', 'Iron and steel products'), (r'metal', 'الأعمال المعدنية', 'Metalwork'),
]

def products(name):
    s = name.lower(); out = []
    for rx, a, e in PROD:
        if re.search(rx, s) and a not in [x[0] for x in out]:
            out.append((a, e))
        if len(out) >= 3: break
    return out

def slug(n, seen):
    s = re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')[:70].strip('-') or 'factory'
    b, k = s, 2
    while s in seen: s = '%s-%d' % (b, k); k += 1
    seen.add(s); return s

def main():
    D = json.load(open(B + 'tools/kw_data/pai-2016-firms.json', encoding='utf-8'))['firms']
    M = json.load(open(B + 'tools/kw_data/majors.json', encoding='utf-8'))['companies']
    MJ = {m['pai_name_en']: m for m in M}
    rows, seen, EN = [], set(), {}
    for f in D:
        if not f['areas']: raise SystemExit('no area: ' + f['name_en'])
        places = [area(a) for a in f['areas']]
        pl = []
        for p in places:
            if p not in pl: pl.append(p)
        a_ar, a_en, gov = pl[0]
        sec_ar = sector(f['pai_sector'], f['name_en'])
        ps = products(f['name_en'])
        ps_ar = [p[0] for p in ps]
        ps_title = PAI_SEC[f['pai_sector']]
        where_ar = '، '.join('%s (محافظة %s)' % (p[0], GOV[p[2]][0]) for p in pl)
        where_en = ', '.join('%s (%s Governorate)' % (p[1], GOV[p[2]][1]) for p in pl)
        d_ar = 'منشأة صناعية في %s، مدرجة في مسح المنشآت الصناعية لعام 2016 الذي نشرته الهيئة العامة للصناعة في الكويت، ضمن قطاع %s.' % (where_ar, ps_title[0])
        d_en = 'An industrial establishment in %s, listed in the 2016 survey of industrial establishments published by the Public Authority for Industry of Kuwait, in the %s sector.' % (where_en, ps_title[1])
        facts_ar, facts_en = [], []
        if f.get('workers'): facts_ar.append('عدد العاملين في المسح: %s' % format(f['workers'], ',')); facts_en.append('workforce in the survey: %s' % format(f['workers'], ','))
        if f.get('products_n'): facts_ar.append('عدد المنتجات المسجلة في المسح: %s' % f['products_n']); facts_en.append('products recorded in the survey: %s' % f['products_n'])
        if facts_ar: d_ar += ' ' + '، '.join(facts_ar) + '.'; d_en += ' ' + '; '.join(facts_en).capitalize() + '.'
        r = {'name_ar': f['name_ar'], 'name_en': f['name_en'], 'city': a_ar + '، ' + GOV[gov][0], 'region_code': gov, 'sector_ar': sec_ar,
             'main_products_ar': ps_ar, 'website': '', 'source_url': SRC, 'notes': '', 'slug': slug(f['name_en'], seen),
             'description_ar': d_ar, 'description_en': d_en, 'sources': [SRC, PAGE]}
        m = MJ.get(f['name_en'])
        if m:
            r['website'] = m.get('website', '')
            r['sources'] = [SRC]
            for u in ([DIR_2023] if m.get('pai_directory_2023') else []) + [m['source_url'], m.get('official_email_src')]:
                if u and u not in r['sources']: r['sources'].append(u)
            if m.get('products_ar'): r['main_products_ar'] = m['products_ar']; ps = list(zip(m['products_ar'], m['products_en']))
            if m.get('about_ar'): r['description_ar'] = m['about_ar'] + ' ' + d_ar; r['description_en'] = m['about_en'] + ' ' + d_en
            if m.get('official_email'): r['official_email'] = m['official_email']; r['official_email_src'] = m['official_email_src']
        rows.append(r)
        # the English of the data pieces the pages show (the dictionary: data/i18n-en.js, via tools/i18n_add.py)
        EN[r['name_ar']] = r['name_en']; EN[r['city']] = a_en + ', ' + GOV[gov][1]; EN[r['description_ar']] = r['description_en']
        for a, e in ps: EN[a] = e
        for p in pl: EN[p[0]] = p[1]
    SEC_EN = {'الأغذية والمشروبات': 'Food and beverages', 'المنسوجات والملابس والجلود': 'Textiles, garments and leather', 'الأخشاب والأثاث': 'Wood and furniture',
              'الورق والطباعة': 'Paper and printing', 'إعادة التدوير والخدمات الصناعية': 'Recycling and industrial services', 'الأدوية والمنتجات الطبية': 'Pharmaceuticals and medical products',
              'البتروكيماويات والنفط والغاز': 'Petrochemicals, oil and gas', 'البلاستيك والتغليف والعزل': 'Plastics, packaging and insulation',
              'الكيماويات والدهانات والمنظفات': 'Chemicals, paints and detergents', 'الزجاج والرخام والجبس': 'Glass, marble and gypsum',
              'الأسمنت والخرسانة والطابوق': 'Cement, concrete and blocks', 'الألمنيوم': 'Aluminium', 'الكهرباء والتكييف والتبريد': 'Electrical, air-conditioning and refrigeration',
              'الحديد والصلب والمنتجات المعدنية': 'Iron, steel and metal products'}
    EN.update(SEC_EN)
    for k, (a, e) in PAI_SEC.items(): EN[a] = e
    head = ('/* Kuwaiti manufacturers from public official sources: the Public Authority for Industry\'s survey of industrial establishments (2016,\n'
            '   Industrial Statistical Report: area, sector, labour force, number of products) and, for the companies of tools/kw_data/majors.json, their\n'
            '   official website (their own site, most as listed in the Authority\'s Industrial Directory 2023) with the general company mailbox that site\n'
            '   publishes or, where official_email_src is the directory, the one the directory prints for the establishment.\n'
            '   Generated by tools/kw_data/build_factories.py from tools/kw_data/*.json (2026-11-29): do not edit by hand. Not members of the platform. */\n')
    open(B + 'data/factories.js', 'w', encoding='utf-8').write(head + 'window.MIGFAC=' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')
    json.dump(EN, open(B + 'tools/kw_data/factories-en.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    c = Counter(r['sector_ar'] for r in rows)
    print('factories: %d, sectors %d, product names %d (with products: %d)' % (len(rows), len(c), sum(len(r['main_products_ar']) for r in rows), sum(1 for r in rows if r['main_products_ar'])))
    for k, v in c.most_common(): print('  %4d  %s' % (v, k))

if __name__ == '__main__':
    main()
