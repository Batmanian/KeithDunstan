#!/usr/bin/env node
// Applies heuristic entity-type classification to topics in src/_data/topics.md.
// Preserves any manually-set entity_type values. Topics without a confident
// match are classified as "subjects" (the catch-all). Run with:
//   npm run classify-entities
//
// Entity types: people | places | organisations | events | publications | subjects
//
// Rules applied in order (first match wins):
//   1. Honorific prefix           → people
//   2. Parenthetical title prefix → people
//   3. Known publication list     → publications
//   4. Organisation keywords      → organisations
//   5. Year-prefixed event        → events
//   6. Event-word keywords        → events
//   7. Place geographic keywords  → places
//   8. Known Australian suburbs   → places
//   9. Person-name pattern        → people
//  10. Default                    → subjects

const fs = require("fs");
const path = require("path");
const matter = require("gray-matter");
const yaml = require("js-yaml");

const TOPICS_FILE = path.join(__dirname, "..", "src", "_data", "topics.md");

// ── Rule 1 & 2: People by honorific or parenthetical title ─────────────────

const HONORIFIC_RE = /^(Mr\.|Mrs\.|Ms\.|Miss |Dr\.|Sir |Dame |Lady |Lord |Colonel |Col\.|Lieutenant |Lt\.|Major |Maj\.|Captain |Capt\.|General |Gen\.|Admiral |Senator |Premier |Governor |President |Bishop |Archbishop |Dean |Father |Pastor |Rev\.|Reverend |Brother |Sister |Prince |Princess |Queen |King |\(Bishop\) |\(Archbishop\) |\(Dean\) |\(Pastor\) |\(Father\) |\(Reverend\) |\(Thich\) |\(Benjamin\) |\(Cardinal\) |\(Monsignor\) |\(Brother\) |\(Sister\) )/i;

// ── Rule 3: Known publications ──────────────────────────────────────────────

const KNOWN_PUBLICATIONS = new Set([
  "The Age", "The Herald", "The Sun", "The Sun News-Pictorial",
  "The Bulletin", "The Australian", "The Times", "The Guardian",
  "The Observer", "The Daily Mirror", "The Daily Telegraph", "The Mirror",
  "The Truth", "The Argus", "The National Times", "The Financial Review",
  "The Saturday Review", "The Listener", "The Spectator",
  "The Sydney Morning Herald", "The Courier-Mail", "The Advertiser",
  "The Mercury", "The Examiner", "The Northern Territory News",
  "The Melbourne Herald", "Melbourne Herald",
  "Time", "Life", "Newsweek", "Walkabout", "Meanjin", "Overland",
  "Quadrant", "Australian Women's Weekly", "Vogue", "Playboy",
  "TV Week", "The Nation", "The Sunday Times", "Sunday Times",
  "The Saturday Evening Post", "Reader's Digest",
  "Australian Home Beautiful", "The Australian Home Beautiful",
  "Australian Gourmet Traveller", "Gourmet Traveller",
  "Gourmet Magazine", "The Australian Gourmet",
  "New Idea", "Woman's Day", "New Weekly",
  "The Sporting Globe", "The Football Record",
  "Punch", "Private Eye", "The New Yorker", "Harper's",
  "The Atlantic", "Vanity Fair", "Rolling Stone",
  "The Washington Post", "New York Times",
  "The Herald Sun", "Herald Sun", "Sunday Herald Sun",
  "Sunday Age", "The Sunday Age",
  "The Independent", "The Daily Mail",
  "The People", "The Sun-Herald",
  "Adelaide News", "The Adelaide News",
  "The West Australian",
]);

// ── Rule 4: Organisation keywords ───────────────────────────────────────────

const ORG_KEYWORDS_RE = /\b(Club|Hotel|Motel|Pub|Tavern|School|Grammar|University|Uni|College|Society|Association|Federation|Alliance|Foundation|Church|Cathedral|Mosque|Temple|Synagogue|Chapel|Museum|Gallery|Theatre|Theater|Cinema|Brewery|Winery|Distillery|Company|Corporation|Ltd|Pty|Incorporated|Inc\.|Department|Council|Committee|Commission|Board|Authority|Bureau|Ministry|Office|Service|Hospital|Sanatorium|Asylum|Court|Tribunal|Racecourse|Raceway|Speedway|Trust|Group|Press|Publisher|Publishers|Institute|Instituion|Academy|Centre|Center|Railway|Airlines|Airline|Airport|Port|Bank|Exchange|Market|Shop|Store|Stores|Arcade|Mall|Race Club|Jockey Club|Football Club|Cricket Club|Rugby Club|Swimming Club|Tennis Club|Lawn Tennis|Rowing Club|Yacht Club|Sailing Club|Legion|League|Union|Network|Studio|Orchestra|Symphon|Ballet|Opera|Circus|Gardens|Zoo|Aquarium|Library|Archive|Militia|Regiment|Battalion|Division|Brigade|Army|Navy|Corps|Fleet|Squadron|Mission|Convent|Monastery|Abbey|Priory|Guard|Police|Constabulary|Ambulance|Fire Brigade|Brigade|State Electricity|Electricity Commission|Gas and Fuel|RMIT|VFL|AFL|NRL|ARL|ARU|Cricket Australia|Football Australia|Swimming Australia)\b/i;

