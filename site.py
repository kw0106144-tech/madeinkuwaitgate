# -*- coding: utf-8 -*-
import re, os, shutil
B = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = os.environ.get('MIG_OUT') or (B + 'site/')
if not OUT.endswith('/'): OUT += '/'
os.makedirs(OUT, exist_ok=True)
for _d in ('data', 'img', 'media'):
    if not os.path.exists(OUT + _d): os.symlink(B + _d, OUT + _d)
# UAE: the old sample-factory logo placeholder is retired; any leftover placeholder in a part file gets this neutral factory icon
FAC_ICON = "data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 48 48%27%3E%3Crect width=%2748%27 height=%2748%27 rx=%2710%27 fill=%27%23E6F2EB%27/%3E%3Cpath d=%27M8 38V22l9 6v-6l9 6v-6l9 6V12h5v26z%27 fill=%27%23005A2B%27/%3E%3C/svg%3E"  # quote-free: it is injected inside JS string literals and HTML attributes
pass  # UAE: logo-site.png is the Made in UAE Gate logo (kept as is)
exec(open(B + 'pages.part.py', encoding='utf-8').read())
exec(open(B + 'projects.part.py', encoding='utf-8').read())
exec(open(B + 'leads2.part.py', encoding='utf-8').read())
exec(open(B + 'register.part.py', encoding='utf-8').read())
exec(open(B + 'pay.part.py', encoding='utf-8').read())  # pay.html: invoice payment by bank transfer + receipt upload; pay-admin.html: the owner's review (functions/api/pay)
exec(open(B + 'advisor.part.py', encoding='utf-8').read())  # advisor.html: Sultan, the partner members' advisor (functions/api/sultan)
exec(open(B + 'exportmarket.part.py', encoding='utf-8').read())
exec(open(B + 'registry.part.py', encoding='utf-8').read())
exec(open(B + 'bourse.part.py', encoding='utf-8').read())
exec(open(B + 'deal.part.py', encoding='utf-8').read())
exec(open(B + 'regions.part.py', encoding='utf-8').read())
exec(open(B + 'about.part.py', encoding='utf-8').read())
exec(open(B + 'radar.part.py', encoding='utf-8').read())
exec(open(B + 'map.part.py', encoding='utf-8').read())
exec(open(B + 'offers.part.py', encoding='utf-8').read())
exec(open(B + 'media2.part.py', encoding='utf-8').read())
# UAE: no admin dashboard in this version (will be added later by the owner)
# exec(open(B + 'admin.part.py', encoding='utf-8').read())
exec(open(B + 'legal.part.py', encoding='utf-8').read())
exec(open(B + 'oldlists.part.py', encoding='utf-8').read())
exec(open(B + 'company.part.py', encoding='utf-8').read())
exec(open(B + 'sellers.part.py', encoding='utf-8').read())
exec(open(B + 'assistants.part.py', encoding='utf-8').read())  # sheikha.html, sultan.html: the assistants' public information pages
exec(open(B + 'seo.part.py', encoding='utf-8').read())
exec(open(B + 'profiles.part.py', encoding='utf-8').read())  # company-<slug>.html: one static page per directory company (build_profiles below)

prof = open(B + 'factory-profile.html').read()
BASE_CSS = re.search(r'<style>(.*?)</style>', prof, re.S).group(1)
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap">'

