"""The way to the city and the plain (rooms 40 to 48)."""
from .. import daily, texts, things
from ..ids import Direction, Noun, Particle, Place, Room, Verb
from .base import companion, contents, describe, looking_around, room, walks_to

NIGHT = 128                     # `Clock.daytime` from which it is dark
NOUN_ASKED = 2                  # `Game.pending_question`
ROPE = 0x65                     # thing
ROPE_IS_TIED = 0x0C             # `Quests.rope_on_tree`
EXPERIENCED = 7                 # reputation from which one dares to look down and climb


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def turns_back(sentence, direction):
    """"gehe zurueck"."""
    if sentence.particle == Particle.ZURUECK:
        sentence.direction = direction


def smirga_leads(game):
    return game.state.party.leader == Noun.SMIRGA


def climb_tree(game):
    return told(game, texts.I_TRY_TO_CLIMB_THE_TREE if smirga_leads(game) else texts.SMIRGA_TRIES_TO_CLIMB)


def deep_below(game, sentence):
    """What one sees of the abyss."""
    if sentence.noun == Noun.TIEFE or sentence.direction == Direction.RUNTER:
        return texts.LOOK_INTO_THE_DEPTH if game.state.party.reputation >= EXPERIENCED else texts.AFRAID_OF_THE_EDGE
    return None


def describe_at_the_abyss(game, seen):
    text = seen.get(game.sentence.noun) or deep_below(game, game.sentence)
    if text is None:
        return False
    return told(game, text)


@room(40)
def forest_path_east(game, been_here):
    """Gravel path along the pine forest."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.PINE_ROAD_BY_DAY if by_day(game) else texts.PINE_ROAD_BY_NIGHT)
            if not been_here:
                game.tell(texts.KICKS_A_STONE, companion(game))
            return contents(game)
        if describe(game, {
                Noun.WEG: texts.LOOK_ROAD,
                Noun.WALD: texts.FOREST_IS_DARK if sentence.particle == Particle.IN else texts.LOOK_PINE_FOREST,
                Noun.DICKICHT: texts.LOOK_UNDERGROWTH, Noun.WIESE: texts.LOOK_JUICY_MEADOW}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.WEST_OR_EAST)
    if verb == Verb.GEHEN:
        turns_back(sentence, Direction.WEST)
        if noun == Noun.WALD:
            return told(game, texts.UNDERGROWTH_TOO_DENSE)
    if verb == Verb.KLETTERN and noun == Noun.BAUM:
        return climb_tree(game)
    return False


@room(41)
def cliff_edge(game, been_here):
    """End of the forest at the abyss; a rope leads down."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.END_OF_FOREST_BY_DAY if by_day(game) else texts.END_OF_FOREST_BY_NIGHT)
            if not been_here:
                game.tell(texts.ASZHANTI_IS_AMAZED if smirga_leads(game) else texts.I_AM_AMAZED)
                game.tell(texts.SUCH_PLAINS_CANNOT_BE)
            return contents(game)
        if describe_at_the_abyss(game, {
                Noun.WALD: texts.LOOK_FOREST_ENDS, Noun.WEG: texts.LOOK_ROAD_WEST,
                Noun.WIESE: texts.LOOK_GREEN_MEADOWS, Noun.HUEGEL: texts.CANNOT_SEE_THE_HILLS}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.WEST_OR_NORTHEAST)
    if verb == Verb.GEHEN:
        turns_back(sentence, Direction.WEST)
        if noun == Noun.WALD:
            return told(game, texts.GLAD_TO_LEAVE_THE_FOREST)
    if verb in (Verb.FESTBINDEN, Verb.BINDEN) and noun == Noun.SEIL_108:
        return tie_the_rope(game)
    return climb_down(game)


def tie_the_rope(game):
    sentence = game.sentence
    if things.is_at(game, ROPE, Place.CARRIED):
        if sentence.noun2 != Noun.BAUM:
            return told(game, texts.ROPE_WILL_NOT_HOLD)
        things.move(game, ROPE, game.state.room, Place.CARRIED)
        game.state.quests.rope_on_tree = ROPE_IS_TIED
        return told(game, texts.TIE_ROPE_TO_TREE)
    if not sentence.noun2:
        game.pending_question = NOUN_ASKED
        return told(game, texts.ONTO_WHAT)
    return told(game, texts.I_HAVE_NO_ROPE)


