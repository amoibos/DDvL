"""Scarbloom, the city, and the meadow outside (rooms 70 to 88 and 91)."""
from .. import combat, daily, handling, resting, texts, things
from ..game import GameOver
from ..ids import Direction, Noun, Particle, Person, Place, Verb
from ..overview import CLOSED_DOOR, LOCKED_DOOR, OPEN_DOOR
from .base import add_gerfs, companion, contents, describe, looking_around, room, walks_to
from .swamp import follow_the_path

NIGHT = 128                     # `Clock.daytime` from which it is dark
TAVERN_OPENS = 0x46             # daytime from which the tavern lets guests in
MORNING = 0xFF
NEVER = 0xFFFF                  # `Quests.gultiba_quest`: nothing more to do
FULL_FLASK = 100
STILL_WATERSKIN = 10

# rooms
ALLEY, TAVERN = 71, 72
SHOP, MAGES_GUILD, TEMPLE, COURTYARD, SMITHY, BEDROOM = 75, 78, 82, 85, 86, 88
AFTER_THE_JOB, AT_THE_COURTYARD = 74, 85
# ways which open and close: room, direction
DOORS_OF_THE_TAVERN = ((TAVERN, Direction.WEST), (ALLEY, Direction.OST))
DOORS_OF_THE_SMITHY = ((COURTYARD, Direction.WEST), (SMITHY, Direction.OST))
DOORS_OF_THE_BEDROOM = ((COURTYARD, Direction.NORD), (BEDROOM, Direction.SUED))
# things
SEAL_OF_AUDIENCE, GRANTED_AUDIENCE, SCARAB, SCROLL, GOLD, SCALES = 201, 202, 182, 179, 208, 214

ROOM_PRICE, SMALLEST_BRIBE, SWORD_PRICE = 15, 10, 500
FIRST_REWARD, SECOND_REWARD = 100, 600
SEVERAL_DAYS, TRAINING_DAYS = 5, 2
FEE_PER_LEVEL = 50

# `Quests.smith_state`
NOTHING_ORDERED, SCALES_SHOWN, PRICE_NAMED, FORGING, SWORD_DUE, SWORD_HANDED_OVER, SCALES_TAKEN_BACK = range(7)


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def smirga_leads(game):
    return game.state.party.leader == Noun.SMIRGA


def signed(value):
    return (value + 0x8000) % 0x10000 - 0x8000


def of_day(game, day, night):
    return day if by_day(game) else night


def shown_out(game, place, said, *values):
    daily.usher_out(game, place, said, *values)
    return True


def set_ways(game, doors, kind):
    for place, direction in doors:
        game.state.rooms[place].ways[direction - 1] = kind


def pane(game, otherwise):
    """A window of the city, looked through or at."""
    if game.sentence.particle in (Particle.IN, Particle.DURCH):
        return texts.LOOK_ORDINARY_PANES
    return otherwise


def names_money_and_beggar(sentence):
    return {sentence.noun, sentence.noun2} == {Noun.GELD, Noun.BETTLER}


def give_to_the_beggar(game, everything):
    """`everything`: he gets all we have."""
    party, quests = game.state.party, game.state.quests
    amount = signed(game.sentence.number)
    if not party.gerfs:
        return told(game, texts.CANNOT_AFFORD_THAT)
    if not everything and amount > party.gerfs:
        return told(game, texts.NOT_ENOUGH_MONEY)
    party.gerfs = 0 if everything else signed(party.gerfs - amount)
    if not quests.beggar_paid:
        party.reputation += 1
    quests.beggar_paid = 1
    return told(game, texts.BEGGAR_EMBRACES_US if everything else texts.BEGGAR_THANKS_US)


# ---- market and tavern ------------------------------------------------------------------------

@room(70)
def market(game, been_here):
    sentence, party = game.sentence, game.state.party
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.MARKET_BY_DAY, texts.MARKET_BY_NIGHT))
            if by_day(game):
                if not been_here:
                    game.tell(texts.LITTLE_LUCK_WITH_THE_WOMEN, companion(game))
                game.tell(texts.GROUPS_OF_MEN)
                if not been_here:
                    game.tell(texts.LETS_LOOK_AROUND, companion(game))
            return contents(game)
        if describe(game, market_views(game)):
            return True
    if verb == Verb.SCHLIESSEN and noun == Noun.TUERE:
        return told(game, of_day(game, texts.GUARD_SHOUTS_FINGERS_OFF, texts.GATE_IS_ALREADY_SHUT))
    if verb == Verb.GEBEN and names_money_and_beggar(sentence):
        amount = signed(sentence.number)
        return give_to_the_beggar(game, not amount or amount == party.gerfs)
    if verb == Verb.GEHEN and noun == Noun.WEG and not sentence.direction:
        return told(game, texts.WHICH_ALLEY)
    return False


def market_views(game):
    through = game.sentence.particle == Particle.DURCH
    if by_day(game):
        gate = texts.THROUGH_THE_OPEN_GATE if through else texts.GATE_STANDS_OPEN
        return {
            Noun.DORF: texts.LOOK_SUNNY_MARKET, Noun.PALAST: texts.LOOK_PALACE_ABOVE, Noun.BETTLER: texts.LOOK_BEGGAR,
            Noun.TUERE: gate, Noun.MAUER: texts.LOOK_MARBLE_WALL, Noun.FRAU: texts.LOOK_WOMEN,
            Noun.MANN: texts.LOOK_MEN, Noun.HAUS: texts.LOOK_HOUSES_ROUND_THE_FORUM,
            Noun.PFLASTER: texts.LOOK_PAVEMENT, Noun.WEG: texts.ALLEYS_LEAD_AWAY,
            Noun.WAECHTER: texts.GUARDS_AT_THE_GATES}
    gate = texts.NO_XRAY_EYES if through else texts.GATE_IS_CLOSED_AT_NIGHT
    return {
        Noun.DORF: texts.LOOK_DESERTED_MARKET, Noun.PALAST: texts.LOOK_PALACE_IN_THE_DARK,
        Noun.BETTLER: texts.NO_BEGGAR_HERE, Noun.TUERE: gate, Noun.MAUER: texts.LOOK_MARBLE_WALL,
        Noun.FRAU: texts.NO_WOMEN_AT_NIGHT, Noun.MANN: texts.NO_MEN_AT_NIGHT,
        Noun.HAUS: texts.LOOK_HOUSES_ROUND_THE_FORUM, Noun.PFLASTER: texts.LOOK_PAVEMENT,
        Noun.WEG: texts.ALLEYS_ARE_DARK, Noun.WAECHTER: texts.GUARDS_ARE_ASLEEP}


