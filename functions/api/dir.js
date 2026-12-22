// /api/dir — an organisation's contacts and opportunities, for members (functions/_lib/directory.js)
import { handleDir } from "../_lib/directory.js";
export const onRequest = ({ request, env }) => handleDir(request, env);
