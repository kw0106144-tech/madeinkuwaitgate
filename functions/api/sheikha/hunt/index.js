// POST /api/sheikha/hunt — Sheikha's opportunity hunt (Anam tool "sheikha_web_hunt"). Contract: functions/_lib/webhunt.js.
import { handleHunt } from "../../../_lib/webhunt.js";

export const onRequest = context => handleHunt(context.request, context.env, context);
