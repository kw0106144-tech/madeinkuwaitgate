// Test helpers: a Cloudflare D1-compatible adapter over node:sqlite running the real schema/auth.sql, plus a mocked Resend.
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";

const SCHEMA = readFileSync(new URL("../../schema/auth.sql", import.meta.url), "utf8");
const plain = r => (r ? { ...r } : null);
class Stmt {
  constructor(db, sql, args = []) { this.db = db; this.sql = sql; this.args = args; }
  bind(...args) { return new Stmt(this.db, this.sql, args); }
  async first(col) { const r = plain(this.db.prepare(this.sql).get(...this.args)); return r && col ? r[col] : r; }
  async all() { return { success: true, results: this.db.prepare(this.sql).all(...this.args).map(plain), meta: {} }; }
  async run() { const r = this.db.prepare(this.sql).run(...this.args); return { success: true, meta: { changes: Number(r.changes), last_row_id: Number(r.lastInsertRowid) } }; }
  _runSync() { return this.db.prepare(this.sql).run(...this.args); }
}
export class D1 {
  constructor() {
    this.db = new DatabaseSync(":memory:");
    this.db.exec(SCHEMA); this.db.exec(SCHEMA); // applied twice: the file must be idempotent
  }
  prepare(sql) { return new Stmt(this.db, sql); }
  async batch(stmts) { this.db.exec("BEGIN"); try { const out = stmts.map(s => s._runSync()); this.db.exec("COMMIT"); return out.map(() => ({ success: true })); } catch (e) { this.db.exec("ROLLBACK"); throw e; } }
}

export const ORIGIN = "https://madeinuaegate.pages.dev";
export function req(path, { method = "GET", body, token, headers = {}, ip = "203.0.113.7" } = {}) {
  const h = { "CF-Connecting-IP": ip, ...headers };
  if (body !== undefined) h["Content-Type"] = "application/json";
  if (token) h.Authorization = "Bearer " + token;
  return new Request(ORIGIN + path, { method, headers: h, body: body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body) });
}
export async function call(handler, env, path, opts) {
  const res = await handler(req(path, opts), env);
  let data = null; try { data = await res.json(); } catch (e) { /* empty */ }
  return { status: res.status, data, headers: res.headers };
}

/* fetch → a fake Resend that records every message (never the network) */
export function mockResend({ status = 200, fail = false } = {}) {
  const sent = [], real = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    if (String(url) !== "https://api.resend.com/emails") throw new Error("unexpected fetch " + url);
    if (fail) throw new Error("network down");
    const body = JSON.parse(init.body);
    sent.push({ headers: init.headers, body });
    return new Response(JSON.stringify(status === 200 ? { id: "re_msg_" + sent.length } : { name: "validation_error", message: "domain not verified" }), { status, headers: { "Content-Type": "application/json" } });
  };
  return { sent, restore() { globalThis.fetch = real; }, code(i = sent.length - 1) { return (/\b(\d{6})\b/.exec(sent[i].body.text) || [])[1]; } };
}
export const env0 = (over = {}) => ({ DB: new D1(), AUTH_SECRET: "test-secret-not-real-0123456789", RESEND_API_KEY: "re_test_dummy_key", ...over });
