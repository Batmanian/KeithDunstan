#!/usr/bin/env node
/**
 * Fetch CC-licensed images for the top 100 topics from Wikimedia Commons.
 *
 * Usage: node scripts/fetch-topic-images.js [--dry-run] [--topic "Melbourne"]
 *
 * Downloads the highest available version to src/images/topics/originals/<slug>.jpg
 * and writes a 500px-wide thumbnail to src/images/topics/<slug>.jpg.
 * Attribution is accumulated in src/images/topics/attribution.json.
 *
 * Full-size originals are gitignored; thumbnails and attribution are committed.
 */

'use strict';

const https = require('https');
const http  = require('http');
const fs    = require('fs');
const path  = require('path');
const sharp = require('sharp');

// ─── Configuration ───────────────────────────────────────────────────────────

const BASE_DIR   = path.join(__dirname, '..', 'src', 'images', 'topics');
const ORIG_DIR   = path.join(BASE_DIR, 'originals');
const ATTR_FILE  = path.join(BASE_DIR, 'attribution.json');
const THUMB_W    = 500;
const UA         = 'KeithDunstanArchive/1.0 (jack@dunsta.net)';

// Optional: provide a Flickr API key here if Wikimedia yields no result.
const FLICKR_KEY = process.env.FLICKR_KEY || '';

// ─── Top 100 topics with optional search overrides ────────────────────────────
// Format: { topic, slug, search }
// - topic: canonical display name
// - slug:  filename stem (derived automatically if omitted)
// - search: Wikimedia Commons search query (defaults to topic name)

