// The platform's bank account for subscription payments (owner decision 2026-11-26: bank transfer only).
// The ONE server-side copy of these details (the browser's copy is data/bank.js). Public for customers: shown on the invoice
// page and in the invoice e-mail. The transfer reference the customer writes is the invoice number (INV-YYYY-NNNNNN).
export const BANK = Object.freeze({
  account_name: "ETENDER GATE PORTAL",
  account_no: "12861407920001",
  iban: "AE860030012861407920001",
  bank: "ADCB (Abu Dhabi Commercial Bank)",
  branch: "AL RIGGAH ROAD, DUBAI",
  swift: "ADCBAEAAXXX",
  currency: "AED",
});

/* the details as text lines (e-mails); the labels in one language */
export function bankLines(lang) {
  const en = lang === "en";
  return [
    `${en ? "Account name" : "اسم الحساب"}: ${BANK.account_name}`,
    `${en ? "Account number" : "رقم الحساب"}: ${BANK.account_no}`,
    `IBAN: ${BANK.iban}`,
    `${en ? "Bank" : "البنك"}: ${BANK.bank}`,
    `${en ? "Branch" : "الفرع"}: ${BANK.branch}`,
    `SWIFT: ${BANK.swift}`,
  ].join("\n");
}
