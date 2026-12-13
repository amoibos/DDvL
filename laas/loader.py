"""Reads the files of the original game into `model.GameData`.

This is the only place that knows the file formats. `load` needs the files `items`, `story`,
`world`, `restore` and `MUSIK.BIN`; some names and lists are in `data.py`.
"""
import struct
from pathlib import Path

from . import data, model
from .unpack import unpack

# restore: the start of a game, laid out like a saved game of the original
ROOMS, WAYS, PERSON_SIZE, PERSONS, THING_SIZE, THINGS = 109, 8, 32, 39, 48, 250
PERSONS_AT = 0x0DA0
THINGS_AT = 0x1280
NOUNS_AT, NOUNS = 0x4160, 250
VALUES_AT = 0x4623              # block of counters and flags
ROOM_AT = 0x4713               # also stored: daytime and turn, which a new game does not use
VALUE_OFFSETS = {"unread_start_value": 0x28, "hp_1": 0x3C, "hp_2": 0x3E, "stash_money": 0x72,
                 "hp_max_2": 0x60, "hp_max_1": 0x62, "food": 0xAC, "water_aszhanti": 0xAE,
                 "water_smirga": 0xB0, "previous_room": 0xCE, "leader": 0xD0}

PORTABLE = 9                    # kind of the things that keep a list of places and can move
PLACE_SLOTS = 19
PERSON_BIT = 0x8000             # in the noun table
NO_POINTER = 0xFFFFFFFF
NAME_START = 6                  # pointer to the name within a thing
PERSON_NAME, PERSON_ROUTE = 8, 12
# where data.py's strings and routes lie, as the first pointers of restore refer to them
FIRST_PERSON_NAME, FIRST_ROUTE, FIRST_THING_NAME = 0x1BBC, 0x21CE, 0x2941
PERSON_NAMES_AT = 0x1BBB

# world: the length of the tables, then the length of each, then the tables themselves
TABLE_COUNT = 13
(PRICES, SCENERY, DESCRIPTIONS, BREAKABLE, FOES, FLIGHT, WEAPONS, SUMMONS, _KEYS, _BLOCKED_KEYS,
 SEATS, BEDS, PICTURES) = range(TABLE_COUNT)
# the description tables do not say which text belongs to an entry: they follow each other
FIRST_SCENERY_TEXT, FIRST_DESCRIPTION_TEXT = 1607, 1639

# MUSIK.BIN begins with pointers to the word lists of the dictionary
DICTIONARY_BASE = 0x064C        # what the pointers count from
DICTIONARY_LISTS = {            # first letter -> (following letters, pointer number, letters skipped)
    "a": [("", 0, 1)], "b": [("r", 3, 2), ("e", 2, 2), ("", 1, 1)], "c": [("", 4, 1)],
    "d": [("u", 7, 2), ("e", 6, 2), ("", 5, 1)], "e": [("r", 9, 2), ("", 8, 1)], "f": [("", 10, 1)],
    "g": [("r", 12, 2), ("", 11, 1)], "h": [("e", 15, 2), ("a", 14, 2), ("", 13, 1)], "i": [("", 16, 1)],
    "j": [("", 17, 1)], "k": [("", 18, 1)], "l": [("a", 20, 2), ("", 19, 1)], "m": [("", 21, 1)],
    "n": [("", 22, 1)], "o": [("", 23, 1)], "p": [("", 24, 1)], "q": [("", 25, 2)],
    "r": [("e", 27, 2), ("", 26, 1)], "s": [("e", 29, 2), ("a", 29, 2), ("t", 30, 2), ("c", 31, 3), ("", 28, 1)],
    "t": [("ür", 33, 3), ("", 32, 1)], "u": [("n", 35, 2), ("", 34, 1)], "v": [("er", 37, 3), ("", 36, 1)],
    "w": [("", 38, 1)], "x": [("", 39, 1)], "y": [("", 40, 1)],
    "z": [("er", 42, 3), ("aub", 43, 6), ("", 41, 1)],
    "ä": [("", 46, 1)], "ö": [("", 45, 1)], "ü": [("", 44, 1)],
}


