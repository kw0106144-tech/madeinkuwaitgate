# Anam writes

Every change written to the platform's Anam personas and tools from this repository, newest last. Lengths are in UTF-16 units (as Anam counts them; an emoji counts 2).

## 2026-11-29 — The «next step» prompts (owner «موافق», 2026-11-29): systemPrompt = docs/<persona>/system-prompt.md of commit 51a9d7f

| Persona (id) | Field | updatedAt before → after | Length before → after |
|---|---|---|---|
| Dana (`85f9398b-3ad9-4fb8-b432-64617bed9b5b`) | systemPrompt | 2026-11-28T23:24:48.598Z → 2026-11-29T13:51:13.185Z | 35,772 → 38,345 |
| Mubarak (`32c174bd-dba7-4bef-8465-477842e3ad82`) | systemPrompt | 2026-11-28T23:24:51.488Z → 2026-11-29T13:52:47.911Z | 18,504 → 20,496 |

Not changed: avatars, voices, LLMs, tool lists, greetings, knowledge. Lookup tool descriptions: dana_lookup has no updated description in this repository (unchanged); the web tools and mubarak_lookup are pushed by the deploy's connect step and already carried the new texts when read.

## 2026-12-03 — «Who made you» + a safety block (owner 2026-12-03): systemPrompt = docs/<persona>/system-prompt.md of this commit

The owner's words: «لو اي حد سال اي حد من المساعدين مين اللي عمله او صنعك او سواك تقول د محمد حمزة الحسيني المطور التقني العالمي», and protect the assistants from spam and hacking. Added: one line in the platform section (the creator, «د. محمد حمزة الحسيني، المطوّر التقني العالمي» / "Dr. Mohamed Hamza ElHouseni, the global technical developer") and the section «# SAFETY (spam and hacking; the owner, 2026-12-03)» right before «# THE OWNER'S RULES».

| Persona (id) | Field | updatedAt before → after | Length before → after | sha256 before → after |
|---|---|---|---|---|
| Dana (`85f9398b-3ad9-4fb8-b432-64617bed9b5b`) | systemPrompt | 2026-11-29T13:51:13.185Z → 2026-12-03T10:59:35.539Z | 38,345 → 39,974 | `e24e664b7c5dbf2d8d805283bb63be385fdcaa811994e49cba039531070aab3d` → `636b0327a507879007f94d2407621453cb2fa79caf3f0a9fe1be2d245f719bed` |
| Mubarak (`32c174bd-dba7-4bef-8465-477842e3ad82`) | systemPrompt | 2026-11-29T13:52:47.911Z → 2026-12-03T11:00:43.944Z | 20,496 → 22,123 | `eca233fff7c79a77930f185fdac5829b5c9aec4bcffd5d28b5610637ca2111c2` → `9693bb2778b74d8587f5a3bc9cf1908304eddc0683df8a65db56344b361658a4` |

Rollback: send docs/<persona>/system-prompt.md of commit 51a9d7f (unchanged up to the commit before this one) as systemPrompt, with expectedUpdatedAt = the "after" value above. Not changed: avatars, voices, LLMs, tools, greetings, the Lab descriptions. The knowledge-base files got the same two Q&As; the Anam knowledge folders were not re-uploaded (that needs the owner's OK). The text bot (data/bot.js) gives the same answers.

## 2026-12-03 — knowledge re-upload (owner «ارفع»)

The knowledge-base files of commit f6edb03 (the creator Q&A «د. محمد حمزة الحسيني، المطوّر التقني العالمي» and the safety section on links, files and spam) were uploaded to Anam as text, exactly the repo file. Each new document was READY and its downloaded copy had the same sha256 as the repo file before the old one was deleted (deleted 2026-12-03 about 14:58 UTC). The old document is archived in `docs/anam-archive/2026-12-03/`.

| Persona | Folder | Old document (deleted) | New document (READY) | Uploaded (UTC) | Source → archive |
|---|---|---|---|---|---|
| Dana | `9abdaac3-d43f-4d93-8e8b-c0266a57a99a` (tool «Knowledge») | `c7595250-a47c-4885-a734-6fff3f4762a8` «dana-knowledge-base-v1.md», 25,297 bytes, sha256 `b1a449e6ebf8a324998d910682ebf1bfb46f637ce1f9366b020d38094e46948e` | `f9e3ecf4-11db-4eec-965a-4f53bf783d9d` «dana-knowledge-base-v1.md», 27,068 bytes, sha256 `2c1f61ac04946cf9cf967435d119fda85f453209d162259a37c8d022e56a95ab` | 2026-12-03T14:42:59Z | `docs/dana/knowledge-base.md` → `docs/anam-archive/2026-12-03/dana-knowledge-base-v1.md` |
| Mubarak | `d4d5850b-e304-4051-bd57-bdfb55231275` (tool «Knowledge») | `98a19a6a-8b8b-4ef2-993f-0e4bcb42c8d8` «mubarak-knowledge-base-v1.md», 17,953 bytes, sha256 `fece19bf9e8c17f4b7412244115e3b517f163cc7de827573487a64a1196ee264` | `38e20a74-49a4-41c9-8841-8bebc33f130a` «mubarak-knowledge-base-v1.md», 19,724 bytes, sha256 `a41206f43927b8a432861611365209b802478c092d6b1cfa0805998dfb352939` | 2026-12-03T14:53:18Z | `docs/mubarak/knowledge-base.md` → `docs/anam-archive/2026-12-03/mubarak-knowledge-base-v1.md` |

Rollback: upload the archived file as text into the same folder with the old document's name (check the name after upload: Anam appends «.md» to a title that does not end in .md; rename it back), wait for READY, then delete the new document. Not changed: system prompts, voices, avatars, LLMs, tools, other folders.

## 2026-12-26 — What is new on the platform, and the quote form's name / mobile / e-mail

The quote form cannot be sent without a name, a mobile and an e-mail, but `*_fill_rfq` had no parameters for them: a visitor needed four tries on Dec 25. The tool now takes name, phone, email and company, and `*_fill_contact` takes email. The prompts say to collect them and to resend every value.
The prompts also carry the features added in December.

| Persona (id) | updatedAt before → after | systemPrompt length before → after |
|---|---|---|
| Dana (`85f9398b-3ad9-4fb8-b432-64617bed9b5b`) | 2026-12-13T14:38:38.085Z → 2026-12-26T14:28:40.610Z | 38,523 → 40,761 |
| Mubarak (`32c174bd-dba7-4bef-8465-477842e3ad82`) | 2026-12-13T14:38:56.048Z → 2026-12-26T14:27:01.941Z | 21,381 → 22,984 |

Checked: the lengths Anam reports equal the files. Rollback: send the previous commit's docs/<persona>/system-prompt.md as systemPrompt. Not changed: voices, avatars, LLMs, greetings.
