#!/usr/bin/env python3
"""
Topic image review tool for the Keith Dunstan Archive.

Usage:
  python3 scripts/image-review-server.py          # start server + open browser
  python3 scripts/image-review-server.py --port 9000

Decisions are saved to src/images/topics/review.json.
Rejected/flagged entries with an alt-search suggestion can be re-mined with:
  python3 scripts/fetch-topic-images.py --retry-flagged
"""

import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT      = Path(__file__).parent.parent
BASE_DIR  = ROOT / 'src' / 'images' / 'topics'
ATTR_FILE = BASE_DIR / 'attribution.json'
REVIEW_FILE = BASE_DIR / 'review.json'
ARTICLES_GLOB = ROOT / 'src'

# All 100 topic slugs in article-frequency order, with display names
TOPICS = [
    ('melbourne',                   'Melbourne',                    582),
    ('henry-bolte',                 'Henry Bolte',                   93),
    ('melbourne-cricket-ground',    'Melbourne Cricket Ground',       83),
    ('victoria-australia',          'Victoria',                       82),
    ('sydney',                      'Sydney',                         71),
    ('collins-street',              'Collins Street',                 62),
    ('robert-menzies',              'Robert Menzies',                 54),
    ('toorak',                      'Toorak',                         51),
    ('st-kilda',                    'St Kilda',                       50),
    ('the-argus',                   'The Argus',                      49),
    ('australian-rules-football',   'Australian Rules Football',      46),
    ('victorian-football-league',   'Victorian Football League',      45),
    ('barry-humphries',             'Barry Humphries',                43),
    ('collingwood',                 'Collingwood',                    40),
    ('melbourne-cup',               'Melbourne Cup',                  34),
    ('bourke-street',               'Bourke Street',                  34),
    ('carlton-melbourne',           'Carlton',                        33),
    ('new-south-wales',             'New South Wales',                32),
    ('ballarat',                    'Ballarat',                       32),
    ('flemington-racecourse',       'Flemington Racecourse',          31),
    ('ned-kelly',                   'Ned Kelly',                      31),
    ('queensland',                  'Queensland',                     31),
    ('moomba',                      'Moomba',                         30),
    ('harold-holt',                 'Harold Holt',                    28),
    ('carlton-and-united-breweries','Carlton & United Breweries',     27),
    ('adelaide',                    'Adelaide',                       27),
    ('melbourne-cricket-club',      'Melbourne Cricket Club',         26),
    ('robin-boyd',                  'Robin Boyd',                     26),
    ('south-yarra',                 'South Yarra',                    26),
    ('gough-whitlam',               'Gough Whitlam',                  26),
    ('cricket',                     'Cricket',                        26),
    ('wine',                        'Wine',                           26),
    ('victoria-racing-club',        'Victoria Racing Club',           25),
    ('ron-barassi',                 'Ron Barassi',                    25),
    ('national-trust',              'National Trust',                 25),
    ('brisbane',                    'Brisbane',                       25),
    ('fitzroy-melbourne',           'Fitzroy',                        24),
    ('don-bradman',                 'Don Bradman',                    24),
    ('arthur-rylah',                'Arthur Rylah',                   23),
    ('the-age',                     'The Age',                        23),
    ('the-herald',                  'The Herald',                     22),
    ('canberra',                    'Canberra',                       22),
    ('national-gallery-of-victoria','National Gallery of Victoria',   21),
    ('myer',                        'Myer',                           21),
    ('monash-university',           'Monash University',              21),
    ('melbourne-grammar',           'Melbourne Grammar',              21),
    ('southern-cross-hotel',        'Southern Cross Hotel',           20),
    ('swanston-street',             'Swanston Street',                20),
    ('qantas',                      'Qantas',                         20),
    ('north-melbourne-football-club','North Melbourne FC',            20),
    ('exhibition-building',         'Exhibition Building',            19),
    ('flemington',                  'Flemington',                     19),
    ('bob-hawke',                   'Bob Hawke',                      19),
    ('geelong-grammar',             'Geelong Grammar',                19),
    ('maurice-nathan',              'Maurice Nathan',                 18),
    ('nellie-melba',                'Nellie Melba',                   18),
    ('tasmania',                    'Tasmania',                       18),
    ('melbourne-punch',             'Melbourne Punch',                17),
    ('sun-news-pictorial',          'Sun News-Pictorial',             17),
    ('yarra-river',                 'Yarra River',                    16),
    ('phar-lap',                    'Phar Lap',                       16),
    ('bendigo',                     'Bendigo',                        16),
    ('sydney-morning-herald',       'Sydney Morning Herald',          16),
    ('the-bulletin',                'The Bulletin',                   16),
    ('portsea',                     'Portsea',                        15),
    ('richmond-melbourne',          'Richmond',                       15),
    ('arthur-calwell',              'Arthur Calwell',                 15),
    ('richmond-football-club',      'Richmond Football Club',         15),
    ('melbourne-city-council',      'Melbourne City Council',         15),
    ('dick-hamer',                  'Dick Hamer',                     15),
    ('new-york',                    'New York',                       15),
    ('essendon-melbourne',          'Essendon',                       14),
    ('flinders-street-station',     'Flinders Street Station',        14),
    ('albury',                      'Albury',                         14),
    ('young-and-jacksons-hotel',    'Young & Jacksons Hotel',         14),
    ('regent-theatre',              'Regent Theatre',                 14),
    ('whelan-the-wrecker',          'Whelan the Wrecker',             14),
    ('south-australia',             'South Australia',                14),
    ('geelong-grammar-school',      'Geelong Grammar School',         14),
    ('melbourne-club',              'Melbourne Club',                 13),
    ('prahran',                     'Prahran',                        13),
    ('melbourne-university',        'Melbourne University',           13),
    ('menzies-hotel',               'Menzies Hotel',                  13),
    ('chloe',                       'Chloe',                          13),
    ('scotch-college',              'Scotch College',                 13),
    ('surfers-paradise',            'Surfers Paradise',               13),
    ('melbourne-football-club',     'Melbourne Football Club',        13),
    ('carlton-football-club',       'Carlton Football Club',          12),
    ('billy-hughes',                'Billy Hughes',                   12),
    ('essendon-airport',            'Essendon Airport',               12),
    ('geelong',                     'Geelong',                        12),
    ('collingwood-football-club',   'Collingwood Football Club',      12),
    ('raaf',                        'RAAF',                           12),
    ('len-evans',                   'Len Evans',                      12),
    ('australian-labor-party',      'Australian Labor Party',         12),
    ('arthur-boyd',                 'Arthur Boyd',                    11),
    ('sidney-nolan',                'Sidney Nolan',                   11),
    ('eric-westbrook',              'Eric Westbrook',                 11),
    # Ranks 101-500 (deduplicated, filtered)
    ('perth',                               'Perth',                           20),
    ('pentridge',                           'Pentridge',                       20),
    ('walkabout-magazine',                  'Walkabout Magazine',              17),
    ('camberwell',                          'Camberwell',                      16),
    ('rutherglen',                          'Rutherglen',                      18),
    ('hoyts',                               'Hoyts',                           18),
    ('milawa',                              'Milawa',                          16),
    ('darwin',                              'Darwin',                          16),
    ('ansett',                              'Ansett Airlines',                 16),
    ('echuca',                              'Echuca',                          16),
    ('georges',                             'Georges',                         16),
    ('tattersalls',                         'Tattersalls',                     15),
    ('warrnambool',                         'Warrnambool',                     14),
    ('castlemaine',                         'Castlemaine',                     14),
    ('kalgoorlie',                          'Kalgoorlie',                      14),
    ('kooyong',                             'Kooyong',                         14),
    ('aborigines',                          'Aborigines',                      14),
    ('mildura',                             'Mildura',                         14),
    ('hobart',                              'Hobart',                          14),
    ('beechworth',                          'Beechworth',                      14),
    ('gtv-9',                               'GTV-9',                           14),
    ('the-advertiser',                      'The Advertiser',                  14),
    ('joan-sutherland',                     'Joan Sutherland',                 21),
    ('john-gorton',                         'John Gorton',                     22),
    ('sydney-opera-house',                  'Sydney Opera House',              21),
    ('norman-lindsay',                      'Norman Lindsay',                  22),
    ('captain-cook',                        'Captain Cook',                    22),
    ('w-g-grace',                           'W. G. Grace',                     22),
    ('princess-theatre',                    'Princess Theatre',                22),
    ('western-australia',                   'Western Australia',               22),
    ('fosters-lager',                       'Fosters Lager',                   21),
    ('toowoomba',                           'Toowoomba',                       11),
    ('graham-kennedy',                      'Graham Kennedy',                  20),
    ('alfred-deakin',                       'Alfred Deakin',                   20),
    ('jolimont',                            'Jolimont',                        10),
    ('malvern',                             'Malvern',                         10),
    ('ian-johnson',                         'Ian Johnson',                     20),
    ('victorian-railways',                  'Victorian Railways',              20),
    ('marie-dunstan',                       'Marie Dunstan',                   20),
    ('lou-richards',                        'Lou Richards',                    20),
    ('windsor-hotel',                       'Windsor Hotel',                   20),
    ('john-wren',                           'John Wren',                       20),
    ('percy-cerutty',                       'Percy Cerutty',                   20),
    ('malvern-star',                        'Malvern Star',                    20),
    ('lorne',                               'Lorne',                           10),
    ('csiro',                               'CSIRO',                           10),
    ('boac',                                'BOAC',                            10),
    ('seppelts',                            'Seppelts',                        10),
    ('taa',                                 'TAA',                             10),
    ('albert-tucker',                       'Albert Tucker',                   18),
    ('john-pascoe-fawkner',                 'John Pascoe Fawkner',             18),
    ('st-pauls-cathedral',                  "St Paul's Cathedral",             18),
    ('south-melbourne-football-club',       'South Melbourne Football Club',   18),
    ('jeff-hook',                           'Jeff Hook',                       18),
    ('anti-football-league',                'Anti-Football League',            18),
    ('rohan-delacombe',                     'Rohan Delacombe',                 16),
    ('mornington-peninsula',                'Mornington Peninsula',            18),
    ('albert-park',                         'Albert Park',                     18),
    ('port-phillip-bay',                    'Port Phillip Bay',                18),
    ('melbourne-gaol',                      'Melbourne Gaol',                  18),
    ('reg-ansett',                          'Reg Ansett',                      18),
    ('fitzroy-football-club',               'Fitzroy Football Club',           18),
    ('bondi',                               'Bondi',                            8),
    ('manly',                               'Manly',                            8),
    ('donald-horne',                        'Donald Horne',                    16),
    ('fitzroy-gardens',                     'Fitzroy Gardens',                 16),
    ('the-beatles',                         'The Beatles',                     16),
    ('stanley-bruce',                       'Stanley Bruce',                   16),
    ('jc-williamsons',                      "J. C. Williamson's",              16),
    ('duke-of-edinburgh',                   'Duke of Edinburgh',               16),
    ('east-melbourne',                      'East Melbourne',                  16),
    ('elizabeth-street',                    'Elizabeth Street',                16),
    ('spencer-street-station',              'Spencer Street Station',          16),
    ('john-batman',                         'John Batman',                     16),
    ('jules-lefebvre',                      'Jules Lefebvre',                  16),
    ('her-majestys-theatre',               "Her Majesty's Theatre",           16),
    ('hubert-opperman',                     'Hubert Opperman',                 16),
    ('prince-philip',                       'Prince Philip',                   16),
    ('brian-dixon',                         'Brian Dixon',                     16),
    ('jean-shrimpton',                      'Jean Shrimpton',                  16),
    ('timbertop',                           'Timbertop',                        8),
    ('china',                               'China',                            8),
    ('board-of-works',                      'Board of Works',                  16),
    ('laverton',                            'Laverton',                         8),
    ('kew',                                 'Kew',                              8),
    ('gallipoli',                           'Gallipoli',                        8),
    ('essendon-football-club',              'Essendon Football Club',          16),
    ('sidney-myer-music-bowl',              'Sidney Myer Music Bowl',          16),
    ('prince-charles',                      'Prince Charles',                  16),
    ('california',                          'California',                       8),
    ('cairns',                              'Cairns',                           8),
    ('st-kilda-football-club',              'St Kilda Football Club',          16),
    ('tab',                                 'TAB',                             16),
    ('holden',                              'Holden',                           8),
    ('moonee-ponds',                        'Moonee Ponds',                    14),
    ('harry-seidler',                       'Harry Seidler',                   14),
    ('anthony-trollope',                    'Anthony Trollope',                13),
    ('botany-bay',                          'Botany Bay',                      13),
    ('patrick-white',                       'Patrick White',                   14),
    ('rupert-murdoch',                      'Rupert Murdoch',                  14),
    ('douglas-wilkie',                      'Douglas Wilkie',                  14),
    ('adelaide-festival-of-arts',           'Adelaide Festival of Arts',       14),
    ('clem-hill',                           'Clem Hill',                       14),
    ('queen-victoria',                      'Queen Victoria',                  14),
    ('victor-trumper',                      'Victor Trumper',                  14),
    ('fred-spofforth',                      'Fred Spofforth',                  14),
    ('edmund-barton',                       'Edmund Barton',                   14),
    ('eastern-market',                      'Eastern Market',                  14),
    ('keith-murdoch',                       'Keith Murdoch',                   14),
    ('six-oclock-swill',                    "6 O'Clock Swill",                 14),
    ('ian-turner',                          'Ian Turner',                      14),
    ('hugh-mcintosh',                       'Hugh D. McIntosh',                14),
    ('davis-cup',                           'Davis Cup',                       14),
    ('frank-sedgman',                       'Frank Sedgman',                   14),
    ('lord-casey',                          'Lord Casey',                      13),
    ('queen-elizabeth-ii',                  'Queen Elizabeth II',              14),
    ('all-saints-winery',                   'All Saints Winery',               14),
    ('paul-keating',                        'Paul Keating',                    14),
    ('exhibition-street',                   'Exhibition Street',               14),
    ('squizzy-taylor',                      'Squizzy Taylor',                  14),
    ('bill-lawry',                          'Bill Lawry',                      14),
    ('gold-coast',                          'Gold Coast',                      14),
    ('edna-everage',                        'Edna Everage',                    12),
    ('1956-olympic-games',                  '1956 Olympic Games',              12),
    ('barry-mckenzie',                      'Barry McKenzie',                  12),
    ('john-norton',                         'John Norton',                      6),
    ('henry-lawson',                        'Henry Lawson',                    12),
    ('marcus-clarke',                       'Marcus Clarke',                   12),
    ('david-jones',                         'David Jones',                     12),
    ('malcolm-muggeridge',                  'Malcolm Muggeridge',              12),
    ('robert-helpmann',                     'Robert Helpmann',                 12),
    ('tivoli-theatre',                      'Tivoli Theatre',                  12),
    ('h-h-stephenson',                      'H. H. Stephenson',                12),
    ('ranjitsinhji',                        'Ranjitsinhji',                     6),
    ('burke-and-wills',                     'Burke and Wills',                 12),
    ('south-melbourne',                     'South Melbourne',                 12),
    ('port-phillip',                        'Port Phillip',                    12),
    ('abbotsford',                          'Abbotsford',                       6),
    ('wesley-college',                      'Wesley College',                  12),
    ('keith-miller',                        'Keith Miller',                    12),
    ('harold-larwood',                      'Harold Larwood',                  12),
    ('fred-williams',                       'Fred Williams',                   12),
    ('brown-brothers-of-milawa',            'Brown Brothers of Milawa',        12),
    ('chateau-tahbilk',                     'Chateau Tahbilk',                 12),
    ('jimmy-watson',                        'Jimmy Watson',                    12),
    ('william-dunstan-vc',                  'William Dunstan VC',              12),
    ('st-patricks-cathedral',               "St Patrick's Cathedral",          12),
    ('hawthorn-football-club',              'Hawthorn Football Club',          12),
    ('john-landy',                          'John Landy',                      12),
    ('ron-clarke',                          'Ron Clarke',                      12),
    ('bruce-small',                         'Bruce Small',                     12),
    ('camperdown',                          'Camperdown',                       6),
    ('joe-lyons',                           'Joe Lyons',                       12),
    ('st-kilda-road',                       'St Kilda Road',                   12),
    ('james-munro',                         'James Munro',                     12),
    ('penfolds',                            'Penfolds',                         6),
    ('telecom',                             'Telecom',                          6),
    ('sorrento',                            'Sorrento',                         6),
    ('dandenong',                           'Dandenong',                        6),
    ('san-francisco',                       'San Francisco',                   12),
    ('queenscliff',                         'Queenscliff',                      6),
    ('lilydale',                            'Lilydale',                         6),
    ('daniel-mannix',                       'Daniel Mannix',                    6),
    ('australian-broadcasting-commission',  'Australian Broadcasting Commission', 12),
    ('bob-dalziel',                         'Bob Dalziel',                     12),
    ('courage-brewery',                     'Courage Brewery',                 12),
    ('blf',                                 'BLF',                              6),
    ('ashes',                               'Ashes',                           16),
]