const TOPICS = [
  { topic: 'Melbourne' },
  { topic: 'Henry Bolte', search: 'Henry Bolte Victorian Premier' },
  { topic: 'Melbourne Cricket Ground' },
  { topic: 'Victoria', slug: 'victoria-australia', search: 'Victoria Australia state' },
  { topic: 'Sydney' },
  { topic: 'Collins Street', search: 'Collins Street Melbourne' },
  { topic: 'Robert Menzies' },
  { topic: 'Toorak', search: 'Toorak Melbourne suburb' },
  { topic: 'St Kilda', slug: 'st-kilda', search: 'St Kilda Melbourne suburb' },
  { topic: 'The Argus', search: 'The Argus newspaper Melbourne' },
  { topic: 'Australian Rules Football', search: 'Australian rules football VFL' },
  { topic: 'Victorian Football League', search: 'Victorian Football League VFL' },
  { topic: 'Barry Humphries' },
  { topic: 'Collingwood', search: 'Collingwood Football Club Melbourne' },
  { topic: 'Melbourne Cup' },
  { topic: 'Bourke Street', search: 'Bourke Street Melbourne' },
  { topic: 'Carlton', slug: 'carlton-melbourne', search: 'Carlton Melbourne suburb' },
  { topic: 'New South Wales' },
  { topic: 'Ballarat' },
  { topic: 'Flemington Racecourse' },
  { topic: 'Ned Kelly' },
  { topic: 'Queensland' },
  { topic: 'Moomba', search: 'Moomba festival Melbourne' },
  { topic: 'Harold Holt' },
  { topic: 'Carlton and United Breweries', search: 'Carlton United Breweries Melbourne' },
  { topic: 'Adelaide' },
  { topic: 'Melbourne Cricket Club' },
  { topic: 'Robin Boyd', search: 'Robin Boyd architect Melbourne' },
  { topic: 'South Yarra', search: 'South Yarra Melbourne suburb' },
  { topic: 'Gough Whitlam' },
  { topic: 'Cricket', search: 'Cricket sport Australia' },
  { topic: 'Wine', search: 'Australian wine Victoria vineyard' },
  { topic: 'Victoria Racing Club', search: 'Victoria Racing Club Flemington' },
  { topic: 'Ron Barassi' },
  { topic: 'National Trust', search: 'National Trust Australia heritage Melbourne' },
  { topic: 'Brisbane' },
  { topic: 'Fitzroy', slug: 'fitzroy-melbourne', search: 'Fitzroy Melbourne suburb' },
  { topic: 'Don Bradman' },
  { topic: 'Arthur Rylah', search: 'Arthur Rylah Victorian politician' },
  { topic: 'The Age', search: 'The Age newspaper Melbourne' },
  { topic: 'The Herald', search: 'The Herald newspaper Melbourne' },
  { topic: 'Canberra' },
  { topic: 'National Gallery of Victoria' },
  { topic: 'Myer', search: 'Myer department store Melbourne' },
  { topic: 'Monash University' },
  { topic: 'Melbourne Grammar' },
  { topic: 'Southern Cross Hotel', search: 'Southern Cross Hotel Melbourne' },
  { topic: 'Swanston Street', search: 'Swanston Street Melbourne' },
  { topic: 'Qantas' },
  { topic: 'North Melbourne Football Club' },
  { topic: 'Exhibition Building', search: 'Royal Exhibition Building Melbourne' },
  { topic: 'Flemington', search: 'Flemington suburb Melbourne' },
  { topic: 'Bob Hawke' },
  { topic: 'Geelong Grammar' },
  { topic: 'Maurice Nathan', search: 'Maurice Nathan Melbourne' },
  { topic: 'Nellie Melba' },
  { topic: 'Tasmania' },
  { topic: 'Melbourne Punch', search: 'Melbourne Punch newspaper magazine' },
  { topic: 'Sun News-Pictorial', search: 'Sun News-Pictorial Melbourne Herald' },
  { topic: 'Yarra River' },
  { topic: 'Phar Lap' },
  { topic: 'Bendigo' },
  { topic: 'Sydney Morning Herald' },
  { topic: 'The Bulletin', search: 'The Bulletin magazine Australia' },
  { topic: 'Portsea', search: 'Portsea Victoria beach' },
  { topic: 'Richmond', slug: 'richmond-melbourne', search: 'Richmond Melbourne suburb' },
  { topic: 'Arthur Calwell' },
  { topic: 'Richmond Football Club' },
  { topic: 'Melbourne City Council', search: 'Melbourne City Council town hall' },
  { topic: 'Dick Hamer', search: 'Dick Hamer Victorian Premier' },
  { topic: 'New York' },
  { topic: 'Essendon', slug: 'essendon-melbourne', search: 'Essendon Melbourne suburb' },
  { topic: 'Flinders Street Station' },
  { topic: 'Albury', search: 'Albury New South Wales' },
  { topic: 'Young and Jacksons Hotel', search: 'Young and Jacksons Hotel Melbourne' },
  { topic: 'Regent Theatre', search: 'Regent Theatre Melbourne Collins Street' },
  { topic: 'Whelan the Wrecker', search: 'Whelan the Wrecker Melbourne demolition' },
  { topic: 'South Australia' },
  { topic: 'Geelong Grammar School' },
  { topic: 'Melbourne Club', search: 'Melbourne Club Collins Street' },
  { topic: 'Prahran', search: 'Prahran Melbourne suburb' },
  { topic: 'Melbourne University', search: 'University of Melbourne' },
  { topic: 'Menzies Hotel', search: 'Menzies Hotel Melbourne' },
  { topic: 'Chloe', search: 'Chloe painting Young Jacksons Melbourne' },
  { topic: 'Scotch College', search: 'Scotch College Melbourne' },
  { topic: 'Surfers Paradise' },
  { topic: 'Melbourne Football Club' },
  { topic: 'Carlton Football Club' },
  { topic: 'Billy Hughes' },
  { topic: 'Essendon Airport' },
  { topic: 'Geelong' },
  { topic: 'Collingwood Football Club' },
  { topic: 'RAAF', search: 'Royal Australian Air Force RAAF' },
  { topic: 'Len Evans', search: 'Len Evans Australian wine' },
  { topic: 'Australian Labor Party' },
  { topic: 'Arthur Boyd', search: 'Arthur Boyd Australian painter' },
  { topic: 'Sidney Nolan' },
  { topic: 'Eric Westbrook', search: 'Eric Westbrook National Gallery Victoria' },
];

