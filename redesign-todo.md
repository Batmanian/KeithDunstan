# Keith Dunstan Archive — 2026 Redesign TODO

This implementation checklist should be read alongside [`2026-redesign.md`](./2026-redesign.md), which defines the design, information architecture, editorial and technical principles for the redesign.

Work should proceed in the order below unless a dependency requires otherwise.

> **Note — entity classification needs manual review.** The heuristic classification in `scripts/classify-entities.js` has produced many errors across all entity types. Many topics are in the wrong category and will need to be corrected by hand in `src/_data/topics.md` before the entity pages are reliable enough to publish prominently.

---

## 1. Build the new topic hierarchy and curated themes

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Information architecture**, **Curated themes**, **Index and browse pages**

### Entity classification

- [x] Audit the existing 3,000+ topic/tag records. *(4,073 unique tags across 950 articles; 1,811 in `topics.md`)*
- [x] Define an entity-type field or mapping system for:
  - [x] People
  - [x] Places
  - [x] Organisations
  - [x] Events
  - [x] Publications
  - [x] Subjects
- [x] Decide whether entity type belongs in existing front matter/tag data or a separate generated index. *(`entity_type` field added to `topics.md` entries — same file as descriptions; `generate-topics.js` updated to preserve it; `classify-entities.js` populates it via heuristics)*
- [x] Preserve all existing granular topic pages wherever practical. *(no existing topic URLs or pages changed)*
- [x] Preserve granular topics for SEO, scholarly use and precise search.
- [x] Create entity index pages for:
  - [x] People — `/people/`
  - [x] Places — `/places/`
  - [x] Organisations — `/organisations/`
  - [x] Events — `/events/`
  - [x] Publications — `/publications/`
  - [x] Subjects — `/subjects/`
- [x] Add counts where useful, e.g. number of articles/books associated with each entity. *(article counts shown on all entity pages)*
- [x] Add alphabetical browse and/or search-within-index where the index is large. *(letter-jump nav on all entity pages)*
- [x] Ensure entity pages cross-link back to relevant articles, books and themes. *(entity pages link to topic pages; topic pages link to articles)*
- [x] Remove **Topics** as a primary top-level navigation item.
- [x] Retain **Topics** under **Explore**. *(**Explore** dropdown added to navbar: People, Places, Organisations, Events, Publications, Subjects, All Topics)*
- [x] Add redirects for any topic/index URLs that change. *(no existing URLs changed; new entity pages are at new URLs — no redirects required)*

> **Note:** First-pass heuristic classification in `topics.md` will have some errors (e.g. named venues without "Oval/Ground" in the disqualifier list landing in People; schools named without "School" landing in Subjects). Correct individual entries manually in `topics.md`, or extend the rules in `scripts/classify-entities.js` and re-run `npm run classify-entities`.

### Curated themes

Create the initial thematic layer:

- [x] Melbourne — `/themes/melbourne/`
- [x] Australian character — `/themes/australian-character/`
- [x] Politics & power — `/themes/politics-and-power/`
- [x] Food & drink — `/themes/food-and-drink/`
- [x] Cities & suburbs — `/themes/cities-and-suburbs/`
- [x] Architecture & planning — `/themes/architecture-and-planning/`
- [x] Media & journalism — `/themes/media-and-journalism/`
- [x] Social change — `/themes/social-change/`
- [x] Travel — `/themes/travel/`
- [x] Wine — `/themes/wine/`
- [x] Institutions — `/themes/institutions/`
- [x] Technology & progress — `/themes/technology-and-progress/`

For each theme:

- [x] write a short editorial introduction *(prose body in each `src/themes/*.md` file)*
- [x] identify representative articles *(3–4 curated featured articles per theme, URLs verified)*
- [x] identify related books *(from `books.json`; rendered via `findBook` filter)*
- [x] identify important people *(linked to topic pages)*
- [x] identify important places *(linked to topic pages)*
- [x] identify related publications *(linked to topic pages)*
- [x] identify relevant granular topics *(`related_topics` array in front matter)*
- [x] expose relevant decades where useful *(`decades` array in front matter)*
- [x] create a stable theme URL *(explicit `permalink` in each file)*
- [x] ensure the page can later accommodate a chronological digest *(theme layout structured for future digest section)*

Theme infrastructure:

