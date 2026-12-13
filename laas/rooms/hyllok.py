"""Hyllok, the home village, and the hills around it (rooms 1 to 10, 23 and 67)."""
from .. import daily, handling, health, texts, things
from ..ids import Direction, Noun, Particle, Person, Place, ThingState, Verb
from ..overview import CLOSED_DOOR
from .base import add_gerfs, companion, contents, describe, looking_around, room, walks_to

NIGHT = 128                     # `Clock.daytime` from which it is dark
FULL_FLASK = 100
TAP_TURNS = 2                   # commands the pumped water keeps running
WATER, TORCH, SMALL_ARMOUR, SMALL_SWORD, DRAGON_BLOOD, SCALES, SALAMI = 3, 5, 32, 33, 35, 214, 224    # things
SMITH_HOLDS = Place.IN_HANDS_OF + Person.FOROLL
PANTRY, WELL_BOTTOM = 8, 9      # rooms
SALAMI_HANGING, SALAMI_PACKED = 0x1E, 0x16      # its `ThingState`
SWORD_PRICE, LESSON_PRICE = 7, 3
STILL_WATERSKIN = 10            # one does not drink the cooling water with more than this left
QUIVER_COINS = 5
FIRST_SPELLS = 3                # bits of `Party.known_spells`
RELATIVES = (Noun.SKLAR, Noun.HAR, Noun.PHIRA, Noun.AGIMA)


def by_day(game):
    return game.state.clock.daytime < NIGHT


def told(game, text, *values):
    game.tell(text, *values)
    return True


def smirga_leads(game):
    return game.state.party.leader == Noun.SMIRGA


def signed(value):
    return (value + 0x8000) % 0x10000 - 0x8000


def of_hero(game, smirga, aszhanti):
    """The text for whoever of the two leads."""
    return smirga if smirga_leads(game) else aszhanti


def peeping(sentence):
    return sentence.particle in (Particle.AUS, Particle.DURCH)


def names_room_of(sentence, relatives):
    """"gehe zu Phira ins Zimmer" and the like."""
    noun, noun2 = sentence.noun, sentence.noun2
    return (noun == Noun.SCHLAFZIMMER or (noun == Noun.ZIMMER and noun2 in relatives)
            or (noun2 == Noun.ZIMMER and noun in relatives))


# ---- the two houses ---------------------------------------------------------------------------

@room(1)
def parents_house(game, been_here):
    sentence, party = game.sentence, game.state.party
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not day:
                game.tell(of_hero(game, texts.ASZHANTIS_PARENTS_HOUSE_BY_NIGHT, texts.MY_PARENTS_HOUSE_BY_NIGHT))
                game.tell(texts.COSY_ROOM)
                return contents(game)
            game.tell(of_hero(game, texts.ASZHANTIS_PARENTS_HOUSE, texts.MY_PARENTS_HOUSE))
            game.tell(texts.PARENTS_AT_THE_TABLE)
            game.tell(of_hero(game, texts.PASSAGE_TO_ASZHANTIS_ROOM, texts.PASSAGE_TO_MY_ROOM))
            game.tell(texts.DRESSED_FOR_CLEANING)
            if not been_here:
                return told(game, texts.SKLAR_INVITES_US)
            game.state.persons[Person.SKLAR].room = 1
            return contents(game)
        if describe(game, {
                Noun.TISCH: texts.LOOK_WOODEN_KITCHEN_TABLE, Noun.KAFFEE: texts.LOOK_COFFEE,
                Noun.STUHL: texts.LOOK_WOODEN_CHAIRS, Noun.GARDINE: texts.LOOK_CURTAINS, Noun.BROT: texts.LOOK_ROLLS,
                Noun.EI: texts.LOOK_EGG, Noun.SCHEMEL: texts.LOOK_FOOTSTOOL, Noun.LATSCHEN: texts.LOOK_SLIPPERS,
                Noun.DURCHGANG: texts.LOOK_NARROW_PASSAGE,
                Noun.FENSTER: texts.I_PEEK_THROUGH_THE_CURTAINS if peeping(sentence) else texts.LOOK_BARRED_WINDOWS,
                Noun.TUERE: parents_door(sentence)}):
            return True
    if verb == Verb.TRINKEN and noun == Noun.KAFFEE:
        if smirga_leads(game):
            party.water_smirga = FULL_FLASK
        else:
            party.water_aszhanti = FULL_FLASK
        return told(game, texts.SLURP)
    if verb == Verb.GEHEN:
        if noun == Noun.DORF:
            sentence.direction = Direction.SUED
        elif names_room_of(sentence, RELATIVES):
            sentence.direction = Direction.WEST
        else:
            walks_to(sentence, {Noun.DURCHGANG: Direction.NORD, Noun.ASZHANTI: Direction.NORD,
                                Noun.ANBAU: Direction.NORD, Noun.ZIMMER: Direction.NORD,
                                Noun.HUHN: Direction.SUEDOST})
    if sentence.direction == Direction.WEST:
        return told(game, texts.PHIRA_KEEPS_US_OUT if day else texts.PARENTS_ARE_ASLEEP)
    return False


