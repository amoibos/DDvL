"""Business with the two merchants: offering, buying and selling."""
from . import grammar, texts, things
from .handling import MOST_CARRIED, say_person_absent, thing_of
from .ids import Noun, Person, Place, Room, Verb
from .interpret import Action

# columns of `GameData.prices`
YAROM_PAYS, YAROM_ASKS, GULTIBA_PAYS, GULTIBA_ASKS = range(4)
NO_PRICES = (0, 0, 0, 0)
MERCHANT_STOCK = {Noun.YAROM: Place.YAROMS_STOCK, Noun.GULTIBA: Place.GULTIBAS_STOCK}
FARMER_DONE = 1                 # `Quests.farmer_state`

YAROM_REPLIES = {
    Noun.GELD: texts.YAROM_ASTONISHED, Noun.RAPIER: texts.OFFER_AT_MOST_20,
    Noun.HARPUNE: texts.OFFER_AT_MOST_20, Noun.DEGEN: texts.OFFER_30, Noun.TELLER: texts.OFFER_PLATE,
    Noun.KRUG: texts.OFFER_JUG, Noun.SCHUESSEL: texts.OFFER_PRETTY_5_GERFS,
    Noun.SAECKCHEN_REIS: texts.EAT_IT_YOURSELF, Noun.TRANK: texts.ADVENTURERS_OR_NOT,
    Noun.EIMER: texts.ROTTEN_BUCKET, Noun.DOLCH: texts.BUY_IT_ANYWAY}
GULTIBA_REPLIES = {
    Noun.RAPIER: texts.GULTIBA_20_GERFS, Noun.HARPUNE: texts.GULTIBA_20_GERFS,
    Noun.DEGEN: texts.GULTIBA_40_GERFS, Noun.TELLER: texts.NO_USED_PLATES, Noun.KRUG: texts.TWO_GERFS_FOR_JUG,
    Noun.SCHUESSEL: texts.CANNOT_SELL_THAT_JUNK, Noun.SAECKCHEN_REIS: texts.ONE_GERF_FOR_FOOD,
    Noun.TRANK: texts.UNKNOWN_CONTENTS, Noun.EIMER: texts.SEVEN_GERFS_FOR_BUCKET,
    Noun.DOLCH: texts.TWO_GERFS_FOR_DAGGER}
# characters who do not deal, whatever they are offered
REFUSALS = {
    Noun.FOROLL: texts.I_DO_NOT_TRADE, Noun.MYGRA: texts.I_DO_NOT_TRADE, Noun.OERLI: texts.HOST_NOT_INTERESTED,
    Noun.BETTLER: texts.BEGGAR_UNMOVED, Noun.WAECHTER: texts.GUARD_GRUMBLES}


def lone_person_here(game):
    """Noun of the only living character besides the heroes, None if there is not exactly one."""
    found = [number for number, now in enumerate(game.state.persons)
             if now.room == game.state.room and now.hp and number not in (Person.ASZHANTI, Person.SMIRGA)]
    if len(found) != 1:
        return None
    return next((noun for noun, entry in enumerate(game.data.nouns) if entry == (True, found[0])), None)


def parties(game, prompt):
    """Who deals with us and about what, as two nouns. None if that has been answered already."""
    sentence, state = game.sentence, game.state
    second = sentence.noun2
    if game.person_meant(sentence.noun) is not None:
        who, what = sentence.noun, second
    else:
        if second and game.person_meant(second) is not None:
            who = second
        elif state.room == Room.GULTIBAS_LADEN:
            who = sentence.noun2 = Noun.GULTIBA
        elif game.person_is_here(Person.YAROM):
            who = sentence.noun2 = Noun.YAROM
        else:
            game.tell(prompt)
            return None
        what = sentence.noun
    number = game.person_meant(who)
    if not game.person_is_here(number):
        say_person_absent(game, number)
        return None
    return who, what


def price_of(game, noun, column):
    """0 if the merchant puts no price on it."""
    return game.data.prices.get(noun, NO_PRICES)[column]


def refuses_goods(game, what):
    """Nothing or a person cannot be traded; said if so."""
    if not what:
        game.tell(texts.WHAT)
    elif game.person_meant(what) is not None:
        game.tell(texts.SLAVE_TRADE_FORBIDDEN)
    else:
        return False
    return True


