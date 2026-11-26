// /api/auth/* — e-mail code sign-in (functions/_lib/auth.js). More specific than functions/api/[[path]].js, so Pages routes here first.
import { handleAuth } from "../../_lib/auth.js";
export const onRequest = ({ request, env }) => handleAuth(request, env);
