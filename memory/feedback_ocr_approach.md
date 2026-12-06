---
name: OCR approach — use Tesseract
description: Use system Tesseract (not ocr/transcribe.js) for book scan OCR; API key has no credits. Includes libtiff.5 symlink fix.
type: feedback
---

Use system Tesseract for OCR on book scans, not `ocr/transcribe.js`. The Anthropic API key has no credits for vision-based OCR.

**Why:** API key credit limitation; Tesseract is reliable for the scan quality in use.

**How to apply:** When asked to OCR book scans or Trove images, use `node-tesseract-ocr` or the system `tesseract` binary. If libtiff errors appear, apply the symlink fix: `sudo ln -s /usr/local/lib/libtiff.6.dylib /usr/local/lib/libtiff.5.dylib`.
