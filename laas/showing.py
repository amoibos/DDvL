"""Showing things to people and what they say about them."""
from . import grammar, texts, things
from .handling import say_not_carried, say_person_absent, thing_of
from .ids import Item, Noun, Person, Place, ThingKind
from .interpret import NOUN_ASKED

BOAT_REPAIRED_AFTER = 3         # `Quests.village_state`: up to here the fisher still misses his oar
BLADES = (Noun.DOLCH, Noun.SCHWERT, Noun.RAPIER, Noun.DEGEN, Noun.AXT)
ARMOUR = (Noun.ECHSENPANZER, Noun.KETTENHEMD, Noun.LEDERWAMS, Noun.SCHILD)
WEAPONS = (*BLADES, Noun.HARPUNE)

# noun of the person -> noun of the thing -> what is said
REACTIONS = {
    Noun.MYGRA: {
        Noun.SCARABAEUS: texts.MYGRA_ON_SCARAB, Noun.KRAFTWURZEL: texts.MYGRA_ON_ROOT,
        Noun.TRANK: texts.MYGRA_ON_POTION, Noun.HEILKRAUT: texts.MYGRA_SURPRISED},
    Noun.FOROLL: {
        Noun.SCHUPPEN: texts.FOROLL_ON_SCALES, Noun.AGITOR: texts.FOROLL_ON_SHIELD,
        Noun.ZERON: texts.FOROLL_ON_ZERON, Noun.ECHSENPANZER: texts.FOROLL_NOT_WORTH_MUCH,
        Noun.KETTENHEMD: texts.FOROLL_ON_CHAIN_MAIL, Noun.RAPIER: texts.FOROLL_ON_RAPIER,
        Noun.DEGEN: texts.FOROLL_ON_SWORD, Noun.DOLCH: texts.FOROLL_ON_HIS_WORK,
        Noun.SCHWERT: texts.FOROLL_ON_HIS_WORK},
    Noun.OERLI: {
        Noun.SCHUPPEN: texts.OERLI_IMPRESSED, Noun.ZERON: texts.OERLI_FROM_THE_KING,
        Noun.AGITOR: texts.OERLI_BEST_USE_OF_SCALES,
        **dict.fromkeys(ARMOUR, texts.OERLI_APPROVES), **dict.fromkeys(WEAPONS, texts.OERLI_RAISES_HANDS)},
    Noun.BERTA: {
        Noun.SCHUPPEN: texts.BERTA_APPLAUDS, Noun.ZERON: texts.EXCEPTIONAL_WEAPON,
        Noun.AGITOR: texts.THAT_WILL_HELP_YOU,
        **dict.fromkeys(ARMOUR, texts.FIGHTERS_NEED_ARMOUR),
        **dict.fromkeys(WEAPONS, texts.BERTA_INTIMIDATED)},
    Noun.PHADRAIG: {
        **dict.fromkeys(BLADES, texts.FISHER_HAS_ENOUGH_WEAPONS), Noun.FLASCHE: texts.PHADRAIG_ON_BAIT,
        Noun.SEIL_108: texts.PHADRAIG_ON_SWIM_RING, Noun.FORELLE_94: texts.PHADRAIG_ON_TROUT,
        Noun.RUDER: texts.YOU_NEED_THE_OARS},
    Noun.SKEEVE: {
        **dict.fromkeys(BLADES, texts.PREFER_OTHER_WEAPONS), Noun.RUDER: texts.SKEEVE_ON_OAR,
        Noun.NETZ: texts.SKEEVE_ON_NET, Noun.TRANK: texts.SKEEVE_ON_POTION,
        Noun.KRAFTWURZEL: texts.SKEEVE_ON_ROOT, Noun.HEILKRAUT: texts.SKEEVE_ON_HERB,
        Noun.SCARABAEUS: texts.SCARAB_IS_FROM_ME},
    Noun.NICHIDOR: {
        Noun.SCHUPPEN: texts.NICHIDOR_ON_SCALES, Noun.AGITOR: texts.NICHIDOR_ON_HIS_WORK,
        Noun.ECHSENPANZER: texts.NICHIDOR_REMEMBERS_IT, Noun.KETTENHEMD: texts.NICHIDOR_ON_CHAIN_MAIL,
        Noun.RAPIER: texts.NICHIDOR_ON_BLADE, Noun.DEGEN: texts.NICHIDOR_ON_RAPIER,
        Noun.DOLCH: texts.NICHIDOR_ON_JUNK, Noun.SCHWERT: texts.NICHIDOR_ON_JUNK,
        Noun.ZERON: texts.RIGHTFUL_OWNERS},
    Noun.POTIDAN: {
        **dict.fromkeys(BLADES, texts.IS_THIS_A_HOLDUP), Noun.RUDER: texts.NO_USE_FOR_OARS,
        Noun.NETZ: texts.NET_IS_TORN, Noun.TRANK: texts.DRINK_IT_YOURSELF,
        Noun.KRAFTWURZEL: texts.IS_THAT_A_TURNIP, Noun.MONDSCHEINKRAUT: texts.POTIDAN_WANTS_IT,
        Noun.HEILKRAUT: texts.NO_USE_FOR_VEGETABLES, Noun.SCARABAEUS: texts.UNUSUAL_JEWEL},
}
ON_ANYTHING_ELSE = {Noun.SKEEVE: texts.SKEEVE_ON_CURIOSITY}
VEGETABLES = (Noun.KRAFTWURZEL, Noun.HEILKRAUT)