def load_json(path):
    if path.exists():
        return json.loads(path.read_text())
    return {}


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def build_index():
    """Build a complete topic index combining attribution + review data."""
    attribution = load_json(ATTR_FILE)
    reviews     = load_json(REVIEW_FILE)
    index = []
    for slug, name, count in TOPICS:
        thumb = BASE_DIR / f'{slug}.jpg'
        attr  = attribution.get(slug, {})
        rev   = reviews.get(slug, {})
        index.append({
            'slug':       slug,
            'name':       name,
            'count':      count,
            'hasImage':   thumb.exists(),
            'attr':       attr,
            'status':     rev.get('status', 'pending'),
            'note':       rev.get('note', ''),
            'altSearch':  rev.get('altSearch', ''),
            'reviewedAt': rev.get('reviewedAt', ''),
        })
    return index


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Image Review — Keith Dunstan Archive</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg:       #161616;
    --panel:    #202020;
    --border:   #333;
    --text:     #d8d8d8;
    --muted:    #888;
    --accent:   #c8a35a;
    --accept:   #4caf50;
    --reject:   #ef5350;
    --flag:     #ff9800;
    --pending:  #666;
    --no-image: #444;
    --sidebar-w: 240px;
  }

  body {
    font: 13px/1.5 "Inter", "Helvetica Neue", sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }

  /* ── Top bar ── */
  #topbar {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 8px 16px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  #topbar h1 { font-size: 13px; font-weight: 600; color: var(--accent); letter-spacing: .04em; white-space: nowrap; }
  #stats { display: flex; gap: 10px; font-size: 12px; }
  .stat { display: flex; align-items: center; gap: 4px; }
  .dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
  .dot-accepted { background: var(--accept); }
  .dot-rejected { background: var(--reject); }
  .dot-flagged  { background: var(--flag); }
  .dot-pending  { background: var(--pending); }
  .dot-no-image { background: var(--no-image); }

  #filter-btns { display: flex; gap: 4px; margin-left: auto; }
  .filter-btn {
    padding: 3px 10px; border-radius: 3px; border: 1px solid var(--border);
    background: transparent; color: var(--muted); font: inherit; cursor: pointer;
    font-size: 12px;
  }
  .filter-btn.active { background: var(--accent); border-color: var(--accent); color: #111; font-weight: 600; }

  /* ── Layout ── */
  #body { display: flex; flex: 1; overflow: hidden; }

  /* ── Sidebar ── */
  #sidebar {
    width: var(--sidebar-w);
    flex-shrink: 0;
    background: var(--panel);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  #sidebar-search {
    padding: 8px;
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  #sidebar-search input {
    width: 100%;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 4px;
    color: var(--text);
    font: inherit;
    padding: 4px 8px;
    font-size: 12px;
  }
  #sidebar-search input:focus { outline: 1px solid var(--accent); }

  #topic-list {
    overflow-y: auto;
    flex: 1;
  }
  .topic-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    cursor: pointer;
    border-bottom: 1px solid #252525;
    user-select: none;
  }
  .topic-item:hover { background: #2a2a2a; }
  .topic-item.active { background: #2e2a1e; border-left: 3px solid var(--accent); }
  .topic-item .dot { flex-shrink: 0; }
  .topic-name { flex: 1; font-size: 12px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .topic-count { font-size: 11px; color: var(--muted); flex-shrink: 0; }

  /* ── Main panel ── */
  #main {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    background: var(--bg);
  }

  /* ── Image area ── */
  #image-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 20px;
    overflow: hidden;
    gap: 12px;
  }

  #topic-heading {
    display: flex;
    align-items: baseline;
    gap: 10px;
    align-self: flex-start;
    width: 100%;
  }
  #topic-heading h2 { font-size: 20px; font-weight: 700; }
  #topic-heading .count-badge { font-size: 12px; color: var(--muted); }
  #status-badge {
    font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px;
    text-transform: uppercase; letter-spacing: .06em;
  }
  .badge-pending  { background: #333; color: var(--muted); }
  .badge-accepted { background: #1b3a1c; color: var(--accept); }
  .badge-rejected { background: #3a1b1b; color: var(--reject); }
  .badge-flagged  { background: #3a2e10; color: var(--flag); }
  .badge-no-image { background: #2a2a2a; color: #666; }

  #img-container {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 0;
    width: 100%;
  }
  #current-img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 4px;
    box-shadow: 0 4px 24px rgba(0,0,0,.5);
  }
  #no-image-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
    color: var(--muted);
    font-size: 14px;
    min-height: 180px;
  }
  #no-image-placeholder svg { opacity: .3; }

  /* ── Attribution strip ── */
  #attr-strip {
    font-size: 11px;
    color: var(--muted);
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    align-self: flex-start;
    width: 100%;
  }
  #attr-strip a { color: var(--accent); text-decoration: none; }
  #attr-strip a:hover { text-decoration: underline; }

  /* ── Controls ── */
  #controls {
    flex-shrink: 0;
    border-top: 1px solid var(--border);
    padding: 12px 20px;
    background: var(--panel);
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 12px;
    align-items: start;
  }

  #note-area { display: flex; flex-direction: column; gap: 6px; }
  #note-area label { font-size: 11px; color: var(--muted); }
  #note-area textarea, #note-area input {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 4px;
    color: var(--text);
    font: inherit;
    font-size: 12px;
    padding: 5px 8px;
    resize: none;
  }
  #note-area textarea:focus, #note-area input:focus { outline: 1px solid var(--accent); }
  #note-textarea { height: 44px; }
  #alt-search-row { display: flex; gap: 6px; align-items: center; }
  #alt-search-row input { flex: 1; }
  #mine-btn {
    padding: 4px 10px; border-radius: 4px; border: 1px solid var(--border);
    background: transparent; color: var(--accent); font: inherit; font-size: 12px;
    cursor: pointer; white-space: nowrap;
  }
  #mine-btn:hover { background: rgba(200,163,90,.1); }
  #mine-btn:disabled { opacity: .4; cursor: default; }

  #action-btns { display: flex; flex-direction: column; gap: 6px; align-items: flex-end; }
  .action-btn {
    min-width: 110px;
    padding: 7px 16px;
    border-radius: 4px;
    border: none;
    font: inherit;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    justify-content: center;
    transition: opacity .15s;
  }
  .action-btn:hover { opacity: .85; }
  .action-btn:active { transform: scale(.97); }
  #btn-accept { background: var(--accept); color: #111; }
  #btn-reject { background: var(--reject); color: #fff; }
  #btn-flag   { background: var(--flag);   color: #111; }
  .action-btn .kbd {
    font-size: 10px; background: rgba(0,0,0,.3);
    padding: 1px 4px; border-radius: 2px; font-weight: 400;
  }

  #nav-row {
    display: flex; gap: 6px; justify-content: flex-end; align-items: center;
    font-size: 11px; color: var(--muted); margin-top: 4px;
  }
  .nav-btn {
    background: transparent; border: 1px solid var(--border);
    color: var(--text); font: inherit; font-size: 12px;
    padding: 3px 10px; border-radius: 3px; cursor: pointer;
  }
  .nav-btn:hover { background: #2a2a2a; }
  #pos-indicator { font-size: 12px; }

  /* ── Keyboard hint ── */
  #kbd-hint {
    font-size: 11px; color: var(--muted); padding: 4px 20px 8px;
    display: flex; gap: 14px; flex-wrap: wrap; background: var(--panel);
  }
  .kbd-item { display: flex; gap: 4px; align-items: center; }
  .kbd-key {
    font-size: 10px; background: #333; border: 1px solid #555;
    padding: 1px 5px; border-radius: 3px; font-family: monospace;
  }

  /* ── Mining overlay ── */
  #mining-overlay {
    display: none;
    position: fixed; inset: 0;
    background: rgba(0,0,0,.7);
    align-items: center; justify-content: center;
    z-index: 100;
  }
  #mining-overlay.show { display: flex; }
  #mining-box {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 8px; padding: 24px 32px; text-align: center;
    max-width: 360px;
  }
  #mining-box h3 { color: var(--accent); margin-bottom: 8px; }
  #mining-status { font-size: 13px; color: var(--muted); margin-top: 8px; }

  /* ── Scrollbar ── */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: #444; border-radius: 3px; }
