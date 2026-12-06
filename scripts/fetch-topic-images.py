#!/usr/bin/env python3
"""
Fetch CC-licensed images for the top 100 topics from Wikimedia Commons.

Usage:
  python3 scripts/fetch-topic-images.py
  python3 scripts/fetch-topic-images.py --dry-run
  python3 scripts/fetch-topic-images.py --topic "Melbourne"

Downloads the highest available version to src/images/topics/originals/<slug>.jpg
and writes a 500px-wide thumbnail to src/images/topics/<slug>.jpg.
Attribution is accumulated in src/images/topics/attribution.json.

Full-size originals are gitignored; thumbnails and attribution.json are committed.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

BASE_DIR  = os.path.join(os.path.dirname(__file__), '..', 'src', 'images', 'topics')
ORIG_DIR  = os.path.join(BASE_DIR, 'originals')
ATTR_FILE = os.path.join(BASE_DIR, 'attribution.json')
THUMB_W   = 500
UA        = 'KeithDunstanArchive/1.0 (jack@dunsta.net)'
WC_API    = 'https://commons.wikimedia.org/w/api.php'
TROVE_API = 'https://api.trove.nla.gov.au/v3/result'
FLICKR_API = 'https://api.flickr.com/services/rest'
MV_API    = 'https://collections.museumsvictoria.com.au/api'


def _load_dotenv():
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if not os.path.exists(env_path):
        return
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_dotenv()

TROVE_KEY  = os.getenv('TROVE_API_KEY', '')
FLICKR_KEY = os.getenv('FLICKR_KEY', '')

# Top 100 topics with optional search overrides.
# Fields: topic (display name), slug (optional filename stem), search (optional WC query)
TOPICS = [
    {'topic': 'Melbourne'},
    {'topic': 'Henry Bolte',               'search': 'Henry Bolte Victorian Premier'},
    {'topic': 'Melbourne Cricket Ground'},
    {'topic': 'Victoria',                  'slug': 'victoria-australia',      'search': 'Victoria Australia state'},
    {'topic': 'Sydney'},
    {'topic': 'Collins Street',            'search': 'Collins Street Melbourne'},
    {'topic': 'Robert Menzies'},
    {'topic': 'Toorak',                    'search': 'Toorak Melbourne suburb'},
    {'topic': 'St Kilda',                  'slug': 'st-kilda',                'search': 'St Kilda Melbourne suburb'},
    {'topic': 'The Argus',                 'search': 'The Argus newspaper Melbourne'},
    {'topic': 'Australian Rules Football', 'search': 'Australian rules football VFL'},
    {'topic': 'Victorian Football League', 'search': 'Victorian Football League VFL'},
    {'topic': 'Barry Humphries'},
    {'topic': 'Collingwood',               'search': 'Collingwood Football Club Melbourne'},
    {'topic': 'Melbourne Cup'},
    {'topic': 'Bourke Street',             'search': 'Bourke Street Melbourne'},
    {'topic': 'Carlton',                   'slug': 'carlton-melbourne',       'search': 'Carlton Melbourne suburb'},
    {'topic': 'New South Wales'},
    {'topic': 'Ballarat'},
    {'topic': 'Flemington Racecourse'},
    {'topic': 'Ned Kelly'},
    {'topic': 'Queensland',               'search': 'Queensland Brisbane city skyline Australia state'},
    {'topic': 'Moomba',                    'search': 'Moomba festival Melbourne'},
    {'topic': 'Harold Holt'},
    {'topic': 'Carlton and United Breweries', 'search': 'Carlton United Breweries Melbourne'},
    {'topic': 'Adelaide'},
    {'topic': 'Melbourne Cricket Club'},
    {'topic': 'Robin Boyd',                'search': 'Robin Boyd architect Melbourne'},
    {'topic': 'South Yarra',               'search': 'South Yarra Melbourne suburb'},
    {'topic': 'Gough Whitlam'},
    {'topic': 'Cricket',                   'search': 'Cricket sport Australia'},
    {'topic': 'Wine',                      'search': 'Australian wine Victoria vineyard'},
    {'topic': 'Victoria Racing Club',      'search': 'Victoria Racing Club Flemington'},
    {'topic': 'Ron Barassi'},
    {'topic': 'National Trust',            'search': 'National Trust Australia heritage Melbourne'},
    {'topic': 'Brisbane',                  'search': 'Brisbane city skyline Story Bridge Queensland'},
    {'topic': 'Fitzroy',                   'slug': 'fitzroy-melbourne',       'search': 'Fitzroy Melbourne suburb'},
    {'topic': 'Don Bradman'},
    {'topic': 'Arthur Rylah',              'search': 'Arthur Rylah Victorian politician'},
    {'topic': 'The Age',                   'search': 'The Age newspaper Melbourne'},
    {'topic': 'The Herald',                'search': 'The Herald newspaper Melbourne Sun'},
    {'topic': 'Canberra'},
    {'topic': 'National Gallery of Victoria'},
    {'topic': 'Myer',                      'search': 'Myer department store Melbourne'},
    {'topic': 'Monash University'},
    {'topic': 'Melbourne Grammar'},
    {'topic': 'Southern Cross Hotel',      'search': 'Southern Cross Hotel Melbourne'},
    {'topic': 'Swanston Street',           'search': 'Swanston Street Melbourne'},
    {'topic': 'Qantas'},
    {'topic': 'North Melbourne Football Club'},
    {'topic': 'Exhibition Building',       'search': 'Royal Exhibition Building Melbourne'},
    {'topic': 'Flemington',                'search': 'Flemington suburb Melbourne'},
    {'topic': 'Bob Hawke'},
    {'topic': 'Geelong Grammar'},
    {'topic': 'Maurice Nathan',            'search': 'Maurice Nathan Melbourne retailer'},
    {'topic': 'Nellie Melba'},
    {'topic': 'Tasmania',                  'search': 'Hobart Tasmania harbour'},
    {'topic': 'Melbourne Punch',           'search': 'Melbourne Punch magazine newspaper'},
    {'topic': 'Sun News-Pictorial',        'search': 'Sun News-Pictorial Melbourne Herald Sun'},
    {'topic': 'Yarra River'},
    {'topic': 'Phar Lap'},
    {'topic': 'Bendigo'},
    {'topic': 'Sydney Morning Herald'},
    {'topic': 'The Bulletin',              'search': 'The Bulletin magazine Australia'},
    {'topic': 'Portsea',                   'search': 'Portsea Victoria beach'},
    {'topic': 'Richmond',                  'slug': 'richmond-melbourne',      'search': 'Richmond Melbourne suburb'},
    {'topic': 'Arthur Calwell'},
    {'topic': 'Richmond Football Club'},
    {'topic': 'Melbourne City Council',    'search': 'Melbourne City Council town hall'},
    {'topic': 'Dick Hamer',                'search': 'Dick Hamer Victorian Premier'},
    {'topic': 'New York',                  'search': 'New York City Manhattan skyline skyscrapers'},
    {'topic': 'Essendon',                  'slug': 'essendon-melbourne',      'search': 'Essendon Melbourne suburb'},
    {'topic': 'Flinders Street Station'},
    {'topic': 'Albury',                    'search': 'Albury New South Wales city'},
    {'topic': 'Young and Jacksons Hotel',  'search': 'Young and Jacksons Hotel Melbourne'},
    {'topic': 'Regent Theatre',            'search': 'Regent Theatre Melbourne Collins Street'},
    {'topic': 'Whelan the Wrecker',        'search': 'Whelan Wrecker Melbourne demolition'},
    {'topic': 'South Australia'},
    {'topic': 'Geelong Grammar School'},
    {'topic': 'Melbourne Club',            'search': 'Melbourne Club Collins Street gentlemens'},
    {'topic': 'Prahran',                   'search': 'Prahran Melbourne suburb'},
    {'topic': 'Melbourne University',      'search': 'University of Melbourne'},
    {'topic': 'Menzies Hotel',             'search': 'Menzies Hotel Melbourne'},
    {'topic': 'Chloe',                     'search': 'Chloe painting Young Jacksons Melbourne'},
    {'topic': 'Scotch College',            'search': 'Scotch College Melbourne'},
    {'topic': 'Surfers Paradise'},
    {'topic': 'Melbourne Football Club',   'search': 'Melbourne Football Club AFL Demons historical'},
    {'topic': 'Carlton Football Club'},
    {'topic': 'Billy Hughes'},
    {'topic': 'Essendon Airport'},
    {'topic': 'Geelong'},
    {'topic': 'Collingwood Football Club'},
    {'topic': 'RAAF',                      'search': 'Royal Australian Air Force RAAF'},
    {'topic': 'Len Evans',                 'search': 'Len Evans Australian winemaker Hunter Valley'},
    {'topic': 'Australian Labor Party'},
    {'topic': 'Arthur Boyd',               'search': 'Arthur Boyd Australian painter'},
    {'topic': 'Sidney Nolan'},
    {'topic': 'Eric Westbrook',            'search': 'Eric Westbrook National Gallery Victoria'},
    # Ranks 101-500 (deduplicated, filtered)
    {'topic': 'Perth',                     'search': 'Perth Western Australia city skyline Swan River'},
    {'topic': 'Pentridge',                 'search': 'Pentridge Prison Melbourne Coburg'},
    {'topic': 'Walkabout Magazine',        'search': 'Walkabout Magazine Australia travel'},
    {'topic': 'Camberwell',                'search': 'Camberwell Melbourne suburb'},
    {'topic': 'Rutherglen',                'search': 'Rutherglen Victoria wine region'},
    {'topic': 'Hoyts',                     'search': 'Hoyts cinema Melbourne Australia'},
    {'topic': 'Milawa',                    'search': 'Milawa Victoria wine Brown Brothers'},
    {'topic': 'Darwin',                    'search': 'Darwin Northern Territory Australia city'},
    {'topic': 'Ansett Airlines',           'slug': 'ansett',                  'search': 'Ansett Airlines Australia aircraft'},
    {'topic': 'Echuca',                    'search': 'Echuca Victoria Murray River'},
    {'topic': 'Georges',                   'slug': 'georges',                 'search': 'Georges department store Melbourne Collins Street'},
    {'topic': 'Tattersalls',               'search': 'Tattersalls Club Melbourne betting'},
    {'topic': 'Warrnambool',               'search': 'Warrnambool Victoria coastal city'},
    {'topic': 'Castlemaine',               'search': 'Castlemaine Victoria goldfields'},
    {'topic': 'Kalgoorlie',                'search': 'Kalgoorlie Western Australia goldfields'},
    {'topic': 'Kooyong',                   'search': 'Kooyong tennis Melbourne suburb'},
    {'topic': 'Aborigines',                'search': 'Aboriginal Australians indigenous people'},
    {'topic': 'Mildura',                   'search': 'Mildura Victoria Murray River'},
    {'topic': 'Hobart',                    'search': 'Hobart Tasmania harbour city'},
    {'topic': 'Beechworth',                'search': 'Beechworth Victoria historic town'},
    {'topic': 'GTV-9',                     'search': 'GTV-9 Melbourne television channel Nine Network'},
    {'topic': 'The Advertiser',            'search': 'The Advertiser newspaper Adelaide South Australia'},
    {'topic': 'Joan Sutherland',           'search': 'Joan Sutherland opera singer Australia'},
    {'topic': 'John Gorton',               'search': 'John Gorton Australian Prime Minister'},
    {'topic': 'Sydney Opera House'},
    {'topic': 'Norman Lindsay',            'search': 'Norman Lindsay Australian artist Magic Pudding'},
    {'topic': 'Captain Cook',              'search': 'Captain James Cook explorer Australia'},
    {'topic': 'W. G. Grace',              'search': 'W.G. Grace cricketer England Victorian era'},
    {'topic': 'Princess Theatre',          'search': 'Princess Theatre Melbourne'},
    {'topic': 'Western Australia'},
    {'topic': 'Fosters Lager',             'search': 'Fosters Lager beer Australia'},
    {'topic': 'Toowoomba',                 'search': 'Toowoomba Queensland city'},
    {'topic': 'Graham Kennedy',            'search': 'Graham Kennedy Australian television host'},
    {'topic': 'Alfred Deakin',             'search': 'Alfred Deakin Australian Prime Minister'},
    {'topic': 'Jolimont',                  'search': 'Jolimont Melbourne suburb'},
    {'topic': 'Malvern',                   'search': 'Malvern Melbourne suburb'},
    {'topic': 'Ian Johnson',               'search': 'Ian Johnson cricketer Australia captain'},
    {'topic': 'Victorian Railways',        'search': 'Victorian Railways train Melbourne'},
    {'topic': 'Marie Dunstan',             'search': 'Marie Dunstan Melbourne'},
    {'topic': 'Lou Richards',              'search': 'Lou Richards Collingwood footballer'},
    {'topic': 'Windsor Hotel',             'search': 'Windsor Hotel Melbourne Spring Street'},
    {'topic': 'John Wren',                 'search': 'John Wren Melbourne businessman'},
    {'topic': 'Percy Cerutty',             'search': 'Percy Cerutty athletics coach Australia'},
    {'topic': 'Malvern Star',              'search': 'Malvern Star bicycle brand Australia'},
    {'topic': 'Lorne',                     'search': 'Lorne Victoria beach Great Ocean Road'},
    {'topic': 'CSIRO',                     'search': 'CSIRO Commonwealth Scientific Industrial Research Organisation Australia'},
    {'topic': 'BOAC',                      'search': 'British Overseas Airways Corporation BOAC aircraft'},
    {'topic': 'Seppelts',                  'search': 'Seppelts winery Victoria South Australia'},
    {'topic': 'TAA',                       'search': 'Trans-Australia Airlines TAA'},
    {'topic': 'Albert Tucker',             'search': 'Albert Tucker Australian painter'},
    {'topic': 'John Pascoe Fawkner',       'search': 'John Pascoe Fawkner Melbourne founder'},
    {'topic': "St Paul's Cathedral",       'search': "St Paul's Cathedral Melbourne"},
    {'topic': 'South Melbourne Football Club', 'search': 'South Melbourne Football Club AFL Swans'},
    {'topic': 'Jeff Hook',                 'search': 'Jeff Hook cartoonist Melbourne Herald'},
    {'topic': 'Anti-Football League',      'search': 'Anti-Football League Melbourne satire'},
    {'topic': 'Rohan Delacombe',           'search': 'Rohan Delacombe Governor Victoria'},
    {'topic': 'Mornington Peninsula',      'search': 'Mornington Peninsula Victoria'},
    {'topic': 'Albert Park',               'search': 'Albert Park Melbourne lake suburb'},
    {'topic': 'Port Phillip Bay',          'search': 'Port Phillip Bay Melbourne Victoria'},
    {'topic': 'Melbourne Gaol',            'search': 'Melbourne Gaol Old Melbourne Gaol historic'},
    {'topic': 'Reg Ansett',                'search': 'Reginald Ansett Ansett Airlines founder'},
    {'topic': 'Fitzroy Football Club',     'search': 'Fitzroy Football Club VFL AFL'},
    {'topic': 'Bondi',                     'search': 'Bondi Beach Sydney'},
    {'topic': 'Manly',                     'search': 'Manly Beach Sydney'},
    {'topic': 'Donald Horne',              'search': 'Donald Horne Lucky Country author'},
    {'topic': 'Fitzroy Gardens',           'search': 'Fitzroy Gardens Melbourne Captain Cooks Cottage'},
    {'topic': 'The Beatles',               'search': 'The Beatles rock band'},
    {'topic': 'Stanley Bruce',             'search': 'Stanley Bruce Australian Prime Minister'},
    {'topic': "J. C. Williamson's",       'slug': 'jc-williamsons',          'search': "J.C. Williamson theatrical company Australia"},
    {'topic': 'Duke of Edinburgh',         'search': 'Duke of Edinburgh Prince Philip royal visit Australia'},
    {'topic': 'East Melbourne',            'search': 'East Melbourne suburb Victoria'},
    {'topic': 'Elizabeth Street',          'search': 'Elizabeth Street Melbourne'},
    {'topic': 'Spencer Street Station',    'search': 'Spencer Street Station Melbourne Southern Cross'},
    {'topic': 'John Batman',               'search': 'John Batman Melbourne founder explorer'},
    {'topic': 'Jules Lefebvre',            'search': 'Jules Lefebvre French painter Chloe'},
    {'topic': "Her Majesty's Theatre",    'slug': 'her-majestys-theatre',    'search': "Her Majesty's Theatre Melbourne"},
    {'topic': 'Hubert Opperman',           'search': 'Hubert Opperman cyclist politician Australia'},
    {'topic': 'Prince Philip',             'search': 'Prince Philip Duke Edinburgh royal'},
    {'topic': 'Brian Dixon',               'search': 'Brian Dixon South Melbourne footballer politician'},
    {'topic': 'Jean Shrimpton',            'search': 'Jean Shrimpton Melbourne Cup 1965'},
    {'topic': 'Timbertop',                 'search': 'Timbertop Geelong Grammar School'},
    {'topic': 'China',                     'search': 'China country Asia'},
    {'topic': 'Board of Works',            'search': 'Melbourne Metropolitan Board of Works'},
    {'topic': 'Laverton',                  'search': 'Laverton Melbourne RAAF base suburb'},
    {'topic': 'Kew',                       'search': 'Kew Melbourne suburb'},
    {'topic': 'Gallipoli',                 'search': 'Gallipoli World War One Anzac Turkey'},
    {'topic': 'Essendon Football Club',    'search': 'Essendon Football Club VFL AFL Bombers'},
    {'topic': 'Sidney Myer Music Bowl',    'search': 'Sidney Myer Music Bowl Melbourne Kings Domain'},
    {'topic': 'Prince Charles',            'search': 'Prince Charles King Charles III royal visit Australia'},
    {'topic': 'California',               'search': 'California United States America'},
    {'topic': 'Cairns',                    'search': 'Cairns Queensland tropical city'},
    {'topic': 'St Kilda Football Club',    'search': 'St Kilda Football Club VFL AFL Saints'},
    {'topic': 'Totalisator Agency Board',  'slug': 'tab',                     'search': 'TAB Totalisator Agency Board Victoria betting'},
    {'topic': 'Holden',                    'search': 'Holden car automobile Australia'},
    {'topic': 'Moonee Ponds',              'search': 'Moonee Ponds Melbourne suburb'},
    {'topic': 'Harry Seidler',             'search': 'Harry Seidler architect Australia'},
    {'topic': 'Anthony Trollope',          'search': 'Anthony Trollope Victorian novelist author'},
    {'topic': 'Botany Bay',                'search': 'Botany Bay Sydney Captain Cook Australia'},
    {'topic': 'Patrick White',             'search': 'Patrick White Nobel Prize Australian author'},
    {'topic': 'Rupert Murdoch',            'search': 'Rupert Murdoch media magnate News Corporation'},
    {'topic': 'Douglas Wilkie',            'search': 'Douglas Wilkie journalist Melbourne Herald'},
    {'topic': 'Adelaide Festival of Arts', 'search': 'Adelaide Festival of Arts South Australia'},
    {'topic': 'Clem Hill',                 'search': 'Clem Hill cricketer Australia Ashes'},
    {'topic': 'Queen Victoria',            'search': 'Queen Victoria British monarch portrait'},
    {'topic': 'Victor Trumper',            'search': 'Victor Trumper cricketer Australia Ashes'},
    {'topic': 'Fred Spofforth',            'search': 'Fred Spofforth cricketer Australia Demon bowler'},
    {'topic': 'Edmund Barton',             'search': 'Edmund Barton first Prime Minister Australia'},
    {'topic': 'Eastern Market',            'search': 'Eastern Market Melbourne historic'},
    {'topic': 'Keith Murdoch',             'search': 'Keith Murdoch journalist Melbourne Herald'},
    {'topic': '6 O\'Clock Swill',         'slug': 'six-oclock-swill',        'search': "six o'clock swill Melbourne hotel closing time"},
    {'topic': 'Ian Turner',                'search': 'Ian Turner Australian historian labour'},
    {'topic': 'Hugh D. McIntosh',         'slug': 'hugh-mcintosh',           'search': 'Hugh D McIntosh boxing promoter Australia'},
    {'topic': 'Davis Cup',                 'search': 'Davis Cup tennis Australia'},
    {'topic': 'Frank Sedgman',             'search': 'Frank Sedgman tennis champion Australia'},
    {'topic': 'Lord Casey',                'search': 'Lord Casey Richard Casey Governor-General Australia'},
    {'topic': 'Queen Elizabeth II',        'search': 'Queen Elizabeth II royal visit Australia'},
    {'topic': 'All Saints Winery',         'search': 'All Saints Winery Rutherglen Victoria'},
    {'topic': 'Paul Keating',              'search': 'Paul Keating Australian Prime Minister Labor'},
    {'topic': 'Exhibition Street',         'search': 'Exhibition Street Melbourne'},
    {'topic': 'Squizzy Taylor',            'search': 'Squizzy Taylor Melbourne gangster'},
    {'topic': 'Bill Lawry',                'search': 'Bill Lawry cricketer Australia captain'},
    {'topic': 'Gold Coast',                'search': 'Gold Coast Queensland beach city'},
    {'topic': 'Edna Everage',              'search': 'Edna Everage Dame Edna Barry Humphries'},
    {'topic': '1956 Olympic Games',        'search': '1956 Melbourne Olympic Games'},
    {'topic': 'Barry McKenzie',            'search': 'Barry McKenzie film Barry Humphries'},
    {'topic': 'John Norton',               'search': 'John Norton Australian newspaper proprietor Truth'},
    {'topic': 'Henry Lawson',              'search': 'Henry Lawson Australian bush poet author'},
    {'topic': 'Marcus Clarke',             'search': 'Marcus Clarke For the Term of His Natural Life author Melbourne'},
    {'topic': 'David Jones',               'search': 'David Jones department store Australia'},
    {'topic': 'Malcolm Muggeridge',        'search': 'Malcolm Muggeridge British journalist author'},
    {'topic': 'Robert Helpmann',           'search': 'Robert Helpmann dancer choreographer Australia'},
    {'topic': 'Tivoli Theatre',            'search': 'Tivoli Theatre Melbourne Collins Street'},
    {'topic': 'H. H. Stephenson',         'search': 'H.H. Stephenson cricketer first English tour Australia'},
    {'topic': 'Ranjitsinhji',              'search': 'Ranjitsinhji Sussex cricketer India England Victorian era'},
    {'topic': 'Burke and Wills',           'search': 'Burke and Wills expedition Australia exploration'},
    {'topic': 'South Melbourne',           'search': 'South Melbourne suburb'},
    {'topic': 'Port Phillip',              'search': 'Port Phillip Melbourne founding settlement Victoria'},
    {'topic': 'Abbotsford',               'search': 'Abbotsford Melbourne suburb'},
    {'topic': 'Wesley College',            'search': 'Wesley College Melbourne school'},
    {'topic': 'Keith Miller',              'search': 'Keith Miller cricketer Australia all-rounder'},
    {'topic': 'Harold Larwood',            'search': 'Harold Larwood cricketer England bodyline'},
    {'topic': 'Fred Williams',             'search': 'Fred Williams Australian landscape painter'},
    {'topic': 'Brown Brothers of Milawa', 'search': 'Brown Brothers Milawa winery Victoria'},
    {'topic': 'Chateau Tahbilk',           'search': 'Chateau Tahbilk winery Victoria'},
    {'topic': 'Jimmy Watson',              'search': 'Jimmy Watson wine Melbourne restaurant Carlton'},
    {'topic': 'William Dunstan VC',        'search': 'William Dunstan Victoria Cross Gallipoli'},
    {'topic': "St Patrick's Cathedral",   'search': "St Patrick's Cathedral Melbourne Catholic"},
    {'topic': 'Hawthorn Football Club',    'search': 'Hawthorn Football Club VFL AFL Hawks'},
    {'topic': 'John Landy',                'search': 'John Landy miler athlete Australia four-minute mile'},
    {'topic': 'Ron Clarke',                'search': 'Ron Clarke distance runner Australia athletics'},
    {'topic': 'Bruce Small',               'search': 'Bruce Small Mayor St Kilda Gold Coast'},
    {'topic': 'Camperdown',                'search': 'Camperdown Victoria town western district'},
    {'topic': 'Joe Lyons',                 'search': 'Joe Lyons Australian Prime Minister Labor UAP'},
    {'topic': 'St Kilda Road',             'search': 'St Kilda Road Melbourne boulevard'},
    {'topic': 'James Munro',               'search': 'James Munro Melbourne mayor premier Victoria'},
    {'topic': 'Penfolds',                  'search': 'Penfolds winery South Australia Grange'},
    {'topic': 'Telecom',                   'search': 'Telecom Australia telecommunications'},
    {'topic': 'Sorrento',                  'search': 'Sorrento Victoria beach Mornington Peninsula'},
    {'topic': 'Dandenong',                 'search': 'Dandenong Melbourne suburb ranges'},
    {'topic': 'San Francisco',             'search': 'San Francisco California United States'},
    {'topic': 'Queenscliff',               'search': 'Queenscliff Victoria Fort historic bay'},
    {'topic': 'Lilydale',                  'search': 'Lilydale Victoria town Yarra Valley'},
    {'topic': 'Daniel Mannix',             'search': 'Daniel Mannix Archbishop Melbourne Catholic'},
    {'topic': 'Australian Broadcasting Commission', 'search': 'Australian Broadcasting Commission ABC Australia'},
    {'topic': 'Bob Dalziel',               'search': 'Bob Dalziel Melbourne journalist Herald'},
    {'topic': 'Courage Brewery',           'search': 'Courage Brewery beer United Kingdom'},
    {'topic': 'BLF',                       'search': 'Builders Labourers Federation BLF Australia'},
    {'topic': 'Ashes',                     'search': 'The Ashes cricket England Australia'},
]


def slugify(s):
    s = s.lower()
    s = re.sub(r"[''']", '', s)
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')


def api_get(params):
    params['format'] = 'json'
    url = WC_API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


# Preferred era: images originally created within this range score higher
ERA_START = 1950
ERA_END   = 2000


def wc_search(query, limit=10):
    data = api_get({'action': 'query', 'list': 'search',
                    'srsearch': query, 'srnamespace': '6', 'srlimit': str(limit)})
    return [r['title'] for r in data.get('query', {}).get('search', [])]


def _extract_year(meta):
    """Return best-guess year from extmetadata, or None."""
    for field in ('DateTimeOriginal', 'DateTime', 'DateTimeDigitized'):
        val = str(meta.get(field, {}).get('value') or '')
        m = re.search(r'\b(1[89]\d\d|200[0-5])\b', val)
        if m:
            return int(m.group(1))
    return None


def wc_file_info(title):
    data = api_get({'action': 'query', 'titles': title,
                    'prop': 'imageinfo',
                    'iiprop': 'url|mime|size|extmetadata',
                    'iiurlwidth': '2000'})
    pages = data.get('query', {}).get('pages', {})
    page = next(iter(pages.values()), None)
    if not page or 'imageinfo' not in page:
        return None
    ii = page['imageinfo'][0]
    meta = ii.get('extmetadata', {})

    license_ = (meta.get('LicenseShortName', {}).get('value')
                or meta.get('License', {}).get('value')
                or 'Unknown')
    if not re.match(r'^(CC|Public.?Domain|PD)', license_, re.I):
        return None  # skip non-free

    def clean(s):
        return re.sub(r'<[^>]+>', '', s or '').strip()

    author = (clean(meta.get('Artist', {}).get('value'))
              or clean(meta.get('Credit', {}).get('value'))
              or 'Unknown')
    page_url = f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
    year = _extract_year(meta)

    return {
        'url':        ii['url'],
        'mime':       ii.get('mime', ''),
        'license':    license_,
        'licenseUrl': meta.get('LicenseUrl', {}).get('value', ''),
        'author':     author,
        'source':     page_url,
        'title':      title,
        'year':       year,
        'inEra':      year is not None and ERA_START <= year <= ERA_END,
    }


def _year_from_str(s):
    """Return first plausible year from string, or None."""
    m = re.search(r'\b(1[89]\d\d|200[0-5])\b', str(s or ''))
    return int(m.group(1)) if m else None


def _cc_license(raw):
    """Return normalised license string if CC/PD, else None."""
    s = str(raw or '')
    if re.match(r'^(CC[\s\-]|Creative Commons|Public.?Domain|PD|No known copyright|CC0)', s, re.I):
        return s
    return None


def trove_search(query, limit=5):
    """Search Trove picture zone for CC-licensed images."""
    if not TROVE_KEY:
        return []
    params = {
        'q':        query,
        'category': 'picture',
        'encoding': 'json',
        'n':        str(limit),
        'key':      TROVE_KEY,
    }
    url = TROVE_API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f'    trove warn: {e}')
        return []

    works = (data.get('category', [{}])[0]
                 .get('records', {})
                 .get('work', []))
    results = []
    for w in works:
        rights = w.get('rights', [])
        license_ = None
        for r in (rights if isinstance(rights, list) else [rights]):
            license_ = _cc_license(r)
            if license_:
                break
        if not license_:
            continue

        identifiers = w.get('identifier', [])
        img_url = None
        # Prefer fulltext URL (may point to a larger image); fall back to thumbnail
        for preferred in ('fulltext', 'thumbnail'):
            for ident in identifiers:
                if ident.get('linktype') == preferred:
                    candidate = ident.get('value', '')
                    if re.search(r'\.(jpe?g|png)(\?|$)', candidate, re.I) or 'nla.gov.au' in candidate:
                        img_url = candidate
                        break
            if img_url:
                break

        if not img_url:
            continue

        # For NLA thumbnail URLs (…-t.jpg), try the larger version
        larger = re.sub(r'-t(\.(jpe?g|png))$', r'\1', img_url)
        if larger != img_url:
            img_url = larger

        year = _year_from_str(w.get('date', ''))
        results.append({
            'url':        img_url,
            'mime':       'image/jpeg',
            'license':    license_,
            'licenseUrl': '',
            'author':     ', '.join(w.get('contributor', [])) or 'Trove/NLA',
            'source':     w.get('troveUrl', ''),
            'title':      w.get('title', ''),
            'year':       year,
            'inEra':      year is not None and ERA_START <= year <= ERA_END,
        })
    return results


def flickr_search(query, limit=5):
    """Search Flickr Commons (all items have no known copyright restrictions)."""
    if not FLICKR_KEY:
        return []
    params = {
        'method':         'flickr.photos.search',
        'api_key':        FLICKR_KEY,
        'text':           query,
        'is_commons':     '1',
        'sort':           'relevance',
        'per_page':       str(limit),
        'format':         'json',
        'nojsoncallback': '1',
        'extras':         'date_taken,owner_name,url_l,url_o',
    }
    url = FLICKR_API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f'    flickr warn: {e}')
        return []

    photos = data.get('photos', {}).get('photo', [])
    results = []
    for p in photos:
        img_url = (p.get('url_l') or p.get('url_o')
                   or f'https://farm{p["farm"]}.staticflickr.com/{p["server"]}/{p["id"]}_{p["secret"]}_b.jpg')
        year = _year_from_str(p.get('datetaken', ''))
        source_url = f'https://www.flickr.com/photos/{p["owner"]}/{p["id"]}'
        results.append({
            'url':        img_url,
            'mime':       'image/jpeg',
            'license':    'No known copyright restrictions',
            'licenseUrl': '',
            'author':     p.get('ownername', 'Unknown'),
            'source':     source_url,
            'title':      p.get('title', ''),
            'year':       year,
            'inEra':      year is not None and ERA_START <= year <= ERA_END,
        })
    return results


def mv_search(query, limit=5):
    """Search Museums Victoria Collections (CC BY 4.0 / Public Domain)."""
    params = {'q': query, 'type': 'image', 'perpage': str(limit)}
    url = MV_API + '/search?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f'    mv warn: {e}')
        return []

    results = []
    for item in data:
        licence = item.get('licence') or {}
        if isinstance(licence, str):
            licence = {'name': licence, 'url': ''}
        license_ = _cc_license(licence.get('name', ''))
        if not license_:
            continue

        media = item.get('media', [])
        if not media:
            continue
        img_url = media[0].get('large') or media[0].get('medium') or media[0].get('small')
        if not img_url:
            continue

        prod_dates = item.get('productionDates', [])
        date_str = prod_dates[0].get('date', '') if prod_dates else ''
        year = _year_from_str(date_str)

        item_id = item.get('id', '')
        source_url = f'https://collections.museumsvictoria.com.au/{item_id}'
        results.append({
            'url':        img_url,
            'mime':       'image/jpeg',
            'license':    license_,
            'licenseUrl': licence.get('url', ''),
            'author':     'Museums Victoria',
            'source':     source_url,
            'title':      item.get('displayTitle', ''),
            'year':       year,
            'inEra':      year is not None and ERA_START <= year <= ERA_END,
        })
    return results


def find_image(query):
    """
    Search for a CC-licensed image. Sources tried in order:
      1. Wikimedia Commons (era-biased search first, then plain)
      2. Trove picture zone (if TROVE_API_KEY set)
      3. Flickr Commons (if FLICKR_KEY set)
      4. Museums Victoria Collections
    Returns the first in-era image; falls back to any CC image.
    """
    decade_terms = '1950s 1960s 1970s 1980s 1990s'
    era_query    = f'{query} ({decade_terms})'

    candidates = []
    seen = set()
    for q in (era_query, query):
        for title in wc_search(q, limit=10):
            if title in seen:
                continue
            seen.add(title)
            if not re.search(r'\.(jpe?g|png|webp)$', title, re.I):
                continue
            try:
                info = wc_file_info(title)
                if info:
                    candidates.append(info)
            except Exception as e:
                print(f'    warn: {e}')
        # Stop early once we have at least one in-era candidate
        if any(c['inEra'] for c in candidates):
            break

    if candidates:
        in_era = [c for c in candidates if c['inEra']]
        if in_era:
            print(f'    era match (WC): {in_era[0]["year"]}')
            return in_era[0]
        # WC had results but none in-era — keep them as fallback, still try other sources
        print(f'    WC: result found but outside era, trying fallbacks for in-era match…')

    if not candidates:
        print(f'    WC: no results, trying fallbacks…')

    for source_name, source_fn in [
        ('Trove',            lambda: trove_search(query)),
        ('Flickr Commons',   lambda: flickr_search(query)),
        ('Museums Victoria', lambda: mv_search(query)),
    ]:
        try:
            results = source_fn()
        except Exception as e:
            print(f'    {source_name} error: {e}')
            continue
        if not results:
            continue
        print(f'    {source_name}: {len(results)} candidate(s)')
        in_era = [c for c in results if c['inEra']]
        if in_era:
            print(f'    era match ({source_name}): {in_era[0]["year"]}')
            return in_era[0]
        candidates.extend(results)

    if not candidates:
        return None

    # No in-era image anywhere — return best available
    return candidates[0]


def download_file(url, dest_path):
    """Download url to dest_path using curl (reliable on macOS)."""
    result = subprocess.run(
        ['curl', '-sL', '--max-time', '60', '-A', UA, '-o', dest_path, url],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f'curl failed: {result.stderr}')


def make_thumbnail(src_path, dest_path, width=THUMB_W):
    """Create a 500px-wide JPEG thumbnail using sips (macOS built-in)."""
    # First copy to dest, then resize in-place with sips
    import shutil
    shutil.copy2(src_path, dest_path)
    result = subprocess.run(
        ['sips', '--resampleWidth', str(width), dest_path],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f'sips failed: {result.stderr}')


def process_topic(topic_def, dry_run=False):
    topic  = topic_def['topic']
    slug   = topic_def.get('slug') or slugify(topic)
    search = topic_def.get('search') or topic

    thumb_path = os.path.join(BASE_DIR, f'{slug}.jpg')
    orig_path  = os.path.join(ORIG_DIR, f'{slug}.jpg')

    if os.path.exists(thumb_path):
        print(f'  ✓ already have {slug}')
        return {'slug': slug, 'status': 'skipped'}

    print(f'  → searching: {search}')
    info = find_image(search)

    if not info:
        print(f'  ✗ no CC image found for "{topic}"')
        return {'slug': slug, 'status': 'not_found'}

    if dry_run:
        print(f'  [dry] would download: {info["url"]}')
        print(f'        license: {info["license"]} | author: {info["author"]}')
        return {'slug': slug, 'status': 'dry_run', 'info': info}

    print(f'  ↓ downloading {info["url"].split("/")[-1][:60]}')
    download_file(info['url'], orig_path)

    if not os.path.exists(orig_path) or os.path.getsize(orig_path) == 0:
        raise RuntimeError('downloaded file is empty')

    make_thumbnail(orig_path, thumb_path)
    print(f'  ✓ saved {slug}.jpg ({os.path.getsize(thumb_path)//1024}KB)')

    return {
        'slug':   slug,
        'status': 'ok',
        'topic':  topic,
        'attribution': {
            'title':        info['title'],
            'author':       info['author'],
            'license':      info['license'],
            'licenseUrl':   info['licenseUrl'],
            'source':       info['source'],
            'originalFile': f'originals/{slug}.jpg',
            'thumbFile':    f'{slug}.jpg',
            'year':         info.get('year'),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--topic', help='Process only this topic (display name or slug)')
    parser.add_argument('--override-search', help='Override the search query for --topic')
    parser.add_argument('--retry-flagged', action='store_true',
                        help='Re-mine all rejected/flagged topics that have an altSearch in review.json')
    args = parser.parse_args()

    os.makedirs(BASE_DIR, exist_ok=True)
    os.makedirs(ORIG_DIR, exist_ok=True)

    existing = {}
    if os.path.exists(ATTR_FILE):
        with open(ATTR_FILE) as f:
            existing = json.load(f)

    topics = TOPICS

    if args.retry_flagged:
        # Build topic list from review.json entries that have altSearch
        review_path = os.path.join(os.path.dirname(ATTR_FILE), 'review.json')
        reviews = {}
        if os.path.exists(review_path):
            with open(review_path) as f:
                reviews = json.load(f)
        retry = [(slug, r['altSearch']) for slug, r in reviews.items()
                 if r.get('status') in ('rejected', 'flagged') and r.get('altSearch')]
        topics = []
        slug_to_topic = {slugify(t.get('slug') or t['topic']): t for t in TOPICS}
        for slug, alt_search in retry:
            if slug in slug_to_topic:
                td = dict(slug_to_topic[slug])
                td['search'] = alt_search
                # Remove existing files so they get re-fetched
                thumb = os.path.join(BASE_DIR, f'{slug}.jpg')
                orig  = os.path.join(ORIG_DIR, f'{slug}.jpg')
                if os.path.exists(thumb): os.unlink(thumb)
                if os.path.exists(orig):  os.unlink(orig)
                topics.append(td)
        print(f'Re-mining {len(topics)} flagged/rejected topics with alt-search queries')
    elif args.topic:
        needle = slugify(args.topic)
        topics = [t for t in TOPICS
                  if slugify(t.get('slug') or t['topic']) == needle
                  or t['topic'] == args.topic]
        if args.override_search and topics:
            topics = [dict(t, search=args.override_search) for t in topics]

    saved = skipped = missing = 0

    for td in topics:
        print(f'\n[{td["topic"]}]')
        try:
            result = process_topic(td, dry_run=args.dry_run)
            if result['status'] == 'ok' and 'attribution' in result:
                existing[result['slug']] = result['attribution']
                with open(ATTR_FILE, 'w') as f:
                    json.dump(existing, f, indent=2)
                saved += 1
            elif result['status'] == 'skipped':
                skipped += 1
            else:
                missing += 1
        except Exception as e:
            print(f'  ✗ error: {e}')
            missing += 1
        time.sleep(0.3)  # polite API rate

    print(f'\n─── Done ───')
    print(f'  saved:   {saved}')
    print(f'  skipped: {skipped}')
    print(f'  missing: {missing}')


if __name__ == '__main__':
    main()