@room(ALLEY)
def tavern_alley(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.SHADY_ALLEY, texts.DARK_ALLEY))
            return contents(game)
        people = of_day(game, texts.QUIET_SIDE_ALLEYS, texts.EMPTY_SIDE_ALLEYS)
        if describe(game, {
                Noun.DORF: of_day(game, texts.LOOK_MARKET_IN_THE_WEST, texts.TOO_DARK_FOR_THE_MARKET),
                Noun.PALAST: texts.HOUSES_BLOCK_THE_VIEW, Noun.TUERE: texts.LOOK_HOUSE_DOORS,
                Noun.MAUER: texts.LOOK_MARBLE_WALL, Noun.FRAU: people, Noun.MANN: people, Noun.BETTLER: people,
                Noun.HAUS: texts.LOOK_HOUSES_ROUND_THE_FORUM, Noun.PFLASTER: texts.LOOK_PAVEMENT,
                Noun.WEG: texts.LOOK_UNEVEN_PAVEMENT, Noun.WAECHTER: texts.NO_GUARDS_HERE,
                Noun.TAVERNE: of_day(game, texts.LOOK_TAVERN_SIGN, texts.LIGHT_FROM_THE_TAVERN)}):
            return True
    if verb == Verb.GEBEN and names_money_and_beggar(sentence):
        return give_to_the_beggar(game, not sentence.number)
    if verb == Verb.GEHEN:
        if noun == Noun.WEG and not sentence.direction:
            return told(game, texts.WHICH_ALLEY)
        walks_to(sentence, {Noun.DORF: Direction.WEST})
        if noun == Noun.HAUS:
            return told(game, texts.NOT_ENTERING_STRANGE_HOUSES)
        if noun in (Noun.TAVERNE, Noun.SCARBLOOM):
            daytime = game.state.clock.daytime
            if 0 < daytime < TAVERN_OPENS:
                return told(game, texts.TAVERN_IS_CLOSED_YET)
            if daytime >= NIGHT:
                return told(game, texts.TAVERN_IS_ASLEEP)
            sentence.direction = Direction.OST
    return False


