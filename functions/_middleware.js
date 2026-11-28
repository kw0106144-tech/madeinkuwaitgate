/* The gate in front of every page of Made in UAE Gate (owner 2026-11-26: «الأمان والـ FIREWALL», like Made in Egypt Gate).
   Runs on the paths of _routes.json (pages and functions; the pictures, media and data files are served directly with _headers):
   - exploit scanners and secret-file probes (wp-login, xmlrpc, .env, .git, phpmyadmin, server-status, backups …) → 404, counted;
   - site-copying programs (HTTrack, WebCopier, SiteSucker, Wget, WebZIP, Offline Explorer, Teleport, scrapy, python-requests …)
     asking for a page → 403, counted (functions/_lib/guard.js e-mails the owner at most once an hour);
   - methods other than GET / HEAD on a page → 405 (the APIs under /api/ answer for themselves);
   - every answer gets the security headers (Pages does not apply _headers to Function responses), and the page rules of _headers
     (noindex on *.pages.dev and on the private pages, no-store on the payment pages).
   Search engines, browsers, Anam's tool calls (/api/…) and the deploy's smoke test (curl) are never refused here. */
import { blocked } from "./_lib/guard.js";

const PROBE = /(^|\/)(wp-login\.php|xmlrpc\.php|wp-admin|wp-content|wp-includes|wp-json|\.env|\.git|\.svn|\.hg|\.DS_Store|phpmyadmin|pma|adminer|phpunit|cgi-bin|\.aws|\.ssh|server-status|server-info|config\.php|configuration\.php|web\.config|composer\.(json|lock)|package-lock\.json|\.npmrc|\.htaccess|\.htpasswd|id_rsa|vendor\/|actuator|boaform|HNAP1|owa\/|ecp\/|autodiscover)($|[\/?#.])|\.(sql|sqlite|db|bak|old|orig|swp|tar|tgz|gz|7z|rar|zip|log|ini|pem|key|crt)$/i;
const COPIER = /(HTTrack|WebCopier|SiteSucker|\bWget\b|WebZIP|Offline Explorer|Teleport ?Pro|WebReaper|BlackWidow|WebStripper|SiteSnagger|WebWhacker|Website ?Extractor|Website ?Downloader|Web ?Downloader|Website Ripper|grab-site|scrapy|python-requests|python-urllib|aiohttp|httpx|Go-http-client|libwww-perl|\bJava\/|okhttp|node-fetch|axios\/|PhantomJS|Nutch|Heritrix|ia_archiver|archive\.org_bot|MJ12bot|AhrefsBot|SemrushBot|DotBot|PetalBot|MegaIndex|BLEXBot|Bytespider|DataForSeoBot|SeekportBot|Barkrowler)/i;
const SEC = {
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "SAMEORIGIN",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Permissions-Policy": "camera=(), geolocation=(), payment=(), usb=(), serial=()",
  "Strict-Transport-Security": "max-age=15552000",
  "Content-Security-Policy": "frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests",
  "Cross-Origin-Opener-Policy": "same-origin-allow-popups",
  "X-Permitted-Cross-Domain-Policies": "none",
};
const plain = (status, text, extra) => new Response(text, { status, headers: { ...SEC, "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow", ...(extra || {}) } });

/* The old site's URLs (deploy/old_urls.py → /data/legacy-urls.json, {map: {decoded path: target}, prefix: [[prefix, target]]}):
   a path the build does not have gets ONE 301 to its page or section here (Pages does not apply _redirects to Function paths).
   The visitor's query (?lang=en) is kept; the target's #fragment opens the item. Memo per isolate, 10 minutes. */
let LEG = null, LEG_T = 0;
async function legacyMap(env, url) {
  if (LEG && Date.now() - LEG_T < 6e5) return LEG;
  LEG = { map: {}, prefix: [] };
  try { const r = env && env.ASSETS ? await env.ASSETS.fetch(new URL("/data/legacy-urls.json", url.origin)) : null; if (r && r.ok) { const j = await r.json(); if (j && typeof j.map === "object") LEG = { map: j.map, prefix: Array.isArray(j.prefix) ? j.prefix : [] }; } } catch (e) { /* no map: plain 404 */ }
  LEG_T = Date.now();
  return LEG;
}
export function legacyTarget(L, url) {
  let p = url.pathname;
  try { p = decodeURIComponent(p); } catch (e) { /* keep it encoded */ }
  if (!p.endsWith("/")) p += "/";
  let to = Object.prototype.hasOwnProperty.call(L.map, p) ? L.map[p] : "";
  if (!to) for (const x of L.prefix) if (Array.isArray(x) && p.startsWith(x[0]) && p.length > x[0].length) { to = x[1]; break; }
  if (typeof to !== "string" || !/^\/[^/\\]/.test(to)) return "";
  const h = to.indexOf("#"), base = h < 0 ? to : to.slice(0, h), frag = h < 0 ? "" : to.slice(h);
  return base + url.search + frag;
}
const APEX = "madeinuaegate.ae";

export async function onRequest(context) {
  const { request, env } = context, url = new URL(request.url), path = url.pathname, m = request.method;
  const wait = context.waitUntil ? x => context.waitUntil(x) : null;
  const api = path === "/api" || path.startsWith("/api/");
  // www → the apex in one 301 (path and query kept); only GET / HEAD, so no form or API call is re-sent
  if (url.hostname.toLowerCase() === "www." + APEX && (m === "GET" || m === "HEAD"))
    return new Response(null, { status: 301, headers: { Location: "https://" + APEX + path + url.search, "Cache-Control": "public, max-age=86400" } });
  if (PROBE.test(path) && !path.startsWith("/media/")) { await blocked(env, request, "probe", wait); return plain(404, "Not found"); }
  if (!api) {
    if (m !== "GET" && m !== "HEAD") return plain(405, "Method not allowed", { Allow: "GET, HEAD" });
    if (COPIER.test(request.headers.get("User-Agent") || "")) { await blocked(env, request, "copier", wait); return plain(403, "Forbidden"); }
  }
  const res = await context.next();
  if (api) return res;
  if (res.status === 404 && (m === "GET" || m === "HEAD")) {
    const to = legacyTarget(await legacyMap(env, url), url);
    if (to) { try { await res.body?.cancel(); } catch (e) { /* ignore */ } return new Response(null, { status: 301, headers: { ...SEC, Location: to, "Cache-Control": "public, max-age=3600" } }); }
  }
  const h = new Headers(res.headers);
  for (const k in SEC) if (!h.has(k)) h.set(k, SEC[k]);
  if (/\.pages\.dev$/i.test(url.hostname) || /^\/(pay|pay-admin|advisor|dashboard)(\.html)?$/.test(path)) h.set("X-Robots-Tag", "noindex, nofollow");
  if (/^\/pay(-admin)?(\.html)?$/.test(path)) { h.set("Cache-Control", "no-store"); h.set("Referrer-Policy", "no-referrer"); }
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers: h });
}