</style>
</head>
<body>

<div id="topbar">
  <h1>TOPIC IMAGE REVIEW</h1>
  <div id="stats">
    <span class="stat"><span class="dot dot-accepted"></span><span id="cnt-accepted">0</span> accepted</span>
    <span class="stat"><span class="dot dot-rejected"></span><span id="cnt-rejected">0</span> rejected</span>
    <span class="stat"><span class="dot dot-flagged"></span><span id="cnt-flagged">0</span> flagged</span>
    <span class="stat"><span class="dot dot-pending"></span><span id="cnt-pending">0</span> pending</span>
    <span class="stat"><span class="dot dot-no-image"></span><span id="cnt-no-image">0</span> no image</span>
  </div>
  <div id="filter-btns">
    <button class="filter-btn active" data-filter="all">All</button>
    <button class="filter-btn" data-filter="pending">Pending</button>
    <button class="filter-btn" data-filter="accepted">Accepted</button>
    <button class="filter-btn" data-filter="rejected">Rejected</button>
    <button class="filter-btn" data-filter="flagged">Flagged</button>
    <button class="filter-btn" data-filter="no_image">No image</button>
  </div>
</div>

<div id="body">
  <div id="sidebar">
    <div id="sidebar-search">
      <input type="text" id="search-input" placeholder="Search topics…" autocomplete="off">
    </div>
    <div id="topic-list"></div>
  </div>

  <div id="main">
    <div id="image-area">
      <div id="topic-heading">
        <h2 id="topic-title">—</h2>
        <span class="count-badge" id="topic-count"></span>
        <span id="status-badge" class="badge-pending">pending</span>
      </div>

      <div id="img-container">
        <img id="current-img" src="" alt="" style="display:none">
        <div id="no-image-placeholder" style="display:none">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/>
            <polyline points="21 15 16 10 5 21"/>
          </svg>
          <span>No image found on Wikimedia Commons</span>
          <span style="font-size:11px">Use the alt-search field below to suggest a better query</span>
        </div>
      </div>

      <div id="attr-strip">
        <span id="attr-year"></span>
        <span id="attr-title"></span>
        <span id="attr-author"></span>
        <span id="attr-license"></span>
        <a id="attr-source" href="#" target="_blank" rel="noopener"></a>
      </div>
    </div>

    <div id="controls">
      <div id="note-area">
        <label for="note-textarea">Note</label>
        <textarea id="note-textarea" placeholder="Optional note about this image…"></textarea>
        <label for="alt-search-input">Alternative search query (for re-mining)</label>
        <div id="alt-search-row">
          <input type="text" id="alt-search-input" placeholder="e.g. Melbourne city skyline aerial photograph">
          <button id="mine-btn" title="Run fetch-topic-images.py with this search now">↻ Mine now</button>
        </div>
      </div>

      <div id="action-btns">
        <button class="action-btn" id="btn-accept">✓ Accept <span class="kbd">A</span></button>
        <button class="action-btn" id="btn-reject">✗ Reject <span class="kbd">R</span></button>
        <button class="action-btn" id="btn-flag">⚑ Flag <span class="kbd">F</span></button>
        <div id="nav-row">
          <button class="nav-btn" id="btn-prev">← Prev</button>
          <span id="pos-indicator">—/—</span>
          <button class="nav-btn" id="btn-next">Next →</button>
        </div>
      </div>
    </div>

    <div id="kbd-hint">
      <span class="kbd-item"><span class="kbd-key">A</span> Accept</span>
      <span class="kbd-item"><span class="kbd-key">R</span> Reject</span>
      <span class="kbd-item"><span class="kbd-key">F</span> Flag</span>
      <span class="kbd-item"><span class="kbd-key">←</span><span class="kbd-key">→</span> Navigate</span>
      <span class="kbd-item"><span class="kbd-key">N</span> Next unreviewed</span>
      <span class="kbd-item"><span class="kbd-key">U</span> Undo last</span>
    </div>
  </div>
