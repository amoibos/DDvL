"""Skeeve's estate and the den of the cave troll (rooms 60 to 65)."""
from .. import combat, daily, handling, resting, texts, things
from ..ids import Direction, Noun, Particle, Person, Place, Room, Verb
from .base import add_gerfs, companion, contents, describe, looking_around, room, walks_to
from .forest import fence_remark

NIGHT = 128                     # `Clock.daytime` from which it is dark
CAPE, SCROLL, SCARAB, SIGIL = 178, 179, 182, 183        # things
TORCH, BURNING = 5, 0x1A
SKEEVE_HOLDS = Place.IN_HANDS_OF + Person.SKEEVE
STASH = 50                      # Gerfs in the dresser
REWARD = 100                    # Gerfs for the scroll
FULL_MEAL, FULL_FLASK = 150, 100
# `Quests.skeeve_state`
NOT_HIRED, ASKED, HIRED, PAID = 0, 1, 2, 3
# `Quests.skeeve_visitor`
MONEY_TAKEN, EXPECTED = 1, 2
LOCKED = 7                      # kind of way
DOORS_OF_THE_ESTATE = ((Room.IM_GARTEN, Direction.WEST), (Room.IM_WALD_53, Direction.OST))
UFF = "Uff!"


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def smirga_leads(game):
    return game.state.party.leader == Noun.SMIRGA


def signed(value):
    return (value + 0x8000) % 0x10000 - 0x8000


def shown_out(game, place, said):
    daily.usher_out(game, place, said)
    return True


def lock_the_estate(game):
    for place, way in DOORS_OF_THE_ESTATE:
        game.state.rooms[place].ways[way - 1] = LOCKED


def halve_our_gold(game):
    """What Skeeve does to those who steal from him."""
    party = game.state.party
    party.gerfs = int(signed(party.gerfs) / 2)
    party.gold_halved = 1


# ---- garden -----------------------------------------------------------------------------------

@room(60)
def garden(game, been_here):
    """Herbs and a fence, and whoever sleeps here gets a visitor."""
    sentence, party = game.sentence, game.state.party
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)

    def herbs():
        if not day:
            return texts.TOO_DARK_FOR_HERBS
        if smirga_leads(game) or party.magic_level <= 3:
            return texts.LOOK_AT_THE_BEDS
        return texts.RECOGNIZE_A_HEALING_HERB

    if verb in (Verb.SCHAUEN, Verb.SUCHEN):
        if sentence.word_count == 1:
            game.tell(texts.NARROW_PATH_THROUGH_GARDEN)
            return contents(game)
        if noun in (Noun.BEET, Noun.KRAEUTER):
            return told(game, herbs())
        if describe(game, {
                Noun.TUERE: texts.LOOK_FRONT_DOOR, Noun.HAUS: texts.LOOK_LITTLE_HOUSE,
                Noun.BODEN: texts.NOTHING_BUT_THE_PATH, Noun.WEG: texts.NOTHING_BUT_THE_PATH,
                Noun.RAUCH: texts.SMOKE_FROM_THE_CHIMNEY, Noun.KAMIN: texts.SMOKE_FROM_THE_CHIMNEY}):
            return True
        if noun == Noun.ZAUN:
            fence_remark(game)
            return True
    if verb == Verb.GEHEN:
        if noun == Noun.HAUS or sentence.particle == Particle.IN:
            sentence.direction = Direction.OST
        if (noun == Noun.TUERE and sentence.particle == Particle.DURCH) or noun == Noun.WALD:
            sentence.direction = Direction.WEST
    if verb == Verb.NEHMEN:
        if noun == Noun.KRAEUTER:
            return told(game, texts.TOO_MANY_HERBS)
        if noun == Noun.HEILKRAUT:
            if party.magic_level >= 3 and day and party.leader == Noun.ASZHANTI:
                handling.take(game)
                return True
            return told(game, herbs())
    if verb == Verb.ESSEN and noun == Noun.KRAEUTER:
        return told(game, texts.NOT_EATING_UNKNOWN_HERBS)
    if verb == Verb.KLOPFEN:
        waiting = game.state.quests.skeeve_state in (ASKED, HIRED)
        return told(game, texts.KNOCK_UNANSWERED if waiting else texts.KNOCK_ANSWERED)
    if verb == Verb.SCHLAFEN:
        return sleep_in_the_garden(game)
    return False


