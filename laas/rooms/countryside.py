"""Hills, river and fields (rooms 11 to 24)."""
from .. import daily, texts, things
from ..health import heal
from ..ids import Direction, Hero, Noun, Particle, Person, Place, Room, Verb
from .base import companion, contents, describe, looking_around, room

NIGHT = 128                     # `Clock.daytime` from which it is dark
TROUT, HAM = 240, 75            # things
CAUGHT = 9                      # state of the trout once it is out of the water
FULL_MEAL, FULL_FLASK = 150, 100
HARVEST_HEALS = 3


def by_day(game):
    return game.state.clock.daytime < NIGHT


def about(texts_of_nouns):
    """{(noun, ...): text} -> {noun: text}"""
    return {noun: text for nouns, text in texts_of_nouns.items() for noun in nouns}


def landscape(number, intro, seen, ways):
    """Registers a room which only is looked at. `intro(game)` gives the texts of its description,
    `seen` maps nouns to texts, `ways` the direction to the nouns one can walk to.
    """

    @room(number)
    def scenery(game, been_here):
        sentence = game.sentence
        if sentence.verb == Verb.SCHAUEN:
            if looking_around(sentence):
                for text in intro(game):
                    game.tell(text)
                return contents(game)
            if describe(game, seen):
                return True
        if sentence.verb == Verb.GEHEN and sentence.noun in ways:
            sentence.direction = ways[sentence.noun]
        return False

    return scenery


landscape(
    11, lambda game: [texts.HILLS_AROUND_BY_DAY if by_day(game) else texts.HILLS_AROUND_BY_NIGHT],
    about({(Noun.WIESE,): texts.LOOK_ENDLESS_HILLS, (Noun.BAUM,): texts.LOOK_HILL_TREES,
           (Noun.HUEGEL,): texts.LOOK_MIGHTY_HILL, (Noun.PALISADE, Noun.HYLLOK): texts.LOOK_HYLLOK_VILLAGE,
           (Noun.WEG,): texts.LOOK_FAR_GRAVEL_ROAD}),
    {Noun.HYLLOK: Direction.SUED, Noun.HUEGEL: Direction.WEST})

landscape(
    12, lambda game: [
        texts.ASZHANTI_AND_I_ON_THE_HILL if game.state.party.leader == Noun.SMIRGA
        else texts.SMIRGA_AND_I_ON_THE_HILL,
        texts.NICE_VIEW_BY_DAY if by_day(game) else texts.NICE_VIEW_BY_NIGHT],
    about({(Noun.HYLLOK, Noun.PALISADE): texts.HYLLOK_SMALL_IN_THE_SOUTH, (Noun.BAUM,): texts.LOOK_HILL_TREES,
           (Noun.BLUME,): texts.LOOK_FLOWERS}),
    {Noun.HYLLOK: Direction.SUED})

landscape(
    13, lambda game: [texts.WEST_END_BY_DAY if by_day(game) else texts.WEST_END_BY_NIGHT],
    about({(Noun.BERGE,): texts.LOOK_HILLS_FORM, (Noun.TAL,): texts.LOOK_STONE_WALLS,
           (Noun.HYLLOK, Noun.PALISADE): texts.LOOK_HYLLOK_PALISADE, (Noun.HUEGEL,): texts.LOOK_MIGHTY_HILL,
           (Noun.BAUM,): texts.LOOK_DENSE_BUSHES}),
    {Noun.HUEGEL: Direction.OST, Noun.BAUM: Direction.OST, Noun.HOEHLE: Direction.NORD, Noun.TAL: Direction.WEST})

landscape(
    16, lambda game: [texts.AT_THE_MOUNTAINS],
    about({(Noun.BERGE,): texts.LOOK_GLACIERS, (Noun.SCHNEE, Noun.EIS): texts.SNOW_LOOKS_WHITE,
           (Noun.TAL,): texts.LOOK_NARROW_VALLEY,
           (Noun.WEG, Noun.FLUSS, Noun.HYLLOK, Noun.PALISADE): texts.TOO_FAR_AWAY}),
    {Noun.TAL: Direction.WEST})


