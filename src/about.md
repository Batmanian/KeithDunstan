---
layout: layouts/default.njk
title: About this archive
prose: true
summary: How this archive works, how to follow updates via RSS, how to reach Keith Dunstan's literary estate, and the numbers behind the collection.
---

<p class="lead">This site is a growing digital archive of the writing of Keith Dunstan (1925&ndash;2013), Australian journalist and author. It's maintained by his literary estate and volunteers, and new chapters and articles are added regularly.</p>

<hr>

<h2>About the archive</h2>
<p>Keith Dunstan wrote daily newspaper columns and books for more than sixty years. His work is a primary source for Australian social life, Melbourne, journalism, sport, food and wine culture, and much else — but most of it was published in formats that have never been digitised, and without this archive, it would be effectively invisible.</p>
<p>The archive is published by the Keith Dunstan Literary Estate. Its aim is to make Keith's writing discoverable, readable, citable and durable — to give it the kind of scholarly and public accessibility that his output, in breadth and quality, warrants.</p>
<p>We publish transcriptions of newspaper and magazine articles, complete books, and book chapters. All material is transcribed from physical copies or from digitised microfilm, chiefly via the <a href="https://trove.nla.gov.au">National Library of Australia's Trove</a> service. See the <a href="{{ '/editorial-principles/' | url }}">editorial principles</a> page for how transcription works and what our standards are.</p>

<h3>Coverage and status</h3>
<p>Keith's total output is estimated at approximately six million words — a daily column five days a week from 1946 to 1978, a weekly Bulletin column from 1962 to the mid-1990s, more than 35 books, and substantial journalism in The Age and other outlets thereafter. The archive contains a fraction of this.</p>
<p>Current coverage is concentrated in:</p>
<ul>
  <li><strong>The Bulletin</strong> — 'Batman's Melbourne' column, 1965–1979 (1980–1983 on hiatus; 1984 resumed)</li>
  <li><strong>The Herald</strong> — 1944–1953, recovered from Trove microfilm scans</li>
  <li><strong>The Australian Home Beautiful</strong> — New York dispatches, 1949–1952</li>
  <li><strong>Books</strong> — several complete or near-complete, with more in progress</li>
</ul>
<p>The Sun News-Pictorial 'A Place in the Sun' column (1958–1984, five days a week) and the full run of Age columns (1984–2013) are not yet indexed, though selected pieces appear. These are the largest outstanding gaps.</p>

<hr>

<h2>A note on historical language</h2>
<p>This archive spans journalism and books written from the 1960s to 2017. Some of it reflects the attitudes, assumptions and language of the era in which it was written, including references to race, gender, sexuality, disability and other cultural groups that would not be considered acceptable in an inclusive society today.</p>
<p>Material is presented here unedited and in its original form, as a historical record of Keith Dunstan's work and of Australian society and journalism at the time. Its inclusion is not an endorsement of the views or language it contains.</p>

<hr>

<h2>Getting updates (RSS)</h2>
<p>The fastest way to know when something new is published, whether that's a newly transcribed Bulletin column or another chapter of a memoir, is to subscribe to the site's RSS feed rather than checking back manually.</p>
<p>The feed lives at <a href="{{ '/feed.xml' | url }}">{{ metadata.url }}/feed.xml</a>. To use it:</p>
<ol>
  <li>Pick a feed reader if you don't already have one &mdash; free options include <a href="https://feedly.com/news-reader">Feedly</a>, <a href="https://netnewswire.com">NetNewsWire</a> (Mac/iOS) and <a href="https://www.inoreader.com">Inoreader</a>.</li>
  <li>Paste <code>{{ metadata.url }}/feed.xml</code> into the reader's "add feed" or "subscribe" box.</li>
  <li>New book chapters and articles will then appear in your reader as they're published here, newest first.</li>
</ol>
<p><small><a href="{{ '/feed.xml' | url }}"><svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false" style="vertical-align:-.1em;margin-right:.3em"><path d="M6.18 15.64a2.18 2.18 0 0 1 2.18 2.18C8.36 19.01 7.38 20 6.18 20C4.98 20 4 19.01 4 17.82a2.18 2.18 0 0 1 2.18-2.18M4 4.44A15.56 15.56 0 0 1 19.56 20h-2.83A12.73 12.73 0 0 0 4 7.27V4.44m0 5.66a9.9 9.9 0 0 1 9.9 9.9h-2.83A7.07 7.07 0 0 0 4 12.93V10.1z"/></svg>Subscribe via RSS</a></small></p>

<hr>

<h2>Contact Keith's literary estate</h2>
<p>Copyright in Keith Dunstan's writing is held by his literary estate. If you have a permissions request, a correction, a suggestion, or material you think belongs in this archive, <a href="mailto:jack@dunsta.net?cc=daviddunstan@batmania.net&subject=Query%20regarding%20Keith%20Dunstan" title="jack@dunsta.net">please get in touch</a>.</p>
<p>See the <a href="{{ '/licence/' | url }}">licence and reuse</a> page for what you're free to do with this material without asking first.</p>
<p>Contributors to this site:</p>
<ul>
  <li><a href="https://batmania.net">David Dunstan</a></li>
  <li><a href="https://www.linkedin.com/in/jackdunstan/">Jack Dunstan</a></li>
</ul>

<hr>

<h2>The archive, in numbers</h2>
<div class="row text-center g-4 my-2">
  <div class="col-12 col-md-4">
    <div class="border rounded p-4 h-100">
      <div class="h3 fw-bold text-nowrap">{{ siteStats.totalWordsFormatted }}</div>
      <div class="text-muted">words published</div>
    </div>
  </div>
  <div class="col-12 col-md-4">
    <div class="border rounded p-4 h-100">
      <div class="h3 fw-bold text-nowrap">{{ siteStats.totalReadTime }}</div>
      <div class="text-muted">to read the whole archive</div>
    </div>
  </div>
  <div class="col-12 col-md-4">
    <div class="border rounded p-4 h-100">
      <div class="h3 fw-bold text-nowrap">{{ siteStats.totalTopics }}</div>
      <div class="text-muted">topics indexed</div>
    </div>
  </div>
  <div class="col-12 col-md-6">
    <div class="border rounded p-4 h-100">
      <div class="h3 fw-bold text-nowrap">{{ siteStats.totalArticles }}</div>
      <div class="text-muted">articles transcribed</div>
    </div>
  </div>
  <div class="col-12 col-md-6">
    <div class="border rounded p-4 h-100">
      <div class="h3 fw-bold text-nowrap">{{ siteStats.percentTranscribed }}</div>
      <div class="text-muted">of Keith's writing transcribed</div>
    </div>
  </div>
</div>
<p><small>Word count and reading time (at 200 words a minute) are drawn from every published book chapter and article; the topic count reflects the people, places and organisations catalogued on the <a href="{{ '/search/' | url }}">search</a> and <a href="{{ '/topics/' | url }}">topics</a> pages. The article count covers all transcribed newspaper and magazine pieces. The percentage is an estimate based on Keith's known output: his daily Sun News-Pictorial column (1946&ndash;1978, five days a week), The Bulletin column (~1,950 known pieces), roughly 30 books, and other journalism — approximately six million words in total. All figures update automatically as more of Keith's work is added.</small></p>
