"""Conversations: asking people about something ("frage ... nach ...", "sprich mit ...") and
requesting something from them ("bitte ... um ...").
"""
from dataclasses import dataclass, field

from . import grammar, texts, things, trading
from .characters import persons_here, signed_byte
from .daily import usher_out
from .handling import MOST_CARRIED, accusative, nominative, say_not_here, say_person_absent, thing_of, word
from .health import heal
from .ids import Hero, Item, Noun, Particle, Person, Place, Room, Verb
from .interpret import NOUN_ASKED, Action

GREETED = 8                     # `Sentence.special_word` of a greeting
NIGHT_COMES = 0x73              # `Clock.daytime` from which the farmers have time
DAWN_AGAIN = 2                  # `Clock.daytime` after a night at the farm
FULL_FOOD, FULL_WATER = 150, 100
# `Quests.gultiba_quest`: stages at which he owes the reward, value once it is paid
REWARD_DUE, REWARD_PAID = (3, 4), 0xFFFF
REWARD = 600
BEER_LIMIT = 3
ROOM_PRICE = 15
TUATARA_ASKED_FOR_HELP = 5      # `Quests.village_state`
BOAT_MENDING = (4, 5)

# things which are only told apart from their nouns here
WOMAN, GUARD, MAGICIANS = 164, 171, 230
SCARAB, OARS, SALAMI = 182, 134, 224

PARENTS_OF_SMIRGA, PARENTS_OF_ASZHANTI = (Person.SKLAR, Person.HAR), (Person.AGIMA, Person.PHIRA)
ABOUT_PARENTS = (Noun.SKLAR, Noun.HAR, Noun.PHIRA, Noun.AGIMA)
GOODS = (Noun.WAREN, Noun.WAFFEN, Noun.RUESTUNG)


@dataclass(frozen=True)
class Chat:
    """What somebody says when asked about something, in this order of preference."""
    otherwise: int
    stranger: int                                   # asked about a person not listed
    topics: dict = field(default_factory=dict)      # noun -> text
    after_answer: int = None                        # reply to "yes" and "no"
    later: dict = field(default_factory=dict)       # topics which "yes" and "no" take precedence over

    def reply(self, game, topic):
        if topic in self.topics:
            return self.topics[topic]
        if self.after_answer is not None and game.sentence.answer:
            return self.after_answer
        if topic in self.later:
            return self.later[topic]
        return self.stranger if game.person_meant(topic) is not None else self.otherwise


INNKEEPER = Chat(
    otherwise=texts.EVERYONE_HAS_WORRIES, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.PREIS: texts.INNKEEPER_ON_PRICE, Noun.KOENIG: texts.INNKEEPER_ON_KING,
        Noun.DRACHE: texts.INNKEEPER_ON_DRAGONS, Noun.SCARABAEUS: texts.INNKEEPER_ON_SCARAB,
        Noun.SCHUPPEN: texts.INNKEEPER_ON_SCALES, Noun.FACKEL: texts.INNKEEPER_ON_TORCHES,
        Noun.SCARBLOOM: texts.INNKEEPER_ON_SCARBLOOM, Noun.GULTIBA: texts.INNKEEPER_ON_GULTIBA,
        Noun.BETTLER: texts.ON_THE_BEGGAR},
    after_answer=texts.INNKEEPER_NODS,
    later={
        Noun.MAGIER: texts.INNKEEPER_ON_MAGICIANS, Noun.MAGIE: texts.INNKEEPER_ON_MAGICIANS,
        Noun.NICHIDOR: texts.INNKEEPER_ON_NICHIDOR, Noun.SCHMIEDE: texts.INNKEEPER_ON_NICHIDOR})

NICHIDOR = Chat(
    otherwise=texts.NICHIDOR_IS_PUZZLED, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.KOENIG: texts.NICHIDOR_ON_KING, Noun.DRACHE: texts.NICHIDOR_ON_DRAGONS,
        Noun.PALAST: texts.NICHIDOR_ON_PALACE, Noun.FACKEL: texts.NICHIDOR_ON_TORCHES,
        Noun.AUFTRAG: texts.NICHIDOR_HAS_NO_JOB, Noun.SCARBLOOM: texts.NICHIDOR_ON_SCARBLOOM,
        Noun.GULTIBA: texts.NICHIDOR_ON_GULTIBA, Noun.WAFFEN: texts.NICHIDOR_IS_NO_SHOP,
        Noun.RUESTUNG: texts.NICHIDOR_IS_NO_SHOP, Noun.BETTLER: texts.ON_THE_BEGGAR},
    after_answer=texts.NICHIDOR_BACK_TO_WORK,
    later={
        Noun.POTIDAN: texts.NICHIDOR_ON_POTIDAN, Noun.YAROM: texts.NICHIDOR_ON_YAROM,
        Noun.SKEEVE: texts.NICHIDOR_ON_SKEEVE, Noun.MAGIER: texts.NICHIDOR_ON_MAGIC,
        Noun.MAGIE: texts.NICHIDOR_ON_MAGIC, Noun.OERLI: texts.NICHIDOR_ON_OERLI})

