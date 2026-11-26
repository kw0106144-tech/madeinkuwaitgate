// Mints a short-lived Anam session token for Sheikha. The Anam key stays on the server (Pages secret ANAM_API_KEY).
export const PERSONAS = Object.freeze({ sheikha: "cb39378a-2f7c-4e5f-a329-1755edcef75e", sultan: "4d015334-5227-48d5-9792-cb3e1f4e1b5a" });
const TOKEN_URL = "https://api.anam.ai/v1/auth/session-token";
const HOUR_PER_IP = 6, DAY_ALL = 150; // per isolate (no shared store yet); Anam's own concurrency limit still applies
const hits = new Map(); let day = "", dayN = 0;

function limited(ip) {
  const now = Date.now(), d = new Date(now + 4 * 3600e3).toISOString().slice(0, 10);
  if (d !== day) { day = d; dayN = 0; hits.clear(); }
  if (dayN >= DAY_ALL) return "daily_cap";
  const a = (hits.get(ip) || []).filter(t => now - t < 3600e3);
  if (a.length >= HOUR_PER_IP) return "rate_limited";
  a.push(now); hits.set(ip, a); dayN++;
  return "";
}

export async function session(env, request, body) {
  const who = String(body.persona || "sheikha");
  if (who !== "sheikha") return { status: 403, json: { error: "هذه المكالمة غير متاحة / not available", code: "persona_off" } }; // Sultan needs member sign-in (next phase)
  const key = String(env.ANAM_API_KEY || "").trim();
  if (!key) return { status: 503, json: { error: "المكالمة غير مفعّلة بعد / calls are not switched on yet", code: "sheikha_off" } };
  const why = limited(request.headers.get("CF-Connecting-IP") || "0");
  if (why) return { status: 429, json: { error: "حاول بعد شوي / please try again later", code: why } };
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 10000);
  try {
    const r = await fetch(TOKEN_URL, { method: "POST", signal: ctl.signal,
      headers: { Authorization: "Bearer " + key, "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ personaConfig: { personaId: PERSONAS.sheikha }, expiresInSeconds: 600, maxSessions: 1, clientLabel: "madeinuaegate-sheikha" }) });
    let j = null; try { j = await r.json(); } catch (e) { /* not JSON */ }
    if (!r.ok || !j || typeof j.sessionToken !== "string") { console.error("sheikha session: anam", r.status); return { status: 502, json: { error: "تعذّر بدء المكالمة / could not start the call", code: "anam_error" } }; }
    return { status: 200, json: { sessionToken: j.sessionToken, persona: "sheikha" } };
  } catch (e) {
    return { status: 504, json: { error: "تعذّر بدء المكالمة / could not start the call", code: "anam_timeout" } };
  } finally { clearTimeout(tm); }
}