@room(TAVERN)
def tavern(game, been_here):
    """Renting a room."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    if verb == Verb.SCHAUEN:
        if looking_around(sentence) or noun == Noun.TAVERNE:
            game.tell(texts.LITTLE_TAVERN if been_here else texts.WE_ENTER_THE_TAVERN)
            quests.innkeeper_visits = 0
            return contents(game)
        if describe(game, {Noun.TUERE: texts.LOOK_HOUSE_DOORS, Noun.MAUER: texts.LOOK_MARBLE_WALL,
                           Noun.OERLI: texts.LOOK_INNKEEPER}):
            return True
    if verb == Verb.NEHMEN and noun == Noun.ZIMMER:
        verb = Verb.BEZAHLEN
    if verb == Verb.ZEIGEN and Noun.GELD in (noun, noun2):
        if party.gerfs < SMALLEST_BRIBE:
            return told(game, texts.TOO_POOR_FOR_A_ROOM)
        quests.innkeeper_room_known = 1
        quests.innkeeper_price = ROOM_PRICE
        return told(game, texts.THE_ROOM_COSTS, ROOM_PRICE)
    if verb == Verb.BEZAHLEN:
        if not quests.innkeeper_room_known:
            return told(game, texts.I_DO_NOT_KNOW_THE_PRICE)
        verb, noun = Verb.GEBEN, Noun.GELD
        sentence.number = quests.innkeeper_price
    if verb == Verb.GEBEN and Noun.GELD in (noun, noun2):
        return pay_for_the_room(game)
    if verb == Verb.VERLASSEN or (verb == Verb.GEHEN and noun == Noun.WEG):
        sentence.direction = Direction.WEST
    if sentence.direction not in (0, Direction.WEST):
        return told(game, texts.GUESTS_ONLY)
    if sentence.direction == Direction.WEST:
        quests.innkeeper_room_known = 0
        quests.innkeeper_visits = 0
    return False


def pay_for_the_room(game):
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    offered = signed(sentence.number)
    if not offered:
        return told(game, texts.HOW_MUCH_SHALL_I_GIVE)
    if offered < signed(quests.innkeeper_price):
        set_ways(game, DOORS_OF_THE_TAVERN, CLOSED_DOOR)
        return shown_out(game, ALLEY, texts.INNKEEPER_THROWS_US_OUT)
    if offered > party.gerfs:
        return told(game, texts.NOT_THAT_MUCH_FOR_THE_ROOM)
    game.tell(texts.INNKEEPER_TAKES_THE_MONEY)
    resting.sleep(game, combat.resolve)
    game.state.clock.daytime = MORNING
    set_ways(game, DOORS_OF_THE_TAVERN, CLOSED_DOOR)
    party.gerfs = signed(party.gerfs - quests.innkeeper_price)
    return shown_out(game, ALLEY, None)


@room(73)
def dead_end_alley(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.ALLEY_ENDS_IN_A_YARD if been_here else texts.IN_A_DEAD_END)
            return contents(game)
        if noun == Noun.HAUS:
            return told(game, texts.LOOK_OLD_HOUSES)
    if verb == Verb.GEHEN:
        if noun == Noun.HAUS:
            return told(game, texts.NOT_GOING_INTO_STRANGE_HOUSES)
        if noun == Noun.WEG or sentence.particle == Particle.ZURUECK:
            sentence.direction = Direction.SUED
    if verb == Verb.VERLASSEN:
        sentence.direction = Direction.SUED
    return False


@room(74)
def market_north(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.NORTH_END_OF_THE_FORUM, texts.NORTH_END_AT_NIGHT))
            if not been_here:
                game.tell(texts.AN_OLD_MAN_PASSES)
            return contents(game)
        people = of_day(game, texts.LOOK_CROWDED_MARKET, texts.MARKET_IS_DEAD)
        if describe(game, {
                Noun.PALAST: of_day(game, texts.LOOK_PALACE_ON_THE_HILL, texts.LOOK_PALACE_SHADOW),
                Noun.TUERE: of_day(game, texts.GATE_IS_IN_THE_SOUTH, texts.TOO_DARK_FOR_THE_GATE),
                Noun.MANN: people, Noun.FRAU: people, Noun.HAUS: texts.LOOK_STONE_HOUSES,
                Noun.LADEN: of_day(game, texts.LOOK_LITTLE_SHOP, texts.SHOP_IS_SHUT)}):
            return True
    if verb == Verb.FOLGEN and noun == Noun.FRAU:
        return told(game, texts.DID_NOT_SEE_WHERE_SHE_WENT)
    if verb == Verb.GEHEN:
        if noun == Noun.HAUS:
            return told(game, texts.NOT_GOING_INTO_STRANGE_HOUSES)
        if noun in (Noun.LADEN, Noun.GULTIBA):
            if not by_day(game):
                return told(game, texts.SHOP_IS_CLOSED)
            sentence.direction = Direction.WEST
        walks_to(sentence, {Noun.WEG: Direction.NORD})
    return False


# ---- Gultiba's shop ---------------------------------------------------------------------------

def leave_the_shop(game, said):
    return shown_out(game, AFTER_THE_JOB, said)


def take_the_job(game):
    add_gerfs(game, FIRST_REWARD)
    things.move(game, 0, Place.CARRIED, 0)      # the key
    game.state.quests.gultiba_quest = 2
    game.tell(texts.GULTIBA_HANDS_US_SOMETHING)
    return leave_the_shop(game, None)


@room(SHOP)
def gultiba_shop(game, been_here):
    """He has a job for us."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    stage = signed(quests.gultiba_quest)
    if verb == Verb.SCHAUEN and looking_around(sentence):
        first_visit = not game.state.rooms[SHOP].visits & 0x0F
        if not been_here:
            game.tell(texts.A_LITTLE_SHOP)
        elif stage == 1 and first_visit:
            game.tell(texts.GULTIBA_ASKS_US)
        elif stage >= 2 and first_visit:
            game.tell(texts.GULTIBA_GREETS_US)
        else:
            game.tell(texts.IN_GULTIBAS_SHOP)
        return contents(game)
    if verb in (Verb.GRUESSEN, Verb.FRAGEN):
        about_the_job = noun2 == Noun.AUFTRAG
        if about_the_job and stage == 2:
            return told(game, texts.NOT_SURE_YOU_ARE_THE_RIGHT_ONES)
        if sentence.answer == 1 or about_the_job:
            if stage == 1:
                return take_the_job(game)
            if stage in (3, 4):
                add_gerfs(game, SECOND_REWARD)
                quests.gultiba_quest = NEVER
                return leave_the_shop(game, texts.GULTIBA_DANCES_AND_PAYS if stage == 3
                                      else texts.GULTIBA_JUMPS_FOR_JOY)
        if sentence.answer == 2 or about_the_job:
            if stage == 1:
                quests.gultiba_quest = NEVER
                return told(game, texts.AS_YOU_WISH)
            if stage >= 2:
                quests.gultiba_quest = NEVER
                game.tell(texts.HOW_DARE_YOU)
                return leave_the_shop(game, None)
    if verb == Verb.ANNEHMEN and stage == 1:
        return take_the_job(game)
    if verb == Verb.NEHMEN and noun == Noun.AUFTRAG:
        if stage == 0:
            return told(game, texts.WHAT_ARE_YOU_TALKING_ABOUT)
        if stage == 1:
            return take_the_job(game)
    if verb == Verb.VERLASSEN and noun in (Noun.LADEN, Noun.GULTIBA):
        sentence.direction = Direction.OST
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.DORF: Direction.OST, Noun.WEG: Direction.OST})
    return False


# ---- streets ----------------------------------------------------------------------------------

@room(76)
def crossroads(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.AT_THE_CROSSROADS, texts.ALONE_ON_THE_MAIN_STREET))
            if not been_here:
                game.tell(texts.THE_CROSSROADS_I_THINK)
            return contents(game)
        people = of_day(game, texts.LOOK_CROWDED_MARKET, texts.MARKET_IS_DEAD)
        if describe(game, {
                Noun.WEG: texts.LOOK_LONG_ALLEY, Noun.PFLASTER: texts.LOOK_ORDINARY_PAVEMENT,
                Noun.PALAST: of_day(game, texts.LOOK_PALACE_TO_THE_NORTH, texts.LOOK_PALACE_SHADOW),
                Noun.TUERE: of_day(game, texts.GATE_IS_IN_THE_SOUTH, texts.TOO_DARK_FOR_THE_GATE),
                Noun.MANN: people, Noun.FRAU: people, Noun.HAUS: texts.LOOK_STONE_HOUSES,
                Noun.LADEN: texts.CAN_SEE_THE_SHOP}):
            return True
    if verb == Verb.GEHEN:
        if noun == Noun.HAUS:
            return told(game, texts.NOT_GOING_INTO_STRANGE_HOUSES)
        if noun == Noun.WEG:
            return told(game, texts.WHICH_WAY_HERE)
    return False


