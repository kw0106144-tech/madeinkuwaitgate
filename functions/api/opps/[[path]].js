// /api/opps — the members-only details of the opportunities (functions/_lib/opps.js). More specific than functions/api/[[path]].js.
import { handleOpps } from "../../_lib/opps.js";
export const onRequest = ({ request, env }) => handleOpps(request, env);