</div>

<div id="mining-overlay">
  <div id="mining-box">
    <h3>Mining image…</h3>
    <div id="mining-status">Running fetch-topic-images.py</div>
  </div>
</div>

<script>
let topics = [];
let filtered = [];
let currentIdx = 0;
let currentFilter = 'all';
let lastAction = null;

async function loadData() {
  const r = await fetch('/api/data');
  topics = await r.json();
  applyFilter();
  renderSidebar();
  updateStats();
  // Start on first pending, or position 0
  const firstPending = filtered.findIndex(t => t.status === 'pending' && t.hasImage);
  selectTopic(firstPending >= 0 ? firstPending : 0);
}

function applyFilter() {
  const q = document.getElementById('search-input').value.trim().toLowerCase();
  filtered = topics.filter(t => {
    const matchFilter = currentFilter === 'all'
      || (currentFilter === 'no_image' && !t.hasImage)
      || (currentFilter !== 'no_image' && t.status === currentFilter);
    const matchSearch = !q || t.name.toLowerCase().includes(q) || t.slug.includes(q);
    return matchFilter && matchSearch;
  });
}

function statusDotClass(t) {
  if (!t.hasImage) return 'dot-no-image';
  return 'dot-' + t.status;
}

function renderSidebar() {
  const list = document.getElementById('topic-list');
  list.innerHTML = filtered.map((t, i) => `
    <div class="topic-item ${i === currentIdx ? 'active' : ''}" data-idx="${i}">
      <span class="dot ${statusDotClass(t)}"></span>
      <span class="topic-name">${esc(t.name)}</span>
      <span class="topic-count">${t.count}</span>
    </div>
  `).join('');
  list.querySelectorAll('.topic-item').forEach(el => {
    el.addEventListener('click', () => selectTopic(+el.dataset.idx));
  });
  // Scroll active item into view
  const active = list.querySelector('.active');
  if (active) active.scrollIntoView({ block: 'nearest' });
}

