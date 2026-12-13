/* The 6 governorates of Kuwait (Capital, Hawalli, Farwaniya, Ahmadi, Jahra, Mubarak Al-Kabeer; https://en.wikipedia.org/wiki/Governorates_of_Kuwait
   and its Areas of Kuwait page), shared by every page for the geographic split. code, name, short profile, places in it (used to map any
   city text to its governorate; the industrial areas are the ones of the Public Authority for Industry's survey, placed on OpenStreetMap,
   2026-11-28). */
(function () {
  var L = [
    ["CAP", "العاصمة", "مدينة الكويت ومركز الأعمال والحكومة، وفيها الشويخ الصناعية وميناء الشويخ والمنطقة الحرة والدوحة وميناؤها.", ["العاصمة", "مدينة الكويت", "Kuwait City", "Capital", "الشويخ", "Shuwaikh", "Shuwaik", "المنطقة الحرة", "Free Trade Zone", "الدوحة", "Doha", "المرقاب", "Mirgab", "الصالحية"]],
    ["HAW", "حولي", "أصغر المحافظات مساحة وأكثرها كثافة سكانية، وفيها حولي والسالمية.", ["حولي", "Hawalli", "السالمية", "Salmiya", "الجابرية", "Jabriya", "الرميثية", "بيان", "مشرف"]],
    ["FAR", "الفروانية", "أكثر المحافظات سكاناً، وفيها منطقة الري والعارضية الحرفية والصليبية الصناعية.", ["الفروانية", "Farwaniya", "الري الصناعية", "منطقة الري", "Al-Rai", "Al Rai", "Alrai", "العارضية", "Ardiya", "الصليبية الصناعية", "Sulaibiya Industrial", "جليب الشيوخ", "Jleeb", "الأندلس", "Andalus", "خيطان", "Khaitan", "الشدادية"]],
    ["AHM", "الأحمدي", "جنوب البلاد على الساحل، وفيها الشعيبة الصناعية وميناء عبدالله والفحيحيل والوفرة ومصافي النفط.", ["الأحمدي", "Ahmadi", "الشعيبة", "Shuaiba", "ميناء عبدالله", "Mina Abdullah", "Abdullah Port", "الفحيحيل", "Fahaheel", "الوفرة", "Wafra", "المنقف", "الصباحية", "ميناء الأحمدي", "Mina Al Ahmadi", "الزور", "الخيران"]],
    ["JAH", "الجهراء", "أكبر المحافظات مساحة في غرب البلاد وشمالها، وفيها أمغرة الصناعية وكبد والعبدلي والمنطقة الزراعية.", ["الجهراء", "Jahra", "أمغرة", "Amghara", "Amgarah", "Amgara", "كبد", "Kabd", "العبدلي", "Abdali", "الصليبية", "Sulaibiya", "Sulaibia", "Sulabia", "الشقايا", "Shegaya", "الروضتين", "Rawdatain", "Raudhatain", "الصبية", "Subiya"]],
    ["MUB", "مبارك الكبير", "أحدث المحافظات (1999)، وفيها منطقة صبحان الصناعية.", ["مبارك الكبير", "Mubarak Al-Kabeer", "صبحان", "Sabhan", "Subhan", "القرين", "العدان", "القصور", "صباح السالم"]]
  ];
  var BY = {}; L.forEach(function (r) { BY[r[0]] = r; });
  function of(t) {
    t = String(t || "");
    if (BY[t]) return t;
    for (var i = 0; i < L.length; i++) { if (t.indexOf(L[i][1]) > -1) return L[i][0]; }
    for (i = 0; i < L.length; i++) { for (var j = 0; j < L[i][3].length; j++) if (t.indexOf(L[i][3][j]) > -1) return L[i][0]; }
    return "";
  }
  /* the governorate of a seller from its address (or its name, e.g. «… – الأحمدي»); unknown stays unknown ("") — never guessed */
  function seller(name, city) {
    return of(city) || of(name) || "";
  }
  function opts(sel, all) { return '<option value="">' + (all || "كل المحافظات") + '</option>' + L.map(function (r) { return '<option value="' + r[0] + '"' + (r[0] === sel ? " selected" : "") + '>' + r[1] + '</option>'; }).join(""); }
  var IMG = {"CAP": ["img/rg-CAP.jpg", "https://commons.wikimedia.org/wiki/File:Seif_Palace%2C_Kuwait_City.jpg"], "HAW": ["img/rg-HAW.jpg", "https://commons.wikimedia.org/wiki/File:Salmiya_block_6.jpg"], "FAR": ["img/rg-FAR.jpg", "https://commons.wikimedia.org/wiki/File:Kuwait_International_Airport.jpg"], "AHM": ["img/rg-AHM.jpg", "https://commons.wikimedia.org/wiki/File:Mina-Al-Ahmadi_oil_refinery_night.jpg"], "JAH": ["img/rg-JAH.jpg", "https://commons.wikimedia.org/wiki/File:Al_Jahra_al-Qasr_al-Ahmar_Exterior_4.jpg"], "MUB": ["img/rg-MUB.jpg", "https://commons.wikimedia.org/wiki/File:Alqurainmartyrsmuseum.jpg"]};
  /* International records (owner 2026-12-13 «بدل محلية اكتب دولية»): a record is international only when its own fields say so —
     no Kuwaiti governorate (region_code) and a country (country_ar / country_en) that is not Kuwait, or, without a country, a market of
     its own abroad (africa, asia, europe, or a country code other than kw; the Gulf / Arab groups may hold Kuwait: not marked). Never
     guessed from a title. intl(r) gives {ar, en} (the country's names, "" when the record has none) or null; intlLabel(r, lang) the label
     shown where a local record shows its governorate: «دولية · نيجيريا» / "International · Nigeria" ("" for a local record; lang defaults
     to the page's language). */
  var KW = /الكويت|^kuwait|^state of kuwait|^kw$/i, ABROAD = /^(africa|asia|europe|world)$/;
  function intl(r) {
    if (!r || typeof r !== "object" || BY[r.region_code]) return null;
    var ca = String(r.country_ar || "").trim(), ce = String(r.country_en || "").trim(), mk = String(r.market || "").trim().toLowerCase();
    if (ca || ce) return KW.test(ca) || KW.test(ce) ? null : { ar: ca, en: ce };
    return ABROAD.test(mk) || (/^[a-z]{2}$/.test(mk) && mk !== "kw") ? { ar: "", en: "" } : null;
  }
  function intlLabel(r, lang) {
    var x = intl(r); if (!x) return "";
    if ((lang || window.MIGLANG) === "en") return "International" + (x.en || x.ar ? " · " + (x.en || x.ar) : "");
    return "دولية" + (x.ar || x.en ? " · " + (x.ar || x.en) : "");
  }
  window.MIGREG = {
    list: L, by: BY, of: of, seller: seller, opts: opts, intl: intl, intlLabel: intlLabel, country: "الكويت",  /* a nation-wide item (no region) */
    img: function (c) { return (IMG[c] || ["img/hero.jpg", ""])[0]; }, credit: function (c) { return (IMG[c] || ["", ""])[1]; },
    name: function (c) { return BY[c] ? BY[c][1] : "غير محددة"; },
    url: function (c) { return "region.html#" + c; },
    /* remember the visitor's chosen region across pages */
    /* one-time hand-off: the next page opens already filtered on this region */
    set: function (c) { try { if (c) sessionStorage.setItem("mig-reg1", c); else sessionStorage.removeItem("mig-reg1"); } catch (e) {} },
    take: function (hash) { var h = (hash || location.hash || "").replace("#", ""), c = ""; if (h.indexOf("reg-") === 0 && BY[h.slice(4).toUpperCase()]) c = h.slice(4).toUpperCase(); try { c = c || sessionStorage.getItem("mig-reg1") || ""; sessionStorage.removeItem("mig-reg1"); } catch (e) {} return BY[c] ? c : ""; },
    get: function () { return ""; }
  };
})();