@room(77)
def bright_house_alley(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.BEFORE_THE_BRIGHT_HOUSE if day else texts.DEAD_END_AT_NIGHT)
            if not been_here:
                game.tell(texts.DOES_THE_BEAUTY_LIVE_HERE)
            return contents(game)
        people = texts.LOOK_QUIET_ALLEY if day else texts.LOOK_QUIET_ALLEY_AT_NIGHT
        if describe(game, {
                Noun.FENSTER: pane(game, texts.CANNOT_SEE_THROUGH_THE_WINDOW), Noun.WEG: texts.LOOK_LONG_ALLEY,
                Noun.PFLASTER: texts.LOOK_ORDINARY_PAVEMENT, Noun.PALAST: texts.CANNOT_SEE_THE_PALACE_FROM_HERE,
                Noun.TUERE: texts.LOOK_HEAVY_DOOR, Noun.MANN: people, Noun.FRAU: people,
                Noun.HAUS: texts.LOOK_WARM_HOUSE if day else texts.LOOK_HOUSE_IN_THE_DARK}):
            return True
    if verb == Verb.GEHEN:
        if noun in (Noun.HAUS, Noun.MAGIERGILDE):
            if not day:
                return told(game, texts.BRIGHT_HOUSE_IS_LOCKED)
            sentence.direction = Direction.OST
        walks_to(sentence, {Noun.WEG: Direction.WEST})
    return False


# ---- the guild of the mages -------------------------------------------------------------------

