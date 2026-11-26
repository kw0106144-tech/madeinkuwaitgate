# -*- coding: utf-8 -*-
PLANS_CSS = '''
.plans { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; align-items: stretch; }
.plan { position: relative; background: var(--surface); border: 1px solid var(--line); border-radius: 20px; padding: 22px 18px; display: flex; flex-direction: column; gap: 10px; transition: transform .25s ease, box-shadow .25s ease; }
.plan:hover { transform: translateY(-6px); box-shadow: 0 22px 40px -24px rgba(0,0,0,.45); }
.plan.pop { border: 2px solid var(--gold); }
.plan.top { background: linear-gradient(180deg, #005A2B, #003D1D); color: #fff; border-color: var(--gold); }
.plan.top .muted, .plan.top .for { color: rgba(255,255,255,.75) !important; }
.plan .no { font-size: .8rem; font-weight: 800; color: var(--gold-deep); }
.plan.top .no { color: var(--gold); }
.plan .badge2 { position: absolute; top: -13px; inset-inline-start: 50%; transform: translateX(50%); background: var(--gold); color: #fff; font-weight: 800; font-size: .76rem; padding: 3px 14px; border-radius: 99px; white-space: nowrap; }
[dir="ltr"] .plan .badge2 { transform: translateX(-50%); }
.plan h3 { font-size: 1.15rem; font-weight: 800; }
.plan .for { font-size: .84rem; color: var(--muted); }
.plan .pr { display: flex; align-items: baseline; gap: 6px; flex-wrap: wrap; }
.plan .pr b { font-size: 2rem; font-weight: 800; color: var(--green); line-height: 1.1; }
.plan.top .pr b { color: var(--gold); }
.plan .pr span { color: var(--muted); font-size: .8rem; }
.plan .scope { display: flex; flex-wrap: wrap; gap: 5px; }
.plan .scope span { background: var(--sunken); border-radius: 8px; padding: 3px 8px; font-size: .78rem; font-weight: 700; }
.plan.top .scope span { background: rgba(255,255,255,.1); }
.plan ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; font-size: .85rem; flex: 1; }
.plan li { display: flex; gap: 8px; align-items: flex-start; line-height: 1.55; }
.plan li::before { content: "✓"; color: var(--green); font-weight: 800; }
.plan.top li::before { color: var(--gold); }
.plan li.x { color: var(--muted); } .plan li.x::before { content: "🔒"; font-size: .75rem; }
.plan li.inh { font-weight: 800; }
.plan .btn { width: 100%; }
.plan .val { font-size: .8rem; border-top: 1px dashed var(--line); padding-top: 8px; color: var(--muted); }
.plan.top .val { border-color: rgba(255,255,255,.2); color: rgba(255,255,255,.8); }
.profileonly { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between; background: var(--surface); border: 1px dashed var(--line); border-radius: 18px; padding: 18px 20px; margin-top: 14px; }
.profileonly b.p { font-size: 1.6rem; color: var(--green); }
.cmp { overflow-x: auto; background: var(--surface); border: 1px solid var(--line); border-radius: 16px; margin-top: 18px; }
.cmp table { width: 100%; min-width: 820px; border-collapse: collapse; font-size: .86rem; }
.cmp th, .cmp td { padding: 10px 12px; border-top: 1px solid var(--line); text-align: center; }
.cmp th:first-child, .cmp td:first-child { text-align: start; font-weight: 700; }
.cmp thead th { background: var(--sunken); border-top: 0; font-size: .8rem; }
.cmp .y { color: var(--green); font-weight: 800; } .cmp .n { color: var(--muted); }
@media (max-width: 1100px) { .plans { grid-template-columns: 1fr 1fr; } }
@media (max-width: 600px) { .plans { grid-template-columns: 1fr; } }
'''

