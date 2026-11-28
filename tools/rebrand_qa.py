# One-time conversion of the Made in UAE Gate code base into Made in Qatar Gate (run once on a fresh copy of madeinuaegate;
# the history of this repository is the UAE one up to the commit before the conversion).
# Owner decisions 2026-11-28: «زي صنع في الإمارات بنفس كل حاجه» (the same platform), «امسح القديم ده خالص واعمل الجديد» (nothing of
# the old madeinqatar.qa content is imported; its public URL list only gives 301s, deploy/old_urls.py).
#   1. identity replacements in every source file: domain, names, operator, address, phone, currency QAR (no VAT), time UTC+3,
#      the 8 municipalities, colours (Qatar maroon), the two assistants Maryam and Jassim (visible names as tokens that the build
#      fills from config/assistants.mjs, so the names live in one place)
#   2. files and folders renamed: sheikha → maryam, sultan → jassim
# Data files, pictures, the legal centre and the about page are written separately (Qatar data from public sources only).
import os, re, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

OP_AR = 'المركز الاتحادي للخدمات والتنظيم'
OP_EN = 'Al Markaz Al Ittihadi for Services and Regulation'   # pending: the owner's official English name (docs/OWNER-TODO.md)
ADDR_AR = 'جلوبل بيزنس سنتر، قرية الهتمي، مبنى 36، الدور الرابع، شارع 230، منطقة 27، طريق الكورنيش، الدوحة، قطر'
ADDR_EN = 'Global Business Centre, Al Hitmi Village, Building 36, 4th Floor, Street 230, Zone 27, Corniche Road, Doha, Qatar'
PHONE_SHOW, PHONE_E164 = '+974 4402 3000', '+97444023000'

