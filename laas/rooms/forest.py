"""The magic forest around the fenced estate (rooms 50 to 57)."""
from .. import texts
from ..ids import Direction, Noun, Person, Room, Verb
from ..overview import DIRECTION_NAMES
from .base import contents, describe, companion, looking_around, room

SKEEVE_HOME = Room.BEI_SKEEVE_61
EXPECTED_AT_HOME = 2            # `Quests.skeeve_visitor`: he has been sent there

FEATURES = {
    Noun.BAUM: texts.LOOK_FOREST_TREES, Noun.RINDE: texts.LOOK_BARK, Noun.WEG: texts.LOOK_FOREST_PATH,
    Noun.BODEN: texts.LOOK_FOREST_GROUND, Noun.MOOS: texts.LOOK_FOREST_GROUND,
    Noun.DICKICHT: texts.THICKET_TOO_DENSE, Noun.WESEN: texts.LOOK_FOR_ANIMALS}


def noticed(game):
    """How the narrator says who notices the magic."""
    other = game.state.party.leader == Noun.SMIRGA
    return game.data.texts[texts.ASZHANTI_NOTICES if other else texts.I_NOTICE]


def fence_remark(game):
    game.tell(texts.FENCE_RADIATES, noticed(game))


def peel_bark(game):
    noun = game.sentence.noun
    if noun == Noun.RINDE:
        game.tell(texts.ABOUT_TO_BREAK_BARK, companion(game))
        game.tell(texts.TREES_ALSO_LIVE)
    elif noun == Noun.HOLZ:
        game.tell(texts.BRANCHES_TOO_WET)
    else:
        return False
    return True


def walk_or_search(game, towards, direction):
    """What the forest rooms share. `towards`: nouns one can walk to, which lies in `direction`."""
    sentence = game.sentence
    if sentence.verb == Verb.SUCHEN and sentence.noun == Noun.WESEN:
        game.tell(texts.LOOK_FOR_ANIMALS)
        return True
    if sentence.verb == Verb.GEHEN and sentence.noun in towards:
        sentence.direction = direction
    if sentence.verb == Verb.NEHMEN:
        return peel_bark(game)
    return False


@room(50)
def forest_fence(game, been_here):
    """The path along the fence."""
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if been_here:
                game.tell(texts.ON_PATH_AGAIN)
            else:
                game.tell(texts.ON_PATH_BY_THE_FENCE)
                game.tell(texts.EXPLAINS_THE_BARK, companion(game))
                game.tell(texts.NOTICE_THE_FENCE, noticed(game))
            return contents(game)
        if sentence.noun == Noun.HAUS:
            game.tell(texts.HOUSE_BEHIND_FENCE)
            game.tell(texts.GATE_IN_THE_WEST)
            return True
        if sentence.noun == Noun.ZAUN:
            fence_remark(game)
            return True
        if describe(game, FEATURES):
            return True
    return walk_or_search(game, (Noun.HAUS, Noun.ZAUN), Direction.SUEDOST)


def around_the_estate(number, intro, described, way, named=True, house=None, gate=False):
    """Registers a room from which the fence is seen. `way`: the direction which leads to it, named
    in the description if `named`.
    """

    @room(number)
    def forest(game, been_here):
        sentence, quests = game.sentence, game.state.quests
        if gate and quests.skeeve_visitor:
            game.state.persons[Person.SKEEVE].room = SKEEVE_HOME
            quests.skeeve_visitor = EXPECTED_AT_HOME
        if sentence.verb == Verb.SCHAUEN:
            if looking_around(sentence):
                game.tell(intro)
                side = (DIRECTION_NAMES[way - 1],) if named else ()
                game.tell(described, *side, noticed(game))
                return contents(game)
            if sentence.noun == Noun.HAUS:
                game.tell(texts.HOUSE_BEHIND_FENCE)
                if house:
                    game.tell(house)
                return True
            if sentence.noun == Noun.ZAUN:
                fence_remark(game)
                return True
            if gate and sentence.noun == Noun.TUERE:
                game.tell(texts.LOOK_GATE)
                return True
            if describe(game, FEATURES):
                return True
        towards = (Noun.HAUS, Noun.ZAUN, Noun.TUERE) if gate else (Noun.HAUS, Noun.ZAUN)
        return walk_or_search(game, towards, way)

    return forest


for number, side in ((51, Direction.SUED), (52, Direction.SUEDWEST), (54, Direction.WEST), (56, Direction.NORD),
                     (57, Direction.NORDWEST)):
    around_the_estate(number, texts.IN_DENSE_FOREST, texts.FENCE_BARELY_VISIBLE, side)
around_the_estate(53, texts.CANNOT_HEAR_BEHIND_GATE, texts.SPECIAL_HOUSE_FROM_GATE, Direction.OST, named=False,
                  house=texts.GARDEN_BEHIND_GATE, gate=True)
around_the_estate(55, texts.TRODDEN_PATH, texts.SPECIAL_HOUSE_FROM_PATH, Direction.NORDOST, named=False,
                  house=texts.GATE_IN_THE_WEST)
