#!/usr/bin/env python3
"""Points madeinuaegate.ae and www.madeinuaegate.ae at the Pages project (owner request and approval 2026-11-26:
   «احنا هنعمل replace مش اكتر» · «موافق يلا نفذ»).
   MODE=check  (default): reads only — the zone, the records of @ and www, the Workers routes of the zone — into the job summary.
   MODE=apply : replaces ONLY the A / AAAA / CNAME records named madeinuaegate.ae and www.madeinuaegate.ae by one proxied CNAME each to
                madeinuaegate.pages.dev (the old records are printed first, so they can be put back). MX, TXT (SPF / DKIM / Resend) and every
                other record are never touched. Workers routes are only listed, unless ROUTE_IDS names the ones to remove.
   Token: CLOUDFLARE_API_TOKEN (GitHub secret, never printed)."""
import json, os, sys, urllib.request, urllib.error

ZONE_NAME, TARGET = "madeinuaegate.ae", "madeinuaegate.pages.dev"
NAMES = [ZONE_NAME, "www." + ZONE_NAME]
TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
MODE = os.environ.get("MODE", "check").strip().lower()
ROUTE_IDS = [x.strip() for x in os.environ.get("ROUTE_IDS", "").split(",") if x.strip()]
SUM = os.environ.get("GITHUB_STEP_SUMMARY") or ""
out = []


def say(s=""):
    print(s, flush=True)
    out.append(s)


def cf(method, path, body=None):
    req = urllib.request.Request("https://api.cloudflare.com/client/v4" + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode() or "{}")
        except Exception:
            return {"success": False, "errors": [{"code": e.code, "message": str(e)}]}


def errs(j):
    return "; ".join("%s %s" % (x.get("code"), x.get("message")) for x in (j.get("errors") or [])) or "?"


def main():
    if not TOKEN:
        say("no CLOUDFLARE_API_TOKEN (main branch only)")
        return 3
    z = cf("GET", "/zones?name=" + ZONE_NAME)
    if not z.get("success") or not z.get("result"):
        say("### zone %s: not reachable with this token (%s)" % (ZONE_NAME, errs(z) if not z.get("success") else "not in this account / no permission"))
        return 2
    zone = z["result"][0]
    zid = zone["id"]
    say("### zone %s — status %s, plan %s" % (ZONE_NAME, zone.get("status"), (zone.get("plan") or {}).get("name")))
    recs = []
    for n in NAMES:
        j = cf("GET", "/zones/%s/dns_records?name=%s&per_page=100" % (zid, n))
        if not j.get("success"):
            say("- records of %s: cannot read (%s)" % (n, errs(j)))
            return 2
        recs += j["result"]
    say("#### records of @ and www (before)")
    for r in recs:
        say("- %s `%s` -> `%s` proxied=%s ttl=%s id=%s" % (r["type"], r["name"], r["content"], r.get("proxied"), r.get("ttl"), r["id"]))
    j = cf("GET", "/zones/%s/workers/routes" % zid)
    say("#### Workers routes of the zone")
    if j.get("success"):
        for r in j.get("result") or []:
            say("- `%s` -> script `%s` id=%s" % (r.get("pattern"), r.get("script") or "(none)", r.get("id")))
        if not j.get("result"):
            say("- (none)")
    else:
        say("- cannot read (%s)" % errs(j))
    if MODE != "apply":
        say("")
        say("(check only: nothing was changed)")
        return 0
    say("")
    say("#### apply")
    for n in NAMES:
        mine = [r for r in recs if r["name"] == n and r["type"] in ("A", "AAAA", "CNAME")]
        if len(mine) == 1 and mine[0]["type"] == "CNAME" and mine[0]["content"] == TARGET and mine[0].get("proxied"):
            say("- %s: already CNAME -> %s" % (n, TARGET))
            continue
        for r in mine:
            d = cf("DELETE", "/zones/%s/dns_records/%s" % (zid, r["id"]))
            say("- delete %s %s -> %s: %s" % (r["type"], n, r["content"], "ok" if d.get("success") else "FAILED " + errs(d)))
            if not d.get("success"):
                return 1
        c = cf("POST", "/zones/%s/dns_records" % zid, {"type": "CNAME", "name": n, "content": TARGET, "proxied": True, "ttl": 1,
                                                      "comment": "Cloudflare Pages madeinuaegate (owner request)"})
        say("- create CNAME %s -> %s proxied: %s" % (n, TARGET, "ok" if c.get("success") else "FAILED " + errs(c)))
        if not c.get("success"):
            return 1
    for rid in ROUTE_IDS:
        d = cf("DELETE", "/zones/%s/workers/routes/%s" % (zid, rid))
        say("- remove Workers route %s: %s" % (rid, "ok" if d.get("success") else "FAILED " + errs(d)))
    return 0


rc = main()
if SUM:
    try:
        with open(SUM, "a", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
    except Exception:
        pass
sys.exit(rc)
