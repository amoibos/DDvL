"""What is meant by a sentence, given the situation: questions back, "nochmal", "es", collective
words. What the sentence then does is named by an `Action`, unless it was answered already.
"""
from enum import Enum, auto

from . import texts, weather
from .ids import Noun, Particle, Person, Room, Verb

YES, ALSO_YES = 1, 3            # answers
NOUN_ASKED = 2                  # `Game.pending_question`: the answer is the noun
SPECIAL_REPLIES = {1: texts.NOT_IN_THAT_TONE, 2: texts.IT_WAS_NOTHING}  # by special word of the sentence
# what may be said with a single word
ONE_WORD_VERBS = (0, Verb.HELFEN, Verb.SCHAUEN, Verb.SETZEN, Verb.GRABEN, Verb.TRINKEN, Verb.ESSEN, Verb.WARTEN,
                  Verb.GEHEN, Verb.HORCHEN, Verb.SPRINGEN, Verb.SCHLAFEN, Verb.BEZAHLEN, Verb.RIECHEN,
                  Verb.SCHWIMMEN, Verb.KAEMPFEN)
PICTURE_VERBS = (Verb.BILD, Verb.GRAFIK)
SAY_ONLY = {Verb.FARBE: texts.NO_SUCH_COLOUR, Verb.VORSPANN: texts.CREDITS}
PLAIN_REPLIES = {Verb.TASTEN: texts.FEELS_AS_REMEMBERED, Verb.RUFEN: texts.NOBODY_HEARS_US,
                 Verb.KRATZEN: texts.SCRATCHING_IN_VAIN, Verb.KRIECHEN: texts.WALK_IF_YOU_CAN}
# troll of a room, and the one assumed elsewhere
TROLLS = {Room.VOR_DER_BRUECKE: Noun.BRUECKENTROLL, Room.VOR_EINER_HOEHLE_64: Noun.HOEHLENTROLL}
MERCHANTS = ((Person.YAROM, Noun.YAROM), (Person.GULTIBA, Noun.GULTIBA))
QUIET_WAITING_ROOMS = (Room.IM_HEXENHAUS, Room.VOR_DEM_HEXENHAUS)


class Action(Enum):
    DONE = auto()               # answered, nothing else happens in the room
    REST_UNTIL_DAY = auto()
    REST_UNTIL_NIGHT = auto()
    REST_UNTIL_NOON = auto()
    WAIT_FOR = auto()           # for somebody
    ASK = auto()                # the sentence has become a question to somebody
    END_GAME = auto()
    INVENTORY = auto()
    STATUS = auto()
    EXITS = auto()
    PRINTER = auto()
    TIME = auto()
    DEFINE_KEY = auto()
    SAVE = auto()
    LOAD = auto()
    SPELL_LIST = auto()
    PICTURE = auto()
    ANIMATION = auto()
    GO = auto()
    ENTER_ROOM = auto()         # the events of the room we walked into
    ENTER_LAIR = auto()         # the same at the dragon's, where a fight follows


META_ACTIONS = {Verb.BEENDEN: Action.END_GAME, Verb.INVENTAR: Action.INVENTORY, Verb.STATUS: Action.STATUS,
                Verb.AUSGAENGE: Action.EXITS, Verb.DRUCKER: Action.PRINTER, Verb.ZEIT: Action.TIME,
                Verb.TASTE_BELEGEN: Action.DEFINE_KEY, Verb.SPEICHERN: Action.SAVE,
                Verb.ZAUBERLISTE: Action.SPELL_LIST, Verb.LADEN: Action.LOAD, Verb.BILD: Action.PICTURE,
                Verb.GRAFIK: Action.ANIMATION}


def answer(game, number, *values):
    game.tell(number, *values)
    return Action.DONE


