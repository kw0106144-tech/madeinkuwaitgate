# دليل المطوّر — منصة صنع في الكويت · Made in Kuwait Gate (www.madeinkuwaitgate.com)

نسخة من منصة صنع في قطر بنفس كل شيء، محوّلة للكويت كما حُوّلت قطر من الإمارات (صاحب المنصة 2026-11-28: «زي صنع في الإمارات / قطر بنفس
كل حاجه»). لم يكن هناك موقع كويتي سابق: لا محتوى منقول ولا تحويلات لروابط قديمة؛ العنوان المجرّد `madeinkuwaitgate.com` يتحول 301 إلى `www`.

- نصوص التعريف والتواصل المعتمدة: `docs/IDENTITY-APPROVED.md`. لا يُكتب في الموقع شيء غيرها عن هوية المنصة.
- الناقص عن قصد (السجل التجاري، مفاتيح بوابة الدفع، واتساب، حسابات تواصل، Anam …): `docs/OWNER-TODO.md`.
- الفاتورة («فاتورة»، بدون ضريبة: صاحب المنصة 2026-11-28 «لا ضرائب»): `tools/invoice/` (`seller.json` المصدر الوحيد للمُصدر والحساب البنكي،
  `template.py`، `build_assets.py` يولّد `functions/_lib/invoice-assets.js` و`data/bank.js`؛ لا يُعدّلان باليد) ← `functions/_lib/invoice-pdf.js`
  و`invoice-doc.js`. تصدر لكل اشتراك مدفوع (N-Genius أو تحويل بنكي) وتُرفق بإيميل «تم تفعيل حسابك». بيانات البنك على الفاتورة وصفحة الدفع فقط
  (`deploy/check.py`).
- المبالغ بالفلس (1 دينار = 1,000 فلس): `functions/_lib/inquiries.js` (`MINOR = 1000`)، وN-Genius يستلم المبلغ بالفلس (الوحدة الصغرى الحقيقية
  للدينار الكويتي، ثلاث خانات عشرية).
- كود المتصفح ES5 فقط (`var`، `function`، بدون `let`/`const`/arrow/template literals). كود الخادم (`functions/`) ES modules حديث.
- لا أرقام مخترعة ولا صفوف «تجريبية»: كل رقم في الصفحات محسوب من البيانات وقت البناء (`deploy/check.py` يرفض غير ذلك)، ولا بقايا قطرية
  (`deploy/check.py` يرفض «قطر» و"Qatar" وQAR وQNB وAlethadi و«الاتحادي» وmadeinqatar، إلا في القوائم الخليجية التي تذكر قطر بين دول المجلس).

