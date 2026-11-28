// node --test functions/_tests/websearch*.test.mjs — POST /api/dana/web/connect (creates / updates the two Anam tools, mocked Anam)
import test from "node:test";
import assert from "node:assert/strict";
import { mockFetch, jsonRes, ANAM_KEY, toolSecretFor } from "./websearch-helpers.mjs";
import { connect, danaTools, mubarakLookupTool, forgetConnectFails } from "../api/dana/web/connect.js";
import { mubarakToolSecret } from "../_lib/mubarak-lookup.js";
import { NAMES as N } from "../_lib/names.js";

const CODE = "connect-code-for-tests-only-0123";
const env = (o = {}) => ({ ANAM_API_KEY: ANAM_KEY, DANA_CONNECT_CODE: CODE, ...o });
const req = (code = CODE, { method = "POST", origin = "https://madeinkuwaitgate.pages.dev", ip = "203.0.113.9" } = {}) =>
  new Request(origin + "/api/dana/web/connect", { method, headers: { ...(code ? { "X-Connect-Code": code } : {}), "CF-Connecting-IP": ip } });
const ID1 = "11111111-1111-4111-8111-111111111111", ID2 = "22222222-2222-4222-8222-222222222222", ID3 = "33333333-3333-4333-8333-333333333333", ID4 = "44444444-4444-4444-8444-444444444444", ID5 = "55555555-5555-4555-8555-555555555555", ID6 = "66666666-6666-4666-8666-666666666666";

/* a small Anam: tools by id */
function anam(initial = []) {
  const tools = new Map(initial.map(t => [t.id, { ...t }]));
  let next = 0;
  const ids = [ID2, ID3, ID4, ID5, ID6];
  return { tools, routes: [
    { match: u => u.startsWith("https://api.anam.ai/v1/tools?"), reply: u => { const q = new URL(u).searchParams.get("search"); return { data: [...tools.values()].filter(t => t.name.includes(q)).map(t => ({ id: t.id, name: t.name, createdAt: t.createdAt, updatedAt: t.updatedAt, config: t.config })), meta: { next: null } }; } },
    { match: (u, i) => u === "https://api.anam.ai/v1/tools" && i.method === "POST", reply: (u, i) => { const b = JSON.parse(i.body); const id = ids[next++]; tools.set(id, { ...b, id, createdAt: "2026-11-26T10:00:0" + next + "Z", updatedAt: "x" }); return { id, name: b.name }; } },
    { match: (u, i) => /\/v1\/tools\/[0-9a-f-]{36}$/.test(u) && i.method === "PUT", reply: (u, i) => { const id = u.split("/").pop(), b = JSON.parse(i.body); if (!tools.has(id)) return jsonRes({}, 404); tools.set(id, { ...tools.get(id), ...b, id, updatedAt: "y" }); return { id }; } },
  ] };
}

test("no DANA_CONNECT_CODE → 503 connect_off; wrong / missing code → 401; GET → 405; nothing sent to Anam", async () => {
  forgetConnectFails();
  const m = mockFetch([]);
  try {
    assert.equal((await connect(req(), env({ DANA_CONNECT_CODE: "" }))).status, 503);
    assert.equal((await connect(req(), env({ DANA_CONNECT_CODE: "short" }))).status, 503);
    assert.equal((await connect(req("wrong-code-wrong-code-wrong"), env())).status, 401);
    assert.equal((await connect(req(null), env())).status, 401);
    assert.equal((await connect(req(CODE, { method: "GET" }), env())).status, 405);
    assert.equal((await connect(req(), env({ ANAM_API_KEY: "" }))).status, 409);
    assert.equal(m.calls.length, 0);
  } finally { m.restore(); }
});

test("repeated wrong codes from one caller → 429", async () => {
  forgetConnectFails();
  for (let i = 0; i < 10; i++) assert.equal((await connect(req("bad-" + i + "-xxxxxxxxxxxxxxxx", { ip: "198.51.100.1" }), env())).status, 401);
  assert.equal((await connect(req(CODE, { ip: "198.51.100.1" }), env())).status, 429);
});