SHARED_CSS = '''
.util { background: var(--green-deep); color: #E6F0EA; font-size: .8rem; }
.util .wrap { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px 18px; padding-block: 6px; }
.util .g { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; }
.util a { color: #E6F0EA; }
.dd .menu.wide { display: grid; grid-template-columns: repeat(2, minmax(150px, 1fr)); column-gap: 4px; min-width: 340px; }
.dd .menu.wide a:first-child, .dd .menu.wide a:last-child { grid-column: 1 / -1; font-weight: 800; }
.util .lng span { display: inline-flex; align-items: center; gap: 6px; } .util .lng span[hidden] { display: none; }
.util .lng { display: inline-flex; align-items: center; gap: 6px; padding: 1px 10px 1px 8px; background: #fff; color: #005A2B; border-color: #fff; font-weight: 700; }
.util .lng .flg { width: 20px; height: 13px; border-radius: 2px; box-shadow: 0 0 0 1px rgba(0,0,0,.15); flex: none; }
.btn-intl { background: var(--surface); color: var(--green); border-color: var(--green); }
.btn-intl:hover { background: var(--green-soft); }

.util button { background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2); color: #fff; border-radius: 6px; padding: 0 9px; cursor: pointer; font-size: .78rem; line-height: 1.8; }
/* phones: the top bar is ONE line — the language, theme and text-size buttons; the e-mail, phone and shortcuts are in the menu and the footer */
@media (max-width: 640px) {
  .util .wrap { flex-wrap: nowrap; padding-block: 4px; gap: 8px; }
  .util .wrap > .g:first-child { display: none; }
  .util .g { flex-wrap: nowrap; gap: 6px; width: 100%; justify-content: space-between; }
  .util #hijri, .util #clk { display: none; }
}
.site-nav { align-items: center; flex-wrap: nowrap !important; gap: 0 !important; }
.site-nav > a, .site-nav .dd > a { white-space: nowrap; font-size: .88rem !important; padding: 6px 8px !important; display: inline-block; }
main#top { scroll-margin-top: 400px; }
.site-nav .dd { position: relative; }
.site-nav .dd > a::after { content: " ▾"; font-size: .7em; }
.site-nav .menu { position: absolute; top: 100%; inset-inline-start: 0; min-width: 220px; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; box-shadow: 0 18px 40px -18px rgba(0,0,0,.35); padding: 6px; display: flex; flex-direction: column; gap: 2px; opacity: 0; visibility: hidden; transform: translateY(8px); transition: all .2s ease; z-index: 40; }
.site-nav .dd:hover .menu, .site-nav .dd:focus-within .menu { opacity: 1; visibility: visible; transform: none; }
.site-nav .menu a { padding: 8px 10px; border-radius: 8px; font-weight: 600; font-size: .88rem; white-space: nowrap; }
.menu-btn2 { display: none; border: 0; background: var(--sunken); border-radius: 8px; padding: 8px 12px; cursor: pointer; font-size: 1.1rem; }
@media (max-width: 1240px) {
  .site-nav { display: none !important; }
  .site-nav.open { display: flex !important; }
  .menu-btn2 { display: inline-flex; margin-inline-start: auto; }
  .site-hdr .wrap { flex-wrap: wrap; }
  .site-nav.open { display: flex; flex-direction: column; align-items: stretch; width: 100%; order: 5; gap: 2px; padding-bottom: 8px; }
  .site-nav.open .menu { position: static; opacity: 1; visibility: visible; transform: none; box-shadow: none; border: 0; padding: 0 12px 0 0; min-width: 0; background: transparent; }
  .hdr-acts { margin-inline-start: 0; }
}
.hdr-acts .btn-gold { background: var(--gold); color: #fff; }
/* English: the longer labels do not fit the 1240px header between 1241 and 1500px (the Home menu lists «International Platforms» too) */
@media (min-width: 1241px) and (max-width: 1500px) { html[lang="en"] .hdr-acts .btn-intl { display: none; } html[lang="en"] .site-nav > a, html[lang="en"] .site-nav .dd > a { padding: 6px 7px !important; } }
@media (max-width: 760px) { .hdr-acts .hide-sm { display: none; } }
.aff2 { display: flex; align-items: center; gap: 12px; margin-top: 12px; flex-wrap: wrap; }
.aff2 a { background: #fff; border-radius: 12px; padding: 6px 10px; display: inline-flex; }
.aff2 img { height: 46px; width: auto; }
.aff2 span { opacity: .9; font-size: .85rem; line-height: 1.5; }
.site-ftr a { color: #E6F0EA; }
.site-ftr a:hover { color: var(--gold); }
.scroll-prog { position: fixed; top: env(safe-area-inset-top, 0px); inset-inline: 0; height: 3px; z-index: 50; background: linear-gradient(90deg, var(--gold), var(--green)); transform-origin: right; transform: scaleX(0); }
.totop { position: fixed; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); inset-inline-start: calc(18px + env(safe-area-inset-left, 0px)); width: 46px; height: 46px; border-radius: 50%; border: 0; background: var(--green); color: #fff; font-size: 1.2rem; cursor: pointer; z-index: 45; box-shadow: 0 10px 24px -8px rgba(0,0,0,.4); transform: translateY(90px); transition: transform .35s cubic-bezier(.2,.8,.2,1); }
.totop.show { transform: none; }

.sbn { position: relative; background: linear-gradient(180deg, #0A2416, #0D3520); padding-block: 26px 22px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); border-block: 1px solid rgba(210,23,42,.35); }
.sbn-in { max-width: 860px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
.sbn-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.sbn-badge { background: var(--gold); color: #fff; font-weight: 800; font-size: .8rem; padding: 3px 14px; border-radius: 99px; box-shadow: 0 0 0 4px rgba(210,23,42,.15); }
.sbn-dots { display: flex; gap: 5px; }
.sbn-dots button { width: 8px; height: 8px; border-radius: 99px; border: 0; padding: 0; background: rgba(255,255,255,.35); cursor: pointer; transition: width .3s ease, background .3s ease; }
.sbn-dots button.on { width: 22px; background: var(--gold); }
.sbn-stage { position: relative; aspect-ratio: 5.6 / 1; width: 100%; border-radius: 14px; overflow: hidden; background: #fff; border: 1px solid rgba(210,23,42,.6); box-shadow: 0 0 0 4px rgba(210,23,42,.1), 0 14px 30px -18px rgba(0,0,0,.6); }
.sbn-s { position: absolute; inset: 0; display: grid; place-items: center; opacity: 0; transform: scale(1.03); transition: opacity .8s ease, transform 1.2s ease; pointer-events: none; overflow: hidden; }
.sbn-s.on { opacity: 1; transform: none; pointer-events: auto; }
.sbn-s .bg { position: absolute; inset: -20px; width: calc(100% + 40px); height: calc(100% + 40px); object-fit: cover; filter: blur(18px) saturate(1.1); opacity: .55; }
.sbn-s .fg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; display: block; }
.sbn-nav { position: absolute; top: 50%; transform: translateY(-50%); z-index: 2; width: 32px; height: 32px; border-radius: 50%; border: 0; background: rgba(6,46,25,.75); color: #fff; font-size: 1.15rem; cursor: pointer; opacity: 0; transition: opacity .2s ease; }
.sbn-stage:hover .sbn-nav, .sbn-nav:focus-visible { opacity: 1; }
.sbn-nav.p { inset-inline-start: 8px; } .sbn-nav.n { inset-inline-end: 8px; }
.sbn-bar { position: absolute; bottom: 0; inset-inline: 0; height: 3px; background: rgba(0,0,0,.08); z-index: 2; }
.sbn-bar i { display: block; height: 100%; width: 0; background: var(--gold); margin-inline-start: auto; }
.sbn-cta { align-self: flex-end; color: var(--gold); font-size: .78rem; font-weight: 700; }
@media (max-width: 600px) { .sbn { padding-block: 18px 16px; } .sbn-nav { opacity: 1; width: 26px; height: 26px; font-size: 1rem; } }
.sbn.core { background: var(--green-soft); border-block-color: var(--line); }
.sbn.core .sbn-badge { background: var(--green); color: #fff; box-shadow: 0 0 0 4px rgba(14,122,66,.12); }
.sbn.core .sbn-stage { border-color: rgba(14,122,66,.35); box-shadow: 0 0 0 4px rgba(14,122,66,.08), 0 14px 30px -20px rgba(11,77,43,.5); }
.sbn.core .sbn-dots button { background: rgba(14,122,66,.25); } .sbn.core .sbn-dots button.on { background: var(--green); }
.sbn.core .sbn-bar i { background: var(--green); } .sbn.core .sbn-cta { color: var(--green); }
.sbn-empty { display: grid; place-items: center; background: repeating-linear-gradient(135deg, var(--sunken) 0 12px, var(--surface) 12px 24px); color: var(--muted); font-weight: 700; }
@media (prefers-reduced-motion: reduce) { .sbn-s { transition: none; } }

.stratb { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px 14px; padding: 8px max(16px, env(safe-area-inset-right, 0px)) 8px max(16px, env(safe-area-inset-left, 0px)); background: linear-gradient(90deg, #003D1D, #005A2B, #003D1D); color: #fff; font-size: .84rem; border-bottom: 1px solid rgba(210,23,42,.4); }
.stratb span:first-child { color: var(--gold); font-weight: 800; } .stratb .go { background: var(--gold); color: #fff; border-radius: 99px; padding: 1px 12px; font-weight: 800; }
.wa-float { position: fixed; bottom: calc(74px + env(safe-area-inset-bottom, 0px)); inset-inline-start: calc(18px + env(safe-area-inset-left, 0px)); width: 46px; height: 46px; border-radius: 50%; background: #25D366; color: #fff; display: grid; place-items: center; z-index: 45; box-shadow: 0 10px 24px -8px rgba(0,0,0,.4); font-size: 1.3rem; }
.ftr-refs { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; margin-top: 22px; }
.ftr-refs a { display: flex; align-items: center; gap: 12px; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18); border-radius: 14px; padding: 12px 16px; color: #fff; transition: background .2s ease, transform .2s ease; }
.ftr-refs a:hover { background: rgba(255,255,255,.16); transform: translateY(-2px); }
.ftr-refs a > span:first-child { font-size: 1.5rem; } .ftr-refs b { display: block; } .ftr-refs small { opacity: .8; font-size: .8rem; } .ftr-refs em { margin-inline-start: auto; font-style: normal; font-weight: 900; }
.ftr-refs .fr1 { background: var(--gold, #D2172A); color: #fff; border-color: transparent; } .ftr-refs .fr1:hover { background: #E23A4B; }
.soc-ic { margin-top: 14px; display: flex; flex-direction: column; gap: 8px; }
.soc-ic b { color: var(--gold, #D2172A); font-size: .9rem; }
.soc-ic div { display: flex; flex-wrap: wrap; gap: 8px; }
.soc-ic a { width: 38px; height: 38px; border-radius: 50%; display: grid; place-items: center; background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2); color: #fff; transition: background .2s ease, transform .2s ease, color .2s ease; }
.soc-ic a:hover, .soc-ic a:focus-visible { background: #fff; color: var(--bc); transform: translateY(-3px); }
.soc-ic svg { width: 19px; height: 19px; }
@media (prefers-reduced-motion: reduce) { .soc-ic a { transition: none; } .soc-ic a:hover { transform: none; } }
.site-hdr { transition: box-shadow .3s ease; }
#mmore { white-space: normal; max-width: 100%; }
.site-hdr.scrolled { box-shadow: 0 8px 24px -14px rgba(0,0,0,.35); }
'''

NAV = [
 ('home', 'الرئيسية', 'home.html', [('الصفحة الرئيسية', 'home.html'), ('من نحن', 'about.html'), ('شيخة: مساعدة المنصة', 'sheikha.html'), ('سلطان: مستشار الشركاء', 'sultan.html'), ('الرؤية والرسالة', 'about.html#vision'), ('الباقات والتسجيل', 'register.html#plans'), ('المنصات الدولية', 'intl.html'), ('البورصة الصناعية', 'bourse.html'), ('المركز القانوني', 'legal.html'), ('المراجع الرسمية ومواقع تهمك', 'useful-links.html')]),
 ('market', 'المنتجات', 'market.html', []),
 ('rfq', 'طلبات الأسعار', 'dashboard.html#rfq', [('سوق طلبات الأسعار (RFQs)', 'rfqs.html'), ('المناقصات الحكومية', 'tenders.html'), ('الشركات الفائزة', 'winners.html'), ('الجهات الحكومية', 'agencies.html'), ('كل الفرص المفتوحة', 'opportunity.html'), ('دليل التمويل والشحن والتأمين', 'deal.html#finance'), ('تتبع حالة الطلب', 'track.html')]),
 ('projects', 'المشاريع', 'projects.html', [('مشاريع الإمارات', 'projects.html'), ('طلبات المواد من المقاولين', 'contractor-leads.html'), ('طلبات الاستشاريين', 'consultant-leads.html'), ('دليل المقاولين والموردين', 'contractors.html'), ('أخبار المشاريع', 'project-news.html')]),
 ('factories', 'المصانع', 'factories.html', []),
 ('cities', 'الإمارات والمدن', 'region.html', [('🗺️ الإمارات السبع', 'region.html'), ('📍 خريطة الفرص في المدن', 'map.html')] + [(n, 'region.html#' + c) for c, n in [('AUH', 'أبوظبي'), ('DXB', 'دبي'), ('SHJ', 'الشارقة'), ('AJM', 'عجمان'), ('UAQ', 'أم القيوين'), ('RAK', 'رأس الخيمة'), ('FUJ', 'الفجيرة')]] + [('🏭 المناطق الصناعية والحرة', 'cities.html')]),
 ('media', 'المركز الإعلامي', 'media-center.html', [('المركز الإعلامي', 'media-center.html'), ('البوابة الإخبارية', 'news.html'), ('المرئيات واللقاءات الصناعية', 'videos.html'), ('رزنامة المعارض والفعاليات', 'events.html')]),
 ('contact', 'اتصل بنا', 'contact.html', []),
]