GULTIBA = Chat(
    otherwise=texts.GULTIBA_NOT_INTERESTED, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.HALLO: texts.GULTIBA_GREETS, Noun.FRAU: texts.GULTIBA_ON_WOMAN, Noun.GIN: texts.GULTIBA_ON_GIN,
        Noun.SCARBLOOM: texts.GULTIBA_ON_SCARBLOOM, Noun.PALAST: texts.GULTIBA_ON_PALACE,
        Noun.UNTERKUNFT: texts.GULTIBA_ON_LODGING, Noun.FACKEL: texts.GULTIBA_ON_TORCHES,
        Noun.PREIS: texts.GULTIBA_ON_PRICE, Noun.WAECHTER: texts.GULTIBA_ON_GUARDS,
        Noun.BETTLER: texts.ON_THE_BEGGAR},
    after_answer=texts.GULTIBA_IS_CONFUSED,
    later={
        Noun.POTIDAN: texts.GULTIBA_ON_POTIDAN, Noun.YAROM: texts.GULTIBA_ON_YAROM,
        Noun.SKEEVE: texts.GULTIBA_ON_SKEEVE, Noun.MAGIER: texts.GULTIBA_ON_MAGIC,
        Noun.MAGIE: texts.GULTIBA_ON_MAGIC, Noun.OERLI: texts.GULTIBA_ON_OERLI,
        Noun.KOENIG: texts.GULTIBA_ON_KING, Noun.SABRINA: texts.GULTIBA_ON_SABRINA,
        Noun.NICHIDOR: texts.GULTIBA_ON_NICHIDOR, Noun.SCHMIEDE: texts.GULTIBA_ON_NICHIDOR})

YAROM = Chat(
    otherwise=texts.YAROM_SEARCHES_IN_VAIN, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.HALLO: texts.YAROM_IS_SURPRISED, Noun.SCARBLOOM: texts.YAROM_ON_SCARBLOOM,
        Noun.UNTERKUNFT: texts.YAROM_ON_LODGING, Noun.LAAS: texts.YAROM_ON_LAAS,
        Noun.PREIS: texts.YAROM_ON_PRICE, Noun.SCARABAEUS: texts.YAROM_ON_SCARAB,
        Noun.FACKEL: texts.YAROM_ON_TORCHES, Noun.WAECHTER: texts.YAROM_ON_GUARDS},
    after_answer=texts.YAROM_RUMMAGES,
    later={
        Noun.POTIDAN: texts.YAROM_ON_POTIDAN, Noun.SKEEVE: texts.YAROM_ON_SKEEVE,
        Noun.MAGIER: texts.YAROM_ON_MAGIC, Noun.MAGIE: texts.YAROM_ON_MAGIC, Noun.BERTA: texts.YAROM_ON_BERTA,
        Noun.OERLI: texts.YAROM_ON_OERLI, Noun.GULTIBA: texts.YAROM_ON_GULTIBA, Noun.KOENIG: texts.YAROM_ON_KING,
        Noun.PALAST: texts.YAROM_ON_PALACE, Noun.SABRINA: texts.YAROM_ON_SABRINA,
        Noun.MYGRA: texts.YAROM_ON_MYGRA, Noun.FOROLL: texts.YAROM_ON_FOROLL,
        Noun.NICHIDOR: texts.YAROM_ON_NICHIDOR, Noun.SCHMIEDE: texts.YAROM_ON_NICHIDOR,
        Noun.FISCHER: texts.YAROM_ON_FISHERS, Noun.PHADRAIG: texts.YAROM_ON_FISHERS})

FARMER = Chat(
    otherwise=texts.FARMER_NOT_INTERESTED, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={Noun.HYLLOK: texts.FARMER_ON_HYLLOK, Noun.ZIEGE: texts.FARMER_ON_GOATS,
            Noun.FACKEL: texts.FARMER_ON_TORCHES})

POTIDAN = Chat(
    otherwise=texts.POTIDAN_IGNORES_US, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.LINDWURM: texts.POTIDAN_ON_DRAGONS, Noun.TATZELWURM: texts.POTIDAN_ON_DRAGONS,
        Noun.YAROM: texts.POTIDAN_ON_YAROM, Noun.KOENIG: texts.POTIDAN_ON_KING,
        Noun.SCARBLOOM: texts.POTIDAN_ON_SCARBLOOM, Noun.BERUF: texts.POTIDAN_ON_HIS_TRADE,
        Noun.SCARABAEUS: texts.POTIDAN_ON_SCARAB, Noun.FACKEL: texts.POTIDAN_ON_TORCHES,
        Noun.BLUME: texts.POTIDAN_HAS_SECRETS, Noun.FLASCHE: texts.POTIDAN_HAS_SECRETS,
        Noun.MONDSCHEINKRAUT: texts.POTIDAN_ON_MOON_HERB, Noun.UNTERKUNFT: texts.NOT_A_HOTEL},
    after_answer=texts.POTIDAN_RUBS_HANDS)

