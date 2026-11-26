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
  "Permissions-Policy": "camera=(), geolocation=(), payment=(), usb=(), serial=(), bluetooth=()",
  "Strict-Transport-Security": "max-age=15552000",
  "Content-Security-Policy": "frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests",
  "Cross-Origin-Opener-Policy": "same-origin-allow-popups",
  "X-Permitted-Cross-Domain-Policies": "none",
};
const plain = (status, text, extra) => new Response(text, { status, headers: { ...SEC, "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow", ...(extra || {}) } });

export async function onRequest(context) {
  const { request, env } = context, url = new URL(request.url), path = url.pathname, m = request.method;
  const wait = context.waitUntil ? x => context.waitUntil(x) : null;
  const api = path === "/api" || path.startsWith("/api/");
  if (PROBE.test(path) && !path.startsWith("/media/")) { await blocked(env, request, "probe", wait); return plain(404, "Not found"); }
  if (!api) {
    if (m !== "GET" && m !== "HEAD") return plain(405, "Method not allowed", { Allow: "GET, HEAD" });
    if (COPIER.test(request.headers.get("User-Agent") || "")) { await blocked(env, request, "copier", wait); return plain(403, "Forbidden"); }
  }
  const res = await context.next();
  if (api) return res;
  const h = new Headers(res.headers);
  for (const k in SEC) if (!h.has(k)) h.set(k, SEC[k]);
  if (/\.pages\.dev$/i.test(url.hostname) || /^\/(pay|pay-admin|advisor|dashboard)(\.html)?$/.test(path)) h.set("X-Robots-Tag", "noindex, nofollow");
  if (/^\/pay(-admin)?(\.html)?$/.test(path)) { h.set("Cache-Control", "no-store"); h.set("Referrer-Policy", "no-referrer"); }
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers: h });
}