PAIRS = [
 # ---- domain, contacts
 ('https://madeinuaegate.pages.dev', 'https://madeinqatargate.pages.dev'), ('info@madeinuaegate.ae', 'info@madeinqatar.qa'),
 ('www.madeinuaegate.ae', 'www.madeinqatar.qa'), ('madeinuaegate\\.ae', 'madeinqatar\\.qa'), ('madeinuaegate.ae', 'madeinqatar.qa'),
 ('kw0106144-tech/madeinuaegate', 'kw0106144-tech/madeinqatargate'), ('madeinuaegate', 'madeinqatargate'),
 ('muae-db', 'mqa-db'), ('MUAE-', 'MQA-'), ('madeinsaudigate.com', 'madeinsaudigate.com'),
 ('+971 4 398 4283', PHONE_SHOW), ('+97143984283', PHONE_E164), ('04 398 4283', '4402 3000'), ('+971 4 3984283', PHONE_SHOW),
 ('00971569855558', PHONE_SHOW), ('+971569855558', PHONE_E164), ('+971 56 985 5558', PHONE_SHOW), ('+971 5 69855558', PHONE_SHOW),
 ('wa.me/971569855558', 'wa.me/@@NO_WHATSAPP@@'), ('971569855558', '@@NO_WHATSAPP@@'),
 ('+971 50 123 4567', '+974 5512 3456'), ('+971501234567', '+97455123456'), ('+971 4 123 4567', '+974 4412 3456'), ('+9715XXXXXXXX', '+974XXXXXXXX'),
 ('placeholder="+971"', 'placeholder="+974"'), ("'+971'", "'+974'"), ('"+971"', '"+974"'),
 # ---- operator, address, registration numbers (Qatar: no CR, licence or tax number given yet → removed by hand where they appear)
 ('مجمع للتعامل الإلكتروني ايتندر جيت شركة الشخص الواحد ذ.م.م (ETENDER GATE PORTAL CO. L.L.C)', OP_AR),
 ('مجمع للتعامل الإلكتروني ايتندر جيت شركة الشخص الواحد ذ.م.م — ETENDER GATE PORTAL CO. L.L.C', OP_AR),
 ('مجمع للتعامل الإلكتروني ايتندر جيت شركة الشخص الواحد ذ.م.م', OP_AR), ('مجمع للتعامل الإلكتروني ايتندر جيت', OP_AR),
 ('مجمع التعامل الإلكتروني', OP_AR), ('ETENDER GATE PORTAL CO. L.L.C', OP_EN), ('ETENDER GATE PORTAL', OP_EN), ('ETender Gate Portal LLC', OP_EN),
 ('eTender Gate Electronic Dealing Complex', OP_EN), ('ايتندر جيت', OP_AR), ('إيتندر جيت', OP_AR),
 ('الطابق الأول، مكتب رقم 103-09، مبنى المخاوي، طريق أم هرير، عود ميثاء، دبي، الإمارات العربية المتحدة', ADDR_AR),
 ('الطابق الأول، مكتب 103-09، مبنى المخاوي، طريق أم هرير، عود ميثاء، دبي', ADDR_AR),
 ('الطابق الأول، مكتب 103-09، مبنى المخاوي، طريق أم هرير، عود ميثاء', ADDR_AR),
 ('First Floor, Office 103-09, Al Makhawi Building, Umm Hurair Road, Oud Metha, Dubai', ADDR_EN),
 ('مبنى المخاوي، عود ميثاء – دبي', 'قرية الهتمي، الدوحة'),
 ('من الاثنين إلى الجمعة، من 8 صباحاً حتى 4 عصراً؛ السبت والأحد إجازة', 'من الأحد للخميس، من 8 صباحاً حتى 4 عصراً؛ الجمعة والسبت إجازة'),
 ('من الاثنين إلى الجمعة، من 8 صباحاً حتى 4 عصراً', 'من الأحد للخميس، من 8 صباحاً حتى 4 عصراً؛ الجمعة والسبت إجازة'),
 ('Monday to Friday, 8 am to 4 pm; Saturday and Sunday closed', 'Sunday to Thursday, 8 am to 4 pm; Friday and Saturday closed'),
 ('Monday to Friday, 8 am to 4 pm', 'Sunday to Thursday, 8 am to 4 pm; Friday and Saturday closed'),
 ('["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]', '["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]'),
 # ---- platform name, country
 ('صُنِعَ في الإمارات', 'صنع في قطر'), ('منصة صنع في الإمارات', 'منصة صنع في قطر'), ('لمنصة صنع في الإمارات', 'لمنصة صنع في قطر'),
 ('اصنع في الإمارات', '@@MIIE_AR@@'), ('Make it in the Emirates', '@@MIIE_EN@@'),
 ('صنع في الإمارات', 'صنع في قطر'), ('فخورين بالإمارات', ''),
 ('Made in UAE Gate', 'Made in Qatar Gate'), ('Made in UAE', 'Made in Qatar'), ('MADE IN UAE', 'MADE IN QATAR'), ('made in uae', 'made in qatar'),
 ('Proud of UAE', ''), ('made_in_uae', 'made_in_qatar'),
 ('دولة الإمارات العربية المتحدة', 'دولة قطر'), ('الإمارات العربية المتحدة', 'دولة قطر'),
 ('United Arab Emirates', 'Qatar'), ('the UAE', 'Qatar'), ('The UAE', 'Qatar'),
 ('الإمارات السبع', 'البلديات الثماني'), ('الإمارات السبعة', 'البلديات الثماني'), ('السبع إمارات', 'البلديات الثماني'), ('7 إمارات', '8 بلديات'),
 ('the seven emirates', 'the eight municipalities'), ('The seven emirates', 'The eight municipalities'), ('7 emirates', '8 municipalities'),
 ('seven emirates', 'eight municipalities'), ('Seven emirates', 'Eight municipalities'),
 ('الإمارات والمدن', 'البلديات والمدن'), ('كل الإمارات', 'كل البلديات'), ('اختر الإمارة', 'اختر البلدية'), ('دولة الإمارات', 'دولة قطر'),
 ('داخل الإمارات', 'داخل قطر'), ('خارج الإمارات', 'خارج قطر'), ('في الإمارات', 'في قطر'), ('بالإمارات', 'بقطر'), ('للإمارات', 'لقطر'),
 ('والإمارات', 'وقطر'), ('الإماراتيين', 'القطريين'), ('الإماراتية', 'القطرية'), ('الإماراتي', 'القطري'), ('إماراتية', 'قطرية'),
 ('إماراتياً', 'قطرياً'), ('إماراتي', 'قطري'), ('للإمارة', 'للبلدية'), ('والإمارة', 'والبلدية'), ('لإمارة', 'لبلدية'),
 ('بالإمارة', 'بالبلدية'), ('الإمارة', 'البلدية'), ('إمارة', 'بلدية'), ('الإمارات', 'قطر'),
 ('Emiratis', 'Qataris'), ('Emirati', 'Qatari'), ('UAE', 'Qatar'), ('Emirates', 'Municipalities'), ('emirates', 'municipalities'),
 ('Emirate', 'Municipality'), ('emirate', 'municipality'), ('uaeTime', 'qaTime'), ('uaeDay', 'qaDay'), ('uaeHour', 'qaHour'),
 ('"AE"', '"QA"'), ("'AE'", "'QA'"), ('ar-AE', 'ar-QA'), ('en-AE', 'en-QA'), ('Asia/Dubai', 'Asia/Qatar'),
 ('4 * 3600e3', '3 * 3600e3'), ('4 * 3600000', '3 * 3600000'), ('4 * 3600 * 1000', '3 * 3600 * 1000'), ('COUNT_TZ = 4', 'COUNT_TZ = 3'),
 ('UTC+4', 'UTC+3'), ('🇦🇪', '🇶🇦'),
 # ---- currency: Qatari riyal, no VAT in Qatar today (the code keeps VAT_BP for a later rate)
 ('بالدرهم الإماراتي', 'بالريال القطري'), ('درهم إماراتي', 'ريال قطري'), ('بالدرهم', 'بالريال القطري'), ('درهماً', 'ريالاً'),
 ('دراهم', 'ريالات'), ('الدرهم', 'الريال القطري'), ('لدرهم', 'لريال قطري'), ('درهم', 'ريال قطري'), ('د.إ', 'ر.ق'), ('"AED"', '"QAR"'), ("'AED'", "'QAR'"), ('AED', 'QAR'), ('Dh ', 'QAR '),
 ('in fils', 'in dirhams (1/100 QAR)'),
 # ---- the two assistants (config/assistants.mjs): visible names become tokens the build fills; identifiers maryam / jassim
 ('SHEIKHA', 'MARYAM'), ('Shaikha', 'Sheikha'), ('shaikha', 'sheikha'),
 ('SULTAN', 'JASSIM'),
]
# Arabic persona names (with the prefixes that change the form) and English names: tokens
NAME_RX = [
 (re.compile('شيخة'), '@@ASSISTANT_AR@@'), (re.compile('سلطان'), '@@ADVISOR_AR@@'),
 (re.compile(r'(?<![A-Za-z_$])Sheikha(?![A-Za-z_])'), '@@ASSISTANT_EN@@'), (re.compile(r'(?<![A-Za-z_$])Sultan(?![A-Za-z_])'), '@@ADVISOR_EN@@'),
 (re.compile(r'(?<=[A-Za-z_$])Sheikha'), 'Maryam'), (re.compile(r'(?<=[A-Za-z_$])Sultan'), 'Jassim'),
 (re.compile(r'sheikha'), 'maryam'), (re.compile(r'(?<!con)sultan(?![aei])'), 'jassim'),
]
COLORS = [
 ('#00843D', '#8A1538'), ('#00843d', '#8A1538'), ('#005A2B', '#5E0F27'), ('#005a2b', '#5E0F27'), ('#0A5C31', '#6E1230'), ('#0a5c31', '#6E1230'),
 ('#EEF9F2', '#F8EEF1'), ('#eef9f2', '#F8EEF1'), ('#003D1D', '#3F0A1A'), ('#003d1d', '#3F0A1A'), ('#169A50', '#A3204A'), ('#169a50', '#A3204A'),
 ('#04190E', '#1A0610'), ('#04190e', '#1A0610'), ('#0B5D47', '#6E1230'), ('#0b5d47', '#6E1230'), ('#E6F0EA', '#F3E6EA'), ('#e6f0ea', '#F3E6EA'),
 ('#E6F2EB', '#F6E9ED'), ('#e6f2eb', '#F6E9ED'), ('#0b2a1a', '#2A0A14'), ('#0B2A1A', '#2A0A14'), ('#0A2416', '#2A0A14'), ('#0D3520', '#3F0A1A'),
 ('#D2172A', '#9C6F24'), ('#d2172a', '#9C6F24'), ('#A30F1F', '#7A5418'), ('#a30f1f', '#7A5418'), ('#E23A4B', '#B8862F'), ('#e23a4b', '#B8862F'),
 ('#FDECEE', '#FBF3E4'), ('#fdecee', '#FBF3E4'), ('#FDECEC', '#FBF3E4'), ('#fdecec', '#FBF3E4'), ('#F5C6CC', '#EBD9B5'), ('#f5c6cc', '#EBD9B5'),
 ('#FF6B78', '#E3B868'), ('#ff6b78', '#E3B868'), ('#2A1214', '#2A2112'), ('#2a1214', '#2A2112'),
 ('rgba(210,23,42', 'rgba(156,111,36'), ('rgba(210, 23, 42', 'rgba(156, 111, 36'), ('rgba(14,122,66', 'rgba(138,21,56'), ('rgba(14, 122, 66', 'rgba(138, 21, 56'),
 ('rgba(11,77,43', 'rgba(94,15,39'), ('rgba(11, 77, 43', 'rgba(94, 15, 39'), ('rgba(0,132,61', 'rgba(138,21,56'), ('rgba(0,90,43', 'rgba(94,15,39'),
 ('rgba(6,46,25', 'rgba(63,10,26'),
 # dark theme
 ('#07120C', '#12080B'), ('#07120c', '#12080B'), ('#0E1C14', '#1C0F13'), ('#0e1c14', '#1C0F13'), ('#13261B', '#26141A'), ('#13261b', '#26141A'),
 ('#E7EFEA', '#F0E8EA'), ('#e7efea', '#F0E8EA'), ('#94A89C', '#A8979C'), ('#94a89c', '#A8979C'), ('#1F3528', '#3A2128'), ('#1f3528', '#3A2128'),
 ('#2FA968', '#D4587C'), ('#2fa968', '#D4587C'), ('#0B3D22', '#4A1023'), ('#0b3d22', '#4A1023'), ('#10291B', '#2A1018'), ('#10291b', '#2A1018'),
]
SKIP_DIRS = ('/.git/', '/img/', '/media/', '/fonts/', '/node_modules/', '/functions/_gen/')
SKIP_FILES = {'rebrand_qa.py', 'i18n-en.js', 'invoice-assets.js', 'world.js', 'assistants.mjs', 'names.py'}
EXT = ('.py', '.html', '.js', '.mjs', '.json', '.md', '.sql', '.toml', '.yml', '.sh', '.txt', '.css')
# files that are not part of the site output: tokens are resolved to the labels at once
NAMES = {'ASSISTANT_AR': 'مريم', 'ASSISTANT_EN': 'Maryam', 'ADVISOR_AR': 'جاسم', 'ADVISOR_EN': 'Jassim'}
def resolve_now(rel):
    return rel.endswith(('.md', '.sql', '.yml', '.sh', '.toml', '.txt')) or rel.startswith(('tools/', 'deploy/', '.github/', 'docs/', 'schema/'))