SKEEVE = Chat(
    otherwise=texts.SKEEVE_NOT_INTERESTED, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.SPRUCHROLLE: texts.SKEEVE_ON_SCROLL, Noun.SABRINA: texts.SKEEVE_ON_SABRINA,
        Noun.CAPE: texts.SKEEVE_ON_CAPE, Noun.SCARABAEUS: texts.SKEEVE_ON_SCARABS,
        Noun.KRAFTWURZEL: texts.SKEEVE_ON_STRENGTH_ROOT, Noun.FACKEL: texts.SKEEVE_ON_TORCHES,
        Noun.HEILKRAUT: texts.SKEEVE_ON_HEALING_HERB, Noun.BUCH: texts.SKEEVE_ON_BOOKS,
        Noun.REAGENZIEN: texts.SKEEVE_ON_REAGENTS, Noun.UNTERKUNFT: texts.NOT_A_HOTEL},
    after_answer=texts.SKEEVE_DOES_NOT_UNDERSTAND,
    later={Noun.YAROM: texts.SKEEVE_ON_YAROM, Noun.MAGIER: texts.DOES_NOT_KNOW_THEM})

PHADRAIG = Chat(
    otherwise=texts.PHADRAIG_TURNS_AWAY, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.HALLO: texts.FISHER_GREETS, Noun.TUATARA: texts.LOOK_IT_UP, Noun.YAROM: texts.PHADRAIG_ON_YAROM,
        Noun.BERTA: texts.PHADRAIG_ON_BERTA, Noun.UNTERKUNFT: texts.NOT_A_HOTEL,
        Noun.DRACHE: texts.BERTA_ON_DRAGONS},
    after_answer=texts.PHADRAIG_NODS)

BERTA = Chat(
    otherwise=texts.BERTA_DOES_NOT_LISTEN, stranger=texts.DOES_NOT_KNOW_THEM,
    topics={
        Noun.HALLO: texts.BERTA_GREETS, Noun.TUERE: texts.BERTA_NONE_OF_YOUR_BUSINESS,
        Noun.TUATARA: texts.BERTA_ON_TUATARA, Noun.YAROM: texts.BERTA_ON_YAROM,
        Noun.DRACHE: texts.BERTA_ON_DRAGONS, Noun.UNTERKUNFT: texts.BERTA_HAS_NO_BEDS},
    after_answer=texts.BERTA_GLAD_FOR_YOU,
    later={Noun.FISCHER: texts.BERTA_ON_FISHERS, Noun.PHADRAIG: texts.BERTA_ON_FISHERS})


def foroll(game):
    paid = game.state.quests.foroll_paid
    unpaid_or = texts.FOROLL_ON_THE_DAGGER if paid else texts.FOROLL_PAY_FIRST
    return Chat(
        otherwise=texts.FOROLL_NOT_INTERESTED, stranger=texts.DOES_NOT_KNOW_THEM,
        topics={
            Noun.HALLO: texts.FOROLL_MUTTERS,
            Noun.PREIS: texts.FOROLL_HAS_NOTHING_TO_SELL if paid else texts.FOROLL_SAYS_SEVEN,
            Noun.DOLCH: unpaid_or, Noun.SCHWERT: unpaid_or, Noun.WAFFEN: unpaid_or,
            Noun.RAPIER: texts.FOROLL_ON_THE_SWORD_SOLD if paid else texts.FOROLL_PAY_FIRST,
            Noun.ZIEGE: texts.FOROLL_ON_GOATS, Noun.FACKEL: texts.FOROLL_ON_TORCHES,
            Noun.MYGRA: texts.PARENTS_ON_MYGRA, Noun.YAROM: texts.FOROLL_ON_YAROM,
            **dict.fromkeys(ABOUT_PARENTS, texts.FOROLL_ON_PARENTS), Noun.UNTERKUNFT: texts.GO_TO_YOUR_ROOMS},
        after_answer=texts.FOROLL_WANTS_DEEDS)


def mygra(game):
    taught = game.state.quests.mygra_taught
    spells = texts.MYGRA_HAS_NO_MORE_SPELLS if taught else texts.MYGRA_OFFERS_SPELLS
    return Chat(
        otherwise=texts.MYGRA_IGNORES_US, stranger=texts.DOES_NOT_KNOW_THEM,
        topics={
            Noun.HALLO: texts.MYGRA_GREETS,
            Noun.PREIS: texts.MYGRA_HAS_NOTHING_TO_SELL if taught else texts.MYGRA_NAMES_A_SUM,
            Noun.ZIEGE: texts.MYGRA_BLEATS, Noun.FACKEL: texts.MYGRA_ON_TORCHES,
            Noun.SKEEVE: texts.MYGRA_ON_SKEEVE, Noun.MAGIER: texts.MYGRA_ON_SKEEVE,
            Noun.FOROLL: texts.PARENTS_ON_FOROLL, Noun.YAROM: texts.MYGRA_ON_YAROM,
            Noun.HEILUNG: texts.MYGRA_CANNOT_HEAL, Noun.MAGIE: spells, Noun.ZAUBER: spells,
            Noun.UNTERRICHT: spells, **dict.fromkeys(ABOUT_PARENTS, texts.MYGRA_ON_PARENTS),
            Noun.UNTERKUNFT: texts.GO_TO_YOUR_ROOMS},
        after_answer=texts.MYGRA_NODS)


# ---- asking -----------------------------------------------------------------------------------