PLANS_JS = r'''
var PLANS = [
 ["basic", "الباقة الأساسية", "10,000", "للمصانع الصغيرة والمتوسطة التي تبحث عن ظهور أساسي", ["🇦🇪 السوق الإماراتي"], "30 منتجاً", "",
  ["ملف تعريفي للشركة في دليل المصانع", "حتى 30 منتجاً في السوق الإلكتروني بمواصفات أساسية", "المناقصات وطلبات عروض الأسعار في السوق الإماراتي", "مناقصات محلية شهرية حسب القطاع", "شعار الشركة في تذييل المنصة", "عرض بيانات التواصل وموقع الشركة", "ظهور في نتائج البحث وقوائم الموردين"],
  ["الشركات الفائزة والترسيات", "أخبار المشاريع والمشتريات", "التصدير والأسواق الخارجية"], "وجود رسمي للمنشأة على المنصة مع الوصول لفرص التوريد المحلية."],
 ["premium", "الباقة المميزة", "25,000", "للمصانع التي تسعى لحضور قوي محلي وخليجي", ["🇦🇪 الإمارات", "🌍 دول الخليج"], "80 منتجاً", "كل مزايا الباقة الأساسية، بالإضافة إلى:",
  ["حتى 80 منتجاً مع تكامل كامل في كتالوج المنتجات", "المناقصات وطلبات الأسعار في الإمارات ودول الخليج", "اسم مستخدم وكلمة مرور موحّدة تفتح منصات «صنع في» الخليجية", "بانر إعلاني (728×90) يظهر بالتناوب", "أولوية في ترتيب نتائج البحث", "شعار الشركة أسفل صفحات المنتجات", "ترويج تسويقي أساسي لملف الشركة"],
  ["الشركات الفائزة والترسيات", "أخبار المشاريع والمشتريات", "التصدير لأفريقيا والعالم"], "حضور رقمي أقوى واتصال بالمشترين في القطاعين الحكومي والخاص خليجياً."],
 ["partner", "باقة الشريك الأساسي", "50,000", "للشركات الكبرى المستعدة للتوسع إقليمياً", ["🇦🇪 الإمارات", "🌍 الخليج", "🌍 أفريقيا"], "200 منتج", "كل مزايا الباقة المميزة، بالإضافة إلى:",
  ["حتى 200 منتج", "فتح السوق الأفريقي للتصدير", "الشركات الفائزة والترسيات وأخبار المشاريع والمشتريات", "حضور فعاليات اتحاد الصناعات لدول مجلس التعاون الخليجي", "شهادة «شريك أساسي» وشعار الشركة على المنصة وخارجها", "بانر في الصفحة الرئيسية كشريك", "ملف متقدم بموقع على الخريطة", "تنبيهات شهرية بمناقصات حكومية وخاصة خليجية", "ترويج في النشرة البريدية الشهرية", "إدراج في دليل «صنع في الخليج»", "خاصية «استفسر عن المنتج» لطلبات مباشرة"],
  ["التصدير لآسيا وأوروبا ودول العالم"], "صفة المورد المفضل خليجياً مع الوصول لبيانات السوق الكاملة."],
 ["strategic", "باقة الشريك الاستراتيجي", "100,000", "للشركات القابضة والمصدّرين الكبار", ["🇦🇪 الإمارات", "🌍 الخليج", "🌍 أفريقيا", "🌐 كل دول العالم"], "منتجات غير محدودة", "كل مزايا الشريك الأساسي، بالإضافة إلى:",
  ["منتجات غير محدودة", "التصدير لكل دول العالم", "بانر «شريك استراتيجي» في كل صفحات المنصة", "تكريم من اتحاد الصناعات لدول مجلس التعاون الخليجي", "حضور كل الفعاليات بمكان مخصص كشريك للاتحاد", "ملفات مستقلة لكل مجموعة منتجات", "رعاية أقسام المنصة حسب القطاع", "عرض شهادات الجودة (ISO، حلال…)", "دعوات للمعارض والمؤتمرات الخليجية", "فيديو تعريفي للشركة لمدة شهرين", "الصفوف الأولى في البحث والكتالوجات"],
  [], "أعلى مستويات الظهور والثقة المؤسسية، واتصال مباشر بأصحاب القرار."]
];
var PROFILE_ONLY = ["profile", "تسجيل بيانات الشركة فقط", "4,000"];
function plansHTML(pick) {
  return PLANS.map(function (p, i) { var top = p[0] === "strategic", pop = p[0] === "partner"; return '<div class="plan cin' + (pop ? " pop" : "") + (top ? " top" : "") + '" style="animation-delay:' + i * 90 + 'ms">' + (pop ? '<span class="badge2">الأكثر طلباً للشركات الكبرى</span>' : top ? '<span class="badge2">شريك الاتحاد</span>' : '') + '<span class="no">0' + (i + 1) + '</span><h3>' + p[1] + '</h3><span class="for">' + p[3] + '</span><div class="pr"><b class="num">' + p[2] + '</b><span>درهم سنوياً · غير شامل ضريبة القيمة المضافة</span></div><div class="scope">' + p[4].map(function (s) { return "<span>" + s + "</span>"; }).join("") + '<span>📦 ' + p[5] + '</span></div><ul>' + (p[6] ? '<li class="inh">' + p[6] + '</li>' : '') + p[7].map(function (f) { return "<li>" + f + "</li>"; }).join("") + p[8].map(function (f) { return '<li class="x">' + f + "</li>"; }).join("") + '</ul><span class="val">💡 ' + p[9] + '</span>' + (pick ? '<button type="button" class="btn ' + (pop || top ? "btn-gold" : "btn-green") + '" data-plan="' + p[0] + '">✍️ سجّل الآن</button>' : '<a class="btn ' + (pop || top ? "btn-gold" : "btn-green") + '" href="register.html#' + p[0] + '">✍️ سجّل الآن</a>') + '</div>'; }).join("");
}
'''

