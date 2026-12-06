## Quick Reference

**Project:** Digital archive of Keith Dunstan (1925–2013), Australian journalist and author.  
**Site:** https://keithdunstan.org — built with Eleventy (11ty) + Bootstrap 5 (11straps boilerplate), Gulp, deployed via Netlify from GitHub.

**Content authority:** every book chapter and article is authored in the `vault/` git submodule (an Obsidian vault, `vault/books/[book-slug]/*.md` and `vault/articles/[publication-slug]/*.md`) — **that vault is the source of truth, not `src/`.** `src/books/[book-slug]/*.md` and `src/articles/[publication-slug]/*.md` are symlinks into `vault/`, created by `scripts/link-vault-content.js` (`npm run link:vault`); Eleventy reads them exactly as it would a real file. **Never create or edit a chapter/article `.md` file directly under `src/books/` or `src/articles/`** — edit the file in `vault/` instead (it's the symlink target, so the change is live immediately), or for a brand-new file, add it to `vault/` and then run `npm run link:vault` to create the matching symlink. Directory-level Eleventy config (`books.json`, `articles.json`, per-book `[book-slug].json`) and non-content assets that sit alongside chapters (raw scan `.HEIC`/`.jpg` files, stray images) are **not** part of the vault and stay as real files directly in `src/` — `link:vault` never touches them. Ratbags is the one book whose chapters Eleventy reads as `*.njk` (not `*.md`) even though the vault stores them as `.md` — `link:vault` maps the extension automatically; this is the one hardcoded special case in that script.

**Content lives in:**
- `src/books/[book-slug]/` — book chapters (symlinks into `vault/books/[book-slug]/`)
- `src/articles/[publication-slug]/[YYYY]/` — articles in year subdirectories (symlinks into `vault/articles/[publication-slug]/[YYYY]/`)
- Book intro/index pages sit directly in `src/` (e.g. `src/supporting-a-column.njk`, `src/batman-in-the-bulletin.njk`) — these are Eleventy/publishing pages, not vault content, and are real files

**Article year folders:** Every publication stores articles in year subdirectories — `vault/articles/the-age/1985/*.md`, `vault/articles/bulletin/1964/*.md`, etc. The Eleventy collection globs use `**/*.md` to match recursively. Always create new article files inside the correct year folder; never put them in the publication root.

**Stub articles (incomplete transcriptions):** Stubs created by `scripts/create-age-1986-stubs.py` — and any article file whose `title` is `[Stub — YYYY-MM-DD]` — **must carry `eleventyExcludeFromCollections: true` as the first frontmatter field.** This prevents them from appearing in the timeline, publication pages, tag pages, or the article listing. When finishing a transcription (replacing the stub body and frontmatter with real content), remove `eleventyExcludeFromCollections: true` so the article becomes discoverable. The script already adds this field to new stubs; existing stubs in `vault/articles/the-age/` already have it.

**Article `status` field and review before publishing (from 27 Nov 2026):** every file in `vault/articles/` carries `status: stub | for review | published` directly after `date:`. It is a workflow marker; site visibility is still controlled only by `eleventyExcludeFromCollections`. The archive owner reviews every new transcription against its scan before it goes live, so:
- A **new transcription** is written with `eleventyExcludeFromCollections: true` as the first field **and** `status: for review`, so it is hidden until approved. Never write a new transcription as `published`.
- Move its scan folder (from `src/trove-scans/<pub>/<year>/<stub>/`, or wherever the scan came from) to `vault/articles/<pub>/<year>/scans/<article-file-stem>/`, beside the article. That path is gitignored in the vault repo (public; scans are not cleared for publication), so scans stay local.
- Log anything uncertain (misprints, illegible words, authorship doubts, editorial choices) under the article's entry in `todo.md`'s review list, quoting the exact text.
- Only the owner approves, via `python3 trove/review_articles.py` (http://localhost:5051: scan beside editable markdown). "Approve & publish" sets `status: published` and removes the exclude flag. Don't set `published` yourself unless the owner explicitly says so for that article.
- Stubs carry `status: stub`. `node scripts/set-article-status.js --write` adds a status to any article missing one (stub if hidden/placeholder, otherwise published; pass `--review <files>` for exceptions) with re-parse verification; it never changes visibility.

**todo.md record-keeping — keep in sync with stub/transcription work:** After any session that creates stubs, transcribes articles, or changes the state of outstanding work, update `todo.md` to reflect the new reality — specifically the "Articles by publication" table counts and the relevant publication section. The rule: stubs in the vault are the ground truth (hidden from site, always current), but `todo.md` is the human-readable status that explains *why* each group of stubs is incomplete and *what is needed* to complete them. Both must stay in sync. When updating: correct the live article count in the table row, note the stub count per year, and record the blocker (garbled OCR, truncated scan, needs ProQuest, not yet attempted, etc.) so future sessions know where to start.

**Current collections:**
| Slug | Location | Type | Description |
|------|----------|------|-------------|
| `no-brains-at-all` | `src/books/` | Book | Memoir, 1990 |
| `supporting-a-column` | `src/books/` | Book | Memoir, 1966 |
| `a-day-in-the-life-of-australia` | `src/books/` | Book | Bicentennial history, 1989 |
| `my-life-with-the-demon` | `src/books/` | Book | Memoir, 1994 |
| `ratbags` | `src/books/` | Book | Profiles, 1980 |
| `the-australian-uppercrust-book` | `src/books/` | Book | 1971 (Keith's chapter only) |
| `wowsers` | `src/books/` | Book | 1968 |
| `bulletin` | `src/articles/` | Articles | Written under pseudonym "John Batman" |
| `walkabout-magazine` | `src/articles/` | Articles | Walkabout magazine pieces |
| `the-australian-gourmet` | `src/articles/` | Articles | Gourmet magazine pieces |
| `the-age` | `src/articles/` | Articles | The Age columns (1985 onward, year subfolders) |

**Default layout (`layouts/post.njk`) and collection tag** (`book` or `article`) are set per-collection by `src/books/books.json` and `src/articles/articles.json` — don't repeat them in frontmatter.

**'A Day in the Life of Australia' sidebar context:** Every chapter in this book (except the Introduction) shows a context note at the top of the sidebar: "Commissioned by 'The Age' newspaper to celebrate Australia's bicentennial in 1988, Keith wrote a historical account of Australia's history for each day of the year. This is his column about [title]." This is driven by a `bookContext` field in `src/books/a-day-in-the-life-of-australia/a-day-in-the-life-of-australia.json` and rendered conditionally in `blogsidebar-single.njk`. New chapter files in this directory inherit it automatically; add `excludeBookContext: true` to any front-matter file (like the Introduction) where the phrasing doesn't apply.

**Token budget:** For token-heavy tasks (large subagent fan-outs, bulk transcription/triage runs, big searches), don't spend more than ~75% over a typical session's usage unless the user explicitly directs otherwise. If a task looks like it'll blow past that, pause and check in rather than running it to completion.

**Key constraints:**
- **Check `MISTAKES.md` before starting work in an area** — it's a running log of past failures, their root causes, and the rule that stops each one recurring. If an entry covers the approach being considered, follow its Rule instead of re-deriving it. Log a new entry there (per its own format) whenever something breaks, the user corrects an approach, or a fix takes more than one attempt — entries that recur 4+ times graduate into a rule here in `CLAUDE.md`, per that file's own promotion process.
- **A script that edits existing frontmatter via text manipulation (not a full YAML re-parse/re-serialise) must re-parse the file afterward and assert the untouched fields survive byte-for-byte, refusing to write otherwise — never rely on eyeballing a sample of the diff.** (Graduated at Count 1 per MISTAKES.md's severity rule: `scripts/set-obsidian-tags.js` nearly emptied a file's real `tags:` field on an unusual layout it hadn't been tested against; caught only by a full-site build diff, not by inspection. See `MISTAKES.md`, 2026-09-07.)
- Adding, sourcing or crediting any image: see `src/assets/images/CLAUDE.md` first — it governs rights clearance, sidecar records and credit formatting, and this file's rules do not override it. It's a nested `CLAUDE.md`, so it also loads automatically whenever work touches that directory.
- Do not manually edit `dev/` or `docs/` — both are build output
- Link targets are enforced globally, not per-link: `src/_includes/snippets/footer.njk` runs a script on every page that opens any link to a different hostname in a new tab (`target="_blank" rel="noopener"`) and forces same-hostname links to stay in the current tab. Don't hand-add `target="_blank"` to individual `<a>` tags in templates or content — it's redundant and can drift from the rule. This covers hand-written links in `.njk` templates and markdown-rendered links in content files alike (including the Trove source link appended to every transcribed article), so newly added content gets correct behaviour automatically.
- **Bulletin article titles — no "Around Melbourne:" prefix.** The "Around Melbourne" column header from the physical Bulletin adds no value in the archive. Use only the article's own subtitle as the `title:` field (e.g. `"Black Sunday for the Port Girls"`, not `"Around Melbourne: Black Sunday for the Port Girls"`). Apply this to filenames too — the slug must not include `around-melbourne-` (e.g. `1964-05-09-black-sunday-for-the-port-girls.md`, not `1964-05-09-around-melbourne-black-sunday-for-the-port-girls.md`). The "Around Melbourne" column name may still appear verbatim in the Trove source citation line at the end of each article, since that records the title as printed.
- **Trove source citation format** (every transcribed Bulletin/Walkabout/Gourmet article ends with one, after a `<hr>`): the article title is plain text, not a link — the hyperlink wraps "National Library of Australia's Trove database" instead. Exact template:
  ```
  *Source: {Title as originally published}, {Publication}, {date}. Accessible via the [National Library of Australia's Trove database]({Trove nla.gov.au URL}).*
  ```
  Real example: `*Source: Around Melbourne: Goodbye to the Glaci, The Bulletin, 27 April 1963. Accessible via the [National Library of Australia's Trove database](https://nla.gov.au/nla.obj-701264126).*` Use the `nla.obj-` fulltext URL (from the stub's own Source line, or looked up via the Trove v3 API if no stub exists — see `trove/fetch_batman.py`) — never guess or fabricate a Trove URL.
- Preserve Keith Dunstan's voice exactly; Australian English; single-quote dialogue
- Tags are granular proper nouns only (people, places, organisations)
- **Tags must be listed alphabetically** in every file's frontmatter `tags:` block — sort case-insensitively, ignoring leading articles ("The", "A"). Apply this order when writing new files and when editing existing ones.
- Article files should have 5–15 tags; book chapter files may have empty tags
- Tag spelling must match exactly across every file that uses it — `src/tags.njk` builds one page per tag via `permalink: /topic/{{ tag | slug }}/`, so variants like "Foster's Lager" vs "Fosters Lager", "St Kilda" vs "St. Kilda", or "X & Y" vs "X and Y" slugify to the same URL and crash the Eleventy build with `DuplicatePermalinkOutputError`. Check `src/_data/topics.md` for the canonical spelling before adding a new tag, and reuse it verbatim.
- **Tag every proper noun actually named in the body, not just the piece's ostensible subject — including passing references, jokes and comparisons.** A name dropped mid-joke (e.g. Bob Hawke name-checked in a column that isn't "about" politics, Warwick Capper invoked as a simile for a leaping dog, Captain Cook as a stock line about a rapturous homecoming) is exactly as taggable as the main subject — the test is "is this a real, identifiable person/place/organisation," not "is this piece about them." Before considering a file done: reread the finished body, list every capitalised proper noun in it (people, places, organisations, named works/events/products), and resolve each one — already in `src/_data/topics.md` → tag it; genuinely notable and missing → add an entry in the established voice (see the summary voice guide below) and tag it; too minor/generic to ever get its own topic page (a one-off unnamed extra, a generic job title) → leave untagged, but make that a deliberate call, not an oversight. "Book chapter files may have empty tags" describes the outcome for a chapter that truly contains no taggable proper nouns after this scan — it is not a shortcut past doing the scan.
- Every `.md` file requires `title`, `date`, and `summary` frontmatter
- Article files may also use a `categories` field (e.g. `- The Bulletin`)
- **`summary` must describe what the piece is actually about — never "First published in [Publication], [date]."** That fact already lives in the `date` field and is emitted separately as `article:published_time` in the page's Open Graph metadata (see "Open Graph metadata" below), so repeating it in `summary` wastes the one sentence a reader (or a search result, or a link preview) actually sees. Write one factual, specific sentence naming the actual subject — a person, event, place, or argument — in the same voice as the entries in `src/_data/topics.md`: declarative, concrete, no throat-clearing ("This article discusses...", "A piece about..."). Mention Keith Dunstan's own role only where it's genuinely part of the story (he covered it, he wrote it as a column, he interviewed the subject), not as a reflex closer on every sentence.
  - The voice to match — a genuine entry from `src/_data/topics.md`: `"The six o'clock swill was the mad rush to down as many beers as possible before hotel bars shut at 6pm, a wartime austerity measure that lingered in Victoria until 1966 and which Keith Dunstan remembered as a defining, faintly absurd feature of 1950s Melbourne drinking."` — definitional, specific, a little wry, ties back to Keith only where it's earned.
  - Applied to an article's `summary` (real example, `src/articles/bulletin/batmans-melbourne-this-is-a-fine-state-to-be-in.md`): `A survey of the deteriorating relations between Victoria and New South Wales, arguing Melbourne's case for its rightful place in the international air network via the new Tullamarine airport.`
  - Bad: `First published in the Bulletin Magazine, 1962.` — says nothing about the piece; this exact boilerplate is what `trove/fetch_batman.py`, `fetch_byline.py`, and `fetch_walkabout.py` write into every stub's `summary` field as a placeholder (correctly marked `[Stub — not yet transcribed]`) — **replacing it with a real summary is part of finishing the transcription, not an optional polish pass.** Don't move a file out of `stubs/`/`transcribed/` into `src/articles/` with that placeholder still in place.
  - No em-dashes. Use a comma (or restructure the clause) instead.

**Frontmatter example — article:**
```yaml
---
title: Alas, poor Tivoli, I knew it well.
date: 1967-04-15
summary: A eulogy for Melbourne's Tivoli Theatre on its closure, tracing the rise and fall of the city's vaudeville and variety houses from Harry Rickards to Chico Marx.
categories:
- The Bulletin
tags:
  - Tivoli theatre
  - Melbourne
---
```

**Frontmatter example — book chapter:**
```yaml
---
title: Introduction
date: 1990-11-11
summary: Opens 'No Brains At All' by setting up its central joke — that a working-class Melbourne boyhood produced, by his own account, a journalist of no particular intelligence.
tags:
---
```

**Sub-chapter headings within long chapters:** Use `<h2 id="slug">Heading Text</h2>` HTML inline in the markdown file — never `## markdown headings` or `**bold**` text. The slug is the heading text lowercased with spaces replaced by hyphens and punctuation removed (e.g. `Six O'Clock Closing` → `six-oclock-closing`, `The Evil of Tattersall's` → `the-evil-of-tattersalls`). The jump link TOC is driven by a `sections:` frontmatter field (a YAML list of `{title, anchor}` pairs) which `blogsidebar-single.njk` renders as an "In this chapter" list in the sidebar (desktop and mobile), positioned between the summary and "Related topics". Do not add an inline TOC list to the chapter body. The corresponding book index page (`.njk`) sub-chapter list items should link to these anchors using the pattern `<a href="{{ '/books/[book]/[chapter]/' | url }}#slug">Sub-chapter name</a>`.

**Open Graph metadata:** `src/_includes/snippets/opengraph.njk` (included from every layout via `head.njk`) generates `og:description`/`twitter:description` directly from each page's `summary` frontmatter (falling back to `description`, then to `src/_data/metadata.json`'s sitewide default only when a page has neither). A generic or missing `summary` shows up immediately as a generic link preview — this is the main reason the convention above matters.

---

## Publication listing page design

Each publication has a listing page (`src/[pub-slug].njk`) whose layout tier is determined by article count. As more articles are added, a page may need to be promoted to the next tier. All tiers share the same visual language as the `/books/` page (books-style flat list items).

**Tier 1 — simple titled list (< 20 articles)**
Flat `ol.list-unstyled`. Each `<li>` is `py-3 border-bottom d-flex gap-3 align-items-baseline`:
- Left column: `span.text-muted.small.flex-shrink-0` `style="min-width:7rem"` — `readableDate` (or `article.data.edition` if set, as on Reader's Digest)
- Right column: `div` — `a.fw-semibold.text-decoration-none` for title + `p.text-muted.small.mb-0.mt-1` for summary (if present)

Current Tier 1 pages: the-herald (5), walkabout (17), home-beautiful (18), the-advertiser (14), readers-digest (3), the-sun-news-pictorial (1), the-courier-mail (1)

**Tier 2 — decade-grouped list (20–50 articles)**
Same list items as Tier 1, but prefixed by decade headers (`li` containing `h2.h6.text-muted.text-uppercase` `style="letter-spacing:0.1em"`) using the existing `groupByDecade` filter. No accordion — open sections like `/books/`.

No pages currently at this tier (promote a Tier 1 page when it crosses 20 articles).

**Tier 3 — yearly accordion (> 50 articles)**
Bootstrap accordion, one panel per year, using the existing `groupByYear` filter. Accordion body uses `p-0` and contains an `ol.list-unstyled.mb-0` with `li.py-2.border-bottom.d-flex.gap-3.align-items-baseline.px-3` items (same two-column pattern, `min-width:7rem` on the date span).

Current Tier 3 pages: bulletin (780), the-age (125)

**All tiers share:**
- Intro: `p.text-muted.mb-5` — 1–2 sentences, no `prose: true`
- Top topics snippet (`{% include 'snippets/[collection].njk' %}`) placed between the intro paragraph and the list/accordion, where a snippet file exists
- No two-column image layout, no `prose: true`, no `h4 Articles` subheading

**Snippet files** (`src/_includes/snippets/[collection].njk`) exist for: bulletin, walkabout, theage, thecouriermail, theherald, thesun, readersdigest, theadvertiser. The pattern is identical across all — replace the collection name and variable prefix.

---

## Style and typography

These rules apply when transcribing body text. The archive spans work from the 1960s to the 2000s and some earlier transcriptions are inconsistent — apply these standards to new transcriptions and when editing existing files.

**Honorifics:** `Mr`, `Mrs`, `Dr`, `Sir` — no trailing period (Australian/British style). Some early 1960s Bulletin transcriptions show `Mr.` from original typesetting; normalize to no-period when transcribing unless preserving a quoted passage verbatim.

**Initials:** Spaced with periods — `G. J. Coles`, `W. G. Grace`, `E. W. Tipping`. Every entry in `topics.md` that uses initials follows this pattern; apply it when creating new `topics.md` entries too. This is the canonical form that prevents tag slug collisions — `G.J. Coles` and `G. J. Coles` produce the same URL slug and will crash the build.

**Dialogue:** Single quotes for all speech — `'like this'`. Double quotes only for a quote embedded within a quote, or for a block of quoted text from another publication (e.g. reproducing a passage from *The Bulletin* or the BBC). Never use typographic curly quotes — straight ASCII quotes only.

**Titles:** Markdown italics for all book, film, newspaper, magazine, and television titles — `*The Bulletin*`, `*The Age*`, `*No Brains At All*`. Not HTML `<i>` tags; not "quotation marks". Short works (songs, articles, episodes) may use single quotes if needed but prefer italics.

**Em-dashes:** True em-dash `—` with a space either side — ` — `. Never double-hyphen `--` or en-dash `–`. **`summary` frontmatter must never use em-dashes** — use a comma or restructure the clause instead (a summary with em-dashes reads as AI-generated).

**Ellipsis:** Three separate full stops `...` with no space before them. Not the Unicode ellipsis character `…`.

**Numbers:** Spell out one through nine in prose (`three weeks`, `five years`); use numerals for 10 and above, and always for statistics, ages, measurements, money, and years (`15 April`, `£500`, `99.7 per cent`, `122,000 capacity`).

**Percentages:** `per cent` — two words. Never `%` or `percent`.

**Dates in body text:** Day Month Year, no ordinal suffix — `15 April 1962`, not `15th April 1962` or `April 15, 1962`. Day of week may precede: `Friday, 15 April 1962`.

**Currency:** Pre-decimal: `£5`, `10 shillings`, `10/6` (ten shillings sixpence), `2d` (pence). No space between symbol and numeral. Decimal: `$5`. Use the form closest to what Keith wrote in the original.

**Ampersands:** `and` in running prose; `&` only in proper names and titles as originally published — company names (`Simon & Schuster`), masthead titles (`Truth & Sportsman`).

**Markdown vs HTML in body text:** Use markdown `*italics*` for titles. Use `<h2 id="slug">` for sub-chapter headings (see above). Avoid inline `<i>`, `<em>`, `<b>`, `<strong>` tags in body prose — markdown is preferred and more portable. `<br>` is acceptable for line breaks inside verse or lists where markdown paragraph spacing is wrong.

---

## Trove API Pipeline

Scripts in `trove/` fetch Keith Dunstan's articles from the National Library of Australia's Trove database via API v3. Output: `.md` files for Eleventy.

**Setup:**
- `cd trove`
- `python3 -m venv .venv`
- `source .venv/bin/activate`
- `pip install -r requirements.txt`
- Copy `.env.example` to `.env` and add Trove API key

**Scripts:**
- `diagnose_*.py` — Test API for specific publications (e.g., `diagnose_walkabout.py`)
- `fetch_*.py` — Fetch article stubs (e.g., `fetch_batman.py` for Bulletin, `fetch_byline.py` for general)
- `deduplicate.py` — Remove duplicates
- `triage.py` — Interactive review of stubs (keep/transcribe/reject)
- `remove_duplicates.py` — Automated duplicate removal

**Workflow:**
1. Fetch stubs → `trove/output/[publication]/stubs/`
2. Triage with `python triage.py` → move to `transcribed/` or `rejected/`
3. Move transcribed to `vault/articles/[publication]/` (the vault submodule is the content authority — not `src/articles/`), then run `npm run link:vault` in the site repo to symlink it into `src/`
4. Commit and push in both the vault repo and the site repo (submodule pointer)

**Key notes:**
- Preserve Trove source URLs in output
- Tags: granular proper nouns only
- See `trove/README.md` and `todo.md` for details

---

## Outstanding Work

See `todo.md` for full tracking of:
- Bulletin and Walkabout article triage/transcription
- Physical transcription for non-Trove publications
- Book transcription progress
- Site technical improvements (search, theme migration)

**Build:**
```bash
npm run watch    # local dev (output → dev/)
npm run build    # production build (output → docs/, what Netlify deploys)
```

**Deploy:** `git push` to `master` triggers Netlify build automatically (configured in `netlify.toml`, publishes from `docs/`). Netlify clones the `vault/` submodule automatically since its remote (`github.com/JackDunstan/KD-Vault`) is a public HTTPS URL — no extra deploy-key config needed. If the vault gets new content, remember to update the submodule pointer (`git submodule update --remote vault`, or `cd vault && git pull`) and commit it here too, or the live site won't see the change even though `vault/`'s own repo is up to date.

**OCR tooling:** Two options, in order of preference:

1. **Tesseract (free, no API credits required)** — system binary at `/opt/homebrew/bin/tesseract`. Prefer this unless the Anthropic API key has confirmed credits.
2. **`ocr/transcribe.js`** — sends images to the Claude API (`claude-opus-4-7`). Requires `ANTHROPIC_API_KEY` with remaining credits in `.env`.

**iPhone scan pipeline (HEIC files):** iPhones save scans as HEIC. Both Tesseract and the Claude API need plain PNG. Use `sips` to convert, then rotate if needed (phone shots of open books are typically 90° off):

```bash
# 1. Convert HEIC → PNG
mkdir -p /tmp/converted
for f in scans/*.HEIC; do
  sips -s format png "$f" --out /tmp/converted/"$(basename "${f%.HEIC}").png" -Z 1800
done

# 2. Rotate 90° (open-book phone shots usually need this — verify with one image first)
mkdir -p /tmp/rotated
for f in /tmp/converted/*.png; do
  sips -r 90 "$f" --out /tmp/rotated/"$(basename "$f")"
done

# 3. Delete originals once conversion is confirmed — only delete scans that have been fully transcribed;
#    keep any that cover chapters still pending (e.g. a chapter being rescanned)
rm scans/IMG_NNNN.HEIC  # list individually, don't glob-delete untranscribed chapters
```

**Tesseract dependency fix (one-time, per machine):** Tesseract requires `libtiff.5.dylib` but Homebrew ships `.6`. Fix with a symlink:

```bash
ln -sf /opt/homebrew/opt/libtiff/lib/libtiff.6.dylib /opt/homebrew/opt/libtiff/lib/libtiff.5.dylib
```

**Book scan workflow (Tesseract):**
1. Convert and rotate scans as above → `/tmp/rotated/*.png`
2. Run Tesseract across all pages: `for f in /tmp/rotated/*.png; do echo "=== $(basename $f) ==="; tesseract "$f" stdout -l eng --psm 6; echo; done > /tmp/ocr-raw.txt`
3. Read `/tmp/ocr-raw.txt` — note that phone shots of open books capture two pages at once, so OCR output contains noise from the facing page bleeding into each line. Cross-reference with visual reads of the original images to reconstruct clean text.
4. Write `.md` files into `vault/books/[book-slug]/` (the vault submodule is the content authority — not `src/books/`) following the frontmatter conventions above; add tags, summaries, and inter-chapter navigation links by hand. Run `npm run link:vault` afterward to symlink the new chapter(s) into `src/`.

**Book scan workflow (Claude API / `ocr/transcribe.js`):**
1. `sips` batch-convert `scans/*.HEIC` or `scans/*.jpeg` → `/tmp/converted/*.png` (and rotate if needed)
2. Run `node ocr/transcribe.js /tmp/converted/*.png` to print transcriptions to stdout
3. Review output, split at chapter headings, and write `.md` files into `vault/books/[book-slug]/` following the frontmatter conventions above
4. Add tags, summaries, and inter-chapter navigation links by hand, then run `npm run link:vault` to symlink the new chapter(s) into `src/`

See `ocr/transcribe.js` for the Claude API pipeline (requires `ANTHROPIC_API_KEY` in env and `npm install sharp @anthropic-ai/sdk`).

**Trove tooling:** `trove/` contains Python scripts for fetching Keith Dunstan's articles from the National Library of Australia's Trove API v3. Pipeline: `setup.py` (once) → `fetch_batman.py` / `fetch_byline.py` → `deduplicate.py` → `remove_duplicates.py` → `triage.py` (interactive review) → move to `vault/articles/[publication-slug]/`, then `npm run link:vault`. See `trove/README.md` for full context.

**Adding a new book (checklist):** whether it's a fresh title or one being added ahead of scans arriving, every book needs all four of these or the site's three "list every book" surfaces (Books page, timeline, bibliography data) drift out of sync. (Chapter content itself, once transcribed, goes in `vault/books/[book-slug]/` — see Content authority above — then `npm run link:vault`; these four items are the publishing-side scaffolding, which stays in `src/`.)
1. **Index page** — `src/[book-slug].njk`, following the pattern of existing minimal book pages (e.g. `src/the-perfect-cup.njk`): title/summary frontmatter, a lead paragraph, publisher/ISBN if known, and a placeholder note if chapters haven't been transcribed yet.
2. **`src/books.njk` accordion entry** — linking to the index page. **Keep the whole accordion sorted chronologically (oldest first)** — insert the new entry in its correct year position rather than appending to the end.
3. **`src/_data/books.json` entry** — `{ title, year, url, summary }` — this is what powers `/timeline/` (via the `timeline` collection in `.eleventy.js`), so a book only shows up there once it's added here. Order within the file doesn't matter (the collection sorts by date), but keeping it roughly chronological makes the file easier to scan.
4. **Cover image** — if a real cover exists, save it to `src/img/` and reference it directly. If not yet available, point the `<img>` in both the index page and the `books.njk` accordion entry at `src/img/no-cover.svg` (`alt="Cover not yet available"`) as a fallback rather than referencing a jpg that doesn't exist yet — swap it for the real cover once scanned.

**Foreword/Introduction convention:** surveyed 26 Aug 2026 — every book on the site with front-matter (a Foreword and/or Introduction) gives it its own chapter file linked from the Contents list, the same as any numbered chapter; it is never folded as full prose into the book's index page (the index page's "From the original dust jacket"/"About the book" box is marketing copy or a short pull-quote, not a substitute for the actual text). Follow this for every new book:
- One front-matter item (just a Foreword, or just an Introduction): number it `0-`, e.g. `0-introduction.md`, `0-foreword.md`, with the real Chapter 1 starting at `1-`. This is the dominant existing pattern (Wowsers, My Life with the Demon, No Brains At All, Sports, Supporting a Column, Knockers).
- Both a Foreword and an Introduction: number them `0-foreword` and `1-introduction`, with the real Chapter 1 starting at `2-`. (Ratbags and The Paddock That Grew predate this rule and instead number `1-foreword`/`2-introduction`/`3-`... — left as-is rather than renumbered, since renumbering would change their already-published chapter URLs; this `0-`/`1-`/`2-` scheme is for new books going forward.)
- If the Contents list credits someone else as the Foreword's author, use the `<a>Foreword</a>, by {Author}` phrasing (see `supporting-a-column.njk`, `the-paddock-that-grew.njk`), not a parenthetical.
- Known gap: `no-brains-on-tuesday.njk`'s Foreword (by Michael Smith) only exists as a one-sentence pull-quote inline on the index page — the full text was transcribed from the original scans per this file's own data notes, but no `0-foreword.md` was ever written and the source scans are gone (gitignored, overwritten by a later session), so it can't be completed without a re-scan. Don't treat that file's inline-quote pattern as a model to copy.
