"""The swamp and the witch's house (rooms 92 to 98)."""
from .. import texts, things
from ..ids import Direction, Noun, Particle, Person, Place, Room, Verb
from ..overview import CLOSED_DOOR, DIRECTION_NAMES, OPEN_DOOR
from .base import companion, contents, describe, looking_around, room, walks_to

NIGHT = 128                     # `Clock.daytime` from which it is dark
WITCHS_APPROACH = 96            # the only room of the swamp with more to see than puddles
CAPE, SCROLL = 178, 179         # things
SPELL_TURNS = 5                 # commands until the witch comes home or leaves again
TIMER_RANGE = 0x10000           # the timer counts below zero like a 16 bit number
# the two sides of the witch's door: room -> direction
WITCHS_DOOR = {Room.IM_HEXENHAUS: Direction.SUED, Room.VOR_DEM_HEXENHAUS: Direction.NORD}


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def carrying(game, number):
    return things.is_at(game, number, Place.CARRIED)


def follow_the_path(game, direction):
    game.tell(texts.I_FOLLOW_THE_PATH, DIRECTION_NAMES[direction - 1] if direction else "")


# ---- the swamp --------------------------------------------------------------------------------

def swamp_description(game):
    """What one sees of the swamp. Away from the witch's house there are only puddles."""
    noun = game.sentence.noun
    if noun == Noun.PFUETZE or game.state.room != WITCHS_APPROACH:
        return texts.LOOK_PUDDLES
    if noun == Noun.BAUM:
        return texts.LOOK_STURDIER_TREES
    if noun == Noun.WEG:
        return texts.PATH_WINDS_SKILFULLY if by_day(game) else texts.TOO_DARK_TO_SEE_THE_PATH
    return {Noun.FLATTLER: texts.LOOK_FLUTTERERS, Noun.TROETE: texts.LOOK_TOOTERS,
            Noun.SCHLAMMWESEN: texts.LOOK_MUD_CREATURES, Noun.FLUSS: texts.LOOK_RAGING_RIVER,
            Noun.GERAEUSCHE: texts.NOISES_ALL_AROUND}.get(noun)


def describe_swamp(game):
    text = swamp_description(game)
    if text is None:
        return False
    return told(game, text)


def swamp_at_night(game):
    """Groping through the swamp in the dark."""
    game.state.party.hp_1 = 0
    game.tell(texts.GOING_THROUGH_THE_SWAMP_IN_THE_DARK)
    game.tell(texts.CARELESS_STEP, companion(game))
    return told(game, texts.SINKING_INTO_THE_SWAMP)


def wading(game, swamp_way, path_way, path_way_with_scroll=None, verbs=(Verb.GEHEN, Verb.SPRINGEN)):
    """Walking in the swamp, which kills in the dark."""
    sentence = game.sentence
    if sentence.verb in verbs:
        walks_to(sentence, {Noun.SUMPF: swamp_way})
    if sentence.verb == Verb.GEHEN or sentence.direction:
        if not by_day(game):
            return swamp_at_night(game)
    if sentence.verb == Verb.FOLGEN and sentence.noun == Noun.WEG and not sentence.direction:
        with_scroll = path_way_with_scroll and carrying(game, SCROLL)
        sentence.direction = path_way_with_scroll if with_scroll else path_way
        follow_the_path(game, sentence.direction)
    return False


@room(92)
def flooded_meadow(game, been_here):
    sentence = game.sentence
    noun = sentence.noun
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence) or noun in (Noun.SUMPF, Noun.PFUETZE):
            day = by_day(game)
            game.tell(texts.FLOODED_MEADOW_BY_DAY if day else texts.GROPING_AHEAD)
            if not been_here:
                game.tell(texts.LETS_HURRY_THROUGH if day else texts.HADNT_WE_BETTER_TURN_BACK, companion(game))
            return contents(game)
        if noun == Noun.INSEKTEN:
            return told(game, texts.NO_INSECT_EXPERT, companion(game))
        if describe_swamp(game):
            return True
    return wading(game, Direction.OST, Direction.NORD, Direction.SUED)