def ask(game):
    """"frage ... nach ...", "sprich mit ...", "gruesse ..."."""
    sentence, state = game.sentence, game.state
    noun = sentence.noun
    if noun == Noun.FRAU:
        return ask_the_woman(game)
    if noun == Noun.FISCHER and game.person_is_here(Person.PHADRAIG):
        noun = sentence.noun = Noun.PHADRAIG
    if noun == Noun.WAECHTER and things.is_at(game, GUARD, state.room):
        return game.tell(texts.GUARD_STANDS_MUTE)
    if noun == Noun.MAGIER and things.is_at(game, MAGICIANS, state.room):
        return game.tell(texts.NOT_OUR_DEPARTMENT)

    number = game.person_meant(noun)
    topic_named_alone = None            # "frage nach ...": whoever is here is asked
    if number is None:
        here = persons_here(game)
        if len(here) > 1:
            return game.tell(texts.TALKING_TO_YOURSELF)
        if not here:
            return address_thing(game, noun)
        sentence.noun2 = topic_named_alone = noun
        number = here[0]
    if topic_named_alone == Noun.ALLES:
        return game.tell(texts.SMALL_TALK)
    drinks_with_berta = topic_named_alone is None and noun == Noun.BERTA
    if sentence.verb2 == Verb.ESSEN or (sentence.verb2 == Verb.TRINKEN and not drinks_with_berta):
        return game.tell(texts.LAAS_PROVIDES)
    if topic_named_alone == Noun.AUFTRAG:
        return game.tell(texts.NOTHING_FOR_YOU_TO_DO)
    converse(game, number, sentence.noun2)


def converse(game, number, topic):
    """The character `number` is asked about the noun `topic`."""
    sentence, state = game.sentence, game.state
    name = game.data.persons[number].name
    if sentence.special_word == GREETED:
        if number in PARENTS_OF_SMIRGA:
            return game.tell(texts.FATHER_SAYS_GOODBYE)
        if number in PARENTS_OF_ASZHANTI:
            return game.tell(texts.MOTHER_SAYS_GOODBYE)
        return game.tell(texts.WAVES_GOODBYE, name)
    if not topic and not sentence.answer and not sentence.verb2:
        game.pending_question = 0       # this question back cannot be answered with a noun alone
        greeting = sentence.verb in (Verb.GRUESSEN, Verb.SPRECHEN)
        return game.tell(texts.WHAT if greeting else texts.ABOUT_WHAT)
    about = game.person_meant(topic)
    if about is not None and state.persons[about].hostile:
        game.tell(texts.SEE_FOR_YOURSELF)
        return game.tell(texts.SAYS_SLYLY, name)
    if not game.person_is_here(number):
        return game.tell(texts.CANNOT_SEE_NAME if game.d20() < 10 else texts.COULD_HARDLY_HEAR_ME, name)
    if topic == Noun.GELD:
        return ask_for_money(game)
    if number in (Person.ASZHANTI, Person.SMIRGA):
        return game.tell(texts.WE_ARE_TALKING_ALREADY)
    if topic in (Noun.WASSER, Noun.TREPPE):     # the original mistakes these nouns for the heroes
        return game.tell(texts.YOU_KNOW_YOURSELVES)
    if game.data.nouns[topic][1] == number:     # only the numbers are compared, as in the original
        return game.tell(texts.NOT_MUCH_ABOUT_ME)
    SPEAKERS.get(number, stranger_in_the_street)(game, number, topic)


def address_thing(game, noun):
    """There is nobody to talk to but a thing."""
    number, thing, now = thing_of(game, noun)
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    gender = thing.gender
    ending = "en" if gender == grammar.PLURAL else "e"
    said = game.fill(texts.WOULD_HAVE_MUCH_TO_SAY, grammar.definite(game, gender), thing.name, ending,
                     nominative(game, gender), ending)
    game.say(grammar.capitalized(said))


def ask_the_woman(game):
    state = game.state
    if not things.is_at(game, WOMAN, state.room):
        return game.tell(texts.NO_WOMAN_HERE)
    if state.room == Room.GULTIBAS_WOHNUNG:
        return game.tell(texts.WIFE_IS_SHOCKED)
    by_day = signed_byte(state.clock.daytime) >= 0
    game.tell(texts.WOMAN_SLIPS_AWAY if by_day else texts.NO_WOMAN_AT_NIGHT)


# ---- who says what ----------------------------------------------------------------------------

def says(chat):
    """For somebody who only has a chat."""
    return lambda game, number, topic: game.tell(chat.reply(game, topic))


