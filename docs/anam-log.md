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
