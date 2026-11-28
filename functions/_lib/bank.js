// The platform's account for subscription payments. Qatar (owner 2026-11-28): the payment account / gateway is NOT given yet
// (docs/OWNER-TODO.md), so every field is empty and no account is ever shown; the invoice page and the e-mails say the platform team
// sends the payment instructions. The ONE server-side copy of these details (the browser's copy is data/bank.js); both must be filled
// together, with the owner's own account, when it exists. The transfer reference the customer writes is the invoice number.
export const BANK = Object.freeze({
  account_name: "",
  account_no: "",
  iban: "",
  bank: "",
  branch: "",
  swift: "",
  currency: "QAR",
});
export const bankReady = () => !!(BANK.account_name && BANK.iban);

/* the details as text lines (e-mails); the labels in one language. Without an account: the payment-instructions sentence. */
export function bankLines(lang) {
  const en = lang === "en";
  if (!bankReady()) return en ? "The platform team will send you the payment instructions for this invoice." : "يرسل لكم فريق المنصة تعليمات الدفع لهذه الفاتورة.";
  return [
    `${en ? "Account name" : "اسم الحساب"}: ${BANK.account_name}`,
    `${en ? "Account number" : "رقم الحساب"}: ${BANK.account_no}`,
    `IBAN: ${BANK.iban}`,
    `${en ? "Bank" : "البنك"}: ${BANK.bank}`,
    `${en ? "Branch" : "الفرع"}: ${BANK.branch}`,
    `SWIFT: ${BANK.swift}`,
  ].join("\n");
}