def parent(game, number, topic):
    father = number in PARENTS_OF_SMIRGA
    name = game.data.persons[number].name
    if number == Person.HAR and topic == Noun.SALAMI and not salami_is_at_home(game):
        return game.tell(texts.THAT_IS_MINE, game.data.texts[texts.ARTICLE_DIE_CAPITAL], "t", name)
    sentence = game.sentence
    topics = {Noun.HALLO: texts.FATHER_GREETS if father else texts.MOTHER_GREETS,
              Noun.ZIEGE: texts.FATHER_ON_GOATS if father else texts.MOTHER_ON_GOATS,
              Noun.FACKEL: texts.PARENTS_ON_TORCHES}
    answers = {1: texts.PARENTS_ON_OBEDIENCE, 2: texts.PARENTS_ON_CONTRADICTION}
    later = {Noun.MYGRA: texts.PARENTS_ON_MYGRA, Noun.FOROLL: texts.PARENTS_ON_FOROLL,
             **dict.fromkeys(ABOUT_PARENTS, texts.PARENTS_ON_THEMSELVES)}
    if father:
        later[Noun.UNTERKUNFT] = texts.GO_TO_YOUR_ROOMS
    if topic in topics:
        return game.tell(topics[topic])
    if sentence.answer in answers:
        return game.tell(answers[sentence.answer])
    if topic in later:
        return game.tell(later[topic])
    if sentence.verb2 in (Verb.GEHEN, Verb.VERLASSEN) or topic in (Noun.ABEND, Noun.WEG):
        return game.tell(texts.FATHER_SAYS_GOODBYE if father else texts.MOTHER_SAYS_GOODBYE)
    if topic == Noun.UNTERKUNFT:
        return game.tell(texts.GO_TO_YOUR_ROOMS)
    if game.person_meant(topic) is not None:
        return game.tell(texts.DOES_NOT_KNOW_THEM)
    game.tell(texts.FATHER_ASK_MOTHER if father else texts.MOTHER_ASK_FATHER)


def salami_is_at_home(game):
    return things.is_at(game, SALAMI, Place.IN_HANDS_OF + Person.HAR)


def scarab_is_with_mygra(game):
    return things.is_at(game, SCARAB, Place.IN_HANDS_OF + Person.MYGRA)


def mygra_asked(game, number, topic):
    if topic == Noun.SCARABAEUS and scarab_is_with_mygra(game):
        game.sentence.verb = Verb.BITTEN
        return request(game)
    if game.state.quests.mygra_anger == 2:
        return game.tell(texts.MYGRA_SENDS_US_AWAY)
    game.tell(mygra(game).reply(game, topic))


def skeeve_asked(game, number, topic):
    quests = game.state.quests
    if topic == Noun.SABRINA and quests.skeeve_state == 0:
        quests.skeeve_state = 1
        return game.tell(texts.SKEEVE_HAS_A_JOB)
    if topic == Noun.LOHN:
        wanted = quests.skeeve_state in (1, 2)
        return game.tell(texts.SKEEVE_NAMES_REWARD if wanted else texts.SKEEVE_REFUSES_REWARD)
    game.tell(SKEEVE.reply(game, topic))


def farmer_asked(game, number, topic):
    if topic == Noun.UNTERKUNFT:
        return request(game)
    if topic == Noun.ERNTE:
        helped = game.state.quests.farmer_state == 1
        return game.tell(texts.FARMER_HARVEST_DONE if helped else texts.FARMER_ANGRY)
    game.tell(FARMER.reply(game, topic))


def potidan_asked(game, number, topic):
    if topic == Noun.LOHN:
        waiting = game.state.quests.herb_quest in (2, 3)
        return game.tell(texts.POTIDAN_WAITS_FOR_HERB if waiting else texts.SKEEVE_REFUSES_REWARD)
    game.tell(POTIDAN.reply(game, topic))


def berta_asked(game, number, topic):
    party, quests = game.state.party, game.state.quests
    if topic == Noun.BIER or game.sentence.verb2 == Verb.TRINKEN:
        if quests.beers_drunk >= BEER_LIMIT:
            return game.tell(texts.ENOUGH_BEER)
        quests.beers_drunk += 1
        party.water_aszhanti = party.water_smirga = FULL_WATER
        return game.tell(texts.TWO_MORE_BEERS)
    if topic == Noun.PREIS:
        beers = quests.beers_drunk
        if not beers:
            return game.tell(texts.NOTHING_ON_THE_SLATE)
        return game.tell(texts.THE_SLATE, beers, "" if beers == 1 else "s")
    game.tell(BERTA.reply(game, topic))


def phadraig_asked(game, number, topic):
    if not game.state.quests.village_state:         # before the fishermen know us
        return stranger_in_the_street(game, number, topic)
    if topic == Noun.RUDER:
        holder = Place.IN_HANDS_OF + Person.PHADRAIG
        if not things.is_at(game, OARS, holder):
            return game.tell(texts.PHADRAIG_YOU_HAVE_OARS)
        things.move(game, OARS, Place.CARRIED, holder)
        return game.tell(texts.PHADRAIG_HANDS_OARS)
    game.tell(PHADRAIG.reply(game, topic))


def oerli_asked(game, number, topic):
    if topic == Noun.PREIS:
        quests = game.state.quests
        quests.innkeeper_room_known, quests.innkeeper_price = 1, ROOM_PRICE
    game.tell(INNKEEPER.reply(game, topic))