@room(14)
def river_path(game, been_here):
    """On the gravel path by the river."""
    sentence, quests, party = game.sentence, game.state.quests, game.state.party
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.RIVER_PATH_BY_DAY if by_day(game) else texts.RIVER_PATH_BY_NIGHT)
            return contents(game)
        if noun == Noun.WEG:
            game.tell(texts.LOOK_GRAVEL_PATH)
            if not quests.talked_about_way:
                quests.talked_about_way = 1
                game.tell(texts.ASZHANTI_ASKS_THE_WAY if party.leader == Noun.SMIRGA else texts.I_ASK_THE_WAY)
            return True
        if noun == Noun.FLUSS:
            game.tell(texts.LOOK_WIDE_RIVER)
            if not quests.talked_about_river:
                quests.talked_about_river = 1
                game.tell(texts.HOW_ABOUT_A_BATH)
            return True
        if noun in (Noun.HYLLOK, Noun.PALISADE):
            game.tell(texts.HYLLOK_SMALL_IN_THE_SOUTH)
            return True
    if verb == Verb.FOLGEN and noun in (Noun.WEG, Noun.FLUSS):
        sentence.direction = Direction.SUED
    if verb == Verb.GEHEN and noun in (Noun.HYLLOK, Noun.PALISADE):
        sentence.direction = Direction.NORD
    return False


@room(15)
def hills_border(game, been_here):
    """Hill country before the mountains; nobody wants to cross the pass at night."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.BORDER_HILLS_BY_DAY if by_day(game) else texts.BORDER_HILLS_BY_NIGHT)
            return contents(game)
        if describe(game, about({
                (Noun.HYLLOK, Noun.PALISADE): texts.LOOK_HYLLOK_PALISADE,
                (Noun.BERGE,): texts.LOOK_MASSIFS, (Noun.WEG,): texts.LOOK_PATH_IN_THE_DISTANCE,
                (Noun.FLUSS,): texts.LOOK_RIVER_IN_THE_DISTANCE, (Noun.SCHNEE, Noun.EIS): texts.SNOW_LOOKS_WHITE})):
            return True
    if verb == Verb.GEHEN:
        if noun == Noun.HYLLOK:
            sentence.direction = Direction.NORD
        if noun in (Noun.WEG, Noun.FLUSS):
            sentence.direction = Direction.OST
        if noun == Noun.BERGE:
            sentence.direction = Direction.WEST
    if not by_day(game) and sentence.direction == Direction.WEST:
        game.tell(texts.PASS_TOO_DANGEROUS)
        return True
    return False


@room(17)
def river_bank(game, been_here):
    """Trout, splashing and ways."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.AT_THE_RIVER_BY_DAY if day else texts.AT_THE_RIVER_BY_NIGHT)
            return contents(game)
        if describe(game, {
                Noun.FLUSS: texts.LOOK_ROARING_RIVER if day else texts.LOOK_BLACK_RIVER,
                Noun.WEG: texts.LOOK_PATH_SOUTH,
                Noun.FELSEN: texts.LOOK_ROCK_ACROSS if day else texts.LOOK_ROCK_AT_NIGHT,
                Noun.FORELLE_94: texts.LOOK_TROUT, Noun.HYLLOK: texts.CANNOT_SEE_HYLLOK,
                Noun.DORF: texts.CANNOT_SEE_HYLLOK, Noun.BAUM: texts.LOOK_GROUP_OF_TREES,
                Noun.WIESE: texts.LOOK_MEADOW_TREES, Noun.BLUME: texts.LOOK_FLOWERS}):
            return True
        if noun == Noun.WASSER:
            game.tell(texts.LOOK_CRYSTAL_WATER)
            game.tell(texts.SPLASH_ASZHANTI if game.state.party.leader == Noun.SMIRGA else texts.SPLASH_SMIRGA)
            return True
    if verb == Verb.NEHMEN and noun == Noun.FORELLE_94 and not things.is_at(game, TROUT, game.state.room):
        return catch_a_trout(game, day)
    if verb == Verb.GEHEN:
        if noun in (Noun.WIESE, Noun.BAUM):
            sentence.direction = Direction.NORDWEST
        elif noun == Noun.WEG:
            sentence.direction = Direction.SUED
        elif noun == Noun.FLUSS:
            sentence.direction = Direction.OST
    if verb == Verb.FOLGEN and noun == Noun.FLUSS:
        sentence.direction = Direction.SUED
    return False


def catch_a_trout(game, day):
    """Only Aszhanti is quick enough, and only once."""
    quests = game.state.quests
    if not day:
        game.tell(texts.CANNOT_SEE_THE_RIVER)
    elif not quests.trout_caught and game.state.party.leader == Noun.SMIRGA:
        quests.trout_caught = 1
        things.move(game, TROUT, Place.CARRIED, 0)
        game.state.things[TROUT].state = CAUGHT
        game.tell(texts.CATCH_A_TROUT)
    else:
        game.tell(texts.TOO_SLOW_FOR_FISH)
    return True