@room(MAGES_GUILD)
def mages_guild(game, been_here):
    """They teach new spells for money."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            return visit_the_guild(game, been_here)
        if describe(game, {
                Noun.FRAU: texts.LOOK_THE_BEAUTY, Noun.FENSTER: pane(game, texts.OUT_OF_THE_GUILD_WINDOW),
                Noun.PALAST: texts.LOOK_PALACE_FROM_THE_SIDE, Noun.TUERE: texts.LOOK_HEAVY_DOOR}):
            return True
    if Noun.SCARABAEUS in (noun, noun2):
        carried = things.is_at(game, SCARAB, Place.CARRIED)
        return told(game, texts.A_FINE_JEWEL if carried else texts.WE_DO_NOT_DEAL_IN_JEWELS)
    if verb == Verb.BEZAHLEN:
        verb, noun = Verb.GEBEN, Noun.GELD
        sentence.number = quests.guild_fee
    if verb == Verb.GEBEN and Noun.GELD in (noun, noun2):
        if not quests.guild_debt or not quests.guild_fee:
            return told(game, texts.NOT_EXPERIENCED_ENOUGH)
        fee = signed(quests.guild_fee)
        if not sentence.number:
            if party.gerfs > fee:
                return told(game, texts.NOT_ALL_OUR_MONEY_TO_THEM)
            sentence.number = quests.guild_fee
        offered = signed(sentence.number)
        if offered > party.gerfs:
            return told(game, texts.NOT_ENOUGH_FOR_THE_GUILD)
        if offered < fee:
            return told(game, texts.THAT_IS_NOT_ENOUGH)
        game.tell(texts.TOO_KIND if offered > fee else texts.THANK_YOU_VERY_MUCH)
        party.gerfs = signed(party.gerfs - sentence.number)
        quests.guild_fee = quests.guild_debt = 0
        return learn_spells(game)
    return False


def visit_the_guild(game, been_here):
    """The first time after a while they name their fee."""
    party, quests = game.state.party, game.state.quests
    if not game.state.rooms[MAGES_GUILD].visits & 0x0F:
        if not been_here:
            game.tell(texts.WE_ENTER_THE_GUILD)
        game.tell(texts.YOU_ARE_IN_THE_GUILD)
        if not quests.guild_debt:
            return told(game, texts.NOT_EXPERIENCED_ENOUGH)
        quests.guild_fee = (party.magic_level + signed(quests.guild_debt)) * FEE_PER_LEVEL % 0x10000
        return told(game, texts.READY_FOR_A_LESSON, signed(quests.guild_fee))
    game.tell(texts.IN_THE_GUILD)
    game.tell(texts.WILL_YOU_PAY if quests.guild_debt else texts.YOU_MAY_GO)
    return contents(game)


def learn_spells(game):
    """Which spells the lesson brings depends on the experience; bit n of `known_spells`: spell n + 1."""
    party = game.state.party
    lead_in = texts.ASZHANTI_GETS_LESSONS if smirga_leads(game) else texts.I_GET_LESSONS
    game.tell(lead_in)
    level, known = party.magic_level, party.known_spells
    lesson = None
    if level >= 7:
        if not known & 0x04:
            lesson = texts.TEACHES_SPELLS_3_4_5
        elif not known & 0x10:
            lesson = texts.TEACHES_SPELLS_4_5
        else:
            lesson = texts.TEACHES_SPELL_4
        party.known_spells |= 0x1C
    elif level >= 5:
        lesson = texts.TEACHES_SPELL_5 if known & 0x04 else texts.TEACHES_SPELLS_3_5
        party.known_spells |= 0x14
    elif level >= 3:
        lesson = texts.TEACHES_SPELL_3
        party.known_spells |= 0x04
    if lesson:
        game.tell(lesson)
    return True


# ---- the main street and the palace -----------------------------------------------------------

@room(79)
def street_bend(game, been_here):
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.THE_STREET_BENDS, texts.AT_THE_BEND))
            return contents(game)
        people = of_day(game, texts.FEWER_PEOPLE, texts.STREET_IS_EMPTY)
        if describe(game, {
                Noun.FENSTER: pane(game, texts.NOT_PEEPING_INTO_HOUSES), Noun.WEG: texts.LOOK_BENDING_STREET,
                Noun.PFLASTER: texts.LOOK_ORDINARY_PAVEMENT, Noun.PALAST: texts.LOOK_PALACE_NEARBY,
                Noun.TUERE: texts.LOOK_ORDINARY_DOORS, Noun.MANN: people, Noun.FRAU: people,
                Noun.HAUS: texts.LOOK_LIGHT_STONE_HOUSES}):
            return True
    return False


def palace_views(game):
    """What one sees at the upper end of the main street."""
    people = of_day(game, texts.HARDLY_ANYONE_LEFT, texts.STREET_IS_EMPTY)
    return {
        Noun.FENSTER: pane(game, texts.NOT_PEEPING_INTO_HOUSES), Noun.WEG: texts.STREET_NARROWS,
        Noun.PFLASTER: texts.LOOK_ORDINARY_PAVEMENT, Noun.PALAST: texts.LOOK_PALACE_CLEARLY,
        Noun.ZAUN: texts.LOOK_PALACE_FENCE, Noun.WAECHTER: texts.GUARDS_STAND_MOTIONLESS,
        Noun.TUERE: texts.LOOK_ORDINARY_DOORS, Noun.MANN: people, Noun.FRAU: people,
        Noun.HAUS: texts.LOOK_LIGHT_STONE_HOUSES}


@room(80)
def street_end(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.END_OF_THE_MAIN_STREET, texts.END_OF_THE_STREET_AT_NIGHT))
            if not been_here:
                game.tell(texts.LOOK_AT_THAT, companion(game))
            return contents(game)
        if describe(game, palace_views(game)):
            return True
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.ZAUN: Direction.NORD, Noun.WAECHTER: Direction.NORD, Noun.PALAST: Direction.NORD})
    elif noun == Noun.WAECHTER:
        return told(game, texts.STILL_TOO_FAR_AWAY)
    return False


def arrest(game):
    game.tell(texts.THE_GUARD_ARRESTS_US)
    raise GameOver


@room(81)
def palace_gate(game, been_here):
    """The guards in front of the palace and of the stairs to the temple."""
    sentence = game.sentence
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    temple_named = bool({noun, noun2} & {Noun.TEMPEL, Noun.TREPPE})
    palace_named = bool({noun, noun2} & {Noun.PALAST, Noun.ZAUN})
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.BEFORE_THE_PORTAL, texts.BEFORE_THE_PORTAL_AT_NIGHT))
            if not been_here:
                game.tell(texts.A_TEMPLE, companion(game))
                game.tell(texts.MAY_STRANGERS_ENTER)
            return contents(game)
        if describe(game, {**palace_views(game), Noun.TREPPE: texts.STAIRS_TO_THE_TEMPLE,
                           Noun.TEMPEL: texts.LOOK_STAIRS_TO_THE_TEMPLE}):
            return True
    if verb == Verb.BEZAHLEN:
        if noun == Noun.WAECHTER and noun2 in (0, Noun.GELD):
            return told(game, texts.WHICH_GUARD)
        if not noun:
            return told(game, texts.WHOM_SHALL_I_PAY)
        if temple_named:
            return bribe_the_guard(game)
        if palace_named:
            arrest(game)
    if sentence.direction == Direction.NORD:
        verb, noun = Verb.GEHEN, Noun.ZAUN
    elif sentence.direction == Direction.OST:
        verb, noun = Verb.GEHEN, Noun.TEMPEL
    if verb == Verb.GEHEN:
        if noun == Noun.WAECHTER and not noun2:
            return told(game, texts.WHICH_GUARD)
        if {noun, noun2} & {Noun.PALAST, Noun.ZAUN}:
            if not by_day(game):
                return told(game, texts.WHAT_DO_YOU_WANT_AT_NIGHT)
            if not game.state.quests.palace_refused:
                game.state.quests.palace_refused = 1
                return told(game, texts.WRITTEN_PERMIT_REQUIRED)
            sentence.direction = Direction.NORD
        if {noun, noun2} & {Noun.TEMPEL, Noun.TREPPE}:
            return told(game, texts.NOTHING_FOR_YOU_IN_THE_TEMPLE)
    if sentence.direction == Direction.OST:
        return told(game, texts.NOTHING_FOR_YOU_IN_THE_TEMPLE)
    if verb in (Verb.ZEIGEN, Verb.GEBEN):
        audience = False
        if noun == Noun.WAECHTER:
            if not noun2:
                return told(game, texts.WHAT)
            audience = noun2 == Noun.AUDIENZ
        if not audience and noun == Noun.AUDIENZ:
            if not noun2:
                return told(game, texts.TO_WHOM)
            audience = noun2 == Noun.WAECHTER
        if audience:
            return hand_over_the_audience(game)
    if verb in (Verb.GRUESSEN, Verb.SPRECHEN, Verb.FRAGEN):
        if noun == Noun.WAECHTER and not noun2:
            return told(game, texts.WHICH_GUARD)
        temple_named = {noun, noun2} & {Noun.TEMPEL, Noun.TREPPE}
        if temple_named or {noun, noun2} & {Noun.PALAST, Noun.ZAUN}:
            return told(game, texts.GUARD_IGNORES_ME)
    return False


def hand_over_the_audience(game):
    if not things.is_at(game, SEAL_OF_AUDIENCE, Place.CARRIED):
        return told(game, texts.I_HAVE_NO_AUDIENCE)
    things.move(game, GRANTED_AUDIENCE, Place.CARRIED, 0)
    things.move(game, SEAL_OF_AUDIENCE, Place.OFFSTAGE, Place.CARRIED)
    return told(game, texts.GUARD_TAKES_THE_AUDIENCE)


def bribe_the_guard(game):
    """Enough money opens the way to the temple; trying with too little twice ends in jail."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    offered = signed(sentence.number)
    if not offered:
        return told(game, texts.NOT_ALL_OUR_MONEY_TO_THE_GUARD)
    if offered > party.gerfs:
        return told(game, texts.CANNOT_AFFORD_THAT)
    if offered < SMALLEST_BRIBE:
        if quests.bribes_too_small:
            arrest(game)
        quests.bribes_too_small += 1
        return told(game, texts.DO_NOT_TRY_THAT_AGAIN)
    quests.bribes_too_small = 0
    party.gerfs = signed(party.gerfs - sentence.number)
    game.tell(texts.GUARD_LETS_US_IN)
    daily.usher_out(game, TEMPLE, None)
    sentence.verb, sentence.word_count = Verb.SCHAUEN, 1
    temple(game, False)
    return False                        # the look around goes on


