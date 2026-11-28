// POST /api/dana/hunt — Dana's opportunity hunt (Anam tool "dana_web_hunt"). Contract: functions/_lib/webhunt.js.
import { handleHunt } from "../../../_lib/webhunt.js";

export const onRequest = context => handleHunt(context.request, context.env, context);