function selectTopic(idx) {
  if (idx < 0 || idx >= filtered.length) return;
  currentIdx = idx;
  renderSidebar();
  renderMain();
  document.getElementById('pos-indicator').textContent = `${idx + 1}/${filtered.length}`;
}

function renderMain() {
  const t = filtered[currentIdx];
  if (!t) return;

  document.getElementById('topic-title').textContent = t.name;
  document.getElementById('topic-count').textContent = `${t.count} articles`;

  const badge = document.getElementById('status-badge');
  const badgeLabel = t.hasImage ? t.status : 'no image';
  badge.textContent = badgeLabel;
  badge.className = `badge-${t.hasImage ? t.status : 'no-image'}`;

  const img = document.getElementById('current-img');
  const placeholder = document.getElementById('no-image-placeholder');
  if (t.hasImage) {
    img.src = `/images/${t.slug}.jpg?v=${Date.now()}`;
    img.alt = t.name;
    img.style.display = '';
    placeholder.style.display = 'none';
  } else {
    img.style.display = 'none';
    placeholder.style.display = '';
  }

  // Attribution
  const a = t.attr || {};
  const yr = a.year;
  const yearEl = document.getElementById('attr-year');
  if (yr) {
    const inEra = yr >= 1950 && yr <= 2000;
    yearEl.textContent = yr;
    yearEl.style.color = inEra ? 'var(--accept)' : 'var(--flag)';
    yearEl.title = inEra ? 'Within preferred era (1950–2000)' : 'Outside preferred era (1950–2000)';
  } else {
    yearEl.textContent = 'date unknown';
    yearEl.style.color = 'var(--muted)';
    yearEl.title = '';
  }
  document.getElementById('attr-title').textContent = a.title ? stripFilePrefix(a.title) : '';
  document.getElementById('attr-author').textContent = a.author ? `by ${a.author}` : '';
  document.getElementById('attr-license').textContent = a.license || '';
  const srcEl = document.getElementById('attr-source');
  if (a.source) { srcEl.href = a.source; srcEl.textContent = 'View on Wikimedia'; }
  else { srcEl.href = '#'; srcEl.textContent = ''; }

  document.getElementById('note-textarea').value = t.note || '';
  document.getElementById('alt-search-input').value = t.altSearch || '';
}

