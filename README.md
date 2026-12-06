# Keith Dunstan Archive

A digital archive of **Keith Dunstan** (1925–2013), Australian journalist and author. The site preserves his books and magazine articles for public access. Copyright is held by his literary estate and managed by his family.

**Live site:** https://keithdunstan.org  
**Repository:** https://github.com/JackDunstan/KeithDunstan

**Photograph research:** [Historical photograph sourcing methodology](research/photos/README.md) — time/place verification, Creative Commons rights checks, reusable research records and vault-based embedding.

---

## Tech Stack

Built with [Eleventy (11ty)](https://www.11ty.dev/) using the 11straps boilerplate (Eleventy + Bootstrap 5), compiled with Gulp, deployed via [Netlify](https://www.netlify.com/) from this repository.

---

## Local Development

Requires Node.js (v14+).

All book chapters and articles are authored in the `vault/` git submodule
(an Obsidian vault) rather than directly under `src/` — clone with
`--recurse-submodules`, or run `git submodule update --init` after a plain
clone, or `src/books/`/`src/articles/` will be full of broken symlinks and
the build will be missing all content.

```bash
git clone --recurse-submodules https://github.com/JackDunstan/KeithDunstan.git

npm install       # Install dependencies
npm run watch     # Local dev server with live reload at http://localhost:3000
npm run build-dev # Build to /dev (unminified)
npm run build     # Build to /docs (minified, for production)
```

Pushes to `master` trigger automatic Netlify build and deploy.

---

## Project Structure

```
/
├── vault/                         # Git submodule (Obsidian vault) — the content authority
│   ├── books/[book-slug]/*.md     # Book chapters — edit here, not in src/
│   └── articles/[publication-slug]/*.md
├── src/
│   ├── images/topics/            # Topic images (see Topic Images section below)
│   ├── books/                    # Symlinks into vault/books/ (created by `npm run link:vault`)
│   │   └── [book-slug]/
│   │       ├── 0-introduction.md  -> ../../../vault/books/[book-slug]/0-introduction.md
│   │       └── 1-chapter-name.md  -> ...
│   ├── articles/                 # Symlinks into vault/articles/, same pattern
│   │   ├── bulletin/
│   │   ├── walkabout-magazine/
│   │   └── the-australian-gourmet/
│   ├── _includes/                # Nunjucks layout templates and snippets
│   └── *.njk                     # Top-level pages (index pages for books/articles)
├── dev/                          # Dev build output (do not edit)
├── docs/                         # Production build output, deployed by Netlify (do not edit)
├── ocr/                          # Working directory for OCR source files
├── scripts/fetch-topic-images.py  # Wikimedia Commons image fetcher (era-aware)
├── scripts/image-review-server.py # Local image review app
├── scripts/link-vault-content.js  # Symlinks vault/ content into src/ (`npm run link:vault`)
├── _redirects                    # Netlify redirect rules (legacy URL support only)
├── .eleventy.js
├── gulpfile.js
└── CLAUDE.md                     # Instructions for Claude AI assistance
```

---

## URL Structure

```
/books/[book-slug]/[chapter-filename]/
/articles/[publication-slug]/[article-slug]/
```

**Note:** Legacy `/posts/` URLs from earlier versions of this site are handled by `_redirects` on Netlify only — they do not resolve in local development. All source files use the correct `/books/` and `/articles/` paths.

---

## Books

| Folder | Title |
|--------|-------|
| `a-day-in-the-life-of-australia` | A Day in the Life of Australia |
| `my-life-with-the-demon` | My Life with the Demon |
| `no-brains-at-all` | No Brains At All |
| `ratbags` | Ratbags |
| `supporting-a-column` | Supporting a Column |
| `the-australian-uppercrust-book` | The Australian Upper Crust Book |
| `wowsers` | Wowsers |

## Article Collections

| Folder | Publication |
|--------|-------------|
| `bulletin` | The Bulletin |
| `walkabout-magazine` | Walkabout Magazine |
| `the-australian-gourmet` | The Australian Gourmet |

---

## Topic Images

CC-licensed images are sourced from Wikimedia Commons for the top ~230 topics by article frequency. The workflow has three stages: **fetch → review → re-mine**.

### Running the review app

```bash
npm run images:review        # start review server at http://localhost:8765
```

The app opens automatically in your browser. Use keyboard shortcuts to move quickly:

| Key | Action |
|-----|--------|
| `A` | Accept image |
| `R` | Reject image |
| `F` | Flag for re-mining |
| `←` / `→` | Previous / next topic |
| `N` | Jump to next unreviewed |
| `U` | Undo last decision |

### Other image commands

```bash
npm run images:fetch          # (re-)fetch all topics that don't yet have an image
npm run images:retry-flagged  # re-mine every flagged topic using its saved alt-search query
```

### Era preference

Images are preferentially sourced from **1950–2000**, the period of Keith Dunstan's writing. The fetch script tries decade-keyed searches first (`1950s 1960s 1970s…`) and checks `DateTimeOriginal` metadata on each candidate. The review app shows the image year in green (in-era) or orange (outside era) so out-of-period images are easy to spot and flag.

### File layout

```
src/images/topics/
├── originals/            # Full-resolution downloads — gitignored, local only
│   └── <slug>.jpg
├── <slug>.jpg            # 500px-wide thumbnail — committed, used in the site
├── attribution.json      # CC attribution record (title, author, licence, year, source URL)
└── review.json           # Accept / reject / flag decisions and alt-search suggestions
```

### Re-mining a rejected image

1. In the review app, type a better search query in the **Alternative search** field (e.g. `Collins Street Melbourne 1960s tram`).
2. Click **↻ Mine now** to trigger an immediate re-fetch, or save and run `npm run images:retry-flagged` to batch-retry all flagged topics at once.
3. The new image replaces the old one; the original is overwritten in `originals/`.

### Scripts

| Script | Purpose |
|--------|---------|
| `scripts/fetch-topic-images.py` | Batch image fetcher — era-aware Wikimedia Commons search |
| `scripts/image-review-server.py` | Standalone HTTP review app (no framework dependencies) |

---

## Content Workflow

Content is transcribed from physical books and digitised magazine scans (sourced from Trove, State Library Victoria), and authored directly into the `vault/` submodule — an Obsidian-compatible vault that is the single source of truth for every chapter and article. `src/books/`/`src/articles/` never hold real content files; they're symlinks, kept in sync with `npm run link:vault`. See `CLAUDE.md` for the full transcription workflow and frontmatter requirements.

---

## AI Assistance

This project uses Claude (via Claude Code) for OCR transcription and content management. See `CLAUDE.md` for detailed instructions covering frontmatter, tagging rules, prose conventions, and transcription prompts.