@room(TEMPLE)
def temple(game, been_here):
    """The priests of Relieh heal us once."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb = sentence.verb
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_TEMPLE)
            if not game.state.rooms[TEMPLE].visits & 0x0F and not quests.priests_blessed:
                game.tell(texts.THE_PRIESTS_SING)
                party.hp_1, party.hp_2 = party.hp_max_1, party.hp_max_2
            return contents(game)
        if describe(game, {Noun.TEMPEL: texts.LOOK_TEMPLE, Noun.PRIESTER: texts.LOOK_PRIESTS,
                           Noun.ALTAR: texts.LOOK_ALTAR}):
            return True
    if verb in (Verb.GRUESSEN, Verb.SPRECHEN, Verb.FRAGEN, Verb.BIETEN):
        return told(game, texts.PRIESTS_DO_NOT_HEAR_US)
    if verb == Verb.KAEMPFEN:
        quests.priests_blessed = 1
        return told(game, texts.HIGH_PRIEST_CURSES_US)
    if verb == Verb.VERLASSEN:
        sentence.direction = Direction.WEST
    return False


# ---- the alleys behind ------------------------------------------------------------------------

def alley_views(game, own):
    """The alleys between the wall and the courtyard share most of what there is to see."""
    return {Noun.FENSTER: pane(game, texts.NOT_PEEPING_INTO_HOUSES), Noun.TUERE: texts.LOOK_ORDINARY_DOORS,
            Noun.MANN: texts.NOBODY_HERE, Noun.FRAU: texts.NOBODY_HERE, **own}


@room(83)
def wall_alley(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.DARK_ALLEY_BY_THE_WALL, texts.SINISTER_ALLEY))
            return contents(game)
        if describe(game, alley_views(game, {
                Noun.WEG: texts.ALLEY_IN_THE_SHADOW, Noun.PFLASTER: texts.LOOK_ROUGH_PAVEMENT,
                Noun.PALAST: texts.NO_PALACE_FROM_HERE, Noun.TREPPE: texts.LOOK_RUSTY_STAIRS,
                Noun.HAUS: texts.LOOK_LIGHT_STONE_HOUSES})):
            return True
    if verb == Verb.GEHEN:
        if noun in (Noun.DORF, Noun.TUERE, Noun.MAUER):
            sentence.direction = Direction.OST
        elif noun == Noun.TREPPE:
            game.tell(texts.WELL_THEN)
            sentence.direction = Direction.HOCH
    return False


@room(84)
def shabby_alley(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.SHABBY_ALLEY, texts.FILTHY_ALLEY))
            return contents(game)
        if describe(game, alley_views(game, {
                Noun.WEG: texts.ALLEY_LEADS_NORTH, Noun.PFLASTER: texts.LOOK_ROUGH_PAVEMENT,
                Noun.PALAST: texts.IF_YOU_WANT_TO_SEE_THE_PALACE, Noun.TREPPE: texts.LOOK_CROOKED_STAIRS,
                Noun.HAUS: texts.LOOK_LIGHT_STONE_HOUSES})):
            return True
    if verb == Verb.GEHEN:
        if noun in (Noun.DORF, Noun.BRUNNEN):
            sentence.direction = Direction.NORD
        elif noun in (Noun.TREPPE, Noun.WEG):
            game.tell(texts.WELL_THEN)
            sentence.direction = Direction.RUNTER
    return False


@room(COURTYARD)
def courtyard(game, been_here):
    """A small yard with a well."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.ON_A_SMALL_YARD if day else texts.ON_A_DARK_YARD)
            if not been_here:
                game.tell(texts.SPLASHES_ME, companion(game))
                if quests.gultiba_quest == 2:
                    game.tell(texts.LOOK_THERE, companion(game))
            return contents(game)
        basin = texts.LOOK_DIRTY_BASIN if sentence.particle == Particle.IN else texts.LOOK_OLD_WELL
        if describe(game, alley_views(game, {
                Noun.WEG: texts.LOOK_SHABBY_ALLEY, Noun.PFLASTER: texts.LOOK_ROUGH_PAVEMENT,
                Noun.PALAST: texts.IF_YOU_WANT_TO_SEE_THE_PALACE, Noun.TREPPE: texts.STAIRS_BARELY_VISIBLE,
                Noun.DORF: texts.LOOK_SHABBY_HOUSES, Noun.WASSER: texts.LOOK_DIRTY_WATER,
                Noun.HAUS: texts.HOUSE_WITH_BARN_DOORS, Noun.BRUNNEN: basin})):
            return True
    if verb == Verb.FOLGEN:
        if not game.state.rooms[SMITHY].seen:
            return told(game, texts.WHERE_DOES_IT_COME_FROM)
        sentence.direction = Direction.WEST
    if verb == Verb.GEHEN:
        if noun == Noun.HAUS and not noun2:
            return told(game, texts.WHICH_HOUSE)
        walks_to(sentence, {Noun.GULTIBA: Direction.NORD, Noun.SCHMIEDE: Direction.WEST,
                            Noun.TREPPE: Direction.SUED})
        if noun == Noun.BRUNNEN:
            return told(game, texts.NOT_IN_THE_MOOD)
    if (verb == Verb.OEFFNEN and noun == Noun.TUERE
            and (sentence.direction == Direction.WEST or noun2 == Noun.SCHMIEDE)):
        if day and game.state.rooms[COURTYARD].ways[Direction.WEST - 1] == CLOSED_DOOR:
            set_ways(game, DOORS_OF_THE_SMITHY, OPEN_DOOR)
            return told(game, texts.I_OPEN_THE_GATES)
        return told(game, texts.DOOR_IS_LOCKED_AT_NIGHT)
    if verb in (Verb.WERFEN, Verb.LEGEN) and noun == Noun.GELD and noun2 == Noun.BRUNNEN:
        sentence.number = sentence.number or 1
        amount = sentence.number
        if party.gerfs < signed(amount):
            return told(game, texts.NOT_ENOUGH_FOR_THIS_FUN)
        party.gerfs = signed(party.gerfs - amount)
        game.tell(texts.I_THROW_GERFS_INTO_THE_WELL, amount)
        return told(game, texts.PEOPLE_COME_RUNNING)
    return False


@room(87)
def wall_dead_end(game, been_here):
    sentence = game.sentence
    if sentence.verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.BLIND_ALLEY, texts.DARK_BLIND_ALLEY))
            return contents(game)
        if describe(game, {Noun.MAUER: texts.LOOK_ROUGH_WALL, Noun.FENSTER: texts.NO_WINDOWS_HERE,
                           Noun.TUERE: texts.NO_DOORS_HERE}):
            return True
    return False


