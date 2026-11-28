-- «مبارك» (Mubarak), the business-development advisor of the partner / strategic members (functions/_lib/mubarak*.js).
-- Applied on every deploy like the other schema files: additive and idempotent only (CREATE … IF NOT EXISTS). Never DROP / DELETE /
-- UPDATE / ALTER here; a column added later goes in a new file. Member data: nothing here is public.

-- the member's company profile as he TOLD Mubarak in the call (mubarak_save_profile) or typed it himself: products, specs, capacity,
-- target markets, certifications, export experience, notes. Mubarak's saves only add (lists grow, a text he saves replaces that text).
CREATE TABLE IF NOT EXISTS member_profiles (
  member_id    TEXT PRIMARY KEY,               -- members.id
  profile_json TEXT NOT NULL DEFAULT '{}',
  source       TEXT NOT NULL DEFAULT '',        -- mubarak | member (who wrote it last)
  created_at   TEXT NOT NULL,
  updated_at   TEXT NOT NULL                   -- also the row's version (optimistic write)
);

-- an e-mail Mubarak drafted on the call screen (mubarak_draft_email): only the SHA-256 of the exact recipient + subject + body and the
-- recipient; the text itself stays in the member's browser until it is sent
CREATE TABLE IF NOT EXISTS mubarak_drafts (
  id          TEXT PRIMARY KEY,                -- random 16
  member_id   TEXT NOT NULL,
  hash        TEXT NOT NULL,                   -- sha256 of "to\nsubject\nbody" (functions/_lib/mubarak-mail.js mailHash)
  to_addr     TEXT NOT NULL DEFAULT '',
  created_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS mubarak_drafts_member ON mubarak_drafts(member_id, created_at);

-- the member's own approval of ONE exact draft: his click on «أرسل» or his own words after the draft was shown. A send to anybody
-- but himself must carry an unused approval of the same member whose hash matches what is sent, created after that draft, ≤ 30 min old
CREATE TABLE IF NOT EXISTS mubarak_approvals (
  id          TEXT PRIMARY KEY,                -- random 16
  member_id   TEXT NOT NULL,
  draft_id    TEXT NOT NULL,
  hash        TEXT NOT NULL,
  via         TEXT NOT NULL DEFAULT '',        -- click | phrase
  phrase      TEXT NOT NULL DEFAULT '',        -- the member's words that approved it (≤ 120 characters), when via = phrase
  ip_hash     TEXT NOT NULL DEFAULT '',
  created_at  TEXT NOT NULL,
  used_at     TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS mubarak_approvals_member ON mubarak_approvals(member_id, created_at);

-- every send attempt that reached the provider (10 a day per member, Asia/Kuwait calendar day)
CREATE TABLE IF NOT EXISTS mubarak_sends (
  id           TEXT PRIMARY KEY,               -- random 16
  member_id    TEXT NOT NULL,
  approval_id  TEXT NOT NULL DEFAULT '',       -- '' = a copy to the member himself
  to_addr      TEXT NOT NULL,
  hash         TEXT NOT NULL,
  day          TEXT NOT NULL,                  -- YYYY-MM-DD in Kuwait
  status       TEXT NOT NULL,                  -- sent | failed
  provider_id  TEXT NOT NULL DEFAULT '',
  error        TEXT NOT NULL DEFAULT '',
  created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS mubarak_sends_day ON mubarak_sends(member_id, day);