@room(18)
def river_path_south(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.GRAVEL_PATH_BY_DAY if day else texts.GRAVEL_PATH_BY_NIGHT)
            return contents(game)
        water = texts.LOOK_FISH_IN_WATER if day else texts.LOOK_BLACK_RIVER
        if describe(game, {
                Noun.WASSER: water, Noun.FLUSS: water, Noun.WEG: texts.LOOK_FIRM_PATH,
                Noun.DORF: texts.LOOK_PALISADES_WEST, Noun.PALISADE: texts.LOOK_PALISADES_WEST,
                Noun.HYLLOK: texts.LOOK_PALISADES_WEST,
                Noun.FELSEN: texts.LOOK_ROCK_ACROSS if day else texts.LOOK_ROCK_AT_NIGHT,
                Noun.BAUM: texts.LOOK_ORDINARY_BUSHES, Noun.FORELLE_94: texts.LOOK_TROUT}):
            return True
    if verb == Verb.NEHMEN and noun == Noun.FORELLE_94:
        game.tell(texts.CANNOT_GET_AT_THE_FISH if day else texts.CANNOT_SEE_THE_RIVER)
        return True
    if verb == Verb.FOLGEN and noun in (Noun.FLUSS, Noun.WEG):
        sentence.direction = Direction.SUEDWEST
    return False


def farmer_is_on(game, place):
    return game.state.persons[Person.BAUER].room == place


@room(19)
def field_edge(game, been_here):
    """Turnips, grain and the field track."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.FIELD_EDGE_BY_DAY if by_day(game) else texts.FIELD_EDGE_BY_NIGHT)
            return contents(game)
        if noun == Noun.KORNFELD:
            game.tell(texts.LOOK_TURNIP_FIELD)
            if farmer_is_on(game, Room.AUF_EINEM_FELDWEG_20):
                game.tell(texts.PEOPLE_ON_THE_FIELD)
            return True
        if describe(game, {Noun.FELD: texts.NOTHING_ABOUT_TURNIPS, Noun.WEG: texts.LOOK_FIELD_TRACK,
                           Noun.HUEGEL: texts.LOOK_HILL_COUNTRY}):
            return True
    if verb in (Verb.GEHEN, Verb.FOLGEN):
        if noun == Noun.WEG:
            sentence.direction = Direction.NORD
        elif noun == Noun.FELD:
            sentence.direction = Direction.WEST
    return False


# ---- the farmer -------------------------------------------------------------------------------

@room(20)
def farmer_field(game, been_here):
    """The corn field: who helps with the harvest before the storm is taken home."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    farmer = quests.farmer_state            # 0: at work, 1: we have helped, 2: the storm came first
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not day:
                game.tell(texts.FIELD_TRACK_BY_NIGHT)
                return True
            if not been_here:
                game.state.clock.weather_stage = 1
                game.tell(texts.FIRST_SIGHT_OF_THE_FIELD)
                return True
            game.tell({0: texts.AT_THE_CORN_FIELD, 1: texts.AT_THE_HARVESTED_FIELD}.get(
                farmer, texts.AT_THE_RUINED_FIELD))
            return contents(game)
        seen = {Noun.BAUER: texts.LOOK_BUSY_FARMERS if not farmer else texts.FARMERS_ARE_GONE,
                Noun.WEG: texts.LOOK_FIELD_TRACK,
                Noun.WOLKE: texts.LOOK_GROWING_CLOUD if farmer_is_on(game, Room.AUF_EINEM_FELDWEG_20)
                else texts.LOOK_WHICH_CLOUD}
        field = texts.FIELD_IN_THE_DARK if not day else {
            0: texts.LOOK_FIELD_TO_MOW, 2: texts.LOOK_FLATTENED_FIELD}.get(farmer, texts.LOOK_MOWN_FIELD)
        seen.update(dict.fromkeys((Noun.FELD, Noun.KORNFELD), field))
        if describe(game, seen):
            return True
    if verb == Verb.HELFEN or (sentence.verb2 == Verb.HELFEN and verb != Verb.BITTEN):
        if not farmer:
            help_with_the_harvest(game)
        else:
            game.tell(texts.FARMER_HARVEST_DONE if farmer == 1 else texts.FARMER_ANGRY)
        return True
    if verb in (Verb.GEHEN, Verb.FOLGEN):
        if noun in (Noun.WEG, Noun.BAUER):
            sentence.direction = Direction.NORD
        if noun == Noun.FELD:
            sentence.direction = Direction.WEST
    return False