PAGES['register'] = ('التسجيل والباقات – صنع في الإمارات', 'register', COMMON_CSS + PLANS_CSS + '''
.wiz { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: 20px; align-items: start; }
.steps3 { list-style: none; margin: 0; padding: 14px; display: flex; flex-direction: column; gap: 4px; background: var(--surface); border: 1px solid var(--line); border-radius: 16px; position: sticky; top: calc(env(safe-area-inset-top, 0px) + 84px); }
.steps3 li { display: flex; gap: 10px; align-items: center; padding: 8px; border-radius: 10px; color: var(--muted); font-weight: 700; font-size: .88rem; }
.steps3 li .n { width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; background: var(--sunken); font-size: .8rem; transition: all .3s ease; flex: none; }
.steps3 li.on { color: var(--fg); background: var(--green-soft); } .steps3 li.on .n { background: var(--green); color: #fff; }
.steps3 li.done .n { background: var(--gold); color: #fff; }
.pbar3 { height: 6px; border-radius: 99px; background: var(--sunken); overflow: hidden; }
.pbar3 b { display: block; height: 100%; width: 14%; background: linear-gradient(270deg, var(--gold), var(--green)); transition: width .5s cubic-bezier(.2,.8,.2,1); }
.stp { display: none; flex-direction: column; gap: 12px; } .stp.on { display: flex; animation: slideIn .45s cubic-bezier(.2,.8,.2,1); }
@keyframes slideIn { from { opacity: .2; transform: translateX(-30px); } to { opacity: 1; transform: none; } }
.chosen { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px 14px; background: var(--green-soft); border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px; font-size: .9rem; }
.chosen a { font-weight: 700; }
.pick { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; }
.pick label { cursor: pointer; position: relative; }
.pick input { position: absolute; opacity: 0; pointer-events: none; }
.pick span { display: flex; flex-direction: column; gap: 3px; height: 100%; border: 2px solid var(--line); border-radius: 14px; padding: 12px; transition: all .2s ease; }
.pick span b { font-size: .9rem; } .pick span em { font-style: normal; font-size: 1.15rem; font-weight: 800; color: var(--green); } .pick span small { color: var(--muted); font-size: .74rem; line-height: 1.5; }
.pick input:checked + span { border-color: var(--green); background: var(--green-soft); transform: translateY(-2px); }
.pick input:focus-visible + span { outline: 2px solid var(--gold); outline-offset: 2px; }
.cats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.cats label { display: flex; align-items: center; gap: 8px; border: 1px solid var(--line); border-radius: 10px; padding: 8px 10px; cursor: pointer; font-size: .88rem; }
.sig { border: 1px dashed var(--line); border-radius: 12px; background: var(--surface); width: 100%; height: 140px; touch-action: none; cursor: crosshair; }
.nav3 { display: flex; justify-content: space-between; gap: 8px; margin-top: 6px; }
.err { color: #B42318; font-size: .82rem; font-weight: 700; }
.sumbox { background: var(--sunken); border-radius: 14px; padding: 14px; display: grid; grid-template-columns: auto 1fr; gap: 6px 14px; font-size: .9rem; }
.sumbox dt { color: var(--muted); } .sumbox dd { margin: 0; font-weight: 700; text-align: end; font-variant-numeric: tabular-nums; }
.paym { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.paym label { cursor: pointer; position: relative; } .paym input { position: absolute; opacity: 0; }
.paym span { display: flex; flex-direction: column; gap: 4px; border: 2px solid var(--line); border-radius: 14px; padding: 14px; height: 100%; }
.paym input:checked + span { border-color: var(--green); background: var(--green-soft); }
.card-f { display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 10px; }
.paying { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 30px; }
.spin { width: 54px; height: 54px; border-radius: 50%; border: 5px solid var(--sunken); border-top-color: var(--green); animation: sp 1s linear infinite; }
@keyframes sp { to { transform: rotate(360deg); } }
.mails { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.mail { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; animation: cin .5s ease both; }
.mail .mh { background: var(--sunken); padding: 10px 14px; font-size: .82rem; display: flex; flex-direction: column; gap: 2px; }
.mail .mb { padding: 14px; font-size: .88rem; display: flex; flex-direction: column; gap: 8px; }
.inv { width: 100%; border-collapse: collapse; font-size: .84rem; }
.inv td { padding: 6px 4px; border-bottom: 1px solid var(--line); } .inv td:last-child { text-align: end; font-variant-numeric: tabular-nums; font-weight: 700; }
.cred { background: var(--green-deep); color: #fff; border-radius: 10px; padding: 10px 12px; font-family: ui-monospace, Menlo, monospace; direction: ltr; text-align: left; font-size: .86rem; }
.done-box { text-align: center; align-items: center; padding: 26px 16px; display: flex; flex-direction: column; gap: 10px; }
.done-box .ic { width: 84px; height: 84px; border-radius: 50%; background: var(--green); color: #fff; display: grid; place-items: center; font-size: 2.4rem; animation: pop .6s cubic-bezier(.3,1.6,.6,1); }
@keyframes pop { from { transform: scale(0); } to { transform: scale(1); } }
@media (max-width: 1000px) { .pick { grid-template-columns: repeat(3, 1fr); } .cats { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 900px) { .wiz { grid-template-columns: minmax(0, 1fr); } .steps3 { position: static; flex-direction: row; overflow-x: auto; } .steps3 li { white-space: nowrap; } .mails { grid-template-columns: 1fr; } }
@media (max-width: 560px) { .pick { grid-template-columns: 1fr 1fr; } .paym, .card-f { grid-template-columns: 1fr; } .nav3 .btn { white-space: normal; text-align: center; line-height: 1.35; } }
''', '''
%HERO%
<main class="wrap pbody2" id="top">
  <section id="plans" style="scroll-margin-top:90px">
    <div class="sh" style="margin-bottom:20px;display:flex;flex-direction:column;gap:6px"><span style="color:var(--gold-deep);font-weight:700;font-size:.85rem">باقات التسجيل السنوي · Annual Registration Packages</span><h2 style="font-size:clamp(1.5rem,3vw,2rem);font-weight:800">اختر الباقة المناسبة لحجم منشأتك وأسواقك</h2><p class="muted">مدة التسجيل عام واحد من تاريخ التفعيل. المناقصات وطلبات عروض الأسعار مفتوحة في كل الباقات، والشركات الفائزة والترسيات وأخبار المشاريع والمشتريات والتصدير تُفتح في باقتي الشريك الأساسي والشريك الاستراتيجي.</p></div>
    <div class="plans" id="plansGrid"></div>
    <div class="profileonly"><div><span class="no" style="color:var(--gold-deep);font-weight:800;font-size:.8rem">05</span><h3 style="font-size:1.1rem;font-weight:800">تسجيل بيانات الشركة فقط · Company Profile Only</h3><p class="muted" style="font-size:.88rem">خيار مبدئي للظهور دون دخول السوق أو المناقصات: اسم الشركة، وبيانات التواصل، والشعار، ونبذة تعريفية (بدون إدراج منتجات أو مناقصات).</p></div><div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap"><b class="p num">4,000 <small style="font-size:.85rem" class="muted">درهم سنوياً</small></b><button class="btn btn-line" type="button" data-plan="profile">✍️ سجّل الآن</button></div></div>
  </section>

  <section class="wiz" id="form" style="scroll-margin-top:90px">
    <ol class="steps3" id="steps3"><li data-s="0" hidden><span class="n">0</span>الباقة</li><li data-s="1"><span class="n">2</span>بيانات الشركة</li><li data-s="2"><span class="n">3</span>النشاط والقطاعات</li><li data-s="3"><span class="n">4</span>المستندات</li><li data-s="4"><span class="n">5</span>مسؤول التسجيل والتوقيع</li><li data-s="5"><span class="n">6</span>الدفع</li><li data-s="6"><span class="n">7</span>التفعيل</li></ol>
    <form class="card2" id="regF" novalidate>
      <div class="pbar3"><b id="pb3"></b></div>
      <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:center"><h2 id="stTitle">استمارة التسجيل · Registration Form</h2><span class="chip chip-gray num" id="today"></span></div>

      <div class="stp" data-s="0"></div><div class="chosen" id="chosen"></div>

      <div class="stp" data-s="1"><div class="fgrid2">
        <label class="f2">اسم الشركة · Company Name *<input id="r-name" required></label>
        <label class="f2">اسم المدير · Manager Name *<input id="r-mgr" required></label>
        <label class="f2">رقم الهاتف · Tel No. *<input id="r-tel" required dir="ltr" inputmode="tel" placeholder="+971 4 XXX XXXX"></label>
        <label class="f2">ص.ب · P.O.Box<input id="r-pob" dir="ltr" inputmode="numeric"></label>
        <label class="f2">الإمارة · Emirate *<select id="r-emi" required><option value="">اختر الإمارة</option><option value="AUH">أبوظبي · Abu Dhabi</option><option value="DXB">دبي · Dubai</option><option value="SHJ">الشارقة · Sharjah</option><option value="AJM">عجمان · Ajman</option><option value="UAQ">أم القيوين · Umm Al Quwain</option><option value="RAK">رأس الخيمة · Ras Al Khaimah</option><option value="FUJ">الفجيرة · Fujairah</option></select></label>
        <label class="f2">العنوان · Address *<input id="r-addr" required placeholder="المنطقة الصناعية / الحرة، الشارع، المبنى"></label>
        <label class="f2">رقم الرخصة التجارية · Trade Licence No. *<input id="r-cr" required></label>
        <label class="f2">الرخصة الصناعية · Industrial Licence<input id="r-lic"></label>
        <label class="f2">رقم التسجيل الضريبي · TRN *<input id="r-vat" required inputmode="numeric" placeholder="15 رقماً"></label>
        <label class="f2">الموقع الإلكتروني · Website<input id="r-web" dir="ltr" placeholder="www.company.ae"></label>
        <label class="f2 full">البريد الإلكتروني · E-mail * <small class="muted">(تصله الفاتورة الضريبية وبيانات الحساب)</small><input id="r-mail" type="email" required dir="ltr" placeholder="info@company.ae"></label>
      </div></div>

      <div class="stp" data-s="2">
        <label class="f2">النشاط · Activity *<input id="r-act" required placeholder="مثال: تصنيع أنابيب ووصلات PVC و HDPE"></label>
        <label class="f2">المنتجات · Products *<textarea id="r-prod" required placeholder="اكتب أهم المنتجات، كل منتج في سطر"></textarea><small class="muted" id="prodHint"></small></label>
        <div class="f2"><span>القطاعات · Categories *</span><div class="cats" id="cats"></div></div>
      </div>

      <div class="stp" data-s="3"><div class="fgrid2">
        <label class="f2">الرخصة التجارية · Trade Licence *<input id="d-cr" type="file" accept=".pdf,image/*"></label>
        <label class="f2">الرخصة الصناعية (إن وجدت) · Industrial Licence<input id="d-lic" type="file" accept=".pdf,image/*"></label>
        <label class="f2">شهادة التسجيل الضريبي (TRN) *<input id="d-vat" type="file" accept=".pdf,image/*"></label>
        <label class="f2">شهادة القيمة الوطنية المضافة (ICV) إن وجدت<input id="d-icv" type="file" accept=".pdf,image/*"></label>
        <label class="f2">شعار الشركة *<input id="d-logo" type="file" accept="image/*"></label>
        <label class="f2">الملف التعريفي (اختياري)<input id="d-prof" type="file" accept=".pdf"></label>
      </div><span class="note2">PDF أو صورة، حتى 8 ميجا لكل ملف.</span></div>

      <div class="stp" data-s="4"><div class="fgrid2">
        <label class="f2">مسؤول التسجيل – الاسم · Reg Officer Name *<input id="o-name" required></label>
        <label class="f2">متحرك · Mobile No *<input id="o-mob" required dir="ltr" inputmode="tel" placeholder="+971 5X XXX XXXX"></label>
        <label class="f2 full">الإيميل · E-mail *<input id="o-mail" type="email" required dir="ltr"></label>
        <div class="f2 full"><span>التوقيع · Signature * <button type="button" class="btn btn-sm btn-line" id="sigClr" style="margin-inline-start:8px">مسح</button></span><canvas class="sig" id="sig" aria-label="مساحة التوقيع"></canvas></div>
        <label class="f2 full">ختم الشركة على الاستمارة · Company Stamp *<input id="o-stamp" type="file" accept="image/*,.pdf"></label>
        <label class="f2 full" style="flex-direction:row;align-items:flex-start;gap:8px;font-weight:600"><input type="checkbox" id="o-terms" style="margin-top:5px"> <span>أقرّ بصحة البيانات، وأوافق على <a href="legal.html#terms" target="_blank" style="color:var(--green);text-decoration:underline">الشروط والأحكام</a> و<a href="legal.html#membership" target="_blank" style="color:var(--green);text-decoration:underline">اتفاقية العضوية</a> و<a href="legal.html#privacy" target="_blank" style="color:var(--green);text-decoration:underline">سياسة الخصوصية</a>. مدة التسجيل في المنصة عام واحد.</span></label>
      </div></div>

      <div class="stp" data-s="5">
        <dl class="sumbox" id="sum"></dl>
        <div class="paym"><label><input type="radio" name="pm" value="card" checked><span><b>💳 بطاقة ائتمان أو خصم</b><small class="muted">Visa · Mastercard — تفعيل فوري</small></span></label><label><input type="radio" name="pm" value="wallet"><span><b>📱 Apple Pay · Google Pay</b><small class="muted">الدفع من المحفظة الرقمية — تفعيل فوري</small></span></label></div>
        <div id="pmCard" class="card-f"><label class="f2">رقم البطاقة<input id="c-no" dir="ltr" inputmode="numeric" placeholder="4111 1111 1111 1111" autocomplete="off"></label><label class="f2">MM/YY<input id="c-exp" dir="ltr" placeholder="12/28" autocomplete="off"></label><label class="f2">CVV<input id="c-cvv" dir="ltr" inputmode="numeric" placeholder="123" autocomplete="off"></label></div>
        <div id="pmWallet" class="note2" style="display:none">ستُكمل الدفع عبر Apple Pay أو Google Pay في صفحة بوابة الدفع الآمنة بعد الضغط على زر الدفع.</div>
        <span class="note2">الدفع إلكتروني فقط عبر بوابة الدفع، ويُفعَّل الحساب فور نجاح العملية وتصلك فاتورة ضريبية بضريبة القيمة المضافة 5%. هذه بوابة دفع توضيحية؛ لا يتم أي خصم فعلي ولا تُرسل بيانات البطاقة.</span>
      </div>

      <div class="stp" data-s="6" id="doneStep"></div>

      <span class="err" id="err" aria-live="polite"></span>
      <div class="nav3" id="nav3"><button class="btn btn-line" type="button" id="prev">→ السابق</button><button class="btn btn-green" type="button" id="next">التالي ←</button></div>
    </form>
  </section>
</main>
''', PLANS_JS + r'''
$("#plansGrid").innerHTML = plansHTML(true);
try { var gt = sessionStorage.getItem("mig-gate"); if (gt) { sessionStorage.removeItem("mig-gate"); $("#plans").insertAdjacentHTML("afterbegin", '<div class="warn2" style="background:var(--gold-soft);border:1px dashed var(--gold);border-radius:12px;padding:12px 14px;margin-bottom:14px;font-weight:700">🔒 لعرض ' + gt.replace(/[<>&"]/g, "") + ' سجّل منشأتك واختر الباقة المناسبة. القوائم متاحة للتصفح، والتفاصيل والتقديم للمشتركين.</div>'); } } catch (x) {}
var ALL = PLANS.map(function (p) { return [p[0], p[1], p[2], p[5]]; }).concat([["profile", "تسجيل بيانات فقط", "4,000", "بدون منتجات"]]);
var LIM = { profile: 0, basic: 30, premium: 80, partner: 200, strategic: Infinity };
var plan = "partner";
function drawPick() { var p = P(); $("#chosen").innerHTML = '<span>📦 الباقة المختارة: <b>' + p[1] + '</b> · <b class="num">' + p[2] + '</b> درهم سنوياً · ' + p[3] + '</span><a href="#plans">تغيير الباقة ↑</a>'; }
drawPick();
$("#cats").innerHTML = [["steel", "حديد · Steel"], ["wood", "أخشاب · Wood"], ["plastic", "بلاستيك · Plastic"], ["food", "أغذية · Food"], ["paper", "ورق · Paper"], ["chem", "كيماويات · Chemicals"], ["oil", "نفط وغاز · Oil & Gas"], ["other", "أخرى · Others"]].map(function (c) { return '<label><input type="checkbox" name="cat" value="' + c[0] + '"> ' + c[1] + '</label>'; }).join("");
$("#today").textContent = "التاريخ: " + new Intl.DateTimeFormat("ar-AE-u-ca-gregory-nu-latn", { day: "numeric", month: "long", year: "numeric" }).format(new Date());
function prodHint() { var l = LIM[plan]; $("#prodHint").textContent = l === 0 ? "باقة تسجيل البيانات فقط لا تشمل إدراج منتجات." : l === Infinity ? "منتجات غير محدودة في باقتك." : "يمكنك إدراج حتى " + l + " منتجاً في باقتك."; }
prodHint();
/* signature pad */
var sig = $("#sig"), sx, signed = false;
function sigInit() { var r = sig.getBoundingClientRect(), d = window.devicePixelRatio || 1; sig.width = r.width * d; sig.height = r.height * d; sx = sig.getContext("2d"); sx.scale(d, d); sx.lineWidth = 2.2; sx.lineCap = "round"; sx.strokeStyle = "#005A2B"; }
var drawing = false;
sig.addEventListener("pointerdown", function (e) { if (!sx) sigInit(); drawing = true; var r = sig.getBoundingClientRect(); sx.beginPath(); sx.moveTo(e.clientX - r.left, e.clientY - r.top); sig.setPointerCapture(e.pointerId); });
sig.addEventListener("pointermove", function (e) { if (!drawing) return; var r = sig.getBoundingClientRect(); sx.lineTo(e.clientX - r.left, e.clientY - r.top); sx.stroke(); signed = true; });
sig.addEventListener("pointerup", function () { drawing = false; });
$("#sigClr").onclick = function () { sigInit(); signed = false; };
/* payment method */
$("#regF").addEventListener("change", function (e) { if (e.target.name === "pm") { var w = e.target.value === "wallet"; $("#pmWallet").style.display = w ? "" : "none"; $("#pmCard").style.display = w ? "none" : "grid"; } });
var EMI = { AUH: "أبوظبي", DXB: "دبي", SHJ: "الشارقة", AJM: "عجمان", UAQ: "أم القيوين", RAK: "رأس الخيمة", FUJ: "الفجيرة" };
var TITLES = ["اختر باقة التسجيل", "بيانات الشركة · Company Details", "النشاط والمنتجات والقطاعات", "المستندات المطلوبة", "مسؤول التسجيل والتوقيع والختم", "ملخص الطلب والدفع", "تم تفعيل الحساب"];
var st = 0;
function P() { for (var i = 0; i < ALL.length; i++) if (ALL[i][0] === plan) return ALL[i]; }
function fee() { return +P()[2].replace(/,/g, ""); }
function go(n) {
  st = n; $$(".stp").forEach(function (s) { s.classList.toggle("on", +s.dataset.s === n); });
  $$("#steps3 li").forEach(function (l) { var k = +l.dataset.s; l.classList.toggle("on", k === n); l.classList.toggle("done", k < n); l.querySelector(".n").textContent = k < n ? "✓" : k; });
  $("#pb3").style.width = (n / 6 * 100) + "%"; $("#stTitle").textContent = TITLES[n]; $("#err").textContent = "";
  $("#prev").style.visibility = n > 1 && n < 6 ? "visible" : "hidden";
  $("#next").textContent = n === 5 ? "ادفع " + (fee() * 1.05).toLocaleString("en-US") + " درهم وفعّل الحساب" : "التالي ←";
  $("#nav3").style.display = n === 6 ? "none" : "flex"; $("#chosen").hidden = n === 6;
  if (n === 4 && !sx) setTimeout(sigInit, 50);
  if (n === 5) { var f = fee(), v = f * .05; $("#sum").innerHTML = '<dt>الباقة</dt><dd>' + P()[1] + '</dd><dt>الشركة</dt><dd>' + esc($("#r-name").value) + '</dd><dt>الإمارة</dt><dd>' + (EMI[$("#r-emi").value] || "—") + '</dd><dt>مدة التسجيل</dt><dd>سنة واحدة</dd><dt>رسوم التسجيل</dt><dd>' + f.toLocaleString("en-US") + ' درهم</dd><dt>ضريبة القيمة المضافة 5%</dt><dd>' + v.toLocaleString("en-US") + ' درهم</dd><dt><b>الإجمالي</b></dt><dd style="font-size:1.15rem;color:var(--green)">' + (f + v).toLocaleString("en-US") + ' درهم</dd>'; }
  $("#form").scrollIntoView({ behavior: "smooth", block: "start" });
}
function esc(s) { return String(s).replace(/[<>&"]/g, ""); }
function lbl(i) { var l = i.closest("label"); return l ? l.childNodes[0].textContent.replace("*", "").trim() : ""; }
function valid(n) {
  var bad = [];
  $$('.stp[data-s="' + n + '"] [required]').forEach(function (i) { if (!i.value.trim() || !i.checkValidity()) bad.push(lbl(i)); });
  if (n === 1 && $("#r-vat").value && !/^\d{15}$/.test($("#r-vat").value.trim())) bad.push("رقم التسجيل الضريبي (TRN) يجب أن يكون 15 رقماً");
  if (n === 2) { if (!$$('input[name="cat"]:checked').length) bad.push("اختر قطاعاً واحداً على الأقل"); var cnt = $("#r-prod").value.split("\n").filter(function (x) { return x.trim(); }).length; if (LIM[plan] !== Infinity && cnt > LIM[plan] && LIM[plan] > 0) bad.push("عدد المنتجات (" + cnt + ") أكبر من حد باقتك (" + LIM[plan] + ")"); }
  if (n === 3) { if (!$("#d-cr").files.length) bad.push("الرخصة التجارية"); if (!$("#d-vat").files.length) bad.push("شهادة التسجيل الضريبي (TRN)"); if (!$("#d-logo").files.length) bad.push("شعار الشركة"); }
  if (n === 4) { if (!signed) bad.push("التوقيع"); if (!$("#o-stamp").files.length) bad.push("ختم الشركة"); if (!$("#o-terms").checked) bad.push("الإقرار والموافقة على الشروط"); }
  if (n === 5) { if ($("input[name=pm]:checked").value === "card") { if (!/^\d{12,19}$/.test($("#c-no").value.replace(/\s/g, ""))) bad.push("رقم البطاقة"); if (!/^\d{2}\/\d{2}$/.test($("#c-exp").value.trim())) bad.push("تاريخ الانتهاء"); if (!/^\d{3,4}$/.test($("#c-cvv").value.trim())) bad.push("CVV"); } }
  $("#err").textContent = bad.length ? "أكمل: " + bad.join("، ") : "";
  return !bad.length;
}
function finish() {
  var wallet = $("input[name=pm]:checked").value === "wallet", f = fee(), v = f * .05, inv = "INV-" + new Date().getFullYear() + "-" + (10000 + Math.floor(Math.random() * 89999)), name = esc($("#r-name").value), mail = esc($("#r-mail").value), user = (mail.split("@")[0] || "factory").replace(/[^A-Za-z0-9_]/g, "").slice(0, 16) || "factory", pw = Math.random().toString(36).slice(2, 6).toUpperCase() + "-" + Math.random().toString(36).slice(2, 6), exp = new Date(); exp.setFullYear(exp.getFullYear() + 1);
  var d = function (x) { return new Intl.DateTimeFormat("ar-AE-u-ca-gregory-nu-latn", { day: "numeric", month: "long", year: "numeric" }).format(x); };
  $("#doneStep").innerHTML = '<div class="done-box"><span class="ic">✓</span><h2>تم الدفع وتفعيل حساب ' + name + '</h2><p class="muted">أُرسلت رسالتان إلى ' + mail + ':</p></div>' +
    '<div class="mails"><div class="mail"><div class="mh"><b>📧 الفاتورة الضريبية وإيصال الدفع</b><span>إلى: ' + mail + '</span><span>من: billing@madeinuaegate.ae</span></div><div class="mb"><b>فاتورة ضريبية رقم ' + inv + '</b><span class="muted">' + d(new Date()) + '</span><span class="muted" style="font-size:.8rem">المورّد: مجمع للتعامل الإلكتروني ايتندر جيت شركة الشخص الواحد ذ.م.م – <bdi dir="ltr">ETENDER GATE PORTAL CO. L.L.C</bdi> · عود ميثاء، دبي، الإمارات العربية المتحدة · رقم التسجيل الضريبي (TRN): <span class="num" dir="ltr">104120863600003</span></span><span class="muted" style="font-size:.8rem">المشتري: ' + name + ' · رقم التسجيل الضريبي (TRN): <span class="num" dir="ltr">' + esc($("#r-vat").value) + '</span></span><table class="inv"><tr><td>' + P()[1] + ' (اشتراك سنة)</td><td>' + f.toLocaleString("en-US") + '</td></tr><tr><td>ضريبة القيمة المضافة 5%</td><td>' + v.toLocaleString("en-US") + '</td></tr><tr><td><b>الإجمالي (درهم)</b></td><td>' + (f + v).toLocaleString("en-US") + '</td></tr></table><span>✓ تم الدفع إلكترونياً (' + (wallet ? "Apple Pay / Google Pay" : "بطاقة") + ') · رقم العملية TX-' + inv.slice(-5) + '</span></div></div>' +
    '<div class="mail" style="animation-delay:.15s"><div class="mh"><b>🔑 بيانات حسابك في المنصة</b><span>إلى: ' + mail + '</span><span>من: accounts@madeinuaegate.ae</span></div><div class="mb"><span>مرحباً ' + esc($("#r-mgr").value) + '، تم تفعيل حساب <b>' + name + '</b> على ' + P()[1] + '.</span><div class="cred">Username: ' + user + '<br>Password: ' + pw + '<br>Valid until: ' + exp.toISOString().slice(0, 10) + '</div><span class="muted">يُطلب تغيير كلمة المرور عند أول دخول.' + (plan !== "basic" && plan !== "profile" ? " تفتح بيانات الدخول نفسها منصات «صنع في» الخليجية." : "") + '</span><a class="btn btn-green" href="dashboard.html">الدخول إلى لوحة المصنع</a></div></div></div>' +
    '<span class="note2">رسائل توضيحية: في النسخة الفعلية تُرسل تلقائياً عبر البريد بعد نجاح الدفع.</span><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center"><a class="btn btn-gold" href="dashboard.html">لوحة المصنع</a><a class="btn btn-line" href="home.html">الرئيسية</a></div>';
  MIGPLAN.set(plan);
  /* keep the issued login (username + SHA-256 of the password) so the factory can sign in to its dashboard; the backend replaces this with server-side accounts */
  try { if (window.crypto && crypto.subtle) crypto.subtle.digest("SHA-256", new TextEncoder().encode(pw)).then(function (b) { var h = Array.prototype.map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""), A = JSON.parse(localStorage.getItem("mig-accts") || "[]").filter(function (x) { return x.u !== user; }); A.push({ u: user, h: h, n: $("#r-name").value.trim(), m: $("#r-mail").value.trim() }); localStorage.setItem("mig-accts", JSON.stringify(A)); }); } catch (x) {}
  go(6);
}
$("#next").onclick = function () {
  if (!valid(st)) return;
  if (st < 5) { go(st + 1); return; }
  var b = $("#next"); b.disabled = true; $("#regF .stp.on").insertAdjacentHTML("beforeend", '<div class="paying" id="paying"><span class="spin"></span><b>جارٍ الانتقال إلى بوابة الدفع الآمنة…</b></div>');
  setTimeout(function () { $("#paying").remove(); b.disabled = false; finish(); }, 1600);
};
$("#prev").onclick = function () { if (st > 1) go(st - 1); };
document.addEventListener("click", function (e) { var b = e.target.closest("[data-plan]"); if (!b) return; plan = b.dataset.plan; drawPick(); prodHint(); go(1); });
var h = (location.hash || "").slice(1);
if (LIM.hasOwnProperty(h)) { plan = h; drawPick(); prodHint(); setTimeout(function () { $("#form").scrollIntoView({ block: "start" }); }, 200); }
else if (h === "form") setTimeout(function () { $("#form").scrollIntoView({ block: "start" }); }, 200);
go(1); window.scrollTo(0, 0); if (h) setTimeout(function () { var t = document.getElementById(h === "plans" ? "plans" : "form"); if (t) t.scrollIntoView({ block: "start" }); }, 250);
''')
HEROS['register'] = ('hero-poster.jpg', 'التسجيل', 'سجّل منشأتك في منصة صنع في الإمارات', 'اختر باقتك، واملأ استمارة التسجيل، وارفع المستندات، وادفع إلكترونياً ليتفعّل حسابك وتصلك الفاتورة وبيانات الدخول على بريدك.', '<a class="btn btn-gold" href="#form">ابدأ التسجيل</a><a class="btn" style="background:rgba(255,255,255,.14);color:#fff" href="#plans">الباقات</a>')
