# SEO for every page: description, keywords, canonical, Open Graph, Twitter, JSON-LD (Organization, WebSite, BreadcrumbList + page type)
import json as _json
SITE = 'https://madeinuaegate.ae/'
OG_IMG = SITE + 'img/og-cover.jpg'
ORG = {
    "@type": "Organization", "@id": SITE + "#org", "name": "منصة صنع في الإمارات", "alternateName": ["Made in UAE Gate", "ETENDER GATE PORTAL CO. L.L.C"],
    "legalName": "مجمع للتعامل الإلكتروني ايتندر جيت شركة الشخص الواحد ذ.م.م", "vatID": "104120863600003",
    "identifier": [{"@type": "PropertyValue", "propertyID": "رقم الرخصة التجارية – دائرة الاقتصاد والسياحة بدبي", "value": "1145196"},
                   {"@type": "PropertyValue", "propertyID": "رقم السجل التجاري", "value": "1895967"}],
    "url": SITE, "logo": SITE + "img/logo-site.png", "image": OG_IMG, "foundingDate": "2020",
    "email": "info@madeinuaegate.ae", "telephone": "+971569855558",
    "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support", "telephone": "+971569855558", "email": "info@madeinuaegate.ae", "areaServed": "AE", "availableLanguage": ["ar", "en"]},
                     {"@type": "ContactPoint", "contactType": "customer support", "telephone": "+97143984283", "areaServed": "AE"}],
    "address": {"@type": "PostalAddress", "streetAddress": "الطابق الأول، مكتب رقم 103-09، مبنى المخاوي، طريق أم هرير، عود ميثاء", "addressLocality": "دبي", "addressRegion": "دبي", "addressCountry": "AE"},
    "parentOrganization": {"@type": "Organization", "name": "اتحاد الصناعات لدول مجلس التعاون الخليجي", "alternateName": "Federation of GCC Industries", "url": "https://fgccci.org"},
    "areaServed": [{"@type": "Country", "name": "AE"}, {"@type": "AdministrativeArea", "name": "دول مجلس التعاون لدول الخليج العربية"}],
    "sameAs": ["https://www.facebook.com/GCCINDUSTRIALGATE/", "https://twitter.com/GateGcc", "https://www.youtube.com/channel/UCyimDERlKcySe-zRjvw6xAQ"]
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "#web", "url": SITE, "name": "منصة صنع في الإمارات", "alternateName": "Made in UAE Gate", "inLanguage": "ar-AE", "publisher": {"@id": SITE + "#org"},
           "potentialAction": {"@type": "SearchAction", "target": SITE + "market.html?q={search_term_string}", "query-input": "required name=search_term_string"}}
