# One-time conversion of the Made in Qatar Gate code base into Made in Kuwait Gate (run once on a fresh copy of madeinqatargate;
# the history of this repository is the Qatar one up to the commit before the conversion). The same approach as
# tools/rebrand_qa.py (UAE → Qatar). Owner 2026-11-28: «زي صنع في الإمارات / قطر بنفس كل حاجه». There is no old Kuwait site, so
# nothing is imported and no old-URL redirect exists (deploy/old_urls.py and its list are removed).
#   0. the GCC neighbour lists that already name Kuwait (a neighbour of Qatar) get Qatar instead (Kuwait is now the home market):
#      every existing Kuwait word becomes a token first and Qatar at the end;
#   1. identity replacements in every source file: domain, operator, address, phone, e-mail, currency KWD (no VAT), time zone
#      Asia/Kuwait (UTC+3 like Qatar), the 6 governorates (the codes: tools/rebrand_kw_geo.py), the Kuwait green / red of the logo,
#      the two assistants دانة Dana and مبارك Mubarak (approved by the owner 2026-11-28; the visible names stay build tokens filled
#      from config/assistants.mjs);
#   2. files and folders renamed: maryam → dana, jassim → mubarak.
# Data files, pictures, the legal centre and the about page are written separately (Kuwait data from public sources only).
import os, re, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

OP_AR, OP_EN = 'مؤسسة أمني للخدمات', 'Amani Services Establishment'
ADDR_AR = 'الدور الثاني، قطعة 6، جادة 16، العوازم، شارع عبدالعزيز الرايس، السالمية، الكويت، ص.ب 31451'
ADDR_EN = '2nd Floor, Block 6, Lane 16, Al-Awazem, Abdulaziz Al-Rayes Street, Salmiya, Kuwait, P.O. Box 31451'
PHONE_SHOW, PHONE_E164 = '+965 6968 7469', '+96569687469'
MAIL = 'info@madeinkuwaitgate.com'

PRE = [  # step 0: Kuwait as a Gulf neighbour → token (becomes Qatar at the end)
 ('الكويتيين', '@@QA1@@'), ('الكويتية', '@@QA2@@'), ('الكويتي', '@@QA3@@'), ('كويتية', '@@QA4@@'), ('كويتي', '@@QA5@@'),
 ('الكويت', '@@QA6@@'), ('Kuwaitis', '@@QA7@@'), ('Kuwaiti', '@@QA8@@'), ('Kuwait', '@@QA9@@'),
]
POST = [('@@QA1@@', 'القطريين'), ('@@QA2@@', 'القطرية'), ('@@QA3@@', 'القطري'), ('@@QA4@@', 'قطرية'), ('@@QA5@@', 'قطري'),
        ('@@QA6@@', 'قطر'), ('@@QA7@@', 'Qataris'), ('@@QA8@@', 'Qatari'), ('@@QA9@@', 'Qatar')]