## 1) البنية
| المسار | المحتوى |
|---|---|
| `site.py` + `*.part.py` + `*.part.html` | مولّد الموقع: كل ملف يسجّل صفحة أو أكثر في `PAGES`. `factory-profile.html` يُقرأ لأجل الـ CSS الأساسي فقط |
| `seo.part.py` | الوصف والكلمات وJSON-LD لكل صفحة، وثوابت الهوية (`IDENTITY_*`، `ADDR_*`، `PHONE_*`، `HOURS_*`، `OPERATOR_*`) |
| `data/` | ملفات المتصفح: البيانات (`window.*`) والسكربتات. `data/i18n-en.js` قاموس العربي ← الإنجليزي (`tools/rebrand_kw_i18n.py` يبنيه من قاموس قطر + `tools/kw_data/*-en.json` و`pairs-kw.json`؛ إضافة لاحقة: `tools/i18n_add.py`) |
| `config/assistants.mjs` | اسما المساعدين «دانة» Dana و«مبارك» Mubarak (معتمدان من صاحب المنصة) ورقما شخصيتيهما في Anam (أُنشئتا 2026-11-28: `docs/OWNER-TODO.md` البند 10). المكان الوحيد للأسماء |
| `config/plans.json` | الباقات الخمس (المصدر الوحيد للصفحات؛ الخادم في `functions/_lib/inquiries.js`) |
| `functions/` | Cloudflare Pages Functions: `_middleware.js` (البوابة، www، رؤوس الأمان)، `api/*` (التسجيل والفواتير، الدخول، دانة ومبارك، البريد اليومي، الفرص للأعضاء)، `_lib/` المنطق، `_tests/` الاختبارات |
| `schema/*.sql` | جداول D1 (`mkw-db`، الربط `DB`)، إضافية وقابلة لإعادة التشغيل فقط (`deploy/check_schema.py`) |
| `deploy/` | `build.sh` (البناء + الفحص)، `check.py`، `bust.py`، `names.py`، `ci-deploy.sh`، `dns-switch.py`، `firewall.py` |
| `tools/kw_data/` | بيانات الكويت من مصادرها الرسمية وسكربتاتها: `pai-2016-firms.json` → `build_factories.py` (data/factories.js) → `build_zones.py`، `build_registry.py`؛ `kpc-tenders-*.json` و`pai-news-2026.json` و`intl-tenders-*.json` → `build_real.py` (data/real.js) |
| `tools/` | `kw_owner_images.py` (الشعار وصورتا المساعدين من ملفات صاحب المنصة)، `make_kw_images.py` (الصور البديلة وبطاقات المحافظات)، `i18n_add.py`، `opps_split.mjs`، `build_index.mjs`، `dir_contacts.py`، `invoice/`، و`rebrand_kw*.py` (التحويل من قطر، شُغّل مرة واحدة: لا يُشغّل ثانية؛ `rebrand_kw_i18n.py` وحده يُعاد تشغيله بأمان) |
| `docs/dana/`، `docs/mubarak/`، `docs/assist/` | نصوص الشخصيتين وأدواتهما في Anam (مطبّقة منذ 2026-11-28؛ أي تعديل هنا يتطبّق في Anam كمان: `docs/OWNER-TODO.md` البند 10) |
| `.github/workflows/` | `deploy-site` (عند الدفع إلى `main` فقط)، `member-daily`، `mubarak-daily`، `owner-report` (رسائل يومية بتوقيت الكويت)، `dns-switch` و`firewall` (يدوي) |

## 2) المحافظات والرموز
المحافظات الست، ورموزها في كل البيانات والروابط (`region.html#CAP` …):
`CAP` العاصمة · `HAW` حولي · `FAR` الفروانية · `AHM` الأحمدي · `JAH` الجهراء · `MUB` مبارك الكبير
(`data/regions.js`). السوق المحلي في البحث والتقارير رمزه `kw`، وقطر `qa` كدولة خليجية.
التوقيت: Asia/Kuwait (UTC+3). العملة: الدينار الكويتي (KWD، د.ك)، بدون ضريبة قيمة مضافة (`VAT_BP = 0`).

