# «شراكات صناعية» — partners.html (/partners; owner 2026-12-31: the board of Made in Egypt Gate on every «Made in» platform). The members'
# partnership board: an alliance to bid for a tender (the items one factory cannot cover), idle production capacity offered or needed, an
# export agent / distributor, an expansion partner. The team reviews every post in /admin before it goes live; the board never shows the
# company or any contact; a join request is a short message; once the poster accepts, the team introduces the two sides.
# Server: functions/_lib/partners.js (/api/me/partners*, schema/partners.sql). Behind the owner's switch (OFF by default):
# data/partners-state.js reads it once and marks <html> mig-partners-on / -off (site.py SHARED_CSS); off → a short notice only. No menu item
# (the owner decides that when he turns it on). Logic: data/partners.js (ES5, T(ar, en) in code). noindex, never in the sitemap
# (seo.part.py NOINDEX; exec'd after seo.part.py for its SEO entry). English: tools/kw_data/partners-en.json → data/i18n-en.js (tools/i18n_add.py).
HEROS['partners'] = ('m2.jpg', 'شراكات صناعية', 'شراكات صناعية', 'ابحث عن شريك بين الشركات الأعضاء: تحالف لدخول مناقصة، أو طاقة إنتاجية متاحة أو مطلوبة، أو وكيل للتصدير، أو شريك توسعة. يراجع فريق المنصة كل إعلان قبل نشره، ويتم التعارف عن طريق المنصة.', '')
PAGES['partners'] = ('شراكات صناعية: تحالفات المناقصات والطاقة الإنتاجية ووكلاء التصدير – صنع في الكويت', '', COMMON_CSS + '''
.ptw { padding-block: 22px 70px; display: flex; flex-direction: column; gap: 16px; }
.pt4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.pt4 div { background: var(--surface); border: 1px solid var(--line); border-radius: 16px; padding: 14px; display: flex; flex-direction: column; gap: 6px; min-width: 0; }
.pt4 b { font-weight: 900; color: var(--green-deep); } .pt4 span { font-size: .88rem; line-height: 1.8; color: var(--muted); }
.ptc { background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 18px; display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.ptc h2 { font-size: 1.1rem; font-weight: 900; margin: 0; } .ptc h3 { font-size: 1rem; font-weight: 900; margin: 0; }
.ptc p { margin: 0; line-height: 1.9; }
.ptst { border-radius: 14px; padding: 12px 14px; font-weight: 700; line-height: 1.8; margin: 0; }
.ptst.warn { background: #FFF4D6; color: #7A5A00; } .ptst.err { background: #FDECEC; color: #B42318; } .ptst.ok { background: var(--green-soft); color: var(--green-deep); } .ptst.info { background: #E8F1FB; color: #0B3B66; }
.pttabs { display: flex; flex-wrap: wrap; gap: 6px; }
.pttabs button { font: inherit; font-weight: 800; border: 1px solid var(--line); background: var(--sunken); color: var(--fg); border-radius: 999px; padding: 8px 14px; cursor: pointer; min-height: 40px; }
.pttabs button[aria-selected="true"] { background: var(--green-deep); color: #fff; border-color: var(--green-deep); }
.ptbtn { font: inherit; font-weight: 800; border: 0; border-radius: 12px; padding: 10px 16px; min-height: 44px; cursor: pointer; background: var(--green-deep); color: #fff; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 6px; }
.ptbtn:hover { background: var(--green); color: #fff; }
.ptbtn.l { background: var(--sunken); color: var(--fg); border: 1px solid var(--line); }
.ptbtn[disabled] { opacity: .6; cursor: not-allowed; }
.pta { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.ptf { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.ptf.one { grid-template-columns: minmax(0, 1fr); width: 100%; }
.ptf label { display: flex; flex-direction: column; gap: 4px; font-weight: 800; font-size: .9rem; min-width: 0; }
.ptf input, .ptf select, .ptf textarea { font: inherit; font-weight: 400; border: 1px solid var(--line); border-radius: 10px; padding: 10px; background: var(--bg); color: var(--fg); min-height: 44px; min-width: 0; width: 100%; box-sizing: border-box; }
.ptf textarea { min-height: 110px; resize: vertical; }
.ptf .full { grid-column: 1 / -1; }
.ptflt { display: grid; grid-template-columns: 2fr 1fr 1fr 1fr; gap: 8px; }
.ptflt input, .ptflt select { font: inherit; border: 1px solid var(--line); border-radius: 10px; padding: 9px; min-height: 44px; min-width: 0; width: 100%; box-sizing: border-box; background: var(--bg); color: var(--fg); }
.ptl { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.ptp { border: 1px solid var(--line); border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 8px; min-width: 0; background: var(--bg); }
.ptp h3 { overflow-wrap: anywhere; } .ptp p { overflow-wrap: anywhere; font-size: .93rem; white-space: pre-line; }
.ptchip { display: inline-block; border-radius: 999px; padding: 2px 10px; font-size: .78rem; font-weight: 800; background: var(--sunken); white-space: nowrap; }
.ptchip.k { background: var(--green-soft); color: var(--green-deep); } .ptchip.ok { background: #E3F7EA; color: #0B6B35; } .ptchip.w { background: #FFF4D6; color: #7A5A00; }
.ptmeta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: .82rem; color: var(--muted); }
.ptkv { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 4px 12px; font-size: .9rem; margin: 0; }
.ptkv dt { font-weight: 800; color: var(--muted); } .ptkv dd { margin: 0; overflow-wrap: anywhere; white-space: pre-line; }
.ptreq { border-top: 1px dashed var(--line); padding-top: 8px; display: flex; flex-direction: column; gap: 6px; }
.ptnote { font-size: .85rem; color: var(--muted); line-height: 1.8; margin: 0; }
.ptnote[hidden] { display: none; }
@media (max-width: 860px) { .pt4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } .ptl { grid-template-columns: minmax(0, 1fr); } .ptflt { grid-template-columns: 1fr 1fr; } .ptflt input { grid-column: 1 / -1; } }
@media (max-width: 560px) { .ptf, .ptflt { grid-template-columns: minmax(0, 1fr); } .pt4 { gap: 8px; } .pt4 div { padding: 10px; } .pt4 span { display: none; } .ptbtn { flex: 1 1 auto; } .ptc { padding: 14px; } }
''', '''%HERO%
<main class="wrap ptw" id="top">
  <div class="pt4">
    <div><b>🤝 تحالف لدخول مناقصة</b><span>مناقصة كبيرة فيها بنود لا تصنعها؟ ابحث عن شركة تغطيها وتقدّما معاً.</span></div>
    <div><b>🏭 طاقة إنتاجية</b><span>لديك خطوط إنتاج متاحة للتصنيع لدى الغير، أو تحتاج مصنعاً ينتج لك.</span></div>
    <div><b>🌍 وكيل للتصدير</b><span>ابحث عن وكيل أو موزّع يفتح لك سوقاً خارج الكويت.</span></div>
    <div><b>📈 شريك توسعة</b><span>خط إنتاج جديد أو توسعة لمصنع قائم مع شريك صناعي.</span></div>
  </div>
  <section class="ptc mig-partners-offmsg"><h2>شراكات صناعية</h2><p class="ptst info">هذه الخدمة غير متاحة الآن.</p></section>
  <div id="ptApp" class="mig-partners-only" translate="no" aria-live="polite"></div>
</main>
<script src="data/partners-state.js"></script>
<script src="data/partners.js"></script>
''', '')
SEO['partners'] = ('شراكات صناعية بين الشركات الأعضاء في منصة صنع في الكويت: تحالفات لدخول المناقصات، وطاقة إنتاجية، ووكلاء تصدير، وشركاء توسعة.', 'شراكات صناعية, تحالف مناقصات, طاقة إنتاجية, تصنيع لدى الغير, وكيل تصدير, صنع في الكويت', 'WebPage', [], 'weekly', '0.3')