def sleep_in_the_garden(game):
    quests = game.state.quests
    if quests.skeeve_state == NOT_HIRED:
        return told(game, texts.YOU_HAVE_SOME_NERVE)
    if quests.skeeve_visitor != EXPECTED:
        resting.sleep(game, combat.resolve)
        return True
    daily.usher_out(game, Room.IM_WALD_53, texts.MAKING_OURSELVES_COMFORTABLE)
    lock_the_estate(game)
    if not game.state.party.gold_halved:
        halve_our_gold(game)
    game.tell(texts.HOW_DID_HE_KNOW, companion(game))
    game.tell(texts.CAUGHT_BY_A_WHIRLWIND)
    game.tell(texts.YOU_WILL_NOT_ESCAPE_ME)
    return told(game, texts.THROUGH_THE_GATE_WE_SEE, companion(game))


# ---- living room ------------------------------------------------------------------------------

@room(61)
def house(game, been_here):
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    hired = quests.skeeve_state == HIRED
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            enter_the_house(game, been_here)
            return True
        peeping = sentence.particle in (Particle.AUS, Particle.DURCH)
        if describe(game, {
                Noun.TUERE: texts.LOOK_FRONT_DOOR, Noun.TISCH: texts.LOOK_ROUND_TABLE, Noun.STUHL: texts.LOOK_CHAIRS,
                Noun.SOFA: texts.LOOK_COUCH, Noun.TEPPICH: texts.LOOK_CARPET, Noun.REGAL: texts.LOOK_SHELVES,
                Noun.FENSTER: texts.LOOK_OUT_OF_THE_WINDOW if peeping else texts.LOOK_ORDINARY_WINDOW}):
            return True
    if verb == Verb.NEHMEN:
        if not hired:
            return told(game, texts.SKEEVE_HANDS_OFF)
        sentence.verb = Verb.LESEN
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.SCHLAFZIMMER: Direction.OST, Noun.LABORATORIUM: Direction.SUED})
    if not hired:
        if sentence.direction in (Direction.SUED, Direction.OST):
            return told(game, texts.SKEEVE_HALT)
        if sentence.direction == Direction.WEST:
            return shown_out(game, Room.IM_GARTEN, texts.COME_AGAIN_SOME_TIME)
    if verb == Verb.BIETEN:
        return skeeve_offers(game)
    if quests.skeeve_state == ASKED:
        if (verb == Verb.GRUESSEN and sentence.answer == 1) or verb == Verb.ANNEHMEN:
            return strike_a_deal(game)
        if verb == Verb.GRUESSEN and sentence.answer == 2:
            return shown_out(game, Room.IM_WALD_53, texts.SKEEVE_SHRUGS)
    if verb == Verb.FRAGEN and Noun.AUFTRAG in (noun, sentence.noun2) and not hired:
        return skeeve_offers(game)
    if verb == Verb.SETZEN:
        return told(game, texts.COMFORTABLE_SEAT)
    return False


def enter_the_house(game, been_here):
    """A look around; who has taken his money is expected."""
    state, party, quests = game.state, game.state.party, game.state.quests
    visits = quests.skeeve_visits
    quests.skeeve_visits += 1
    if not visits:
        game.tell(texts.SKEEVE_WELCOMES_US)
        if party.reputation < 5:
            game.tell(texts.I_TELL_WHO_WE_ARE)
        else:
            game.tell(texts.SKEEVE_HAS_HEARD_OF_US)
            game.tell(texts.AND_I_REALIZE, companion(game))
            game.tell(texts.AFTER_THE_TEA)
            party.water_aszhanti = party.water_smirga = FULL_FLASK
            party.food = FULL_MEAL
    elif quests.skeeve_visitor == EXPECTED and game.person_is_here(Person.SKEEVE):
        game.tell(texts.SKEEVE_WAITS_FOR_US)
        game.tell(texts.HE_HAS_NOTICED, companion(game))
        game.tell(texts.TELEKINESIS, game.data.texts[texts.SHOUTS_ASZHANTI if smirga_leads(game)
                                                     else texts.SHOUTS_SMIRGA])
        lock_the_estate(game)
        halve_our_gold(game)
        daily.usher_out(game, Room.IM_WALD_53, texts.YOU_WILL_REMEMBER_ME)
        return
    else:
        game.tell(texts.IN_THE_COSY_ROOM)
    if been_here:
        contents(game)


