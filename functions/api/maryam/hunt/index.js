// POST /api/maryam/hunt — Maryam's opportunity hunt (Anam tool "maryam_web_hunt"). Contract: functions/_lib/webhunt.js.
import { handleHunt } from "../../../_lib/webhunt.js";

export const onRequest = context => handleHunt(context.request, context.env, context);