FLAG_US = '<svg class="flg" viewBox="0 0 38 20" aria-hidden="true"><rect width="38" height="20" fill="#B22234"/><rect y="1.538" width="38" height="1.54" fill="#fff"/><rect y="4.614" width="38" height="1.54" fill="#fff"/><rect y="7.690" width="38" height="1.54" fill="#fff"/><rect y="10.766" width="38" height="1.54" fill="#fff"/><rect y="13.842" width="38" height="1.54" fill="#fff"/><rect y="16.918" width="38" height="1.54" fill="#fff"/><rect width="15.2" height="10.77" fill="#3C3B6E"/><circle cx="1.6" cy="1.3" r=".55" fill="#fff"/><circle cx="4.0" cy="1.3" r=".55" fill="#fff"/><circle cx="6.4" cy="1.3" r=".55" fill="#fff"/><circle cx="8.8" cy="1.3" r=".55" fill="#fff"/><circle cx="11.2" cy="1.3" r=".55" fill="#fff"/><circle cx="13.6" cy="1.3" r=".55" fill="#fff"/><circle cx="2.8" cy="3.3" r=".55" fill="#fff"/><circle cx="5.2" cy="3.3" r=".55" fill="#fff"/><circle cx="7.6" cy="3.3" r=".55" fill="#fff"/><circle cx="10.0" cy="3.3" r=".55" fill="#fff"/><circle cx="12.4" cy="3.3" r=".55" fill="#fff"/><circle cx="1.6" cy="5.3" r=".55" fill="#fff"/><circle cx="4.0" cy="5.3" r=".55" fill="#fff"/><circle cx="6.4" cy="5.3" r=".55" fill="#fff"/><circle cx="8.8" cy="5.3" r=".55" fill="#fff"/><circle cx="11.2" cy="5.3" r=".55" fill="#fff"/><circle cx="13.6" cy="5.3" r=".55" fill="#fff"/><circle cx="2.8" cy="7.3" r=".55" fill="#fff"/><circle cx="5.2" cy="7.3" r=".55" fill="#fff"/><circle cx="7.6" cy="7.3" r=".55" fill="#fff"/><circle cx="10.0" cy="7.3" r=".55" fill="#fff"/><circle cx="12.4" cy="7.3" r=".55" fill="#fff"/><circle cx="1.6" cy="9.3" r=".55" fill="#fff"/><circle cx="4.0" cy="9.3" r=".55" fill="#fff"/><circle cx="6.4" cy="9.3" r=".55" fill="#fff"/><circle cx="8.8" cy="9.3" r=".55" fill="#fff"/><circle cx="11.2" cy="9.3" r=".55" fill="#fff"/><circle cx="13.6" cy="9.3" r=".55" fill="#fff"/></svg>'
FLAG_AE = '<svg class="flg" viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="10" fill="#00732F"/><rect y="10" width="60" height="10" fill="#fff"/><rect y="20" width="60" height="10" fill="#000"/><rect width="16" height="30" fill="#FF0000"/></svg>'

def header(active):
    items = ''
    for k, name, href, sub in NAV:
        cls = ' class="on"' if k == active else ''
        if sub:
            items += ('<div class="dd"><a href="%s"%s>%s</a><div class="menu' + (' wide' if len(sub) > 9 else '') + '">%s</div></div>') % (href, cls, name, ''.join('<a href="%s">%s</a>' % (h, n) for n, h in sub))
        else:
            items += '<a href="%s"%s>%s</a>' % (href, cls, name)
    util = ('<div class="util"><div class="wrap"><div class="g"><a href="contact.html">✉ info@madeinuaegate.ae</a><a href="contact.html" dir="ltr">00971569855558</a><a href="suppliers.html">🏭 الموردون</a><a href="outlets.html">🏬 منافذ البيع</a><a href="contact.html#rfq-form">📝 إرسال طلب عرض</a></div>'
            '<div class="g"><span id="hijri"></span><span id="greg" class="num"></span><span id="clk" class="num"></span><button type="button" id="fsUp" aria-label="تكبير الخط">A+</button><button type="button" id="fsDn" aria-label="تصغير الخط">A−</button><button type="button" id="thm" aria-label="الوضع الليلي">◐</button><button type="button" id="lng" class="lng"><span class="l-en" lang="en" dir="ltr">' + FLAG_US + 'English</span><span class="l-ar" hidden translate="no">' + FLAG_AE + 'العربية</span></button></div></div></div>')
    return (util + '<header class="site-hdr"><div class="wrap"><a class="brand" href="home.html" aria-label="منصة صنع في الإمارات"><img src="img/logo-site.png" alt="منصة صنع في الإمارات"></a>'
            '<span class="proud" title="فخورين بالإمارات – Proud of UAE"><img src="img/proud-uae.webp" alt="فخورين بالإمارات – Proud of UAE" width="47" height="50" decoding="async"></span>'
            '<style>.proud{display:flex;align-items:center;flex:none;padding-inline-start:12px;margin-inline-start:2px;border-inline-start:1px solid var(--line,#e5e7eb)}.proud img{height:50px;width:auto;display:block}'
            '[data-theme="dark"] .proud img{background:#fff;border-radius:8px;padding:2px 4px}@media (max-width:640px){.proud{padding-inline-start:8px}.proud img{height:38px}}</style>'
            '<button class="menu-btn2" id="menuBtn2" type="button" aria-label="القائمة" aria-expanded="false">☰</button>'
            '<nav class="site-nav" id="siteNav" aria-label="القائمة الرئيسية">' + items + '</nav>'
            '<div class="hdr-acts"><a class="btn btn-sm btn-gold" href="register.html">✍️ التسجيل</a><a class="btn btn-sm btn-green hide-sm" href="dashboard.html">دخول المصانع</a><a class="btn btn-sm btn-intl hide-sm" href="intl.html">🌐 المنصات الدولية</a></div></div></header>')