def skeeve_offers(game):
    quests = game.state.quests
    if quests.skeeve_state in (NOT_HIRED, ASKED):
        quests.skeeve_state = ASKED
        game.tell(texts.SKEEVE_HAS_A_JOB)
    elif quests.skeeve_state == PAID:
        game.tell(texts.SKEEVE_HAS_NO_MORE_WORK)
    else:
        game.say(UFF)
    return True


def strike_a_deal(game):
    game.state.quests.skeeve_state = HIRED
    things.move(game, CAPE, Place.CARRIED, SKEEVE_HOLDS)
    game.state.persons[Person.SKEEVE].room = Room.BEI_SKEEVE_63
    return shown_out(game, Room.IM_WALD_53, texts.SKEEVE_STRIKES_A_DEAL)


# ---- bedroom ----------------------------------------------------------------------------------

@room(62)
def bedroom(game, been_here):
    """With the dresser in which he keeps money."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.PURPOSE_OF_THIS_ROOM)
            return contents(game)
        if noun == Noun.KOMMODE:
            if sentence.particle == Particle.IN:
                quests.stash_open = 1
                return told(game, texts.MONEY_IN_THE_DRAWER, quests.stash_money)
            return told(game, texts.LOOK_DRESSER)
        seen = {
            Noun.TUERE: texts.LOOK_FRONT_DOOR,
            Noun.BETT: texts.NOTHING_UNDER_THE_BED if sentence.particle == Particle.UNTER else texts.LOOK_SIMPLE_BED,
            Noun.BETTZEUG: texts.LOOK_BEDDING,
            **dict.fromkeys((Noun.KISSEN, Noun.ZIMMERDECKE, Noun.SKEEVES_BELONGINGS, Noun.DECKE),
                            texts.NONE_OF_OUR_BUSINESS)}
        if quests.stash_open:
            seen[Noun.KLEIDER] = texts.LOOK_EVERYDAY_CLOTHES
        if describe(game, seen):
            return True
    if noun == Noun.KOMMODE and verb == Verb.OEFFNEN:
        if quests.stash_open:
            return told(game, texts.DRESSER_ALREADY_OPEN)
        quests.stash_open = 1
        return told(game, texts.I_OPENED_THE_DRESSER)
    if noun == Noun.KOMMODE and verb == Verb.SCHLIESSEN:
        if not quests.stash_open:
            return told(game, texts.DRESSER_ALREADY_SHUT)
        quests.stash_open = 0
        return told(game, texts.I_SHUT_THE_DRESSER)
    if verb == Verb.NEHMEN:
        if noun == Noun.KLEIDER and quests.stash_open:
            return told(game, texts.LOOK_EVERYDAY_CLOTHES)
        if noun == Noun.GELD and quests.stash_money:
            return take_from_the_stash(game)
    if verb == Verb.LEGEN and noun == Noun.GELD:
        return put_into_the_stash(game)
    return False


def take_from_the_stash(game):
    party, quests = game.state.party, game.state.quests
    stash = quests.stash_money
    amount = signed(game.sentence.number or stash)
    if amount > stash:
        return told(game, texts.NOT_THAT_MUCH_THERE)
    party.gerfs += amount
    game.tell(texts.NOW_WE_HAVE_GERFS, amount)
    quests.stash_money -= amount
    quests.skeeve_visitor = MONEY_TAKEN
    return True


def put_into_the_stash(game):
    """Without a number: whatever is missing."""
    party, quests = game.state.party, game.state.quests
    amount = signed(game.sentence.number) if game.sentence.number else STASH - quests.stash_money
    party.gerfs -= amount
    game.tell(texts.I_PUT_GERFS_BACK, amount)
    quests.stash_money += amount
    if quests.stash_money >= STASH:
        quests.skeeve_visitor = 0
    return True


# ---- laboratory -------------------------------------------------------------------------------

def carrying_the_scroll(game):
    return things.is_at(game, SCROLL, Place.CARRIED)


@room(63)
def laboratory(game, been_here):
    """Skeeve wants the spell scroll and soon loses patience."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    quests.lab_visits += 1
    if quests.lab_visits == 5:
        quests.skeeve_patience = 1
    if quests.skeeve_patience:
        quests.skeeve_patience += 1
    if quests.skeeve_patience > 7:
        quests.lab_visits, quests.skeeve_patience = 1, 0
        return shown_out(game, Room.BEI_SKEEVE_61, texts.SKEEVE_LOSES_PATIENCE)
    if quests.skeeve_patience % 2:
        return told(game, texts.SKEEVE_WANTS_AN_ANSWER)

    scroll_named = Noun.SPRUCHROLLE in (noun, sentence.noun2)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.SKEEVES_LABORATORY)
            if quests.lab_visits == 1:
                game.tell(texts.SKEEVE_NOTICES_US)
            game.tell(texts.LOOK_LAB_WALLS)
            game.tell(texts.HAVE_YOU_GOT_THE_SCROLL)
            return contents(game)
        if describe(game, {Noun.TISCH: texts.SKEEVE_BLOCKS_THE_TABLE, Noun.TUERE: texts.LOOK_FRONT_DOOR,
                           Noun.REGAL: texts.LOOK_LAB_SHELVES}):
            return True
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.AUSGANG: Direction.NORD})
    if sentence.direction == Direction.NORD or verb == Verb.VERLASSEN:
        quests.lab_visits, quests.skeeve_patience = 1, 0
        if carrying_the_scroll(game):
            return break_the_deal(game)
    if verb == Verb.NEHMEN:
        return told(game, texts.SKEEVE_HANDS_OFF)
    if verb == Verb.LEGEN:
        if noun != Noun.SPRUCHROLLE:
            return told(game, texts.NOTHING_BUT_MY_SCROLL)
        return reward(game) if carrying_the_scroll(game) else told(game, texts.CANNOT_JUST_DO_THAT)
    if verb == Verb.GRUESSEN:
        if sentence.answer == 1:
            return reward(game) if quests.lab_done else praise(game)
        if sentence.answer == 2:
            if quests.lab_done:
                return break_the_deal(game)
            return shown_out(game, Room.BEI_SKEEVE_61, texts.IF_YOU_STILL_HAVE_THE_JOB)
    if verb == Verb.ZEIGEN and scroll_named:
        return praise(game) if carrying_the_scroll(game) else told(game, texts.CANNOT_JUST_DO_THAT)
    if verb == Verb.GEBEN:
        if not scroll_named:
            return told(game, texts.NOTHING_BUT_MY_SCROLL)
        return reward(game) if carrying_the_scroll(game) else told(game, texts.CANNOT_JUST_DO_THAT)
    return False


