"""The troll bridge, the fishing village and the lake (rooms 25 to 39)."""
from .. import combat, daily, handling, health, resting, texts, things
from ..ids import Direction, Hero, Noun, Particle, Person, Place, Verb
from ..overview import LOCKED_DOOR, OPEN_DOOR
from .base import add_gerfs, companion, contents, describe, looking_around, room, walks_to
from .road import climb_tree

NIGHT = 128                     # `Clock.daytime` from which it is dark
EVENING = 0x7E                  # daytime after a fruitless trip on the lake
FULL_FLASK, FULL_MEAL = 100, 150

# rooms
BRIDGE_FAR_SIDE, ON_THE_KEEP_OUT_PATH = 25, 30
MOUNTAIN_PATH, POTIDANS_PLAIN = 47, 48
SQUARE, TAVERN, SHED, BOAT, MIDDLE_OF_THE_LAKE, FAR_OUT = 34, 35, 36, 37, 38, 39
# ways which open and close: room, direction
DOORS_OF_THE_INN = ((TAVERN, Direction.NORDWEST), (SQUARE, Direction.SUEDOST))
DOORS_OF_THE_SHED = ((SHED, Direction.WEST), (SQUARE, Direction.OST))
# things
NET, BOAT_ON_THE_SHORE, FISHING_GEAR, OARS, HERB = 123, 132, 133, 134, 216

# `Quests.village_state`
STRANGERS, PHADRAIG_ASKED, HIRED, MONSTER_SEEN, MONSTER_NETTED, MONSTER_BROUGHT = range(6)
# `Quests.herb_quest`
UNKNOWN, GREETED, ASKED, ACCEPTED, DELIVERED = range(5)
NO_LONGER_HEALING = 6

ROUND_PRICE = 3
BEER_LIMIT = 3
HERB_REWARD, CATCH_REWARD = 100, 150


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def smirga_leads(game):
    return game.state.party.leader == Noun.SMIRGA


def leader_name(game):
    return game.data.persons[Person.SMIRGA if smirga_leads(game) else Person.ASZHANTI].name


def signed(value):
    return (value + 0x8000) % 0x10000 - 0x8000


def shown_out(game, place, said, *values):
    daily.usher_out(game, place, said, *values)
    return True


def set_ways(game, doors, kind):
    for place, direction in doors:
        game.state.rooms[place].ways[direction - 1] = kind


# ---- the bridge -------------------------------------------------------------------------------

@room(25)
def troll_bridge(game, been_here):
    sentence, party = game.sentence, game.state.party
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    named = {noun, noun2}
    with_troll = Noun.BRUECKENTROLL in named
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(texts.THE_TROLL_RUNS_UP)
                game.tell(texts.A_BRIDGE_TROLL_I_WHISPER if smirga_leads(game)
                          else texts.A_BRIDGE_TROLL_SMIRGA_WHISPERS)
                return told(game, texts.THE_TROLL_IS_HUGE)
            game.tell(texts.AT_THE_BRIDGE)
            return contents(game)
        if named == {Noun.BRUECKENTROLL, Noun.AUGE}:
            return told(game, texts.STARE_INTO_THE_TROLLS_EYE)
        if describe(game, {Noun.HAUS: texts.LOOK_HUGE_HUT, Noun.BRUECKE: texts.LOOK_BRIDGE_BEAMS,
                           Noun.WEG: texts.PATH_ENDS_AT_THE_BRIDGE, Noun.FLUSS: texts.LOOK_RAPID_RIVER}):
            return True
    if (verb == Verb.NEHMEN and named == {Noun.BRUECKENTROLL, Noun.KEULE}) or (verb == Verb.ZIEHEN
                                                                              and noun == Noun.KEULE):
        return told(game, texts.TROLL_HOLDS_THE_CLUB)
    if verb == Verb.ZIEHEN and with_troll:
        pulled = noun if noun2 == Noun.BRUECKENTROLL else noun2
        answers = {Noun.FELLE: texts.TROLL_TAKES_MY_HAND, Noun.KEULE: texts.TROLL_HOLDS_THE_CLUB}
        return told(game, answers.get(pulled, texts.TROLL_WILL_NOT_LET_ME))
    if verb == Verb.GEBEN and noun == Noun.BRUECKENTROLL:
        return give_to_the_troll(game)
    if verb == Verb.SCHLAGEN and with_troll:
        health.wound(game, 5, party.leader)
        return told(game, texts.TROLL_SWINGS_HIS_CLUB)
    if verb == Verb.TRETEN and with_troll:
        return told(game, texts.TROLL_UNIMPRESSED)
    if verb == Verb.GEHEN and slips_past(sentence):
        game.tell(texts.WE_RUN_PAST)
        return shown_out(game, ON_THE_KEEP_OUT_PATH, texts.THAT_WAS_CLOSE, companion(game))
    if sentence.direction == Direction.NORD or (verb == Verb.GEHEN and noun == Noun.HAUS):
        return told(game, texts.ARE_YOU_OUT_OF_YOUR_MIND, companion(game))
    if sentence.direction == Direction.OST or (verb == Verb.GEHEN and noun == Noun.BRUECKE):
        damage = (game.roll() & 0xFF) % 3 + 1
        health.wound(game, damage, party.leader)
        return told(game, texts.TROLL_STRIKES_AS_WE_PASS, damage)
    return False


