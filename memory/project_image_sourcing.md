---
name: Topic image sourcing — era preference 1950–2000
description: Images for topic pages sourced from Wikimedia Commons; prefer 1950–2000 era originals; review workflow via local web app.
type: project
---

Images are sourced from Wikimedia Commons (CC-licensed) for the top topics by article frequency.

**Era preference:** Images should ideally be from 1950–2000 (the era of Keith Dunstan's writing). The fetch script uses era-aware searching: tries decade keywords first, checks `DateTimeOriginal` metadata, falls back to any CC image.

**Why:** Keith's writing covers 1950–2000 Australian life; contemporary photos are anachronistic for the archive's character.

**How to apply:** When suggesting image searches or reviewing results, flag images from outside 1950–2000 (shown in orange in the review UI). Encourage re-mining with era-specific search terms (e.g. "Melbourne 1960s" rather than just "Melbourne").

**Scripts:**
- `scripts/fetch-topic-images.py` — batch fetch; `--retry-flagged` re-mines rejected/flagged topics
- `scripts/image-review-server.py` — local review app at http://localhost:8765
- `npm run images:review` — start the review app
- `npm run images:retry-flagged` — re-mine flagged topics with alt-search suggestions

**Files:**
- `src/images/topics/*.jpg` — 500px thumbnails (committed)
- `src/images/topics/originals/` — full-res downloads (gitignored)
- `src/images/topics/attribution.json` — CC attribution + year field
- `src/images/topics/review.json` — accept/reject/flag decisions
