"""Doors: knocking, opening and closing, locking and unlocking."""
from . import grammar, texts, things
from .ids import Noun, Place, Room
from .overview import CLOSED_DOOR, DIRECTION_NAMES, LOCKED_DOOR, OPEN_DOOR

DOOR_KINDS = (OPEN_DOOR, CLOSED_DOOR, LOCKED_DOOR)
KEY = 0                         # number of the key in the list of things
KEY_NOUN = 1
LOCKED_ROOM = Room.SCARBLOOM_85     # the only place the key fits


def ways_with(game, kinds):
    """The ways (0 to 7) of the room which are of one of the kinds."""
    return [way for way, kind in enumerate(game.state.rooms[game.state.room].ways) if kind in kinds]


def target_of(game, way):
    return game.data.rooms[game.state.room].ways[way].target


def knock(game):
    """"klopfe an die Tür"."""
    sentence = game.sentence
    if sentence.noun != Noun.TUERE:
        return game.tell(texts.SOUNDS_HOLLOW)
    ways = game.state.rooms[game.state.room].ways
    if sentence.direction:
        way = sentence.direction - 1
        if ways[way] not in DOOR_KINDS:
            return game.tell(texts.NO_DOOR_TO_KNOCK_ON)
    else:
        doors = ways_with(game, DOOR_KINDS)
        if len(doors) != 1:
            return game.tell(texts.TOO_MANY_DOORS if doors else texts.NO_DOOR_TO_KNOCK_ON)
        way = doors[0]
    behind, daytime = target_of(game, way), game.state.clock.daytime
    # somebody answers during the day
    awake = 0 < daytime < 128 and any(person.room == behind for person in game.state.persons)
    game.tell(texts.KNOCK_ANSWERED if awake else texts.KNOCK_UNANSWERED)


def set_door(game, way, kind, said, ending="."):
    """Changes the door on both sides and reports it."""
    rooms, target = game.state.rooms, target_of(game, way)
    if target in rooms:                         # some doors lead nowhere yet
        rooms[target].ways[(way + 4) % 8] = kind
    rooms[game.state.room].ways[way] = kind
    game.say(game.data.texts[said] + DIRECTION_NAMES[way] + ending)


def ask_which(game, question, kinds):
    named = game.data.texts[texts.WHICH_IN_THE]
    sentence = game.data.texts[question] + "".join(named + DIRECTION_NAMES[way] for way in ways_with(game, kinds))
    game.say(grammar.before_last_comma(sentence + "?", game.data.texts[texts.OR]))


def open_door(game):
    """"öffne Tür"."""
    direction = game.sentence.direction
    if not direction:
        doors = ways_with(game, (CLOSED_DOOR, LOCKED_DOOR))
        if not doors:
            return game.tell(texts.NO_CLOSED_DOOR)
        if len(doors) > 1:
            return ask_which(game, texts.WHICH_DOOR_DO_YOU_MEAN, (CLOSED_DOOR, LOCKED_DOOR))
        if game.state.rooms[game.state.room].ways[doors[0]] == LOCKED_DOOR:
            return game.tell(texts.ONLY_DOOR_LOCKED)
        return set_door(game, doors[0], OPEN_DOOR, texts.OPENING_DOOR_IN)
    kind = game.state.rooms[game.state.room].ways[direction - 1]
    if kind == LOCKED_DOOR:
        return game.tell(texts.DOOR_IS_LOCKED)
    if kind == OPEN_DOOR:
        return game.tell(texts.DOOR_ALREADY_OPEN)
    if kind != CLOSED_DOOR:
        return game.tell(texts.NO_DOOR_TO_OPEN)
    set_door(game, direction - 1, OPEN_DOOR, texts.OPENING_DOOR_IN)


def close_door(game):
    """"schließe Tür"."""
    direction = game.sentence.direction
    if not direction:
        doors = ways_with(game, (OPEN_DOOR,))
        if not doors:
            return game.tell(texts.NO_OPEN_DOOR)
        if len(doors) > 1:
            return ask_which(game, texts.CLOSE_WHICH_DOOR, (OPEN_DOOR,))
        return set_door(game, doors[0], CLOSED_DOOR, texts.CLOSING_DOOR_IN)
    kind = game.state.rooms[game.state.room].ways[direction - 1]
    if kind in (CLOSED_DOOR, LOCKED_DOOR):
        return game.tell(texts.DOOR_ALREADY_CLOSED)
    if kind != OPEN_DOOR:
        return game.tell(texts.NO_DOOR_TO_OPEN)
    set_door(game, direction - 1, CLOSED_DOOR, texts.CLOSING_DOOR_IN)


def unlock_door(game):
    """"schließe auf"."""
    second = game.sentence.noun2
    if not second:
        game.tell(texts.USING_MY_HAND)
        return game.tell(texts.CANNOT_BE_DONE_ODD)
    if second != KEY_NOUN:
        return game.tell(texts.CANNOT_BE_DONE)
    if not things.is_at(game, KEY, Place.CARRIED):
        return game.tell(texts.WE_HAVE_NO_KEY)
    if game.state.room != LOCKED_ROOM:
        return game.tell(texts.KEY_DOES_NOT_FIT)
    direction, ending = game.sentence.direction, game.data.texts[texts.OPEN_SUFFIX]
    if not direction:
        doors = ways_with(game, (LOCKED_DOOR,))
        if not doors:
            return game.tell(texts.NO_LOCKED_DOOR)
        if len(doors) > 1:
            return ask_which(game, texts.UNLOCK_WHICH_DOOR, (LOCKED_DOOR,))
        return set_door(game, doors[0], CLOSED_DOOR, texts.CLOSING_DOOR_IN, ending)
    kind = game.state.rooms[game.state.room].ways[direction - 1]
    if kind == CLOSED_DOOR:
        return game.tell(texts.DOOR_NOT_LOCKED)
    if kind != LOCKED_DOOR:
        return game.tell(texts.NO_DOOR_TO_OPEN)
    set_door(game, direction - 1, CLOSED_DOOR, texts.CLOSING_DOOR_IN, ending)


def lock_door(game):
    """"schließe ab". As in the original nobody asks whether we have the key."""
    second = game.sentence.noun2
    if not second:
        game.tell(texts.USING_MY_HAND)
        return game.tell(texts.NO_LUCK)
    if second != KEY_NOUN:
        return game.tell(texts.THAT_DOES_NOT_WORK)
    direction = game.sentence.direction
    if not direction:
        doors = ways_with(game, (CLOSED_DOOR,))
        if not doors:
            return game.tell(texts.NO_DOOR_TO_LOCK)
        if len(doors) > 1:
            return ask_which(game, texts.LOCK_WHICH_DOOR, (CLOSED_DOOR,))
        return set_door(game, doors[0], LOCKED_DOOR, texts.CLOSING_DOOR_IN)
    kind = game.state.rooms[game.state.room].ways[direction - 1]
    if kind == LOCKED_DOOR:
        return game.tell(texts.DOOR_ALREADY_LOCKED)
    if kind != CLOSED_DOOR:
        return game.tell(texts.NO_DOOR_TO_OPEN)
    set_door(game, direction - 1, LOCKED_DOOR, texts.CLOSING_DOOR_IN)
