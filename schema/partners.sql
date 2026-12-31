-- «شراكات صناعية» — the members' partnership board (functions/_lib/partners.js; owner 2026-12-31: the same board as Made in Egypt Gate on
-- every «Made in» platform). A signed-in member posts that he looks for a partner (an alliance to bid for a tender, idle or needed
-- production capacity, an export agent, an expansion partner); the team publishes it from /admin «شراكات صناعية»; other members ask to join
-- with a message (never contact details); once the poster accepts, the team introduces the two sides by e-mail.
-- partner_settings holds the owner's switch (k = 'on', v = '1' | '0'; a missing row = OFF). Additive and idempotent only
-- (deploy/check_schema.py): the deploy applies it; until then the API answers 503 partners_off.
CREATE TABLE IF NOT EXISTS partner_settings (
  k TEXT PRIMARY KEY,
  v TEXT NOT NULL DEFAULT '',
  updated_at TEXT NOT NULL DEFAULT '',
  updated_by TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS partner_posts (
  id TEXT PRIMARY KEY,
  member_id TEXT NOT NULL,
  kind TEXT NOT NULL,                       -- tender_alliance | capacity_offer | capacity_need | export_agent | expansion
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  needs TEXT NOT NULL DEFAULT '',
  offers TEXT NOT NULL DEFAULT '',
  sector TEXT NOT NULL DEFAULT '',          -- functions/_lib/partners.js SECTORS (the registration form's categories)
  region TEXT NOT NULL DEFAULT '',          -- a governorate code: CAP | HAW | FAR | AHM | JAH | MUB
  tender_ref TEXT NOT NULL DEFAULT '',      -- a tender / RFQ / project page of this site (/opportunity#<id>, /project#<id>), optional
  closing TEXT NOT NULL DEFAULT '',         -- YYYY-MM-DD, optional (a tender's closing day)
  status TEXT NOT NULL DEFAULT 'pending',   -- pending | live | rejected | closed | deleted
  review_note TEXT NOT NULL DEFAULT '',
  reviewed_by TEXT NOT NULL DEFAULT '',
  reviewed_at TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS partner_posts_status ON partner_posts (status, created_at);
CREATE INDEX IF NOT EXISTS partner_posts_member ON partner_posts (member_id, created_at);
CREATE TABLE IF NOT EXISTS partner_requests (
  id TEXT PRIMARY KEY,
  post_id TEXT NOT NULL,
  from_member TEXT NOT NULL,
  message TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'sent',      -- sent | accepted | declined | withdrawn
  created_at TEXT NOT NULL,
  decided_at TEXT NOT NULL DEFAULT '',
  UNIQUE (post_id, from_member)
);
CREATE INDEX IF NOT EXISTS partner_requests_post ON partner_requests (post_id, created_at);
CREATE INDEX IF NOT EXISTS partner_requests_from ON partner_requests (from_member, created_at);
