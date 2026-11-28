// /api/mail/* — the mail centre (stop links, the 10:00 member report, the owner's daily report). Router: functions/_lib/mail-api.js.
import { handleMail } from "../../_lib/mail-api.js";
export const onRequest = ({ request, env }) => handleMail(request, env);