def slips_past(sentence):
    """"unter ... durch" or "durch" and "hinter" with the troll's hand."""
    particles = (sentence.particle, sentence.particle2)
    if particles == (Particle.UNTER, Particle.DURCH):
        return True
    if {sentence.noun, sentence.noun2} != {Noun.BRUECKENTROLL, Noun.HAND}:
        return False
    return any(particle in (Particle.DURCH, Particle.HINTER) for particle in particles)


def give_to_the_troll(game):
    sentence, party = game.sentence, game.state.party
    if sentence.noun2 == Noun.GELD:
        if not party.gerfs:
            return told(game, texts.NO_MONEY_FOR_THE_TROLL)
        party.gerfs = 0
        return told(game, texts.TROLL_BITES_THE_DAGGER)
    is_person, number = game.data.nouns[sentence.noun2]
    if is_person:
        return told(game, texts.TROLL_DOES_NOT_CARE_FOR_THAT)
    if not things.is_at(game, number, Place.CARRIED):
        return told(game, texts.I_HAVE_NOTHING_FOR_THE_TROLL)
    things.move(game, number, Place.IN_HANDS_OF + Person.BRUECKENTROLL, Place.CARRIED)
    answers = {Noun.DOLCH: texts.TROLL_DROPS_THE_TROUT, Noun.FORELLE_94: texts.TROLL_SWALLOWS_THE_MONEY,
               Noun.KAFFEE: texts.TROLL_LOOKS_INTO_THE_POT}
    return told(game, answers.get(sentence.noun2, texts.TROLL_THROWS_IT_AWAY))


# ---- the hills beyond -------------------------------------------------------------------------