# ---- Nichidor's smithy ------------------------------------------------------------------------

def training_price(game):
    """The sword has its price; a lesson costs the more the stronger one is."""
    if game.state.quests.smith_state == PRICE_NAMED:
        return SWORD_PRICE
    return (game.state.party.strength_smirga * 10 + 30) % 0x10000


def take_the_scales(game):
    things.move(game, SCALES, Place.IN_HANDS_OF + Person.NICHIDOR, Place.CARRIED)


def give_back_the_scales(game):
    things.move(game, SCALES, Place.CARRIED, Place.IN_HANDS_OF + Person.NICHIDOR)
    game.state.quests.smith_state = SCALES_TAKEN_BACK
    return told(game, texts.IF_THAT_IS_SO)


@room(SMITHY)
def nichidors_smithy(game, been_here):
    """Nichidor trains us and forges a sword from dragon scales."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    price = training_price(game)
    quests.sword_price = price
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_CITY_SMITHY if been_here else texts.WE_ENTER_THE_HALL)
            game.tell(texts.EYES_GET_USED_TO_THE_LIGHT if been_here else texts.A_STRONG_MAN)
            return contents(game)
        water = texts.LOOK_BRIMMING_BUCKET if sentence.particle == Particle.IN else texts.LOOK_HEAVY_WOODEN_BUCKET
        if describe(game, {
                Noun.FENSTER: texts.NO_WINDOWS, Noun.TUERE: texts.LOOK_TWO_WINGED_GATE,
                Noun.WASSER: texts.LOOK_FULL_BUCKET_RIM, Noun.EIMER: water,
                Noun.FEUERSTELLE: texts.LOOK_FLICKERING_FLAMES, Noun.KAMIN: texts.LOOK_FLICKERING_FLAMES,
                Noun.AMBOSS: texts.LOOK_SCARRED_ANVIL}):
            return True
    if ((verb == Verb.GEHEN and sentence.particle == Particle.AUS) or verb == Verb.VERLASSEN
            or sentence.direction == Direction.OST):
        sentence.direction = Direction.OST
        quests.nichidor_helped = 0
    if verb == Verb.TRINKEN and Noun.WASSER in (noun, noun2):
        flask = "water_smirga" if smirga_leads(game) else "water_aszhanti"
        if getattr(party, flask) > STILL_WATERSKIN:
            return told(game, texts.TOO_DISGUSTING_TO_DRINK)
        setattr(party, flask, FULL_FLASK)
        return told(game, texts.I_DRINK_THE_COOLING_WATER)
    if verb == Verb.BEZAHLEN:
        verb, noun = Verb.GEBEN, Noun.GELD
        sentence.number = price
    if verb == Verb.GEBEN:
        if Noun.GELD in (noun, noun2):
            return pay_nichidor(game, price)
        if Noun.SCHUPPEN in (noun, noun2):
            return give_the_scales(game)
        return told(game, texts.NO_THANKS)
    if verb == Verb.MACHEN and noun == Noun.SCHILD:
        verb = Verb.GRUESSEN
    if verb in (Verb.GRUESSEN, Verb.FRAGEN, Verb.BITTEN):
        if {noun, noun2} & {Noun.SCHILD, Noun.AGITOR} and ask_about_the_sword(game):
            return True
        if Noun.PREIS in (noun, noun2):
            if quests.smith_state == PRICE_NAMED:
                return told(game, texts.STILL_500_GERFS)
            return told(game, texts.THAT_COSTS_YOU, price)
        if Noun.UNTERRICHT in (noun, noun2):
            verb, noun = Verb.NEHMEN, Noun.UNTERRICHT
        if sentence.answer == 2:
            if quests.smith_state == PRICE_NAMED:
                return give_back_the_scales(game)
            return told(game, texts.AS_YOU_LIKE)
        if sentence.answer == 1:
            if quests.smith_state == PRICE_NAMED:
                return told(game, texts.GIVE_ME_THE_500)
            verb, noun = Verb.NEHMEN, Noun.UNTERRICHT
    if verb == Verb.NEHMEN:
        if noun == Noun.SCHUPPEN and quests.smith_state in (SCALES_SHOWN, PRICE_NAMED):
            return give_back_the_scales(game)
        if noun == Noun.UNTERRICHT:
            if quests.smith_state == PRICE_NAMED:
                return told(game, texts.NICHIDOR_IS_ANNOYED)
            if signed(quests.smith_busy_until) > signed(game.state.clock.day):
                return told(game, texts.SORRY_FRIENDS)
            return told(game, texts.THAT_COSTS_YOU, price)
    return False


def pay_nichidor(game, price):
    """For the sword or for a lesson."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    day = game.state.clock.day
    sentence.number = amount = sentence.number or price
    if quests.smith_state == PRICE_NAMED:
        if party.gerfs < SWORD_PRICE:
            return told(game, texts.CHECK_YOUR_FINANCES)
        if signed(amount) < SWORD_PRICE:
            return told(game, texts.NO_HAGGLING)
        party.gerfs = signed(party.gerfs - amount)
        quests.smith_state = FORGING
        quests.sword_ready_day = day + SEVERAL_DAYS
        return shown_out(game, AT_THE_COURTYARD, texts.TOO_MUCH_WORK, SEVERAL_DAYS)
    if signed(quests.smith_busy_until) > signed(day):
        return told(game, texts.SORRY_FRIENDS)
    if party.gerfs < signed(price):
        return told(game, texts.NOT_ENOUGH_MONEY)
    if signed(amount) < signed(price):
        return shown_out(game, AT_THE_COURTYARD, texts.NO_DEAL)
    party.gerfs = signed(party.gerfs - amount)
    party.strength_aszhanti += 2
    party.strength_smirga += 7
    quests.nichidor_helped = 1
    quests.smith_busy_until = day + TRAINING_DAYS
    return shown_out(game, AT_THE_COURTYARD,
                     texts.TRAINING_FOR_ASZHANTI if smirga_leads(game) else texts.TRAINING_FOR_ME)


