CREATE TABLE IF NOT EXISTS crimnections_levels (
    level   INTEGER PRIMARY KEY CHECK (level BETWEEN 1 AND 4),
    name    TEXT NOT NULL,
    blurb   TEXT NOT NULL,
    emoji   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS crimnections_puzzles (
    id      INTEGER PRIMARY KEY,
    title   TEXT NOT NULL              -- a nickname for the puzzle, shown under the board
);

-- One row per group: four rows (levels 1-4) per puzzle.
CREATE TABLE IF NOT EXISTS crimnections_groups (
    puzzle_id INTEGER NOT NULL REFERENCES crimnections_puzzles(id),
    level     INTEGER NOT NULL REFERENCES crimnections_levels(level),
    category  TEXT NOT NULL,           -- what the four words have in common
    word1     TEXT NOT NULL,
    word2     TEXT NOT NULL,
    word3     TEXT NOT NULL,
    word4     TEXT NOT NULL,
    PRIMARY KEY (puzzle_id, level)
);

-- ---------------------------------------------------------------- levels

INSERT OR REPLACE INTO crimnections_levels (level, name, blurb, emoji) VALUES
    (1, 'Freshman',  'The most obvious',       '🟨'),
    (2, 'Sophomore', 'A bit trickier',         '🟩'),
    (3, 'Junior',    'Know your campus',       '🟦'),
    (4, 'Senior',    'The sneakiest',          '🟥');

-- ---------------------------------------------------------------- puzzles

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

INSERT OR REPLACE INTO crimnections_groups (puzzle_id, level, category, word1, word2, word3, word4) VALUES
    -- 1. Opening Day
    (1, 1, 'Harvard libraries',                 'WIDENER',  'LAMONT',   'HOUGHTON',  'PUSEY'),
    (1, 2, 'Ivy League mascots',                'BULLDOG',  'TIGER',    'LION',      'BEAR'),
    (1, 3, 'Rowing words',                      'OAR',      'ERG',      'SCULL',     'SHELL'),
    (1, 4, 'Cambridge ___ Square',              'CENTRAL',  'PORTER',   'INMAN',     'KENDALL'),

    -- 2. Press Pass
    (2, 1, 'First-year dorms in the Yard',      'WELD',     'GRAYS',    'THAYER',    'HOLLIS'),
    (2, 2, 'Harvard student publications',      'CRIMSON',  'LAMPOON',  'ADVOCATE',  'INDEPENDENT'),
    (2, 3, 'U.S. presidents with Harvard degrees', 'KENNEDY', 'OBAMA',  'ROOSEVELT', 'HAYES'),
    (2, 4, 'Finish the tradition: Hasty ___, Primal ___, Housing ___, Head of the ___',
                                                'PUDDING',  'SCREAM',   'DAY',       'CHARLES'),

    -- 3. Founding Fathers
    (3, 1, 'Harvard schools, abbreviated',      'HBS',      'HLS',      'HKS',       'GSD'),
    (3, 2, 'Writers who studied at Harvard',    'EMERSON',  'THOREAU',  'UPDIKE',    'CUMMINGS'),
    (3, 3, 'Houses named for Harvard presidents', 'DUNSTER', 'QUINCY',  'KIRKLAND',  'LEVERETT'),
    (3, 4, 'Final clubs that are also animals', 'FOX',      'OWL',      'FLY',       'BEE'),

    -- 4. Hall Pass
    (4, 1, 'Harvard museums',                   'FOGG',     'PEABODY',  'SACKLER',   'BUSCH-REISINGER'),
    (4, 2, 'Rowing terms',                      'COXSWAIN', 'STROKE',   'BOW',       'CATCH'),
    (4, 3, 'Harvard athletic venues',           'BRIGHT-LANDRY', 'LAVIETES', 'BLODGETT', 'DILLON'),
    (4, 4, '___ Hall, in Harvard Yard',         'SEVER',    'EMERSON',  'BOYLSTON',  'ROBINSON'),

    -- 5. Red Line
    (5, 1, 'Red Line stops',                    'ALEWIFE',  'DAVIS',    'PORTER',    'KENDALL'),
    (5, 2, 'Other Ivy League schools',          'YALE',     'BROWN',    'PENN',      'CORNELL'),
    (5, 3, 'Campus nicknames',                  'BERG',     'PFOHO',    'COOP',      'MAC'),
    (5, 4, 'The John Harvard statue',           'FOOT',     'FRENCH',   'BRONZE',    '1884'),

    -- 6. Presidential Material
    (6, 1, 'River Houses',                      'WINTHROP', 'MATHER',   'ELIOT',     'LOWELL'),
    (6, 2, 'Recent Harvard presidents',         'BACOW',    'FAUST',    'SUMMERS',   'BOK'),
    (6, 3, 'Famous people who left Harvard early', 'GATES', 'ZUCKERBERG', 'DAMON',   'SEEGER'),
    (6, 4, 'Harvard ___',                       'BRIDGE',   'SQUARE',   'YARD',      'STADIUM'),

    -- 7. Down the Road
    (7, 1, 'First-year dorms in the Yard',      'CANADAY',  'MATTHEWS', 'STOUGHTON', 'HOLWORTHY'),
    (7, 2, 'Harvard ___ School',                'LAW',      'BUSINESS', 'DIVINITY',  'MEDICAL'),
    (7, 3, 'Boston-area colleges',              'MIT',      'TUFTS',    'BRANDEIS',  'WELLESLEY'),
    (7, 4, 'Famous course numbers: CS ___, Math ___, Stat ___, Ec ___',
                                                '50',       '55',       '110',       '10'),

    -- 8. Commencement
    (8, 1, 'On the Quad',                       'CABOT',    'CURRIER',  'PFORZHEIMER', 'RADCLIFFE'),
    (8, 2, 'Cambridge streets',                 'BRATTLE',  'GARDEN',   'MOUNT AUBURN', 'PLYMPTON'),
    (8, 3, 'Charles River bridges',             'WEEKS',    'ANDERSON', 'ELIOT',     'LONGFELLOW'),
    (8, 4, 'Harvard Commencement',              'TERCENTENARY', 'SHERIFF', 'LATIN',  'DIPLOMA'),

    -- 9. Across the River
    (9, 1, 'Actors with Harvard degrees',       'PORTMAN',  'LEMMON',   'JONES',     'LITHGOW'),
    (9, 2, 'Harvard in Allston',                'STADIUM',  'HBS',      'SEC',       'BAKER'),
    (9, 3, 'Houses that share a name with a Massachusetts town', 'QUINCY', 'LOWELL', 'WINTHROP', 'ADAMS'),
    (9, 4, 'Harvard ___, away from campus',     'BEETS',    'MARK I',   'SENTENCES', 'ARCHITECTURE'),

    -- 10. The Game
    (10, 1, 'First-year dorms',                 'WIGGLESWORTH', 'HURLBUT', 'MOWER',  'LIONEL'),
    (10, 2, 'Harvard traditions',               'PRIMAL SCREAM', 'YARDFEST', 'HOUSING DAY', 'THE GAME'),
    (10, 3, 'Words on Dexter Gate',             'ENTER',    'GROW',     'WISDOM',    'DEPART'),
    (10, 4, 'All about Yale',                   'ELI',      'SKULL',    'BOOLA',     'NEW HAVEN');
-- ---------------------------------------------------------------- more puzzles (added December 2026)
-- Each one hides at least one red herring: a word that looks like it fits two groups.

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
    -- 11. Breakfast Club
    (11, 1, 'Coffee drinks',                    'LATTE',    'MOCHA',    'ESPRESSO',  'AMERICANO'),
    (11, 2, 'Breakfast foods',                  'BAGEL',    'WAFFLE',   'OMELET',    'GRANOLA'),
    (11, 3, '___cake',                          'PAN',      'CUP',      'CHEESE',    'SHORT'),
    (11, 4, '___ Bowl',                         'ROSE',     'SUPER',    'YALE',      'SUGAR'),

    -- 12. Science Center
    (12, 1, 'Planets',                          'MARS',     'VENUS',    'SATURN',    'JUPITER'),
    (12, 2, 'Chemical elements',                'GOLD',     'IRON',     'NEON',      'CARBON'),
    (12, 3, 'Harvard science labs',             'LYMAN',    'JEFFERSON', 'MALLINCKRODT', 'CONVERSE'),
    (12, 4, 'Roman goddesses that aren''t planets', 'JUNO', 'MINERVA',  'VESTA',     'DIANA'),

    -- 13. Yard Sale
    (13, 1, 'First-year dorms in the Yard',     'STRAUS',   'APLEY',    'HURLBUT',   'THAYER'),
    (13, 2, 'Garden tools',                     'RAKE',     'HOE',      'SHOVEL',    'TROWEL'),
    (13, 3, 'Gates into Harvard Yard',          'JOHNSTON', 'DEXTER',   'MEYER',     'BRADSTREET'),
    (13, 4, '___ sale',                         'GARAGE',   'BAKE',     'FIRE',      'CLEARANCE'),

    -- 14. Final Round
    (14, 1, 'Exam-period words',                'PROCTOR',  'BLUEBOOK', 'CRAM',      'CURVE'),
    (14, 2, 'Harvard final clubs',              'PORCELLIAN', 'SPEE',   'DELPHIC',   'PHOENIX'),
    (14, 3, 'Mythical creatures',               'GRIFFIN',  'HYDRA',    'DRAGON',    'UNICORN'),
    (14, 4, 'Card games',                       'BRIDGE',   'HEARTS',   'SPADES',    'POKER'),

    -- 15. Charles in Charge
    (15, 1, 'Boston pro teams',                 'CELTICS',  'BRUINS',   'PATRIOTS',  'RED SOX'),
    (15, 2, 'Boats on the Charles',             'SAILBOAT', 'KAYAK',    'CANOE',     'SCULL'),
    (15, 3, 'Boston neighborhoods',             'BACK BAY', 'BEACON HILL', 'SOUTH END', 'NORTH END'),
    (15, 4, 'Famous Charleses',                 'DARWIN',   'DICKENS',  'ELIOT',     'SCHULZ'),

    -- 16. Bookworm
    (16, 1, 'Harvard libraries',                'WIDENER',  'LAMONT',   'CABOT',     'BAKER'),
    (16, 2, 'Punctuation marks',                'COMMA',    'COLON',    'DASH',      'PERIOD'),
    (16, 3, 'Parts of a book',                  'SPINE',    'JACKET',   'INDEX',     'CHAPTER'),
    (16, 4, '___mark',                          'LAND',     'BENCH',    'BOOK',      'TRADE'),

    -- 17. Crimson and Clover
    (17, 1, 'Shades of red',                    'CRIMSON',  'SCARLET',  'MAROON',    'RUBY'),
    (17, 2, 'Card suits',                       'CLUB',     'HEART',    'SPADE',     'DIAMOND'),
    (17, 3, 'Gemstones',                        'EMERALD',  'SAPPHIRE', 'TOPAZ',     'OPAL'),
    (17, 4, 'Red ___',                          'LINE',     'SOX',      'SEA',       'CROSS'),

    -- 18. Shopping Period
    (18, 1, 'In your backpack',                 'PENCIL',   'BINDER',   'ERASER',    'LAPTOP'),
    (18, 2, 'Gen Ed categories, first word',    'AESTHETICS', 'ETHICS', 'HISTORIES', 'SCIENCE'),
    (18, 3, 'Seasons',                          'FALL',     'SPRING',   'SUMMER',    'WINTER'),
    (18, 4, '___word',                          'PASS',     'CROSS',    'KEY',       'BUZZ'),

    -- 19. Musical Chairs
    (19, 1, 'Orchestra instruments',            'CELLO',    'VIOLA',    'OBOE',      'TUBA'),
    (19, 2, 'Harvard a cappella groups',        'KROKODILOES', 'PITCHES', 'OPPORTUNES', 'VERITONES'),
    (19, 3, 'Harvard performance spaces',       'SANDERS',  'PAINE',    'LOEB',      'AGASSIZ'),
    (19, 4, 'Things with keys',                 'PIANO',    'MAP',      'FLORIDA',   'KEYBOARD'),

    -- 20. Cold Snap
    (20, 1, 'Winter gear',                      'PARKA',    'MITTENS',  'SCARF',     'BEANIE'),
    (20, 2, 'Precipitation',                    'SLEET',    'HAIL',     'RAIN',      'DRIZZLE'),
    (20, 3, 'Storms',                           'BLIZZARD', 'SQUALL',   'MONSOON',   'TYPHOON'),
    (20, 4, '___man',                           'SNOW',     'SPIDER',   'IRON',      'FRESH'),

    -- 21. Faces of Harvard
    (21, 1, 'Past Harvard presidents',          'CONANT',   'PUSEY',    'RUDENSTINE', 'GARBER'),
    (21, 2, 'U.S. coins',                       'PENNY',    'NICKEL',   'DIME',      'QUARTER'),
    (21, 3, 'Faces on U.S. money',              'LINCOLN',  'WASHINGTON', 'HAMILTON', 'FRANKLIN'),
    (21, 4, 'First-year dorms',                 'PENNYPACKER', 'GREENOUGH', 'CANADAY', 'MATTHEWS'),

    -- 22. Square Meals
    (22, 1, 'Pizza toppings',                   'PEPPERONI', 'MUSHROOM', 'OLIVE',    'ANCHOVY'),
    (22, 2, 'Harvard Square eateries',          'PINOCCHIOS', 'FELIPES', 'BARTLEYS', 'SANTOUKA'),
    (22, 3, 'Pasta shapes',                     'PENNE',    'ORZO',     'FUSILLI',   'RIGATONI'),
    (22, 4, 'Things with a crust',              'PIE',      'EARTH',    'BREAD',     'PIZZA'),

    -- 23. Ivy Walls
    (23, 1, 'Ivy League towns',                 'NEW HAVEN', 'PRINCETON', 'ITHACA',  'HANOVER'),
    (23, 2, 'Climbing plants',                  'CLEMATIS', 'WISTERIA', 'GRAPEVINE', 'HONEYSUCKLE'),
    (23, 3, 'Ivy League nicknames',             'QUAKERS',  'BIG RED',  'BIG GREEN', 'ELIS'),
    (23, 4, 'Poison ___',                       'IVY',      'PEN',      'DART',      'APPLE'),

    -- 24. Cambridge Commute
    (24, 1, 'Ways to get around',               'BIKE',     'BUS',      'SUBWAY',    'SCOOTER'),
    (24, 2, 'MBTA subway line colors',          'RED',      'GREEN',    'ORANGE',    'BLUE'),
    (24, 3, 'Red Line stops south of downtown', 'BROADWAY', 'ANDREW',   'ASHMONT',   'BRAINTREE'),
    (24, 4, 'Bike parts',                       'PEDAL',    'SPOKE',    'CHAIN',     'SADDLE'),

    -- 25. Lecture Hall
    (25, 1, 'Teaching titles',                  'PROFESSOR', 'LECTURER', 'PRECEPTOR', 'TUTOR'),
    (25, 2, 'Harvard concentrations',           'GOVERNMENT', 'ECONOMICS', 'HISTORY', 'PHYSICS'),
    (25, 3, 'Harvard schools, abbreviated',     'FAS',      'SEAS',     'GSE',       'HDS'),
    (25, 4, '___ hours',                        'OFFICE',   'HAPPY',    'BUSINESS',  'QUIET'),

    -- 26. Night Owls
    (26, 1, 'Birds',                            'HAWK',     'ROBIN',    'SPARROW',   'CARDINAL'),
    (26, 2, 'Harvard final clubs',              'OWL',      'FLY',      'FOX',       'BEE'),
    (26, 3, 'Late-night words',                 'INSOMNIA', 'ALL-NIGHTER', 'MIDNIGHT', 'NIGHTCAP'),
    (26, 4, 'Batman villains',                  'PENGUIN',  'JOKER',    'RIDDLER',   'BANE'),

    -- 27. Admissions Office
    (27, 1, 'Parts of an application',          'ESSAY',    'TRANSCRIPT', 'INTERVIEW', 'PORTFOLIO'),
    (27, 2, 'Admissions decisions',             'ADMIT',    'DENY',     'DEFER',     'WAITLIST'),
    (27, 3, 'Standardized tests',               'SAT',      'ACT',      'AP',        'IB'),
    (27, 4, 'Early ___',                        'ACTION',   'BIRD',     'RISER',     'ADOPTER'),

    -- 28. Declared
    (28, 1, 'Science concentrations',           'PHYSICS',  'CHEMISTRY', 'ASTROPHYSICS', 'NEUROSCIENCE'),
    (28, 2, 'Humanities concentrations',        'PHILOSOPHY', 'CLASSICS', 'LINGUISTICS', 'FOLKLORE'),
    (28, 3, 'Languages taught at Harvard',      'SWAHILI',  'TAGALOG',  'YIDDISH',   'SANSKRIT'),
    (28, 4, '___ muffin',                       'ENGLISH',  'BLUEBERRY', 'CORN',     'BRAN'),

    -- 29. Tourist Trap
    (29, 1, 'Freedom Trail stops',              'FANEUIL HALL', 'BUNKER HILL', 'OLD NORTH', 'STATE HOUSE'),
    (29, 2, 'Boston-area sports venues',        'FENWAY',   'TD GARDEN', 'GILLETTE', 'AGGANIS'),
    (29, 3, 'Boston green spaces',              'COMMON',   'PUBLIC GARDEN', 'ESPLANADE', 'FENS'),
    (29, 4, '___ trap',                         'SPEED',    'MOUSE',    'SAND',      'BEAR'),

    -- 30. Bell Tower
    (30, 1, 'Inside a church',                  'PEW',      'ALTAR',    'STEEPLE',   'ORGAN'),
    (30, 2, 'Things that ring',                 'PHONE',    'DOORBELL', 'ALARM',     'TIMER'),
    (30, 3, '___ bell',                         'LIBERTY',  'COW',      'JINGLE',    'TACO'),
    (30, 4, 'Organs of the body',               'LIVER',    'LUNG',     'HEART',     'KIDNEY'),

    -- 31. Game Day
    (31, 1, 'Football positions',               'QUARTERBACK', 'LINEBACKER', 'KICKER', 'CENTER'),
    (31, 2, 'Tailgate food',                    'BURGER',   'BRATWURST', 'CHILI',    'NACHOS'),
    (31, 3, 'Ways to score in football',        'TOUCHDOWN', 'FIELD GOAL', 'SAFETY', 'CONVERSION'),
    (31, 4, 'Buffalo ___',                      'BILLS',    'WINGS',    'SABRES',    'SOLDIER'),

    -- 32. Office Hours
    (32, 1, 'Office supplies',                  'PAPERCLIP', 'POST-IT', 'HIGHLIGHTER', 'TAPE'),
    (32, 2, 'Things you ask a TF for',          'EXTENSION', 'REGRADE', 'HINT',      'LETTER'),
    (32, 3, 'Email sign-offs',                  'BEST',     'CHEERS',   'THANKS',    'REGARDS'),
    (32, 4, 'Hair ___',                         'CUT',      'SPRAY',    'BRUSH',     'TIE'),

    -- 33. Founders
    (33, 1, 'Companies started by people who went to Harvard', 'MICROSOFT', 'FACEBOOK', 'POLAROID', 'STRIPE'),
    (33, 2, 'Camera parts',                     'LENS',     'SHUTTER',  'FLASH',     'TRIPOD'),
    (33, 3, 'Harvard''s beginnings',            '1636',     'NEWTOWNE', 'PURITANS',  'BEQUEST'),
    (33, 4, '___book',                          'NOTE',     'YEAR',     'CHECK',     'TEXT'),

    -- 34. Liberal Arts
    (34, 1, 'Art forms',                        'SCULPTURE', 'PAINTING', 'POTTERY',  'PHOTOGRAPHY'),
    (34, 2, 'Painters, not Ninja Turtles',      'MONET',    'PICASSO',  'REMBRANDT', 'VERMEER'),
    (34, 3, 'The seven liberal arts',           'GRAMMAR',  'LOGIC',    'RHETORIC',  'ASTRONOMY'),
    (34, 4, 'Ninja Turtles',                    'LEONARDO', 'RAPHAEL',  'DONATELLO', 'MICHELANGELO'),

    -- 35. River Run
    (35, 1, 'Rivers',                           'CHARLES',  'MYSTIC',   'HUDSON',    'THAMES'),
    (35, 2, 'Small boats',                      'SCULL',    'CANOE',    'KAYAK',     'DINGHY'),
    (35, 3, '___ bank',                         'FOOD',     'BLOOD',    'PIGGY',     'SAND'),
    (35, 4, 'Texas Hold''em words',             'FLOP',     'TURN',     'RIVER',     'BLIND'),

    -- 36. Study Break
    (36, 1, 'Study snacks',                     'PRETZEL',  'POPCORN',  'TRAIL MIX', 'CHIPS'),
    (36, 2, 'Harvard libraries',                'HOUGHTON', 'TOZZER',   'GUTMAN',    'COUNTWAY'),
    (36, 3, '___ break',                        'COFFEE',   'SPRING',   'LUCKY',     'JAIL'),
    (36, 4, '___corn',                          'POP',      'CANDY',    'PEPPER',    'UNI'),

    -- 37. Hats Off
    (37, 1, 'Graduation day',                   'CAP',      'GOWN',     'DIPLOMA',   'TASSEL'),
    (37, 2, 'Hats',                             'BERET',    'FEDORA',   'BEANIE',    'BOWLER'),
    (37, 3, 'Latin phrases',                    'ALMA MATER', 'CARPE DIEM', 'ET CETERA', 'PER SE'),
    (37, 4, 'Bowling words',                    'STRIKE',   'SPARE',    'GUTTER',    'ALLEY'),

    -- 38. Dining Hall
    (38, 1, 'Utensils',                         'FORK',     'SPOON',    'KNIFE',     'LADLE'),
    (38, 2, 'Sandwiches',                       'REUBEN',   'BLT',      'PANINI',    'HOAGIE'),
    (38, 3, 'Things in a dining hall',          'TRAY',     'NAPKIN',   'SALAD BAR', 'CEREAL'),
    (38, 4, '___ club',                         'BOOK',     'FIGHT',    'GLEE',      'FINAL'),

    -- 39. Old Yale
    (39, 1, 'Yale residential colleges',        'BRANFORD', 'DAVENPORT', 'SILLIMAN', 'SAYBROOK'),
    (39, 2, 'British dog breeds',               'BULLDOG',  'BEAGLE',   'CORGI',     'WHIPPET'),
    (39, 3, 'At a tailgate',                    'COOLER',   'GRILL',    'TENT',      'CORNHOLE'),
    (39, 4, 'Lock brands',                      'YALE',     'MASTER',   'KWIKSET',   'SCHLAGE'),

    -- 40. Last Call
    (40, 1, 'Ways to say goodbye',              'ADIEU',    'CIAO',     'FAREWELL',  'CHEERIO'),
    (40, 2, 'After four years',                 'ALUMNI',   'THESIS',   'COMMENCEMENT', 'REUNION'),
    (40, 3, 'Class years',                      'FIRST-YEAR', 'SOPHOMORE', 'JUNIOR', 'SENIOR'),
    (40, 4, '___ call',                         'ROLL',     'CURTAIN',  'CLOSE',     'WAKE-UP');
