# نصوص التعريف المعتمدة — منصة صنع في الكويت · Made in Kuwait Gate

هذه النصوص هي المرجع الوحيد لتعريف المنصة في الموقع (الرئيسية، عن المنصة، اتصل بنا، الفوتر، المركز القانوني، JSON-LD، `/llms.txt`)
وفي ملفات المساعدين (`docs/dana/`، `docs/mubarak/`). لا يُغيَّر حرف منها إلا بكلمة صاحب المنصة. ما لم يعتمده صاحب المنصة بعد مكتوب في
`docs/OWNER-TODO.md`، ولا يُكتب في الموقع حتى يُعتمد.

## 1) جملة التعريف (نص صاحب المنصة المعتمد لكل منصات الخليج، 2026-11-27، مع تغيير اسم الدولة فقط)
«منصة صنع في الكويت هي منظومة رقمية متكاملة للصناعة والتوريدات والمشتريات والتصدير، تعمل تحت مظلة اتحاد الصناعات لدول مجلس التعاون الخليجي، أُطلقت في عام 2020، وتُعد المنصة الأولى التي تساعد المصانع الكويتية في التوسع محلياً وخليجياً وعالمياً، ووصول المنتجات الكويتية إلى حصة سوقية متطورة.»

English (used by `data/i18n-en.js`, `/llms.txt`, `seo.part.py` `IDENTITY_EN`):
"Made in Kuwait Gate is an integrated digital ecosystem for industry, supply, procurement and export, operating under the umbrella of the
Federation of GCC Industries. Launched in 2020, it is the first platform that helps Kuwaiti factories expand locally, across the Gulf and
worldwide, and brings Kuwaiti products to an advanced market share."

رؤية المنصة: «أن تكون المنصة المرجع الرقمي الأول لربط المصانع والموردين بالمشترين المحليين والدوليين …» (كما هي في كل منصات الخليج).

## 2) رسمية، وليست خاصة (صاحب المنصة 2026-11-28، لكل منصات الخليج)
«منصة صنع في الكويت منصة رسمية تابعة لاتحاد الصناعات لدول مجلس التعاون الخليجي، المسؤول عن الترويج للمنتجات الوطنية.»
English: "Made in Kuwait Gate is an official platform affiliated with the Federation of GCC Industries, which is responsible for promoting
national products."

- لا تُوصف المنصة أبداً بأنها «خاصة» أو «مستقلة».
- لا تُكتب جمل نفي عن طبيعة المنصة («ليست جهة حكومية»، «ليست جهة مشتريات / تعاقد»، «ليست طرفاً»، «طرفاً ملزماً» …): المسموح هو الوصف
  الإيجابي لما تفعله المنصة، وأن التقديم على المناقصات يتم عبر البوابات الرسمية. ولا جمل عن عدم ضمان الترسية أو العقود أو المبيعات أو عدد
  الفرص، ولا في المركز القانوني ولا عند المساعدين (صاحب المنصة 2026-12-04: «شيلهم كلهم من المركز القانوني والشخصيات»).
- مبادرة «صنع في» الخاصة باعتماد المنتج والعلامة جهة مختلفة عن المنصة؛ لا يُذكر اسم أي برنامج كويتي من هذا النوع حتى يحدده صاحب المنصة
  (`docs/OWNER-TODO.md`).

## 3) المشغّل (صاحب المنصة 2026-11-28، كما يكتبه موقعه kuwaitendersgate.com وفاتورة منصة صنع في الكويت)
- «المشغّل: مؤسسة أمني للخدمات» — English: "Amani Services Establishment".
- لا شيء غير الاسم منقول من kuwaitendersgate.com.

## 4) بيانات التواصل (صاحب المنصة 2026-11-28)
| | عربي | English |
|---|---|---|
| المقر | الدور الثاني، قطعة 6، جادة 16، العوازم، شارع عبدالعزيز الرايس، السالمية، الكويت، ص.ب 31451 | 2nd Floor, Block 6, Lane 16, Al-Awazem, Abdulaziz Al-Rayes Street, Salmiya, Kuwait, P.O. Box 31451 |
| الهاتف (متحرك) | ‎+965 6968 7469 | +965 6968 7469 |
| البريد | info@madeinkuwaitgate.com | info@madeinkuwaitgate.com |
| الموقع | www.madeinkuwaitgate.com | www.madeinkuwaitgate.com |
| ساعات العمل | من الأحد للخميس، من 8 صباحاً حتى 4 عصراً؛ الجمعة والسبت إجازة (كقطر والسعودية) | Sunday to Thursday, 8 am to 4 pm; Friday and Saturday closed |

- العنوان الإنجليزي هو المنشور؛ **العنوان العربي ترجمتنا** (لم يُنشر عنوان عربي). ص.ب 31451 من فاتورة صاحب المنصة.
- أماكن الاستخدام: `seo.part.py` (`ADDR_AR/EN`، `PHONE_E164`، `PHONE_SHOW`، `HOURS`، `OPERATOR_AR/EN`، JSON-LD `Organization` و`ProfessionalService`،
  `/llms.txt`)، الفوتر وشريط الأعلى (`site.py`)، صفحة اتصل بنا (`pages.part.py`)، المركز القانوني (`legal.part.py`)، عن المنصة (`about.part.py`)،
  رسائل البريد (`functions/_lib/mail.js`، `mail-center.js`)، `data/bot.js`، والفاتورة (`tools/invoice/seller.json`).
- لا رقم واتساب في الموقع ولا في الرسائل حتى يعطيه صاحب المنصة؛ التواصل بالهاتف والبريد وصفحة التواصل.

## 5) الحساب البنكي (فاتورة صاحب المنصة، 2026-11-28)
حساب المؤسسة في بنك الكويت الوطني (اسم الحساب ورقمه وIBAN وSWIFT كما في فاتورة صاحب المنصة). القيم في مكان واحد فقط:
`tools/invoice/seller.json`، وتظهر على الفاتورة وصفحة الدفع فقط (لا في الرسائل ولا الصفحات ولا ملفات المساعدين).

## 6) المساعدان (أسماؤهما وصورهما معتمدة من صاحب المنصة 2026-11-28)
- **«دانة» Dana**: مساعدة المنصة للزوار والتسجيل (الصفحة `/dana`).
- **«مبارك» Mubarak**: مستشار الأعمال لأعضاء باقتي الشريك الأساسي والشريك الاستراتيجي (الصفحة `/mubarak`).
- الاسمان في مكان واحد: `config/assistants.mjs` (الموقع يكتبهما وقت البناء عبر `deploy/names.py`، والخادم يقرأهما من `functions/_lib/names.js`).
  الصور: `img/dana*.{jpg,webp}`، `img/mubarak*.{jpg,png,webp}` ونسخها المصغّرة (`tools/kw_owner_images.py` من صور صاحب المنصة).
- اللهجة: كويتية في المكالمة والردود (`docs/dana/system-prompt.md`، `docs/mubarak/system-prompt.md`).
- الشخصيتان أُنشئتا في Anam في 2026-11-28 بموافقة صاحب المنصة على التكلفة (`docs/OWNER-TODO.md` البند 10).
