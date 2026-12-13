"""The rooms: what they describe and what only works there, and what happens to whoever is in them."""
from .. import texts, things, weather
from ..ids import Direction, Noun, Person, Place, Room, Verb
from . import city, countryside, forest, hyllok, lake, mountains, road, skeeve, swamp  # noqa: F401  (they register their routines)
from .base import ROUTINES, companion, looking_around

VISITS_COUNTED = 0x0F           # the visits of a room wrap around
NEVER = 0xFFFF                  # value of a counter which is done with
VISITS_TO_THE_SHOP, VISITS_TO_THE_FLAT = 15, 5      # commands until something happens there
TOO_LATE_FOR_THE_INN = -127     # `Clock.daytime` as signed byte
BLOCKED = 6                     # kind of way: a closed door
SCARAB, CAPE, SCROLL = 182, 178, 179       # things
# the witch at her work: step -> what we see from our hiding place
WITCH_AT_WORK = {7: texts.WITCH_SITS_DOWN, 12: texts.WITCH_RISES, 13: texts.WITCH_BREWS,
                 14: texts.WITCH_AT_THE_FIREPLACE}
DOOR_OF_THE_SMITHY = ((86, 2), (85, 6))


def run(game):
    """Calls the routine of the current room and runs what happens there. True: nothing else is to
    be done about the sentence.
    """
    state, sentence = game.state, game.sentence
    number = state.room
    plain_look = looking_around(sentence)
    verb = sentence.verb
    visits = state.rooms[number].visits & VISITS_COUNTED
    direction = sentence.direction
    handled = ROUTINES[number](game, state.rooms[number].seen)
    if handled:                                 # a direction only counts if the command goes on
        sentence.direction = direction
    here = state.rooms[state.room]              # the routine may have led us elsewhere
    if handled:
        here.seen = True
    here.visits = visits + 1
    return after(game, number, verb, plain_look) or handled


def after(game, number, verb, plain_look):
    """What happens in a room after a command: patience runs out, weather and lurking dangers. True
    if this takes the place of the command.
    """
    state = game.state
    if number == Room.SCHMIEDE and not plain_look:
        lose_patience_at_the_smithy(game)
    elif number == Room.IN_DER_KNEIPE:
        closing_time_at_the_inn(game)
    elif number == Room.IN_DER_SCHMIEDE and not plain_look:
        lose_patience_in_the_smithy(game)
    elif number == Room.SCARBLOOM_INN and not plain_look:
        innkeeper_asks(game)
    elif number == Room.GULTIBAS_LADEN and gultiba_has_a_job(game):
        return True
    elif number == Room.GULTIBAS_WOHNUNG and gultiba_comes_home(game):
        return True
    elif number == Room.AUF_EINEM_PLATEAU and scarab_drains_us(game):
        return True
    if state.clock.weather_stage:
        weather.worsen(game)
    if number in (Room.IN_DER_HOEHLE_102, Room.IN_DER_HOEHLE_103) and gas_in_the_cave(game, number):
        return True
    if number == Room.VOR_DEM_HEXENHAUS and verb == Verb.WARTEN:
        return True
    if number == Room.IM_HEXENHAUS:
        return in_the_witch_house(game, number, verb)
    return False


def lose_patience_at_the_smithy(game):
    quests = game.state.quests
    before = quests.smithy_visits
    quests.smithy_visits += 1
    paid = quests.foroll_paid
    if before == 5:
        game.tell(texts.FOROLL_GROWS_IMPATIENT_PAID if paid else texts.FOROLL_GROWS_IMPATIENT)
    elif quests.smithy_visits > 10 and game.roll() > 16000:
        game.tell(texts.FOROLL_GRUMBLES_PAID if paid else texts.FOROLL_GRUMBLES)


def closing_time_at_the_inn(game):
    state, party = game.state, game.state.party
    if not TOO_LATE_FOR_THE_INN < signed_daytime(game) < 0:
        return
    state.quests.beers_drunk = 0
    party.hp_1 -= 2
    party.hp_2 -= 2
    party.strength_aszhanti -= 1
    party.strength_smirga -= 1
    state.room = Room.AM_SEEUFER_34
    game.tell(texts.THROWN_OUT_OF_THE_INN)


def signed_daytime(game):
    return (game.state.clock.daytime + 128) % 256 - 128


def lose_patience_in_the_smithy(game):
    state, quests = game.state, game.state.quests
    before = quests.nichidor_visits
    quests.nichidor_visits += 1
    helped = quests.nichidor_helped
    if before == 5:
        game.tell(texts.NICHIDOR_GROWS_IMPATIENT_HELPED if helped else texts.NICHIDOR_GROWS_IMPATIENT)
    elif quests.nichidor_visits > 10:
        state.room = Room.SCARBLOOM_85
        game.tell(texts.NICHIDOR_THROWS_US_OUT_HELPED if helped else texts.NICHIDOR_THROWS_US_OUT)
        quests.nichidor_visits = 0
        for room, way in DOOR_OF_THE_SMITHY:
            state.rooms[room].ways[way] = BLOCKED