test("first run creates both tools with the derived header; the answer holds only names, ids and what was done; a second run updates in place", async () => {
  forgetConnectFails();
  const A = anam(), m = mockFetch(A.routes);
  try {
    const r = await connect(req(), env());
    assert.equal(r.status, 200);
    const txt = await r.text(), j = JSON.parse(txt), secret = await toolSecretFor();
    assert.deepEqual(j, { ok: true, tools: [{ name: "dana_web_search", id: ID2, done: "created" }, { name: "dana_web_hunt", id: ID3, done: "created" }, { name: "mubarak_lookup", id: ID4, done: "created" }, { name: "report_register_problem", id: ID5, done: "created" }, { name: "mubarak_register_problem", id: ID6, done: "created" }] });
    const ss = await mubarakToolSecret(env());
    assert.ok(!txt.includes(secret) && !txt.includes(ss) && !txt.includes(ANAM_KEY) && !txt.includes(CODE));
    /* Mubarak's members-only data tool: its own header and its own secret, never Dana's */
    const u = A.tools.get(ID4);
    assert.equal(u.config.url, "https://www.madeinkuwaitgate.com/api/mubarak/lookup");
    assert.deepEqual(Object.keys(u.config.headers), ["X-Mubarak-Tool"]);
    assert.equal(u.config.headers["X-Mubarak-Tool"], ss); assert.notEqual(ss, secret);
    const s = A.tools.get(ID2), h = A.tools.get(ID3);
    assert.equal(s.config.headers["X-Dana-Tool"], secret);
    assert.equal(s.config.url, "https://www.madeinkuwaitgate.com/api/dana/web");
    assert.equal(h.config.url, "https://www.madeinkuwaitgate.com/api/dana/hunt");
    assert.equal(s.type, "SERVER_WEBHOOK"); assert.equal(s.config.awaitResponse, true);
    /* the «could not register» tools: Dana's with her secret, Mubarak's with his */
    const rs = A.tools.get(ID5), ru = A.tools.get(ID6);
    assert.equal(rs.config.url, "https://www.madeinkuwaitgate.com/api/assist/register-help"); assert.equal(rs.config.headers["X-Dana-Tool"], secret);
    assert.equal(ru.config.url, "https://www.madeinkuwaitgate.com/api/assist/register-help"); assert.equal(ru.config.headers["X-Mubarak-Tool"], ss);
    assert.deepEqual(rs.config.parameters.required, ["what"]); assert.deepEqual(ru.config.parameters.properties.persona.enum, ["mubarak"]);
    for (const t of [rs, ru]) assert.ok(t.description.length <= 1024);
    for (const c of m.calls) assert.equal(c.init.headers.Authorization, "Bearer " + ANAM_KEY);
    const r2 = await connect(req(), env());
    assert.deepEqual((await r2.json()).tools.map(t => t.done), ["updated", "updated", "updated", "updated", "updated"]);
    assert.equal(A.tools.size, 5);
    const puts = m.calls.filter(c => c.init.method === "PUT");
    assert.equal(puts.length, 5);
    assert.equal(JSON.parse(puts[0].init.body).expectedUpdatedAt, "x");
  } finally { m.restore(); }
});

test("the oldest of two same-named tools is updated and the others are counted; any origin writes the live www URL", async () => {
  forgetConnectFails();
  const Q = { url: "https://madeinkuwaitgate.pages.dev/api/dana/web" };
  const A = anam([{ id: ID1, name: "dana_web_search", createdAt: "2026-01-01T00:00:00Z", updatedAt: "u1", config: Q }, { id: ID3, name: "dana_web_search", createdAt: "2026-02-01T00:00:00Z", updatedAt: "u3", config: Q }]);
  const m = mockFetch(A.routes);
  try {
    const j = await (await connect(req(CODE, { origin: "https://abc123.madeinkuwaitgate.pages.dev" }), env())).json();
    assert.deepEqual(j.tools[0], { name: "dana_web_search", id: ID1, done: "updated", duplicates: 1 });
    assert.equal(A.tools.get(ID1).config.url, "https://www.madeinkuwaitgate.com/api/dana/web");
    const j2 = await (await connect(req(CODE, { origin: "https://www.madeinkuwaitgate.com" }), env())).json();
    assert.equal(j2.ok, true);
    assert.equal(A.tools.get(ID1).config.url, "https://www.madeinkuwaitgate.com/api/dana/web");
  } finally { m.restore(); }
});