function updateStats() {
  const counts = { accepted: 0, rejected: 0, flagged: 0, pending: 0, no_image: 0 };
  for (const t of topics) {
    if (!t.hasImage) counts.no_image++;
    else counts[t.status] = (counts[t.status] || 0) + 1;
  }
  document.getElementById('cnt-accepted').textContent = counts.accepted;
  document.getElementById('cnt-rejected').textContent = counts.rejected;
  document.getElementById('cnt-flagged').textContent  = counts.flagged;
  document.getElementById('cnt-pending').textContent  = counts.pending;
  document.getElementById('cnt-no-image').textContent = counts.no_image;
}

async function submitReview(status) {
  const t = filtered[currentIdx];
  if (!t) return;
  if (!t.hasImage && status !== 'flagged') return; // only flag/note for no-image

  const note     = document.getElementById('note-textarea').value.trim();
  const altSearch = document.getElementById('alt-search-input').value.trim();

  lastAction = { slug: t.slug, prev: { status: t.status, note: t.note, altSearch: t.altSearch } };

  const res = await fetch('/api/review', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ slug: t.slug, status, note, altSearch }),
  });
  const updated = await res.json();

  // Update local state
  const globalIdx = topics.findIndex(x => x.slug === t.slug);
  if (globalIdx >= 0) Object.assign(topics[globalIdx], updated);
  applyFilter();
  updateStats();

  // After review, move to next topic
  const nextIdx = currentIdx < filtered.length - 1 ? currentIdx + 1 : currentIdx;
  renderSidebar();
  renderMain();
  document.getElementById('pos-indicator').textContent = `${nextIdx + 1}/${filtered.length}`;
  currentIdx = nextIdx;
  renderSidebar();
  renderMain();
}