def offer(game):
    """"biete an": the merchants name a price, others decline."""
    sentence, quests = game.sentence, game.state.quests
    if Noun.MANN in (sentence.noun, sentence.noun2):            # "dem Mann": whoever is here
        who = lone_person_here(game)
        if who is None:
            return game.tell(texts.OFFER_TO_WHOM)
        what = sentence.noun2 if sentence.noun == Noun.MANN else sentence.noun
    else:
        found = parties(game, texts.OFFER_TO_WHOM)
        if not found:
            return None
        who, what = found
    if who == Noun.BAUER:
        return game.tell(texts.FARMER_HARVEST_DONE if quests.farmer_state == FARMER_DONE else texts.FARMER_ANGRY)
    if sentence.verb2 == Verb.HELFEN:                           # "biete Hilfe an"
        sentence.noun2, sentence.verb = Noun.AUFTRAG, Verb.FRAGEN
        return Action.ASK
    if who in REFUSALS:
        if what and game.person_meant(what) is not None:
            return game.tell(texts.SLAVE_TRADE_FORBIDDEN)
        return game.tell(REFUSALS[who])
    if refuses_goods(game, what):
        return None
    if what != Noun.GELD:
        number, thing, _ = thing_of(game, what)
        if not things.is_at(game, number, Place.CARRIED):
            ending = {grammar.MASCULINE: "en", grammar.NEUTER: ""}.get(thing.gender, "e")
            return game.tell(texts.STOP_FOOLING_ME, ending, thing.name)
    if who == Noun.YAROM:
        replies, column = YAROM_REPLIES, YAROM_PAYS
        named, no_deal = texts.YAROM_OFFERS_GERFS, texts.YAROM_REFUSES
    elif who == Noun.GULTIBA:
        replies, column = GULTIBA_REPLIES, GULTIBA_PAYS
        named, no_deal = texts.GULTIBA_OFFERS_GERFS, texts.GULTIBA_REFUSES
    else:
        return game.tell(texts.CANNOT_USE_THAT)
    if what in replies:
        return game.tell(replies[what])
    price = price_of(game, what, column)
    if price:
        return game.tell(named, price)
    return game.tell(no_deal)


def buy(game):
    """"kaufe"."""
    sentence, party = game.sentence, game.state.party
    found = parties(game, texts.BUY_FROM_WHOM)
    if not found:
        return None
    who, what = found
    if who not in MERCHANT_STOCK:
        return game.tell(texts.WILL_NOT_SELL, game.data.persons[game.person_meant(who)].name)
    if refuses_goods(game, what):
        return None
    number = thing_of(game, what)[0]
    stock, yarom = MERCHANT_STOCK[who], who == Noun.YAROM
    if not things.is_at(game, number, stock):
        return game.tell(texts.YAROM_CANNOT_FIND_IT if yarom else texts.GULTIBA_DOES_NOT_HAVE_IT)
    if not yarom and what == Noun.STOFF:
        return game.tell(texts.GULTIBA_CLOTH)
    if what == Noun.SEIL_108 and sentence.number:
        return game.tell(texts.ROPE_ONLY_WHOLE)
    if yarom and what == Noun.GIN:
        return game.tell(texts.YAROM_PRAISES_IT)
    if party.carried > MOST_CARRIED:
        return game.tell(texts.TOO_GREEDY)
    price = price_of(game, what, YAROM_ASKS if yarom else GULTIBA_ASKS)
    if party.gerfs < price:
        return game.tell(texts.TOO_EXPENSIVE)
    if yarom:
        game.state.quests.yarom_traded = 1
    party.gerfs -= price
    things.move(game, number, Place.CARRIED, stock)
    game.tell(texts.YAROM_TAKES_MONEY if yarom else texts.THERE_YOU_ARE)


def sell(game):
    """"verkaufe"."""
    found = parties(game, texts.DO_NOT_KNOW_WHOM)
    if not found:
        return None
    who, what = found
    if refuses_goods(game, what):
        return None
    number = thing_of(game, what)[0]
    if not things.is_at(game, number, Place.CARRIED):
        return game.tell(texts.I_DO_NOT_CARRY_THAT)
    if who not in MERCHANT_STOCK:
        return game.tell(texts.CANNOT_USE_IT_REPLY)
    stock, yarom = MERCHANT_STOCK[who], who == Noun.YAROM
    if yarom and what == Noun.FLASCHE:
        game.tell(texts.SHIP_IN_BOTTLE)
    price = price_of(game, what, YAROM_PAYS if yarom else GULTIBA_PAYS)
    if not price:
        return game.tell(texts.YAROM_REFUSES if yarom else texts.GULTIBA_REFUSES)
    game.state.party.gerfs += price
    things.move(game, number, Place.OFFSTAGE if yarom and what == Noun.FLASCHE else stock, Place.CARRIED)
    game.tell(texts.DEAL_DONE)