def show(game):
    """"zeige"."""
    sentence = game.sentence
    noun = sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    second = sentence.noun2
    if game.person_meant(noun) is not None:
        if not second:
            game.pending_question = NOUN_ASKED
            return game.tell(texts.WHAT)
        who, what = noun, second
    elif second and game.person_meant(second) is not None:
        who, what = second, noun
    else:
        game.pending_question = NOUN_ASKED
        return game.tell(texts.TO_WHOM)
    if game.person_meant(what) is not None:
        return game.tell(texts.DO_NOT_BOAST)
    present(game, who, what)


def present(game, who, what):
    """The person looks at the thing."""
    party, state = game.state.party, game.state
    person_number = game.person_meant(who)
    person = game.data.persons[person_number]
    number, thing, now = thing_of(game, what)
    if not game.person_is_here(person_number):
        return say_person_absent(game, person_number)
    if thing.kind == ThingKind.ABSTRACT:
        return game.tell(texts.NO_SHOW_OFF)
    if not things.is_at(game, number, Place.CARRIED):
        return say_not_carried(game, thing, now)
    reaction = REACTIONS.get(who, {}).get(what, ON_ANYTHING_ELSE.get(who))
    if who == Noun.PHADRAIG and what in (Noun.RUDER, Noun.NETZ):
        given = Place.IN_HANDS_OF + Person.PHADRAIG
        if what == Noun.NETZ:
            things.move(game, Item.NETZ, given, Place.CARRIED)
            return game.tell(texts.PHADRAIG_THANKS_FOR_NET)
        if state.quests.village_state > BOAT_REPAIRED_AFTER:
            party.reputation += 1
            things.move(game, Item.RUDER, given, Place.CARRIED)
            return game.tell(texts.PHADRAIG_THANKS_FOR_OAR)
        reaction = texts.YOU_NEED_THE_OARS
    if reaction is not None:
        return game.tell(reaction)
    if what in VEGETABLES:
        things.move(game, number, Place.OFFSTAGE, Place.CARRIED)
        return game.tell(texts.FISHER_ON_VEGETABLES)
    hostile = state.persons[person_number].hostile
    article = grammar.definite(game, person.gender) if hostile else ""
    if game.d6() > 3:
        answer = texts.OTHER_WORRIES
    else:
        answer = texts.NOTHING_ELSE_TO_OFFER if game.d6() > 3 else texts.RARELY_SO_INTERESTING
    game.tell(answer, article, person.name)