# Footer social icons: Snapchat, Instagram, LinkedIn and TikTok are hidden (hidden attribute) until the owner gives the platform's
# account page on each: they pointed at the networks' home pages, not at an account.
FOOTER = '''<footer class="site-ftr"><div class="wrap"><div class="cols">
<div><h4>منصة صنع في الإمارات</h4><p style="opacity:.85">منصة صنع في الإمارات هي منظومة رقمية متكاملة للصناعة والتوريدات والمشتريات والتصدير، تعمل تحت مظلة اتحاد الصناعات لدول مجلس التعاون الخليجي، أُطلقت في عام 2020، وتُعد المنصة الأولى التي تساعد المصانع الإماراتية في التوسع محلياً وخليجياً وعالمياً، ووصول المنتجات الإماراتية إلى حصة سوقية متطورة.</p>
<div class="aff2"><a href="https://fgccci.org" aria-label="اتحاد الصناعات لدول مجلس التعاون الخليجي"><img src="img/fgcci.svg" alt="اتحاد الصناعات لدول مجلس التعاون الخليجي – Federation of GCC Industries"></a><span>منصة تابعة لاتحاد الصناعات لدول مجلس التعاون الخليجي<br><span dir="ltr">Federation of GCC Industries</span></span></div></div>
<div><h4>المنصة</h4><ul><li><a href="about.html">عن المنصة</a></li><li><a href="market.html">السوق الإلكتروني</a></li><li><a href="factories.html">دليل المصانع</a></li><li><a href="dashboard.html#tenders">المناقصات</a></li><li><a href="cities.html">المناطق الصناعية والحرة</a></li><li><a href="intl.html">المنصات الدولية</a></li><li><a href="sheikha.html">شيخة: مساعدة المنصة</a></li><li><a href="sultan.html">سلطان: مستشار الشركاء</a></li></ul></div>
<div><h4>القطاعات الصناعية</h4><ul><li><a href="market.html#cat-metal">الألمنيوم والحديد والصناعات المعدنية</a></li><li><a href="market.html#cat-petro">البتروكيماويات والبلاستيك</a></li><li><a href="market.html#cat-build">مواد البناء والأسمنت</a></li><li><a href="market.html#cat-food">الأغذية والمشروبات</a></li><li><a href="market.html#cat-med">الأدوية والمستلزمات الطبية</a></li><li><a href="market.html#cat-elec">الكهرباء والتكييف والكابلات</a></li></ul></div>
<div><h4>تواصل معنا</h4><ul><li><a href="contact.html">الطابق الأول، مكتب 103-09، مبنى المخاوي، طريق أم هرير، عود ميثاء، دبي</a></li><li>🕗 من الاثنين إلى الجمعة، من 8 صباحاً حتى 4 عصراً</li><li><a href="contact.html">info@madeinuaegate.ae</a></li><li dir="ltr" style="text-align:right"><a href="tel:+971569855558">00971569855558</a></li><li dir="ltr" style="text-align:right"><a href="tel:+97143984283">+971 4 398 4283</a></li><li><a href="legal.html">⚖️ المركز القانوني</a></li><li><a href="useful-links.html">📚 المراجع الرسمية ومواقع تهمك</a></li></ul><div class="soc-ic" aria-label="حساباتنا على وسائل التواصل الاجتماعي"><b>تابعنا</b><div><a href="https://wa.me/971569855558" target="_blank" rel="noopener" aria-label="واتساب" title="واتساب" style="--bc:#25D366"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 20.5l1.3-4.2A8.6 8.6 0 1 1 8 19.3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M9 8.3c.3-.6.6-.6.9-.6h.5c.2 0 .4.1.5.4l.7 1.7c.1.2 0 .5-.1.6l-.5.6c-.1.2-.1.4 0 .6.6 1 1.4 1.8 2.4 2.4.2.1.4.1.6 0l.6-.6c.2-.2.4-.2.6-.1l1.7.8c.2.1.3.3.3.5 0 .7-.3 1.3-.9 1.6-.7.3-1.6.3-2.9-.3-1.9-.9-3.4-2.4-4.3-4.3-.5-1.1-.4-2.1-.1-2.7z" fill="currentColor"/></svg></a><a href="https://twitter.com/GateGcc" target="_blank" rel="noopener" aria-label="إكس (تويتر)" title="إكس (تويتر)" style="--bc:#111111"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h4.2l11.8 16h-4.2z" fill="currentColor"/><path d="M19.4 4L4.6 20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a><a href="https://www.snapchat.com/" hidden target="_blank" rel="noopener" aria-label="سناب شات" title="سناب شات" style="--bc:#E6C700"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c3 0 5 2.2 5 5.2v2.3l1.8-.5c.6 0 .8.7.3 1-.8.4-1.8.6-2 1 .3 1.3 1.7 2.6 3.1 3 .5.2.3.9-.2 1-1 .2-1.5.3-1.7.9-.2.5-.7.6-1.6.4-1.3-.3-2.2.9-4.7.9s-3.4-1.2-4.7-.9c-.9.2-1.4.1-1.6-.4-.2-.6-.7-.7-1.7-.9-.5-.1-.7-.8-.2-1 1.4-.4 2.8-1.7 3.1-3-.2-.4-1.2-.6-2-1-.5-.3-.3-1 .3-1l1.8.5V8.2C7 5.2 9 3 12 3z" fill="currentColor"/></svg></a><a href="https://www.instagram.com/" hidden target="_blank" rel="noopener" aria-label="إنستغرام" title="إنستغرام" style="--bc:#E1306C"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.9"/><circle cx="17.2" cy="6.8" r="1.2" fill="currentColor"/></svg></a><a href="https://www.linkedin.com/" hidden target="_blank" rel="noopener" aria-label="لينكدإن" title="لينكدإن" style="--bc:#0A66C2"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="3.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 10.5v5.5M8 7.6v.2M11.3 16v-5.5m0 2.7c0-1.7 1-2.8 2.4-2.8 1.4 0 2.3.9 2.3 2.8V16" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" fill="none"/></svg></a><a href="https://www.youtube.com/channel/UCyimDERlKcySe-zRjvw6xAQ" target="_blank" rel="noopener" aria-label="يوتيوب" title="يوتيوب" style="--bc:#FF0000"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.8" y="5.8" width="18.4" height="12.4" rx="4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor"/></svg></a><a href="https://www.tiktok.com/" hidden target="_blank" rel="noopener" aria-label="تيك توك" title="تيك توك" style="--bc:#111111"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3h3c.2 1.9 1.4 3.2 3.3 3.4v3c-1.3 0-2.4-.4-3.3-1v6.4A5.2 5.2 0 1 1 11.8 9.6v3.1a2.2 2.2 0 1 0 2.2 2.2z" fill="currentColor"/></svg></a><a href="https://www.facebook.com/GCCINDUSTRIALGATE/" target="_blank" rel="noopener" aria-label="فيسبوك" title="فيسبوك" style="--bc:#1877F2"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21z" fill="currentColor"/></svg></a></div></div></div>
</div><div class="ftr-refs"><a href="useful-links.html" class="fr1"><span>📚</span><span><b>المراجع الرسمية ومواقع تهمك</b><small>الجهات الصناعية في الإمارات والخليج وأهميتها لمصنعك</small></span><em>←</em></a><a href="legal.html"><span>⚖️</span><span><b>المركز القانوني</b><small>الشروط والخصوصية والعضوية والاسترداد والشكاوى</small></span><em>←</em></a></div><div class="bottom"><span>جميع الحقوق محفوظة © 2026 لمنصة صنع في الإمارات</span><span><a href="legal.html#privacy">سياسة الخصوصية</a> · <a href="legal.html#terms">الشروط والأحكام</a> · <a href="legal.html">المركز القانوني</a> · <a href="dashboard.html">لوحة المصنع</a></span></div></div></footer>
<a class="wa-float" href="https://wa.me/971569855558" aria-label="واتساب">💬</a>
<div class="toast" id="toast" hidden></div>'''

SHARED_JS = '''<script>
(function () {
  try { if (sessionStorage.getItem("mig-bye")) { sessionStorage.removeItem("mig-bye"); document.addEventListener("DOMContentLoaded", function () { var t = document.getElementById("toast"); if (t) { t.textContent = "تم تسجيل الخروج بنجاح 👋"; t.hidden = false; setTimeout(function () { t.hidden = true; }, 3000); } }); } } catch (e) {}
  /* SEO for detail pages: keep title/description/canonical/social tags in sync with the item shown (hash routes) */
  window.MIGSEO = function (t, d, extra) { try { if (t) document.title = t; function m(sel, v) { var e = document.querySelector(sel); if (e && v) e.setAttribute("content", v); } m('meta[property="og:title"]', document.title); m('meta[name="twitter:title"]', document.title); if (d) { m('meta[name="description"]', d); m('meta[property="og:description"]', d); m('meta[name="twitter:description"]', d); } var c = document.querySelector('link[rel="canonical"]'); if (c && location.hash.length > 1) { var u = c.getAttribute("href").split("#")[0] + location.hash; c.setAttribute("href", u); m('meta[property="og:url"]', u); } if (extra) { var j = document.createElement("script"); j.type = "application/ld+json"; j.textContent = JSON.stringify(extra); document.head.appendChild(j); } } catch (e) {} };
  setTimeout(function () { if (location.hash.length > 1 && !window.__seoDone) { var h = document.querySelector("main h1, .phero h1, h1"); var ht = h ? h.textContent.trim() : ""; MIGSEO(ht ? ht + " – منصة صنع في الإمارات" : document.title, ht ? ht + " – منصة صنع في الإمارات" : ""); } }, 900);
  var $ = function (s) { return document.querySelector(s); };
  window.toast = typeof window.toast === "function" ? window.toast : function (m) { var t = $("#toast"); if (!t) return; t.textContent = m; t.hidden = false; clearTimeout(window.__tt); window.__tt = setTimeout(function () { t.hidden = true; }, 2600); };
  document.addEventListener("click", function (e) { var b = e.target.closest("[data-toast]"); if (b && !window.__pageToast) toast(b.getAttribute("data-toast")); });
  var now = new Date();
  try { $("#hijri").textContent = new Intl.DateTimeFormat("ar-AE-u-ca-islamic-umalqura-nu-latn", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Dubai" }).format(now); } catch (e) {}
  $("#greg").textContent = new Intl.DateTimeFormat("ar-AE-u-ca-gregory-nu-latn", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Dubai" }).format(now);
  function clk() { $("#clk").textContent = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit", timeZone: "Asia/Dubai" }).format(new Date()); }
  clk(); setInterval(clk, 1000);
  var fs = 15; try { fs = +localStorage.getItem("mig-fs") || 15; } catch (e) {}
  function setFs(v) { fs = Math.max(13, Math.min(19, v)); document.body.style.fontSize = fs + "px"; try { localStorage.setItem("mig-fs", fs); } catch (e) {} }
  setFs(fs);
  $("#fsUp").onclick = function () { setFs(fs + 1); }; $("#fsDn").onclick = function () { setFs(fs - 1); };
  try { var th = localStorage.getItem("mig-theme"); if (th) document.documentElement.setAttribute("data-theme", th); } catch (e) {}
  $("#thm").onclick = function () { var r = document.documentElement, c = r.getAttribute("data-theme"); var dark = c ? c === "dark" : matchMedia("(prefers-color-scheme: dark)").matches; r.setAttribute("data-theme", dark ? "light" : "dark"); try { localStorage.setItem("mig-theme", dark ? "light" : "dark"); } catch (e) {} };
  $("#lng").onclick = function () { MIGSETLANG(window.MIGLANG === "en" ? "ar" : "en"); };
  $("#menuBtn2").onclick = function () { var n = $("#siteNav"); n.classList.toggle("open"); this.setAttribute("aria-expanded", n.classList.contains("open")); };
  if (!$("#sprog")) { var sp = document.createElement("div"); sp.className = "scroll-prog"; sp.id = "sprog"; document.body.appendChild(sp); var tp = document.createElement("button"); tp.className = "totop"; tp.id = "totop"; tp.setAttribute("aria-label", "العودة للأعلى"); tp.textContent = "↑"; document.body.appendChild(tp); }
  if (location.hash === "#top") { try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {} window.scrollTo(0, 0); }
  var hdr = $(".site-hdr");
  function os() { var h = document.documentElement, k = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight); $("#sprog").style.transform = "scaleX(" + k + ")"; $("#totop").classList.toggle("show", h.scrollTop > 700); if (hdr) hdr.classList.toggle("scrolled", h.scrollTop > 10); }
  window.addEventListener("scroll", os, { passive: true }); os();
  $("#totop").onclick = function () { window.scrollTo({ top: 0, behavior: "smooth" }); };
})();
</script>'''