def tuatara_asked(game, number, topic):
    quests = game.state.quests
    if game.sentence.verb2 in (Verb.HELFEN, Verb.BITTEN):
        if topic != Noun.FISCHER:
            return game.tell(texts.TUATARA_IS_PUZZLED)
        if quests.village_state == TUATARA_ASKED_FOR_HELP:
            return game.tell(texts.TUATARA_IS_AT_IT)
        quests.village_state = TUATARA_ASKED_FOR_HELP
        return game.tell(texts.TUATARA_WILL_NOT_HELP)
    replies = {Noun.HALLO: texts.TUATARA_SPEAKS, Noun.FORELLE_94: texts.TUATARA_OFFERS_A_FISH,
               Noun.FISCHER: texts.TUATARA_IS_SUSPICIOUS, Noun.WEG: texts.TUATARA_STAYS,
               Noun.SEE: texts.TUATARA_STAYS}
    game.tell(replies.get(topic, texts.TUATARA_DIVES))


def yarom_asked(game, number, topic):
    if merchant_business(game, number, topic):
        return
    sentence, quests = game.sentence, game.state.quests
    if sentence.verb2 == Verb.GEBEN:
        in_stock = things.is_at(game, game.data.nouns[topic][1], Place.YAROMS_STOCK)
        return game.tell(texts.YAROM_HAS_IT_NOT if in_stock else texts.YAROM_WANTS_PAYMENT)
    if topic == Noun.DRACHE:
        quests.dragon_asked_yarom += 1
        first = quests.dragon_asked_yarom == 1
        return game.tell(texts.YAROM_ON_DRAGONS if first else texts.YAROM_KNOWS_NO_MORE)
    game.tell(YAROM.reply(game, topic))


def gultiba_asked(game, number, topic):
    if merchant_business(game, number, topic):
        return
    sentence, quests = game.sentence, game.state.quests
    if sentence.verb2 == Verb.GEBEN:
        in_stock = things.is_at(game, game.data.nouns[topic][1], Place.GULTIBAS_STOCK)
        return game.tell(texts.GULTIBA_TAKES_IT_FOR_A_JOKE if in_stock else texts.GULTIBA_WANTS_PAYMENT)
    if topic == Noun.DRACHE:
        quests.dragon_asked_gultiba += 1
        first = quests.dragon_asked_gultiba == 1
        return game.tell(texts.GULTIBA_ON_DRAGONS if first else texts.GULTIBA_KNOWS_NO_MORE)
    game.tell(GULTIBA.reply(game, topic))


def beggar_asked(game, number, topic):
    game.tell(texts.BEGGAR_SILENT)


def stranger_in_the_street(game, number, topic):
    if topic == Noun.HALLO:
        return game.tell(texts.HELLO_YOURSELF)
    game.tell(texts.NO_ANSWER if game.d20() < 10 else texts.NO_ATTENTION)


SPEAKERS = {
    **dict.fromkeys((*PARENTS_OF_SMIRGA, *PARENTS_OF_ASZHANTI), parent),
    Person.FOROLL: lambda game, number, topic: game.tell(foroll(game).reply(game, topic)),
    Person.MYGRA: mygra_asked, Person.SKEEVE: skeeve_asked, Person.BAUER: farmer_asked,
    Person.POTIDAN: potidan_asked, Person.BERTA: berta_asked, Person.PHADRAIG: phadraig_asked,
    Person.OERLI: oerli_asked, Person.NICHIDOR: says(NICHIDOR), Person.TUATARA: tuatara_asked,
    Person.YAROM: yarom_asked, Person.GULTIBA: gultiba_asked, Person.BETTLER: beggar_asked}


# ---- the merchants ----------------------------------------------------------------------------

@dataclass(frozen=True)
class Stall:
    """How a merchant talks about his goods."""
    stock: int
    asks: int                   # column of the prices
    opening: int                # said before the list of the goods
    empty: int
    closing: int
    offers: dict                # noun -> what is said about it
    sold_out: tuple             # two excuses, else the offer is repeated


STALLS = {
    Person.YAROM: Stall(
        Place.YAROMS_STOCK, trading.YAROM_ASKS, texts.YAROM_SHOWS_GOODS, texts.YAROM_IS_SOLD_OUT,
        texts.YAROM_PRAISES_HIS_OFFER,
        {Noun.DEGEN: texts.YAROM_SELLS_DEGEN, Noun.RAPIER: texts.YAROM_SELLS_RAPIER,
         Noun.HARPUNE: texts.YAROM_SELLS_HARPOON, Noun.TRANK: texts.YAROM_SELLS_POTION,
         Noun.TELLER: texts.YAROM_SELLS_PLATE, Noun.KRUG: texts.YAROM_SELLS_JUG,
         Noun.SCHUESSEL: texts.YAROM_SELLS_BOWL, Noun.GIN: texts.YAROM_PRAISES_IT,
         Noun.SAECKCHEN_REIS: texts.YAROM_SELLS_RICE, Noun.EIMER: texts.YAROM_SELLS_BUCKET,
         Noun.ECHSENPANZER: texts.YAROM_SELLS_ARMOUR},
        (texts.YAROM_JUST_RAN_OUT, texts.YAROM_HAS_NO_MORE)),
    Person.GULTIBA: Stall(
        Place.GULTIBAS_STOCK, trading.GULTIBA_ASKS, texts.GULTIBA_SHOWS_GOODS, texts.GULTIBA_IS_SOLD_OUT,
        texts.GULTIBA_THATS_ALL,
        {Noun.DEGEN: texts.GULTIBA_SELLS_DEGEN, Noun.RAPIER: texts.GULTIBA_SELLS_SWORD,
         Noun.HARPUNE: texts.GULTIBA_SELLS_HARPOON, Noun.TELLER: texts.GULTIBA_SELLS_PLATE,
         Noun.KRUG: texts.GULTIBA_SELLS_JUG, Noun.SCHUESSEL: texts.GULTIBA_SELLS_BOWL,
         Noun.SAECKCHEN_REIS: texts.GULTIBA_SELLS_RICE, Noun.EIMER: texts.GULTIBA_SELLS_BUCKET,
         Noun.ECHSENPANZER: texts.GULTIBA_SELLS_ARMOUR, Noun.SEIL_108: texts.GULTIBA_SELLS_ROPE,
         Noun.STOFF: texts.GULTIBA_CLOTH, Noun.DOLCH: texts.GULTIBA_SELLS_DAGGER},
        (texts.GULTIBA_HAS_NONE_LEFT, texts.GULTIBA_NEVER_STOCKS_IT))}