async function undoLast() {
  if (!lastAction) return;
  const { slug, prev } = lastAction;
  lastAction = null;
  await fetch('/api/review', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ slug, status: prev.status || 'pending', note: prev.note || '', altSearch: prev.altSearch || '' }),
  });
  await loadData();
}

async function mineNow() {
  const t = filtered[currentIdx];
  if (!t) return;
  const altSearch = document.getElementById('alt-search-input').value.trim();
  if (!altSearch) return;

  const overlay = document.getElementById('mining-overlay');
  const statusEl = document.getElementById('mining-status');
  overlay.classList.add('show');
  statusEl.textContent = `Searching for "${altSearch}"…`;

  const res = await fetch('/api/mine', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ slug: t.slug, search: altSearch }),
  });
  const result = await res.json();
  overlay.classList.remove('show');

  if (result.ok) {
    statusEl.textContent = 'Found!';
    // Reload the data to pick up the new image
    await loadData();
  } else {
    alert(`No CC image found for "${altSearch}". Try a different search term.`);
  }
}

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function stripFilePrefix(s) {
  return s.replace(/^File:/, '').replace(/\?.*$/, '');
}

// ── Event listeners ──────────────────────────────────────────────────────────

document.getElementById('btn-accept').addEventListener('click', () => submitReview('accepted'));
document.getElementById('btn-reject').addEventListener('click', () => submitReview('rejected'));
document.getElementById('btn-flag').addEventListener('click',   () => submitReview('flagged'));
document.getElementById('mine-btn').addEventListener('click', mineNow);

