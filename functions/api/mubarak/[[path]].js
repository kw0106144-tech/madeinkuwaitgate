// /api/mubarak/* — Mubarak, the partner members' business-development advisor. Router and contract: functions/_lib/mubarak-api.js.
// More specific than functions/api/[[path]].js, so Pages routes these paths here first.
import { handleMubarak } from "../../_lib/mubarak-api.js";
export const onRequest = ({ request, env }) => handleMubarak(request, env);