def interpret(game):
    """Completes and checks the sentence. None: carry it out."""
    sentence, previous = game.sentence, game.parser.previous
    party, quests = game.state.party, game.state.quests
    if sentence.verb == Verb.NOCHMAL:
        repeat(sentence, previous)
    if sentence.special_word in SPECIAL_REPLIES:
        return answer(game, SPECIAL_REPLIES[sentence.special_word])
    if sentence.verb == Verb.TEXTLAENGE:
        quests.short_text = {Particle.KURZ: 1, Particle.LANG: 0}.get(sentence.particle, quests.short_text ^ 1)
        return answer(game, texts.TEXTS_ARE_SHORT if quests.short_text else texts.TEXTS_ARE_LONG)
    if sentence.verb in SAY_ONLY:
        return answer(game, SAY_ONLY[sentence.verb])
    # the trapdoor, named alone, is another way to load a game; it goes before the picture commands
    trapdoor = sentence.noun == Noun.LATTENVERSCHLAG and sentence.word_count == 1
    if sentence.verb in META_ACTIONS and not (trapdoor and sentence.verb in PICTURE_VERBS):
        return META_ACTIONS[sentence.verb]
    if trapdoor:
        return Action.LOAD
    adjust(game, sentence)
    if party.seated_on:
        announce_standing_up(game)
    if party.hiding:
        game.tell(texts.IN_THE_HIDEOUT)
    if sentence.verb == Verb.LEGEN and sentence.particle == Particle.SICH:
        sentence.verb, sentence.particle = Verb.SCHLAFEN, 0

    if not sentence.word_count:
        return answer(game, texts.NO_TIBETAN)
    if sentence.word_count == 1 and sentence.verb not in ONE_WORD_VERBS:
        return not_understood(game)
    if quests.awaiting_answer:
        if sentence.answer == ALSO_YES:
            sentence.answer = YES
        if not sentence.answer:
            return remind_of_question(game)

    refer_back(game, sentence, previous)
    if not (sentence.verb or sentence.noun or sentence.direction or sentence.answer or sentence.special_word):
        return answer(game, texts.SOMETHING_IS_MISSING_SURELY)
    complete(game, sentence, previous)

    if sentence.verb == Verb.WARTEN:
        return wait(game, sentence)
    if sentence.verb == Verb.BRINGEN and sentence.particle == Particle.SICH and sentence.particle2 == Particle.UM:
        party.hp_1 = 0
        return answer(game, texts.SPELL_BACKFIRES)
    action = find_troll_and_merchant(game, sentence)
    if action:
        return action
    name_collective_nouns(game, sentence)
    if sentence.verb == Verb.MACHEN and Noun.LICHT in (sentence.noun, sentence.noun2):
        return answer(game, texts.HOW_TO_MAKE_LIGHT)
    if sentence.verb == Verb.KLETTERN and sentence.noun == Noun.TREPPE:
        sentence.verb = Verb.GEHEN
    return None


def repeat(sentence, previous):
    for name in ("verb", "verb2", "noun", "noun2", "particle", "particle2", "direction", "answer", "word_count",
                 "number"):
        setattr(sentence, name, getattr(previous, name))


def adjust(game, sentence):
    """Readings that need the sentence before."""
    s = sentence
    if s.verb == Verb.SCHAUEN and s.particle == Particle.SICH and s.particle2 == Particle.UM:
        s.word_count, s.particle, s.particle2 = 1, 0, 0
    if s.verb == Verb.SCHAUEN and s.word_count > 1 and s.particle == Particle.IN and not s.noun:
        s.noun = game.parser.previous.noun
    if s.verb == Verb.WERFEN and not s.noun2 and s.particle == Particle.UEBER:
        s.verb = Verb.ANZIEHEN
    if s.noun == Noun.ALLES and (s.noun2 == Noun.GELD or s.noun3 == Noun.GELD):
        s.noun, s.noun2 = Noun.GELD, s.noun3