def sbn(cls, label, badge, slides, cta_href, cta_text):
    # slides: (img, alt, q[, href]) — href defaults to the factories directory (q pre-fills its search)
    sl = [x for x in slides if os.path.exists(B + x[0])]
    if not sl:
        stage = '<a class="sbn-s on sbn-empty" href="%s"><span>مساحة إعلانية محجوزة لـ%s</span></a>' % (cta_href, label)
    else:
        def _a(n, x):
            img, alt, q = x[0], x[1], x[2]
            href = x[3] if len(x) > 3 else 'factories.html'
            ext = ' target="_blank" rel="noopener"' if href.startswith('http') else ''
            dq = ' data-q="%s"' % q if q else ''
            lz = '' if n == 0 else ' loading="lazy"'
            return '<a class="sbn-s%s" href="%s"%s%s><img class="bg" src="%s" alt="" aria-hidden="true"%s><img class="fg" src="%s" alt="%s"%s></a>' % (' on' if n == 0 else '', href, ext, dq, img, lz, img, alt, lz)
        stage = ''.join(_a(n, x) for n, x in enumerate(sl))
    return ('<section class="sbn %s" aria-label="%s"><div class="sbn-in"><div class="sbn-head"><span class="sbn-badge">%s</span><span class="sbn-dots"></span></div>'
            '<div class="sbn-stage">%s<button class="sbn-nav p" type="button" aria-label="السابق">›</button><button class="sbn-nav n" type="button" aria-label="التالي">‹</button><span class="sbn-bar"><i></i></span></div>'
            '<a class="sbn-cta" href="%s">%s</a></div></section>') % (cls, label, badge, stage, cta_href, cta_text)

# UAE strategic partner banner: Al Ain Farms
STRAT = sbn('strat', 'الشركاء الاستراتيجيين', '🏆 الشركاء الاستراتيجيون', [
    ('img/ban-s-alainfarms.jpg', 'مزارع العين – Al Ain Farms: صُنع محلياً بحب', '', 'https://www.alainfarms.com')], 'register.html#strategic', 'مساحتك هنا؟ احجز باقة الشريك الاستراتيجي ←')
PARTNER = sbn('core', 'الشركاء الأساسيين', '🤝 الشركاء الأساسيون', [
    ('img/ban-p-gcg.jpg', 'مجموعة الخليج التجارية – الخدمات الهندسية (Gulf Commercial Group – Engineering Services)', '', 'https://www.gcg-es.com'),
    ('img/ban-p-transem.jpg', 'ترانس إمارات سيستمز (Trans Emirates Systems LLC – Transem)', '', 'https://www.trans-emirates.com'),
    ('img/ban-p-sichem.jpg', 'سيكيم للتصنيع الكيميائي (SICHEM Chemical Manufacturing): تصنيع الكيماويات المتخصصة والخلط حسب الطلب', '', 'https://www.sichem.ae')], 'register.html#partner', 'انضم إلى الشركاء الأساسيين ←')

SBN_JS = """<script>(function(){var red=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;[].forEach.call(document.querySelectorAll(".sbn"),function(sec,k){var st=sec.querySelector(".sbn-stage"),sl=[].slice.call(st.querySelectorAll(".sbn-s")),dots=sec.querySelector(".sbn-dots"),bar=sec.querySelector(".sbn-bar i"),cur=0,T,D=5000+k*700;if(sl.length<2){sec.querySelectorAll(".sbn-nav").forEach(function(b){b.hidden=true});return}dots.innerHTML=sl.map(function(_,i){return '<button type="button" aria-label="بانر '+(i+1)+'"'+(i?'':' class="on"')+'></button>'}).join("");var db=[].slice.call(dots.children);function show(n){cur=(n+sl.length)%sl.length;sl.forEach(function(s,i){s.classList.toggle("on",i===cur)});db.forEach(function(d,i){d.classList.toggle("on",i===cur)});if(bar&&!red){bar.style.transition="none";bar.style.width="0";void bar.offsetWidth;bar.style.transition="width "+D+"ms linear";bar.style.width="100%"}}function auto(){clearInterval(T);if(!red)T=setInterval(function(){show(cur+1)},D)}sec.querySelector(".sbn-nav.n").onclick=function(){show(cur+1);auto()};sec.querySelector(".sbn-nav.p").onclick=function(){show(cur-1);auto()};dots.addEventListener("click",function(e){var i=db.indexOf(e.target);if(i>-1){show(i);auto()}});st.addEventListener("mouseenter",function(){clearInterval(T);if(bar){bar.style.transition="none"}});st.addEventListener("mouseleave",function(){show(cur);auto()});st.addEventListener("click",function(e){var a=e.target.closest(".sbn-s");if(a&&a.dataset.q){try{sessionStorage.setItem("mig-q",a.dataset.q)}catch(x){}}});var x0=null;st.addEventListener("touchstart",function(e){x0=e.touches[0].clientX},{passive:true});st.addEventListener("touchend",function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){show(cur+(dx>0?1:-1));auto()}x0=null});show(0);auto()})})();</script>"""
# subscriber-only pages (owner decision 2026-11-26): data/plan.js MIGPLAN.gate — a visitor goes to the plans, a registered company not
# activated yet sees «حسابك قيد التفعيل», a lower plan sees the upgrade; open inside Sheikha's shared screen (her guided tour).
# Levels: data/plan.js FEAT (tenders / rfq = Basic; awards, projects, leads, radar = Core Partner). track.html stays open (a buyer tracks a request).
# Members only (owner decision 2026-11-28): the LISTS of tenders, RFQs, awards, projects and project news are public with each item's
# teaser (tools/opps_split.mjs; data/opps.js) and a click on an item opens the registration page with its plan (MIGOPP.go); the pages
# below stay whole-page gated (the detail pages, the entity / contractor directories, the radar report). A visitor lands on
# register.html#<plan of the section>.
PAGE_GATES = {
  'agencies': ('tenders', 'الجهات الحكومية', 'Government entities'),
 'deal': ('tenders', 'دليل التمويل والشحن والتأمين', 'The finance, shipping and insurance guide'),
 'entity': ('awards', 'تفاصيل الترسيات والشركات الفائزة', 'Award details'),
 'project': ('projects', 'تفاصيل المشروع', 'Project details'),
 'contractors': ('projects', 'دليل المقاولين والموردين', 'Contractors and suppliers directory'),
 'leads': ('leads', 'طلبات المقاولين والاستشاريين', 'Contractor and consultant requests'),
 'lead': ('leads', 'تفاصيل الطلب', 'Request details'),
 'contractor-leads': ('leads', 'طلبات المواد من المقاولين', 'Contractor material requests'),
 'consultant-leads': ('leads', 'طلبات الاستشاريين', 'Consultant requests'),
 'radar': ('radar', 'تقرير رادار الفرص القطاعي', 'The sector opportunity radar'),
}
# Sheikha on every page (the live call ported from Made in Egypt Gate): the captions, the holographic workspace, the call itself and
# her standing figure — in this order (data/sheikha-call.js must run before data/sheikha-live.js: inside the call's shared screen it marks
# the page as embedded). data/call-holo.js is loaded by the call when it opens: its version is given here (bust.py versions src= only).
import hashlib as _hl
_CH_V = _hl.md5(open(B + 'data/call-holo.js', 'rb').read()).hexdigest()[:8] if os.path.exists(B + 'data/call-holo.js') else ''
# the language files change with every new translation: version them by content so browsers and the edge never keep an old dictionary
_I18N_V = _hl.md5(open(B + 'data/i18n.js', 'rb').read()).hexdigest()[:8]
_I18N_EN_V = _hl.md5(open(B + 'data/i18n-en.js', 'rb').read()).hexdigest()[:8]
I18N_TAG = '<script>window.I18N_V="?v=%s";</script><script src="data/i18n.js?v=%s"></script>' % (_I18N_EN_V, _I18N_V)
SHEIKHA_JS = ('<script>window.MIGVER_CH="?v=%s";</script>' % _CH_V if _CH_V else '') + '<script src="data/captions.js" charset="utf-8" defer></script><script src="data/holo.js" defer></script><script src="data/sheikha-call.js" charset="utf-8" defer></script><script src="data/sheikha-live.js" defer></script>'
# Shared helpers every page script may use (ES5):
#  MIGTODAY()  = today's date in the UAE (Asia/Dubai = UTC+4 all year, no daylight saving) as YYYY-MM-DD: deadlines and offer
#                validity are compared with the UAE date, never with the visitor's own time zone;
#  MIGOPPID(i) = the URL-safe, unique id of the local tender REAL.tenders[i] for opportunity.html#<id> (lower case; letters, digits,
#                "_" and "-"; a repeated reference gets "-2", "-3" …); MIGOPPKEY(s) turns any hash (old "#ETabc/12", percent-encoded)
#                into the same form, so old links keep working;
#  MIGOFFOK(o) = a retail offer (data/offers.js) is still valid today: no end date (the store's standing online price) or valid_to
#                not before today's UAE date. Ended offers are never listed as current.
#  MIGOWN(u)   = true for a link to the OLD site's pages on this domain (madeinuaegate.ae/factories/…, /products/…, /tenders/…, old
#                news posts): those pages do not exist here (deploy/old_urls.py sends them on with a 301), so pages never show them
#                as a source or as «the page on the platform's site».
EARLY_JS = ('<script>window.MIGTODAY=function(){return new Date(Date.now()+144e5).toISOString().slice(0,10)};'
            'window.MIGOWN=function(u){return /^https?:\\/\\/(www\\.)?madeinuaegate\\.ae\\//i.test(String(u||""))};'
            'window.MIGOFFOK=function(o){return !!o&&(!o.valid_to||String(o.valid_to)>=MIGTODAY())};'
            'window.MIGOPPKEY=function(s){s=String(s==null?"":s);try{s=decodeURIComponent(s)}catch(e){}return s.toLowerCase().replace(/[^a-z0-9_-]+/g,"-").replace(/^-+|-+$/g,"")};'
            'window.MIGOPPID=function(i){var R=window.REAL&&REAL.tenders||[];if(!MIGOPPID.m||MIGOPPID.n!==R.length){var seen={};MIGOPPID.n=R.length;MIGOPPID.m=R.map(function(t,k){var b=t.ref?MIGOPPKEY("et"+t.ref):"";if(!b||b==="et")b="md"+(k+1);var id=b,n=2;while(seen[id])id=b+"-"+n++;seen[id]=1;return id})}return MIGOPPID.m[i]||"md"+(i+1)};</script>')