BASE_KW = 'صنع في الإمارات, منصة صناعية, المصانع الإماراتية, المنتجات الوطنية, B2B الإمارات'
# key: (description, keywords, schema type, breadcrumb parent [(name, url)], change frequency, priority)
SEO = {
 'home': ('منصة صنع في الإمارات: البوابة الرقمية للمصانع الإماراتية منذ عام 2020. سوق إلكتروني للمنتجات الوطنية، ومناقصات وطلبات أسعار، ومشاريع وفرص في الإمارات السبع وخمسة أسواق تصدير.', 'مناقصات الإمارات, طلبات عروض أسعار, سوق المنتجات الوطنية, دليل المصانع, اصنع في الإمارات, تصدير', 'WebPage', [], 'daily', '1.0'),
 'about': ('من نحن: منصة صنع في الإمارات تعمل منذ عام 2020 تحت مظلة اتحاد الصناعات لدول مجلس التعاون الخليجي، ويشغّلها مجمع للتعامل الإلكتروني ايتندر جيت في دبي لخدمة المصانع الوطنية.', 'عن المنصة, اتحاد الصناعات الخليجي, مجمع للتعامل الإلكتروني ايتندر جيت, رؤية ورسالة', 'AboutPage', [], 'monthly', '0.7'),
 'market': ('السوق الإلكتروني للمنتجات الإماراتية: اشترِ بالجملة من مصانع وموردين ومنافذ بيع في الإمارات السبع، أو اطلب عرض سعر لكميتك، مع الشحن إلى خمسة أسواق.', 'سوق إلكتروني, منتجات إماراتية, صنع في الإمارات, جملة, موردين, منافذ بيع', 'CollectionPage', [], 'daily', '0.9'),
 'offers': ('آخر عروض منافذ البيع في مدن الإمارات، مع إبراز المنتجات المصنوعة في الإمارات: السعر، والمتجر، والفرع، والمدينة، ومدة العرض، ورابط المصدر.', 'عروض الإمارات, تخفيضات, جمعية الشارقة التعاونية, كارفور, لولو هايبرماركت, منتجات إماراتية', 'CollectionPage', [('السوق', 'market.html')], 'daily', '0.8'),
 'offer': ('تفاصيل العرض: السعر قبل وبعد الخصم بالدرهم، والمتجر والفرع، والمدن التي يتوفر فيها، ومدة العرض ورابط النشرة الرسمية.', 'عرض, سعر, فرع, منتج إماراتي', 'WebPage', [('آخر العروض', 'offers.html')], 'daily', '0.5'),
 'company': ('ملف المصنع أو الشركة في دليل منصة صنع في الإمارات: نبذة عن المنشأة، والقطاع، والإمارة، والمنتجات والخدمات، ومنشآت مشابهة، وطلب عرض سعر مباشر.', 'ملف مصنع, شركة إماراتية, مورد في الإمارات, منتجات المصنع, طلب عرض سعر', 'Organization', [('دليل المصانع', 'factories.html')], 'weekly', '0.7'),
 'suppliers': ('دليل الموردين في الإمارات: شركات توريد المواد الخام والمعدات والخدمات الصناعية المسجّلة في منصة صنع في الإمارات، حسب القطاع والإمارة، مع ملف لكل مورد.', 'موردين الإمارات, شركات توريد, مواد خام, معدات صناعية, موردين دبي, موردين أبوظبي, موردين الشارقة', 'CollectionPage', [('دليل المصانع', 'factories.html')], 'weekly', '0.8'),
 'outlets': ('منافذ بيع المنتج الإماراتي: الهايبر ماركت والجمعيات التعاونية في الإمارات التي تعرض منتجات المصانع الوطنية، مع أحدث العروض والخصومات على المنتجات المصنوعة في الإمارات.', 'منافذ البيع, هايبر ماركت الإمارات, الجمعيات التعاونية, عروض المنتجات الإماراتية, صنع في الإمارات', 'CollectionPage', [('السوق', 'market.html')], 'daily', '0.7'),
 'factories': ('دليل المصانع في الإمارات: مصانع وشركات صناعية في الإمارات السبع مصنّفة حسب القطاع والإمارة والمنتج، مع ملف تعريفي لكل مصنع.', 'دليل المصانع, مصانع الإمارات, شركات صناعية, موردين, مصانع أبوظبي, مصانع دبي, مصانع الشارقة', 'CollectionPage', [], 'weekly', '0.9'),
 'factory': ('ملف المصنع: المنتجات، والقطاع، والموقع، وأسواق التصدير، والصور، وطلب عرض سعر عبر منصة صنع في الإمارات.', 'ملف مصنع, مصنع إماراتي, منتجات, طلب عرض سعر', 'Organization', [('المصانع', 'factories.html')], 'monthly', '0.6'),
 'dashboard': ('لوحة المصنع: المناقصات وطلبات عروض الأسعار حسب القطاع والإمارة، والمشاريع والترسيات وأسواق التصدير.', 'مناقصات, طلبات أسعار, لوحة المصنع', 'WebPage', [], 'daily', '0.8'),
 'opportunity': ('تفاصيل المناقصة أو طلب السعر: الجهة الطارحة، والإمارة، والقطاع، وتاريخ الطرح والإغلاق، ورابط الإعلان الرسمي.', 'مناقصة, طلب عرض سعر, مشتريات, توريد', 'WebPage', [('طلبات الأسعار', 'dashboard.html#rfq')], 'daily', '0.6'),
 'radar': ('رادار الفرص القطاعي: الفرص محلياً حسب الإمارة وفي الأسواق الخليجية والأفريقية والآسيوية والأوروبية، مع المشاريع والجهات والترسيات والإحصاءات.', 'رادار الفرص, تقرير قطاعي, فرص تصدير, إحصاءات', 'WebPage', [('طلبات الأسعار', 'dashboard.html#rfq')], 'daily', '0.7'),
 'winners': ('الشركات الفائزة ونتائج الترسية المعلنة في الإمارات: من فاز بكل عقد، وبكم، ولدى أي جهة، مع رابط المصدر.', 'ترسيات, الشركات الفائزة, عقود, نتائج المناقصات', 'CollectionPage', [('طلبات الأسعار', 'dashboard.html#rfq')], 'weekly', '0.7'),
 'agencies': ('الجهات الحكومية وشبه الحكومية الطارحة للمناقصات في الإمارات حسب القطاع والإمارة، وترسياتها.', 'جهات حكومية, جهات شبه حكومية, مناقصات, مشتريات حكومية', 'CollectionPage', [('طلبات الأسعار', 'dashboard.html#rfq')], 'weekly', '0.6'),
 'entity': ('ملف الجهة أو الشركة: الترسيات والمناقصات المرتبطة بها.', 'ترسية, شركة, جهة حكومية', 'WebPage', [('الشركات الفائزة', 'winners.html')], 'weekly', '0.4'),
 'contractors': ('دليل المقاولين والموردين في الإمارات حسب الإمارة والتخصص.', 'مقاولين, موردين, مقاولين الإمارات', 'CollectionPage', [('المشاريع', 'projects.html')], 'weekly', '0.6'),
 'projects': ('مشاريع الإمارات: المشاريع الحكومية والخاصة في الإمارات السبع، مرحلتها وقيمتها والجهات المنفذة والمواد المطلوبة، مع رابط المصدر.', 'مشاريع الإمارات, مشاريع البناء, مشاريع أبوظبي, مشاريع دبي, حزم المواد', 'CollectionPage', [], 'weekly', '0.8'),
 'project': ('تفاصيل المشروع: المالك والمقاول والاستشاري والقيمة والمرحلة وحزم المواد المطلوبة ورابط المصدر.', 'مشروع, حزم المواد, مقاول, استشاري', 'WebPage', [('المشاريع', 'projects.html')], 'weekly', '0.5'),
 'leads': ('طلبات المواد من المقاولين والاستشاريين في مشاريع الإمارات.', 'طلبات مواد, مقاولين, استشاريين', 'CollectionPage', [('المشاريع', 'projects.html')], 'daily', '0.6'),
 'contractor-leads': ('طلبات المواد من المقاولين: الكمية والإمارة والمهلة والميزانية لكل طلب.', 'طلبات المقاولين, مواد بناء, توريد', 'CollectionPage', [('المشاريع', 'projects.html')], 'daily', '0.7'),
 'consultant-leads': ('طلبات الاستشاريين لإدراج منتجات المصانع الوطنية ضمن قوائم المواد المعتمدة في المشاريع.', 'طلبات الاستشاريين, موافقة المواد, مواصفات', 'CollectionPage', [('المشاريع', 'projects.html')], 'daily', '0.7'),
 'lead': ('تفاصيل طلب المواد: المادة والكمية والإمارة والمهلة والمشروع المرتبط.', 'طلب مواد, توريد', 'WebPage', [('طلبات المقاولين', 'contractor-leads.html')], 'daily', '0.4'),
 'project-news': ('أخبار المشاريع في الإمارات: ترسيات، وبدء تنفيذ، ومراحل جديدة، مع رابط كل مشروع.', 'أخبار المشاريع, ترسيات, مشاريع جديدة', 'CollectionPage', [('المشاريع', 'projects.html')], 'daily', '0.6'),
 'region': ('الإمارات السبع: المناقصات وطلبات الأسعار والمنتجات والمصانع والمشاريع والمناطق الصناعية والحرة في كل إمارة.', 'أبوظبي, دبي, الشارقة, عجمان, أم القيوين, رأس الخيمة, الفجيرة, فرص', 'CollectionPage', [], 'daily', '0.8'),
 'map': ('خريطة الفرص في مدن الإمارات: المناقصات وطلبات الأسعار والمشاريع والمصانع والمناطق الصناعية والحرة في كل مدينة، مع جداول ورسوم بيانية.', 'خريطة الفرص, مدن الإمارات, إحصاءات', 'WebPage', [('الإمارات والمدن', 'region.html')], 'daily', '0.7'),
 'cities': ('المناطق الصناعية والحرة في الإمارات حسب الإمارة: مدينة أبوظبي الصناعية (آيكاد)، وكيزاد، وجبل علي (جافزا)، ومدينة دبي الصناعية، والحمرية، وراكز، ومنطقة الفجيرة الحرة، ومصانع كل منطقة.', 'المناطق الصناعية, المناطق الحرة, كيزاد, جافزا, مدينة دبي الصناعية, راكز', 'CollectionPage', [('الإمارات والمدن', 'region.html')], 'monthly', '0.7'),
 'export-market': ('أسواق التصدير الخمسة للمصانع الإماراتية: المحلي والخليجي والأفريقي والآسيوي والأوروبي، بالفرص والمتطلبات والقطاعات.', 'تصدير, أسواق الخليج, أفريقيا, آسيا, أوروبا, الاتحاد لائتمان الصادرات', 'WebPage', [], 'weekly', '0.7'),
 'intl': ('المنصات الدولية لمنظومة «صنع في»: الخليج والسعودية وقطر والكويت والبحرين وعُمان ومصر وأفريقيا وآسيا وأوروبا.', 'صنع في الخليج, منصات صنع في, منصات دولية', 'CollectionPage', [], 'monthly', '0.5'),
 'register': ('التسجيل والباقات السنوية بالدرهم الإماراتي: اختر الباقة المناسبة لحجم مصنعك وأسواقك، وارفع الرخصة التجارية وشهادة التسجيل الضريبي، وادفع بالتحويل البنكي لتفعيل حسابك.', 'تسجيل مصنع, باقات, اشتراك, الشريك الاستراتيجي, صنع في الإمارات', 'WebPage', [], 'monthly', '0.9'),
 'media-center': ('المركز الإعلامي: أخبار الصناعة الإماراتية بمصادرها، والمرئيات واللقاءات، وأجندة المعارض والفعاليات.', 'أخبار الصناعة, معارض, فعاليات, مرئيات', 'CollectionPage', [], 'daily', '0.7'),
 'bourse': ('البورصة الصناعية: أسعار إغلاق أسهم الشركات الصناعية في سوق أبوظبي للأوراق المالية (ADX) وسوق دبي المالي (DFM)، وأسعار السلع الأساسية مثل حديد التسليح والألومنيوم.', 'سوق أبوظبي للأوراق المالية, سوق دبي المالي, أسهم صناعية, بروج, إمستيل, حديد التسليح', 'WebPage', [], 'daily', '0.6'),
 'deal': ('رحلة الصفقة: من طلب السعر إلى العرض والاتفاق، ودليل جهات التمويل والشحن والتأمين للمصانع.', 'تمويل صناعي, شحن, تأمين, صفقة توريد', 'WebPage', [], 'monthly', '0.5'),
 'track': ('تتبع حالة طلب عرض السعر برقم الطلب.', 'تتبع الطلب, طلب عرض سعر', 'WebPage', [], 'monthly', '0.3'),
 'contact': ('اتصل بمنصة صنع في الإمارات: الهاتف وواتساب والبريد والعنوان في عود ميثاء بدبي، وأرسل استفسارك أو طلب عرض سعر.', 'اتصل بنا, تواصل, دبي', 'ContactPage', [], 'yearly', '0.5'),
 'news': ('أخبار الصناعة الإماراتية والاستثمار والتصدير بمصادرها الأصلية، محدّثة باستمرار.', 'أخبار الصناعة, أخبار المصانع, الاستثمار الصناعي, اصنع في الإمارات', 'CollectionPage', [('المركز الإعلامي', 'media-center.html')], 'daily', '0.7'),
 'videos': ('المرئيات واللقاءات الصناعية: مؤتمرات ولقاءات وجولات مرئية في القطاع الصناعي الإماراتي.', 'فيديو صناعي, لقاءات, مؤتمرات', 'CollectionPage', [('المركز الإعلامي', 'media-center.html')], 'weekly', '0.6'),
 'events': ('رزنامة المعارض والفعاليات الصناعية في الإمارات: التواريخ والأماكن والمنظّمون ومواقع التسجيل.', 'معارض الإمارات, معارض دبي, معارض أبوظبي, فعاليات صناعية, رزنامة', 'CollectionPage', [('المركز الإعلامي', 'media-center.html')], 'weekly', '0.7'),
 'event': ('تفاصيل المعرض: التاريخ والمكان والأجندة والمنظّم والموقع الرسمي، مع الإضافة إلى التقويم.', 'معرض, فعالية, أجندة', 'WebPage', [('المعارض والفعاليات', 'events.html')], 'weekly', '0.5'),
 'admin': ('لوحة إدارة منصة صنع في الإمارات.', '', 'WebPage', [], 'yearly', '0.1'),
 'useful-links': ('المراجع الرسمية ومواقع تهمك: دليل الجهات الصناعية في الإمارات والخليج وأهمية كل جهة للمصنع: الترخيص، والمطابقة والمواصفات، والقيمة الوطنية المضافة (ICV)، والتصدير، والضرائب والجمارك.', 'وزارة الصناعة والتكنولوجيا المتقدمة, اصنع في الإمارات, القيمة الوطنية المضافة, الهيئة الاتحادية للضرائب, الاتحاد لائتمان الصادرات, هيئة التقييس الخليجية', 'CollectionPage', [], 'monthly', '0.6'),
 'tenders': ('المناقصات في الإمارات: مناقصات الجهات الحكومية وشبه الحكومية والشركات من مصادرها الرسمية، مقسّمة على الإمارات السبع، مع الجهة والنشاط وآخر موعد لتقديم العطاءات.', 'مناقصات الإمارات, مناقصات أبوظبي, مناقصات دبي, مناقصات حكومية, عطاءات', 'CollectionPage', [], 'daily', '0.9'),
 'rfqs': ('طلبات عروض الأسعار (RFQs) من الشركات والمقاولين في الإمارات: المنتج والكمية ومكان التسليم والموعد النهائي، مقسّمة حسب الإمارة.', 'طلبات عروض الأسعار, RFQ, طلبات توريد, مشتريات الشركات, طلبات شراء', 'CollectionPage', [], 'daily', '0.9'),
 'legal': ('المركز القانوني لمنصة صنع في الإمارات: الشروط والأحكام، واتفاقية العضوية، وسياسة الخصوصية وحماية البيانات الشخصية، والاسترداد، وإخلاء مسؤولية المناقصات، والشكاوى.', 'الشروط والأحكام, سياسة الخصوصية, حماية البيانات الشخصية, سياسة الاسترداد, المركز القانوني', 'WebPage', [], 'yearly', '0.4'),
}
def _crumbs(title, key, parents):
    items = [{"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE}]
    for i, (n, u) in enumerate(parents):
        items.append({"@type": "ListItem", "position": i + 2, "name": n, "item": SITE + u})
    if key != 'home':
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": title.split(' – ')[0], "item": SITE + key + '.html'})
    return {"@type": "BreadcrumbList", "itemListElement": items}
def seo_head(key, title):
    d = SEO.get(key) or (title, '', 'WebPage', [], 'weekly', '0.5')
    desc, kw, typ, parents = d[0], d[1], d[2], d[3]
    fac = title.split(' – ', 1)[1].strip() if key == 'factory' and ' – ' in title else ''
    if fac and 'صنع في الإمارات' not in fac:
        desc = 'ملف مصنع %s: المنتجات، والقطاع، والموقع، وأسواق التصدير، والصور، وطلب عرض سعر عبر منصة صنع في الإمارات.' % fac
        kw = fac + ', ' + kw
    if key in ('admin', 'dashboard', 'advisor', 'pay', 'pay-admin', '404'):  # advisor: Sultan, the partner members' advisor (signed-in members only)
        return '<meta name="robots" content="noindex, nofollow">\n'
    url = SITE + ('' if key == 'home' else key + '.html')
    page_obj = {"@type": typ, "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "ar-AE", "isPartOf": {"@id": SITE + "#web"}}
    if typ == 'Organization':
        page_obj = {"@type": "Organization", "name": fac or title, "url": url, "description": desc, "address": {"@type": "PostalAddress", "addressCountry": "AE"}}
    graph = {"@context": "https://schema.org", "@graph": [ORG, WEBSITE, page_obj, _crumbs(title, key, parents)]}
    t = title.replace('"', '&quot;'); dd = desc.replace('"', '&quot;')
    return ('<meta name="description" content="%s">\n<meta name="keywords" content="%s">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
            '<link rel="canonical" href="%s">\n<link rel="alternate" hreflang="ar-AE" href="%s">\n<link rel="alternate" hreflang="en" href="%s?lang=en">\n<link rel="alternate" hreflang="x-default" href="%s">\n'
            '<meta name="theme-color" content="#005A2B">\n<link rel="icon" href="img/logo-site.png">\n<link rel="apple-touch-icon" href="img/logo-site.png">\n<link rel="manifest" href="manifest.webmanifest">\n'
            '<meta property="og:type" content="%s">\n<meta property="og:site_name" content="منصة صنع في الإمارات">\n<meta property="og:locale" content="ar_AE">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="%s">\n'
            '<script type="application/ld+json">%s</script>\n') % (dd, BASE_KW + (', ' + kw if kw else ''), url, url, url, url, 'website' if key == 'home' else 'article', t, dd, url, OG_IMG, t, dd, OG_IMG, _json.dumps(graph, ensure_ascii=False))
def seo_files(OUT, keys):
    import datetime
    today = datetime.date.today().isoformat()
    urls = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>\n' % (SITE + ('' if k == 'home' else k + '.html'), today, SEO.get(k, ('', '', '', [], 'weekly', '0.5'))[4], SEO.get(k, ('', '', '', [], 'weekly', '0.5'))[5]) for k in keys if k not in ('dashboard', 'admin', 'advisor'))
    open(OUT + 'sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
    open(OUT + 'robots.txt', 'w', encoding='utf-8').write('User-agent: *\nAllow: /\nDisallow: /dashboard.html\nDisallow: /advisor.html\nDisallow: /register.html#form\n\nSitemap: ' + SITE + 'sitemap.xml\n')
    open(OUT + 'manifest.webmanifest', 'w', encoding='utf-8').write(_json.dumps({"name": "منصة صنع في الإمارات", "short_name": "صنع في الإمارات", "lang": "ar", "dir": "rtl", "start_url": "/", "display": "standalone", "background_color": "#FFFFFF", "theme_color": "#005A2B", "icons": [{"src": "img/logo-site.png", "sizes": "520x252", "type": "image/png", "purpose": "any"}]}, ensure_ascii=False, indent=1))