def merchant_business(game, number, topic):
    """Offering, the list of goods and prices. False: it is only talk."""
    sentence, stall = game.sentence, STALLS[number]
    yarom = number == Person.YAROM
    thing = game.data.nouns[topic][1]
    haggles_over_scarab = yarom and topic == Noun.SCARABAEUS        # he does not want it
    if topic and things.is_at(game, thing, Place.CARRIED) and not haggles_over_scarab:
        if trading.offer(game) == Action.ASK:       # "biete Hilfe an": the offer became a question
            converse(game, number, sentence.noun2)
        return True
    if topic in GOODS:
        list_goods(game, stall)
        return True
    if yarom and topic == Noun.FLASCHE:
        topic = Noun.GIN
    in_stock = things.is_at(game, thing, stall.stock)
    if topic in stall.offers:
        if in_stock:
            game.tell(stall.offers[topic])
        else:
            game.tell(stall.sold_out[0] if game.d6() < 3 else stall.sold_out[1])
        return True
    if in_stock and sentence.verb2 != Verb.GEBEN and not haggles_over_scarab:
        price = trading.price_of(game, topic, stall.asks)
        if price:
            game.tell(texts.WOULD_CHARGE, price)
            return True
    return False


def list_goods(game, stall):
    goods = [grammar.a_thing(thing.gender) + " " + thing.name for number, thing in enumerate(game.data.things)
             if things.is_at(game, number, stall.stock)]
    if not goods:
        return game.tell(stall.empty)
    game.say(game.data.texts[stall.opening] + ", ".join(goods) + game.data.texts[stall.closing])


# ---- requesting -------------------------------------------------------------------------------

def request(game):
    """"bitte ... um ...": people give what they carry, or do something for us."""
    sentence = game.sentence
    noun = sentence.noun
    if sentence.verb2 == Verb.ESSEN:
        sentence.noun2 = Noun.SCHINKEN
    number = game.person_meant(noun)
    if not sentence.noun2 and not sentence.verb2:
        if number is not None:
            game.pending_question = NOUN_ASKED
            return game.tell(texts.ABOUT_WHAT_REQUEST)
        here = persons_here(game)
        if len(here) != 1:
            return game.tell(texts.WHOM)
        number, sentence.noun2 = here[0], noun
    if number is None:
        _, thing, _ = thing_of(game, noun)
        article = "" if thing.gender == grammar.PLURAL else grammar.definite(game, thing.gender)
        return game.tell(texts.CANNOT_UNDERSTAND_ME, article, thing.name)
    request_of(game, number, sentence.noun2)


def request_of(game, number, topic):
    sentence, state, quests = game.sentence, game.state, game.state.quests
    if sentence.verb2 == Verb.HELFEN:
        if number == Person.TUATARA:
            sentence.verb = Verb.FRAGEN
            return ask(game)
        return game.tell(texts.DO_IT_YOURSELVES)
    if game.person_meant(topic) is not None:
        return game.tell(texts.SLAVE_TRADE_FORBIDDEN_FRIEND)
    if not game.person_is_here(number):
        return say_person_absent(game, number)
    person = game.data.persons[number]
    if state.persons[number].hostile:
        article = "" if person.gender == grammar.PLURAL else grammar.definite(game, person.gender)
        return game.tell(texts.SNARLS_AT_ME, article, person.name)
    if topic == Noun.GELD:
        return ask_for_money(game)
    if number in (Person.YAROM, Person.GULTIBA):
        return game.tell(texts.NOT_A_CHARITY)
    if number == Person.BAUER:
        if not quests.farmer_state:
            return game.tell(texts.FARMER_WHY_HELP_YOU)
        if topic == Noun.SCHINKEN:
            return game.tell(texts.FARMER_HAS_NOTHING_TO_SPARE)
        if topic == Noun.UNTERKUNFT:
            return stay_at_the_farm(game)
    elif number == Person.MYGRA:
        if topic == Noun.SCARABAEUS:
            return fetch_the_scarab(game)
        if topic == Noun.HEILUNG:
            return game.tell(texts.MYGRA_CANNOT_HEAL)
        if topic in (Noun.MAGIE, Noun.ZAUBER, Noun.UNTERRICHT):
            return game.tell(texts.MYGRA_HAS_NO_MORE_SPELLS if quests.mygra_taught else texts.MYGRA_OFFERS_SPELLS)
    elif number == Person.FOROLL:
        if topic in (Noun.DOLCH, Noun.SCHWERT):
            return game.tell(texts.FOROLL_ON_THE_DAGGER if quests.foroll_paid else texts.FOROLL_PAY_FIRST)
    elif number == Person.PHADRAIG and quests.village_state and topic == Noun.RUDER:
        holder = Place.IN_HANDS_OF + Person.PHADRAIG
        if not things.is_at(game, OARS, holder):
            return game.tell(texts.PHADRAIG_YOU_HAVE_OARS)
        things.move(game, OARS, Place.CARRIED, holder)
        return game.tell(texts.PHADRAIG_HANDS_OARS)
    hand_over(game, number, topic)