def convert(s, rel):
    out, last = [], 0
    def seg_conv(seg):
        for a, b in PAIRS + COLORS: seg = seg.replace(a, b)
        for rx, b in NAME_RX: seg = rx.sub(b, seg)
        if resolve_now(rel):
            seg = re.sub(r'@@(ASSISTANT_AR|ASSISTANT_EN|ADVISOR_AR|ADVISOR_EN)@@', lambda m: NAMES[m.group(1)], seg)
        return seg
    for m in re.finditer(r'[A-Za-z0-9+/=]{200,}', s):  # base64 runs are kept as they are
        out += [seg_conv(s[last:m.start()]), m.group(0)]; last = m.end()
    out.append(seg_conv(s[last:]))
    return ''.join(out)

if __name__ == '__main__':
    only = sys.argv[1:]
    changed = []
    for root, dirs, files in os.walk(B):
        if any(x in root + '/' for x in SKIP_DIRS): continue
        for f in files:
            p = os.path.join(root, f); rel = p[len(B):]
            if f in SKIP_FILES or not f.endswith(EXT): continue
            if only and rel not in only: continue
            s = open(p, encoding='utf-8').read(); o = convert(s, rel)
            if o != s:
                open(p, 'w', encoding='utf-8').write(o); changed.append(rel)
    if not only:
        for root, dirs, files in os.walk(B, topdown=False):
            if '/.git/' in root + '/' or '/node_modules' in root: continue
            for n in files + dirs:
                m = n.replace('sheikha', 'maryam').replace('sultan', 'jassim')
                if m != n: os.rename(os.path.join(root, n), os.path.join(root, m))
    print('changed files:', len(changed))