// ─── Helpers ─────────────────────────────────────────────────────────────────

function slugify(str) {
  return str.toLowerCase()
    .replace(/['']/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

function fetch(url) {
  return new Promise((resolve, reject) => {
    const mod = url.startsWith('https') ? https : http;
    const req = mod.get(url, { headers: { 'User-Agent': UA } }, res => {
      if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
        return fetch(res.headers.location).then(resolve).catch(reject);
      }
      const chunks = [];
      res.on('data', c => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, body: Buffer.concat(chunks), headers: res.headers }));
    });
    req.on('error', reject);
    req.setTimeout(30000, () => { req.destroy(); reject(new Error('timeout')); });
  });
}

function fetchJson(url) {
  return fetch(url).then(r => JSON.parse(r.body.toString()));
}

async function downloadBinary(url) {
  const res = await fetch(url);
  if (res.status !== 200) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.body;
}

// ─── Wikimedia Commons ────────────────────────────────────────────────────────

const WC_API = 'https://commons.wikimedia.org/w/api.php';

async function wikimediaSearch(query) {
  const url = `${WC_API}?action=query&list=search&srsearch=${encodeURIComponent(query)}&srnamespace=6&srlimit=5&format=json`;
  const data = await fetchJson(url);
  const results = data?.query?.search || [];
  return results.map(r => r.title); // e.g. "File:Henry Bolte.jpg"
}

async function wikimediaFileInfo(title) {
  const url = `${WC_API}?action=query&titles=${encodeURIComponent(title)}&prop=imageinfo&iiprop=url|mime|size|extmetadata&iiurlwidth=2000&format=json`;
  const data = await fetchJson(url);
  const pages = data?.query?.pages || {};
  const page = Object.values(pages)[0];
  if (!page || !page.imageinfo) return null;
  const ii = page.imageinfo[0];
  const meta = ii.extmetadata || {};

  // Extract CC license info
  const license = meta.LicenseShortName?.value || meta.License?.value || 'Unknown';
  const author  = meta.Artist?.value?.replace(/<[^>]+>/g, '').trim()
                || meta.Credit?.value?.replace(/<[^>]+>/g, '').trim()
                || 'Unknown';
  const licenseUrl = meta.LicenseUrl?.value || '';
  const pageUrl    = `https://commons.wikimedia.org/wiki/${encodeURIComponent(title.replace(/ /g, '_'))}`;

  // Only accept CC or public domain licenses
  const acceptable = /^(CC|Public\s*Domain|PD)/i.test(license);
  if (!acceptable) return null;

  return {
    url: ii.url,
    mime: ii.mime,
    license,
    licenseUrl,
    author,
    source: pageUrl,
    title,
  };
}

async function findWikimediaImage(query) {
  const titles = await wikimediaSearch(query);
  for (const title of titles) {
    if (!/\.(jpe?g|png|webp)$/i.test(title)) continue;
    const info = await wikimediaFileInfo(title);
    if (info) return info;
  }
  return null;
}

// ─── Flickr fallback ──────────────────────────────────────────────────────────
// Only used when FLICKR_KEY is set.

async function findFlickrImage(query) {
  if (!FLICKR_KEY) return null;
  const url = `https://api.flickr.com/services/rest/?method=flickr.photos.search&api_key=${FLICKR_KEY}&text=${encodeURIComponent(query)}&license=1,2,4,5,9,10&sort=relevance&per_page=5&format=json&nojsoncallback=1`;
  const data = await fetchJson(url);
  const photos = data?.photos?.photo || [];
  for (const p of photos) {
    // Try to get the original
    const infoUrl = `https://api.flickr.com/services/rest/?method=flickr.photos.getSizes&api_key=${FLICKR_KEY}&photo_id=${p.id}&format=json&nojsoncallback=1`;
    const info = await fetchJson(infoUrl);
    const sizes = info?.sizes?.size || [];
    const largest = sizes.reverse().find(s => s.label !== 'Video' && /^(Original|Large \d+|Large)$/.test(s.label));
    if (!largest) continue;
    return {
      url: largest.source,
      mime: 'image/jpeg',
      license: `Flickr CC ${p.license}`,
      licenseUrl: 'https://creativecommons.org/licenses/',
      author: p.ownername || 'Unknown',
      source: `https://www.flickr.com/photos/${p.owner}/${p.id}`,
      title: p.title,
    };
  }
  return null;
}

