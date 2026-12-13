"""Carrying out a sentence: which part of the game answers which verb."""
from . import (actions, combat, doors, handling, interpret, looking, magic, meals, resting, showing, surroundings,
               talk, texts, things, trading, walking)
from .ids import Noun, Particle, Person, Room, Verb
from .interpret import Action

HANDLERS = {
    Verb.NEHMEN: handling.take, Verb.LEGEN: handling.put_down, Verb.ZERBRECHEN: actions.break_thing,
    Verb.LESEN: looking.read, Verb.ANZIEHEN: actions.put_on, Verb.AUSZIEHEN: actions.take_off,
    Verb.AUFSCHLIESSEN: doors.unlock_door, Verb.ABSCHLIESSEN: doors.lock_door,
    Verb.FRAGEN: talk.ask, Verb.GRUESSEN: talk.ask, Verb.SPRECHEN: talk.ask, Verb.BITTEN: talk.request,
    Verb.KAUFEN: trading.buy, Verb.BESTELLEN: trading.buy, Verb.VERKAUFEN: trading.sell,
    Verb.SUCHEN: looking.search_for, Verb.KLETTERN: actions.climb, Verb.HORCHEN: surroundings.listen,
    Verb.RIECHEN: surroundings.smell, Verb.SCHWIMMEN: surroundings.swim, Verb.TRINKEN: meals.drink,
    Verb.ESSEN: meals.eat, Verb.GRABEN: actions.dig, Verb.EINSCHLAGEN: actions.smash,
    Verb.FUELLEN: handling.fill_into, Verb.LEEREN: handling.take_out_of, Verb.KLOPFEN: doors.knock,
    Verb.GEBEN: handling.give, Verb.SETZEN: actions.sit, Verb.STEHEN: actions.stand_up,
    Verb.VERSTECKEN: handling.hide, Verb.SPRINGEN: actions.jump, Verb.BEWEGEN: handling.push,
    Verb.ZIEHEN: handling.pull, Verb.ZEIGEN: showing.show, Verb.SPIELEN: actions.play,
}
NOTHING_TO_EXAMINE = (Noun.BODEN, Noun.HIMMEL, Noun.DECKE)


def sleep(game):
    resting.sleep(game, combat.resolve)


def offer(game):
    """An offer can turn out to be a question about a job."""
    if trading.offer(game) == Action.ASK:
        talk.ask(game)


def look(game):
    """True if something closer was looked at."""
    sentence = game.sentence
    if sentence.particle == Particle.NACH and sentence.noun2:
        looking.search_in(game)
    elif sentence.particle == Particle.IN:
        looking.look_inside(game)
    elif sentence.particle == Particle.HINTER:
        looking.look_behind(game)
    elif sentence.noun in NOTHING_TO_EXAMINE:
        game.tell(texts.NOTHING_TO_SEE_THERE)
    else:
        return looking.examine(game)
    return True


def cast_or_throw(game):
    """Spells are cast, everything else is thrown."""
    sentence = game.sentence
    if sentence.verb == Verb.ZAUBERN:           # "zaubere x auf y" means "wirf Zauber x auf y"
        sentence.noun3, sentence.noun2, sentence.noun = sentence.noun2, sentence.noun, Noun.ZAUBER
    if sentence.special_word or Noun.ZAUBER in (sentence.noun, sentence.noun2):
        return magic.cast(game)
    return handling.throw(game)


def carry_out(game):
    """Does what the sentence says. Returns an `Action` if something is left to do."""
    sentence, state = game.sentence, game.state
    if game.person_is_here(Person.SABRINA):
        game.tell(texts.WITCH_SEES_US)
        state.party.hp_1 = 0
        return game.tell(texts.WITCH_KILLS_US)
    verb = sentence.verb
    if verb == Verb.KAEMPFEN:
        state.party.fight = combat.WE_ATTACK
        return combat.resolve(game)
    if verb == Verb.VERLASSEN and walking.default_direction(game):
        return None
    if verb == Verb.OEFFNEN:
        return (doors.open_door if sentence.noun == Noun.TUERE else looking.open_or_read)(game)
    if verb == Verb.SCHLIESSEN:
        return (doors.close_door if sentence.noun == Noun.TUERE else looking.open_or_read)(game)
    if verb == Verb.ZEIGEN and (state.room == Room.GULTIBAS_LADEN or game.person_is_here(Person.YAROM)):
        verb = sentence.verb = Verb.BIETEN
    if verb == Verb.SCHAUEN and look(game):
        return None
    if verb in (Verb.ZAUBERN, Verb.WERFEN):
        return cast_or_throw(game)
    handler = {Verb.BIETEN: offer, Verb.SCHLAFEN: sleep, **HANDLERS}.get(verb)
    if handler:
        return handler(game)
    return interpret.general_reply(game)