// Also match patterns like "The [Org]" if name ends with one of these
const ORG_END_RE = /\b(Club|Hotel|School|Grammar|University|College|Society|Association|Foundation|Church|Cathedral|Museum|Gallery|Theatre|Theater|Brewery|Hospital|Council|Commission|Board|Trust|Institute|Academy|Observatory|Exchange|Library|Zoo|Racecourse|Railways|Airlines|Legion|Legion|Orchestra|Ballet|Opera|Circus|Archive)\s*$/i;

// ── Rule 5 & 6: Events ──────────────────────────────────────────────────────

const EVENT_YEAR_PREFIX_RE = /^(1[89]\d\d|20\d\d)\s/;
const EVENT_KEYWORDS_RE = /\b(Olympic Games|Olympics|Commonwealth Games|World Cup|World War|Battle of|Siege of|Grand Prix|Open\b|Championship|Championships|Cup\b|Festival|Exhibition|Show\b|Expo|Regatta|Tournament|Carnival|Races\b|Derby\b|Games\b|Invasion|Rebellion|Uprising|Revolution|Armistice|Referendum|Election\b|By-election)\b/i;

// ── Rule 7: Geographic place keywords ───────────────────────────────────────

const PLACE_KEYWORDS_RE = /\b(Street|Road|Avenue|Boulevard|Lane|Drive|Parade|Way|Court|Place|Terrace|Crescent|Circuit|Close|Esplanade|Freeway|Highway|Motorway|Bay|River|Lake|Mountain|Mountains|Peninsula|Creek|Range|Hill|Hills|Valley|Beach|Harbour|Harbor|Reef|Island|Islands|Park|Gardens|Reserve|Forest|National Park|Station\b|Bridge|Port|Cape|Point|Head|Heads|Inlet|Sound|Channel|Strait|Gulf|Sea|Ocean|Coast|North Shore|South Shore|East End|West End|CBD|suburb|Suburb)\b/i;

const AUSTRALIAN_STATES = new Set([
  "Victoria", "New South Wales", "Queensland", "South Australia",
  "Western Australia", "Tasmania", "Northern Territory",
  "Australian Capital Territory", "NSW", "ACT", "NT", "SA", "WA",
  "VIC", "QLD", "TAS",
]);