def page(title, active, css, body, js, main=False, key=''):
    head = '<title>%s</title>\n%s%s\n<style>%s%s%s</style>\n' % (title, seo_head(key, title) if main else '', FONTS, BASE_CSS, SHARED_CSS, css)
    html = I18N_TAG + EARLY_JS + head + '<script src="data/plan.js"></script><script src="data/guard.js" defer></script><script src="data/mig-api.js"></script><script src="data/opps.js"></script><script src="data/mig-inquiry.js"></script><script src="data/regions.js"></script><script src="data/real.js"></script><script src="data/factories.js"></script><script src="fac-paths.js"></script>' + '<div dir="rtl" lang="ar">' + header(active) + body.replace('<!--STRAT-->', STRAT).replace('<!--PARTNER-->', PARTNER) + FOOTER + '</div>' + SHARED_JS + SBN_JS + js + SHEIKHA_JS + '<script src="data/seo.js"></script>'
    html = html.replace('{{LOGO_OGC}}', FAC_ICON)
    html = html.replace('@media (prefers-color-scheme: dark)', '@media not all').replace('matchMedia("(prefers-color-scheme: dark)").matches', '(document.documentElement.getAttribute("data-theme") === "dark")')
    if main:
        return html
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' + seo_head(key, title) +
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
            + html + '</body></html>')

def split_part(path):
    s = open(path).read()
    css = ''.join(re.findall(r'<style>(.*?)</style>', s, re.S))
    s2 = re.sub(r'<style>.*?</style>', '', s, flags=re.S)
    js = ''.join('<script>' + x + '</script>' for x in re.findall(r'<script>(.*?)</script>', s2, re.S))
    body = re.sub(r'<script>.*?</script>', '', s2, flags=re.S)
    return css, body, js

AFF_FIX = [('التابعة لاتحاد غرف دول مجلس التعاون الخليجي', 'التابعة لاتحاد الصناعات لدول مجلس التعاون الخليجي'), ('المنصة تابعة لاتحاد غرف دول مجلس التعاون الخليجي', 'المنصة تابعة لاتحاد الصناعات لدول مجلس التعاون الخليجي')]
def fix(s):
    for a, b in AFF_FIX: s = s.replace(a, b)
    return s

# The directory counts (home, about, factories): the factories page's own code (pages.part.py FAC_DIR_JS) run on the data files,
# so every page prints the same number — the companies the directory lists — and the number of sectors in its filter.
def _dir_counts():
    import subprocess
    js = ("var vm=require('vm'),fs=require('fs'),c={};c.window=c;vm.createContext(c);"
          "['regions','factories','oldfac'].forEach(function(f){vm.runInContext(fs.readFileSync(process.argv[1]+'data/'+f+'.js','utf8'),c)});"
          "vm.runInContext(process.argv[2]+';var __S={};FAC.forEach(function(f){__S[f[1]]=1});var __OUT=FAC.length+\" \"+Object.keys(__S).length;',c);"
          "console.log(c.__OUT)")
    out = subprocess.run(['node', '-e', js, B, FAC_DIR_JS], capture_output=True, text=True, check=True).stdout.split()
    if len(out) != 2 or not all(x.isdigit() and int(x) > 0 for x in out):
        raise SystemExit('directory count failed: %r' % out)
    return out[0], out[1]
N_DIR, N_SEC = _dir_counts()
print('directory: %s companies, %s sectors' % (N_DIR, N_SEC))

# Every count a page prints is computed here from the data files (owner 2026-11-28: «every number on the home page and sub-pages is
# computed from the data and agrees across pages»). Pages write {{N_<KEY>}}; the page writer below fills it in every page (markup,
# scripts, meta) and stops the build on a placeholder it does not know. deploy/check.py reads _counts.json and refuses a page whose
# number next to a directory / tender / RFQ / award / project / product / news word is not one of these (or an approved figure).
import json as _json
COUNT_TZ = 4  # the UAE date (UTC+4): «open now» as of the build day, as the pages count it
def _data(fn, var):
    for ln in open(B + 'data/' + fn, encoding='utf-8'):
        if ln.startswith(var + '='):
            return _json.loads(ln[len(var) + 1:].strip().rstrip(';'))
    raise SystemExit('count: %s not found in data/%s' % (var, fn))
def _floor(n):
    """«أكثر من N»: the largest round number below the count (561 → 550), so the words stay true"""
    st = 10 if n < 200 else 50 if n < 1000 else 100 if n < 10000 else 1000
    return max(0, (n - 1) // st * st)
def _today_local():
    import datetime as _dt
    return (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=COUNT_TZ)).strftime('%Y-%m-%d')
_R = _data('real.js', 'window.REAL')
_regs = set(re.findall(r'\["([A-Z]{3})", "', open(B + 'data/regions.js', encoding='utf-8').read())) or None
_td = _today_local()
_open_loc = len([t for t in _R.get('tenders', []) if t and (not t.get('region_code') or not _regs or t['region_code'] in _regs) and (t.get('closing_date') or '') > _td])
_open_int = len([t for t in _R.get('tenders_intl', []) if t and (t.get('closing_date') or '') > _td])
_pj = [l for l in open(B + 'data/projects.js', encoding='utf-8') if l.startswith('MIG.PROJECTS_REAL = ')]
COUNTS = {'N_DIR': int(N_DIR), 'N_SEC': int(N_SEC), 'N_FAC': len([x for x in _data('factories.js', 'window.MIGFAC') if x is not None]),
          'N_PROD': len([x for x in _data('oldprod.js', 'window.MIGOLDP') if x is not None]), 'N_RFQ': len([x for x in _data('oldrfq.js', 'window.MIGRFQ') if x is not None]),
          'N_TEND': len([x for x in _data('oldtend.js', 'window.MIGTEND') if x is not None]),
          'N_ALL': len(_R.get('tenders', [])) + len(_R.get('tenders_intl', [])), 'N_OPEN': _open_loc + _open_int,
          'N_AWARDS': len(_R.get('awards', [])), 'N_NEWS': len(_R.get('news', [])), 'N_EVENTS': len(_R.get('events', [])),
          'N_PROJ': len(_json.loads(_pj[0][len('MIG.PROJECTS_REAL = '):].strip().rstrip(';'))) if _pj else 0,
          'N_ZONES': len(_data('zones.js', 'window.MIGZONES')), 'N_VIDEOS': len(_data('videos.js', 'window.MIGVIDS'))}
for _k in ('N_DIR', 'N_PROD', 'N_TEND', 'N_RFQ'):
    COUNTS[_k + '_FLOOR'] = _floor(COUNTS[_k])
def _fmt(n):
    return '{:,}'.format(n) if n >= 1000 else str(n)
def fill_counts(h, where=''):
    for _k, _v in COUNTS.items():
        h = h.replace('{{%s}}' % _k, str(_v) if not _k.endswith('_FLOOR') else _fmt(_v))
    if '{{N_' in h:
        raise SystemExit('unknown count placeholder %s in %s' % (re.search(r'\{\{N_[A-Z_]*\}\}', h).group(0), where))
    return h
