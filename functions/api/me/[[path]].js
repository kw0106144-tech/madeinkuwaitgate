// /api/me — the signed-in member (functions/_lib/auth.js). More specific than functions/api/[[path]].js, so Pages routes here first.
import { handleMe } from "../../_lib/auth.js";
export const onRequest = ({ request, env }) => handleMe(request, env);