const KNOWN_PLACES = new Set([
  // Australian cities & towns
  "Melbourne", "Sydney", "Brisbane", "Adelaide", "Perth", "Hobart",
  "Darwin", "Canberra", "Geelong", "Ballarat", "Bendigo", "Albury",
  "Wodonga", "Albury-Wodonga", "Shepparton", "Wangaratta", "Mildura",
  "Warrnambool", "Traralgon", "Sale", "Bairnsdale", "Horsham",
  "Hamilton", "Ararat", "Stawell", "Echuca", "Swan Hill",
  "Newcastle", "Wollongong", "Parramatta", "Penrith", "Campbelltown",
  "Gold Coast", "Sunshine Coast", "Cairns", "Townsville", "Toowoomba",
  "Rockhampton", "Mackay", "Bundaberg", "Hervey Bay",
  "Launceston", "Devonport", "Burnie",
  "Alice Springs", "Katherine", "Palmerston",
  // Melbourne suburbs
  "Toorak", "South Yarra", "Fitzroy", "Carlton", "Collingwood",
  "Richmond", "Hawthorn", "Camberwell", "Kew", "Malvern",
  "Prahran", "St Kilda", "Brighton", "Sandringham", "Mentone",
  "Cheltenham", "Moorabbin", "Oakleigh", "Clayton", "Caulfield",
  "Elsternwick", "Elwood", "Port Melbourne", "South Melbourne",
  "Middle Park", "Albert Park", "Windsor", "Chapel Street",
  "Collins Street", "Swanston Street", "Bourke Street", "Flinders Street",
  "Spencer Street", "Elizabeth Street", "Russell Street",
  "Lygon Street", "Brunswick Street", "Smith Street",
  "Chapel Street", "Toorak Road", "Punt Road", "St Kilda Road",
  "Royal Parade", "Sydney Road", "Flemington Road",
  "Flemington", "Moonee Ponds", "Essendon", "Airport West",
  "Tullamarine", "Footscray", "Sunshine", "Altona", "Williamstown",
  "Werribee", "Point Cook", "Hoppers Crossing",
  "Dandenong", "Frankston", "Mornington", "Rosebud", "Rye",
  "Portsea", "Sorrento", "Blairgowrie", "McCrae",
  "Lilydale", "Warburton", "Healesville", "Yarra Glen",
  "Ringwood", "Croydon", "Doncaster", "Templestowe",
  "Heidelberg", "Eltham", "Diamond Creek", "Greensborough",
  "Bundoora", "Preston", "Northcote", "Coburg", "Brunswick",
  "Pascoe Vale", "Glenroy", "Broadmeadows", "Craigieburn",
  "Werribee", "Laverton", "Altona", "Williamstown",
  "Box Hill", "Nunawading", "Blackburn", "Mitcham",
  "Mooroolbark", "Kilsyth", "Boronia", "Ferntree Gully",
  "Wantirna", "Knox", "Glen Waverley", "Mount Waverley",
  "Mulgrave", "Wheelers Hill", "Rowville", "Lysterfield",
  "Berwick", "Narre Warren", "Endeavour Hills", "Hampton Park",
  "Pakenham", "Officer", "Beaconsfield", "Emerald",
  "Cranbourne", "Langwarrin", "Seaford", "Carrum",
  "Chelsea", "Aspendale", "Edithvale", "Bonbeach",
  "Mordialloc", "Parkdale", "Highett", "Hampton",
  "Beaumaris", "Black Rock", "Mentone", "Cheltenham",
  "Abbotsford", "Clifton Hill", "Collingwood", "Fitzroy North",
  "Northcote", "Thornbury", "Westgarth",
  // Sydney suburbs
  "Paddington", "Surry Hills", "Newtown", "Glebe", "Pyrmont",
  "Darlinghurst", "Kings Cross", "Potts Point", "Woolloomooloo",
  "Balmain", "Rozelle", "Leichhardt", "Annandale",
  "Wahroonga", "Gordon", "Killara", "Lindfield", "Roseville",
  "Chatswood", "St Leonards", "Crows Nest", "North Sydney",
  "Mosman", "Cremorne", "Neutral Bay", "Kirribilli",
  "Manly", "Dee Why", "Narrabeen", "Mona Vale",
  "Bondi", "Bronte", "Coogee", "Randwick",
  "Mascot", "Botany",
  // Interstate & international
  "Ballarat", "Bendigo", "Geelong",
  "Tokyo", "Osaka", "Kyoto", "Hiroshima",
  "London", "Paris", "Rome", "Berlin", "Vienna", "Amsterdam",
  "Brussels", "Madrid", "Barcelona", "Lisbon", "Edinburgh",
  "Dublin", "Moscow", "Beijing", "Shanghai", "Hong Kong",
  "Singapore", "Bangkok", "Delhi", "Mumbai", "Karachi",
  "Istanbul", "Cairo", "Nairobi", "Johannesburg",
  "Buenos Aires", "Rio de Janeiro", "New York", "Chicago",
  "Los Angeles", "San Francisco", "Seattle", "Boston",
  "Washington", "Montreal", "Toronto", "Vancouver",
  "Auckland", "Wellington", "Christchurch",
  // Geographic features & areas
  "Port Jackson", "Port Phillip", "Botany Bay", "Moreton Bay",
  "Coral Sea", "Tasman Sea", "Great Barrier Reef",
  "Great Dividing Range", "Snowy Mountains", "Blue Mountains",
  "Grampians", "Dandenong Ranges", "You Yangs",
  "Yarra River", "Murray River", "Darling River",
  "Bass Strait", "Torres Strait",
  // Landmarks
  "MCG", "Melbourne Cricket Ground", "Flemington Racecourse",
  "Luna Park", "Federation Square", "Flinders Street Station",
  "Royal Melbourne Hospital", "Alfred Hospital",
  "Melbourne University", "Monash University",
  "Royal Exhibition Building", "Melbourne Town Hall",
  "Myer", "David Jones", "GPO",
  "Sydney Opera House", "Sydney Harbour Bridge",
  // Countries & regions
  "Australia", "New Zealand", "United Kingdom", "England",
  "Scotland", "Wales", "Ireland", "France", "Germany", "Italy",
  "Spain", "United States", "America", "Canada", "Japan",
  "China", "India", "Indonesia", "Vietnam", "Korea",
  "Philippines", "Malaysia", "Singapore", "Thailand",
  "Papua New Guinea", "Fiji", "Samoa", "Tonga",
  "South Africa", "Kenya", "Egypt", "Israel",
  "Brazil", "Argentina", "Chile", "Peru", "Mexico",
]);

