"""Texts, names, values and start values of the game: the initialised part of its data segment.
DATA maps offsets in the segment to bytes; everything not listed is zero. Not included: music,
title pictures and the tables for ways, characters, objects and nouns; those come from the files
`restore`, `story`, `items` and `world` of the original game.

The logic reads this memory by address, so every piece stays at the offset of the original.
"""
import struct

SEGMENT = 0x202F                    # segment of the data segment, used in far pointers


def text(*strings):
    """Zero terminated strings in the character set of the PC."""
    return b"".join(s.encode("cp437") + b"\0" for s in strings)


def offsets(strings, start=0):
    """Offset of every string if they are stored one behind the other from `start` on."""
    result = []
    for s in strings:
        result.append(start)
        start += len(s) + 1
    return result


def words(values, order="<"):
    return struct.pack(f"{order}{len(values)}H", *values)


def longs(*values):
    return struct.pack(f"<{len(values)}I", *values)


def far(*targets, segment=SEGMENT):
    """Far pointers: offset and segment."""
    return b"".join(struct.pack("<HH", target, segment) for target in targets)


def passages(table):
    """Entries of six bytes: kind (1, 2, ...), mode, offset of the message. Ends with FFh."""
    at = offsets(message for _, message in table)
    return b"".join(struct.pack("<BBI", kind, mode, offset)
                    for kind, ((mode, _), offset) in enumerate(zip(table, at), 1)) + b"\xff"


def pooled(titles, own_copy):
    """Strings and the offset of each title in them. Equal titles share one string, except for
    the rooms in `own_copy`.
    """
    pool, seen, result = [], {}, []
    for room, title in enumerate(titles):
        if title not in seen or room in own_copy:
            seen[title] = sum(len(s) + 1 for s in pool)
            pool.append(title)
        result.append(seen[title])
    return pool, result


# texts the function keys F1 to F10 type
FUNCTION_KEY_TEXTS = (
    'sieh', 'zustand', 'exits', 'inventory', 'spelf', 'printer', 'credits', 'grafik', 'save',
    'load',
)

# professions
CLASSES = (
    'Milchbubi', 'Schaumschläger', 'Kraftprotz', 'Gladiator', 'Scharlatan', 'Kleriker',
    'Illusionist', 'Magier',
)

# north, north-east, ... in the order of the ways
DIRECTIONS = (
    'Norden', 'Nordosten', 'Osten', 'Südosten', 'Süden', 'Südwesten', 'Westen', 'Nordwesten',
)

# thirst and hunger
NEEDS = (
    'Am Verdursten', 'Sehr durstig', 'Durstig', 'Kein Durst', 'Satt', 'Hungrig', 'Sehr hungrig',
    'Am Verhungern',
)

# indefinite articles
ARTICLES = (
    'einen', 'einem', 'einer', 'eine', 'ein',
)

# names of the characters in the order of the character table; the pointers skip the first blank
CHARACTER_NAMES = (
    ' Goblin', 'Har', 'Zombie', 'Sklar', 'Phira', 'Agima', 'Aszhanti', 'Smirga', 'Foroll', 'Mygra',
    'ein Bauer', 'Brückentroll', 'Tuatara', 'Phadraig', 'Oger', 'Yarom', 'ein Bettler', 'Gultiba',
    'Nichidor', 'Skeeve', 'Sabrina', 'Lindwurm', 'Tatzelwurm', 'Potidan', 'Skelett', 'Höhlentroll',
    'Werwolf', 'Ork', 'Slime', 'Treksis', 'Wildschwein', 'Kobold', 'Bandit', 'Golem', 'Dämon',
    'Harpyie', 'Raubfliege', 'Oerli', 'Berta',
)

