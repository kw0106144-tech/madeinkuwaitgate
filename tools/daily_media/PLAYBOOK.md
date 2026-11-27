# «التحديث اليومي» — the daily content update of madeinuaegate.ae

Every day a scheduled Claude session adds the NEW real items of the last days to the site, then pushes to `main`
(`deploy-site` publishes it). Seven kinds of content:

| Kind | File the merge script writes | Shown on |
|---|---|---|
| Industry news | `data/real.js` → `REAL.news` | `/news/`, home page, Sheikha / Sultan search |
| Procurement news (contract awards) | `data/real.js` → `REAL.awards` (and news items with category «مشتريات») | `/winners/`, `/news/` |
| Project news (new projects with their latest news) | `data/projects.js` → `MIG.PROJECTS_REAL` | `/projects/`, `/project-news/` |
| Exhibitions & events in the UAE | `data/real.js` → `REAL.events` | `/events/`, `/event.html#evN` |
| Videos | `data/videos.js` → `MIGVIDS` (+ `img/yt/<id>.jpg`) | `/videos/` |
| Tenders & RFQs open now (this country) | `data/real.js` → `REAL.tenders` | `/tenders/`, `/rfqs/`, home «المرصد الصناعي» (tenders by region, open opportunities by sector), Fatima / Faisal search |
| International tenders (GCC, Arab, Africa, Asia, Europe) | `data/real.js` → `REAL.tenders_intl` | `/tenders/` (markets), home counters |

## The rules (owner's decisions — never break them)
1. **Only real, verified items.** Open every article / page yourself (curl or WebFetch) and take the date and every number from
   it. Never invent, never "sample", never guess a date. Can't verify → drop it.
2. Every item keeps its **source URL**. Never a phone number or a personal e-mail in any text.
3. **No duplicates**: the merge script drops a URL or title already in the data; also do not add a second article about a story
   already covered (read the latest items first).
4. Arabic is Modern Standard Arabic; every Arabic text gets a faithful English twin (`*_en` fields). The script writes the English
   into `data/i18n-en.js` (numbers become `{n}`).
5. Nothing political or unrelated to industry, trade, energy, construction, procurement and the industrial economy of the UAE.
6. Never touch anything else (legal text, prices, plans, Sheikha / Sultan, the site code).

## Steps
1. `cd` to the repository root (`kw0106144-tech/madeinuaegate`), `git pull --ff-only origin main`.
2. Read what is there: the newest 30 `REAL.news`, the newest 15 `REAL.awards`, all `MIG.PROJECTS_REAL` names, all `REAL.events`
   (name_en + start_date), all `MIGVIDS` ids. Note today's UAE date.
3. Research (WebSearch + open each page). Targets per day — fewer is fine, **zero is fine** when nothing new is real:
   - **news** (up to 15): UAE manufacturing, industrial investment, MoIAT / Operation 300bn / ICV, industrial and free zones,
     exports and non-oil trade, energy industry, construction materials, food manufacturing; published in the last 3 days.
     Sources that work: albayan.ae, emaratalyoum.com, gulfnews.com, khaleejtimes.com, thenationalnews.com, zawya.com,
     mediaoffice.ae, mediaoffice.abudhabi. Procurement / tender news can use category «مشتريات».
   - **awards** (up to 8): contract awards in the UAE (who won, who awarded, value in AED million when published), last 7 days.
   - **projects** (up to 6): newly announced or newly awarded UAE projects (construction, infrastructure, industrial, energy,
     health, education, hospitality), last 7 days, each with one news line.
   - **events** (up to 5): UAE industrial exhibitions / conferences whose next edition's dates are now published on the official
     site or venue calendar (dwtc.com, adnec.ae, expo-centre.ae). Start date after today.
   - **tenders** (up to 25 a day): tenders, RFQs and RFPs of the UAE that are OPEN today (closing date after today), published in the
     last 10 days, for goods, equipment, materials, supply & installation (what factories and suppliers can bid on; skip pure
     consultancy, cleaning, catering-only and staffing). Sources: the official portals already used in the data: the federal Digital Procurement Platform (mof.gov.ae / procurement.gov.ae), Abu Dhabi ADGPG (ADERP), Dubai eSupply, DEWA Supplier Portal (open tenders, RFx, local purchase RFQs), Etihad Water & Electricity (SAP Ariba), Ajman DoF Tawreed, Sharjah entities (uhs.ae …), UAEU, Etihad ESCO. Open the notice yourself; ref, entity, publish and closing
     dates come from it. These keep the home page's «المرصد الصناعي» and «الفرص المفتوحة الآن» counters alive: without new tenders
     the open count falls every day as deadlines pass.
   - **international tenders** (up to 10 a day): open tenders for goods in the GCC, Arab countries, Africa, Asia and Europe from
     official notices (World Bank, AfDB, UNGM, national e-procurement portals), closing date after today.
   - **videos** (up to 8): YouTube videos from official / reputable channels about UAE industry, last 14 days. Verify each with
     `curl -s "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<ID>&format=json"` (must be 200), title and
     channel from oEmbed, upload date from the watch page.