@room(26)
def stone_cross(game, been_here):
    """A group of trees with an old stone cross."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.UNDER_THE_TREES_BY_DAY if day else texts.UNDER_THE_TREES_BY_NIGHT)
            return contents(game)
        if describe(game, {
                Noun.WEG: texts.LOOK_NARROW_TRACK, Noun.BAUM: texts.A_CROSS_AMONG_THE_TREES,
                Noun.WIESE: texts.LOOK_HILL_MEADOWS,
                Noun.STEINKREUZ: texts.LOOK_ANCIENT_CROSS if day else texts.TOO_DARK_HERE}):
            return True
    if verb == Verb.BEWEGEN and noun == Noun.STEINKREUZ:
        return told(game, texts.CROSS_DOES_NOT_MOVE)
    if verb == Verb.FOLGEN and noun == Noun.WEG:
        return told(game, texts.SOUTHEAST_OR_NORTHWEST)
    return False


@room(27)
def potidans_hut(game, been_here):
    """Potidan heals in return for the herb which blooms in the moonlight."""
    sentence, quests, party = game.sentence, game.state.quests, game.state.party
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    herb_named = Noun.MONDSCHEINKRAUT in (noun, noun2)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            return visit_potidan(game)
        peeping = sentence.particle in (Particle.DURCH, Particle.AUS)
        if describe(game, {
                Noun.TUERE: texts.LOOK_LIGHT_DOOR,
                Noun.FENSTER: texts.LOOK_DUSTY_PLAIN if peeping else texts.LOOK_PLAIN_WINDOW,
                Noun.BLUME: texts.LOOK_POTIDANS_PLANTS, Noun.FLASCHE: texts.LOOK_POTIDANS_BOTTLES}):
            return True
    if sentence.direction and quests.herb_quest == ASKED:
        quests.herb_quest = ACCEPTED
    state = quests.herb_quest
    offers_help = verb == Verb.BIETEN and sentence.verb2 == Verb.HELFEN
    if offers_help or (verb == Verb.FRAGEN and Noun.AUFTRAG in (noun, noun2)):
        if state < ASKED:
            quests.herb_quest = ASKED
            return told(game, texts.POTIDAN_NEEDS_THE_HERB)
        return told(game, texts.POTIDAN_REPEATS_HIS_TERMS if state == ASKED else texts.NO_OTHER_TASK)
    if verb == Verb.GEBEN:
        return hand_over_the_herb(game) if herb_named else told(game, texts.ONLY_THE_HERB)
    if verb == Verb.BITTEN and (sentence.verb2 == Verb.HELFEN or Noun.HEILUNG in (noun, noun2)):
        if state < ASKED:
            quests.herb_quest = ASKED
            game.tell(texts.HEALING_HAS_ITS_PRICE)
            return told(game, texts.POTIDAN_NEEDS_THE_HERB)
        if state in (ASKED, ACCEPTED):
            return told(game, texts.POTIDAN_REPEATS_HIS_TERMS if state == ASKED else texts.BRING_ME_THE_HERB)
        return heal_our_wounds(game)
    if verb == Verb.GRUESSEN:
        if sentence.answer == 1:
            if state == ASKED:
                return told(game, texts.I_JUDGED_YOU_RIGHT)
            if state == ACCEPTED:
                return hand_over_the_herb(game)
            if state == DELIVERED:
                return heal_our_wounds(game)
        if sentence.answer == 2:
            return shown_out(game, POTIDANS_PLAIN, texts.COME_BACK_SOME_TIME)
    if verb == Verb.ANNEHMEN:
        if state == ASKED:
            return told(game, texts.I_JUDGED_YOU_RIGHT)
        if state == DELIVERED:
            return heal_our_wounds(game)
    if verb == Verb.ZEIGEN and herb_named:
        if things.is_at(game, HERB, Place.CARRIED):
            return told(game, texts.GIVE_IT_AND_GET_GERFS)
        handling.say_not_carried(game, game.data.things[HERB], game.state.things[HERB])
        return True
    if verb == Verb.NEHMEN:
        return told(game, texts.NOT_STEALING_FROM_POTIDAN)
    return False


def visit_potidan(game):
    party, quests = game.state.party, game.state.quests
    if party.infection:
        party.infection = 0
        game.tell(texts.MYGRA_HEALS_THE_POISON)
        health.heal(game, 3, Hero.BOTH)
    game.tell(texts.INSIDE_THE_HUT)
    if quests.herb_quest == UNKNOWN:
        quests.herb_quest = GREETED
        game.tell(texts.WELCOME_WANDERER)
    if quests.herb_quest == ACCEPTED:
        game.tell(texts.THERE_YOU_ARE_AGAIN)
    if quests.herb_quest == DELIVERED:
        game.tell(texts.NICE_TO_SEE_YOU)
    if quests.herb_quest == NO_LONGER_HEALING:
        return shown_out(game, POTIDANS_PLAIN, texts.SORRY_MY_FRIENDS)
    return contents(game)


def heal_our_wounds(game):
    party = game.state.party
    party.hp_1, party.hp_2 = party.hp_max_1, party.hp_max_2
    game.state.quests.herb_quest += 1
    return shown_out(game, POTIDANS_PLAIN, texts.POTIDAN_HEALS_US)


def hand_over_the_herb(game):
    party, quests = game.state.party, game.state.quests
    if things.is_at(game, HERB, Place.CARRIED):
        things.move(game, HERB, Place.IN_HANDS_OF + Person.POTIDAN, Place.CARRIED)
        add_gerfs(game, HERB_REWARD)
        party.reputation += 2
        quests.herb_quest = DELIVERED
        return told(game, texts.I_GIVE_POTIDAN_THE_HERB)
    if quests.herb_quest != DELIVERED:
        quests.herb_quest = ACCEPTED
    return told(game, texts.NO_CHEATING)


@room(28)
def herb_valley(game, been_here):
    """A valley in the mountains; the herb shows itself at night only."""
    sentence, quests, state = game.sentence, game.state.quests, game.state
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    herb_hidden = day or quests.herb_picked
    passage = texts.PASSAGE_IN_THE_WEST if day else texts.PASSAGE_LOST_IN_THE_DARK
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_MOUNTAIN_VALLEY)
            game.tell(passage)
            return contents(game)
        if describe(game, {
                Noun.FELSEN: texts.LOOK_VALLEY_WALLS, Noun.BERGE: texts.LOOK_VALLEY_WALLS, Noun.DURCHGANG: passage,
                Noun.GRAS: texts.LUSH_GRASS,
                Noun.MONDSCHEINKRAUT: texts.HERB_NOT_TO_BE_FOUND if herb_hidden else texts.HERB_UNFOLDS}):
            return True
    mountain = noun in (Noun.DURCHGANG, Noun.BERGE, Noun.FELSEN)
    leaving = (verb in (Verb.GEHEN, Verb.KLETTERN) and mountain) or (verb == Verb.VERLASSEN and noun == Noun.TAL)
    if leaving or sentence.direction == Direction.WEST:
        if not day:
            return told(game, texts.WOULD_GET_LOST)
        return shown_out(game, MOUNTAIN_PATH, texts.CLIMB_THE_PASSAGE)
    if verb in (Verb.NEHMEN, Verb.SUCHEN) and noun == Noun.MONDSCHEINKRAUT:
        if herb_hidden:
            return told(game, texts.HERB_NOT_TO_BE_FOUND)
        if state.persons[Person.SKELETT].hp:
            return told(game, texts.THE_SKELETON_STOPS_US)
        quests.herb_picked = 1
        things.move(game, HERB, Place.CARRIED, state.room)
        game.tell(texts.HERB_UNFOLDS)
        return told(game, texts.I_PULL_UP_THE_HERB)
    return False


# ---- the way down to the lake -----------------------------------------------------------------

@room(29)
def fork_in_the_path(game, been_here):
    """Before the bridge; serpentines lead down."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.ON_THE_BROAD_PATH_BY_DAY if day else texts.ON_THE_BROAD_PATH_BY_NIGHT)
            return contents(game)
        if describe(game, {
                Noun.BRUECKE: texts.LOOK_THE_BRIDGE_IN_THE_WEST, Noun.HUEGEL: texts.LOOK_FAINT_HILLS,
                Noun.TAL: texts.LOOK_DEEP_VALLEY, Noun.WALD: texts.LOOK_PINE_FOREST,
                Noun.DICKICHT: texts.LOOK_UNDERGROWTH, Noun.BERGE: texts.LOOK_STEEP_DROP,
                Noun.SERPENTINE: texts.LOOK_SERPENTINES, Noun.BAUM: texts.LOOK_SLENDER_TREES,
                Noun.WEG: texts.LOOK_WINDING_PATH}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.I_NEED_MORE_DETAILS)
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.SERPENTINE: Direction.SUEDOST})
    if sentence.direction == Direction.RUNTER:
        sentence.direction = Direction.SUEDOST
    if sentence.direction == Direction.SUEDOST:
        if not day:
            return told(game, texts.NOT_RUNNING_DOWN_AT_NIGHT)
        game.tell(texts.DOWN_THE_SERPENTINES)
    elif sentence.direction == Direction.WEST:
        return shown_out(game, BRIDGE_FAR_SIDE, texts.WE_SNEAK_ACROSS_THE_BRIDGE)
    return False