test("a same-named tool of ANOTHER platform (the shared Anam organisation: Made in Qatar Gate's report_register_problem) is never touched: ours is created beside it", async () => {
  forgetConnectFails();
  const QA = { url: "https://madeinqatargate.pages.dev/api/assist/register-help", headers: { "X-Maryam-Tool": "qatar-secret" } };
  const A = anam([{ id: ID1, name: "report_register_problem", createdAt: "2026-01-01T00:00:00Z", updatedAt: "u1", config: QA }]);
  const m = mockFetch(A.routes);
  try {
    const j = await (await connect(req(), env())).json();
    const r = j.tools.find(t => t.name === "report_register_problem");
    assert.equal(r.done, "created"); assert.notEqual(r.id, ID1); assert.equal(r.duplicates, undefined);
    assert.deepEqual(A.tools.get(ID1).config, QA); assert.equal(A.tools.get(ID1).updatedAt, "u1");
    assert.ok(!m.calls.some(c => c.url.endsWith("/tools/" + ID1)));
    assert.equal(A.tools.get(r.id).config.url, "https://www.madeinkuwaitgate.com/api/assist/register-help");
    const j2 = await (await connect(req(), env())).json();
    assert.deepEqual(j2.tools.find(t => t.name === "report_register_problem"), { name: "report_register_problem", id: r.id, done: "updated" });
    assert.deepEqual(A.tools.get(ID1).config, QA);
  } finally { m.restore(); }
});

test("ourToolUrl: only this site's addresses", async () => {
  const { ourToolUrl } = await import("../api/dana/web/connect.js");
  assert.equal(ourToolUrl("https://madeinkuwaitgate.pages.dev/api/dana/web"), true);
  assert.equal(ourToolUrl("https://www.madeinkuwaitgate.com/api/assist/register-help"), true);
  for (const u of ["https://madeinqatargate.pages.dev/api/assist/register-help", "https://madeinuaegate.pages.dev/api/assist/register-help", "https://madeinsaudigate.pages.dev/api/fatima/web", "https://madeinegyptgate.com/api/janna/register-help", "https://abc.madeinkuwaitgate.pages.dev/api/dana/web", "", null, "not a url"]) assert.equal(ourToolUrl(u), false, String(u));
});

test("Anam refusing → 502 anam_refused with its status only; unreachable → 502 anam_unreachable", async () => {
  forgetConnectFails();
  let m = mockFetch([{ match: /api\.anam\.ai/, reply: () => jsonRes({ message: "secret detail" }, 403) }]);
  try {
    const r = await connect(req(), env()); const t = await r.text();
    assert.equal(r.status, 502); assert.equal(JSON.parse(t).code, "anam_refused"); assert.equal(JSON.parse(t).anam_status, 403);
    assert.ok(!t.includes("secret detail"));
  } finally { m.restore(); }
  m = mockFetch([{ match: /api\.anam\.ai/, reply: () => { throw new TypeError("network"); } }]);
  try { const r = await connect(req(), env()); assert.equal(r.status, 502); assert.equal((await r.json()).code, "anam_unreachable"); } finally { m.restore(); }
});

test("the tool definitions: names, required parameters, no header value in the template, no {{ }}", () => {
  const [s, h] = danaTools();
  assert.equal(s.name, "dana_web_search"); assert.deepEqual(s.config.parameters.required, ["query"]);
  assert.equal(h.name, "dana_web_hunt"); assert.deepEqual(h.config.parameters.required, ["product"]);
  assert.equal(s.config.headers["X-Dana-Tool"], "");
  const strings = []; JSON.stringify([s, h], (k, v) => { if (typeof v === "string") strings.push(v); return v; });
  for (const v of strings) assert.doesNotMatch(v, /\{\{|\}\}/); // Anam treats {{…}} as a template
  for (const t of [s, h]) assert.match(t.description, /Never name a site, link or source/);
  for (const t of [s, h]) assert.ok(t.description.length <= 1024, t.name + " description over Anam's 1,024 limit");
  const u = mubarakLookupTool();
  assert.equal(u.name, "mubarak_lookup"); assert.deepEqual(u.config.parameters.required, ["section", "query"]);
  assert.equal(u.config.headers["X-Mubarak-Tool"], ""); assert.ok(u.description.length <= 1024);
  JSON.stringify(u, (k, v) => { if (typeof v === "string") assert.doesNotMatch(v, /\{\{|\}\}/); return v; });
});