@room(93)
def bubbles(game, been_here):
    """Bursting bubbles; a swarm attacks whoever enters."""
    sentence, party = game.sentence, game.state.party
    if not been_here:
        party.hp_1 -= 1
        party.hp_2 -= 1
        game.tell(texts.SWARM_ATTACKS)
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence) or sentence.noun == Noun.SUMPF:
            game.tell(texts.BUBBLING_SWAMP if by_day(game) else texts.GROPING_AHEAD)
            return contents(game)
        if describe_swamp(game):
            return True
    return wading(game, Direction.OST, Direction.WEST, Direction.SUED)


@room(94)
def river_swamp(game, been_here):
    """Where the river has swallowed the land."""
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence) or sentence.noun == Noun.SUMPF:
            game.tell(texts.RIVER_HAS_SPREAD if by_day(game) else texts.GROPING_AHEAD)
            return contents(game)
        if describe_swamp(game):
            return True
    return wading(game, Direction.SUED, Direction.NORD, Direction.OST, verbs=(Verb.GEHEN,))


@room(95)
def swamp_end(game, been_here):
    """No way on from here."""
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence) or sentence.noun == Noun.SUMPF:
            day = by_day(game)
            game.tell(texts.ETERNAL_SWAMP if day else texts.GROPING_AHEAD)
            if day:
                game.tell(texts.NO_WAY_ON, companion(game))
            else:
                game.say("")
            return contents(game)
        if describe_swamp(game):
            return True
    return wading(game, Direction.NORD, Direction.SUED, verbs=(Verb.GEHEN,))


# ---- the witch's house ------------------------------------------------------------------------

def cloak(game, putting_on, put_on_text):
    """Putting the cloak on or off. True if the command was about it."""
    party, sentence = game.state.party, game.sentence
    if putting_on:
        if party.cloak_worn:
            return told(game, texts.CLOAK_ALREADY_ON)
        if carrying(game, CAPE):
            party.cloak_worn = 1
            return told(game, put_on_text)
    elif sentence.verb == Verb.AUSZIEHEN and sentence.noun == Noun.CAPE and party.cloak_worn:
        party.cloak_worn = 0
        return told(game, texts.WE_TAKE_OFF_THE_CLOAK)
    return False


def set_the_door(game, kind):
    for place, direction in WITCHS_DOOR.items():
        game.state.rooms[place].ways[direction - 1] = kind
    game.state.quests.witch_door_open = 1 if kind == OPEN_DOOR else 0


def door_is(game, kind):
    place = game.state.room
    return game.state.rooms[place].ways[WITCHS_DOOR[place] - 1] == kind


@room(96)
def witchs_approach(game, been_here):
    """In front of the witch's house; the cloak's magic ends here."""
    sentence, party = game.sentence, game.state.party
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if party.cloak_worn:
        things.move(game, CAPE, Place.OFFSTAGE, Place.CARRIED)
        party.cloak_worn = 0
        game.tell(texts.CLOAK_SPELL_FADES)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence) or noun == Noun.SUMPF:
            if carrying(game, SCROLL):
                game.tell(texts.SHORTLY_BEFORE_THE_HOUSE if day else texts.RATHER_DARK_HERE)
            game.tell(texts.SEEMS_WORTH_IT_AT_LAST if day else texts.RATHER_DARK_HERE)
            return contents(game)
        if describe(game, {Noun.HAUS: texts.EERIE_HOUSE, Noun.KAMIN: texts.LOOK_PLAIN_CHIMNEY,
                           Noun.INSEKTEN: texts.NO_INSECT_EXPERT}):
            return True
        if describe_swamp(game):
            return True
    if verb in (Verb.GEHEN, Verb.SPRINGEN):
        walks_to(sentence, {Noun.HAUS: Direction.NORD, Noun.SUMPF: Direction.OST})
    if sentence.direction and not day:
        return swamp_at_night(game)
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        sentence.direction = Direction.SUED if carrying(game, SCROLL) else Direction.NORD
        follow_the_path(game, sentence.direction)
    return False