@room(30)
def forest_edge(game, been_here):
    """A broad gravel path along the pine forest."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not quests.gravel_road_described:
                quests.gravel_road_described = 1
                game.tell(texts.PATH_TOWARDS_THE_EAST)
                game.tell(texts.I_THINK_SO, companion(game))
                game.tell(texts.DENSE_FOREST_BESIDE_US)
                game.tell(texts.HOW_FLAT_IT_IS, companion(game))
            else:
                game.tell(texts.DENSE_FOREST_BESIDE_US)
            return contents(game)
        forest = texts.FOREST_IS_DARK if sentence.particle == Particle.IN else texts.LOOK_PINE_FOREST
        if describe(game, {
                Noun.WEG: texts.LOOK_ROAD, Noun.WALD: forest, Noun.DICKICHT: texts.LOOK_UNDERGROWTH,
                Noun.BRUECKE: texts.BRIDGE_OUT_OF_SIGHT, Noun.WIESE: texts.LOOK_JUICY_MEADOW}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.WEST_OR_EAST)
    if verb == Verb.GEHEN:
        if sentence.particle == Particle.ZURUECK:
            sentence.direction = Direction.WEST
        if noun == Noun.WALD:
            return told(game, texts.UNDERGROWTH_TOO_DENSE)
    if verb == Verb.KLETTERN and noun == Noun.BAUM:
        return climb_tree(game)
    return False


@room(31)
def serpentines(game, been_here):
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.NARROW_SERPENTINE_PATH)
            if not been_here:
                game.tell(texts.LOOK_THE_VILLAGE_BELOW)
            return contents(game)
        if describe(game, {
                Noun.WEG: texts.LOOK_PATH_TO_THE_VILLAGE, Noun.WALD: texts.LOOK_PINE_FOREST,
                Noun.DICKICHT: texts.LOOK_UNDERGROWTH, Noun.TAL: texts.LOOK_LAKE_BELOW,
                Noun.BERGE: texts.STILL_STEEP, Noun.SEE: texts.LOOK_DEEP_BLUE_LAKE,
                Noun.DORF: texts.LOOK_TINY_VILLAGE}):
            return True
    sentence.direction = {Direction.HOCH: Direction.NORDWEST,
                          Direction.RUNTER: Direction.SUEDOST}.get(sentence.direction, sentence.direction)
    if sentence.direction == Direction.NORDWEST:
        game.tell(texts.UP_THE_SERPENTINES)
    elif sentence.direction == Direction.SUEDOST:
        game.tell(texts.DOWN_THE_SERPENTINES)
    return False


# ---- the fishing village ----------------------------------------------------------------------

@room(32)
def fishing_village(game, been_here):
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(texts.WHAT_IS_GOING_ON, companion(game))
                game.tell(texts.THE_VILLAGE_IS_DESERTED)
                return told(game, texts.IS_ANYONE_THERE, companion(game))
            game.tell(texts.IN_THE_DESERTED_VILLAGE)
            if game.state.quests.village_state == STRANGERS:
                game.tell(texts.STILL_DESERTED)
            return contents(game)
        if describe(game, {
                Noun.DORF: texts.LOOK_DESERTED_VILLAGE, Noun.TUERE: texts.DOORS_ARE_SHUT,
                Noun.HAUS: texts.LOOK_THATCHED_HUTS, Noun.NETZ: texts.LOOK_NETS_ON_FRAMES,
                Noun.WEG: texts.LOOK_MAIN_STREET, Noun.WASSER: texts.CAN_ONLY_SMELL_THE_WATER}):
            return True
    if sentence.direction == Direction.HOCH:
        sentence.direction = Direction.NORDWEST
    if sentence.direction == Direction.NORDWEST:
        game.tell(texts.UP_THE_SERPENTINES)
    return False


@room(33)
def lakeshore(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    mood = game.state.quests.village_state
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.ON_THE_SHORE if been_here else texts.DOWN_TO_THE_SHORE)
            game.tell(texts.THE_WIND_RISES)
            if mood == STRANGERS:
                game.tell(texts.STILL_DESERTED)
            return contents(game)
        if describe(game, {
                Noun.ABHANG: texts.LOOK_SANDY_SLOPE, Noun.DICKICHT: texts.LOOK_DRY_SCRUB,
                Noun.DORF: texts.LOOK_BUSY_VILLAGE if mood > MONSTER_SEEN else texts.LOOK_SILENT_VILLAGE,
                Noun.HAUS: texts.LOOK_SMALL_HUTS, Noun.SEE: texts.LOOK_CALM_LAKE,
                Noun.WASSER: texts.LOOK_COLD_WATER, Noun.BOOT: texts.LOOK_ROTTEN_BOAT}):
            return True
    if verb in (Verb.GEHEN, Verb.KLETTERN):
        if noun == Noun.DORF:
            sentence.direction = Direction.NORDOST
        elif describe(game, {Noun.ABHANG: texts.SLOPE_TOO_STEEP, Noun.WASSER: texts.NO_WET_FEET,
                             Noun.BOOT: texts.BOAT_CANNOT_BE_BOARDED}):
            return True
    return False


@room(SQUARE)
def square_by_the_lake(game, been_here):
    """With the pub and the fishing boat."""
    sentence, party, state = game.sentence, game.state.party, game.state
    verb, noun = sentence.verb, sentence.noun
    mood = state.quests.village_state
    in_boat = party.seated_on == Noun.BOOT
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            return look_round_the_square(game, been_here, in_boat)
        inside = sentence.particle in (Particle.IN, Particle.DURCH)
        window = texts.LOOK_GLASS_WINDOWS
        if inside:
            window = texts.MEN_STANDING_INSIDE if mood else texts.MEN_SITTING_INSIDE
        boat = texts.NO_BOAT_TO_BE_SEEN
        if mood >= HIRED:
            boat = texts.LOOK_TWO_BENCHES if sentence.particle == Particle.IN or in_boat else texts.LOOK_LITTLE_BOAT
        if describe(game, {
                Noun.KNEIPE: texts.LOOK_THE_INN, Noun.SEE: texts.LOOK_LAKE_FROM_THE_SQUARE,
                Noun.WASSER: texts.WATER_LOOKS_COLD, Noun.HAUS: texts.LOOK_HUTS_AND_INN,
                Noun.NETZ: texts.LOOK_FINE_NETS, Noun.FENSTER: window, Noun.BOOT: boat}):
            return True
    if verb in (Verb.GEHEN, Verb.KLETTERN, Verb.VERLASSEN, Verb.SPRINGEN):
        if noun == Noun.BOOT:
            return board_or_leave_the_boat(game, in_boat)
        walks_to(sentence, {Noun.KNEIPE: Direction.SUEDOST, Noun.SCHUPPEN: Direction.OST})
    if not verb and noun == Noun.RUDER and sentence.noun2:
        return row_out(game, in_boat)
    if sentence.direction == Direction.SUEDOST:
        if not by_day(game):
            return told(game, texts.PUB_DOOR_IS_LOCKED)
        if state.rooms[SQUARE].ways[Direction.SUEDOST - 1] == LOCKED_DOOR:
            return told(game, texts.NO_ROOM_FOR_ROGUES)
    return False


def look_round_the_square(game, been_here, in_boat):
    mood = game.state.quests.village_state
    if not been_here:
        game.tell(texts.ON_THE_VILLAGE_SQUARE)
        game.tell(texts.A_PUB, companion(game))
        return told(game, texts.NO_WONDER_THE_STREETS_ARE_EMPTY)
    game.tell(texts.SQUARE_BY_THE_LAKE)
    if mood == HIRED:
        game.tell(texts.THE_MEN_WATCH_US if signed(game.roll()) < 0 else texts.PHADRAIG_WATCHES_FROM_THE_SHED)
        if not in_boat:
            game.tell(texts.A_FISHING_BOAT)
    elif mood == STRANGERS:
        game.tell(texts.STILL_DESERTED)
    else:
        game.tell(texts.FISHERMEN_WHISPER if mood == MONSTER_SEEN else texts.MEN_WAVE_AT_US)
    return contents(game)


def board_or_leave_the_boat(game, in_boat):
    sentence, party = game.sentence, game.state.party
    mood = game.state.quests.village_state
    if sentence.particle == Particle.AUS or sentence.verb == Verb.VERLASSEN:
        if mood < HIRED:
            game.tell(texts.NO_BOAT_TO_BE_SEEN)
        else:
            game.tell(texts.BACK_ON_LAND if in_boat else texts.ALREADY_OUTSIDE)
        party.seated_on = 0
        return True
    if in_boat:
        return told(game, texts.ALREADY_IN_THE_BOAT)
    if mood >= HIRED:
        party.seated_on = Noun.BOOT
        return told(game, texts.WE_BOARD_THE_BOAT)
    return told(game, texts.NO_BOAT_TO_BE_SEEN)


def row_out(game, in_boat):
    if not in_boat:
        return told(game, texts.CANNOT_ROW_FROM_HERE)
    if not things.is_at(game, OARS, Place.CARRIED):
        return told(game, texts.NOTHING_TO_ROW_WITH)
    game.tell(texts.I_ROW_HARD if smirga_leads(game) else texts.I_ROW_AS_WELL_AS_I_CAN)
    daily.usher_out(game, BOAT, texts.OUR_BOAT_ROCKS)
    return told(game, texts.NOW_I_AM_CURIOUS, companion(game))


# ---- the pub "Zur singenden Barbe" ------------------------------------------------------------

@room(TAVERN)
def tavern(game, been_here):
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    mood = quests.village_state
    preposition = sentence.particle
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            return look_round_the_pub(game, been_here)
        door = {Direction.NORD: texts.LOOK_PRIVATE_DOOR,
                Direction.NORDOST: texts.LOOK_GLAZED_DOOR}.get(sentence.direction, texts.WHICH_PUB_DOOR)
        if describe(game, {
                Noun.BERTA: texts.LOOK_BERTA, Noun.TRESEN: texts.LOOK_COUNTER,
                Noun.TISCH: texts.LOOK_SCRATCHED_TABLES, Noun.STUHL: texts.LOOK_WORN_SEATS,
                Noun.FISCHER: texts.MEN_EYE_US, Noun.MANN: texts.MEN_EYE_US, Noun.BIER: texts.LOOK_BEER,
                Noun.TUERE: door}):
            return True
    if verb == Verb.OEFFNEN and noun == Noun.TUERE:
        if not sentence.direction and not noun2:
            return told(game, texts.WHICH_PUB_DOOR)
        if sentence.direction == Direction.NORD:
            return told(game, texts.LOOK_PRIVATE_DOOR)
    if verb == Verb.TRINKEN and noun == Noun.BIER:
        return told(game, texts.NO_BEER_LEFT)
    if verb == Verb.BESTELLEN and Noun.BIER in (noun, noun2):
        if noun2 in (Noun.MANN, Noun.FISCHER, Noun.ALLES):
            verb, noun, preposition = Verb.GEBEN, Noun.RUNDE, Particle.AUS
        elif quests.beers_drunk < BEER_LIMIT:
            quests.beers_drunk += 1
            party.water_smirga = party.water_aszhanti = FULL_FLASK
            return told(game, texts.TWO_MORE_BEERS)
        else:
            return told(game, texts.ENOUGH_BEER)
    buying_a_round = verb == Verb.GEBEN and {Noun.RUNDE, Noun.BIER} & {noun, noun2}
    if buying_a_round and (preposition == Particle.AUS or sentence.particle2 == Particle.AUS):
        if party.gerfs < ROUND_PRICE:
            return told(game, texts.NOT_ENOUGH_FOR_A_ROUND)
        party.gerfs -= ROUND_PRICE
        game.tell(texts.BERTA_POURS_A_ROUND)
        return meet_phadraig(game)
    if verb == Verb.BIETEN and sentence.verb2 == Verb.HELFEN and mood == STRANGERS:
        return meet_phadraig(game)
    if verb == Verb.FRAGEN and {Noun.AUFTRAG, Noun.WESEN} & {noun, noun2}:
        if mood == STRANGERS:
            return meet_phadraig(game)
        if mood in (HIRED, MONSTER_SEEN):
            return told(game, texts.YOU_AGAIN)
        if mood in (MONSTER_NETTED, MONSTER_BROUGHT):
            return told(game, texts.THE_MEN_LAUGH)
    agreeing = (verb == Verb.GRUESSEN and sentence.answer == 1) or verb == Verb.ANNEHMEN
    if agreeing and mood == PHADRAIG_ASKED:
        return strike_the_deal(game)
    if verb == Verb.BEZAHLEN:
        return pay_for_the_beer(game)
    if verb == Verb.HORCHEN:
        return told(game, texts.CANNOT_UNDERSTAND_MEN if mood else texts.MEN_TALK_ABOUT_TUATARA)
    if verb == Verb.GEBEN and Noun.GELD in (noun, noun2):
        owed, offered = quests.beers_drunk, signed(sentence.number)
        if not offered:
            return told(game, texts.NOT_ALL_OUR_MONEY)
        if offered > owed and party.gerfs > owed:
            party.gerfs -= offered
            return told(game, texts.BERTA_BLUSHES)
        if offered <= owed:
            return pay_for_the_beer(game)
    if verb == Verb.VERLASSEN or sentence.direction == Direction.NORDWEST:
        if quests.beers_drunk:
            return told(game, texts.PAY_YOUR_BEER_FIRST, quests.beers_drunk)
        if mood == PHADRAIG_ASKED:
            game.tell(texts.I_KNEW_YOU_WERE_BOASTERS)
        sentence.direction = Direction.NORDWEST
        if mood == STRANGERS:
            game.tell(texts.WE_LEAVE_THE_PUB)
    if sentence.direction == Direction.NORD:
        return told(game, texts.YOU_CANNOT_GO_IN_THERE)
    return False


def look_round_the_pub(game, been_here):
    """The first time Berta pours two beers right away."""
    party, quests = game.state.party, game.state.quests
    if not been_here:
        quests.beers_drunk = 1
        party.water_smirga = party.water_aszhanti = FULL_FLASK
        game.tell(texts.WE_ENTER_THE_PUB)
        game.tell(texts.TWO_BEERS_PLEASE, companion(game))
        game.tell(texts.BERTA_FILLS_TWO_GLASSES)
        game.tell(texts.CHEERS, companion(game))
        game.tell(texts.I_LOOK_AROUND_THE_PUB)
        return told(game, texts.FISHERMENS_PUB)
    game.tell(texts.AT_THE_COUNTER)
    game.tell(texts.FISHERMENS_PUB)
    if quests.village_state == STRANGERS:
        game.tell(texts.MEN_AT_A_TABLE)
    elif quests.village_state == PHADRAIG_ASKED:
        game.tell(texts.MEN_GATHER_ROUND)
    return contents(game)


def pay_for_the_beer(game):
    """One beer is one Gerf; whoever cannot pay is thrown out for good."""
    party, quests = game.state.party, game.state.quests
    if not quests.beers_drunk:
        return told(game, texts.BEER_ALREADY_PAID)
    if party.gerfs < quests.beers_drunk:
        quests.beers_drunk = 0
        health.wound(game, 2, Hero.BOTH)
        party.strength_smirga -= 1
        party.strength_aszhanti -= 1
        set_ways(game, DOORS_OF_THE_INN, LOCKED_DOOR)
        return shown_out(game, SQUARE, texts.THROWN_OUT_OF_THE_INN)
    party.gerfs -= quests.beers_drunk
    quests.beers_drunk = 0
    if by_day(game):
        return told(game, texts.BERTA_POCKETS_THE_MONEY)
    return shown_out(game, SQUARE, texts.BERTA_THANKS_US)


def meet_phadraig(game):
    game.state.persons[Person.PHADRAIG].room = TAVERN
    game.state.quests.village_state = PHADRAIG_ASKED
    game.tell(texts.WHO_ARE_YOU, leader_name(game), companion(game))
    game.tell(texts.I_AM_PHADRAIG)
    return told(game, texts.IF_YOU_PAY_ENOUGH, companion(game))


def strike_the_deal(game):
    quests = game.state.quests
    quests.beers_drunk = 0
    quests.village_state = HIRED
    set_ways(game, DOORS_OF_THE_SHED, OPEN_DOOR)
    game.state.persons[Person.PHADRAIG].room = SHED
    things.move(game, FISHING_GEAR, Place.CARRIED, Place.IN_HANDS_OF + Person.PHADRAIG)
    return shown_out(game, SHED, texts.DO_YOU_KNOW_WHAT_YOU_TAKE_ON)


# ---- the lake ---------------------------------------------------------------------------------

def rowing(sentence):
    """"rudere" is no verb of the game but a word for the oar."""
    return not sentence.verb and sentence.noun == Noun.RUDER


def heading_home(sentence):
    return sentence.particle == Particle.ZURUECK or sentence.noun2 in (Noun.DORF, Noun.UFER)


def look_ahead(game):
    """After rowing one looks around in the new place."""
    sentence = game.sentence
    sentence.verb, sentence.noun, sentence.word_count = Verb.SCHAUEN, 0, 1


def staying_in_the_boat(game):
    sentence = game.sentence
    if sentence.verb in (Verb.VERLASSEN, Verb.SPRINGEN) and sentence.noun in (Noun.BOOT, Noun.WASSER):
        return told(game, texts.NOT_JUMPING_INTO_THE_WATER)
    return False


def look_at_the_lake(game):
    """The view from the two nearer places."""
    sentence = game.sentence
    if sentence.verb != Verb.SCHAUEN:
        return False
    if looking_around(sentence):
        game.tell(texts.OUT_ON_THE_LAKE)
        if game.state.quests.village_state == MONSTER_BROUGHT:
            game.tell(texts.THE_TUATARA_STAYS_CLOSE)
        return contents(game)
    return describe(game, {Noun.WASSER: texts.LOOK_CLEAR_WATER, Noun.BOOT: texts.LOOK_TWO_BENCHES})


@room(SHED)
def boat_shed(game, been_here):
    """Boat shed of the fishermen."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_BOAT_SHED)
            if signed(game.roll()) < 0:
                game.tell(texts.A_MAN_SHAKES_OUR_HANDS)
            return contents(game)
        if noun == Noun.DORF:
            return told(game, texts.THE_SQUARE_IS_WEST, companion(game))
        if describe(game, {
                Noun.SCHUPPEN: texts.LOOK_PLANK_SHED, Noun.BOOT: texts.BOAT_WAS_CARRIED_AWAY,
                Noun.SEE: texts.LOOK_FAR_LAKE, Noun.TUERE: texts.LOOK_DOUBLE_DOOR,
                Noun.SCHRANK: texts.LOOK_ROTTEN_CUPBOARD}):
            return True
    if verb == Verb.SCHLIESSEN and noun in (Noun.TUERE, Noun.SCHRANK):
        return told(game, texts.LET_IT_BE)
    if verb in (Verb.GEHEN, Verb.SPRINGEN) and noun in (Noun.SEE, Noun.DORF, Noun.BOOT):
        sentence.direction = Direction.WEST
    if verb == Verb.VERLASSEN and noun == Noun.SCHUPPEN:
        sentence.direction = Direction.WEST
    return False