def words(block, at, count):
    return struct.unpack_from(f"<{count}H", block, at)


def signed(byte):
    return byte - 256 if byte > 127 else byte


def string_at(block, at):
    return block[at:block.index(0, at)].decode("cp437")


def strings(block):
    """Zero terminated strings up to the first empty one behind the start."""
    found = block.split(b"\0")
    end = next((i for i in range(1, len(found)) if not found[i]), len(found))
    return found[:end]


def german(text):
    """data.py has the sharp s of another character set, and "@" stands for a word fragment."""
    return text.replace("₧", "ß").replace("@", "eu")


def read_texts(folder):
    """ITEMS holds word fragments; in STORY every byte of a text stands for one fragment."""
    items = (folder / "items").read_bytes()
    first_size = int.from_bytes(items[0:4], "big")
    fragments = strings(items[8:8 + first_size])
    texts = strings(unpack((folder / "story").read_bytes()))
    return ["".join("\n" if token in (10, 13) else fragments[token].decode("cp437") for token in text)
            for text in texts]


def read_tables(folder):
    world = (folder / "world").read_bytes()
    total, *sizes = words(world, 0, 1 + TABLE_COUNT)
    at = 2 + 2 * TABLE_COUNT
    end = at + total
    tables = []
    for size in sizes[:TABLE_COUNT - 1]:
        tables.append(world[at:at + size])
        at += size
    tables.append(world[at:end])
    return tables


def entries(table, size):
    """Records of a table that ends with the word FFFFh."""
    for at in range(0, len(table) - 1, size):
        if words(table, at, 1)[0] == 0xFFFF:
            return
        yield table[at:at + size]


def noun_set(table):
    return frozenset(words(entry, 0, 1)[0] for entry in entries(table, 2))


def signed_list(table):
    """Signed bytes up to the end marker FFh."""
    end = table.index(0xFF) if 0xFF in table else len(table)
    return [signed(byte) for byte in table[:end]]


def description_table(table, texts, first_text):
    found = {}
    for index, entry in enumerate(entries(table, 6)):
        noun, offset, _ = words(entry, 0, 3)
        found.setdefault(noun, texts[first_text + index][offset:])
    return found


def read_prices(table):
    found = {}
    for at in range(0, len(table) - 9, 10):
        noun, *prices = words(table, at, 5)
        if prices[-1] == 0xFFFF:
            break
        found.setdefault(noun, tuple(prices))
    return found