def climb_down(game):
    """Down the rope; only the experienced dare, and only by day does one survive."""
    sentence, party = game.sentence, game.state.party
    noun = sentence.noun
    down = sentence.direction == Direction.RUNTER
    tied = game.state.quests.rope_on_tree == ROPE_IS_TIED
    experienced = party.reputation >= EXPERIENCED
    if not (sentence.verb == Verb.KLETTERN or (down and tied)):
        if down:
            return told(game, texts.CAREFUL_LOOK_DOWN if experienced else texts.AFRAID_OF_THE_EDGE)
        return False
    if noun == Noun.BAUM:
        return climb_tree(game)
    if down and not tied:
        return told(game, texts.TOO_STEEP_TO_CLIMB)
    if noun == Noun.SEIL_108 or down:
        if not things.is_at(game, ROPE, game.state.room):
            return told(game, texts.NO_ROPE_HERE)
        if not tied:
            return told(game, texts.USELESS_TO_CLIMB_LOOSE_ROPE)
        if not experienced:
            return told(game, texts.AFRAID_OF_THE_ROPE)
        if not by_day(game):
            party.hp_1 = 0
            return told(game, texts.CLIMB_DOWN_AT_NIGHT)
        sentence.direction = Direction.RUNTER
        sentence.noun = sentence.verb = 0
        game.tell(texts.WE_CLIMB_DOWN, companion(game))
    return False


@room(42)
def meadow_path(game, been_here):
    """Gravel path through the meadows near the abyss."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.MEADOW_PATH_BY_DAY if by_day(game) else texts.MEADOW_PATH_BY_NIGHT)
            return contents(game)
        if describe_at_the_abyss(game, {Noun.WALD: texts.LOOK_FOREST_DIMLY, Noun.WEG: texts.LOOK_CURVING_PATH,
                                        Noun.WIESE: texts.LOOK_GREEN_MEADOWS}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.SOUTHWEST_OR_NORTHEAST)
    if verb == Verb.GEHEN:
        turns_back(sentence, Direction.SUEDWEST)
        walks_to(sentence, {Noun.WALD: Direction.OST})
    if verb == Verb.FESTBINDEN and noun == Noun.SEIL_108:
        if not sentence.noun2:
            game.pending_question = NOUN_ASKED
            return told(game, texts.ONTO_WHAT)
        if not things.is_at(game, ROPE, Place.CARRIED):
            return told(game, texts.I_HAVE_NO_ROPE)
        return told(game, texts.NO_TREE_TO_TIE_TO if sentence.noun2 == Noun.BAUM else texts.ROPE_WILL_NOT_HOLD)
    return False


@room(43)
def gravel_road(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.GRAVEL_CRUNCHES if by_day(game) else texts.ROAD_NORTH_BY_NIGHT)
            return contents(game)
        if describe(game, {Noun.WIESE: texts.LOOK_GREEN_MEADOWS, Noun.WEG: texts.LOOK_ROAD_FROM_SOUTHWEST}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG:
        sentence.direction = Direction.NORD
    if verb == Verb.GEHEN:
        turns_back(sentence, Direction.SUEDWEST)
        walks_to(sentence, {Noun.WALD: Direction.OST})
    return False


@room(44)
def road_to_city(game, been_here):
    """Gravel path with a view of the white city."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.WIDE_MEADOWS_BY_DAY if by_day(game) else texts.WIDE_MEADOWS_BY_NIGHT)
            if not been_here:
                game.tell(texts.ASZHANTI_ASKS_ABOUT_THE_CITY if smirga_leads(game) else texts.I_ASK_ABOUT_THE_CITY)
                game.tell(texts.SNOW_WHITE_WALLS)
            return contents(game)
        if describe(game, {
                Noun.SCARBLOOM: texts.SNOW_WHITE_WALLS, Noun.BAUM: texts.LOOK_HEDGE,
                Noun.WEG: texts.LOOK_ROAD_NORTHWARDS, Noun.WIESE: texts.LOOK_MEADOWS_AROUND}):
            return True
    if verb == Verb.ESSEN and noun in (Noun.WIESE, Noun.GRAS):
        return told(game, texts.NOT_EATING_GRASS)
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.SCARBLOOM: Direction.NORD, Noun.WALD: Direction.OST})
        turns_back(sentence, Direction.SUED)
    return False