PAIRS = [
 # ---- domain, contacts
 ('https://madeinqatargate.pages.dev', 'https://madeinkuwaitgate.pages.dev'), ('info@madeinqatar.qa', MAIL),
 ('https://madeinqatar.qa', 'https://www.madeinkuwaitgate.com'), ('www.madeinqatar.qa', 'www.madeinkuwaitgate.com'),
 ('madeinqatar\\.qa', 'madeinkuwaitgate\\.com'), ('madeinqatar.qa', 'madeinkuwaitgate.com'),
 ('kw0106144-tech/madeinqatargate', 'kw0106144-tech/madeinkuwaitgate'), ('madeinqatargate', 'madeinkuwaitgate'),
 ('mqa-db', 'mkw-db'), ('MQA-', 'MKW-'), ('mqa_', 'mkw_'),
 ('+974 4402 3000', PHONE_SHOW), ('+97444023000', PHONE_E164), ('4402 3000', '6968 7469'), ('97444023000', '96569687469'),
 ('+974 5512 3456', '+965 5512 3456'), ('+97455123456', '+96555123456'), ('+974 4412 3456', '+965 2212 3456'), ('+974XXXXXXXX', '+965XXXXXXXX'),
 ('placeholder="+974"', 'placeholder="+965"'), ("'+974'", "'+965'"), ('"+974"', '"+965"'), ('+974', '+965'),
 # ---- operator, address (the owner's Kuwait data, 2026-11-28)
 ('المركز الاتحادي للخدمات والتنظيم', OP_AR), ('Al Markaz Al Ittihadi for Services and Regulation', OP_EN),
 ('Alethadi Organization and Service Center', OP_EN), ('Alethadi organization and service center', OP_EN),
 ('جلوبل بيزنس سنتر، قرية الهتمي، مبنى 36، الدور الرابع، شارع 230، منطقة 27، طريق الكورنيش، الدوحة، قطر', ADDR_AR),
 ('Global Business Centre, Al Hitmi Village, Building 36, 4th Floor, Street 230, Zone 27, Corniche Road, Doha, Qatar', ADDR_EN),
 ('قرية الهتمي، الدوحة', 'السالمية، الكويت'),
 # ---- platform name, country
 ('منصة صنع في قطر', 'منصة صنع في الكويت'), ('صنع في قطر', 'صنع في الكويت'),
 ('Made in Qatar Gate', 'Made in Kuwait Gate'), ('Made in Qatar', 'Made in Kuwait'), ('MADE IN QATAR', 'MADE IN KUWAIT'),
 ('made in qatar', 'made in kuwait'), ('made_in_qatar', 'made_in_kuwait'),
 ('دولة قطر', 'دولة الكويت'), ('State of Qatar', 'State of Kuwait'),
 ('البلديات الثماني', 'المحافظات الست'), ('8 بلديات', '6 محافظات'), ('ثماني بلديات', 'ست محافظات'),
 ('the eight municipalities', 'the six governorates'), ('The eight municipalities', 'The six governorates'), ('8 municipalities', '6 governorates'),
 ('eight municipalities', 'six governorates'), ('Eight municipalities', 'Six governorates'),
 ('البلديات والمدن', 'المحافظات والمدن'), ('كل البلديات', 'كل المحافظات'), ('اختر البلدية', 'اختر المحافظة'),
 ('القطريين', 'الكويتيين'), ('القطرية', 'الكويتية'), ('القطري', 'الكويتي'), ('قطرية', 'كويتية'), ('قطرياً', 'كويتياً'), ('قطري', 'كويتي'),
 ('داخل قطر', 'داخل الكويت'), ('خارج قطر', 'خارج الكويت'), ('في قطر', 'في الكويت'), ('بقطر', 'بالكويت'), ('لقطر', 'للكويت'),
 ('وقطر', 'والكويت'), ('للبلدية', 'للمحافظة'), ('والبلدية', 'والمحافظة'), ('لبلدية', 'لمحافظة'),
 ('بالبلدية', 'بالمحافظة'), ('البلديات', 'المحافظات'), ('بلديات', 'محافظات'), ('البلدية', 'المحافظة'), ('بلدية', 'محافظة'), ('قطر', 'الكويت'),
 ('Qataris', 'Kuwaitis'), ('Qatari', 'Kuwaiti'), ('Qatar', 'Kuwait'), ('QATAR', 'KUWAIT'),
 ('Municipalities', 'Governorates'), ('municipalities', 'governorates'), ('Municipality', 'Governorate'), ('municipality', 'governorate'),
 ('qaTime', 'kwTime'), ('qaDay', 'kwDay'), ('qaHour', 'kwHour'),
 ('"QA"', '"KW"'), ("'QA'", "'KW'"), ('ar-QA', 'ar-KW'), ('en-QA', 'en-KW'), ('Asia/Qatar', 'Asia/Kuwait'), ('🇶🇦', '🇰🇼'),
 # ---- currency: Kuwaiti dinar (1 dinar = 1,000 fils), no VAT (owner 2026-11-28: no taxes)
 ('بالريال القطري', 'بالدينار الكويتي'), ('ريال قطري', 'دينار كويتي'), ('الريال الكويتي', 'الدينار الكويتي'), ('ريال كويتي', 'دينار كويتي'),
 ('الريال', 'الدينار'), ('ريالاً', 'ديناراً'), ('ريالات', 'دنانير'), ('ريال', 'دينار'), ('ر.ق', 'د.ك'),
 ('"QAR"', '"KWD"'), ("'QAR'", "'KWD'"), ('QAR', 'KWD'), ('Qatari riyals', 'Kuwaiti dinars'), ('Qatari riyal', 'Kuwaiti dinar'),
 ('Kuwaiti riyals', 'Kuwaiti dinars'), ('Kuwaiti riyal', 'Kuwaiti dinar'), ('riyals', 'dinars'), ('riyal', 'dinar'),
 ('in dirhams (1/100 KWD)', 'in fils (1/1000 KWD)'),
 # ---- the two assistants: identifiers and the resolved names in docs / comments
 ('MARYAM', 'DANA'), ('Maryam', 'Dana'), ('maryam', 'dana'), ('JASSIM', 'MUBARAK'), ('Jassim', 'Mubarak'), ('jassim', 'mubarak'),
 ('مريم', 'دانة'), ('جاسم', 'مبارك'),
]
COLORS = [  # Qatar maroon / gold → the logo's Kuwait green / red
 ('#8A1538', '#2F7A44'), ('#5E0F27', '#1F5A30'), ('#6E1230', '#256A39'), ('#F8EEF1', '#EEF7F0'), ('#3F0A1A', '#123D20'),
 ('#A3204A', '#3C9156'), ('#1A0610', '#06180C'), ('#F3E6EA', '#E6F0E9'), ('#F6E9ED', '#E9F3EC'), ('#2A0A14', '#0B2A16'),
 ('#9C6F24', '#B8292D'), ('#7A5418', '#8F1D21'), ('#B8862F', '#D0413F'), ('#FBF3E4', '#FCECEC'), ('#EBD9B5', '#F2C4C4'),
 ('#E3B868', '#F07A78'), ('#2A2112', '#2A1212'),
 ('rgba(156,111,36', 'rgba(184,41,45'), ('rgba(156, 111, 36', 'rgba(184, 41, 45'), ('rgba(138,21,56', 'rgba(47,122,68'),
 ('rgba(138, 21, 56', 'rgba(47, 122, 68'), ('rgba(94,15,39', 'rgba(31,90,48'), ('rgba(94, 15, 39', 'rgba(31, 90, 48'),
 ('rgba(63,10,26', 'rgba(18,61,32'),
 ('#12080B', '#07120B'), ('#1C0F13', '#0F1C13'), ('#26141A', '#14261A'), ('#F0E8EA', '#E8F0EA'), ('#A8979C', '#97A89C'),
 ('#3A2128', '#21382A'), ('#D4587C', '#4FBF72'), ('#4A1023', '#104A23'), ('#2A1018', '#102A18'),
]
HEX = dict((a.upper(), b) for a, b in COLORS if a.startswith('#'))
SKIP_DIRS = ('/.git/', '/img/', '/media/', '/fonts/', '/node_modules/', '/assets/')
SKIP_FILES = {'rebrand_kw.py', 'rebrand_kw_geo.py', 'i18n-en.js', 'invoice-assets.js', 'world.js',
              'rebrand_qa.py', 'rebrand_qa_geo.py', 'rebrand_qa_i18n.py', 'rebrand_qa_names.py'}
EXT = ('.py', '.html', '.js', '.mjs', '.json', '.md', '.sql', '.toml', '.yml', '.sh', '.txt', '.css')

def convert(s):
    out, last = [], 0
    def seg_conv(seg):
        for a, b in PRE: seg = seg.replace(a, b)
        for a, b in PAIRS: seg = seg.replace(a, b)
        for a, b in COLORS:
            if not a.startswith('#'): seg = seg.replace(a, b)
        seg = re.sub(r'#[0-9A-Fa-f]{6}\b', lambda m: HEX.get(m.group(0).upper(), m.group(0)), seg)
        for a, b in POST: seg = seg.replace(a, b)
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
            s = open(p, encoding='utf-8').read(); o = convert(s)
            if o != s:
                open(p, 'w', encoding='utf-8').write(o); changed.append(rel)
    if not only:
        for root, dirs, files in os.walk(B, topdown=False):
            if '/.git' in root + '/' or '/node_modules' in root: continue
            for n in files + dirs:
                m = n.replace('maryam', 'dana').replace('jassim', 'mubarak')
                if m != n: os.rename(os.path.join(root, n), os.path.join(root, m))
    print('changed files:', len(changed))
