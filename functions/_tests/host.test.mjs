// node --test functions/_tests/*.test.mjs — the host rule of functions/_middleware.js: the site lives on www.madeinkuwaitgate.com and
// the bare domain gets ONE 301 to it (path and query kept). There was no earlier Made in Kuwait Gate site, so no old-URL redirects
// exist: an unknown path is a plain 404.
import test from "node:test";
import assert from "node:assert/strict";
import { onRequest as gate } from "../_middleware.js";

const CHROME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";
const AL = "ar,en;q=0.8";   // every real browser sends Accept-Language (functions/_lib/shield.js)
const env = { ASSETS: { fetch: async () => new Response("no", { status: 404 }) } };
const notFound = async () => new Response("<!doctype html><title>404</title>", { status: 404, headers: { "Content-Type": "text/html; charset=utf-8" } });
const ok = async () => new Response("<!doctype html><title>ok</title>", { status: 200, headers: { "Content-Type": "text/html; charset=utf-8" } });
const go = (url, next = notFound, method = "GET") => gate({ request: new Request(url, { method, headers: { "User-Agent": CHROME, "Accept-Language": AL } }), env, next, waitUntil: () => {} });

test("middleware: an unknown path stays a 404 (no old site, no redirects)", async () => {
  let r = await go("https://www.madeinkuwaitgate.com/factories/acme-llc/");
  assert.equal(r.status, 404);
  r = await go("https://www.madeinkuwaitgate.com/factories/acme-llc/", ok);
  assert.equal(r.status, 200);
});

test("middleware: the bare domain → www in one 301 with path and query; POST is not redirected; www is served", async () => {
  let r = await go("https://madeinkuwaitgate.com/market?lang=en", ok);
  assert.equal(r.status, 301); assert.equal(r.headers.get("Location"), "https://www.madeinkuwaitgate.com/market?lang=en");
  r = await go("https://www.madeinkuwaitgate.com/market?lang=en", ok);
  assert.equal(r.status, 200);
  r = await go("https://madeinkuwaitgate.com/api/inquiries", async () => new Response("{}", { status: 200 }), "POST");
  assert.notEqual(r.status, 301);
});
