"""Sleeping and waiting. Whoever rests may be attacked on the way; `attack(game)` then runs that
fight round.
"""
from . import grammar, texts, things
from .handling import nominative, thing_of
from .health import heal
from .ids import Hero, Noun, Person, Place, Room
from .interpret import Action
from .meals import FULL_FLASK, FULL_MEAL
from .overview import NIGHT

# values of `Clock.daytime`; it moves on with the next turn
DAWN, DUSK, NOON = 255, 127, 60
# what a rest until a time of day does: daytime after it, what is said
RESTS = {Action.REST_UNTIL_DAY: (DAWN, texts.WAITING_UNTIL_DAY),
         Action.REST_UNTIL_NIGHT: (DUSK, texts.WAITING_UNTIL_NIGHT),
         Action.REST_UNTIL_NOON: (NOON, texts.WAITING_UNTIL_NOON)}
TIRING_NAP, TIRING_WAIT = 15, 5         # lost food and water
NAP_HEALS_AGAIN_AFTER = 70              # turns
TURNS_PER_HIT_POINT = 10                # without sleep
TURN_RANGE = 0x10000                    # turns are counted in a word
INN_HEALS = 5
MAN_IS_ASKED_WHEN_GONE = 0x11           # second word of "warte, bis der Mann weg ist"

# rooms where one cannot sleep
NO_BED = {
    Room.VOR_DER_BRUECKE: texts.DO_NOT_TRUST_TROLL, Room.VOR_EINER_HOEHLE_64: texts.SLEEP_INSIDE_CAVE,
    Room.GULTIBAS_LADEN: texts.GULTIBA_SENDS_US_OUT, Room.DIE_MAGIERGILDE: texts.NO_SLEEP_IN_GUILD,
    Room.RELIEH_TEMPEL: texts.HEALERS_WAKE_US, Room.IN_DER_SCHMIEDE: texts.NO_SLEEP_IN_TRAINING,
    Room.GULTIBAS_WOHNUNG: texts.GULTIBA_WOULD_MIND,
    **dict.fromkeys((Room.AUF_DEM_DORFPLATZ, Room.ASZHANTIS_ELTERNHAUS, Room.SMIRGAS_ELTERNHAUS,
                     Room.HUEHNERSTALL, Room.SPEISEKAMMER), texts.WALK_HOME_INSTEAD)}


def ambush(game):
    """A hostile character whose route leads here may come and attack."""
    state = game.state
    for person, now in zip(game.data.persons, state.persons):
        if not now.hostile or not now.hp or now.room == Place.OFFSTAGE:
            continue
        for _, stop in person.route:
            if stop == state.room and game.d6() > 3:
                now.room = state.room
                state.party.fight = 1
                article = "eine" if person.gender == grammar.FEMININE else "ein"
                return game.tell(texts.SUDDEN_ATTACK, article, person.name)


def interrupted(game, attack):
    ambush(game)
    if game.state.party.fight:
        attack(game)


def rest(game, action, attack):
    """"warte bis zum Mittag", "bis es Tag wird", "bis es Nacht wird"."""
    party, clock = game.state.party, game.state.clock
    interrupted(game, attack)
    clock.daytime, said = RESTS[action]
    tiring = TIRING_WAIT
    if action != Action.REST_UNTIL_NOON:
        tiring = TIRING_NAP
        if action == Action.REST_UNTIL_DAY:
            due = party.slept_at_turn != 0
            party.slept_at_turn = clock.turn
        else:
            due = (clock.turn - NAP_HEALS_AGAIN_AFTER) % TURN_RANGE >= party.napped_at_turn
            party.napped_at_turn = clock.turn
        if due:
            heal(game, 1, Hero.BOTH)
    party.food -= tiring
    party.water_smirga -= tiring
    party.water_aszhanti -= tiring
    game.tell(said)


def why_not_sleep(game):
    """Number of the text if one cannot sleep here, else None. Some places are deadly."""
    state = game.state
    room, party = state.room, state.party
    if state.clock.daytime < NIGHT and room != Room.SCARBLOOM_INN:
        return texts.RINGS_UNDER_EYES
    if room in NO_BED:
        return NO_BED[room]
    if Room.IM_WALD_50 <= room <= Room.IM_WALD_57:
        return texts.MOSS_TOO_COLD
    if (room == Room.VOR_DEM_HEXENHAUS and not party.hiding) or room == Room.IM_HEXENHAUS:
        deadly = texts.WE_FALL_ASLEEP
    elif (Room.AUF_EINEM_PLATEAU <= room <= Room.DIE_SCHATZKAMMER_DES_DRACHEN
          and state.persons[Person.TATZELWURM].hp):
        deadly = texts.RUDE_AWAKENING
    elif room == Room.IM_DRACHENHORT:
        deadly = texts.GLORIOUS_IDEA
    else:
        return None
    party.hp_1 = 0
    return deadly