def parents_door(sentence):
    """Which of the three doors is meant."""
    if sentence.noun2 == Noun.HUHN or sentence.direction == Direction.SUEDOST:
        return texts.LOOK_SLATTED_DOOR
    if sentence.noun2 in (Noun.RUECKEN, Noun.DORF) or sentence.direction == Direction.SUED:
        return texts.LOOK_FRONT_DOOR_WITH_PANE
    if sentence.noun2 == Noun.SCHLAFZIMMER or sentence.direction == Direction.WEST:
        return texts.LOOK_NORMAL_DOOR
    return texts.WHICH_DOOR


@room(2)
def kitchen(game, been_here):
    """Living room of Smirga's parents, with the pump."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if quests.tap_turns:
        quests.tap_turns -= 1
        if not quests.tap_turns:
            things.move(game, WATER, Place.OFFSTAGE, game.state.room)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not day:
                game.tell(of_hero(game, texts.MY_PARENTS_KITCHEN_BY_NIGHT, texts.SMIRGAS_PARENTS_KITCHEN_BY_NIGHT))
                game.tell(texts.TIDY_ROOM_BY_NIGHT)
                return contents(game)
            if not been_here:
                game.tell(of_hero(game, texts.MY_MOTHER_IS_CLEANING, texts.SMIRGAS_MOTHER_IS_CLEANING))
                game.tell(texts.SHE_NOTICES_US)
                game.state.persons[Person.HAR].room = 2
            game.tell(texts.TIDY_ROOM)
            game.tell(of_hero(game, texts.MY_MOTHER_CORRECTS_ME, texts.SMIRGAS_MOTHER_CORRECTS_HIM))
            if not been_here:
                return told(game, texts.THE_HEAVY_DOOR_OPENS)
            return contents(game)
        if describe(game, {
                Noun.TISCH: texts.LOOK_WOODEN_KITCHEN_TABLE, Noun.STUHL: texts.LOOK_WOODEN_CHAIRS,
                Noun.GARDINE: texts.LOOK_CURTAINS, Noun.SPUELE: texts.LOOK_SINK, Noun.BLUME: texts.LOOK_DRIED_FLOWERS,
                Noun.DURCHGANG: texts.LOOK_NARROW_PASSAGE,
                Noun.FENSTER: texts.I_PEEK_THROUGH_THE_CURTAINS if peeping(sentence) else texts.LOOK_BARRED_WINDOWS,
                Noun.TUERE: kitchen_door(sentence)}):
            return True
    if verb == Verb.PUMPEN:
        quests.tap_turns = TAP_TURNS
        things.move(game, WATER, game.state.room, 0)
        return told(game, texts.I_PUMP_WILDLY)
    if verb == Verb.GEHEN:
        if noun == Noun.SPEISEKAMMER:
            sentence.direction = Direction.NORD
        elif names_room_of(sentence, RELATIVES):
            sentence.direction = Direction.WEST
        else:
            walks_to(sentence, {Noun.TREPPE: Direction.HOCH, Noun.SMIRGA: Direction.HOCH,
                                Noun.ZIMMER: Direction.HOCH, Noun.DORF: Direction.OST})
    if sentence.direction == Direction.WEST:
        return told(game, texts.AGIMA_KEEPS_US_OUT if day else texts.AGIMA_AND_HAR_ARE_ASLEEP)
    return False


def kitchen_door(sentence):
    if sentence.noun2 in (Noun.RUECKEN, Noun.DORF) or sentence.direction == Direction.OST:
        return texts.LOOK_MASSIVE_FRONT_DOOR
    if (sentence.noun2 in (Noun.SCHLAFZIMMER, Noun.SPEISEKAMMER)
            or sentence.direction in (Direction.WEST, Direction.NORD)):
        return texts.LOOK_NORMAL_DOOR
    return texts.SAY_WHICH_DOOR


# ---- Foroll's smithy --------------------------------------------------------------------------

def hand_over_the_weapons(game):
    for thing in (SMALL_SWORD, SMALL_ARMOUR):
        things.move(game, thing, Place.CARRIED, SMITH_HOLDS)


@room(3)
def smithy(game, been_here):
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(texts.THE_SMITHY_DOOR_CREAKS)
                return told(game, texts.IN_FOROLLS_SMITHY_AT_FIRST)
            game.tell(texts.IN_FOROLLS_SMITHY)
            return contents(game)
        water = texts.LOOK_ICY_WATER if sentence.particle == Particle.IN else texts.LOOK_WOODEN_BUCKET
        if describe(game, {
                Noun.EIMER: water, Noun.AMBOSS: texts.LOOK_ANVIL, Noun.FEUERSTELLE: texts.LOOK_FLAMES,
                Noun.KETTE: texts.LOOK_HEAVY_CHAIN, Noun.HAMMER: texts.LOOK_HAMMER, Noun.EISEN: texts.LOOK_IRON,
                Noun.KAMIN: texts.LOOK_FORGE_FIRE}):
            return True
    scales_named = Noun.SCHUPPEN in (noun, noun2)
    if verb in (Verb.NEHMEN, Verb.BITTEN):
        if noun == Noun.EIS:
            return told(game, texts.ICE_MELTS)
        if scales_named and quests.scales_with_smith == 1:
            things.move(game, SCALES, Place.CARRIED, SMITH_HOLDS)
            quests.scales_with_smith = 0
            return told(game, texts.HERE_ARE_THE_SCALES)
        return told(game, texts.LEAVE_THAT_ALONE)
    if verb == Verb.BEZAHLEN:
        verb, noun = Verb.GEBEN, Noun.GELD
        sentence.number = SWORD_PRICE
    if verb == Verb.GEBEN:
        if Noun.GELD in (noun, noun2):
            return pay_the_smith(game)
        if scales_named:
            if not things.is_at(game, SCALES, Place.CARRIED):
                handling.say_not_carried(game, game.data.things[SCALES], game.state.things[SCALES])
                return True
            things.move(game, SCALES, SMITH_HOLDS, Place.CARRIED)
            quests.scales_with_smith = 1
            return told(game, texts.YOU_HAVE_THE_SCALES)
        return told(game, texts.NO_THANKS)
    if verb == Verb.TRINKEN and Noun.WASSER in (noun, noun2):
        flask = "water_smirga" if smirga_leads(game) else "water_aszhanti"
        if getattr(party, flask) > STILL_WATERSKIN:
            return told(game, texts.TOO_DISGUSTING_TO_DRINK)
        setattr(party, flask, FULL_FLASK)
        return told(game, texts.I_DRINK_THE_COOLING_WATER)
    if (verb in (Verb.GRUESSEN, Verb.FRAGEN, Verb.MACHEN) and Noun.SCHILD in (noun, noun2)
            and quests.scales_with_smith):
        return told(game, texts.FOROLL_CANNOT_HELP)
    if (verb == Verb.SCHLIESSEN and noun == Noun.ABZUG) or (verb in (Verb.ZIEHEN, Verb.BEWEGEN) and noun == Noun.KETTE):
        health.wound(game, 1, party.leader)
        return told(game, texts.I_BURN_MY_FINGERS)
    if verb == Verb.OEFFNEN and noun == Noun.ABZUG:
        return told(game, texts.FLUE_ALREADY_OPEN)
    if verb == Verb.GEHEN and noun == Noun.DORF:
        sentence.direction = Direction.NORDOST
    return False


def pay_the_smith(game):
    """Without a number he takes all we have."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    if quests.foroll_paid:
        return told(game, texts.FOROLL_HAS_BEEN_PAID)
    if party.gerfs < SWORD_PRICE:
        return told(game, texts.NOT_ENOUGH_FOR_FOROLL)
    if not sentence.number:
        if party.gerfs != SWORD_PRICE:
            quests.foroll_paid = 1
            party.gerfs = 0
            hand_over_the_weapons(game)
            return told(game, texts.FOROLL_TAKES_ALL)
        sentence.number = SWORD_PRICE
    elif signed(sentence.number) < SWORD_PRICE:
        return told(game, texts.FOROLL_THROWS_US_OUT)
    quests.foroll_paid = 1
    party.gerfs = signed(party.gerfs - sentence.number)
    hand_over_the_weapons(game)
    return told(game, texts.FOROLL_HANDS_OVER)


