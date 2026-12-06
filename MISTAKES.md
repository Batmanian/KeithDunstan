# Transcription Pipeline — Lessons Learned

Errors and patterns identified across batches (Newcastle Morning Herald, Courier-Mail, The Herald, Sun News-Pictorial, Home Beautiful, Reader's Digest).

---

## 1. Tag case conflicts

**Rule:** ALL tags must be Title Case — no exceptions, including generic subject/topic words.

Tags like `films`, `arts`, `books`, `cinema`, `history` must be written as `Films`, `Arts`, `Books`, `Cinema`, `History`. The `check-tag-slugs.js` script detects collisions only after the fact; the fix is to enforce Title Case at write time.

**Batches affected:** Newcastle Morning Herald (round 1), Courier-Mail (round 2), The Herald / Sun News-Pictorial (round 3).

**Fix pattern:**
```bash
find vault/articles/[pub] -name "*.md" -exec sed -i '' 's/^  - films$/  - Films/' {} \;
```

---

## 2. Person name tag formatting

**Rule:** Spaces between initials; lowercase particles (de, van, etc.).

- Correct: `Cecil B. DeMille`, `C. S. Forester`, `W. G. Grace`
- Wrong: `Cecil B. De Mille`, `C.S. Forester`, `W.G. Grace`

The slug system collapses runs of non-alphanumeric chars, so `C.S.` and `C. S.` produce different slugs and cause tag page collisions.

---

## 3. Place name tag formatting

**Rule:** No unnecessary punctuation; check official spelling. Examples:

- `St Paul's Cathedral` not `St. Paul's Cathedral`
- `Wilsons Promontory` not `Wilson's Promontory` (official name has no apostrophe)

---

## 4. YAML title quoting rules

| Situation | Correct form |
|-----------|-------------|
| Title contains a colon | `title: "The Answer: A Question"` |
| Title starts or ends with a quoted word (e.g. `'Word'`) | `title: "'Word' in Context"` |
| Title contains double quotes | `title: '"Double Quoted" Title'` |
| Title contains both single and double quotes | `title: '"Billy''s" Niche in St. Paul''s'` (single-quoted YAML, apostrophes doubled) |

gray-matter throws `YAMLException` on any violation. Run a node scan across a batch before committing.

---

## 5. Vault-first discipline

**Rule:** New articles must be written to `vault/articles/[pub]/[year]/[slug].md` — never directly to `src/articles/`.

`src/articles/` contains symlinks created by `scripts/link-vault-content.js`. Writing a real file there breaks the symlink pattern and creates a file invisible to the vault git repo. Run `link-vault-content.js` after each batch.

---

## 6. Heuristic misattribution

OCR scan sets sometimes include non-Keith content: reader's letters, editors' notes, adjacent columns. Check bylines before transcribing. Known case: `vault/articles/the-herald/1953/1953-03-25-glasgow-defended.md` is a reader's letter, not a Keith article — flagged for removal.

---

## 7. Duplicate / overlapping column content

The same article can appear in multiple publications (Keith syndicated widely). Before transcribing, check whether a matching date + title exists in another publication's vault folder. Keep one canonical version; note the duplication in the `source:` field if relevant.

---

## 8. Run check-tag-slugs.js before eleventy

Always run `node scripts/check-tag-slugs.js` before `npx @11ty/eleventy` when adding any new articles. The build does not catch slug collisions and will silently produce broken tag pages.

---

## 9. Home Beautiful pre-classification

The Home Beautiful Trove pipeline had already classified output into `trove/output/home-beautiful/transcribed/` (18 files) and `rejected/` (18 files) in a prior session, and the vault already contained all 18 full transcriptions. Always check `trove/output/[pub]/transcribed/` and `vault/articles/[pub]/` before starting a new batch — the work may already be done.
