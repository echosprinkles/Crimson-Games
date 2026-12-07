CREATE TABLE IF NOT EXISTS crimnections_levels (
    level   INTEGER PRIMARY KEY CHECK (level BETWEEN 1 AND 4),
    name    TEXT NOT NULL,
    blurb   TEXT NOT NULL,
    emoji   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS crimnections_puzzles (
    id      INTEGER PRIMARY KEY,
    title   TEXT NOT NULL              
);

/*one row per group with four rows (levels 1-4) per puzzle*/
CREATE TABLE IF NOT EXISTS crimnections_groups (
    puzzle_id INTEGER NOT NULL REFERENCES crimnections_puzzles(id),
    level     INTEGER NOT NULL REFERENCES crimnections_levels(level),
    category  TEXT NOT NULL,           
    word1     TEXT NOT NULL,
    word2     TEXT NOT NULL,
    word3     TEXT NOT NULL,
    word4     TEXT NOT NULL,
    PRIMARY KEY (puzzle_id, level)
);


/*levels*/

INSERT OR REPLACE INTO crimnections_levels (level, name, blurb, emoji) VALUES
    (1, 'Freshman',  'The most obvious',       '🟨'),
    (2, 'Sophomore', 'A bit trickier',         '🟩'),
    (3, 'Junior',    'You know your campus',   '🟦'),
    (4, 'Senior',    'The most knowledgeable', '🟥');

/*puzzles*/

INSERT OR REPLACE INTO crimnections_puzzles (id, title) VALUES
    (1,  'Opening Day'),
    (2,  'Press Pass'),
    (3,  'Founding Fathers'),
    (4,  'Hall Pass'),
    (5,  'Red Line'),
    (6,  'Presidential Material'),
    (7,  'Down the Road'),
    (8,  'Commencement'),
    (9,  'Across the River'),
    (10, 'The Game');

/*the following was generated with the help of claude and then modified*/
INSERT OR REPLACE INTO crimnections_groups (puzzle_id, level, category, word1, word2, word3, word4) VALUES
    -- 1 Opening Day
    (1, 1, 'Harvard libraries',                 'WIDENER',  'LAMONT',   'HOUGHTON',  'PUSEY'),
    (1, 2, 'Ivy League mascots',                'BULLDOG',  'TIGER',    'LION',      'BEAR'),
    (1, 3, 'Rowing words',                      'OAR',      'ERG',      'SCULL',     'SHELL'),
    (1, 4, 'Cambridge ___ Square',              'CENTRAL',  'PORTER',   'INMAN',     'KENDALL'),

    -- 2 Press Pass
    (2, 1, 'First-year dorms in the Yard',      'WELD',     'GRAYS',    'THAYER',    'HOLLIS'),
    (2, 2, 'Harvard student publications',      'CRIMSON',  'LAMPOON',  'ADVOCATE',  'INDEPENDENT'),
    (2, 3, 'U.S. presidents with Harvard degrees', 'KENNEDY', 'OBAMA',  'ROOSEVELT', 'HAYES'),
    (2, 4, 'Finish the tradition: Hasty ___, Primal ___, Housing ___, Head of the ___',
                                                'PUDDING',  'SCREAM',   'DAY',       'CHARLES'),

    -- 3 Founding Fathers
    (3, 1, 'Harvard schools, abbreviated',      'HBS',      'HLS',      'HKS',       'GSD'),
    (3, 2, 'Writers who studied at Harvard',    'EMERSON',  'THOREAU',  'UPDIKE',    'CUMMINGS'),
    (3, 3, 'Houses named for Harvard presidents', 'DUNSTER', 'QUINCY',  'KIRKLAND',  'LEVERETT'),
    (3, 4, 'Final clubs that are also animals', 'FOX',      'OWL',      'FLY',       'BEE'),

    -- 4 Hall Pass
    (4, 1, 'Harvard museums',                   'FOGG',     'PEABODY',  'SACKLER',   'BUSCH-REISINGER'),
    (4, 2, 'Rowing terms',                      'COXSWAIN', 'STROKE',   'BOW',       'CATCH'),
    (4, 3, 'Harvard athletic venues',           'BRIGHT-LANDRY', 'LAVIETES', 'BLODGETT', 'DILLON'),
    (4, 4, '___ Hall, in Harvard Yard',         'SEVER',    'EMERSON',  'BOYLSTON',  'ROBINSON'),

    -- 5 Red Line
    (5, 1, 'Red Line stops',                    'ALEWIFE',  'DAVIS',    'PORTER',    'KENDALL'),
    (5, 2, 'Other Ivy League schools',          'YALE',     'BROWN',    'PENN',      'CORNELL'),
    (5, 3, 'Campus nicknames',                  'BERG',     'PFOHO',    'COOP',      'MAC'),
    (5, 4, 'The John Harvard statue',           'FOOT',     'FRENCH',   'BRONZE',    '1884'),

    -- 6 Presidential Material
    (6, 1, 'River Houses',                      'WINTHROP', 'MATHER',   'ELIOT',     'LOWELL'),
    (6, 2, 'Recent Harvard presidents',         'BACOW',    'FAUST',    'SUMMERS',   'BOK'),
    (6, 3, 'Famous people who left Harvard early', 'GATES', 'ZUCKERBERG', 'DAMON',   'SEEGER'),
    (6, 4, 'Harvard ___',                       'BRIDGE',   'SQUARE',   'YARD',      'STADIUM'),

    -- 7 Down the Road
    (7, 1, 'First-year dorms in the Yard',      'CANADAY',  'MATTHEWS', 'STOUGHTON', 'HOLWORTHY'),
    (7, 2, 'Harvard ___ School',                'LAW',      'BUSINESS', 'DIVINITY',  'MEDICAL'),
    (7, 3, 'Boston-area colleges',              'MIT',      'TUFTS',    'BRANDEIS',  'WELLESLEY'),
    (7, 4, 'Famous course numbers: CS ___, Math ___, Stat ___, Ec ___',
                                                '50',       '55',       '110',       '10'),

    -- 8 Commencement
    (8, 1, 'On the Quad',                       'CABOT',    'CURRIER',  'PFORZHEIMER', 'RADCLIFFE'),
    (8, 2, 'Cambridge streets',                 'BRATTLE',  'GARDEN',   'MOUNT AUBURN', 'PLYMPTON'),
    (8, 3, 'Charles River bridges',             'WEEKS',    'ANDERSON', 'ELIOT',     'LONGFELLOW'),
    (8, 4, 'Harvard Commencement',              'TERCENTENARY', 'SHERIFF', 'LATIN',  'DIPLOMA'),

    -- 9 Across the River
    (9, 1, 'Actors with Harvard degrees',       'PORTMAN',  'LEMMON',   'JONES',     'LITHGOW'),
    (9, 2, 'Harvard in Allston',                'STADIUM',  'HBS',      'SEC',       'BAKER'),
    (9, 3, 'Houses that share a name with a Massachusetts town', 'QUINCY', 'LOWELL', 'WINTHROP', 'ADAMS'),
    (9, 4, 'Harvard ___, away from campus',     'BEETS',    'MARK I',   'SENTENCES', 'ARCHITECTURE'),

    -- 10 The Game
    (10, 1, 'First-year dorms',                 'WIGGLESWORTH', 'HURLBUT', 'MOWER',  'LIONEL'),
    (10, 2, 'Harvard traditions',               'PRIMAL SCREAM', 'YARDFEST', 'HOUSING DAY', 'THE GAME'),
    (10, 3, 'Words on Dexter Gate',             'ENTER',    'GROW',     'WISDOM',    'DEPART'),
    (10, 4, 'All about Yale',                   'ELI',      'SKULL',    'BOOLA',     'NEW HAVEN');
-- ---------------------------------------------------------------- more puzzles (added December 2026)
-- Each one hides at least one red herring: a word that looks like it fits two groups

INSERT OR REPLACE INTO crimnections_puzzles (id, title) VALUES
    (11, 'Breakfast Club'),
    (12, 'Science Center'),
    (13, 'Yard Sale'),
    (14, 'Final Round'),
    (15, 'Charles in Charge'),
    (16, 'Bookworm'),
    (17, 'Crimson and Clover'),
    (18, 'Shopping Period'),
    (19, 'Musical Chairs'),
    (20, 'Cold Snap'),
    (21, 'Faces of Harvard'),
    (22, 'Square Meals'),
    (23, 'Ivy Walls'),
    (24, 'Cambridge Commute'),
    (25, 'Lecture Hall'),
    (26, 'Night Owls'),
    (27, 'Admissions Office'),
    (28, 'Declared'),
    (29, 'Tourist Trap'),
    (30, 'Bell Tower'),
    (31, 'Game Day'),
    (32, 'Office Hours'),
    (33, 'Founders'),
    (34, 'Liberal Arts'),
    (35, 'River Run'),
    (36, 'Study Break'),
    (37, 'Hats Off'),
    (38, 'Dining Hall'),
    (39, 'Old Yale'),
    (40, 'Last Call');

INSERT OR REPLACE INTO crimnections_groups (puzzle_id, level, category, word1, word2, word3, word4) VALUES
    -- 11 Breakfast Club
    (11, 1, 'Coffee drinks',                    'LATTE',    'MOCHA',    'ESPRESSO',  'AMERICANO'),
    (11, 2, 'Breakfast foods',                  'BAGEL',    'WAFFLE',   'OMELET',    'GRANOLA'),
    (11, 3, '___cake',                          'PAN',      'CUP',      'CHEESE',    'SHORT'),
    (11, 4, '___ Bowl',                         'ROSE',     'SUPER',    'YALE',      'SUGAR'),

    -- 12 Science Center
    (12, 1, 'Planets',                          'MARS',     'VENUS',    'SATURN',    'JUPITER'),
    (12, 2, 'Chemical elements',                'GOLD',     'IRON',     'NEON',      'CARBON'),
    (12, 3, 'Harvard science labs',             'LYMAN',    'JEFFERSON', 'MALLINCKRODT', 'CONVERSE'),
    (12, 4, 'Roman goddesses that aren''t planets', 'JUNO', 'MINERVA',  'VESTA',     'DIANA'),

    -- 13 Yard Sale
    (13, 1, 'First-year dorms in the Yard',     'STRAUS',   'APLEY',    'HURLBUT',   'THAYER'),
    (13, 2, 'Garden tools',                     'RAKE',     'HOE',      'SHOVEL',    'TROWEL'),
    (13, 3, 'Gates into Harvard Yard',          'JOHNSTON', 'DEXTER',   'MEYER',     'BRADSTREET'),
    (13, 4, '___ sale',                         'GARAGE',   'BAKE',     'FIRE',      'CLEARANCE'),

    -- 14 Final Round
    (14, 1, 'Exam-period words',                'PROCTOR',  'BLUEBOOK', 'CRAM',      'CURVE'),
    (14, 2, 'Harvard final clubs',              'PORCELLIAN', 'SPEE',   'DELPHIC',   'PHOENIX'),
    (14, 3, 'Mythical creatures',               'GRIFFIN',  'HYDRA',    'DRAGON',    'UNICORN'),
    (14, 4, 'Card games',                       'BRIDGE',   'HEARTS',   'SPADES',    'POKER'),

    -- 15 Charles in Charge
    (15, 1, 'Boston pro teams',                 'CELTICS',  'BRUINS',   'PATRIOTS',  'RED SOX'),
    (15, 2, 'Boats on the Charles',             'SAILBOAT', 'KAYAK',    'CANOE',     'SCULL'),
    (15, 3, 'Boston neighborhoods',             'BACK BAY', 'BEACON HILL', 'SOUTH END', 'NORTH END'),
    (15, 4, 'Famous Charleses',                 'DARWIN',   'DICKENS',  'ELIOT',     'SCHULZ'),

    -- 16 Bookworm
    (16, 1, 'Harvard libraries',                'WIDENER',  'LAMONT',   'CABOT',     'BAKER'),
    (16, 2, 'Punctuation marks',                'COMMA',    'COLON',    'DASH',      'PERIOD'),
    (16, 3, 'Parts of a book',                  'SPINE',    'JACKET',   'INDEX',     'CHAPTER'),
    (16, 4, '___mark',                          'LAND',     'BENCH',    'BOOK',      'TRADE'),

    -- 17 Crimson and Clover
    (17, 1, 'Shades of red',                    'CRIMSON',  'SCARLET',  'MAROON',    'RUBY'),
    (17, 2, 'Card suits',                       'CLUB',     'HEART',    'SPADE',     'DIAMOND'),
    (17, 3, 'Gemstones',                        'EMERALD',  'SAPPHIRE', 'TOPAZ',     'OPAL'),
    (17, 4, 'Red ___',                          'LINE',     'SOX',      'SEA',       'CROSS'),

    -- 18 Shopping Period
    (18, 1, 'In your backpack',                 'PENCIL',   'BINDER',   'ERASER',    'LAPTOP'),
    (18, 2, 'Gen Ed categories, first word',    'AESTHETICS', 'ETHICS', 'HISTORIES', 'SCIENCE'),
    (18, 3, 'Seasons',                          'FALL',     'SPRING',   'SUMMER',    'WINTER'),
    (18, 4, '___word',                          'PASS',     'CROSS',    'KEY',       'BUZZ'),

    -- 19 Musical Chairs
    (19, 1, 'Orchestra instruments',            'CELLO',    'VIOLA',    'OBOE',      'TUBA'),
    (19, 2, 'Harvard a cappella groups',        'KROKODILOES', 'PITCHES', 'OPPORTUNES', 'VERITONES'),
    (19, 3, 'Harvard performance spaces',       'SANDERS',  'PAINE',    'LOEB',      'AGASSIZ'),
    (19, 4, 'Things with keys',                 'PIANO',    'MAP',      'FLORIDA',   'KEYBOARD'),

    -- 20 Cold Snap
    (20, 1, 'Winter gear',                      'PARKA',    'MITTENS',  'SCARF',     'BEANIE'),
    (20, 2, 'Precipitation',                    'SLEET',    'HAIL',     'RAIN',      'DRIZZLE'),
    (20, 3, 'Storms',                           'BLIZZARD', 'SQUALL',   'MONSOON',   'TYPHOON'),
    (20, 4, '___man',                           'SNOW',     'SPIDER',   'IRON',      'FRESH'),

    -- 21 Faces of Harvard
    (21, 1, 'Past Harvard presidents',          'CONANT',   'PUSEY',    'RUDENSTINE', 'GARBER'),
    (21, 2, 'U.S. coins',                       'PENNY',    'NICKEL',   'DIME',      'QUARTER'),
    (21, 3, 'Faces on U.S. money',              'LINCOLN',  'WASHINGTON', 'HAMILTON', 'FRANKLIN'),
    (21, 4, 'First-year dorms',                 'PENNYPACKER', 'GREENOUGH', 'CANADAY', 'MATTHEWS'),

    -- 22 Square Meals
    (22, 1, 'Pizza toppings',                   'PEPPERONI', 'MUSHROOM', 'OLIVE',    'ANCHOVY'),
    (22, 2, 'Harvard Square eateries',          'PINOCCHIOS', 'FELIPES', 'BARTLEYS', 'SANTOUKA'),
    (22, 3, 'Pasta shapes',                     'PENNE',    'ORZO',     'FUSILLI',   'RIGATONI'),
    (22, 4, 'Things with a crust',              'PIE',      'EARTH',    'BREAD',     'PIZZA'),

    -- 23 Ivy Walls
    (23, 1, 'Ivy League towns',                 'NEW HAVEN', 'PRINCETON', 'ITHACA',  'HANOVER'),
    (23, 2, 'Climbing plants',                  'CLEMATIS', 'WISTERIA', 'GRAPEVINE', 'HONEYSUCKLE'),
    (23, 3, 'Ivy League nicknames',             'QUAKERS',  'BIG RED',  'BIG GREEN', 'ELIS'),
    (23, 4, 'Poison ___',                       'IVY',      'PEN',      'DART',      'APPLE'),

    -- 24 Cambridge Commute
    (24, 1, 'Ways to get around',               'BIKE',     'BUS',      'SUBWAY',    'SCOOTER'),
    (24, 2, 'MBTA subway line colors',          'RED',      'GREEN',    'ORANGE',    'BLUE'),
    (24, 3, 'Red Line stops south of downtown', 'BROADWAY', 'ANDREW',   'ASHMONT',   'BRAINTREE'),
    (24, 4, 'Bike parts',                       'PEDAL',    'SPOKE',    'CHAIN',     'SADDLE'),

    -- 25 Lecture Hall
    (25, 1, 'Teaching titles',                  'PROFESSOR', 'LECTURER', 'PRECEPTOR', 'TUTOR'),
    (25, 2, 'Harvard concentrations',           'GOVERNMENT', 'ECONOMICS', 'HISTORY', 'PHYSICS'),
    (25, 3, 'Harvard schools, abbreviated',     'FAS',      'SEAS',     'GSE',       'HDS'),
    (25, 4, '___ hours',                        'OFFICE',   'HAPPY',    'BUSINESS',  'QUIET'),

    -- 26 Night Owls
    (26, 1, 'Birds',                            'HAWK',     'ROBIN',    'SPARROW',   'CARDINAL'),
    (26, 2, 'Harvard final clubs',              'OWL',      'FLY',      'FOX',       'BEE'),
    (26, 3, 'Late-night words',                 'INSOMNIA', 'ALL-NIGHTER', 'MIDNIGHT', 'NIGHTCAP'),
    (26, 4, 'Batman villains',                  'PENGUIN',  'JOKER',    'RIDDLER',   'BANE'),

    -- 27 Admissions Office
    (27, 1, 'Parts of an application',          'ESSAY',    'TRANSCRIPT', 'INTERVIEW', 'PORTFOLIO'),
    (27, 2, 'Admissions decisions',             'ADMIT',    'DENY',     'DEFER',     'WAITLIST'),
    (27, 3, 'Standardized tests',               'SAT',      'ACT',      'AP',        'IB'),
    (27, 4, 'Early ___',                        'ACTION',   'BIRD',     'RISER',     'ADOPTER'),

    -- 28 Declared
    (28, 1, 'Science concentrations',           'PHYSICS',  'CHEMISTRY', 'ASTROPHYSICS', 'NEUROSCIENCE'),
    (28, 2, 'Humanities concentrations',        'PHILOSOPHY', 'CLASSICS', 'LINGUISTICS', 'FOLKLORE'),
    (28, 3, 'Languages taught at Harvard',      'SWAHILI',  'TAGALOG',  'YIDDISH',   'SANSKRIT'),
    (28, 4, '___ muffin',                       'ENGLISH',  'BLUEBERRY', 'CORN',     'BRAN'),

    -- 29 Tourist Trap
    (29, 1, 'Freedom Trail stops',              'FANEUIL HALL', 'BUNKER HILL', 'OLD NORTH', 'STATE HOUSE'),
    (29, 2, 'Boston-area sports venues',        'FENWAY',   'TD GARDEN', 'GILLETTE', 'AGGANIS'),
    (29, 3, 'Boston green spaces',              'COMMON',   'PUBLIC GARDEN', 'ESPLANADE', 'FENS'),
    (29, 4, '___ trap',                         'SPEED',    'MOUSE',    'SAND',      'BEAR'),

    -- 30 Bell Tower
    (30, 1, 'Inside a church',                  'PEW',      'ALTAR',    'STEEPLE',   'ORGAN'),
    (30, 2, 'Things that ring',                 'PHONE',    'DOORBELL', 'ALARM',     'TIMER'),
    (30, 3, '___ bell',                         'LIBERTY',  'COW',      'JINGLE',    'TACO'),
    (30, 4, 'Organs of the body',               'LIVER',    'LUNG',     'HEART',     'KIDNEY'),

    -- 31 Game Day
    (31, 1, 'Football positions',               'QUARTERBACK', 'LINEBACKER', 'KICKER', 'CENTER'),
    (31, 2, 'Tailgate food',                    'BURGER',   'BRATWURST', 'CHILI',    'NACHOS'),
    (31, 3, 'Ways to score in football',        'TOUCHDOWN', 'FIELD GOAL', 'SAFETY', 'CONVERSION'),
    (31, 4, 'Buffalo ___',                      'BILLS',    'WINGS',    'SABRES',    'SOLDIER'),

    -- 32 Office Hours
    (32, 1, 'Office supplies',                  'PAPERCLIP', 'POST-IT', 'HIGHLIGHTER', 'TAPE'),
    (32, 2, 'Things you ask a TF for',          'EXTENSION', 'REGRADE', 'HINT',      'LETTER'),
    (32, 3, 'Email sign-offs',                  'BEST',     'CHEERS',   'THANKS',    'REGARDS'),
    (32, 4, 'Hair ___',                         'CUT',      'SPRAY',    'BRUSH',     'TIE'),

    -- 33 Founders
    (33, 1, 'Companies started by people who went to Harvard', 'MICROSOFT', 'FACEBOOK', 'POLAROID', 'STRIPE'),
    (33, 2, 'Camera parts',                     'LENS',     'SHUTTER',  'FLASH',     'TRIPOD'),
    (33, 3, 'Harvard''s beginnings',            '1636',     'NEWTOWNE', 'PURITANS',  'BEQUEST'),
    (33, 4, '___book',                          'NOTE',     'YEAR',     'CHECK',     'TEXT'),

    -- 34 Liberal Arts
    (34, 1, 'Art forms',                        'SCULPTURE', 'PAINTING', 'POTTERY',  'PHOTOGRAPHY'),
    (34, 2, 'Painters, not Ninja Turtles',      'MONET',    'PICASSO',  'REMBRANDT', 'VERMEER'),
    (34, 3, 'The seven liberal arts',           'GRAMMAR',  'LOGIC',    'RHETORIC',  'ASTRONOMY'),
    (34, 4, 'Ninja Turtles',                    'LEONARDO', 'RAPHAEL',  'DONATELLO', 'MICHELANGELO'),

    -- 35 River Run
    (35, 1, 'Rivers',                           'CHARLES',  'MYSTIC',   'HUDSON',    'THAMES'),
    (35, 2, 'Small boats',                      'SCULL',    'CANOE',    'KAYAK',     'DINGHY'),
    (35, 3, '___ bank',                         'FOOD',     'BLOOD',    'PIGGY',     'SAND'),
    (35, 4, 'Texas Hold''em words',             'FLOP',     'TURN',     'RIVER',     'BLIND'),

    -- 36 Study Break
    (36, 1, 'Study snacks',                     'PRETZEL',  'POPCORN',  'TRAIL MIX', 'CHIPS'),
    (36, 2, 'Harvard libraries',                'HOUGHTON', 'TOZZER',   'GUTMAN',    'COUNTWAY'),
    (36, 3, '___ break',                        'COFFEE',   'SPRING',   'LUCKY',     'JAIL'),
    (36, 4, '___corn',                          'POP',      'CANDY',    'PEPPER',    'UNI'),

    -- 37 Hats Off
    (37, 1, 'Graduation day',                   'CAP',      'GOWN',     'DIPLOMA',   'TASSEL'),
    (37, 2, 'Hats',                             'BERET',    'FEDORA',   'BEANIE',    'BOWLER'),
    (37, 3, 'Latin phrases',                    'ALMA MATER', 'CARPE DIEM', 'ET CETERA', 'PER SE'),
    (37, 4, 'Bowling words',                    'STRIKE',   'SPARE',    'GUTTER',    'ALLEY'),

    -- 38 Dining Hall
    (38, 1, 'Utensils',                         'FORK',     'SPOON',    'KNIFE',     'LADLE'),
    (38, 2, 'Sandwiches',                       'REUBEN',   'BLT',      'PANINI',    'HOAGIE'),
    (38, 3, 'Things in a dining hall',          'TRAY',     'NAPKIN',   'SALAD BAR', 'CEREAL'),
    (38, 4, '___ club',                         'BOOK',     'FIGHT',    'GLEE',      'FINAL'),

    -- 39 Old Yale
    (39, 1, 'Yale residential colleges',        'BRANFORD', 'DAVENPORT', 'SILLIMAN', 'SAYBROOK'),
    (39, 2, 'British dog breeds',               'BULLDOG',  'BEAGLE',   'CORGI',     'WHIPPET'),
    (39, 3, 'At a tailgate',                    'COOLER',   'GRILL',    'TENT',      'CORNHOLE'),
    (39, 4, 'Lock brands',                      'YALE',     'MASTER',   'KWIKSET',   'SCHLAGE'),

    -- 40 Last Call
    (40, 1, 'Ways to say goodbye',              'ADIEU',    'CIAO',     'FAREWELL',  'CHEERIO'),
    (40, 2, 'After four years',                 'ALUMNI',   'THESIS',   'COMMENCEMENT', 'REUNION'),
    (40, 3, 'Class years',                      'FIRST-YEAR', 'SOPHOMORE', 'JUNIOR', 'SENIOR'),
    (40, 4, '___ call',                         'ROLL',     'CURTAIN',  'CLOSE',     'WAKE-UP');

-- ---------------------------------------------------------------- more puzzles 41-80 (added December 2026)
-- the following was generated with the help of claude and then modified

INSERT OR REPLACE INTO crimnections_puzzles (id, title) VALUES
    (41, 'Check Mate'),
    (42, 'Quad Life'),
    (43, 'Statehouse'),
    (44, 'Pudding'),
    (45, 'Cambridge Common'),
    (46, 'Lab Partners'),
    (47, 'Head of the Charles'),
    (48, 'Primal Scream'),
    (49, 'Annenberg'),
    (50, 'Yardfest'),
    (51, 'Polar Plunge'),
    (52, 'Mather Lather'),
    (53, 'Dunster Moose'),
    (54, 'Kirkland'),
    (55, 'Widener Steps'),
    (56, 'Memorial Church'),
    (57, 'Cold Brew'),
    (58, 'Housing Day'),
    (59, 'Out of Town'),
    (60, 'Freeze Frame'),
    (61, 'Comedy Hour'),
    (62, 'Veritas'),
    (63, 'Snow Day'),
    (64, 'Dorm Room'),
    (65, 'Brain Food'),
    (66, 'Sanders Theatre'),
    (67, 'The Coop'),
    (68, 'Leverett Towers'),
    (69, 'Test Kitchen'),
    (70, 'Weekend'),
    (71, 'Housing Lottery'),
    (72, 'Allston Bound'),
    (73, 'Map Room'),
    (74, 'Check In'),
    (75, 'Graduate School'),
    (76, 'Fly-By'),
    (77, 'Commons'),
    (78, 'Crimson Tide'),
    (79, 'Square Dance'),
    (80, 'Lights Out');

INSERT OR REPLACE INTO crimnections_groups (puzzle_id, level, category, word1, word2, word3, word4) VALUES
    -- 41 Check Mate
    (41, 1, 'Chess pieces', 'KNIGHT', 'BISHOP', 'ROOK', 'PAWN'),
    (41, 2, 'Noble titles', 'DUKE', 'EARL', 'BARON', 'COUNT'),
    (41, 3, 'Parts of a castle', 'MOAT', 'TOWER', 'KEEP', 'DRAWBRIDGE'),
    (41, 4, '___mate', 'CHECK', 'ROOM', 'CLASS', 'SOUL'),

    -- 42 Quad Life
    (42, 1, 'In the Radcliffe Quad', 'CABOT', 'CURRIER', 'PFORZHEIMER', 'HILLES'),
    (42, 2, 'Ways to get from the Quad to the Yard', 'WALK', 'SHUTTLE', 'BIKE', 'SCOOTER'),
    (42, 3, 'Four-sided shapes', 'SQUARE', 'RHOMBUS', 'TRAPEZOID', 'KITE'),
    (42, 4, 'Muscles, for short', 'QUAD', 'GLUTE', 'BICEP', 'DELT'),

    -- 43 Statehouse
    (43, 1, 'New England states', 'MAINE', 'VERMONT', 'CONNECTICUT', 'MASSACHUSETTS'),
    (43, 2, 'New England capitals', 'BOSTON', 'CONCORD', 'HARTFORD', 'AUGUSTA'),
    (43, 3, 'Places that border Boston', 'NEWTON', 'BROOKLINE', 'SOMERVILLE', 'QUINCY'),
    (43, 4, 'Boston streets', 'NEWBURY', 'BOYLSTON', 'HANOVER', 'TREMONT'),

    -- 44 Pudding
    (44, 1, 'Desserts', 'PIE', 'CAKE', 'BROWNIE', 'COOKIE'),
    (44, 2, '___ pudding', 'RICE', 'BREAD', 'CHOCOLATE', 'TAPIOCA'),
    (44, 3, 'People in a theater', 'USHER', 'UNDERSTUDY', 'DIRECTOR', 'PLAYWRIGHT'),
    (44, 4, 'Broadway musicals', 'CATS', 'RENT', 'HAMILTON', 'WICKED'),

    -- 45 Cambridge Common
    (45, 1, 'Trees', 'OAK', 'MAPLE', 'ELM', 'BIRCH'),
    (45, 2, 'Harvard Square spots', 'COOP', 'THE PIT', 'BRATTLE', 'KIOSK'),
    (45, 3, 'Revolutionary War figures', 'WASHINGTON', 'REVERE', 'ADAMS', 'HANCOCK'),
    (45, 4, 'Common ___', 'SENSE', 'COLD', 'GROUND', 'DENOMINATOR'),

    -- 46 Lab Partners
    (46, 1, 'Lab equipment', 'BEAKER', 'PIPETTE', 'BURNER', 'TEST TUBE'),
    (46, 2, 'Metric units', 'GRAM', 'LITER', 'METER', 'KELVIN'),
    (46, 3, 'Scientists with laws named after them', 'NEWTON', 'BOYLE', 'OHM', 'HOOKE'),
    (46, 4, '___ cell', 'STEM', 'FUEL', 'PRISON', 'SOLAR'),

    -- 47 Head of the Charles
    (47, 1, 'On your face', 'EAR', 'NOSE', 'CHIN', 'BROW'),
    (47, 2, 'Boathouses on the Charles', 'WELD', 'NEWELL', 'DEWOLFE', 'RIVERSIDE'),
    (47, 3, 'Parts of a river', 'BANK', 'MOUTH', 'BED', 'CURRENT'),
    (47, 4, 'Head___', 'BAND', 'LINE', 'LIGHT', 'START'),

    -- 48 Primal Scream
    (48, 1, 'Ways to shout', 'YELL', 'HOLLER', 'SHRIEK', 'ROAR'),
    (48, 2, 'Months with 30 days', 'APRIL', 'JUNE', 'SEPTEMBER', 'NOVEMBER'),
    (48, 3, 'Track events', 'SPRINT', 'RELAY', 'MARATHON', 'HURDLES'),
    (48, 4, 'Prime numbers', 'TWO', 'THREE', 'FIVE', 'SEVEN'),

    -- 49 Annenberg
    (49, 1, 'Meals', 'BREAKFAST', 'BRUNCH', 'LUNCH', 'DINNER'),
    (49, 2, 'Kitchen appliances', 'TOASTER', 'BLENDER', 'MICROWAVE', 'OVEN'),
    (49, 3, 'Hogwarts houses', 'GRYFFINDOR', 'HUFFLEPUFF', 'RAVENCLAW', 'SLYTHERIN'),
    (49, 4, '___ hall', 'TOWN', 'MUSIC', 'MESS', 'POOL'),

    -- 50 Yardfest
    (50, 1, 'Music genres', 'ROCK', 'JAZZ', 'POP', 'FOLK'),
    (50, 2, 'At a concert', 'STAGE', 'AMP', 'ENCORE', 'MOSH PIT'),
    (50, 3, 'Imperial units', 'FOOT', 'INCH', 'MILE', 'ACRE'),
    (50, 4, '___stick', 'JOY', 'YARD', 'DRUM', 'CHOP'),

    -- 51 Polar Plunge
    (51, 1, 'Kinds of bear', 'POLAR', 'GRIZZLY', 'PANDA', 'BLACK'),
    (51, 2, 'Cold places', 'ARCTIC', 'TUNDRA', 'GLACIER', 'ANTARCTICA'),
    (51, 3, 'Things that melt', 'SNOW', 'BUTTER', 'CHOCOLATE', 'CANDLE'),
    (51, 4, 'Ice ___', 'AGE', 'CREAM', 'SKATE', 'BERG'),

    -- 52 Mather Lather
    (52, 1, 'In the shower', 'SHAMPOO', 'TOWEL', 'TOOTHBRUSH', 'LOOFAH'),
    (52, 2, 'Bubbles', 'FOAM', 'SUDS', 'FROTH', 'LATHER'),
    (52, 3, 'Architecture styles', 'GOTHIC', 'BAROQUE', 'BRUTALIST', 'GEORGIAN'),
    (52, 4, '___ opera', 'SOAP', 'SPACE', 'ROCK', 'GRAND'),

    -- 53 Dunster Moose
    (53, 1, 'Deer family', 'MOOSE', 'ELK', 'CARIBOU', 'REINDEER'),
    (53, 2, 'Canadian provinces', 'ONTARIO', 'QUEBEC', 'ALBERTA', 'MANITOBA'),
    (53, 3, 'Hockey words', 'PUCK', 'STICK', 'RINK', 'ZAMBONI'),
    (53, 4, 'Hair products', 'GEL', 'MOUSSE', 'SPRAY', 'POMADE'),

    -- 54 Kirkland
    (54, 1, 'Big-box stores', 'COSTCO', 'TARGET', 'WALMART', 'IKEA'),
    (54, 2, 'Star Trek captains', 'KIRK', 'PICARD', 'JANEWAY', 'SISKO'),
    (54, 3, 'Houses not named after a Harvard president', 'ADAMS', 'CABOT', 'CURRIER', 'PFORZHEIMER'),
    (54, 4, '___land', 'DISNEY', 'WONDER', 'HOME', 'MAIN'),

    -- 55 Widener Steps
    (55, 1, 'Ways to go up', 'STAIRS', 'LADDER', 'ELEVATOR', 'ESCALATOR'),
    (55, 2, 'Dances', 'SALSA', 'TANGO', 'WALTZ', 'FOXTROT'),
    (55, 3, 'Famous ships', 'TITANIC', 'MAYFLOWER', 'ENDURANCE', 'BEAGLE'),
    (55, 4, 'Step___', 'MOTHER', 'SON', 'CHILD', 'STOOL'),

    -- 56 Memorial Church
    (56, 1, 'Winter celebrations', 'CHRISTMAS', 'HANUKKAH', 'KWANZAA', 'SOLSTICE'),
    (56, 2, 'Tall, pointed structures', 'STEEPLE', 'SPIRE', 'OBELISK', 'MINARET'),
    (56, 3, 'Harvard Yard buildings that aren''t dorms', 'SEVER', 'EMERSON', 'BOYLSTON', 'ROBINSON'),
    (56, 4, 'Memorial ___', 'DAY', 'DRIVE', 'HALL', 'SERVICE'),

    -- 57 Cold Brew
    (57, 1, 'Teas', 'GREEN', 'CHAI', 'OOLONG', 'EARL GREY'),
    (57, 2, 'Coffee chains', 'STARBUCKS', 'DUNKIN''', 'PEET''S', 'TATTE'),
    (57, 3, 'Starbucks cup sizes', 'TALL', 'GRANDE', 'VENTI', 'TRENTA'),
    (57, 4, '___ bean', 'JELLY', 'KIDNEY', 'PINTO', 'LIMA'),

    -- 58 Housing Day
    (58, 1, 'Moving supplies', 'BOX', 'TAPE', 'BUBBLE WRAP', 'DOLLY'),
    (58, 2, 'Parts of a house', 'ATTIC', 'BASEMENT', 'PORCH', 'CHIMNEY'),
    (58, 3, 'Royal houses', 'TUDOR', 'WINDSOR', 'YORK', 'STUART'),
    (58, 4, '___house', 'GREEN', 'LIGHT', 'DOG', 'FARM'),

    -- 59 Out of Town
    (59, 1, 'Newspaper names', 'GLOBE', 'HERALD', 'TIMES', 'POST'),
    (59, 2, 'Magazines', 'VOGUE', 'PEOPLE', 'WIRED', 'ATLANTIC'),
    (59, 3, 'Newspaper sections', 'SPORTS', 'OPINION', 'ARTS', 'OBITUARIES'),
    (59, 4, '___ paper', 'TOILET', 'WAX', 'TISSUE', 'CONSTRUCTION'),

    -- 60 Freeze Frame
    (60, 1, 'Famous statues', 'LIBERTY', 'DAVID', 'THINKER', 'SPHINX'),
    (60, 2, 'Sculpting materials', 'MARBLE', 'CLAY', 'GRANITE', 'WAX'),
    (60, 3, 'Wedding anniversary gifts', 'PAPER', 'TIN', 'SILVER', 'DIAMOND'),
    (60, 4, '___ tag', 'FREEZE', 'LASER', 'PRICE', 'NAME'),

    -- 61 Comedy Hour
    (61, 1, 'Kinds of comedy', 'SKETCH', 'STANDUP', 'IMPROV', 'SATIRE'),
    (61, 2, 'Late-night hosts', 'CONAN', 'FALLON', 'COLBERT', 'KIMMEL'),
    (61, 3, 'The Simpsons', 'HOMER', 'MARGE', 'BART', 'LISA'),
    (61, 4, '___line', 'PUNCH', 'DEAD', 'SKY', 'HEM'),

    -- 62 Veritas
    (62, 1, 'Truthfulness', 'FACT', 'HONESTY', 'CANDOR', 'VERITY'),
    (62, 2, 'Fairy tale characters', 'PINOCCHIO', 'CINDERELLA', 'RAPUNZEL', 'GOLDILOCKS'),
    (62, 3, 'English words borrowed from Latin', 'AGENDA', 'ALIBI', 'VETO', 'STATUS'),
    (62, 4, 'Half___', 'TIME', 'LIFE', 'MOON', 'PIPE'),

    -- 63 Snow Day
    (63, 1, 'Winter sports', 'SKIING', 'SLEDDING', 'SNOWBOARDING', 'SKATING'),
    (63, 2, 'Building a snowman', 'CARROT', 'COAL', 'SCARF', 'BUTTONS'),
    (63, 3, 'Frozen characters', 'ELSA', 'ANNA', 'OLAF', 'KRISTOFF'),
    (63, 4, 'Snow___', 'BALL', 'FLAKE', 'PLOW', 'GLOBE'),

    -- 64 Dorm Room
    (64, 1, 'Furniture', 'BED', 'DESK', 'DRESSER', 'COUCH'),
    (64, 2, 'Light sources', 'LAMP', 'CANDLE', 'LANTERN', 'FLASHLIGHT'),
    (64, 3, 'Mattress sizes', 'TWIN', 'FULL', 'QUEEN', 'KING'),
    (64, 4, '___ room', 'BATH', 'CLASS', 'CHAT', 'ESCAPE'),

    -- 65 Brain Food
    (65, 1, 'Nuts', 'ALMOND', 'CASHEW', 'PECAN', 'WALNUT'),
    (65, 2, 'Parts of the brain', 'CORTEX', 'CEREBELLUM', 'HIPPOCAMPUS', 'AMYGDALA'),
    (65, 3, 'Nerve-cell words', 'NEURON', 'SYNAPSE', 'AXON', 'DENDRITE'),
    (65, 4, '___storm', 'BRAIN', 'SNOW', 'THUNDER', 'SAND'),

    -- 66 Sanders Theatre
    (66, 1, 'Parts of a theater', 'STAGE', 'CURTAIN', 'BALCONY', 'AISLE'),
    (66, 2, 'Famous Sanderses', 'BERNIE', 'COLONEL', 'BARRY', 'DEION'),
    (66, 3, 'CS50 problem sets', 'MARIO', 'CAESAR', 'SPELLER', 'FILTER'),
    (66, 4, '___ act', 'BALANCING', 'CLASS', 'DISAPPEARING', 'OPENING'),

    -- 67 The Coop
    (67, 1, 'Farm birds', 'HEN', 'ROOSTER', 'DUCK', 'GOOSE'),
    (67, 2, 'School supplies', 'BINDER', 'HIGHLIGHTER', 'NOTEBOOK', 'PENCIL'),
    (67, 3, 'Tops', 'HOODIE', 'CARDIGAN', 'POLO', 'BLAZER'),
    (67, 4, 'Made with feathers', 'PILLOW', 'BOA', 'QUILL', 'DUSTER'),

    -- 68 Leverett Towers
    (68, 1, 'Famous towers', 'EIFFEL', 'PISA', 'LONDON', 'CN'),
    (68, 2, 'The Lord of the Rings', 'FRODO', 'GANDALF', 'ARAGORN', 'LEGOLAS'),
    (68, 3, 'Cartoon rabbits', 'BUGS', 'PETER', 'ROGER', 'THUMPER'),
    (68, 4, '___ tower', 'CONTROL', 'CLOCK', 'WATER', 'IVORY'),

    -- 69 Test Kitchen
    (69, 1, 'Spices', 'CINNAMON', 'PAPRIKA', 'CUMIN', 'NUTMEG'),
    (69, 2, 'Ways to cook', 'BAKE', 'ROAST', 'GRILL', 'SAUTE'),
    (69, 3, 'Famous chefs', 'CHILD', 'RAMSAY', 'BOURDAIN', 'FIERI'),
    (69, 4, '___ pepper', 'BELL', 'CHILI', 'BLACK', 'DR'),

    -- 70 Weekend
    (70, 1, 'Lazy weekend plans', 'NAP', 'BINGE', 'LOUNGE', 'SNOOZE'),
    (70, 2, 'Days named after Norse gods', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY'),
    (70, 3, 'Norse gods', 'ODIN', 'THOR', 'LOKI', 'FREYA'),
    (70, 4, '___ end', 'WEEK', 'DEAD', 'BOOK', 'BACK'),

    -- 71 Housing Lottery
    (71, 1, 'Games of chance', 'BINGO', 'ROULETTE', 'BLACKJACK', 'POKER'),
    (71, 2, 'Good-luck charms', 'CLOVER', 'HORSESHOE', 'PENNY', 'RABBIT''S FOOT'),
    (71, 3, 'Ways to draw', 'SKETCH', 'DOODLE', 'TRACE', 'SHADE'),
    (71, 4, 'Jack___', 'POT', 'KNIFE', 'RABBIT', 'HAMMER'),

    -- 72 Allston Bound
    (72, 1, 'Kinds of engineering', 'CIVIL', 'MECHANICAL', 'ELECTRICAL', 'CHEMICAL'),
    (72, 2, 'Simple machines', 'LEVER', 'PULLEY', 'WEDGE', 'SCREW'),
    (72, 3, 'Movie robots', 'WALL-E', 'C-3PO', 'R2-D2', 'BAYMAX'),
    (72, 4, 'Second ___', 'HAND', 'NATURE', 'GUESS', 'WIND'),

    -- 73 Map Room
    (73, 1, 'Continents', 'AFRICA', 'ASIA', 'EUROPE', 'AUSTRALIA'),
    (73, 2, 'Oceans', 'PACIFIC', 'ATLANTIC', 'INDIAN', 'ARCTIC'),
    (73, 3, 'Explorers', 'COLUMBUS', 'MAGELLAN', 'COOK', 'POLO'),
    (73, 4, 'Things with scales', 'FISH', 'PIANO', 'MAP', 'SNAKE'),

    -- 74 Check In
    (74, 1, 'Hotel staff', 'BELLHOP', 'CONCIERGE', 'VALET', 'HOUSEKEEPER'),
    (74, 2, 'In a hotel room', 'MINIBAR', 'ROBE', 'SLIPPERS', 'KEY CARD'),
    (74, 3, 'Hotel chains', 'HILTON', 'MARRIOTT', 'HYATT', 'SHERATON'),
    (74, 4, 'Check___', 'LIST', 'POINT', 'OUT', 'UP'),

    -- 75 Graduate School
    (75, 1, 'Degrees', 'BACHELOR', 'MASTER', 'DOCTOR', 'ASSOCIATE'),
    (75, 2, 'Medical specialties', 'CARDIOLOGY', 'NEUROLOGY', 'PEDIATRICS', 'DERMATOLOGY'),
    (75, 3, 'Courtroom words', 'PLAINTIFF', 'VERDICT', 'AFFIDAVIT', 'SUBPOENA'),
    (75, 4, 'Doctor ___', 'WHO', 'STRANGE', 'DOLITTLE', 'SEUSS'),

    -- 76 Fly-By
    (76, 1, 'Flying insects', 'BEE', 'WASP', 'MOTH', 'MOSQUITO'),
    (76, 2, 'Aircraft', 'DRONE', 'BLIMP', 'GLIDER', 'JET'),
    (76, 3, 'In a bag lunch', 'WRAP', 'CHIPS', 'APPLE', 'COOKIE'),
    (76, 4, 'Fly___', 'WHEEL', 'PAPER', 'TRAP', 'WEIGHT'),

    -- 77 Commons
    (77, 1, 'Popular pets', 'DOG', 'CAT', 'HAMSTER', 'GOLDFISH'),
    (77, 2, 'Pond animals', 'FROG', 'TURTLE', 'DUCK', 'NEWT'),
    (77, 3, 'Cold symptoms', 'COUGH', 'SNEEZE', 'FEVER', 'SNIFFLES'),
    (77, 4, '___sense', 'COMMON', 'SIXTH', 'HORSE', 'NON'),

    -- 78 Crimson Tide
    (78, 1, 'Ocean movement', 'WAVE', 'SWELL', 'SURF', 'CURRENT'),
    (78, 2, 'Laundry detergents', 'TIDE', 'GAIN', 'ALL', 'CHEER'),
    (78, 3, 'College team names', 'CRIMSON', 'ORANGE', 'CARDINAL', 'BIG GREEN'),
    (78, 4, 'Sea___', 'SHELL', 'WEED', 'HORSE', 'GULL'),

    -- 79 Square Dance
    (79, 1, 'Shapes', 'CIRCLE', 'TRIANGLE', 'OVAL', 'HEXAGON'),
    (79, 2, 'Square-dance moves', 'DO-SI-DO', 'PROMENADE', 'ALLEMANDE', 'SWING'),
    (79, 3, 'Boston squares', 'COPLEY', 'KENMORE', 'DEWEY', 'SCOLLAY'),
    (79, 4, 'Famous squares around the world', 'TIMES', 'RED', 'TRAFALGAR', 'TIANANMEN'),

    -- 80 Lights Out
    (80, 1, 'Bedtime things', 'PAJAMAS', 'PILLOW', 'BLANKET', 'TEDDY BEAR'),
    (80, 2, 'Phases of the moon', 'CRESCENT', 'GIBBOUS', 'NEW', 'FULL'),
    (80, 3, 'Animals that glow', 'FIREFLY', 'ANGLERFISH', 'JELLYFISH', 'GLOWWORM'),
    (80, 4, 'Night___', 'CAP', 'MARE', 'FALL', 'GOWN');