- [x] `src/themes/themes.json` — sets layout and `theme` collection tag for all theme files
- [x] `src/_includes/layouts/theme.njk` — theme page layout rendering all structured data
- [x] `src/themes.njk` — `/themes/` index page (12 cards, alphabetical)
- [x] **Themes** added to **Explore** dropdown at top of navbar
- [x] `findBook` filter added to `.eleventy.js`
- [x] "theme" excluded from `tagList` collection and tag page pagination

---

## 2. Convert article pages into archival edition pages

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Article pages as edition pages**, **Editorial authority and archive documentation**

- [x] Redesign the article template around an archival edition model. *(`postcontent.njk` rewritten)*
- [x] Keep the article text visually dominant. *(article body rendered full-width; metadata/apparatus kept secondary)*
- [x] Add publication context at the top of each article. *(publication name + column shown in archival header)*
- [x] Display publication date prominently. *(bold `<time>` element in article header)*
- [x] Display column/series name where known. *(`column` front matter field rendered when present)*
- [x] Display contextual synopsis/introduction where available. *(`summary` rendered as lead quote block)*

### Add an "About this item" apparatus

Support fields for:

- [x] **Author** — Keith Dunstan
- [x] **First published** *(derived from `categories[0]` or URL slug + `page.date`)*
- [x] **Column** *(`column` front matter, rendered when present)*
- [x] **Source** *(`source` front matter, rendered when present)*
- [x] **Transcription** — Keith Dunstan Archive
- [x] **Last checked** *(derived from `gitLastUpdated` filter on `page.inputPath`)*
- [x] **Permanent URL** *(`metadata.url + page.url`)*
- [x] **Rights** — Literary Estate of Keith Dunstan
- [x] **Cite this item** *(auto-generated plain-text citation with copy button)*
- [x] Create a mailto 'report and error or issue on this page' with autocompleted subject line for email *(`metadata.contact` mailto with subject + body pre-filled)*

Implementation:

- [x] identify which fields already exist in front matter
- [x] add missing structured fields *(`column`, `source` optional; `contact` added to `metadata.json`)*
- [x] generate metadata automatically in templates *(`article-about.njk` snippet)*
- [x] avoid duplicating manually entered metadata *(all fields derived; none entered twice)*
- [x] define handling for unknown or uncertain metadata *(`column`/`source` only shown when present; publication falls back to URL slug)*

### Subjects

- [x] Add a **Subjects** section to edition pages. *(`blogsidebar-single.njk` upgraded)*
- [x] Display linked people, places, organisations, events, publications and subjects. *(`groupTagsByEntityType` filter groups tags into labelled entity sections)*
- [x] Ensure links resolve to the new entity/index structure. *(links go to `/topic/<slug>/` pages; entity sections use same structure)*

### Continue exploring

Build contextual onward navigation.

Prioritise:

- [x] same theme *(related themes shown in sidebar via `findRelatedThemes` filter)*
- [ ] same topic in another decade
- [ ] same place in another decade
- [ ] same publication
- [ ] same column
- [ ] related person
- [ ] related book
- [ ] adjacent item in a chronology

Avoid generic "related posts" where stronger archive relationships exist.

### Citation

- [x] Add **Cite this item**. *(`article-about.njk`)*
- [x] Generate a plain-text citation containing:
  - [x] Keith Dunstan
  - [x] article title
  - [x] original publication
  - [x] original publication date
  - [x] Keith Dunstan Archive
  - [x] permanent URL
- [ ] Consider access date as an optional field.
- [x] Ensure citation data is derived from structured metadata.

### Authority

- [x] Add the statement **Published by the Keith Dunstan Literary Estate** in appropriate site-wide contexts. *(`footer.njk` updated)*
- [x] Ensure article pages clearly identify the archive as the transcription/editorial source. *("Transcription: Keith Dunstan Archive" in About this item)*
- [x] Review footer/site chrome for consistent Literary Estate attribution. *(footer strengthened)

---

## 3. Improve typography and long-form readability

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Readability**, **Visual system**

Update the typography style guide and site CSS.

### Reading pages

Target:

- [x] desktop body copy between **19–21px** *(1.1875rem = 19px)*
- [ ] reading measure around **68–74 characters** *(col-md-7 column may already be within range — verify visually)*
- [x] line height between **1.55–1.7** *(1.65)*
- [x] serif body typeface *(Lora — `src/scss/theme.scss`, `_variables-theme.scss`)*
- [x] sans-serif metadata/navigation/interface typeface *(Inter unchanged; serif scoped to `.article-post` only)*
- [x] dark charcoal text instead of pure black *(`$body-color: #1e1c1a`)*
- [x] slightly warm background *(`$body-bg: #faf8f5`; `.bg-light` warm-tinted to `#f4f2ef`)*
- [x] strong italics *(Lora ships with true italic; `font-weight: 600` for bold runs)*
- [ ] proper curly quotation marks and apostrophes *(content-level — requires preprocessing or Nunjucks smartypants)*
- [ ] proper en/em dashes *(content-level)*
- [x] visible but controlled paragraph spacing *(1.2em within `.article-body`)*
- [x] no permanent sidebar compressing the article column *(col-md-7 layout unchanged)*

### Responsive reading

- [ ] test reading width on mobile
- [ ] test line-height on mobile
- [ ] ensure headings wrap cleanly
- [ ] prevent metadata blocks from overwhelming the article header
- [ ] test very long titles
- [ ] test articles with images, blockquotes and lists

### Style guide

- [ ] document headline scale
- [ ] document article body scale
- [ ] document metadata scale
- [ ] document label/button scale
- [ ] document spacing rhythm
- [ ] document link styles
- [ ] document blockquote treatment
- [ ] document publication/date treatment

---

## 4. Update the primary navigation

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Navigation**

Implement:

### Read

- [ ] Books
- [ ] Articles
- [ ] Publications
- [ ] Latest additions

### Explore

- [ ] Themes
- [ ] People
- [ ] Places
- [ ] Timeline
- [ ] Topics

### Keith

- [ ] Biography
- [ ] Career
- [ ] Bibliography
- [ ] Legacy

### About the archive

- [ ] About
- [ ] Editorial principles
- [ ] Rights & reuse
- [ ] Contact

### Search

- [ ] make Search prominent in desktop navigation
- [ ] make Search equally accessible on mobile

### Migration

- [ ] map current navigation items to the new structure
- [ ] retain existing URLs where there is no benefit in changing them
- [ ] create permanent redirects for changed URLs
- [ ] test all redirects
- [ ] verify canonical URLs
- [ ] update sitemap/navigation metadata

---

## 5. Establish the new visual system

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Visual system**

Direction:

> Contemporary Australian newspaper modernism + cultural atlas

- [ ] replace generic Eleventy-theme visual conventions
- [ ] define editorial serif
- [ ] define interface sans serif
- [ ] define headline hierarchy
- [ ] define warm page background
- [ ] define dark charcoal text colour
- [ ] define restrained accent colour
- [ ] define rule/border system
- [ ] define metadata treatment
- [ ] define publication/date treatment
- [ ] define card/list treatment
- [ ] define image/caption treatment
- [ ] define grid and page-width system

Avoid:

- [ ] sepia nostalgia
- [ ] faux paper textures
- [ ] typewriter fonts
- [ ] torn-paper effects
- [ ] decorative newspaper pastiche
- [ ] excessive cards on reading pages

---

## 6. Build stronger browse/index pages

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Index and browse pages**

Create or improve:

- [ ] Themes
- [ ] People
- [ ] Places
- [ ] Organisations
- [ ] Events
- [ ] Publications
- [ ] Subjects
- [ ] Timeline
- [ ] Topics
- [ ] Books
- [ ] Articles
- [ ] Latest additions

For large indexes:

- [ ] alphabetical navigation
- [ ] search within index
- [ ] article/item counts
- [ ] featured or most-covered entries
- [ ] decade filtering where relevant
- [ ] avoid undifferentiated tag clouds

---

## 7. Improve search and discovery

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Search and discovery**

- [ ] review current static search implementation
- [ ] investigate Pagefind or equivalent static-search tooling
- [ ] index article full text
- [ ] index metadata
- [ ] add publication filter
- [ ] add date/decade filter
- [ ] add content-type filter
- [ ] add theme filter
- [ ] add entity-type filter
- [ ] retain granular-topic searching
- [ ] support relevance sort
- [ ] support chronological sort
- [ ] expose useful metadata in search results
- [ ] show matched excerpts
- [ ] test search across spelling variants and historic terms

---

## 8. Build archive authority pages and policies

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Editorial authority and archive documentation**

### About

- [ ] explain purpose and scope
- [ ] explain who maintains/publishes the archive
- [ ] explain relationship to the Keith Dunstan Literary Estate
- [ ] describe current digitisation/publication status

### Editorial principles

