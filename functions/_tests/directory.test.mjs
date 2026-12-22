// «دليل الجهات» (khaled 2026-12-22): the committed data holds no source and only what may be stored; /api/dir gives the details to members only
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { handleDir, setDirData } from "../_lib/directory.js";
const ROWS = fs.readFileSync(new URL("../../data/directory.jsonl", import.meta.url), "utf8").trim().split("\n").map(l => JSON.parse(l));

test("directory data: one row an organisation, no source or internal note", () => {
  const ids = new Set(ROWS.map(r => r.id)); assert.equal(ids.size, ROWS.length); assert.ok(ROWS.length > 2000);
  const OK = new Set(["id", "d", "c", "ar", "en", "ab", "al", "sa", "se", "g", "ad", "aa", "ae", "par", "sub", "p", "e", "s", "mf", "cu"]);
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
