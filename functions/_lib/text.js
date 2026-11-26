// Arabic / English normalisation for search (no diacritics, one form of alef, ya, ta marbuta).
export const norm = s => String(s == null ? "" : s).toLowerCase()
  .replace(/[ً-ٰٟـ]/g, "")
  .replace(/[إأآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي")
  .replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
const STOP = new Set(["في", "من", "على", "الى", "عن", "مع", "او", "و", "ال", "the", "of", "in", "and", "for", "a", "an", "to",
  "شركه", "شركات", "مصنع", "مصانع", "ابي", "ابغي", "اريد", "عايز", "دور", "دورلي", "ابحث", "لي"]);
// a token also matches with or without the article «ال» and a plural «ات»
export const tokens = q => norm(q).split(" ").filter(t => t.length > 1 && !STOP.has(t)).map(t => t.replace(/^(وال|بال|لل|ال)/, "")).filter(t => t.length > 1);