- [ ] transcription policy
- [ ] spelling and punctuation policy
- [ ] OCR correction policy
- [ ] treatment of editorial additions
- [ ] contextual-introduction policy
- [ ] tagging/indexing principles
- [ ] dating conventions
- [ ] uncertain metadata conventions
- [ ] corrections policy

### Rights & reuse

- [ ] literary copyright statement
- [ ] estate rights statement
- [ ] quotation/reuse guidance
- [ ] permissions contact/process
- [ ] distinguish literary rights from third-party image rights where necessary

### Citation

- [ ] article citation guidance
- [ ] book citation guidance
- [ ] topic/entity page citation guidance
- [ ] archive-level citation guidance

---

## 9. Technical and accessibility cleanup

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Technical principles**, **Accessibility**

### Technical

- [ ] keep Eleventy unless a specific limitation justifies migration
- [ ] move repeated archival data into structured front matter/data files
- [ ] use reusable templates
- [ ] use computed metadata where possible
- [ ] generate indexes automatically
- [ ] maintain durable URLs
- [ ] add/verify canonical URLs
- [ ] review sitemap coverage
- [ ] review schema.org metadata
- [ ] review Open Graph metadata
- [ ] minimise client-side JavaScript
- [ ] test Core Web Vitals

### Accessibility

- [ ] review contrast
- [ ] review keyboard navigation
- [ ] add visible focus states
- [ ] verify semantic heading hierarchy
- [ ] review link text
- [ ] verify scalable typography
- [ ] review image alt text
- [ ] ensure decorative images are ignored by assistive technology
- [ ] label search/filter controls
- [ ] ensure colour is not the only information carrier
- [ ] respect reduced-motion preferences

---

## 10. Audit and implement redirects

Reference: [`2026-redesign.md`](./2026-redesign.md) → **URL and redirect policy**

- [ ] inventory existing public URLs
- [ ] identify URLs affected by the new IA
- [ ] prefer retaining article URLs
- [ ] prefer retaining topic URLs
- [ ] create redirect map for moved pages
- [ ] use permanent redirects
- [ ] test old inbound links
- [ ] test indexed URLs
- [ ] test existing citation URLs
- [ ] document redirect rules in the repository
- [ ] run a broken-link crawl before launch

---

## 11. Move biography beneath the Keith section and separately explore the "Post-War Australia" framing

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Biography and archive framing**

This is intentionally the **second-last major redesign action**.

### Structural change

- [ ] move Biography to **Keith → Biography**
- [x] remove brief "Who was Keith Dunstan?" bio section from homepage
- [ ] ensure the homepage no longer functions primarily as a biography
- [ ] create redirects if the biography URL changes

### Separate editorial project

Do not settle this framing incidentally during template work.

Explore:

- [ ] whether **Post-War Australia** should become the principal framing of the archive
- [ ] the appropriate historical date range
- [ ] how Melbourne sits within the broader Australian frame
- [ ] how to describe Keith as journalist, humourist and social commentator
- [ ] what the homepage should say to readers who have never heard of Keith
- [ ] whether "literary archive", "journalistic archive", "cultural archive" or "digital edition" is the strongest descriptor
- [ ] what claims about Keith's significance can be made and evidenced

Deliverable:

- [ ] separate homepage/framing brief before changing the archive's principal proposition

---

## 12. Build chronological digests for deep topics

Reference: [`2026-redesign.md`](./2026-redesign.md) → **Chronological topic digests**

This is intentionally the **final action item**, after the structural redesign is stable.

### Selection criteria

- [ ] identify topics with **10+ articles**
- [ ] prioritise topics spanning multiple years or decades
- [ ] prioritise topics where Keith's changing perspective reveals broader cultural change

Initial candidates:

- [ ] Collins Street
- [ ] Toorak
- [ ] Australian Rules football
- [ ] Wine

### Digest design

For each selected topic:

- [ ] create a short editorial introduction
- [ ] organise coverage chronologically
- [ ] group by decade where useful
- [ ] write short decade-level summaries
- [ ] link representative articles
- [ ] expose related people
- [ ] expose related places
- [ ] expose related institutions
- [ ] expose related themes
- [ ] expose related granular topics
- [ ] show the overall date span and item count

### Purpose

The digest should show how Keith returned to a subject over time and convert deep topical coverage into readable cultural history.

It should not be only an automatically generated article list.

---

## 13. Transcribe remaining article scans

The following publications have scan images in `src/trove-scans/` but no transcriptions. All are Keith Dunstan articles confirmed from the folder structure and dates.

### The Advertiser (1950–1953) — 14 articles ✓ transcribed

