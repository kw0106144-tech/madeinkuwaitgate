// /api/sultan/* — Sultan, the partner members' business-development advisor. Router and contract: functions/_lib/sultan-api.js.
// More specific than functions/api/[[path]].js, so Pages routes these paths here first.
import { handleSultan } from "../../_lib/sultan-api.js";
export const onRequest = ({ request, env }) => handleSultan(request, env);