def announce_standing_up(game):
    """"(Vom Stuhl aus.)": the party is still sitting."""
    thing = game.data.things[game.data.nouns[game.state.party.seated_on][1]]
    article = game.data.texts[texts.STANDING_UP_FEMININE if thing.gender == 2 else texts.STANDING_UP]
    game.tell(texts.STANDING_UP_FROM, article, thing.name)


def not_understood(game):
    if game.sentence.unknown_word:
        game.parser.drop_pending()
        return answer(game, texts.DID_NOT_UNDERSTAND)
    return answer(game, texts.DO_NOT_UNDERSTAND_SLANG if game.d6() < 3 else texts.SOMETHING_MISSING)


def remind_of_question(game):
    # only one question waits for an answer; the original forgot it when a game was loaded
    game.say(game.data.texts[texts.YOU_WERE_ASKED] + game.data.texts[texts.QUESTION_TO_PASS])
    return Action.DONE


def take_over(sentence, previous, *names):
    for name in names:
        setattr(sentence, name, getattr(previous, name))


def refer_back(game, sentence, previous):
    """"es", and the answer to a question back."""
    s = sentence
    if s.verb == Verb.MACHEN and s.noun == Noun.ES:                    # "mach es"
        take_over(s, previous, "verb", "noun", "answer", "gender")
    if s.noun == Noun.ES:
        take_over(s, previous, "gender", "noun", "special_word")
    if s.noun2 == Noun.ES:
        take_over(s, previous, "special_word", "gender", "noun2")
    if not s.verb and not s.direction and game.pending_question:
        s.word_count += 1
        s.special_word = previous.special_word
        s.noun2 = s.noun
        s.verb = previous.verb
        if game.pending_question == NOUN_ASKED:
            s.noun = previous.noun
        game.pending_question = 0


def complete(game, sentence, previous):
    """A sentence without a verb continues the one before."""
    s = sentence
    if s.direction and s.gender and not s.verb:
        s.verb = previous.verb
        s.word_count += 1
        if not s.noun:
            s.noun = previous.noun
            s.word_count += 1
    if not s.verb and not s.direction and s.noun != Noun.RUDER:
        s.special_word = s.special_word or previous.special_word
        s.verb = previous.verb
        s.noun2 = s.noun2 or previous.noun2
        s.number = previous.number
        s.word_count += 1


def wait(game, sentence):
    """"warte": rest, wait for somebody or just let time pass."""
    particles = sentence.particle, sentence.particle2
    if Particle.TAG in particles:
        return Action.REST_UNTIL_DAY
    if Particle.NACHT in particles:
        return Action.REST_UNTIL_NIGHT
    if sentence.particle == Particle.MITTAG:
        return Action.REST_UNTIL_NOON
    if sentence.noun and Particle.AUF in particles:
        return Action.WAIT_FOR
    if game.state.clock.weather_stage:
        weather.worsen(game)
    room = game.state.room
    if room in QUIET_WAITING_ROOMS:
        game.tell(texts.WAITING_SUSPENSEFULLY)
    elif room == Room.VOR_DER_BRUECKE:
        game.tell(texts.BRIDGE_TROLL_GROWLS)
    else:
        game.tell(texts.WAITING_IS_BORING)
    # in the witch's house and at the charlatan the room goes on while we wait
    return None if room in (*QUIET_WAITING_ROOMS, Room.BEIM_SCHARLATAN) else Action.DONE


def find_troll_and_merchant(game, sentence):
    """"Troll" and "Händler" mean whoever is here."""
    s = sentence
    if s.noun == Noun.TROLL or s.noun2 == Noun.TROLL:
        troll = TROLLS.get(game.state.room)
        if not troll and s.verb not in (Verb.GRUESSEN, Verb.FRAGEN):
            return answer(game, texts.NO_TROLL_HERE)
        if s.noun == Noun.TROLL:
            s.noun = troll or Noun.BRUECKENTROLL
        else:
            s.noun2 = troll or Noun.BRUECKENTROLL
    if Noun.HAENDLER in (s.noun, s.noun2):
        here = [noun for person, noun in MERCHANTS if game.person_is_here(person)]
        if not here:
            return answer(game, texts.NO_MERCHANT_HERE)
        if len(here) == 1:
            if s.noun == Noun.HAENDLER:
                s.noun = here[0]
            else:
                s.noun2 = here[0]
    return None