# (mode, message) for passages that cannot just be walked through; the kind is the position
# from 1 on. Mode 1: the message is a sentence of its own, 2: it follows „Ich laufe“.
# ₧ is the sharp s of another character set.
SPECIAL_PASSAGES = (
    (1, 'OK'),
    (1, 'OK Türe'),
    (1, 'OK Hoch'),
    (2, 'OK Runter'),
    (2, 'gegen die Wand '),
    (2, 'gegen die geschlossene Türe '),
    (2, 'gegen die verschlossene Türe '),
    (2, 'gegen die Palisade '),
    (2, 'gegen das Fenster '),
    (2, 'gegen das Bett '),
    (1, "Da geht's mitten ins Feuer"),
    (2, 'gegen die Bäume '),
    (2, 'gegen die Büsche '),
    (2, 'auf dem Acker da rum'),
    (2, 'in dem Misthaufen herum'),
    (1, 'Ich rutsche immer wieder ab, verflucht!'),
    (1, "Da geht's viel zu steil hoch. Echt!"),
    (1, 'Der Flu₧ ist zu reissend zum Schwimmen!'),
    (1, 'Wir wollen uns aber nicht in den Tod stürzen!'),
    (1, 'La₧ uns doch einfach dem Weg folgen, okay?!'),
    (1, 'Keine Böcke!'),
    (1, 'Der Zaun scheint magisch gesichert zu sein!'),
    (1, 'Der Wald ist zu dicht zum Durchlaufen.'),
    (1, 'Da stehen Hütten, mein Sohn!'),
    (1, 'Wir haben jetzt keine Lust zum Schwimmen.'),
    (2, 'gegen die Theke '),
    (2, 'gegen die Tische '),
    (1, 'Noch kann ich nicht auf dem Wasser laufen!'),
    (2, 'gegen die Stadtmauern '),
    (1, 'Warum gehen wir nicht die Strasse entlang?!'),
    (1, 'La₧ uns doch einfach die Türe benutzen!'),
    (1, 'Die Wache lä₧t uns nicht vorbei!'),
    (2, 'die Priester über den Haufen '),
    (2, 'in dem Sumpf da herum'),
    (1, 'Die Trümmer versperren den Weg.'),
    (1, 'Dort ist doch nur diese trockene Ebene.'),
)

# title of every room; the index is the room number, there is no room 0
ROOM_TITLES = (
    # 0 to 9
    'Auf dem Dorfplatz.', 'Aszhantis Elternhaus.', 'Smirgas Elternhaus.', 'Schmiede.',
    'Beim Scharlatan.', 'Hühnerstall.', 'Aszhantis Zimmer.', 'Smirgas Zimmer.', 'Speisekammer.',
    'Im Brunnen.',
    # 10 to 19
    'Vor Hyllok.', 'Das Hügelland.', 'Das Hügelland.', 'Das Hügelland.', 'Auf dem Kiesweg.',
    'Das Hügelland.', 'Das Hügelland.', 'An einem Flu₧.', 'An einem Flu₧.', 'Auf einem Feldweg.',
    # 20 to 29
    'Auf einem Feldweg.', 'Vor dem Bauernhof.', 'Auf dem Kiesweg.', 'Das Hügelland.',
    'Auf dem Kiesweg.', 'Vor der Brücke.', 'Unter einer Baumgruppe.', 'In Potidans Hütte.',
    'Das Tal des Mondscheinkrauts.', 'An einer Gabelung.',
    # 30 to 39
    'Auf einem Kiesweg.', 'Auf dem Weg ins Tal.', 'In einem Fischerdorf.', 'Am Seeufer.',
    'Am Seeufer.', 'In der Kneipe.', 'In einem Bootsschuppen.', 'Auf dem See.', 'Auf dem See.',
    'Auf dem See.',
    # 40 to 49
    'Auf einem Kiesweg.', 'Auf einem Kiesweg.', 'Auf einer Ebene.', 'Auf einer Ebene.',
    'Auf einer Ebene.', 'Vor den Stadttoren.', 'Auf einer Ebene.', 'Vor einem Gebirge.',
    'Vor einer Hütte.', '',
    # 50 to 59
    'Im Wald.', 'Im Wald.', 'Im Wald.', 'Im Wald.', 'Im Wald.', 'Im Wald.', 'Im Wald.', 'Im Wald.',
    '', '',
    # 60 to 69
    'Im Garten.', 'Bei Skeeve.', 'Bei Skeeve.', 'Bei Skeeve.', 'Vor einer Höhle.', 'In der Höhle.',
    '', 'Auf dem Dorfplatz.', 'Yaroms Lager', 'Gultibas Lager',
    # 70 to 79
    'Scarbloom.', 'Scarbloom.', 'Scarbloom Inn.', 'Scarbloom.', 'Scarbloom.', 'Gultibas Laden.',
    'Scarbloom.', 'Scarbloom.', 'Die Magiergilde.', 'Scarbloom.',
    # 80 to 89
    'Scarbloom.', 'Vor dem Palast.', 'Relieh Tempel', 'Scarbloom.', 'Scarbloom.', 'Scarbloom.',
    'In der Schmiede.', 'Sackgasse.', 'Gultibas Wohnung.', '',
    # 90 to 99
    'Hexenhaus', 'Marschland.', 'Im Sumpf.', 'Im Sumpf.', 'Im Sumpf.', 'Im Sumpf.', 'Im Sumpf.',
    'Vor dem Hexenhaus.', 'Im Hexenhaus.', '',
    # 100 to 109
    'Auf einem Plateau.', 'Vor einer Höhle.', 'In der Höhle.', 'In der Höhle.',
    'Die Schatzkammer des Drachen.', 'Eine weite Ebene.', 'Felsklippe.', 'Felsklippe.',
    'Burgruine.', 'Im Drachenhort.',
)

