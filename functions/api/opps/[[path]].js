// /api/opps — the members-only details of the opportunities (functions/_lib/opps.js). More specific than functions/api/[[path]].js.
// /api/opps/web — the public teaser list of the opportunities the assistants found outside and published (functions/_lib/webopps.js).
import { handleOpps } from "../../_lib/opps.js";
import { handleWebList } from "../../_lib/webopps.js";
export const onRequest = ({ request, env }) => (new URL(request.url).pathname.replace(/\/+$/, "") === "/api/opps/web" ? handleWebList(request, env) : handleOpps(request, env));
