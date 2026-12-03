// The Industrial Directory 2023's free-mail / internet-provider mailboxes (owner decision 2026-12-03: «اه»): for the request INVITATION
// only (the directory teaser), never public. INVITE_ONLY (functions/_lib/dir-contacts.js, generated from tools/kw_data/invite_mail.json)
// is in the Functions' bundle only: no address of it may be in data/factories.js or any file the site serves (deploy/check.py refuses the
// build), the invitation's footer says where the address comes from, and every rule of the teaser (one per request per address, one a day
// per address, the daily cap, the stop link, the switch, never a registered member) holds for them too.
// D1 = node:sqlite with every schema/*.sql; fetch is mocked (never a real e-mail).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync, mkdtempSync, writeFileSync, mkdirSync, rmSync } from "node:fs";
import { execFileSync, spawnSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { envOf, ORIGIN } from "./pay-helpers.mjs";
import { activatePlan } from "../_lib/auth.js";
import { onRequest as inquiries } from "../api/inquiries/[[path]].js";
import { routeRequest, teaserMessage } from "../_lib/rfq-route.js";
import { INVITE_ONLY, DIRECTORY_CONTACTS, inviteEmail, inviteContacts, isInviteOnly, teaserUnits, teaserContacts, officialEmail, directoryUnits } from "../_lib/dir-contacts.js";
import { stopUrl } from "../_lib/mail-center.js";
import { handleMail } from "../_lib/mail-api.js";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const PAI = "https://www.pai.gov.kw/documents/d/guest/dalil2023";
const FREE = /(^|\.)(gmail|googlemail|hotmail|outlook|live|msn|yahoo|ymail|icloud|me|mac|aol|proton|protonmail|gmx|mail|yandex|zoho|qualitynet|kems|fasttelco|zajil|governorates\.net)\.[a-z.]+$/i;
const ROWS = (() => { const s = readFileSync(join(ROOT, "data/factories.js"), "utf8"); return JSON.parse(s.slice(s.indexOf("window.MIGFAC=") + 14, s.lastIndexOf(";"))).filter(Boolean); })();
const INV_ADDR = INVITE_ONLY.map(x => x.email);

function net() {
  const mail = [], real = globalThis.fetch;
  globalThis.fetch = async (u, init = {}) => {
    if (String(u) === "https://api.resend.com/emails") { mail.push(JSON.parse(init.body)); return new Response(JSON.stringify({ id: "re_" + mail.length }), { status: 200 }); }
    throw new Error("unexpected fetch " + u);
  };
  return { mail, restore() { globalThis.fetch = real; }, to(a) { return mail.filter(m => m.to[0] === a); } };
}
const rq = (path, body) => new Request(ORIGIN + path, { method: "POST", headers: { "CF-Connecting-IP": "203.0.113.9", "Content-Type": "application/json" }, body: JSON.stringify(body) });
async function rfq(env, fields) {
  const bg = [];
  const r = await inquiries({ request: rq("/api/inquiries", { kind: "rfq", lang: "ar", fields, idem: "idem-" + Math.random().toString(36).slice(2, 12) + "xxxxxxxx" }), env, waitUntil: p => bg.push(p) });
  const j = await r.json(); await Promise.all(bg); return j;
}
const BUYER = { name: "سالم المشتري", email: "buyer@buyer-co.qa", phone: "+965 5512 3456", company: "شركة المشتري للتجارة", product: "توريد 500 قطعة طابوق أسمنتي",
  quantity: "500 قطعة", city: "الجهراء", sector: "الأسمنت والخرسانة والطابوق", deadline: "2099-12-15", message: "طابوق أسمنتي مصمت" };
/* a test's own invite-only entry (a made-up free-mail address) and a test's own official one */
const INV = [{ name: "Test Cement Bricks Factory", name_ar: "مصنع الاختبار للطابوق الأسمنتي", email: "testbricksfactory@gmail.com", invite_only: true, source_url: PAI,
  directory_name: "Test Cement Bricks Factory", directory_page: 1, sector: "الأسمنت والخرسانة والطابوق", products: "الطابوق الأسمنتي", governorate: "JAH" }];
const OFF = [{ name: "Official Bricks Co.", name_ar: "شركة الطابوق الرسمية", email: "info@official-bricks.com", website: "official-bricks.com", source_url: "https://official-bricks.com/contact",
  sector: "الأسمنت والخرسانة والطابوق", products: "الطابوق الأسمنتي", governorate: "JAH" }];

test("inviteEmail: only a flagged free-mail / ISP mailbox printed by the official directory; an official mailbox is never one", () => {
  assert.equal(inviteEmail(INV[0]), "testbricksfactory@gmail.com");
  assert.equal(inviteEmail({ ...INV[0], email: "Q8Bricks@Yahoo.com" }), "q8bricks@yahoo.com");
  assert.equal(inviteEmail({ ...INV[0], invite_only: false }), "");                                   // not flagged
  assert.equal(inviteEmail({ ...INV[0], email: "info@official-bricks.com" }), "");                     // a company domain: an official mailbox or nothing
  assert.equal(inviteEmail({ ...INV[0], source_url: "http://www.pai.gov.kw/documents/d/guest/dalil2023" }), "");   // https only
  assert.equal(inviteEmail({ ...INV[0], source_url: "https://some-directory.com/x" }), "");            // only the official source
  assert.equal(inviteEmail({ ...INV[0], email: "not an address" }), "");
  assert.equal(officialEmail(INV[0]), "", "an invite-only mailbox never passes as an official one");
  assert.deepEqual(directoryUnits(OFF).map(c => c.email), ["info@official-bricks.com"], "the official list stays official only");
  assert.deepEqual(teaserUnits(OFF, INV).map(c => [c.email, !!c.invite_only]), [["info@official-bricks.com", false], ["testbricksfactory@gmail.com", true]]);
  assert.deepEqual(teaserUnits(OFF).map(c => c.email), ["info@official-bricks.com"], "a caller's own list gets no shipped invite-only entry");
  assert.deepEqual(inviteContacts([{ ...INV[0], email: "info@official-bricks.com" }], OFF), [], "never one of the official addresses");
  assert.deepEqual(teaserContacts([...OFF, ...INV, { ...INV[0], invite_only: false }]).map(c => c.email), ["info@official-bricks.com", "testbricksfactory@gmail.com"]);
});

test("the shipped INVITE_ONLY list: generated from invite_mail.json, each one a row of our directory without an official mailbox, never in a public file", () => {
  assert.ok(INVITE_ONLY.length > 0);
  assert.equal(inviteContacts().length, INVITE_ONLY.length, "every shipped address passes inviteEmail() and is not an official one");
  const official = new Set(DIRECTORY_CONTACTS.map(c => c.email)), byName = new Map(ROWS.map(r => [r.name_en, r]));
  const src = JSON.parse(readFileSync(join(ROOT, "tools/kw_data/invite_mail.json"), "utf8"));
  assert.equal(src.source_url, PAI);
  assert.deepEqual([...new Set(src.entries.map(e => e.email.toLowerCase()))].sort(), [...INV_ADDR].sort(), "the same addresses as tools/kw_data/invite_mail.json");
  for (const x of INVITE_ONLY) {
    assert.ok(FREE.test(x.email.split("@")[1]), x.email + " is a free-mail / ISP mailbox (an official one goes in official_email)");
    assert.ok(!official.has(x.email));
    for (const u of x.units || [x]) { const r = byName.get(u.name); assert.ok(r, u.name + " is a row of data/factories.js"); assert.ok(!r.official_email, u.name + " has no official mailbox"); assert.equal(u.governorate, r.region_code); }
    assert.ok(isInviteOnly(x.email) && isInviteOnly(x.email.toUpperCase()));
  }
  assert.ok(!isInviteOnly(DIRECTORY_CONTACTS[0].email));
  /* tools/dir_contacts.py writes the list: it is current */
  const out = execFileSync("python3", ["-I", "tools/dir_contacts.py", "--check"], { cwd: ROOT, encoding: "utf8" });
  assert.match(out, /invite-only \d+ addresses .* current/);
});

/* every file the build reads to make the site (the data files, pictures' text files, the page generators) and the site's own output when
   MIG_SITE_OUT names a build: none holds an invite-only address */
function walk(dir, out = []) {
  for (const n of readdirSync(dir)) { const p = join(dir, n), s = statSync(p); if (s.isDirectory()) walk(p, out); else if (/\.(html|js|mjs|json|txt|xml|css|webmanifest|md|csv|svg|py)$/.test(n)) out.push(p); }
  return out;
}
test("no invite-only address is in a public source of the site (data/, img/, media/, the page generators) or in a build", () => {
  const files = [...walk(join(ROOT, "data")), ...walk(join(ROOT, "img")), ...walk(join(ROOT, "media")),
    ...readdirSync(ROOT).filter(n => /\.(part\.py|part\.html|html)$/.test(n) || n === "site.py").map(n => join(ROOT, n))];
  if (process.env.MIG_SITE_OUT) files.push(...walk(process.env.MIG_SITE_OUT));
  assert.ok(files.length > 50);
  const hits = [];
  for (const f of files) { const t = readFileSync(f, "utf8").toLowerCase(); if (!t.includes("@")) continue; for (const e of INV_ADDR) if (t.includes(e)) hits.push(f.slice(ROOT.length) + ": " + e); }
  assert.deepEqual(hits, []);
});

test("deploy/check.py refuses a site that carries an invite-only address, any free-mail address, or the private source itself", () => {
  const dir = mkdtempSync(join(tmpdir(), "mkw-check-"));
  try {
    mkdirSync(join(dir, "data"));
    const run = () => spawnSync("python3", [join(ROOT, "deploy/check.py"), dir], { cwd: ROOT, encoding: "utf8" });
    writeFileSync(join(dir, "index.html"), "<html><body>" + "x".repeat(6000) + "</body></html>");
    let r = run();
    assert.match(r.stdout, /check: private mailboxes: none of the \d+ invite-only addresses and no free-mail \/ ISP address in the site/);
    writeFileSync(join(dir, "data", "x.js"), "window.X=" + JSON.stringify({ mail: INV_ADDR[0] }) + ";");
    r = run(); assert.notEqual(r.status, 0);
    assert.match(r.stdout, /private mail: an invite-only mailbox of the Industrial Directory 2023 is in the site \(1\): data\/x\.js/);
    writeFileSync(join(dir, "data", "x.js"), "window.X={\"mail\":\"someone.factory@hotmail.com\"};");
    r = run(); assert.notEqual(r.status, 0);
    assert.match(r.stdout, /private mail: a free-mail \/ internet-provider address is in the site \(1\): data\/x\.js: someone\.factory@hotmail\.com/);
    rmSync(join(dir, "data", "x.js"));
    writeFileSync(join(dir, "data", "dir-contacts.js"), "export const X = 1;");
    r = run(); assert.match(r.stdout, /private mail: .*data\/dir-contacts\.js \(the private source itself\)/);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test("the invitation to an invite-only mailbox: the teaser only, its footer names the Industrial Directory 2023, and every teaser rule holds", async () => {
  const env = envOf({ RESEND_API_KEY: "re_test_dummy" }), n = net();
  try {
    /* a registered member on gmail.com: his DOMAIN does not hide the invite-only gmail addresses (it would for a company domain) */
    await activatePlan(env, "member.someone@gmail.com", "basic", "2099-01-01T00:00:00.000Z");
    const a = await rfq(env, BUYER);
    await env.DB.prepare("DELETE FROM rfq_routes").run();
    let r = await routeRequest(env, a.ref, { contacts: OFF, invite: INV });
    assert.equal(r.directory, 2);
    const t = n.to("testbricksfactory@gmail.com")[0], o = n.to("info@official-bricks.com")[0];
    assert.ok(t && o);
    assert.match(t.text, /أُرسل هذا الإشعار على البريد المسجّل في الدليل الصناعي 2023 الصادر عن الهيئة العامة للصناعة، مرة واحدة لهذا الطلب\./);
    assert.match(t.text, /this notice was sent to the e-mail registered in the Industrial Directory 2023 issued by the Public Authority for Industry, once for this request\./);
    assert.doesNotMatch(t.text, /البريد الرسمي المنشور|published official e-mail/);
    assert.match(o.text, /البريد الرسمي المنشور لشركتكم/, "an official mailbox keeps its own footer");
    assert.doesNotMatch(o.text, /الدليل الصناعي 2023/);
    /* the teaser only: never the buyer, his notes or a contact */
    for (const x of [/شركة المشتري/, /سالم/, /buyer@/, /5512/, /مصمت/]) assert.doesNotMatch(t.text + t.html + t.subject, x);
    assert.match(t.text, /register\.html#basic/); assert.match(t.headers["List-Unsubscribe"], /t=teaser/);
    /* one per request */
    r = await routeRequest(env, a.ref, { contacts: OFF, invite: INV }); assert.equal(r.directory, 0); assert.equal(n.to("testbricksfactory@gmail.com").length, 1);
    /* the stop link blocks it */
    const url = new URL(await stopUrl(env, "teaser", "testbricksfactory@gmail.com"));
    assert.equal((await handleMail(new Request(ORIGIN + url.pathname + url.search), env)).status, 200);
    await env.DB.prepare("DELETE FROM rfq_routes").run();
    r = await routeRequest(env, a.ref, { contacts: [], invite: INV, nowMs: Date.now() + 864e5 }); assert.equal(n.to("testbricksfactory@gmail.com").length, 1, "a stopped address never gets another one");
    /* the daily cap and the switch */
    const env2 = envOf({ RESEND_API_KEY: "re_test_dummy", TEASER_DAILY_CAP: "0" });
    const b = await rfq(env2, BUYER); await env2.DB.prepare("DELETE FROM rfq_routes").run();
    r = await routeRequest(env2, b.ref, { contacts: [], invite: INV }); assert.equal(r.directory, 0); assert.equal(r.capped, 1);
    const env3 = envOf({ RESEND_API_KEY: "re_test_dummy", RFQ_TEASER: "off" });
    const c = await rfq(env3, BUYER); await env3.DB.prepare("DELETE FROM rfq_routes").run();
    r = await routeRequest(env3, c.ref, { contacts: [], invite: INV }); assert.equal(r.directory, 0);
    /* the address of a registered member is never invited */
    const env4 = envOf({ RESEND_API_KEY: "re_test_dummy" });
    await activatePlan(env4, "testbricksfactory@gmail.com", "basic", "2099-01-01T00:00:00.000Z");
    const d = await rfq(env4, BUYER); await env4.DB.prepare("DELETE FROM rfq_routes WHERE member_id = ''").run();
    const before = n.mail.length;
    r = await routeRequest(env4, d.ref, { contacts: [], invite: INV, directory: true });
    assert.equal(r.directory, 0);
    assert.ok(n.mail.slice(before).every(m => !/الدليل الصناعي 2023/.test(m.text)), "a member gets a member's e-mail, never the invitation");
  } finally { n.restore(); }
});

test("the reminder to an invite-only mailbox says the same", () => {
  const q = { ref: "MKW-2026-000001", product: "طابوق أسمنتي", sector: "الأسمنت", governorate: "JAH", deadline: "2099-12-15", items: [] };
  const rem = teaserMessage(q, { company: "مصنع", invite_only: true }, "", false, true);
  assert.match(rem.text, /تذكير واحد بهذا الطلب على البريد المسجّل في الدليل الصناعي 2023 الصادر عن الهيئة العامة للصناعة، ولا يتكرر\./);
  assert.match(rem.text, /one reminder of this request to the e-mail registered in the Industrial Directory 2023 issued by the Public Authority for Industry; it is not repeated\./);
  const off = teaserMessage(q, { company: "مصنع" }, "", false, true);
  assert.match(off.text, /تذكير واحد بهذا الطلب إلى البريد الرسمي المنشور لشركتكم، ولا يتكرر\./);
});