# names of objects and scenery; the object table points into this list
NOUNS = (
    'Schlüssel', 'Türe', 'Boden', 'Wasser', 'Treppe', 'Fackel', 'Fenster', 'Palisade', 'Tisch',
    'Baum', 'Schild', 'Pflaster', 'Brunnen', 'Huhn', 'Amboss', 'Dach', 'Stuhl', 'Pfosten', 'Fell',
    'Wand', 'Leintuch', 'Möbel', 'Holz', 'Spinne', 'Eisen', 'Gitter', 'Hammer', 'Leuchter', 'Bild',
    'Vogel', 'Fluss', 'Schnee', 'Dolch', 'Schwert', 'Ast', 'Drachenblut', 'Felsen', 'Wolke',
    'Stiefel', 'Forelle', 'Gardine', 'Kamin', 'Zauber', 'Symbol', 'Wiese', 'Weg', 'Schmiede',
    'Scharlatan', 'Mond', 'Kornfeld', 'Feld', 'Berge', 'Geld', 'Brot', 'Durchgang', 'Gras', 'Kies',
    'Preis', 'Scheune', 'Hand', 'Grenze', 'Glas', 'Ei', 'Ernte', 'Anbau', 'es', 'Lattenverschlag',
    'Kette', 'alles', 'Reagenzien', 'Fachwerk', 'Feuer', 'Hyllok', 'Tal', 'Rüstung', 'Schinken',
    'Spülbecken', 'Rücken', 'Misthaufen', 'Magie', 'Blätter', 'Dorf', 'Licht', 'Sonne',
    'Kettenhemd', 'Hügel', 'Mauer', 'Schuh', 'Haus', 'Hocker', 'Schlafzimmer', 'Speisekammer',
    'Eis', 'Spiegel', 'Schrank', 'Buch', 'Papier', 'Bett', 'Blume', 'Kissen', 'Regal', 'Seil',
    'Stein', 'Kaffee', 'Eimer', 'Korb', 'Köcher', 'Feldflasche', 'Truhe', 'Kommode', 'Karren',
    'Brücke', 'Wesen', 'Troll', 'Zuhause', 'Schatten', 'Decke', 'Bettdecke', 'Sterne', 'Ziege',
    'Steinkreuz', 'Wald', 'See', 'Netz', 'Serpentine', 'Unterholz', 'kneipe', 'Tresen', 'Mann',
    'Fischer', 'Abzug', 'Auftrag', 'Boot', 'Harpune', 'Ruder', 'Zaun', 'Rinde', 'Moos', 'Beet',
    'Heilkraut', 'Rauch', 'Hallo', 'Auge', 'Abhang', 'Bier', 'Ebene', 'Tiefe', 'Grille',
    'Scarbloom', 'Händler', 'Axt', 'Tiegel', 'Flasche', 'Waren', 'Gin', 'Säckchen Reis', 'Trank',
    'Degen', 'Rapier', 'Teller', 'Krug', 'Schüssel', 'Magiergilde', 'Palast', 'Frau', 'Taverne',
    'Laden', 'Stoff', 'Tempel', 'Priester', 'Altar', 'Wächter', 'Unterricht', 'Echsenpanzer',
    'Teppich', 'Kräuter', 'Mörser', 'Couch', 'Cape', 'Spruchrolle', 'Kleider', 'Matratze',
    'Scarabäus', 'Kraftwurzel', '@                   ', 'Laboratorium', 'Lohn', 'Kleber', 'Sandler',
    'Tröte', 'Flattler', 'Siegel', 'Pfütze', 'Insekten', 'Blasen', 'Sand', 'Sumpf', 'Kessel',
    'Flüssigkeit', 'Pentagramm', 'Kerzen', 'Audienz', 'Zeron', 'Grube', 'Höhle', 'Mücken', 'Besen',
    'Innere', 'Agitor', 'Drache', 'Leuchterscheinung', 'Burgruine', 'Reiter', 'Kuh', 'Schuppen',
    'Schwanz', 'Mondscheinkraut', 'Heilung', 'Beruf', 'Pfeile', 'König Dolmus', 'Keule', 'Stroh',
    'Rest', 'Salami', 'Zielscheibe', 'Lederwams', 'Kleinkram', 'Krieger', 'Abenteurer', 'Magier',
    'Seil', 'Eltern', 'Vater', 'Mutter', 'Hund', 'Zimmer', 'Kaffeekanne', 'Hof', 'Vorelle',
    'Forelle', 'Himmel', 'Kot', 'Unterkunft', 'Schublade', 'Runde', 'Waffen', 'Ufer', 'Laas',
    'Knochen', '',
)