@room(97)
def witchs_house(game, been_here):
    """At the house: Sabrina comes and goes, one can hide."""
    sentence, quests, party = game.sentence, game.state.quests, game.state.party
    verb, noun = sentence.verb, sentence.noun
    sabrina = game.state.persons[Person.SABRINA]

    def unseen():
        return party.hiding or party.cloak_worn

    def greet():
        party.hp_1 = 0
        game.tell(texts.I_OPEN_THE_DOOR_CAREFULLY)
        return told(game, texts.SABRINA_IS_AT_THE_DOOR)

    if sabrina.room == Room.IM_HEXENHAUS:
        quests.witch_timer = (quests.witch_timer + 1) % TIMER_RANGE
        if quests.witch_timer == SPELL_TURNS:
            if not unseen():
                party.hp_1 = 0
                return told(game, texts.HOUSE_SEEMS_TO_WAKE)
            sabrina.room = Place.OFFSTAGE
            return told(game, texts.WE_HEAR_FROM_OUR_HIDING_PLACE)
    else:
        quests.witch_timer = (quests.witch_timer - 1) % TIMER_RANGE
        if not quests.witch_timer:
            if not unseen():
                party.hp_1 = 0
                return told(game, texts.A_VOICE_ABOVE_US)
            sabrina.room = Room.IM_HEXENHAUS
            return told(game, texts.WE_HEAR_HER_COME_HOME)

    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.BEFORE_THE_WITCHS_HOUSE)
            return contents(game)
        if describe(game, {
                Noun.HAUS: texts.EERIE_HOUSE, Noun.FENSTER: texts.LOOK_WITCHS_WINDOWS,
                Noun.LADEN: texts.LOOK_WITCHS_WINDOWS, Noun.KAMIN: texts.LOOK_PLAIN_CHIMNEY,
                Noun.BAUM: texts.LOOK_STURDIER_TREES, Noun.WEG: texts.PATH_LEADS_ACROSS,
                Noun.FLUSS: texts.LOOK_RAGING_RIVER}):
            return True
    if verb == Verb.GEHEN and (noun == Noun.HAUS or sentence.particle == Particle.IN):
        sentence.direction = Direction.NORD
        party.hiding = 0
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        follow_the_path(game, sentence.direction)     # names no direction, as the game always did
        sentence.direction = Direction.SUED
        party.hiding = 0
    if verb == Verb.VERSTECKEN:
        party.hiding = 1
        return told(game, texts.WE_HIDE)
    if cloak(game, verb == Verb.ANZIEHEN and noun == Noun.CAPE, texts.WE_PUT_ON_THE_CLOAK):
        return True
    if verb == Verb.OEFFNEN:
        party.hiding = 0
        if noun == Noun.TUERE:
            if sabrina.room == Room.IM_HEXENHAUS:
                return greet()
            if door_is(game, OPEN_DOOR):
                return told(game, texts.WITCHS_DOOR_STANDS_OPEN)
            set_the_door(game, OPEN_DOOR)
            game.tell(texts.I_OPEN_THE_DOOR_CAREFULLY)
            return told(game, texts.ARE_YOU_MAD, companion(game))
        if noun in (Noun.FENSTER, Noun.LADEN):
            return told(game, texts.SHUTTERS_ARE_SHUT)
    if verb == Verb.SCHLIESSEN and noun == Noun.TUERE:
        if door_is(game, CLOSED_DOOR):
            return told(game, texts.DOOR_ALREADY_SHUT)
        party.hiding = 0
        set_the_door(game, CLOSED_DOOR)
        return told(game, texts.DOOR_SQUEAKS_SHUT)
    if sentence.direction == Direction.NORD:
        party.hiding = 0
        quests.witch_door_open = 1
        if sabrina.room == Room.IM_HEXENHAUS:
            return greet()
    return False


