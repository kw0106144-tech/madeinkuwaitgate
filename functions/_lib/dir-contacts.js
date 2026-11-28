/* The OFFICIAL company e-mail addresses of directory companies that are NOT registered on the platform (owner decision 2026-11-28):
   such a company may receive ONLY the short notice of a matching buyer request (its title, sector, emirate and closing date — never the
   buyer, a contact, a quantity or a value) with the registration link and a stop link, one per request, under a daily cap
   (functions/_lib/rfq-route.js). The full request goes only to registered members.

   This list is internal: functions/ code is bundled into the Pages Functions and never served as a file, and an address here never
   reaches a page, a data file, the search index or an assistant. Add a company only with an address it publishes ITSELF on its own
   website for business enquiries:
     { name: "<the company's name as in the directory>", email: "info@<its domain>", website: "<its domain>",
       source_url: "https://<its domain>/<the page that shows the address>", sector: "<sector>", products: "<products, comma separated>",
       emirate: "<AUH|DXB|SHJ|AJM|UAQ|RAK|FUJ>" }
   officialEmail() refuses anything else: a person's address (only a generic mailbox such as info@, sales@, contact@, enquiries@ …),
   a free mail provider (gmail, hotmail, outlook, yahoo …), or an address whose domain is not the company's own website domain.
   Empty today: no address has been collected and checked yet (nothing is invented). */
export const DIRECTORY_CONTACTS = Object.freeze([]);

export const GENERIC_MAILBOXES = Object.freeze(["info", "sales", "contact", "contactus", "contact-us", "enquiry", "enquiries", "inquiry", "inquiries",
  "office", "export", "exports", "marketing", "procurement", "purchasing", "business", "bd", "trade", "orders", "order", "customerservice",
  "customer.service", "customercare", "cs", "support", "hello", "mail", "admin", "reception", "general", "uae", "dubai", "abudhabi", "sharjah"]);
const FREE = /(^|\.)(gmail|googlemail|hotmail|outlook|live|msn|yahoo|ymail|icloud|me|mac|aol|proton|protonmail|gmx|mail|yandex|zoho|emirates\.net)\.[a-z.]+$/i;
const EMAIL_RX = /^([a-z0-9][a-z0-9._-]{0,40})@([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9-]{1,63})+)$/;
export const domainOf = w => String(w || "").trim().toLowerCase().replace(/^[a-z]+:\/\//, "").replace(/^www\d*\./, "").split(/[/?#:]/)[0];

/* → the lower-case address when it is a company's official generic mailbox on its own domain, else "" */
export function officialEmail(entry) {
  const e = String((entry && entry.email) || "").trim().toLowerCase(), m = EMAIL_RX.exec(e);
  if (!m || !GENERIC_MAILBOXES.includes(m[1]) || FREE.test(m[2])) return "";
  const site = domainOf(entry.website || entry.source_url);
  if (!site || !(m[2] === site || m[2].endsWith("." + site) || site.endsWith("." + m[2]))) return "";
  if (!/^https:\/\//i.test(String(entry.source_url || "")) || domainOf(entry.source_url) !== site && !domainOf(entry.source_url).endsWith("." + site)) return "";
  return e;
}
/* the usable entries (tests pass their own list) */
export function directoryContacts(list = DIRECTORY_CONTACTS) {
  const out = [], seen = new Set();
  for (const x of list || []) { const email = officialEmail(x); if (email && !seen.has(email) && String(x.name || "").trim()) { seen.add(email); out.push({ ...x, email }); } }
  return out;
}