# routes of the characters by offset: (time, room), stored with the high byte first and
# ending with a zero word
ROUTES = {
    0x21CE: ((40, 19), (50, 12), (60, 11), (70, 17), (150, 26)),
    0x21E4: ((50, 8), (100, 67), (200, 2)),
    0x21F2: ((40, 15), (60, 14), (80, 22), (100, 24), (120, 18), (140, 17), (200, 23)),
    0x2210: ((100, 67), (250, 1)),
    0x225C: ((30, 47), (60, 43), (90, 45), (120, 46), (150, 44), (200, 48)),
    0x22B2: ((30, 50), (50, 51), (70, 52), (90, 53), (110, 54), (130, 55), (150, 56), (170, 57)),
    0x22D4: ((90, 105), (190, 48), (210, 46), (254, 106)),
    0x22E6: ((90, 92), (110, 93), (150, 94), (170, 95), (200, 96), (250, 298)),
    0x2306: ((50, 51), (80, 52), (140, 53), (190, 54), (200, 55), (220, 56), (240, 57)),
    0x2324: ((60, 44), (100, 42), (243, 43)),
    0x2332: ((30, 76), (60, 74), (90, 79), (120, 71), (150, 73)),
    0x235A: ((10, 16), (20, 15), (40, 14), (50, 13), (70, 12), (90, 11), (110, 10), (130, 30),
             (150, 40), (160, 44), (180, 91), (200, 41), (220, 47), (240, 18)),
}

# end of the noun table (noun -> object, with bit 15 -> character) behind the 250 entries of
# `restore`; stored with the high byte first
NOUN_TABLE_END = (
    0x00DE, 0x00DF, 0x8019, 0x801A, 0x801B, 0x801C, 0x801D, 0x801E, 0x801F, 0x8020, 0x8021, 0x8022,
    0x00E0, 0x00E3, 0x00E2, 0x00E1, 0x00E4, 0x00E5, 0x00E6, 0x00E7, 0x00E8, 0x00E9, 0x00EA, 0x00EB,
    0x00F0, 0x8023, 0x00EC, 0x00ED, 0x00EE, 0x8024, 0x00F1, 0x00F2, 0x00F3, 0x00F5, 0x8026, 0x00F6,
    0x00F7, 0x00F8, 0x0000, 0xFFFF,
)

# Pointers to the tables, used to relocate the pointers after loading. The unnamed ones are not
# used as pointers, but two word lists of the parser lack their end and run through all of them.
TABLES = (
    0x170C,  # messages for special passages
    0x1AE2,  # special passages
    0x1BBC,  # character names
    0x1CEC,  # characters (from `restore`)
    0x20DC,
    0x21CE,  # routes
    0x23AD,  # offsets of the room titles
    0x256A,  # room titles
    0x2941,  # object names
    0x2D31,
    0x3069,  # objects (from `restore`)
    0x3459,
    0x3849,
    0x3C39,
    0x4029,
    0x4419,
    0x4809,
    0x4BF9,
    0x4FE9,
    0x53D9,
    0x57C9,
    0x5BB9,
    0x5F4B,  # noun table (from `restore`)
    0x633B,
    0x672B,
    0x6A82,  # ways (from `restore`)
    0x6E72,
    0x7262,
    0x7652,
)

