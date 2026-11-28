// /api/me/requests — the buyer requests routed to the signed-in member and his answers (functions/_lib/rfq-route.js). More specific than
// functions/api/me/[[path]].js, so Pages routes these paths here first. Router: functions/_lib/mail-api.js.
import { handleMeRequests } from "../../../_lib/mail-api.js";
export const onRequest = ({ request, env }) => handleMeRequests(request, env);
