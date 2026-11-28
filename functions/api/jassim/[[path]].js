// /api/jassim/* — Jassim, the partner members' business-development advisor. Router and contract: functions/_lib/jassim-api.js.
// More specific than functions/api/[[path]].js, so Pages routes these paths here first.
import { handleJassim } from "../../_lib/jassim-api.js";
export const onRequest = ({ request, env }) => handleJassim(request, env);