def praise(game):
    game.tell(texts.REALLY_GOOD_WORK)
    game.state.quests.lab_done = 1
    return told(game, texts.GIVE_IT_TO_ME)


def break_the_deal(game):
    things.move(game, SCROLL, Place.CARRIED, SKEEVE_HOLDS)
    lock_the_estate(game)
    return shown_out(game, Room.IM_WALD_53, texts.SKEEVE_SEES_THE_DEAL_BROKEN)


def reward(game):
    """Skeeve takes what he has asked for and pays."""
    party, quests = game.state.party, game.state.quests
    for thing in (SCROLL, SIGIL, SCARAB):
        things.move(game, thing, SKEEVE_HOLDS, Place.CARRIED)
    add_gerfs(game, REWARD)
    name = companion(game)
    smirga = smirga_leads(game)
    game.tell(texts.SKEEVE_CHECKS_THE_SEAL)
    game.tell(texts.SKEEVE_FETCHES_A_REWARD, name if smirga else game.data.texts[texts.WORD_MIR])
    game.tell(texts.YOU_SHALL_NOT_MISS_OUT, game.data.texts[texts.WORD_MIR] if smirga else name)
    game.tell(texts.STRENGTH_OF_THE_SCARAB)
    game.tell(texts.SKEEVE_TURNS_TO, name if smirga else game.data.texts[texts.WORD_MICH])
    game.state.persons[Person.SKEEVE].room = Room.BEI_SKEEVE_61
    quests.skeeve_state = PAID
    party.reputation += 2
    return shown_out(game, Room.BEI_SKEEVE_61, texts.SKEEVE_SEES_US_OUT)


