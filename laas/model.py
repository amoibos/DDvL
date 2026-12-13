"""The things the game is made of. Numbers that refer to each other (rooms, things, persons, nouns,
texts) are positions in the lists of `GameData`, respectively room numbers.
"""
from dataclasses import dataclass, field


@dataclass
class Way:
    """What lies in one direction of a room."""
    kind: int                   # 0: free, otherwise the number of an obstacle (doors change it)
    target: int                 # room


@dataclass(frozen=True)
class Obstacle:
    after_verb: bool            # the message continues "Ich laufe ...", else it is a sentence of its own
    message: str


@dataclass
class Room:
    title: str
    ways: list                  # Way for north, north-east and so on clockwise
    picture: int = 0            # 0: none


@dataclass
class Thing:
    name: str
    kind: int
    state: int
    gender: int
    holder: int                 # noun of the person it belongs to
    places: list                # rooms and other places it is at
    portable: bool              # only these can change their places


@dataclass
class Person:
    name: str
    hp: int
    gold: int
    hostile: int
    gender: int
    room: int
    to_hit: int                 # a die of this opponent has to reach this to hit us
    to_be_hit: int              # ... and Smirga's die this to hit the opponent
    route: tuple                # (time of day, room) pairs


@dataclass(frozen=True)
class Foe:
    dice: int                   # damage: this many dice ...
    bonus: int                  # ... plus this
    experience: int
    flight: int                 # a die must exceed this to get away


@dataclass(frozen=True)
class Weapon:
    thing: int
    hit: int
    defence: int
    damage: int


@dataclass(frozen=True)
class Meaning:
    """A dictionary entry. The words of the game are only stored as 16 bit keys, in which the
    nibble F can stand for any letter.
    """
    key: int
    kind: int                   # verb, direction, noun ...
    number: int


@dataclass(frozen=True)
class WordList:
    """The part of the dictionary for words beginning with `prefix`; the key is built from the
    letters after the first `skip`.
    """
    prefix: str
    skip: int
    meanings: tuple


@dataclass
class StartState:
    room: int
    previous_room: int
    leader: int                 # noun of the hero who leads
    hp: list                    # both values of the party
    hp_max: list
    food: int
    water_smirga: int
    water_aszhanti: int
    stash_money: int
    unread_start_value: int


@dataclass
class GameData:
    texts: list                 # everything the game says
    rooms: dict                 # number -> Room
    things: list
    persons: list
    nouns: list                 # noun number -> (is a person, number of thing or person)
    obstacles: list             # obstacle n is obstacles[n - 1]
    scenery: dict               # noun -> description of something that is only there to look at
    descriptions: dict          # noun -> description of a thing or person
    foes: list
    weapons: list
    prices: dict                # noun -> Yarom pays, Yarom asks, Gultiba pays, Gultiba asks
    breakable: frozenset        # nouns
    not_for_sitting: frozenset
    sittable: frozenset
    summons_rooms: tuple        # where the royal messenger can find the party
    dictionary: dict = field(repr=False, default_factory=dict)      # first letter -> [WordList]
    start: StartState = None