document.getElementById('btn-prev').addEventListener('click', () => { currentIdx = Math.max(0, currentIdx - 1); renderSidebar(); renderMain(); });
document.getElementById('btn-next').addEventListener('click', () => { currentIdx = Math.min(filtered.length - 1, currentIdx + 1); renderSidebar(); renderMain(); });

document.querySelectorAll('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    currentFilter = btn.dataset.filter;
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    applyFilter();
    renderSidebar();
    currentIdx = 0;
    renderMain();
    document.getElementById('pos-indicator').textContent = `1/${filtered.length}`;
  });
});

document.getElementById('search-input').addEventListener('input', () => {
  applyFilter(); renderSidebar(); currentIdx = 0; renderMain();
  document.getElementById('pos-indicator').textContent = `1/${filtered.length}`;
});

// Keyboard shortcuts
document.addEventListener('keydown', e => {
  const tag = document.activeElement.tagName;
  if (tag === 'TEXTAREA' || tag === 'INPUT') return;
  switch (e.key) {
    case 'ArrowLeft':  case 'ArrowUp':    e.preventDefault(); currentIdx = Math.max(0, currentIdx - 1); renderSidebar(); renderMain(); break;
    case 'ArrowRight': case 'ArrowDown':  e.preventDefault(); currentIdx = Math.min(filtered.length - 1, currentIdx + 1); renderSidebar(); renderMain(); break;
    case 'a': case 'A': submitReview('accepted'); break;
    case 'r': case 'R': submitReview('rejected'); break;
    case 'f': case 'F': submitReview('flagged');  break;
    case 'u': case 'U': undoLast(); break;
    case 'n': case 'N': {
      e.preventDefault();
      const next = filtered.findIndex((t, i) => i > currentIdx && t.hasImage && t.status === 'pending');
      if (next >= 0) { currentIdx = next; renderSidebar(); renderMain(); }
      break;
    }
  }
});

loadData();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # silence access log

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path

        if path == '/':
            body = HTML.encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)

        elif path == '/api/data':
            self.send_json(build_index())

        elif path.startswith('/images/'):
            fname = os.path.basename(path)
            if not re.match(r'^[\w-]+\.jpg$', fname):
                self.send_response(404); self.end_headers(); return
            img_path = BASE_DIR / fname
            if not img_path.exists():
                self.send_response(404); self.end_headers(); return
            body = img_path.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'image/jpeg')
            self.send_header('Content-Length', len(body))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body   = json.loads(self.rfile.read(length))
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == '/api/review':
            slug   = body.get('slug', '')
            status = body.get('status', 'pending')
            note   = body.get('note', '')
            alt    = body.get('altSearch', '')

            if not re.match(r'^[\w-]+$', slug):
                self.send_json({'error': 'bad slug'}, 400); return

            reviews = load_json(REVIEW_FILE)

            if status == 'pending' and not note and not alt:
                # Undo: remove entry
                reviews.pop(slug, None)
            else:
                import datetime
                reviews[slug] = {
                    'status':     status,
                    'note':       note,
                    'altSearch':  alt,
                    'reviewedAt': datetime.datetime.utcnow().isoformat() + 'Z',
                }
            save_json(REVIEW_FILE, reviews)

            # Delete the full-res original when an image is explicitly rejected
            if status == 'rejected':
                orig = BASE_DIR / 'originals' / f'{slug}.jpg'
                if orig.exists():
                    orig.unlink()

            # Return updated topic entry
            attr = load_json(ATTR_FILE)
            thumb = BASE_DIR / f'{slug}.jpg'
            self.send_json({
                'status':    reviews.get(slug, {}).get('status', 'pending'),
                'note':      reviews.get(slug, {}).get('note', ''),
                'altSearch': reviews.get(slug, {}).get('altSearch', ''),
                'hasImage':  thumb.exists(),
                'attr':      attr.get(slug, {}),
            })

        elif parsed.path == '/api/mine':
            slug   = body.get('slug', '')
            search = body.get('search', '')

            if not re.match(r'^[\w-]+$', slug) or not search:
                self.send_json({'ok': False, 'error': 'bad params'}, 400); return

            # Delete existing thumb so fetch script will re-download
            thumb = BASE_DIR / f'{slug}.jpg'
            orig  = BASE_DIR / 'originals' / f'{slug}.jpg'
            if thumb.exists(): thumb.unlink()
            if orig.exists():  orig.unlink()

            # Update attribution search entry temporarily via script
            script = Path(__file__).parent / 'fetch-topic-images.py'
            env = os.environ.copy()
            env['_MINE_SLUG']   = slug
            env['_MINE_SEARCH'] = search
            result = subprocess.run(
                [sys.executable, str(script), '--topic', slug,
                 '--override-search', search],
                capture_output=True, text=True, cwd=str(ROOT)
            )

            new_thumb = BASE_DIR / f'{slug}.jpg'
            self.send_json({'ok': new_thumb.exists(), 'output': result.stdout[-500:]})

        else:
            self.send_response(404); self.end_headers()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()

    server = HTTPServer(('localhost', args.port), Handler)
    url    = f'http://localhost:{args.port}'
    print(f'  Keith Dunstan Archive — Image Review')
    print(f'  Open: {url}')
    print(f'  Press Ctrl-C to stop\n')

    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')


if __name__ == '__main__':
    main()