4. Write the verified items as JSON arrays in a NEW scratch directory (outside the repo), file names and fields exactly:
   - `new-news.json`: `title_ar, summary_ar, title_en, summary_en, source_name (Arabic outlet name as in the data, e.g.
     «صحيفة البيان», «جلف نيوز», «خليج تايمز», «ذا ناشيونال», «الإمارات اليوم», «زاوية»), date (YYYY-MM-DD), category_ar
     (استثمار|صناعة|صادرات|طاقة|معارض|شؤون حكومية|تقنية|اقتصاد|مشتريات), region_code (AUH DXB SHJ AJM UAQ RAK FUJ or ""), url,
     image_source_url`
   - `new-awards.json`: `title_ar, title_en, winner_ar, winner_en, awarding_entity_ar, awarding_entity_en, value_aed_million
     (number or null), region_code, city (Arabic), date, source_url`
   - `new-projects.json`: `name_ar, name_en, region_code, city, city_en, sector_ar (سكني|تجاري|بنية تحتية|صناعي|صحي|تعليمي|ضيافة
     وسياحة|طاقة ومرافق — use the values of MIG.SECTORS in data/projects.js), stage (0 التخطيط … 6, as MIG.STAGES), value_aed_million
     (number or null), owner_ar/en, contractor_ar/en, consultant_ar/en ("" when not published), start, end, update_date,
     update_ar, update_en, source_url`
   - `new-events.json`: `id (kebab-slug-year), name_ar, name_en, start_date, end_date, city, city_en, region_code, venue, venue_en,
     organizer, sector_ar, sector_en, url, about_ar, about_en, agenda_ar[], agenda_en[], source_url, image_source_url`
   - `new-tenders.json`: `ref (the notice number), kind (gov|semi-gov|private), title_ar, title_en, title_original (as published),
     entity_ar, entity_en, region_code (AUH DXB SHJ AJM UAQ RAK FUJ or null), city, city_en, sector_ar, sector_en (short, like the existing
     sector_ar values), publish_date, closing_date (YYYY-MM-DD), procurement_type (as published, e.g. «Open tender», «RFQ»),
     estimated_value_aed (number in AED or null — never a guess), source_url (the portal / list page), detail_url (the notice itself), via (where you
     found it)`
   - `new-tenders-intl.json`: `ref, market (gulf|arab|africa|asia|europe|world), country_ar, country_en, city, kind, title_ar, title_en,
     entity_ar, entity_en, sector_ar, sector_en, publish_date, closing_date, estimated_value (number or null), currency, source_name,
     source_url`
   - `new-videos.json`: `id, title_original, title_ar, title_en, channel, date, duration (MM:SS), category_ar (تقارير اقتصادية|مؤتمرات
     وفعاليات|مصانع وجولات|تقنية وصناعة متقدمة|استثمار وتصدير|لقاءات صناعية), emirate`
5. `python3 -I tools/daily_media/merge.py . <scratch dir>` — it prints what it added and what it dropped (and why).
6. Checks (all must pass): `node --check data/real.js data/projects.js data/videos.js data/i18n-en.js`;
   `node --test functions/_tests/*.test.mjs`; `bash deploy/build.sh <new empty dir>` ends with `check: OK`.
7. Nothing added → stop, commit nothing. Otherwise `git add data img/yt && git commit` with a message like
   «Daily update: N news, N awards, N projects, N events, N videos, N tenders» and `git push origin main`.
8. Wait for the `deploy-site` run of that commit to succeed (`gh api "repos/kw0106144-tech/madeinuaegate/actions/runs?head_sha=<sha>"`).
   Then open https://madeinuaegate.ae/news/ and the same with `?lang=en` (Playwright): the newest item is there and the English
   page shows no Arabic line except the «العربية» button. If an English line shows Arabic, add its pair to `data/i18n-en.js`
   (load / dump the JSON after `window.I18N_EN=`) and push again.
9. Final report: what was added (counts + titles) and what was dropped.
