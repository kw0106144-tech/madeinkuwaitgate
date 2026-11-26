/* The 7 emirates of the UAE, shared by every page for the geographic split.
   code, name, short profile, main cities (used to map any city text to its region). */
(function () {
  var L = [
    ["AUH", "أبوظبي", "العاصمة وأكبر قاعدة صناعية في الدولة: كيزاد ومصفح والرويس والبتروكيماويات والألمنيوم والصلب والطاقة.", ["أبوظبي", "ابوظبي", "Abu Dhabi", "مصفح", "Mussafah", "Musaffah", "ICAD", "كيزاد", "KEZAD", "خليفة", "Khalifa", "الرويس", "Ruwais", "العين", "Al Ain", "الظفرة", "Al Dhafra", "الطويلة", "Taweelah", "المفرق", "Mafraq"]],
    ["DXB", "دبي", "التجارة والخدمات اللوجستية والصناعات المتقدمة: جبل علي ومدينة دبي الصناعية والقوز ودبي الجنوب.", ["دبي", "Dubai", "جبل علي", "Jebel Ali", "JAFZA", "جافزا", "القوز", "Al Quoz", "دبي الصناعية", "Dubai Industrial", "دبي الجنوب", "Dubai South", "القصيص", "Al Qusais", "راس الخور", "Ras Al Khor", "DMCC", "DIP", "Silicon Oasis", "السيليكون"]],
    ["SHJ", "الشارقة", "قاعدة الصناعات التحويلية والخفيفة: المناطق الصناعية والحمرية والمنطقة الحرة بمطار الشارقة.", ["الشارقة", "Sharjah", "الحمرية", "Hamriyah", "SAIF", "الصجعة", "Al Sajaa", "خورفكان", "Khor Fakkan", "كلباء", "Kalba", "الذيد"]],
    ["AJM", "عجمان", "الصناعات الصغيرة والمتوسطة والمنطقة الحرة بعجمان والجرف الصناعية.", ["عجمان", "Ajman", "الجرف", "Al Jurf"]],
    ["UAQ", "أم القيوين", "المنطقة الحرة بأم القيوين والصناعات الخفيفة والغذائية والبحرية.", ["أم القيوين", "ام القيوين", "Umm Al Quwain", "UAQ"]],
    ["RAK", "رأس الخيمة", "السيراميك والإسمنت والأدوية والصناعات الثقيلة: راكز والحمرا والغيل.", ["رأس الخيمة", "راس الخيمة", "Ras Al Khaimah", "RAK", "راكز", "RAKEZ", "الحمرا", "Al Hamra", "الغيل", "Al Ghail", "خزام"]],
    ["FUJ", "الفجيرة", "ميناء الفجيرة وتخزين النفط والإسمنت والمنطقة الحرة بالفجيرة.", ["الفجيرة", "Fujairah", "دبا", "Dibba", "مربح", "قدفع"]]
  ];
  var BY = {}; L.forEach(function (r) { BY[r[0]] = r; });
  function of(t) {
    t = String(t || "");
    if (BY[t]) return t;
    for (var i = 0; i < L.length; i++) { if (t.indexOf(L[i][1]) > -1) return L[i][0]; }
    for (i = 0; i < L.length; i++) { for (var j = 0; j < L[i][3].length; j++) if (t.indexOf(L[i][3][j]) > -1) return L[i][0]; }
    return "";
  }
  /* Sellers without an address in the sample data get a stable region from their name. */
  var SELLER = {};
  var MAIN = ["DXB", "AUH", "SHJ", "DXB", "AUH", "AJM", "RAK", "SHJ", "UAQ", "FUJ"];
  function seller(name, city) {
    var c = of(city); if (c) return c;
    if (SELLER[name]) return SELLER[name];
    c = of(name); if (c) return c;
    var h = 0; String(name).split("").forEach(function (ch) { h = (h * 31 + ch.charCodeAt(0)) % 9973; });
    return MAIN[h % MAIN.length];
  }
  function opts(sel, all) { return '<option value="">' + (all || "كل الإمارات") + '</option>' + L.map(function (r) { return '<option value="' + r[0] + '"' + (r[0] === sel ? " selected" : "") + '>' + r[1] + '</option>'; }).join(""); }
  var IMG = {"AUH": ["img/rg-AUH.jpg", ""], "DXB": ["img/rg-DXB.jpg", ""], "SHJ": ["img/rg-SHJ.jpg", ""], "AJM": ["img/rg-AJM.jpg", ""], "UAQ": ["img/rg-UAQ.jpg", ""], "RAK": ["img/rg-RAK.jpg", ""], "FUJ": ["img/rg-FUJ.jpg", ""]};
  window.MIGREG = {
    list: L, by: BY, of: of, seller: seller, opts: opts,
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