@room(45)
def city_gate(game, been_here):
    """In front of the gates of Scarbloom."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.AT_THE_GATES_BY_DAY if day else texts.AT_THE_GATES_BY_NIGHT)
            if not been_here:
                game.tell(texts.LOOK_ALONG_THE_WALLS)
                game.tell(texts.STUNNED_ARE_YOU, companion(game))
            return contents(game)
        into = texts.GLANCE_THROUGH_THE_GATES if day else texts.GATES_ARE_LOCKED
        if describe(game, {
                Noun.SCARBLOOM: into if sentence.particle == Particle.IN else texts.LOOK_MIGHTY_CITY,
                Noun.TUERE: texts.LOOK_GATE_PORTAL,
                Noun.WAECHTER: texts.LOOK_GUARDS if day else texts.NO_GUARDS_AT_NIGHT,
                Noun.MAUER: texts.LOOK_MARBLE_WALL,
                Noun.WEG: texts.LOOK_ROAD_TO_GATE if day else texts.TOO_DARK_FOR_THE_ROAD}):
            return True
    if verb == Verb.FOLGEN:
        if noun == Noun.WEG:
            return told(game, texts.WHICH_DIRECTION)
        if noun == Noun.WAECHTER:
            return told(game, texts.GUARDS_STOP_US)
    if verb == Verb.KLETTERN and noun in (Noun.MAUER, Noun.WAND):
        return told(game, texts.WALLS_TOO_SMOOTH)
    if verb == Verb.OEFFNEN and noun == Noun.TUERE:
        return told(game, texts.PORTAL_IS_OPEN if day else texts.GATE_IS_BARRED)
    if verb == Verb.SCHLIESSEN and noun == Noun.TUERE:
        return told(game, texts.GUARD_SHOUTS_FINGERS_OFF if day else texts.GATE_IS_ALREADY_SHUT)
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.SCARBLOOM: Direction.NORD})
        turns_back(sentence, Direction.SUED)
    return False


@room(46)
def dusty_plain(game, been_here):
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.DUSTY_PLAIN_BY_DAY if by_day(game) else texts.DUSTY_PLAIN_BY_NIGHT)
            return contents(game)
        if describe(game, {Noun.BAUM: texts.LOOK_SUNNY_TREES, Noun.HAUS: texts.TOO_FAR_FOR_DETAILS,
                           Noun.SCARBLOOM: texts.TOO_FAR_FOR_DETAILS}):
            return True
    if sentence.verb == Verb.GEHEN:
        walks_to(sentence, {Noun.SCARBLOOM: Direction.OST, Noun.HAUS: Direction.WEST})
    return False


@room(47)
def mountain_ridge(game, been_here):
    """The ridge in the east with a passage through the mountain."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.BEFORE_THE_RIDGE)
            game.tell(texts.RIDGE_BY_DAY if day else texts.RIDGE_BY_NIGHT)
            return contents(game)
        passage = texts.NARROW_PASSAGE if day else texts.LOOK_MASSIF
        if describe(game, {Noun.SCARBLOOM: texts.TOO_FAR_FOR_DETAILS, Noun.DURCHGANG: passage,
                           Noun.FELSEN: passage, Noun.BERGE: passage}):
            return True
    if verb in (Verb.GEHEN, Verb.KLETTERN):
        walks_to(sentence, {Noun.SCARBLOOM: Direction.WEST})
        if noun in (Noun.DURCHGANG, Noun.BERGE, Noun.FELSEN):
            if not day:
                return told(game, texts.WOULD_GET_LOST)
            daily.usher_out(game, Room.DAS_TAL_DES_MONDSCHEINKRAUTS, texts.CLIMB_THE_PASSAGE)
            return True
    return False


@room(48)
def potidan_surroundings(game, been_here):
    """In front of Potidan's small hut on the plain."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.HUT_BY_DAY if by_day(game) else texts.HUT_BY_NIGHT)
            if been_here:
                contents(game)
            return True
        peeping = sentence.particle in (Particle.DURCH, Particle.IN)
        if describe(game, {
                Noun.BAUM: texts.LOOK_SUNNY_TREES, Noun.HAUS: texts.LOOK_SMALL_BUILDING,
                Noun.TUERE: texts.LOOK_LIGHT_DOOR,
                Noun.FENSTER: texts.LOOK_THROUGH_THE_WINDOW if peeping else texts.LOOK_PLAIN_WINDOW,
                Noun.WEG: texts.LOOK_DUSTY_PATH, Noun.SCARBLOOM: texts.TOO_FAR_FOR_DETAILS}):
            return True
    if verb == Verb.GEHEN:
        sentence.direction = Direction.NORD
        walks_to(sentence, {Noun.SCARBLOOM: Direction.OST, Noun.HAUS: Direction.NORD, Noun.EBENE: Direction.WEST})
    if verb == Verb.KLOPFEN:
        window = Noun.FENSTER in (noun, sentence.noun2)
        return told(game, texts.MAN_LOOKS_OUT if window else texts.KNOCK_ANSWERED)
    return False