def innkeeper_asks(game):
    quests = game.state.quests
    before = quests.innkeeper_visits
    quests.innkeeper_visits += 1
    known = quests.innkeeper_room_known
    if before == 3:
        game.tell(texts.INNKEEPER_ASKS_GUEST if known else texts.INNKEEPER_ASKS)
    elif quests.innkeeper_visits > 6 and game.d20() > 10:
        game.tell(texts.INNKEEPER_ASKS_GUEST_AGAIN if known else texts.INNKEEPER_ASKS_AGAIN)


def gultiba_has_a_job(game):
    quests = game.state.quests
    if quests.gultiba_shop_visits == NEVER:
        return False
    quests.gultiba_shop_visits += 1
    if quests.gultiba_shop_visits != VISITS_TO_THE_SHOP + 1:
        return False
    quests.gultiba_shop_visits = NEVER
    quests.gultiba_quest = 1
    game.tell(texts.GULTIBA_OFFERS_A_JOB)
    return True


def gultiba_comes_home(game):
    quests = game.state.quests
    if quests.gultiba_timer == NEVER:
        return False
    quests.gultiba_timer += 1
    if quests.gultiba_timer != VISITS_TO_THE_FLAT + 1:
        return False
    quests.awaiting_answer = 1
    quests.gultiba_timer = 0
    game.tell(texts.GULTIBA_CATCHES_US, companion(game))
    return True


def scarab_drains_us(game):
    party = game.state.party
    if not (-108 < signed_daytime(game) < 20 and things.is_at(game, SCARAB, Place.CARRIED)):
        return False
    things.move(game, SCARAB, Place.LOST, Place.CARRIED)
    party.hp_2 -= 1
    party.hp_1 -= 2
    game.tell(texts.SCARAB_DRAINS_US)
    return True


def gas_in_the_cave(game, number):
    state, party, quests = game.state, game.state.party, game.state.quests
    if quests.tatzelwurm_slain:
        return False
    if not things.is_at(game, SCARAB, Place.CARRIED):
        party.hp_2 = 0
        game.tell(texts.GAS_KILLS_SMIRGA)
        return True
    if number == Room.IN_DER_HOEHLE_102 and game.roll() >= 7000:
        return False
    if quests.mygra_quest == 2:
        game.tell(texts.SMELL_STUNS_US)
    elif not quests.first_gas_felt:
        quests.first_gas_felt = 1
        game.tell(texts.FIRST_WHIFF_OF_GAS)
        return True
    else:
        party.hp_1 = 0
        game.tell(texts.GAS_KILLS_ASZHANTI)
        return True
    return False


def in_the_witch_house(game, number, verb):
    """The witch comes and goes; whoever stays without hiding does not leave."""
    state, party, quests = game.state, game.state.party, game.state.quests
    sentence = game.sentence
    witch = state.persons[Person.SABRINA]

    def caught(*said):
        party.hp_1 = 0
        for text in said:
            game.tell(text)

    if witch.room == number and (quests.witch_door_open or not party.cloak_worn):
        caught(texts.WITCH_SEES_US, texts.WITCH_KILLS_US)
        return True
    quests.witch_fireplace_timer += 1
    step = quests.witch_fireplace_timer
    if step in (5, 20):
        game.tell(texts.STEPS_OUTSIDE)
    if step in (6, 22):
        game.tell(texts.THE_WITCH_ENTERS)
        witch.room = Room.IM_HEXENHAUS
        leaving = sentence.direction == Direction.SUED or (verb == Verb.GEHEN and sentence.noun == Noun.TUERE)
        if not party.cloak_worn or quests.witch_door_open:
            if leaving:
                game.tell(texts.SHE_BLOCKS_THE_DOOR)
            if party.cloak_worn:
                game.tell(texts.SHE_NOTICES_THE_OPEN_DOOR)
            caught(texts.WITCH_KILLS_US)
            return True
        game.tell(texts.SHE_DOES_NOT_SEE_US)
    if step in WITCH_AT_WORK:
        game.tell(WITCH_AT_WORK[step])
    if step == 15:
        witch.room = Place.OFFSTAGE
        things.move(game, SCROLL, number, Place.IN_HANDS_OF + Person.SABRINA)
        things.move(game, CLOAK, Place.OFFSTAGE, Place.CARRIED)
        party.cloak_worn = 0
        game.tell(texts.THE_WITCH_LEAVES)
    return verb == Verb.WARTEN