// ─── Main processing loop ─────────────────────────────────────────────────────

async function processTopic(topicDef, dryRun) {
  const { topic } = topicDef;
  const slug   = topicDef.slug || slugify(topic);
  const search = topicDef.search || topic;
  const thumbPath = path.join(BASE_DIR, `${slug}.jpg`);
  const origPath  = path.join(ORIG_DIR, `${slug}.jpg`);

  // Skip if thumb already exists
  if (fs.existsSync(thumbPath)) {
    console.log(`  ✓ already have ${slug}`);
    return { slug, status: 'skipped' };
  }

  console.log(`  → searching: ${search}`);
  let imageInfo = await findWikimediaImage(search);
  if (!imageInfo) imageInfo = await findFlickrImage(search);

  if (!imageInfo) {
    console.log(`  ✗ no CC image found for "${topic}"`);
    return { slug, status: 'not_found' };
  }

  if (dryRun) {
    console.log(`  [dry] would download: ${imageInfo.url}`);
    return { slug, status: 'dry_run', info: imageInfo };
  }

  // Download original
  console.log(`  ↓ downloading ${imageInfo.url.split('/').pop()}`);
  const buf = await downloadBinary(imageInfo.url);
  fs.writeFileSync(origPath, buf);

  // Resize to 500px wide
  await sharp(buf)
    .resize({ width: THUMB_W, withoutEnlargement: true })
    .jpeg({ quality: 85, mozjpeg: true })
    .toFile(thumbPath);

  console.log(`  ✓ saved ${slug}.jpg`);

  return {
    slug,
    status: 'ok',
    topic,
    attribution: {
      title: imageInfo.title,
      author: imageInfo.author,
      license: imageInfo.license,
      licenseUrl: imageInfo.licenseUrl,
      source: imageInfo.source,
      originalFile: `originals/${slug}.jpg`,
      thumbFile: `${slug}.jpg`,
    },
  };
}

async function main() {
  const dryRun     = process.argv.includes('--dry-run');
  const topicArg   = process.argv.indexOf('--topic');
  const singleSlug = topicArg > -1 ? process.argv[topicArg + 1] : null;

  fs.mkdirSync(BASE_DIR,  { recursive: true });
  fs.mkdirSync(ORIG_DIR,  { recursive: true });

  const existing = fs.existsSync(ATTR_FILE)
    ? JSON.parse(fs.readFileSync(ATTR_FILE, 'utf8'))
    : {};

  const topics = singleSlug
    ? TOPICS.filter(t => slugify(t.slug || t.topic) === slugify(singleSlug) || (t.topic === singleSlug))
    : TOPICS;

  let saved = 0, skipped = 0, missing = 0;

  for (const topicDef of topics) {
    const slug = topicDef.slug || slugify(topicDef.topic);
    console.log(`\n[${topicDef.topic}]`);
    try {
      const result = await processTopic(topicDef, dryRun);
      if (result.status === 'ok' && result.attribution) {
        existing[slug] = result.attribution;
        // Write attribution after each success so progress is saved
        fs.writeFileSync(ATTR_FILE, JSON.stringify(existing, null, 2));
        saved++;
      } else if (result.status === 'skipped') {
        skipped++;
      } else {
        missing++;
      }
    } catch (err) {
      console.error(`  ✗ error: ${err.message}`);
      missing++;
    }
    // Brief pause to be a good citizen with the API
    await new Promise(r => setTimeout(r, 300));
  }

  console.log(`\n─── Done ───`);
  console.log(`  saved:   ${saved}`);
  console.log(`  skipped: ${skipped}`);
  console.log(`  missing: ${missing}`);
}

main().catch(err => { console.error(err); process.exit(1); });