def help_with_the_harvest(game):
    """It makes the heroes stronger and better known, and earns them a meal."""
    party, quests = game.state.party, game.state.quests
    quests.farmer_state = 1
    game.state.clock.weather_stage = 0
    things.move(game, HAM, Place.CARRIED, Place.IN_HANDS_OF + Person.BAUER)
    game.state.persons[Person.BAUER].room = Room.VOR_DEM_BAUERNHOF
    game.tell(texts.FARMER_IS_GLAD)
    party.reputation += 1
    party.strength_smirga += 2
    party.strength_aszhanti += 1
    party.hp_max_1 += 1
    party.hp_max_2 += 1
    heal(game, HARVEST_HEALS, Hero.BOTH)
    party.water_aszhanti = party.water_smirga = FULL_FLASK
    party.food = FULL_MEAL
    game.tell(texts.SMIRGA_INTRODUCES_US if party.leader == Noun.SMIRGA else texts.ASZHANTI_INTRODUCES_US)
    game.tell(texts.WE_SEEK_ADVENTURE)
    if party.reputation <= 2:
        game.tell(texts.FOUND_ANY_YET)
    elif party.reputation <= 4:
        game.tell(texts.FROM_HYLLOK)
    elif party.reputation <= 6:
        game.tell(texts.I_HAVE_HEARD_OF_YOU)
    else:
        game.tell(texts.FARMER_IS_AMAZED)
    daily.usher_out(game, Room.VOR_DEM_BAUERNHOF, texts.LONG_TALK_WITH_FARMER)


@room(21)
def farmyard(game, been_here):
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    if not by_day(game):
        daily.usher_out(game, Room.AUF_EINEM_FELDWEG_20, texts.FARM_BY_NIGHT)
        return True
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.FARM_BY_DAY)
            return contents(game)
        peeping = sentence.particle in (Particle.IN, Particle.DURCH)
        if describe(game, {
                Noun.HUHN: texts.LOOK_ROOSTER, Noun.MISTHAUFEN: texts.LOOK_DUNGHILL,
                Noun.HUND: texts.ONLY_HEAR_THE_DOG, Noun.SCHEUNENTOR: texts.LOOK_BARN_DOOR,
                Noun.BAUER: texts.LOOK_FARMER_FACE,
                Noun.FENSTER: texts.NOT_INTO_STRANGE_WINDOWS if peeping else texts.LOOK_SMALL_WINDOWS}):
            return True
    if ((verb == Verb.HELFEN and noun in (Noun.BAUER, Noun.ERNTE))
            or (verb == Verb.BIETEN and sentence.verb2 == Verb.HELFEN)):
        game.tell(texts.FARMER_HARVEST_DONE if quests.farmer_state == 1 else texts.FARMER_ANGRY)
        return True
    if verb == Verb.GEBEN and Noun.GELD in (noun, sentence.noun2) and quests.farmer_state == 1:
        game.tell(texts.FARMER_REFUSES_MONEY)
        return True
    if verb in (Verb.GEHEN, Verb.FOLGEN) and noun == Noun.WEG:
        sentence.direction = Direction.SUED
    return False


@room(22)
def flat_land(game, been_here):
    """The hills flatten out: a short rest."""
    if not looking_around(game.sentence):
        return False
    game.tell(texts.LAND_FLATTENS)
    if not been_here:
        game.tell(texts.ASZHANTI_SITS_DOWN if game.state.party.leader == Noun.SMIRGA else texts.SMIRGA_SITS_DOWN)
        game.tell(texts.WHY_DO_WE_RUSH)
    game.tell(texts.NARROW_PATH_IN_THE_WEST if by_day(game) else texts.LITTLE_TO_SEE)
    if not been_here:
        game.tell(texts.LETS_GO_ON)
    return contents(game)


@room(24)
def hills_end(game, been_here):
    """End of the hill country, with a wooden bridge."""
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.END_OF_HILLS_BY_DAY if by_day(game) else texts.END_OF_HILLS_BY_NIGHT)
            return contents(game)
        return describe(game, {Noun.BRUECKE: texts.LOOK_WOODEN_BRIDGE, Noun.HAUS: texts.LOOK_HUGE_HOUSE,
                               Noun.WESEN: texts.CANNOT_TELL_WHAT_IT_IS})
    if sentence.verb == Verb.GEHEN and sentence.noun == Noun.BRUECKE:
        sentence.direction = Direction.SUEDOST
    return False