def rob(game):
    """The bandit takes what we carry and our money."""
    for number in range(len(game.data.things)):
        if things.is_at(game, number, Place.CARRIED):
            things.move(game, number, Place.IN_HANDS_OF + Person.BANDIT, Place.CARRIED)
    game.state.party.gerfs = 0


def sleep(game, attack):
    """"schlafe"."""
    party, clock = game.state.party, game.state.clock
    room = game.state.room
    refusal = why_not_sleep(game)
    if refusal is not None:
        return game.tell(refusal)
    if Room.SCARBLOOM_70 <= room <= Room.GULTIBAS_WOHNUNG and room != Room.SCARBLOOM_INN:
        game.tell(texts.SLEEP_ON_THE_ROAD)
        rob(game)
    elif Room.IM_SUMPF_92 <= room <= Room.IM_SUMPF_96:
        game.tell(texts.UNCOMFORTABLE_NIGHT)
    elif room == Room.BEI_SKEEVE_62:
        game.tell(texts.SKEEVES_BED)
    elif room in (Room.FELSKLIPPE_106, Room.FELSKLIPPE_107, Room.BURGRUINE):
        game.tell(texts.WURM_MAY_BE_ACTIVE)
    elif room in (Room.ASZHANTIS_ZIMMER, Room.SMIRGAS_ZIMMER):
        game.tell(texts.SLEEP_IN_OWN_BED)
    elif room == Room.SCARBLOOM_INN:
        party.food = FULL_MEAL
        party.water_smirga = party.water_aszhanti = FULL_FLASK
        heal(game, INN_HEALS, Hero.BOTH)
    else:
        game.tell(texts.POOR_NIGHT_CAMP)
    interrupted(game, attack)
    clock.daytime = DAWN
    heal(game, (clock.turn - party.last_rest_turn) % TURN_RANGE // TURNS_PER_HIT_POINT, Hero.BOTH)
    party.last_rest_turn = clock.turn
    game.tell(texts.WE_STRETCH)


def wait_for(game):
    """"warte auf": hopefully the character comes."""
    sentence, party, state = game.sentence, game.state.party, game.state
    if sentence.noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    number = game.person_meant(sentence.noun)
    if number is None:
        thing = thing_of(game, sentence.noun)[1]
        article = "" if thing.gender == grammar.PLURAL else grammar.definite(game, thing.gender)
        ending = "en" if thing.gender == grammar.PLURAL else "t"
        return game.tell(texts.WILL_NOT_COME, article, thing.name, ending)
    person, now = game.data.persons[number], state.persons[number]
    if sentence.noun2 == MAN_IS_ASKED_WHEN_GONE:
        said = texts.DOES_NOT_LEAVE if now.room == state.room else texts.LONG_GONE
        return game.tell(said, person.name)
    if now.room == state.room:
        if now.hp:
            return game.tell(texts.ALREADY_STANDING_HERE, person.name)
        return game.tell(texts.LIES_DEAD, grammar.definite_capital(game, person.gender), person.name)
    party.food -= TIRING_WAIT
    party.water_smirga -= TIRING_WAIT
    party.water_aszhanti -= TIRING_WAIT
    if now.hp and now.room != Place.OFFSTAGE:
        for _, stop in person.route:
            if stop == state.room and game.d6() > 2:
                now.room = state.room
                return arrive(game, person, now)
    article = grammar.definite(game, person.gender) if now.hostile and person.gender != grammar.PLURAL else ""
    game.tell(texts.DOES_NOT_SHOW_UP, article, person.name)


def arrive(game, person, now):
    if now.hostile:
        game.state.party.fight = 1
        article = "eine" if person.gender == grammar.FEMININE else "ein"
        return game.tell(texts.SUDDEN_ATTACK, article, person.name)
    ending = "en" if person.gender == grammar.PLURAL else "t"
    game.tell(texts.SEE_COMING, "", person.name, ending, nominative(game, person.gender))