@room(98)
def witchs_interior(game, been_here):
    """Crucibles, cauldron, pentagram and the spell scroll."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    inside = sentence.particle == Particle.IN
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.INSIDE_THE_WITCHS_HOUSE)
            return contents(game)
        if noun in (Noun.TIEGEL, Noun.REGAL) or (noun == Noun.BETT and inside):
            quests.witch_door_open = 1              # searching leaves traces
        seen = {
            Noun.TIEGEL: texts.LOOK_CRUCIBLES,
            Noun.BETT: texts.I_SEARCH_THE_BED if inside else texts.LOOK_WITCHS_BED,
            Noun.REGAL: texts.I_SEARCH_THE_SHELVES, Noun.FENSTER: texts.LOOK_WITCHS_WINDOWS,
            Noun.LADEN: texts.LOOK_WITCHS_WINDOWS, Noun.KAMIN: texts.LOOK_HUGE_CHIMNEY,
            Noun.KERZEN: texts.LOOK_BLACK_CANDLES, Noun.FLASCHE: texts.LOOK_PHIALS, Noun.BLUME: texts.LOOK_PLANTS,
            Noun.KESSEL: texts.UP_THE_CHIMNEY if inside else texts.LOOK_COPPER_KETTLE,
            Noun.FLUESSIGKEIT: texts.LOOK_GREEN_LIQUID, Noun.PENTAGRAMM: texts.LOOK_PENTAGRAM,
            Noun.TISCH: texts.LOOK_WOODEN_TABLE}
        if game.state.persons[Person.SABRINA].room == Room.IM_HEXENHAUS:
            seen[Noun.SABRINA] = texts.SABRINA_LOOKS_AS_DESCRIBED
        if describe(game, seen):
            return True
    if (verb == Verb.GEHEN and sentence.particle == Particle.AUS) or verb == Verb.VERLASSEN:
        sentence.direction = Direction.SUED
    if cloak(game, verb == Verb.ANZIEHEN and noun == Noun.CAPE, texts.QUICKLY_PUT_ON_THE_CLOAK):
        return True
    if verb == Verb.VERSTECKEN:
        if Noun.CAPE in (noun, noun2) and cloak(game, True, texts.QUICKLY_PUT_ON_THE_CLOAK):
            return True
        return told(game, texts.NO_PLACE_TO_HIDE)
    if verb == Verb.OEFFNEN:
        if noun == Noun.TUERE:
            if door_is(game, OPEN_DOOR):
                return told(game, texts.WITCHS_DOOR_STANDS_OPEN)
            set_the_door(game, OPEN_DOOR)
            return told(game, texts.I_OPEN_THE_DOOR_CAREFULLY)
        if noun in (Noun.FENSTER, Noun.LADEN):
            return told(game, texts.SHUTTERS_ARE_SHUT)
    if verb == Verb.SCHLIESSEN and noun == Noun.TUERE:
        if door_is(game, CLOSED_DOOR):
            return told(game, texts.DOOR_ALREADY_SHUT)
        set_the_door(game, CLOSED_DOOR)
        return told(game, texts.DOOR_SQUEAKS_SHUT)
    if verb == Verb.NEHMEN:
        if noun != Noun.SPRUCHROLLE:
            return told(game, texts.BETTER_LEAVE_THAT)
        if things.is_at(game, SCROLL, game.state.room):
            quests.witch_door_open = 1
            things.move(game, SCROLL, Place.CARRIED, game.state.room)
            return told(game, texts.I_POCKET_THE_SCROLL, companion(game))
    return False