def stay_at_the_farm(game):
    party, clock = game.state.party, game.state.clock
    if signed_byte(clock.daytime) < NIGHT_COMES:
        return game.tell(texts.FARMER_COME_AT_NIGHT)
    heal(game, 4, Hero.BOTH)
    party.food = FULL_FOOD
    party.water_aszhanti = party.water_smirga = FULL_WATER
    clock.daytime = DAWN_AGAIN
    game.tell(texts.FARMERS_TAKE_US_IN)


def fetch_the_scarab(game):
    """Mygra had it to recharge it."""
    quests = game.state.quests
    if not scarab_is_with_mygra(game):
        return game.tell(texts.MYGRA_YOU_GOT_IT if quests.mygra_quest == 2 else texts.MYGRA_HAS_IT_NOT)
    if game.state.clock.turn < quests.mygra_waits_until:
        return game.tell(texts.MYGRA_NOT_READY)
    quests.mygra_quest = 2
    things.move(game, SCARAB, Place.CARRIED, Place.IN_HANDS_OF + Person.MYGRA)
    game.tell(texts.MYGRA_RETURNS_IT)


def hand_over(game, number, topic):
    """We want something the character may carry."""
    sentence, party = game.sentence, game.state.party
    person = game.data.persons[number]
    wanted, thing, _ = thing_of(game, topic)
    holder = Place.IN_HANDS_OF + number
    taking = sentence.verb in (Verb.MACHEN, Verb.ZERBRECHEN, Verb.NEHMEN, Verb.SCHAUEN, Verb.OEFFNEN, Verb.GEBEN)
    if topic == Noun.UNTERKUNFT:
        return game.tell(texts.GO_TO_YOUR_ROOMS if taking else texts.NOT_A_HOTEL)

    def keep():
        ending = "en" if thing.gender == grammar.PLURAL else "t"
        game.tell(texts.THAT_IS_MINE, grammar.definite_capital(game, thing.gender), ending, person.name)

    if taking and sentence.verb == Verb.SCHAUEN and topic == Noun.SALAMI and not salami_is_at_home(game):
        return keep()
    if things.is_at(game, wanted, holder):
        if not taking:
            return keep()
        if party.carried > MOST_CARRIED:
            return game.tell(texts.TOO_GREEDY)
        things.move(game, wanted, Place.CARRIED, holder)
        return game.tell(texts.HERE_YOU_GO, person.name, grammar.definite_accusative(game, thing.gender), thing.name)
    game.tell(texts.WOULD_GIVE_IF_I_HAD, grammar.definite_accusative(game, thing.gender), thing.name,
              accusative(game, thing.gender), person.name)


# ---- money ------------------------------------------------------------------------------------

def ask_for_money(game):
    sentence, party, quests = game.sentence, game.state.party, game.state.quests
    noun = sentence.noun
    if noun in ABOUT_PARENTS:
        return game.tell(texts.YOU_HAD_POCKET_MONEY)
    if noun == Noun.PHADRAIG and quests.village_state:
        mending = quests.village_state in BOAT_MENDING
        return game.tell(texts.FISHERS_ARE_POOR if mending else texts.STOP_THE_FISH_THIEF_FIRST)
    if noun != Noun.GULTIBA or not quests.gultiba_quest:
        return game.tell(texts.NOT_THE_BANK)
    if quests.gultiba_quest in REWARD_DUE:
        said = texts.GULTIBA_DANCES_AND_PAYS if quests.gultiba_quest == 3 else texts.GULTIBA_JUMPS_FOR_JOY
        party.gerfs += REWARD // 2 if party.gold_halved else REWARD
        quests.gultiba_quest = REWARD_PAID
        return usher_out(game, Room.SCARBLOOM_74, said)     # with the money we are shown out
    if quests.gultiba_quest == REWARD_PAID:
        return game.tell(texts.NO_MORE_FROM_GULTIBA)
    demanded = sentence.number if sentence.number < 0x8000 else 0
    if demanded > REWARD or Particle.MEHR in (sentence.particle, sentence.particle2):
        return game.tell(texts.FIRMLY_NO_MORE)
    game.tell(texts.REST_AFTER_THE_JOB)
