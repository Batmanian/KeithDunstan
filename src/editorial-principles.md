---
layout: layouts/default.njk
title: Editorial principles
permalink: /editorial-principles/
prose: true
summary: How the Keith Dunstan Archive selects, transcribes, edits, dates and indexes material — and what to do if you find an error.
---

<p class="lead">The Keith Dunstan Archive aims to present Keith Dunstan's writing as a reliable, durable primary source. These principles govern how we select, transcribe, describe, date and index material.</p>

<hr>

<h2>Scope and selection</h2>
<p>The archive focuses on Keith Dunstan's journalism and books. It does not aim to be exhaustive: the full corpus spans roughly six million words, most of it in daily newspaper columns that have never been digitised. We publish what we can verify and transcribe to an acceptable standard.</p>
<p>Priority is given to:</p>
<ul>
  <li>long-form pieces that read well independently of their original print context</li>
  <li>articles that illuminate Melbourne, Australian social life, or subjects that remain relevant</li>
  <li>pieces from publications with limited digital availability elsewhere</li>
  <li>complete books or book chapters, where rights permit</li>
</ul>
<p>We do not publish extracts, summaries or paraphrases in place of the original text. If the original is too fragmentary or damaged to transcribe reliably, we publish a stub — a minimal record noting its existence — rather than an approximation of what it said.</p>

<hr>

<h2>Transcription</h2>
<p>Transcriptions are produced from physical copies (newspaper clippings, bound volumes) or from digitised microfilm, chiefly via the <a href="https://trove.nla.gov.au">National Library of Australia's Trove</a> service. Some are made from OCR output corrected by a human reader; others are typed from scratch where OCR quality is insufficient.</p>
<p>We follow these rules:</p>
<ul>
  <li><strong>Original text is preserved.</strong> We do not modernise spelling, update references or rewrite sentences that read as dated. The text is as it appeared in print.</li>
  <li><strong>OCR errors are corrected silently.</strong> Where a scan produces a garbled word that is clearly a transcription error rather than a word the author wrote, we correct it without annotation. Corrections of this kind are routine and are not individually logged.</li>
  <li><strong>Uncertain readings are marked.</strong> Where we cannot read a word or passage with confidence, we indicate uncertainty with <code>[unclear]</code> or <code>[?]</code> in the text.</li>
  <li><strong>Missing text is noted.</strong> Where a scan is incomplete or a column inch has been lost, we note the gap with <code>[text missing]</code>.</li>
  <li><strong>Print-specific artefacts are removed.</strong> Column rules, running headers, advertising text, continuation notices ("Continued on page 7") and similar print artefacts are removed without annotation.</li>
</ul>

<hr>

<h2>Spelling and punctuation</h2>
<p>Keith Dunstan wrote in Australian English, and his spelling follows Australian conventions of the era — including some practices that differ from current Australian style. We preserve his spelling throughout. We do not apply a house style that would override what he wrote.</p>
<p>Punctuation is preserved as it appeared in print, including any inconsistencies between pieces or between years. Where typesetting clearly introduced an error (a doubled full stop, a missing close-quote) we correct it silently.</p>

<hr>

<h2>Editorial additions</h2>
<p>Some pages carry material that did not appear in the original publication. All editorial additions are explicitly identified:</p>
<ul>
  <li><strong>Summaries.</strong> Short editorial introductions on article pages summarise the piece for readers browsing the archive. These are written by the archive and are presented as a lead block beneath the title, not as part of the article text.</li>
  <li><strong>Contextual notes.</strong> Where an article requires background that most readers would no longer know (a person, event or institution that was common knowledge in its day), we may add a brief contextual note. These are always identified as editorial additions.</li>
  <li><strong>Subject index.</strong> The tagging and entity index is an editorial layer imposed on the original text. Keith Dunstan did not tag his own work. The index reflects our judgement about the people, places, organisations and subjects covered in each piece.</li>
</ul>
<p>We do not alter headlines. If the headline as published is changed for any reason (for example, to disambiguate two pieces with identical titles), we note the original in the article metadata.</p>

<hr>

<h2>Dating conventions</h2>
<p>Dates follow the date of first publication in the original outlet. For daily newspapers, that is the date printed on the page. For weekly and monthly publications, it is the cover date. Where only the month and year are known, we assign the first of the month. Where only the year is known, we assign 1 January and note the uncertainty.</p>
<p>Uncertain dates are indicated in the article front matter with an <code>uncertain_date: true</code> flag, which is reflected in the presentation of the date on the article page.</p>
<p>We use ISO 8601 dates (YYYY-MM-DD) in structured data.</p>

<hr>

<h2>Tagging and indexing</h2>
<p>Each article is tagged with the people, places, organisations, events, publications and subjects it covers in meaningful depth. We index what an article is substantially about, not every word it contains. A piece about Melbourne's wine culture will be tagged with Melbourne, wine and winemaking; it will not be tagged with every person who appears in a single sentence.</p>
<p>Entity classifications (people, places, organisations, events, publications, subjects) are assigned manually. The initial batch was classified by a heuristic rule system and then corrected by hand; errors may still exist and are actively being corrected. If you find a misclassified entity, please <a href="mailto:jack@dunsta.net?subject=Entity%20classification%20error%20on%20keithdunstan.org">let us know</a>.</p>
<p>Topic descriptions are written by the archive. They summarise the entity as it appears across Keith's work, not as an objective encyclopaedia entry. They may therefore reflect Keith's perspective and Melbourne-centric frame of reference.</p>

<hr>

<h2>Corrections</h2>
<p>Corrections are welcomed. If you find a transcription error, a misidentified date, a misclassified topic, a broken link or a factual error in an editorial addition, please email <a href="mailto:jack@dunsta.net?subject=Correction%20for%20keithdunstan.org">jack@dunsta.net</a> with the page URL and the specific error.</p>
<p>We distinguish between:</p>
<ul>
  <li><strong>Transcription errors</strong> — words we have misread from the scan. These are corrected silently and promptly.</li>
  <li><strong>OCR artefacts</strong> — garbled text from automated recognition. Corrected silently.</li>
  <li><strong>Editorial errors</strong> — wrong dates, wrong entity classifications, inaccurate summaries. Corrected with a note where the error was visible to readers.</li>
  <li><strong>Authorial errors</strong> — factual errors in the original published text. These are not corrected. We may add a brief editorial note if the error is likely to mislead.</li>
</ul>
<p>The archive does not maintain a public corrections log, but significant corrections are noted in the git commit history of the repository.</p>