@room(BOAT)
def lake_boat(game, been_here):
    """Near the shore."""
    if look_at_the_lake(game):
        return True
    if not rowing(game.sentence):
        return staying_in_the_boat(game)
    home = heading_home(game.sentence)
    look_ahead(game)
    if home and not game.state.quests.boat_sailed_back:
        return come_back_to_the_village(game)
    daily.usher_out(game, MIDDLE_OF_THE_LAKE, texts.I_ROW_OUT)
    from . import run                   # the routines are registered by the package
    return run(game)


def come_back_to_the_village(game):
    """The end of the hunt, with or without the monster."""
    party, quests = game.state.party, game.state.quests
    mood = quests.village_state
    party.seated_on = 0
    quests.boat_sailed_back = 1
    things.move(game, BOAT_ON_THE_SHORE, SHED, SQUARE)
    game.state.persons[Person.PHADRAIG].room = TAVERN
    daily.usher_out(game, SQUARE, None)
    if mood in (MONSTER_NETTED, MONSTER_BROUGHT):
        party.reputation += 1 if mood == MONSTER_NETTED else 2
        add_gerfs(game, CATCH_REWARD)
        party.food = FULL_MEAL
        party.water_smirga = party.water_aszhanti = FULL_FLASK
        sleep_at_the_village(game)
    else:
        game.state.clock.daytime = EVENING
    set_ways(game, DOORS_OF_THE_SHED, LOCKED_DOOR)
    greetings = {HIRED: texts.THE_BEAST_IS_HIDING, MONSTER_SEEN: texts.I_KNEW_YOU_WOULD_FAIL,
                 MONSTER_NETTED: texts.MEN_RUN_TO_MEET_US}
    return told(game, greetings.get(mood, texts.MEN_SEE_THE_TUATARA))