print('counts: ' + ', '.join('%s=%s' % kv for kv in sorted(COUNTS.items())))

pages = {}
# home
css, body, js = split_part(B + 'home2.part.html')
body = body.replace('<div class="scroll-prog" id="sprog"></div><button class="totop" id="totop" aria-label="العودة للأعلى">↑</button>', '')
# counts on the home page come from the data files (the browser updates them again from the loaded data where it can)
import json as _json
def _count(fn, var):
    try:
        for ln in open(B + 'data/' + fn, encoding='utf-8'):
            if ln.startswith(var + '='):
                return str(len([x for x in _json.loads(ln[len(var) + 1:].strip().rstrip(';')) if x is not None]))  # an emptied slot (removed duplicate) is not counted
        return '0'
    except Exception:
        return '0'
body = body.replace('{{N_PROD}}', _count('oldprod.js', 'window.MIGOLDP')).replace('{{N_RFQ}}', _count('oldrfq.js', 'window.MIGRFQ')).replace('{{N_DIR}}', N_DIR).replace('{{N_FAC}}', _count('factories.js', 'window.MIGFAC'))
pages['home'] = ('منصة صنع في الإمارات', 'home', css, fix(body), js.replace('{{DASH}}', 'dashboard.html').replace('{{PROFILE}}', 'factories.html'))
# market
css, body, js = split_part(B + 'market.part.html')
pages['market'] = ('سوق صنع في الإمارات', 'market', css + '\n.spr { display: block; width: 100%; aspect-ratio: 1; background-size: 1000% 1000%; background-repeat: no-repeat; }\n.th { width: 100%; min-width: 0; } .th > .spr { width: 100%; height: 100%; min-width: 64px; min-height: 64px; }', body, '<script src="data/oldprod.js"></script><script src="data/oldfac.js"></script>' + js)
# dashboard
css, body, js = split_part(B + 'dash.part.html')
pages['dashboard'] = ('لوحة المصنع – صنع في الإمارات', 'rfq', css, body, '<script src="data/oldrfq.js"></script><script src="data/projects.js"></script>' + js)
# factory profile
pm = prof[prof.index('<main class="wrap" id="top">'):prof.index('<footer class="site-ftr">')]
pj = '<script>' + re.findall(r'<script>(.*?)</script>', prof, re.S)[-1] + '</script>'
_crumb = re.search(r'<a href="#top">الرئيسية</a><span>›</span><a href="#top">المصانع</a><span>›</span><a href="#top">(.*?)</a>', pm)
if _crumb:
    _sec = _crumb.group(1)
    _cat = next((c for k, c in [('زجاج', 'cat-glass'), ('معاد', 'cat-metal'), ('ألمنيوم', 'cat-metal'), ('حديد', 'cat-metal'), ('بناء', 'cat-build'), ('أسمنت', 'cat-build'), ('بلاستيك', 'cat-plastic'), ('غذ', 'cat-food'), ('كهرب', 'cat-elec'), ('بتروكيم', 'cat-petro'), ('دواء', 'cat-med'), ('أدوية', 'cat-med'), ('أثاث', 'cat-furn')] if k in _sec), '')
    pm = pm.replace(_crumb.group(0), '<a href="home.html">الرئيسية</a><span>›</span><a href="factories.html">المصانع</a><span>›</span><a href="market.html%s">%s</a>' % ('#' + _cat if _cat else '', _sec))
for a, b in [('<a class="sim" href="#top"><span class="av">ز</span>', '<a class="sim" href="market.html#cat-glass"><span class="av">ز</span>'),
             ('<a class="sim" href="#top"><span class="av">أ</span>', '<a class="sim" href="market.html#cat-metal"><span class="av">أ</span>'),
             ('<a class="sim" href="#top"><span class="av">ب</span>', '<a class="sim" href="market.html#cat-build"><span class="av">ب</span>'),
             ('<a class="btn btn-green" href="#devnotes">إدارة ملف المصنع</a>', '<a class="btn btn-green" href="dashboard.html#profile">إدارة ملف المصنع</a>'),
             ('data-toast="يفتح صفحة المنتج في السوق">التفاصيل</button>', 'onclick="location.href=\'market.html\'">التفاصيل</button>')]:
    pm = pm.replace(a, b)
pm = pm.replace('<a class="sim" href="#top">', '<a class="sim" href="factories.html">')
pj = pj.replace('<button class="btn btn-sm btn-line" data-toast="يفتح صفحة المنتج في السوق">التفاصيل</button>', '<button class="btn btn-sm btn-line" type="button" data-pdet="\' + p[1] + \'">التفاصيل</button>')
# factory name for the page title comes from the sample profile itself (factory-profile.html <h1>)
_h1 = re.search(r'<h1[^>]*>(.*?)(?:<small|</h1>)', pm, re.S)
FAC_NAME = re.sub(r'<[^>]+>', '', _h1.group(1)).strip() if _h1 else ''
# PDET: generic product-details modal for the sample factory profile — reads the product card it was opened from
PDET = """<style>.pdov{position:fixed;inset:0;z-index:90;background:rgba(4,25,14,.6);display:grid;place-items:center;padding:16px}.pdov .box{background:var(--surface);color:var(--fg);border-radius:18px;max-width:760px;width:100%;max-height:90vh;overflow:auto;display:grid;grid-template-columns:300px minmax(0,1fr)}.pdov .im{background:#EEF6F2 url(img/p0.jpg) center/cover;min-height:280px;border-radius:18px 0 0 18px;position:relative}.pdov .im b{position:absolute;bottom:12px;inset-inline-start:12px;background:rgba(6,46,25,.85);color:#fff;border-radius:8px;padding:2px 10px}.pdov .bd{padding:20px;display:flex;flex-direction:column;gap:10px}.pdov h2{font-size:1.25rem;font-weight:900}.pdov dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:0;font-size:.88rem}.pdov dt{color:var(--muted)}.pdov dd{margin:0;font-weight:700}.pdov .x{position:absolute;top:10px;inset-inline-end:10px;width:34px;height:34px;border-radius:50%;border:0;background:#fff;cursor:pointer;font-size:1rem}.pdov .acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto}@media(max-width:640px){.pdov .box{grid-template-columns:1fr}.pdov .im{border-radius:18px 18px 0 0;min-height:180px}}</style><script>(function(){
function esc(t){return String(t==null?"":t).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
document.addEventListener("click",function(e){var b=e.target.closest("[data-pdet]");if(!b)return;var v=b.getAttribute("data-pdet"),card=b.closest(".prod,article"),h=document.querySelector("main h1"),fac="";
if(h){fac=(h.childNodes[0]&&h.childNodes[0].nodeType===3?h.childNodes[0].textContent:h.textContent).trim();}
var t=card&&card.querySelector("h3")?card.querySelector("h3").textContent.trim():"منتج";var badge=card&&card.querySelector(".mm")?card.querySelector(".mm").textContent.trim():"";
var bg="",th=card&&card.querySelector(".thumb");if(th){var cs=getComputedStyle(th).backgroundImage;if(cs&&cs!=="none")bg=cs;var im=th.querySelector("img");if(!bg&&im)bg='url("'+im.currentSrc+'")';}
var rows="";if(card)[].forEach.call(card.querySelectorAll(".row"),function(r){var c=r.children;if(c.length>1)rows+="<dt>"+esc(c[0].textContent)+"</dt><dd"+(c[1].classList.contains("num")?' class="num" dir="ltr" style="text-align:right"':"")+">"+esc(c[1].textContent)+"</dd>";});
var o=document.createElement("div");o.className="pdov";o.innerHTML='<div class="box" role="dialog" aria-modal="true" aria-label="'+esc(t)+'" style="position:relative"><button class="x" type="button" aria-label="إغلاق">✕</button><div class="im"'+(bg?' style="background-image:'+esc(bg)+'"':"")+'>'+(badge?'<b class="num">'+esc(badge)+'</b>':"")+'</div><div class="bd"><span class="chip chip-green" style="align-self:flex-start">✓ صنع في الإمارات</span><h2>'+esc(t)+'</h2><dl>'+(fac?'<dt>المصنع</dt><dd>'+esc(fac)+'</dd>':"")+rows+'<dt>الحد الأدنى للطلب</dt><dd>حسب الاتفاق مع المصنع</dd><dt>الأسواق</dt><dd>السوق المحلي ودول الخليج والتصدير</dd></dl><div class="acts"><a class="btn btn-green" href="#rfq" data-prod="'+esc(v)+'" data-close="1">طلب سعر لهذا المنتج</a><a class="btn btn-line" href="market.html">منتجات القسم في السوق</a></div><span class="ph-note">المواصفات التفصيلية والشهادات تُرفع من لوحة المصنع.</span></div></div>';
document.body.appendChild(o);o.addEventListener("click",function(ev){if(ev.target===o||ev.target.closest(".x")||ev.target.closest("[data-close]")){o.remove();}});});
document.addEventListener("keydown",function(e){if(e.key==="Escape"){var o=document.querySelector(".pdov");if(o)o.remove();}});
})();</script>"""
# factory.html was a sample factory profile (illustrative products, markets, photos and a request form that sent nothing): retired.
# The URL stays as a pointer to the directory, where every member's real profile is (company.html#N).
pages['factory'] = ('دليل المصانع – صنع في الإمارات', 'factories', '', '<main class="wrap" id="top" style="padding:48px 16px;min-height:40vh"><h1 style="font-size:1.3rem">ملفات المصانع في دليل المصانع</h1><p>ملف كل مصنع عضو في المنصة في <a href="factories.html">دليل المصانع</a>.</p></main>', '<script>location.replace("factories.html");</script>')
pj_fix = pj.replace('data-toast="يفتح صفحة المنتج في السوق"', '')
# new pages
for key, (title, active, css2, body2, js2) in PAGES.items():
    h = HEROS.get(key)
    hero_html = hero(*h) if h else ''
    body2 = body2.replace('%HERO%', hero_html)
    js_full = ('<script>(function(){"use strict";var $=function(s){return document.querySelector(s)};var $$=function(s){return Array.prototype.slice.call(document.querySelectorAll(s))};'
               'var HERO=function(img,crumb,t,p,a){return \'<section class="phero"><span class="bg" style="background-image:url(img/\'+img+\')"></span><div class="wrap"><nav class="crumb"><a href="home.html">الرئيسية</a> › \'+crumb+\'</nav><h1>\'+t+\'</h1><p>\'+p+\'</p>\'+(a?\'<div class="acts">\'+a+\'</div>\':"")+\'</div></section>\'};'
               + js2 + '})();</script>') if js2 else ''
    _n = lambda x: x.replace('{{N_DIR}}', N_DIR).replace('{{N_SEC}}', N_SEC).replace('{{N_PROD}}', _count('oldprod.js', 'window.MIGOLDP')).replace('{{N_RFQ}}', _count('oldrfq.js', 'window.MIGRFQ'))
    pages[key] = (title, active, css2, _n(fix(body2)), _n(js_full))