def read_things(restore):
    blob = data.text(*data.NOUNS)
    first = words(restore, THINGS_AT + NAME_START, 1)[0]
    things = []
    for number in range(THINGS):
        record = restore[THINGS_AT + number * THING_SIZE:THINGS_AT + (number + 1) * THING_SIZE]
        name_at = (words(record, NAME_START, 1)[0] - first) & 0xFFFF
        name = german(string_at(blob, name_at)) if name_at < len(blob) else ""
        portable = record[0] == PORTABLE
        if portable:
            places = [place for place in words(record, 10, PLACE_SLOTS) if place]
        else:
            places = [place for place in range(8 * (THING_SIZE - 10)) if record[10 + place // 8] & 0x80 >> place % 8]
        things.append(model.Thing(name, kind=record[0], state=record[1], gender=record[2],
                                  holder=words(record, 4, 1)[0], places=places, portable=portable))
    return things


def read_persons(restore):
    blob = data.text(*data.CHARACTER_NAMES)
    first_name = words(restore, PERSONS_AT + PERSON_NAME, 1)[0]
    first_route = words(restore, PERSONS_AT + PERSON_ROUTE, 1)[0]
    persons = []
    for number in range(PERSONS):
        record = restore[PERSONS_AT + number * PERSON_SIZE:PERSONS_AT + (number + 1) * PERSON_SIZE]
        name_at = (words(record, PERSON_NAME, 1)[0] - first_name) & 0xFFFF
        route_pointer = struct.unpack_from("<I", record, PERSON_ROUTE)[0]
        route = ()
        if route_pointer != NO_POINTER:
            at = (words(record, PERSON_ROUTE, 1)[0] - first_route + FIRST_ROUTE) & 0xFFFF
            route = data.ROUTES.get(at, ())
        name = string_at(blob, name_at + FIRST_PERSON_NAME - PERSON_NAMES_AT)
        persons.append(model.Person(german(name), hp=signed(record[0]), gold=signed(record[3]),
                                    hostile=signed(record[4]), gender=signed(record[5]),
                                    to_hit=signed(record[1]), to_be_hit=signed(record[2]),
                                    room=words(record, 6, 1)[0], route=route))
    return persons


def read_nouns(restore):
    table = list(words(restore, NOUNS_AT, NOUNS))
    table += data.NOUN_TABLE_END[:data.NOUN_TABLE_END.index(0xFFFF)]
    return [(bool(entry & PERSON_BIT), entry & ~PERSON_BIT) for entry in table]


def read_rooms(restore, pictures):
    by_room = {}
    for at in range(0, len(pictures) - 1, 2):
        if pictures[at] == 0xFF:
            break
        by_room.setdefault(signed(pictures[at]), signed(pictures[at + 1]))
    rooms = {}
    for number in range(1, ROOMS + 1):
        ways = []
        for direction in range(WAYS):
            # the last room has no ways in the file
            kind, target = words(restore, (number * WAYS + direction) * 4, 2) if number < ROOMS else (0, 0)
            ways.append(model.Way(kind, target))
        rooms[number] = model.Room(german(data.ROOM_TITLES[number]), ways, by_room.get(number, 0))
    return rooms


def read_start(restore):
    values = {name: words(restore, VALUES_AT + offset, 1)[0] for name, offset in VALUE_OFFSETS.items()}
    return model.StartState(
        room=words(restore, ROOM_AT, 1)[0],
        hp=[values.pop("hp_1"), values.pop("hp_2")], hp_max=[values.pop("hp_max_1"), values.pop("hp_max_2")],
        **values)


def read_dictionary(folder):
    block = (folder / "MUSIK.BIN").read_bytes()

    def meanings(pointer_number):
        at = words(block, 4 * pointer_number, 1)[0] - DICTIONARY_BASE
        found = []
        while True:
            key = int.from_bytes(block[at:at + 2], "big")
            if not key:
                return tuple(found)
            value = int.from_bytes(block[at + 2:at + 4], "big")
            found.append(model.Meaning(key, value >> 12, value & 0xFFF))
            at += 4

    return {letter: [model.WordList(letter + following, skip, meanings(pointer))
                     for following, pointer, skip in lists]
            for letter, lists in DICTIONARY_LISTS.items()}


def load(folder):
    folder = Path(folder)
    restore = (folder / "restore").read_bytes()
    texts = read_texts(folder)
    tables = read_tables(folder)
    flight = [signed(byte) for byte in tables[FLIGHT]]
    foes = [model.Foe(*map(signed, tables[FOES][3 * i:3 * i + 3]), flight=flight[i] if i < len(flight) else 0)
            for i in range(len(tables[FOES]) // 3)]
    weapons = [model.Weapon(words(entry, 0, 1)[0], *map(signed, entry[2:5])) for entry in entries(tables[WEAPONS], 5)]
    return model.GameData(
        texts=texts,
        rooms=read_rooms(restore, tables[PICTURES]),
        things=read_things(restore),
        persons=read_persons(restore),
        nouns=read_nouns(restore),
        obstacles=[model.Obstacle(mode == 2, german(message)) for mode, message in data.SPECIAL_PASSAGES],
        scenery=description_table(tables[SCENERY], texts, FIRST_SCENERY_TEXT),
        descriptions=description_table(tables[DESCRIPTIONS], texts, FIRST_DESCRIPTION_TEXT),
        foes=foes,
        weapons=weapons,
        prices=read_prices(tables[PRICES]),
        breakable=noun_set(tables[BREAKABLE]),
        not_for_sitting=noun_set(tables[SEATS]),
        sittable=noun_set(tables[BEDS]),
        summons_rooms=tuple(signed_list(tables[SUMMONS])),
        dictionary=read_dictionary(folder),
        start=read_start(restore))