# ---- Mygra ------------------------------------------------------------------------------------

@room(4)
def mygras_house(game, been_here):
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    blood_gone = not things.is_at(game, DRAGON_BLOOD, game.state.room)
    blood_named = noun in (Noun.DRACHENBLUT, Noun.DRACHE)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if party.infection:
                party.infection = 0
                game.tell(texts.MYGRA_HEALS_THE_POISON)
            if not been_here:
                game.tell(texts.WE_ENTER_MYGRAS_HOUSE)
                game.tell(of_hero(game, texts.ASZHANTI_GREETS_MYGRA, texts.I_GREET_MYGRA))
                return told(game, texts.MYGRA_ASKS_WHY)
            game.tell(texts.IN_MYGRAS_HOUSE)
            if not blood_gone:
                game.tell(texts.POOL_OF_DARK_LIQUID)
            return contents(game)
        mirror = texts.I_SEE_MYSELF if sentence.particle == Particle.IN else texts.LOOK_CRACKED_MIRROR
        blood = texts.NO_BLOOD_LEFT if blood_gone else texts.LOOK_DRAGON_BLOOD
        if describe(game, {
                Noun.SPIEGEL: mirror, Noun.TISCH: texts.LOOK_NOTES if blood_gone else texts.LOOK_NOTES_AND_BLOOD,
                Noun.DRACHENBLUT: blood, Noun.DRACHE: blood, Noun.GLASKOLBEN: texts.LOOK_GLASSWARE,
                Noun.FLUESSIGKEIT: texts.LOOK_LIQUIDS, Noun.REAGENZIEN: texts.LOOK_LIQUIDS,
                Noun.BODEN: texts.LOOK_BROKEN_GLASS, Noun.TUERE: texts.LOOK_MYGRAS_DOOR,
                Noun.REGAL: texts.LOOK_MYGRAS_SHELVES, Noun.SCHRANK: texts.LOOK_CUPBOARDS,
                Noun.BUCH: texts.LOOK_TEXTBOOKS, Noun.KRAEUTER: texts.CANNOT_NAME_THE_HERBS,
                Noun.KOERBE: texts.LOOK_BASKETS}):
            return True
    if verb == Verb.WARTEN:
        return True
    if verb == Verb.NEHMEN:
        if noun in (Noun.REAGENZIEN, Noun.FLUESSIGKEIT):
            return told(game, texts.WHAT_IF_IT_IS_ACID)
        if blood_named and blood_gone:
            return told(game, texts.THE_BLOOD_IS_GONE)
        if noun == Noun.BUCH:
            return told(game, texts.LEAVE_THE_BOOK)
    if verb == Verb.TRINKEN and blood_named:
        if blood_gone:
            return told(game, texts.NO_BLOOD_LEFT)
        return lick_the_blood(game)
    if verb == Verb.BEZAHLEN:
        verb = Verb.GEBEN
        sentence.noun2 = Noun.GELD
        sentence.number = LESSON_PRICE
    if verb == Verb.GEBEN and Noun.GELD in (noun, sentence.noun2):
        return pay_for_the_lesson(game)
    if verb == Verb.GEHEN and noun == Noun.DORF:
        sentence.direction = Direction.NORD
    if verb == Verb.OEFFNEN and noun == Noun.TUERE and sentence.direction == Direction.SUED:
        if not quests.mygra_anger:
            quests.mygra_anger = 1
            return told(game, texts.MYGRA_DOES_NOT_WANT_THAT)
        quests.mygra_anger = 2
        health.heal(game, -1, party.leader)
        return told(game, texts.MYGRA_SPINS_AROUND, companion(game))
    if verb == Verb.ENTSCHULDIGEN and quests.mygra_anger == 2:
        quests.mygra_anger = 0
        return told(game, texts.MYGRA_CALMS_DOWN)
    return False