def give_the_scales(game):
    quests = game.state.quests
    if not things.is_at(game, SCALES, Place.CARRIED):
        handling.say_not_carried(game, game.data.things[SCALES], game.state.things[SCALES])
        return True
    quests.nichidor_visits = 0
    take_the_scales(game)
    quests.smith_state = PRICE_NAMED if quests.smith_state == SCALES_TAKEN_BACK else SCALES_SHOWN
    return told(game, texts.NICHIDOR_TAKES_THE_SCALES if quests.smith_state == SCALES_SHOWN
                else texts.STILL_500_GERFS)


def ask_about_the_sword(game):
    """True if Nichidor has something to say about it."""
    quests, day = game.state.quests, game.state.clock.day
    quests.nichidor_visits = 0
    if things.is_at(game, SCALES, Place.CARRIED):
        take_the_scales(game)
        quests.smith_state = PRICE_NAMED if quests.smith_state == SCALES_TAKEN_BACK else SCALES_SHOWN
    stage = quests.smith_state
    if stage == NOTHING_ORDERED:
        return told(game, texts.CANNOT_HELP_YOU_THERE)
    if stage == SCALES_SHOWN:
        quests.smith_state = PRICE_NAMED
        return told(game, texts.AN_UNUSUAL_WISH)
    if stage == PRICE_NAMED:
        return told(game, texts.STILL_500_GERFS)
    if stage == FORGING and signed(day) < signed(quests.sword_ready_day):
        return told(game, texts.NOT_FINISHED_YET, (quests.sword_ready_day - day) % 0x10000)
    if stage in (FORGING, SWORD_DUE):
        quests.smith_state = SWORD_HANDED_OVER
        things.move(game, GOLD, Place.CARRIED, 0)
        things.move(game, SCALES, Place.LOST, Place.IN_HANDS_OF + Person.NICHIDOR)
        return told(game, texts.NICHIDOR_HANDS_OVER_HIS_WORK)
    if stage == SWORD_HANDED_OVER:
        return told(game, texts.NICHIDORS_EYES_SHINE)
    if stage == SCALES_TAKEN_BACK:
        return told(game, texts.IF_YOU_CHANGE_YOUR_MIND)
    return False


# ---- Gultiba's bedroom ------------------------------------------------------------------------

def the_man_leaves(game, standing, stage, said):
    quests = game.state.quests
    quests.gultiba_timer = NEVER
    game.state.party.reputation += standing
    quests.gultiba_quest = stage
    things.move(game, 0, Place.OFFSTAGE, Place.CARRIED)     # the key
    set_ways(game, DOORS_OF_THE_BEDROOM, LOCKED_DOOR)
    return shown_out(game, AT_THE_COURTYARD, said)


@room(BEDROOM)
def gultibas_bedroom(game, been_here):
    """The frightened man and Gultiba's wife."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    bids_him_go = noun == Noun.MANN and sentence.verb2 == Verb.GEHEN
    if quests.awaiting_answer or (verb == Verb.GRUESSEN and sentence.answer) or bids_him_go:
        quests.awaiting_answer = 0
        if sentence.answer == 1 or bids_him_go:
            return the_man_leaves(game, 2, 3, texts.THE_MAN_RUNS_AWAY)
        return told(game, texts.I_PUSH_HIM_BACK)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_GULTIBAS_BEDROOM if been_here else texts.WE_SNEAK_INTO_THE_HOUSE)
            return contents(game)
        peeping = sentence.particle in (Particle.AUS, Particle.DURCH)
        if describe(game, {
                Noun.FRAU: texts.LOOK_COWERING_WOMAN, Noun.MANN: texts.LOOK_FEEBLE_MAN,
                Noun.BETT: texts.LOOK_FOUR_POSTER,
                Noun.FENSTER: texts.OUT_OF_THE_BEDROOM_WINDOW if peeping else texts.LOOK_GLAZED_WINDOW}):
            return True
    if verb == Verb.NEHMEN and noun == Noun.FRAU:
        return told(game, texts.DO_NOT_TAKE_ADVANTAGE)
    if verb in (Verb.GRUESSEN, Verb.FRAGEN, Verb.SPRECHEN) and noun == Noun.MANN:
        return told(game, texts.MAN_IS_TOO_EXCITED)
    if verb == Verb.KAEMPFEN and noun == Noun.MANN:
        return the_man_leaves(game, -2, 4, texts.THE_MAN_PULLS_A_FACE)
    return False


# ---- outside the city -------------------------------------------------------------------------

@room(91)
def meadow(game, been_here):
    """A wide meadow with creatures and puddles."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    bushes = of_day(game, texts.LOOK_THICK_BUSHES, texts.LOOK_DARK_SHADOWS)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_day(game, texts.MEADOW_BY_DAY, texts.MEADOW_BY_NIGHT))
            return contents(game)
        if noun == Noun.INSEKTEN:
            return told(game, texts.NO_INSECT_EXPERT, companion(game))
        if describe(game, {
                Noun.WEG: texts.LOOK_SELDOM_USED_PATH, Noun.PFUETZE: texts.LOOK_PUDDLES,
                Noun.FLATTLER: texts.LOOK_FLUTTERERS, Noun.BLUME: texts.NO_FLOWER_EXPERT,
                Noun.WIESE: texts.LOOK_PICTURE_BOOK_MEADOW, Noun.TROETE: texts.LOOK_TOOTERS,
                Noun.SCHLAMMWESEN: texts.LOOK_MUD_CREATURES, Noun.FLUSS: texts.LOOK_RAGING_RIVER,
                Noun.BAUM: bushes, Noun.KLEBER: texts.THE_GLUE_IS_LONG_GONE}):
            return True
    if verb in (Verb.GEHEN, Verb.SPRINGEN):
        if noun == Noun.PFUETZE:
            return told(game, texts.LOOK_PUDDLES)
        if noun in (Noun.BAUM, Noun.SCHATTEN):
            return told(game, bushes)
    if verb == Verb.FOLGEN and noun == Noun.WEG and not sentence.direction:
        sentence.direction = Direction.SUED if things.is_at(game, SCROLL, Place.CARRIED) else Direction.NORD
        follow_the_path(game, sentence.direction)
    return False