// ── Rule 9: Person-name pattern ─────────────────────────────────────────────
// Two or more capitalized words, none of which are org/place/event signals.
// Also allows "von", "van", "de", "du", "O'" connectives.

const PERSON_NAME_RE = /^[A-Z][a-z]+(?:\s+(?:von|van|de|du|di|O'|Mac|Mc|St\.?|Jr\.?|Sr\.?)?\s*[A-Z][a-z]+)+$/;

// Words that disqualify a capitalized multi-word string from being a person name
const NOT_A_PERSON_WORDS = new Set([
  "Club", "Hotel", "School", "Grammar", "University", "College",
  "Society", "Association", "Foundation", "Church", "Cathedral",
  "Museum", "Gallery", "Theatre", "Theater", "Brewery", "Hospital",
  "Council", "Commission", "Board", "Trust", "Institute", "Academy",
  "Library", "Zoo", "Racecourse", "Race", "Railway", "Airlines",
  "League", "Legion", "Orchestra", "Ballet", "Opera", "Service",
  "Street", "Road", "Avenue", "Boulevard", "Lane", "Drive",
  "Parade", "Highway", "Freeway", "Crescent", "Terrace",
  "Bay", "River", "Lake", "Mountain", "Peninsula", "Creek",
  "Range", "Hill", "Beach", "Harbour", "Harbor", "Reef",
  "Island", "Park", "Gardens", "Reserve", "Forest",
  "Cup", "Games", "Open", "Festival", "Exhibition",
  "Championship", "Championships", "Tournament", "Show",
  "Races", "Derby", "Regatta", "Carnival",
  "Department", "Ministry", "Bureau", "Office", "Authority",
  "Corporation", "Company", "Group", "Network",
  "North", "South", "East", "West", "Central",
  "New", "Old", "Upper", "Lower", "Greater", "Inner", "Outer",
  "Royal", "National", "Australian", "Victorian", "New",
]);

function containsPersonDisqualifier(words) {
  return words.some(w => NOT_A_PERSON_WORDS.has(w));
}

// ── Classification function ──────────────────────────────────────────────────

function classify(name) {
  // Rule 1 & 2: Honorific / parenthetical title → people
  if (HONORIFIC_RE.test(name)) return "people";

  // Rule 3: Known publications
  if (KNOWN_PUBLICATIONS.has(name)) return "publications";

  // Rule 4: Organisation keywords in name
  if (ORG_KEYWORDS_RE.test(name)) return "organisations";
  if (ORG_END_RE.test(name)) return "organisations";

  // Rule 5: Year-prefixed name → event
  if (EVENT_YEAR_PREFIX_RE.test(name)) return "events";

  // Rule 6: Event keywords
  if (EVENT_KEYWORDS_RE.test(name)) return "events";

  // Rule 7: Geographic keywords
  if (PLACE_KEYWORDS_RE.test(name)) return "places";

  // Rule 8: Known Australian states / cities / suburbs
  if (AUSTRALIAN_STATES.has(name)) return "places";
  if (KNOWN_PLACES.has(name)) return "places";

  // Rule 9: Person-name pattern
  const words = name.split(/\s+/);
  if (
    words.length >= 2 &&
    words.every(w => /^[A-Z'"]/.test(w) || /^(von|van|de|du|di|O'|Mac|Mc|Jr\.|Sr\.)$/i.test(w)) &&
    !containsPersonDisqualifier(words)
  ) {
    return "people";
  }

  // Rule 10: Default
  return "subjects";
}

// ── Main ─────────────────────────────────────────────────────────────────────

function main() {
  const raw = fs.readFileSync(TOPICS_FILE, "utf8");
  const { data, content } = matter(raw);
  const topics = data.topics || [];

  const stats = { people: 0, places: 0, organisations: 0, events: 0, publications: 0, subjects: 0 };
  let preserved = 0;
  let classified = 0;

  const updated = topics.map(entry => {
    if (!entry || !entry.name) return entry;

    if (entry.entity_type) {
      preserved++;
      return entry;
    }

    const type = classify(entry.name);
    stats[type]++;
    classified++;

    const out = { name: entry.name, entity_type: type };
    if (entry.description) out.description = entry.description;
    return out;
  });

  const frontmatter = yaml.dump({ topics: updated }, { lineWidth: -1 });
  const body = `---\n${frontmatter}---\n${content}`;
  fs.writeFileSync(TOPICS_FILE, body);

  console.log(`\nEntity classification complete.`);
  console.log(`  Preserved existing classifications: ${preserved}`);
  console.log(`  Newly classified: ${classified}`);
  console.log(`\n  Breakdown of newly classified:`);
  for (const [type, count] of Object.entries(stats)) {
    if (count) console.log(`    ${type}: ${count}`);
  }
}

main();
