/* The platform's account for subscription payments. Qatar (owner 2026-11-28): not given yet (docs/OWNER-TODO.md) — every field is
   empty and pay.html shows the "payment instructions from the platform team" note instead of an account. The ONE browser copy of
   these details (the server's copy is functions/_lib/bank.js); both are filled together with the owner's own account. ES5. */
window.MIGBANK = {
  account_name: "",
  account_no: "",
  iban: "",
  bank: "",
  branch: "",
  swift: "",
  currency: "QAR"
};