Early foreign-correspondence pieces filed from North America and the UK. All Keith's.

- [x] `1950-09-30-canada-is-tourist-conscious`
- [x] `1952-02-02-americans-dont-use-their-legs`
- [x] `1952-03-29-parkomats-for-parking-problems`
- [x] `1952-11-26-its-to-be-englands-best-christmas-since-1939-london-nov-25`
- [x] `1953-01-27-new-abadans-on-british-oilfields-london-jan-26` *(OCR truncated — article text ends abruptly)*
- [x] `1953-02-04-aftermath-in-three-flood-areas-london-feb-3`
- [x] `1953-02-10-why-not-a-fivedayold-sandwich`
- [x] `1953-02-16-first-australian-to-be-honored-in-st-pauls`
- [x] `1953-02-28-hell-put-the-color-and-magic-into-the-coronation-route-a-minister-with`
- [x] `1953-03-02-memorial-for-lost-airmen`
- [x] `1953-03-19-boom-is-ending-on-the-clyde`
- ~~`1953-03-21-points-from-letters-eve-bank`~~ — **not a Keith article**: a 'Points from Letters' readers' letters section; one letter mentions Keith's Glasgow article. Excluded from archive.
- [x] `1953-03-24-where-the-lazy-man-is-best-soldier-cairngorm-mountains-inverness`
- [x] `1953-04-04-the-bubble-gum-maestra-scores`
- [x] `1953-11-14-dieting-craze-sweeping-two-countries`

### The Courier-Mail (1951–1953) — ~36 images, multiple articles

Foreign correspondence from the UK, Europe and Australia. All Keith's.

- [ ] OCR and transcribe all articles in `src/trove-scans/the-courier-mail/`

### The Herald (1953) — 33 articles ✓ transcribed

UK foreign correspondence including sports reporting (Ashes 1953) and feature pieces. All Keith's.

- [x] OCR and transcribe all articles in `src/trove-scans/the-herald/`

### The Sun News Pictorial (1946–1953) — 19 articles ✓ transcribed

Early career pieces from Melbourne and foreign correspondence. All Keith's.

- [x] OCR and transcribe all articles in `src/trove-scans/the-sun-news-pictorial/`

### Newcastle Morning Herald (1950–1953) — 88 articles ✓ transcribed

Hollywood film column (1950–mid-1952) then UK foreign correspondence (mid-1952–1953). All Keith's.

- [x] OCR and transcribe all articles in `src/trove-scans/newcastle-morning-herald-and-miners-advocate/`
  - [x] 1950 — 26 articles (Hollywood film column, New York/Hollywood datelines)
  - [x] 1951 — 32 articles (Hollywood film column)
  - [x] 1952 — 26 articles (Hollywood column Jan–Aug, UK correspondence Sep–Dec)
  - [x] 1953 — 4 articles (UK foreign correspondence, London dateline)

### Home Beautiful (1949–1952) — 18 articles ✓ transcribed

Feature articles on architecture and housing filed from North America. Already classified into `trove/output/home-beautiful/transcribed/` (18) and `rejected/` (18); vault fully populated in a prior session.

- [x] Review folders to distinguish Keith's articles from non-article pages
- [x] OCR and transcribe Keith's articles in `src/trove-scans/home-beautiful/`

### Reader's Digest — 10 images (HEIC), 2 editions

Physical book scans in `src/articles/readers-digest/scans/`. HEIC format — convert to JPEG before OCR.

- [x] Identify which edition/article these are
- [x] Convert HEIC to JPEG
- [x] OCR and transcribe
  - [x] Edition 1 (Dec 1974): `1974-12-01-how-to-enjoy-hot-christmases.md`
  - [x] Edition 2 (Oct 1973): `1973/melbourne-v-sydney-the-love-hate-feud.md` (pages photographed sideways — rotated for OCR)

---

# Definition of done

The redesign can be considered substantially complete when:

- [ ] the new entity and theme structure is live
- [ ] article pages function as archival edition pages
- [ ] long-form reading is materially improved
- [ ] the new navigation is live
- [ ] visual design no longer resembles the generic Eleventy theme
- [ ] browse/index pages support genuine exploration
- [ ] search supports meaningful filtering
- [ ] archive authority/editorial policy pages are published
- [ ] redirects have been tested
- [ ] biography has moved beneath the Keith section
- [ ] the separate Post-War Australia framing project has been completed or formally deferred
- [ ] the first chronological topic digest has been published