def lick_the_blood(game):
    party = game.state.party
    things.move(game, DRAGON_BLOOD, Place.OFFSTAGE, game.state.room)
    if smirga_leads(game):
        party.hp_max_2 += 5
        party.water_smirga = FULL_FLASK
    else:
        party.hp_max_1 += 5
        party.water_aszhanti = FULL_FLASK
    return told(game, texts.I_LICK_THE_BLOOD)


def pay_for_the_lesson(game):
    """Mygra teaches the first two spells."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    if quests.mygra_taught:
        return told(game, texts.MYGRA_CANNOT_HELP_FURTHER)
    if not sentence.number:
        if party.gerfs < LESSON_PRICE:
            return told(game, texts.CANNOT_AFFORD_MYGRA)
        game.tell(texts.MYGRA_THANKS_US if party.gerfs == LESSON_PRICE else texts.MYGRA_TAKES_ONLY_THREE)
    else:
        amount = signed(sentence.number)
        if amount > party.gerfs:
            return told(game, texts.TOO_LITTLE_MONEY_FOR_THAT)
        if amount < LESSON_PRICE:
            return told(game, texts.MYGRA_WANTS_THREE)
        game.tell(texts.MYGRA_THANKS_US)
    party.gerfs = signed(party.gerfs - LESSON_PRICE)
    quests.mygra_taught = 1
    party.known_spells |= FIRST_SPELLS
    party.magic_level += 2
    return told(game, of_hero(game, texts.MYGRA_TEACHES_ASZHANTI, texts.MYGRA_TEACHES_ME))


# ---- the rooms of the houses ------------------------------------------------------------------

@room(5)
def chicken_coop(game, been_here):
    sentence = game.sentence
    if sentence.verb != Verb.SCHAUEN:
        return False
    if looking_around(sentence):
        game.tell(texts.IN_THE_CHICKEN_COOP)
        return contents(game)
    return describe(game, {Noun.HUHN: texts.CHICKENS_CALMED_DOWN, Noun.BODEN: texts.LOOK_COOP_FLOOR})


@room(6)
def own_room(game, been_here):
    """Aszhanti's chamber with the drawer holding the savings."""
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    reading = of_hero(game, texts.CANNOT_READ_THAT, texts.MY_FAILED_SPELL)
    savings = quests.unread_start_value
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_hero(game, texts.ASZHANTIS_CHAMBER, texts.MY_CHAMBER))
            game.tell(texts.DIM_LIGHT_FROM_THE_NORTH)
            if not smirga_leads(game) and not been_here:
                game.tell(texts.I_MADE_THEM_MYSELF)
            return contents(game)
        if describe(game, {
                Noun.SYMBOL: reading,
                Noun.BETT: texts.NOTHING_UNDERNEATH if sentence.particle == Particle.UNTER else texts.LOOK_WOODEN_BED,
                Noun.FENSTER: texts.LOOK_OUT_OF_THE_NARROW_WINDOW if peeping(sentence) else texts.LOOK_SMALL_WINDOW,
                Noun.PAPIER: texts.LOOK_CRUMPLED_SHEETS, Noun.BLAETTER: texts.LOOK_CRUMPLED_SHEETS,
                Noun.SCHEMEL: texts.LOOK_SHOE_STOOL, Noun.KISSEN: texts.LOOK_PILLOW,
                Noun.DECKE: texts.WHICH_CEILING_OR_BLANKET, Noun.BUCH: texts.LOOK_VARIOUS_BOOKS,
                Noun.ZIMMERDECKE: texts.NOTHING_ON_THE_CEILING}):
            return True
        if noun == Noun.SCHUBLADE:
            if sentence.particle != Particle.IN:
                return told(game, texts.LOOK_SMALL_DRAWER)
            if not quests.drawer_open:
                return told(game, texts.DRAWER_IS_SHUT)
            if savings:
                return told(game, texts.GERFS_IN_THE_DRAWER, savings)
    if verb == Verb.LESEN:
        if noun in (Noun.PAPIER, Noun.SYMBOL, Noun.BLAETTER):
            return told(game, reading)
        if noun == Noun.BUCH:
            return told(game, texts.NO_TIME_FOR_BOOKS)
    if verb == Verb.OEFFNEN and noun == Noun.SCHUBLADE:
        if quests.drawer_open:
            return told(game, texts.DRAWER_STILL_OPEN)
        quests.drawer_open = 1
        if not savings:
            return told(game, texts.DRAWER_IS_EMPTY)
        game.tell(texts.I_OPEN_THE_DRAWER, savings)
        return told(game, of_hero(game, texts.ASZHANTIS_SAVINGS, texts.MY_SAVINGS))
    if verb == Verb.SCHLIESSEN and noun == Noun.SCHUBLADE:
        if not quests.drawer_open:
            return told(game, texts.DRAWER_ALREADY_SHUT)
        quests.drawer_open = 0
        return told(game, texts.I_SHUT_THE_DRAWER)
    if verb == Verb.BEWEGEN and noun == Noun.BETT:
        return told(game, texts.NOTHING_BEHIND_THE_BED)
    if verb == Verb.NEHMEN:
        if noun in (Noun.PAPIER, Noun.BLAETTER):
            return told(game, texts.FAILED_SPELLS_ARE_USELESS)
        if noun == Noun.BUCH:
            return told(game, texts.I_KNOW_MY_BOOKS)
        if noun == Noun.GELD and savings:
            sentence.number = sentence.number or savings
            amount = signed(sentence.number)
            if amount > signed(savings):
                return told(game, texts.NOT_THAT_MUCH_THERE)
            add_gerfs(game, amount)
            game.tell(texts.NOW_WE_HAVE_GERFS, amount)
            quests.unread_start_value = (savings - sentence.number) % 0x10000
            return False                # taking goes on
    if verb in (Verb.GEHEN, Verb.SETZEN):
        if noun == Noun.BETT:
            party.seated_on = Noun.BETT
            return told(game, texts.I_LIE_IN_THE_BED)
        walks_to(sentence, {Noun.ZIMMER: Direction.SUED})
    return False