def sleep_at_the_village(game):
    party, clock = game.state.party, game.state.clock
    resting.interrupted(game, combat.resolve)
    clock.daytime = resting.DAWN
    waited = (clock.turn - party.last_rest_turn) % resting.TURN_RANGE
    health.heal(game, waited // resting.TURNS_PER_HIT_POINT, Hero.BOTH)
    party.last_rest_turn = clock.turn


@room(MIDDLE_OF_THE_LAKE)
def lake_middle(game, been_here):
    if look_at_the_lake(game):
        return True
    if not rowing(game.sentence):
        return staying_in_the_boat(game)
    home = heading_home(game.sentence)
    look_ahead(game)
    if home:
        daily.usher_out(game, BOAT, texts.I_ROW_TO_THE_SHORE)
        return lake_boat(game, been_here)
    daily.usher_out(game, FAR_OUT, None)
    quests = game.state.quests
    if quests.village_state == HIRED:
        quests.village_state = MONSTER_SEEN
        game.tell(texts.I_ROW_OUT)
        return told(game, texts.SOMETHING_BESIDE_THE_BOAT)
    game.tell(texts.I_ROW_OUT)
    return lake_far(game, been_here)


@room(FAR_OUT)
def lake_far(game, been_here):
    """Where the Tuatara lives."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    mood = game.state.quests.village_state

    def by_mood(netted, brought, otherwise):
        return {MONSTER_NETTED: netted, MONSTER_BROUGHT: brought}.get(mood, otherwise)

    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.OUT_ON_THE_LAKE)
            return contents(game)
        if describe(game, {
                Noun.WASSER: by_mood(texts.WATER_IS_CALM, texts.TUATARA_PLAYS_BESIDE_US,
                                     texts.TUATARA_STARES_FROM_THE_WATER),
                Noun.TUATARA: by_mood(texts.CANNOT_SEE_HIM, texts.HE_SWIMS_NEARBY, texts.HE_STARES_AT_US),
                Noun.BOOT: texts.LOOK_TWO_BENCHES}):
            return True
    if verb in (Verb.NEHMEN, Verb.WERFEN) and {noun, sentence.noun2} == {Noun.NETZ, Noun.TUATARA}:
        return net_the_tuatara(game)
    if rowing(sentence):
        home = heading_home(sentence)
        look_ahead(game)
        if not home:
            return told(game, texts.NOT_ROWING_ANY_FURTHER)
        daily.usher_out(game, MIDDLE_OF_THE_LAKE, texts.I_ROW_TO_THE_SHORE)
        return lake_middle(game, been_here)
    return staying_in_the_boat(game)


def net_the_tuatara(game):
    if not things.is_at(game, NET, Place.CARRIED):
        handling.say_not_carried(game, game.data.things[NET], game.state.things[NET])
        return True
    if game.state.quests.village_state == MONSTER_NETTED:
        return told(game, texts.TUATARA_BODY_IS_GONE)
    things.move(game, NET, Place.OFFSTAGE, Place.CARRIED)
    return told(game, texts.I_NET_THE_TUATARA)
