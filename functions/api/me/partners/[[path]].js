// /api/me/partners — «شراكات صناعية», the members' partnership board (functions/_lib/partners.js): GET /state (public), the board, my posts
// and requests, a new post, a join request, accept / decline / withdraw. More specific than functions/api/me/[[path]].js, so Pages routes
// these paths here first.
import { handlePartners } from "../../../_lib/partners.js";
export const onRequest = ({ request, env, waitUntil }) => handlePartners(request, env, typeof waitUntil === "function" ? { waitUntil } : null);
