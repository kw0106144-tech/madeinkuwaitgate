# نصوص التعريف المعتمدة — منصة صنع في الكويت · Made in Kuwait Gate

هذه النصوص هي المرجع الوحيد لتعريف المنصة في الموقع (الرئيسية، عن المنصة، اتصل بنا، الفوتر، المركز القانوني، JSON-LD، `/llms.txt`)
وفي ملفات المساعدين (`docs/dana/`، `docs/mubarak/`). لا يُغيَّر حرف منها إلا بكلمة صاحب المنصة. ما لم يعتمده صاحب المنصة بعد مكتوب في
`docs/OWNER-TODO.md`، ولا يُكتب في الموقع حتى يُعتمد.

## 1) جملة التعريف (النص النهائي من صاحب المنصة 2026-11-27؛ الإملاء فقط اتظبط: الهمزات والتاء المربوطة)
«منصة صنع في الكويت هي منظومة رقمية متكاملة للصناعة والتوريدات والمشتريات والتصدير، تعمل تحت مظلة اتحاد الصناعات لدول مجلس التعاون الخليجي، أُطلقت في عام 2020، وتُعد المنصة الأولى التي تساعد المصانع الكويتية في التوسع محلياً وخليجياً وعالمياً، ووصول المنتجات الكويتية إلى حصة سوقية متطورة.»

English (the same sentence as the UAE platform's approved English, with Kuwait / Kuwaiti; used by `data/i18n-en.js`, `/llms.txt`,
`seo.part.py` `IDENTITY_EN`):
"Made in Kuwait Gate is an integrated digital ecosystem for industry, supply, procurement and export, operating under the umbrella of the
Federation of GCC Industries. Launched in 2020, it is the first platform that helps Kuwaiti factories expand locally, across the Gulf and
worldwide, and brings Kuwaiti products to an advanced market share."

## 2) رسمية، وليست خاصة (صاحب المنصة 2026-11-28)
«منصة صنع في الكويت منصة رسمية تابعة لاتحاد الصناعات لدول مجلس التعاون الخليجي، المسؤول عن الترويج للمنتجات الوطنية.»
English: "Made in Kuwait Gate is an official platform affiliated with the Federation of GCC Industries, which is responsible for promoting
national products."

- لا تُوصف المنصة أبداً بأنها «خاصة» أو «مستقلة».
- لا تُكتب جمل نفي عن طبيعة المنصة («ليست جهة حكومية»، «ليست جهة مشتريات حكومية» …): صاحب المنصة شالها من كل المنصات. المسموح هو
  الوصف الإيجابي لما تفعله المنصة، وتنبيه المناقصات المعتاد (التقديم يتم عبر البوابات الرسمية، والمنصة لا ترسي العقود ولا تضمنها).
- مبادرة «اصنع في الإمارات» كانت جهة مختلفة في المنصة الإماراتية؛ لا يوجد لها مقابل كويتي معتمد هنا، ولا يُذكر أي اسم مبادرة كويتية
  حتى يحدده صاحب المنصة (`docs/OWNER-TODO.md`).

## 3) المشغّل (منسّق صاحب المنصة 2026-11-28، من صفحة «عن المنصة» في qbusinessgate.qa)
- «المشغّل: مؤسسة أمني للخدمات»
- الاسم الإنجليزي لم يُنشر رسمياً: الموقع يكتب مؤقتاً "Amani Services Establishment" (نقل حرفي، **بانتظار
  الاعتماد**: `docs/OWNER-TODO.md`).
- لا شيء غير ذلك منقول من qbusinessgate.qa: لا أرقام ولا نصوص ولا جملة «وليست جهة مشتريات حكومية».

## 4) بيانات التواصل (معتمدة)
| | عربي | English |
|---|---|---|
| المقر | الدور الثاني، قطعة 6، جادة 16، العوازم، شارع عبدالعزيز الرايس، السالمية، الكويت، ص.ب 31451 | 2nd Floor, Block 6, Lane 16, Al-Awazem, Abdulaziz Al-Rayes Street, Salmiya, Kuwait, P.O. Box 31451 |
| الهاتف | ‎+965 6968 7469 | +965 6968 7469 |
| البريد | info@madeinkuwaitgate.com (أكده صاحب المنصة: «ايوه الإيميل ده تمام») | info@madeinkuwaitgate.com |
| ساعات العمل | من الأحد للخميس، من 8 صباحاً حتى 4 عصراً؛ الجمعة والسبت إجازة | Sunday to Thursday, 8 am to 4 pm; Friday and Saturday closed |

أماكن الاستخدام: `seo.part.py` (`ADDR_AR/EN`، `PHONE_E164`، `PHONE_SHOW`، `HOURS`، `OPERATOR_AR/EN`، JSON-LD `Organization` و`ProfessionalService`،
`/llms.txt`)، الفوتر وشريط الأعلى (`site.py`)، صفحة اتصل بنا (`pages.part.py`)، المركز القانوني (`legal.part.py`)، عن المنصة
(`about.part.py`)، رسائل البريد (`functions/_lib/mail.js`، `mail-center.js`)، و`data/bot.js`.

لا رقم واتساب في الموقع ولا في الرسائل حتى يعطيه صاحب المنصة؛ التواصل بالهاتف والبريد وصفحة التواصل.

## 5) المساعدان (صاحب المنصة 2026-11-28)
- **«دانة» Dana**: مساعدة المنصة للزوار والتسجيل (الصفحة `/dana`).
- **«مبارك» Mubarak**: مستشار الأعمال لأعضاء باقتي الشريك الأساسي والشريك الاستراتيجي (الصفحة `/mubarak`).
- الاسمان في مكان واحد: `config/assistants.mjs` (الموقع يكتبهما وقت البناء عبر `deploy/names.py`، والخادم يقرأهما من
  `functions/_lib/names.js`). الصور: `img/dana.jpg`، `img/mubarak.jpg` ونسخها المصغّرة.
- اللهجة: كويتية خليجية في المكالمة والردود (`docs/dana/system-prompt.md`، `docs/mubarak/system-prompt.md`).
- لم يُنشأ أي شيء في Anam من هذا المستودع: صاحب المنصة ينشئ الشخصيتين بعد إطلاق الموقع (`docs/OWNER-TODO.md`).