@room(7)
def smirgas_room(game, been_here):
    """Upstairs: the quiver with the coins and a chest of drawers."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    smirga = smirga_leads(game)
    inside = sentence.particle == Particle.IN
    quiver_full = not quests.quiver_taken
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(of_hero(game, texts.MY_ROOM_UPSTAIRS, texts.SMIRGAS_ROOM_UPSTAIRS))
            game.tell(texts.COSY_ALL_THE_SAME)
            game.tell(texts.SMIRGAS_QUIVER_HANGS_THERE if smirga else texts.MY_QUIVER_HANGS_THERE)
            if not smirga and not been_here:
                game.tell(texts.SMIRGA_LOVES_CLUTTER)
            return contents(game)
        if inside:
            quiver = texts.COINS_IN_THE_QUIVER if quiver_full else texts.QUIVER_LOOKS_EMPTY
        else:
            quiver = of_hero(game, texts.QUIVER_FROM_MY_FATHER, texts.QUIVER_FROM_SMIRGAS_FATHER)
        seen = {
            Noun.BILD: of_hero(game, texts.MY_PICTURE, texts.SMIRGAS_PICTURE),
            Noun.BETT: texts.NOTHING_UNDERNEATH if sentence.particle == Particle.UNTER else texts.LOOK_WOODEN_BED,
            Noun.FENSTER: texts.LOOK_LATER_WINDOW if peeping(sentence) else texts.NOTHING_OF_INTEREST_OUTSIDE,
            Noun.KOECHER: quiver, Noun.TREKSIS: texts.LOOK_TREKSIS, Noun.KRIEGER: texts.LOOK_WARRIOR,
            Noun.FELLE: texts.LOOK_FURS, Noun.PFEILE: texts.LOOK_DARTS}
        if inside and not quests.dresser_open:
            seen[Noun.SCHUBLADE] = seen[Noun.KOMMODE] = texts.DRESSER_IS_SHUT
        if describe(game, seen):
            return True
    if verb == Verb.NEHMEN and noun == Noun.KOECHER:
        return told(game, texts.SMIRGA_STOPS_ME if quiver_full and not smirga else texts.LEAVE_THE_QUIVER)
    if noun in (Noun.KOMMODE, Noun.SCHUBLADE):
        if verb == Verb.OEFFNEN:
            if quests.dresser_open:
                return told(game, texts.DRESSER_STILL_OPEN)
            quests.dresser_open = 1
            return told(game, texts.I_OPEN_THE_DRESSER_DRAWER)
        if verb == Verb.SCHLIESSEN:
            if not quests.dresser_open:
                return told(game, texts.ALREADY_SHUT_IT)
            quests.dresser_open = 0
            return told(game, texts.DRAWER_SHUT_AGAIN)
    emptying = verb in (Verb.DREHEN, Verb.LEEREN) and noun == Noun.KOECHER
    if emptying or (verb == Verb.NEHMEN and noun == Noun.GELD and sentence.noun2 == Noun.KOECHER):
        if not quiver_full:
            return told(game, texts.QUIVER_IS_EMPTY)
        add_gerfs(game, QUIVER_COINS)
        quests.quiver_taken = 1
        game.tell(texts.COINS_FALL_OUT)
        return told(game, of_hero(game, texts.I_HAD_FORGOTTEN_THEM, texts.SMIRGA_HAD_FORGOTTEN_THEM))
    if verb in (Verb.NEHMEN, Verb.AUSZIEHEN) and noun == Noun.PFEILE:
        return told(game, texts.LEAVE_HAR_THE_MEMORY)
    if verb in (Verb.GEHEN, Verb.VERLASSEN):
        walks_to(sentence, {Noun.TREPPE: Direction.RUNTER, Noun.ZIMMER: Direction.RUNTER})
    return False


@room(PANTRY)
def pantry(game, been_here):
    """Dark behind its closed door without a burning torch."""
    sentence, state = game.sentence, game.state
    verb, noun = sentence.verb, sentence.noun
    if state.rooms[PANTRY].ways[Direction.SUED - 1] == CLOSED_DOOR:
        lit = things.is_at(game, TORCH, Place.CARRIED) and state.things[TORCH].state == ThingState.BURNING
        if not lit and verb not in (Verb.WERFEN, Verb.ZAUBERN, Verb.OEFFNEN):
            return told(game, texts.PITCH_DARK_IN_THE_CAVE)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.IN_THE_PANTRY)
            if things.is_at(game, SALAMI, state.room):
                game.tell(texts.SALAMI_ON_THE_HOOK)
            return contents(game)
        if noun == Noun.REGAL:
            return told(game, texts.LOOK_PANTRY_SHELVES)
    if verb == Verb.LEGEN and noun == Noun.SALAMI and things.is_at(game, SALAMI, Place.CARRIED):
        state.things[SALAMI].state = SALAMI_HANGING
        things.move(game, SALAMI, state.room, Place.CARRIED)
        return told(game, texts.I_HANG_UP_THE_SALAMI)
    if verb == Verb.NEHMEN:
        if noun != Noun.SALAMI:
            return told(game, texts.AGIMA_NEEDS_THAT)
        if things.is_at(game, SALAMI, state.room):
            state.things[SALAMI].state = SALAMI_PACKED
            things.move(game, SALAMI, Place.CARRIED, state.room)
            return told(game, texts.I_TAKE_THE_SALAMI)
    return False


# ---- outside ----------------------------------------------------------------------------------

def only_a_look(game, text):
    """Rooms in which there is nothing but looking around."""
    if not looking_around(game.sentence):
        return False
    game.tell(text)
    return contents(game)


@room(WELL_BOTTOM)
def well_bottom(game, been_here):
    return only_a_look(game, texts.SWIMMING_IN_THE_WELL)


@room(23)
def hills(game, been_here):
    return only_a_look(game, texts.IN_THE_HILLS_BY_DAY if by_day(game) else texts.IN_THE_HILLS_BY_NIGHT)


@room(10)
def outside_hyllok(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(of_hero(game, texts.ASZHANTI_AND_I_LEAVE, texts.SMIRGA_AND_I_LEAVE))
                game.tell(texts.INTO_THE_OPEN)
            game.tell(texts.HILLS_AHEAD_BY_DAY if by_day(game) else texts.HILLS_AHEAD_BY_NIGHT)
            if not been_here:
                game.tell(texts.WHERE_TO_NOW)
            return contents(game)
        if describe(game, {
                Noun.WIESE: texts.LOOK_ENDLESS_HILLS, Noun.PALISADE: texts.LOOK_PALISADES,
                Noun.WEG: texts.PATH_LEADS_EAST, Noun.BLUME: texts.LOOK_FLOWERS, Noun.BAUM: texts.LOOK_HILL_TREES,
                Noun.VOGEL: texts.NO_BIRD_IN_SIGHT, Noun.HYLLOK: texts.LOOK_HYLLOK_VILLAGE,
                Noun.DORF: texts.LOOK_HYLLOK_VILLAGE}):
            return True
    if verb == Verb.GEHEN:
        walks_to(sentence, {Noun.HYLLOK: Direction.WEST, Noun.BRUNNEN: Direction.WEST, Noun.FLUSS: Direction.OST,
                            Noun.BAUM: Direction.NORDWEST})
    if verb == Verb.FOLGEN and noun == Noun.WEG:
        sentence.direction = Direction.OST
    return False


@room(67)
def village_square(game, been_here):
    """The square of Hyllok with its well."""
    sentence = game.sentence
    verb, noun, noun2 = sentence.verb, sentence.noun, sentence.noun2
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.VILLAGE_SQUARE_BY_DAY if day else texts.VILLAGE_SQUARE_BY_NIGHT)
            return contents(game)
        if describe(game, square_views(sentence, day)):
            return True
    if verb in (Verb.FUELLEN, Verb.TRINKEN) and Noun.EIMER in (noun, noun2):
        return told(game, texts.BUCKET_HAS_A_HOLE)
    if verb == Verb.KLETTERN and noun == Noun.BRUNNEN:
        daily.usher_out(game, WELL_BOTTOM, texts.THE_ROPE_BREAKS)
        return True
    if verb == Verb.NEHMEN:
        if describe(game, {Noun.SEIL_108: texts.ROPE_IS_TIED_FAST, Noun.SPINNE: texts.NOT_THAT_PET,
                           Noun.EIMER: texts.WHAT_USE_IS_THE_BUCKET}):
            return True
    if verb == Verb.LEGEN:
        return told(game, texts.DO_NOT_LEAVE_THINGS_HERE)
    if verb == Verb.KNUFFEN:
        return told(game, texts.FLINCHES_WHEN_HIT, companion(game))
    if verb == Verb.RUFEN and noun in (Noun.DORF, Noun.HYLLOK) and sentence.particle == Particle.WACH:
        return told(game, texts.EVERYONE_IS_AWAKE if day else texts.SHOUTED_DOWN_FROM_A_WINDOW)
    if verb == Verb.GEHEN:
        walk_from_the_square(game)
    if not day and sentence.direction in (Direction.SUED, Direction.SUEDWEST):
        return told(game, texts.DOOR_IS_LOCKED_FOR_THE_NIGHT)
    return False


def square_views(sentence, day):
    inside = sentence.particle == Particle.IN
    peeking = sentence.particle in (Particle.IN, Particle.DURCH)
    houses = texts.LOOK_HOUSES_BY_DAY if day else texts.LOOK_HOUSES_BY_NIGHT
    return {
        Noun.BRUNNEN: texts.LOOK_DOWN_THE_WELL if inside else texts.LOOK_STONE_WELL,
        Noun.EIMER: texts.BUCKET_HAS_A_HOLE if inside else texts.LOOK_HEAVY_BUCKET,
        Noun.FENSTER: texts.DO_NOT_PEEK if peeking else texts.LOOK_PANED_WINDOWS,
        Noun.PALISADE: texts.LOOK_PALISADES, Noun.PFLASTER: texts.LOOK_COBBLES, Noun.BODEN: texts.LOOK_COBBLES,
        Noun.STEIN: texts.LOOK_COBBLES, Noun.HAUS: houses, Noun.DORF: houses, Noun.HYLLOK: houses,
        Noun.HUHN: texts.LOOK_OUR_CHICKENS, Noun.LATTENVERSCHLAG: texts.CHICKENS_BEHIND_THE_SLATS,
        Noun.DAECHER: texts.LOOK_RED_ROOFS, Noun.HUND: texts.ONLY_HEAR_THE_DOG, Noun.SEIL_108: texts.LOOK_HEMP_ROPE,
        Noun.PFOSTEN: texts.LOOK_WELL_POSTS, Noun.GRAS: texts.GRASS_IS_GREEN, Noun.SPINNE: texts.LOOK_SPIDER,
        Noun.WAND: texts.LOOK_ROUGH_HOUSE_WALLS, Noun.SCHATTEN: texts.SOMEHOW_MENACING,
        Noun.FACHWERK: texts.LOOK_TIMBER_FRAME}


def walk_from_the_square(game):
    sentence = game.sentence
    named = (sentence.noun, sentence.noun2)
    if sentence.noun == Noun.ZUHAUSE:
        sentence.direction = Direction.WEST if smirga_leads(game) else Direction.NORD
    if Noun.ASZHANTI in named:
        sentence.direction = Direction.NORD
    elif Noun.SMIRGA in named:
        sentence.direction = Direction.WEST
    else:
        walks_to(sentence, {Noun.FOROLL: Direction.SUEDWEST, Noun.SCHMIEDE: Direction.SUEDWEST,
                            Noun.MYGRA: Direction.SUED, Noun.WIESE: Direction.OST, Noun.HUEGEL: Direction.OST,
                            Noun.DURCHGANG: Direction.OST})