## 3) البيانات ومصادرها (2026-11-28)
| الملف | المحتوى |
|---|---|
| `data/factories.js` | 696 منشأة صناعية من مسح المنشآت الصناعية لعام 2016 (التقرير الإحصائي الصناعي للهيئة العامة للصناعة): المنطقة الصناعية والقطاع وعدد العاملين وعدد المنتجات المسجلة، في 14 قطاعاً و5 محافظات؛ ولـ192 شركة موقعها الرسمي (أغلبها كما في الدليل الصناعي 2023 للهيئة العامة للصناعة)، ولـ198 شركة البريد العام للشركة (`official_email` + `official_email_src` في `tools/kw_data/majors.json`): 147 كما يظهر في صفحة من موقع الشركة نفسه، و51 كما طبعه الدليل الصناعي 2023 للمنشأة (قرار صاحب المنصة 2026-11-29؛ المصادر الرسمية المقبولة: `pai.gov.kw`). لا بريد شخص ولا بريد مجاني، والقاعدة واحدة في `tools/dir_contacts.py` و`functions/_lib/dir-contacts.js` و`deploy/check.py`. ولدعوات الطلبات فقط (قرار صاحب المنصة 2026-12-03): 62 بريداً مجانياً أو بريد مزوّد إنترنت كما طبعه الدليل الصناعي 2023 لـ64 منشأة من الدليل ليس لها بريد رسمي، في `tools/kw_data/invite_mail.json` ← `INVITE_ONLY` في `functions/_lib/dir-contacts.js` (حزمة الدوال فقط)، ولا يُنشر أبداً: لا في `data/factories.js` ولا في أي ملف من الموقع (`deploy/check.py` يرفض البناء إن ظهر فيه أيٌّ منها أو أي بريد مجاني)، وتذييل الدعوة يقول إنها أُرسلت على البريد المسجّل في الدليل الصناعي 2023 الصادر عن الهيئة العامة للصناعة. الاسم العربي ترجمتنا للاسم الإنجليزي المنشور، والمنتجات من كلمات الاسم المسجّل |
| `data/zones.js` | 16 منطقة صناعية وميناء وردت في المسح؛ الإحداثيات من OpenStreetMap |
| `data/regions.js` | المحافظات الست؛ السكان (التعداد التسجيلي 2021، الإدارة المركزية للإحصاء) في `regions.part.py` |
| `data/real.js` | 10 إعلانات للهيئة العامة للصناعة، و60 مناقصة مفتوحة من بوابة K-Tendering لمؤسسة البترول الكويتية وشركاتها، و44 مناقصة دولية أُعيد التحقق منها في مصدرها الرسمي |
| `data/registry.js` | الشركات أعلاه + 8 جهات شراء رسمية |
| `data/oldprod.js` | 374 منتجاً حقيقياً لـ44 شركة من الدليل، كل منتج كما تعرضه الشركة في صفحتها العامة (رابطه محفوظ في الصف)، بالعربي والإنجليزي، بلا أسعار ولا صور ولا تواصل، موسومة «بيانات من مصادر عامة – غير مسجّل في المنصة» ومربوطة بملف الشركة (صاحب المنصة 2026-12-04: «حط يا بيه واعمل بحث»). المصدر `tools/kw_data/products-public.tsv` ← `python3 -I tools/kw_data/build_products.py && python3 -I tools/i18n_add.py tools/kw_data/products-en.json` |
| `data/offers.js` | عروض التجزئة الحالية، كل عرض من صفحة المتجر نفسه بسعره وسعره السابق وتواريخه (بدأت 2026-12-05 بإيكيا الكويت)؛ `tools/daily_media/merge.py` يضيفها ويحذف المنتهي في كل تشغيل (`PLAYBOOK.md` «العروض / Offers») |
| فارغ عن قصد | `oldfac.js`، `oldtend.js`، `oldrfq.js`: تُملأ من الأعضاء ومن المصادر الرسمية (`tools/daily_media/PLAYBOOK.md`)؛ الفيديوهات والمعارض والمشاريع والترسيات يملؤها التحديث اليومي |

## 4) أوامر
```bash
node --test functions/_tests/*.test.mjs          # اختبارات الخادم
python3 deploy/check_schema.py schema            # جداول D1: إضافية فقط
bash deploy/build.sh /dev/shm/k/site             # البناء + الفحص (يجب أن ينتهي بـ "check: OK")
cd /dev/shm/k/site && python3 -m http.server 8080   # عرض محلي؛ الإنجليزية: ?lang=en
```
فحص ES5: `for f in data/*.js; do acorn --ecma5 --silent "$f" >/dev/null || echo "NOT ES5: $f"; done` (acorn 8.14.0).
إعادة توليد البيانات: `python3 -I tools/kw_data/build_factories.py && python3 -I tools/kw_data/build_zones.py && python3 -I tools/kw_data/build_registry.py && python3 -I tools/kw_data/build_real.py && python3 -I tools/dir_contacts.py && python3 -I tools/rebrand_kw_i18n.py`.

## 5) النشر
- لا نشر من جلسة تطوير. الـ workflow `deploy-site` ينشر عند الدفع إلى `main` فقط (`refs/heads/main`) بشرط وجود `CLOUDFLARE_API_TOKEN` في GitHub
  secrets: يبني ويفحص، يجد قاعدة D1 `mkw-db` أو ينشئها ويطبّق `schema/*.sql`، يضع أسرار Pages، ثم يرفع إلى مشروع `madeinkuwaitgate`.
- كل نشر يوصّل أدوات Anam الخمسة اللي بسرّ (بحث الإنترنت لدانة، بيانات مبارك، التبليغ عن مشكلة التسجيل) على عنوان الموقع www؛ متغير المستودع `ANAM_CONNECT=0` يوقفه. التوصيل يلمس بس الأدوات اللي عنوانها على موقع الكويت.
- العنوان المؤقت `madeinkuwaitgate.pages.dev` عليه `noindex`. الدومين يُحوّل بـ `dns-switch` يدوياً بكلمة صاحب المنصة.
- الأسرار: الأسماء فقط في المستودع (`docs/OWNER-TODO.md`)، القيم عند صاحب المنصة.