def collective_noun(game, noun):
    room = game.state.room
    smirga = game.state.party.leader == Noun.SMIRGA
    if noun == Noun.DRACHE:
        if room in (Room.DIE_SCHATZKAMMER_DES_DRACHEN, Room.IN_DER_HOEHLE_103):
            return Noun.TATZELWURM
        return Noun.LINDWURM if Room.EINE_WEITE_EBENE <= room <= Room.IM_DRACHENHORT else noun
    if noun in (Noun.VATER, Noun.ELTERN):
        return Noun.HAR if smirga else Noun.SKLAR
    if noun == Noun.MUTTER:
        return Noun.AGIMA if smirga else Noun.PHIRA
    if noun == Noun.SEIL_108 and room == Room.AUF_DEM_DORFPLATZ:
        return Noun.SEIL_269
    if noun == Noun.FORELLE_94:
        fishing = (room in (Room.AN_EINEM_FLUSS_17, Room.AN_EINEM_FLUSS_18)
                   and game.sentence.verb in (Verb.SCHAUEN, Verb.NEHMEN))
        return noun if fishing else Noun.FORELLE_274
    if noun == Noun.MAGIER:
        if Room.IM_GARTEN <= room <= Room.BEI_SKEEVE_63 or room == Room.IM_WALD_53:
            return Noun.SKEEVE
        return Noun.MYGRA if room == Room.BEIM_SCHARLATAN else noun
    return noun


def name_collective_nouns(game, sentence):
    sentence.noun = collective_noun(game, sentence.noun)
    sentence.noun2 = collective_noun(game, sentence.noun2)


def epilogue(game):
    """A standard answer is sometimes followed by a comment."""
    if game.d20() > 11:
        game.tell(texts.THAT_WAS_NOTHING)
    return Action.DONE


def shrug(game, verb):
    """General answer to a command that does nothing here."""
    if verb == Verb.ZERBRECHEN:
        game.tell(texts.YOU_ROWDY if game.d6() > 3 else texts.WILL_NOT_BREAK_IT)
    else:
        low, high, middle = ((texts.NOTHING_EXCITING, texts.NOTHING_AT_ALL, texts.NOTHING_SPECIAL)
                             if verb == Verb.SCHAUEN else
                             (texts.IMPOSSIBLE, texts.NOTHING_BETTER, texts.RATHER_RIDICULOUS))
        if game.d6() < 3:
            game.tell(low)
        else:
            game.tell(high if game.d6() > 3 else middle)
    return epilogue(game)


def general_reply(game):
    """For a command no verb of its own has dealt with."""
    sentence = game.sentence
    if sentence.verb == Verb.MORDEN:
        return answer(game, texts.NOT_DOING_YOUR_DIRTY_WORK)
    if sentence.verb == Verb.ENTSCHULDIGEN:
        return answer(game, texts.I_APOLOGIZE)
    if sentence.direction:
        return Action.GO
    if sentence.verb in (Verb.SCHAUEN, Verb.ZERBRECHEN):
        return shrug(game, sentence.verb)
    if sentence.verb in PLAIN_REPLIES:
        game.tell(PLAIN_REPLIES[sentence.verb])
        return epilogue(game)
    if sentence.verb in (Verb.GEHEN, Verb.FOLGEN):
        person = game.person_meant(sentence.noun)
        if person is not None and game.person_is_here(person):
            return answer(game, texts.ALREADY_HERE, game.data.persons[person].name)
        return answer(game, texts.NAME_A_DIRECTION)
    return shrug(game, None)