# flags of the character classification table of the C library
BLANK, DIGIT, UPPER, LOWER, HEX, CONTROL, PUNCTUATION = 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40
CHARACTER_CLASSES = bytes(
    [CONTROL] * 9 + [CONTROL | BLANK] * 5 + [CONTROL] * 18 +          # 00h-1Fh
    [BLANK] + [PUNCTUATION] * 15 + [DIGIT] * 10 + [PUNCTUATION] * 7 +   # space to '@'
    [UPPER | HEX] * 6 + [UPPER] * 20 + [PUNCTUATION] * 6 +              # 'A' to '`'
    [LOWER | HEX] * 6 + [LOWER] * 20 + [PUNCTUATION] * 4 + [CONTROL])   # 'a' to 7Fh

# 32 colours of the VGA pictures: red, green, blue with 6 bits each
VGA_PALETTE = bytes.fromhex(
    "00 00 00 30 20 00 0c 0c 0c 04 10 18 04 14 18 10 0c 00 34 24 04 04 04 14 "
    "04 04 18 0c 0c 20 10 10 24 18 18 28 20 20 30 2c 2c 34 38 38 3c 10 08 00 "
    "18 0c 00 20 10 00 24 14 00 2c 1c 00 34 20 00 38 28 08 38 2c 10 3c 34 18 "
    "08 08 08 10 10 10 18 18 18 20 20 20 24 24 24 2c 2c 2c 34 34 34 3c 3c 3c ")

_TITLES, _TITLE_OFFSETS = pooled(ROOM_TITLES, own_copy={67})

DATA = {
    # EGA palette: the registers 0 to 15 and the border colour (from 00A2h, the first is zero)
    0x00A3: bytes(range(1, 16)) + b"\x01",
    0x00B4: text('%s   %s          (c) 1991 ATTIC'),
    # punctuation
    0x00DA: text('', ', ', '.', '?'),
    # the two heroes
    0x00E2: text('Aszhanti', 'Smirga', 'Smirga  '),
    # endings of words
    0x00FB: text('en', 'e', 'r', 's', 't', ' '),
    0x0108: text(*FUNCTION_KEY_TEXTS),
    0x0159: text(*CLASSES),
    0x01AE: text(*DIRECTIONS),
    0x01F0: text('Die Drachen von Laas.'),
    0x0206: text(*NEEDS),
    0x025C: text('Grafik.'),
    0x0264: text(*ARTICLES),
    0x027F: far(*offsets(DIRECTIONS, 0x01AE)),
    0x029F: VGA_PALETTE,
    # video memory: text and graphics
    0x02FF: far(0, segment=0xB800) + far(0, segment=0xA000),
    # file names and messages of the program
    0x0307: text('ATTIC.DAT'),
    0x0351: text('TITEL.EGA', 'TITEL.VGA', 'Moment bitte...', 'ITEMS'),
    0x037E: text('STORY'),
    0x0387: text('\nBin am Entpacken...', '\nBin am Entpacken ...', 'WORLD'),
    0x0438: text(
        'LAASPIC\\P%d', 'Grafik aus.', 'Grafik an.', 'What Picture ? ', 'Illegale Bild Nr.!',
        'LAASPIC\\P%d', '         ',
    ),
    # input prompts
    0x04AD: text('  ~', '  ~'),
    0x04B5: text('RESTORE'),
    0x04FB: text("\n\n", "~", "~"),
    0x0502: text('Nichts'),
    0x050A: text(' und', ' dann', '~ ', 'Uff!'),
    0x1698: far(*TABLES),
    0x170C: text(*(message for _, message in SPECIAL_PASSAGES)),
    0x1AE2: passages(SPECIAL_PASSAGES),
    0x1BBB: text(*CHARACTER_NAMES),
    # end of a table
    0x21CC: b"\xff",
    **{at: words([v for pair in route for v in pair], ">") for at, route in ROUTES.items()},
    # left over behind the routes
    0x2392: text("Raubfliege"),
    0x23AD: longs(*_TITLE_OFFSETS, 0xFFFFFFFF),
    0x256A: text(*_TITLES),
    0x2941: text(*NOUNS),
    # end of the object table
    0x5F49: b"\xff",
    0x613F: words(NOUN_TABLE_END, ">"),
    0x7847: CHARACTER_CLASSES,
    # start value of the random number generator
    0x7B14: longs(1),
}