DATA = '<script src="data/projects.js"></script>'
for k in ['home', 'projects', 'project', 'leads', 'contractor-leads', 'consultant-leads', 'lead', 'project-news']:
    t = pages[k]; pages[k] = (t[0], t[1], t[2] + (PLANS_CSS if k == 'home' else ''), t[3], DATA + ('<script src="data/world.js"></script><script src="data/zones.js"></script><script src="data/samap.js"></script><script src="data/products.js"></script><script src="data/deals.js"></script><script src="data/offers.js"></script><script src="data/oldfac.js"></script><script src="data/oldprod.js"></script>' if k == 'home' else '') + ('<script>' + PLANS_JS.replace('var PLANS', 'window.plansHTML = null; var PLANS') + 'window.plansHTML = plansHTML;</script>' if k == 'home' else '') + t[4])
t = pages['tenders']; pages['tenders'] = (t[0], t[1], t[2], t[3], '<script src="data/oldtend.js"></script>' + t[4] + PDET.split('</style>')[0] + '</style>')
t = pages['rfqs']; pages['rfqs'] = (t[0], t[1], t[2], t[3], '<script src="data/oldrfq.js"></script>' + t[4] + PDET.split('</style>')[0] + '</style>')
t = pages['factories']; pages['factories'] = (t[0], t[1], t[2], t[3], '<script src="data/oldfac.js"></script>' + t[4] + PDET.split('</style>')[0] + '</style><script>document.addEventListener("keydown",function(e){if(e.key==="Escape"){var o=document.querySelector(".pdov");if(o)o.remove();}});</script>')
t = pages['about']; pages['about'] = (t[0], t[1], t[2], t[3], '<script src="data/world.js"></script><script src="data/zones.js"></script><script src="data/samap.js"></script>' + t[4])
for _k in ('media-center', 'videos', 'home'):
    if _k in pages: t = pages[_k]; pages[_k] = (t[0], t[1], t[2], t[3], '<script src="data/videos.js"></script>' + t[4])
# the news cards link the member profiles they name (pages.part.py NREL): the members' list
for _k in ('media-center', 'news'):
    if _k in pages: t = pages[_k]; pages[_k] = (t[0], t[1], t[2], t[3], '<script src="data/oldfac.js"></script>' + t[4])
t = pages['company']; pages['company'] = (t[0], t[1], t[2], t[3], '<script src="data/oldfac.js"></script><script src="data/oldprod.js"></script>' + t[4])
t = pages['suppliers']; pages['suppliers'] = (t[0], t[1], t[2], t[3], '<script src="data/oldfac.js"></script>' + t[4])
t = pages['outlets']; pages['outlets'] = (t[0], t[1], t[2], t[3], '<script src="data/offers.js"></script>' + t[4])
t = pages['offers']; pages['offers'] = (t[0], t[1], t[2], t[3], '<script src="data/offers.js"></script>' + t[4])
t = pages['offer']; pages['offer'] = (t[0], t[1], t[2], t[3], '<script src="data/world.js"></script><script src="data/offers.js"></script>' + t[4])
t = pages['cities']; pages['cities'] = (t[0], t[1], t[2], t[3], '<script src="data/zones.js"></script>' + t[4])
t = pages['event']; pages['event'] = (t[0], t[1], t[2], t[3], '<script src="data/world.js"></script>' + t[4])
t = pages['map']; pages['map'] = (t[0], t[1], t[2], t[3], '<script src="data/world.js"></script><script src="data/zones.js"></script><script src="data/samap.js"></script><script src="data/projects.js"></script>' + t[4])
t = pages['radar']; pages['radar'] = (t[0], t[1], t[2], t[3], '<script src="data/projects.js"></script><script src="data/registry.js"></script>' + t[4])
t = pages['region']; pages['region'] = (t[0], t[1], t[2], t[3], '<script src="data/products.js"></script><script src="data/projects.js"></script><script src="data/oldprod.js"></script><script src="data/oldfac.js"></script>' + t[4])
for k in ['winners', 'agencies', 'contractors', 'entity']:
    t = pages[k]; pages[k] = (t[0], t[1], t[2], t[3], '<script src="data/registry.js"></script>' + t[4])
t = pages['export-market']; pages['export-market'] = (t[0], t[1], t[2], t[3], '<script src="data/world.js"></script><script src="data/exportmap.js"></script>' + t[4])
for k, (feat, ar, en) in PAGE_GATES.items():
    if k not in pages: raise SystemExit('PAGE_GATES: no page ' + k)
    t = pages[k]; pages[k] = (t[0], t[1], t[2], '<script>if (window.MIGPLAN && MIGPLAN.gate) MIGPLAN.gate(%s, %s, %s);</script>' % (_json.dumps(feat), _json.dumps(ar, ensure_ascii=False), _json.dumps(en)) + t[3], t[4])
for key, (title, active, css, body, js) in pages.items():
    _html = fill_counts(page(title, active, css, body, js, main=False, key=key), key)
    open(OUT + key + '.html', 'w').write(_html)
    if key == 'home':  # «/» is the home page exactly (doctype, charset, viewport, the same head)
        open(OUT + 'index.html', 'w').write(_html)
# 404.html: Cloudflare Pages answers an unknown path with this page and the status 404 (without it, it serves the home page with 200).
# It can be shown at any depth (/a/b/c), so its links and files resolve from the site root (<base href="/">).
_404 = ('<main class="wrap" id="top" style="padding:56px 16px 72px;min-height:52vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center">'
        '<b class="num" style="font-size:clamp(3.4rem,9vw,5.5rem);line-height:1;color:var(--green);font-weight:800">404</b>'
        '<h1 style="font-size:clamp(1.3rem,3.2vw,1.8rem);font-weight:800">الصفحة غير موجودة</h1>'
        '<p class="muted" style="max-width:34em">الرابط الذي فتحته غير موجود في منصة صنع في الإمارات، أو نُقل إلى عنوان جديد.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:6px">'
        '<a class="btn btn-green" href="home.html">🏠 الصفحة الرئيسية</a><a class="btn btn-line" href="factories.html">🏭 دليل المصانع</a><a class="btn btn-line" href="market.html">🛒 المنتجات</a><a class="btn btn-line" href="contact.html">✉ اتصل بنا</a></div></main>')
_html = page('الصفحة غير موجودة – صنع في الإمارات', '', '', _404, '', main=False, key='404')
open(OUT + '404.html', 'w').write(_html.replace('<head>', '<head><base href="/">', 1))
build_profiles(OUT)
seo_files(OUT, [k for k in pages.keys() if k != 'factory'])
_json.dump(dict(COUNTS, today=_td), open(OUT + '_counts.json', 'w'))  # read by deploy/check.py, never uploaded (deploy/build.sh)
print(sorted(os.listdir(OUT)))
