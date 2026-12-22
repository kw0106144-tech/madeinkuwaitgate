// «دليل الجهات» (khaled 2026-12-22): the committed data holds no source and only what may be stored; /api/dir gives the details to members only
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { handleDir, setDirData } from "../_lib/directory.js";
const ROWS = fs.readFileSync(new URL("../../data/directory.jsonl", import.meta.url), "utf8").trim().split("\n").map(l => JSON.parse(l));

test("directory data: one row an organisation, no source or internal note", () => {
  const ids = new Set(ROWS.map(r => r.id)); assert.equal(ids.size, ROWS.length); assert.ok(ROWS.length > 2000);
  const OK = new Set(["id", "d", "c", "ar", "en", "ab", "al", "sa", "se", "g", "ad", "aa", "ae", "par", "sub", "p", "e", "s", "mf", "cu", "co"]);
  for (const r of ROWS) {
    assert.match(r.id, /^[a-z0-9][a-z0-9-]*$/); assert.ok(r.ar || r.en, r.id);
    for (const k of Object.keys(r)) assert.ok(OK.has(k), r.id + ": field " + k);
    if (r.par) assert.ok(ids.has(r.par), r.id + ": parent " + r.par);
    if (r.g) assert.ok(["cap", "haw", "frw", "ahm", "jah", "mub"].includes(r.g), r.id);
  }
});
test("/api/dir: a visitor gets nothing; bad ids are refused", async () => {
  setDirData({ "ministry-x": { p: "+965 22222222", t: [["T1", "عنوان", "", "2030-01-01", "t", ""]] } });
  const get = (q, h) => handleDir(new Request("https://www.madeinkuwaitgate.com/api/dir" + q, { headers: h || {} }), {});
  let r = await get("?id=ministry-x"); assert.equal(r.status, 401); assert.ok(!(await r.text()).includes("22222222"));
  r = await get("?id=ministry-x", { Authorization: "Bearer nonsense" }); assert.equal(r.status, 401);
  assert.equal((await get("?id=../x")).status, 400); assert.equal((await get("")).status, 400);
  assert.equal((await handleDir(new Request("https://www.madeinkuwaitgate.com/api/dir?id=a1", { method: "POST" }), {})).status, 405);
  setDirData(null);
});

test("organisation items: a known body, no source, no link, and served to members only", async () => {
  const ids = new Set(ROWS.map(r => r.id)), L = fs.readFileSync(new URL("../../data/org-items.jsonl", import.meta.url), "utf8").trim().split("\n").map(l => JSON.parse(l));
  assert.ok(L.length > 200); const OK = new Set(["id", "o", "k", "a", "e", "da", "de", "d", "c", "v", "pa", "pe", "ct"]);
  for (const x of L) { assert.ok(ids.has(x.o), x.o); assert.ok(x.a && x.e, x.id); assert.ok(!/https?:|www\./i.test(JSON.stringify(x)), x.id); for (const k of Object.keys(x)) assert.ok(OK.has(k), k); }
  setDirData({ "x-0123456789": { x: [["a", "عقد", "Contract", "", "", "1", "شركة", "Co", "", "", ""]], o: ["b", "ب", "B"] } });
  const r = await handleDir(new Request("https://www.madeinkuwaitgate.com/api/dir?id=x-0123456789"), {}); assert.equal(r.status, 401); assert.ok(!(await r.text()).includes("شركة"));
  setDirData(null);
});

test("a closed organisation's page goes to its directory, and no listed organisation is caught by it", async () => {
  const { GONE } = await import("../_lib/gone.js");
  const { readFileSync } = await import("node:fs");
  const ids = new Set(readFileSync(new URL("../../data/directory.jsonl", import.meta.url), "utf8").split("\n").filter(Boolean).map(l => "/org-" + JSON.parse(l).id));
  assert.ok(Object.keys(GONE).length >= 11);
  for (const k in GONE) { assert.ok(!ids.has(k), k); assert.match(GONE[k], /^\/[a-z-]+$/); }
  const { onRequest } = await import("../_middleware.js");
  const r = await onRequest({ request: new Request("https://www.madeinkuwaitgate.com/org-school-public-joint-2?lang=en", { headers: { "Accept-Language": "ar", "User-Agent": "Mozilla/5.0" } }), env: {}, next: async () => new Response("old page") });
  assert.equal(r.status, 301); assert.equal(r.headers.get("Location"), "/joint-stage-schools?lang=en");
});