# ---- the cave troll ---------------------------------------------------------------------------

def hurt_leader(game, amount):
    party = game.state.party
    if smirga_leads(game):
        party.hp_2 -= amount
    else:
        party.hp_1 -= amount


@room(64)
def cave_troll(game, been_here):
    """In front of the cave troll's den."""
    sentence, party = game.sentence, game.state.party
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    dead = game.state.quests.troll_slain
    at_the_troll = Noun.HOEHLENTROLL in (noun, noun2)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(texts.APPROACHING_THE_CAVE)
                game.tell(texts.A_CAVE_TROLL_I_HEAR if smirga_leads(game) else texts.A_CAVE_TROLL_SMIRGA_SAYS)
                game.tell(texts.TROLL_AT_THE_ENTRANCE)
                return True
            if by_day(game):
                game.tell(texts.BEFORE_THE_CAVE_BY_DAY if dead else texts.BEFORE_THE_TROLL_BY_DAY)
            else:
                game.tell(texts.BEFORE_THE_CAVE_BY_NIGHT if dead else texts.BEFORE_THE_TROLL_BY_NIGHT)
            return contents(game)
        if {noun, noun2} == {Noun.HOEHLENTROLL, Noun.AUGE}:
            return told(game, texts.STARE_INTO_THE_TROLLS_EYE)
        if describe(game, {Noun.HOEHLE: texts.CANNOT_SEE_FAR_INTO_THE_CAVE, Noun.BERGE: texts.LOOK_STEEP_MOUNTAINS,
                           Noun.FELSEN: texts.LOOK_SHARP_ROCKS, Noun.WAND: texts.LOOK_SHARP_ROCKS}):
            return True

    def provoke(text):
        if dead:
            return told(game, texts.TROLL_ALREADY_DEAD)
        party.fight = 1
        return told(game, text)

    if verb == Verb.SCHLAGEN and at_the_troll:
        if not dead:
            hurt_leader(game, 3)
        return provoke(texts.TROLL_HITS_BACK)
    if verb == Verb.TRETEN and at_the_troll:
        return told(game, texts.TROLL_ALREADY_DEAD if dead else texts.TROLL_UNIMPRESSED)
    if verb == Verb.NEHMEN and Noun.KEULE in (noun, noun2):
        if dead:
            return told(game, texts.CLUB_TOO_HEAVY)
        return provoke(texts.TROLL_SNATCHES)
    if verb == Verb.ZIEHEN and at_the_troll:
        return provoke(texts.TROLL_IS_SURPRISED)
    if (verb == Verb.GEHEN and noun == Noun.HOEHLE) or sentence.direction == Direction.NORD:
        if not dead:
            hurt_leader(game, 5)
            return told(game, texts.NOT_ONE_STEP_FURTHER)
        sentence.direction = Direction.NORD
    return False


@room(65)
def troll_cave(game, been_here):
    """The troll's den, too dark without a burning torch."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    lit = things.is_at(game, TORCH, Place.CARRIED) and game.state.things[TORCH].state == BURNING
    if not lit and verb not in (Verb.WERFEN, Verb.ZAUBERN) and sentence.direction != Direction.SUED:
        return told(game, texts.PITCH_DARK_IN_THE_CAVE)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_TROLLS_DEN)
            return contents(game)
        if noun == Noun.STROH:
            hurt_leader(game, 1)
            return told(game, texts.LOOK_STRAW)
        if describe(game, {
                Noun.FELSEN: texts.LOOK_SMOOTH_WALLS, Noun.WAND: texts.LOOK_SMOOTH_WALLS,
                Noun.HOEHLE: texts.LOOK_DIM_ENTRANCE, Noun.STEIN: texts.LOOK_STONE_SLAB,
                Noun.FEUERSTELLE: texts.LOOK_CHARRED_REMAINS, Noun.HOLZ: texts.LOOK_CHARRED_REMAINS,
                Noun.ASCHE: texts.LOOK_CHARRED_REMAINS}):
            return True
    if verb == Verb.BEWEGEN and noun == Noun.STEIN:
        return told(game, texts.SLAB_DOES_NOT_MOVE)
    return False
