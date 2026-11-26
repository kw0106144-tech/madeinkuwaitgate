/* The platform's bank account for subscription payments (owner decision 2026-11-26: bank transfer only). The ONE browser copy of
   these details (the server's copy is functions/_lib/bank.js); used by pay.html and register.html. The transfer reference the
   customer writes is the invoice number (INV-YYYY-NNNNNN). ES5. */
window.MIGBANK = {
  account_name: "ETENDER GATE PORTAL",
  account_no: "12861407920001",
  iban: "AE860030012861407920001",
  bank: "ADCB (Abu Dhabi Commercial Bank)",
  branch: "AL RIGGAH ROAD, DUBAI",
  swift: "ADCBAEAAXXX",
  currency: "AED"
};
