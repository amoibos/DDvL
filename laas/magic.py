"""Spells outside a fight: invisibility, lifting and fire. Only Aszhanti can cast them."""
from . import grammar, texts, things
from .handling import accusative, nominative, say_not_here, say_person_absent, thing_of, word
from .ids import Hero, Noun, Particle, Place, Room, ThingKind, ThingState
from .interpret import NOUN_ASKED

# `Sentence.special_word` of a spell
KUBL, FIRE, LIFT, UNSI, TOPA = 3, 4, 5, 6, 7
SPELL_BITS = {LIFT: 0, FIRE: 1, KUBL: 2, UNSI: 3, TOPA: 4}     # in `Party.known_spells`
COMBAT_SPELLS = (KUBL, TOPA)


def knows(game, bit):
    return game.state.party.known_spells >> bit & 1


def practised(game, said, *values):
    """A spell which worked, however little, counts."""
    game.tell(said, *values)
    game.state.party.spell_practice += 1


def ending(gender):
    return "en" if gender == grammar.PLURAL else "t"


def cast(game):
    """"zaubere" outside a fight."""
    sentence, state = game.sentence, game.state
    spell = sentence.special_word
    if state.party.leader == Hero.SMIRGA:
        return game.tell(texts.CANNOT_CAST_SPELLS)
    target = sentence.noun if spell and sentence.noun != Noun.ZAUBER else sentence.noun2
    if target == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    if not spell and Noun.ZAUBER in (sentence.noun, sentence.noun2):
        if sentence.noun2 and game.person_meant(sentence.noun2) is not None:
            sentence.noun = sentence.noun2
        return game.tell(texts.WHICH_ONE)
    if not target:
        game.pending_question = 0 if spell else NOUN_ASKED
        return game.tell(texts.ON_WHAT)
    if state.room == Room.DIE_MAGIERGILDE:
        return game.tell(texts.I_DO_NOT_DARE)
    if spell in COMBAT_SPELLS:
        known = knows(game, SPELL_BITS[spell])
        return game.tell(texts.NO_COMBAT_SPELL_HERE if known else texts.UNKNOWN_SPELL)
    if target == Noun.BETTLER and spell != UNSI:
        return game.tell(texts.NOT_THE_BEGGAR)
    if target == Noun.SKELETT and spell != UNSI:
        return game.tell(texts.WOULD_NOT_IMPRESS_SKELETON)
    if spell not in SPELL_BITS or not knows(game, SPELL_BITS[spell]):
        return game.tell(texts.UNKNOWN_SPELL)
    on_self, on_person, on_thing = SPELLS[spell]
    if sentence.particle == Particle.SICH:
        return practised(game, on_self)
    number = game.person_meant(target)
    if number is None:
        number, thing, now = thing_of(game, target)
        if not any(things.is_at(game, number, place) for place in (Place.CARRIED, state.room)):
            return say_not_here(game, thing, now)
        return on_thing(game, target, thing, now)
    person, now = game.data.persons[number], state.persons[number]
    if not game.person_is_here(number):
        return say_person_absent(game, number)
    if not now.hp:
        article = grammar.definite(game, person.gender) if now.hostile else ""
        return game.tell(texts.ALREADY_DEAD, article, person.name)
    on_person(game, person, now.hostile)


# ---- invisibility -----------------------------------------------------------------------------

def hide_person(game, person, hostile):
    gender = person.gender
    if not hostile:
        he = word(game, texts.PRONOUN_ER if gender == grammar.MASCULINE else texts.PRONOUN_SIE)
        return practised(game, texts.INVISIBLE_PERSON, person.name, he, he)
    practised(game, texts.INVISIBLE_MONSTER, grammar.definite_accusative(game, gender), person.name,
              grammar.definite(game, gender), nominative(game, gender), accusative(game, gender))


def hide_thing(game, noun, thing, now):
    gender = thing.gender
    practised(game, texts.INVISIBLE_THING, grammar.definite_accusative(game, gender), thing.name, ending(gender),
              nominative(game, gender), nominative(game, gender), ending(gender))


# ---- lifting ----------------------------------------------------------------------------------

def lift_person(game, person, hostile):
    article = ""
    if hostile:
        article = word(game, texts.ARTICLE_DER if person.gender == grammar.FEMININE else texts.ARTICLE_DEM)
    practised(game, texts.HAIR_STANDS_ON_END, article, person.name, nominative(game, person.gender))


def lift_thing(game, noun, thing, now):
    gender = thing.gender
    if thing.kind == ThingKind.FURNITURE:
        return practised(game, texts.LIFTS_OFF_AND_CRASHES, ending(gender), grammar.definite(game, gender),
                         thing.name, ending(gender))
    if thing.kind == ThingKind.CREATURE:
        return practised(game, texts.LIFTS_OFF_SURPRISED, grammar.definite(game, gender), thing.name,
                         nominative(game, gender), ending(gender))
    practised(game, texts.ONLY_A_VIBRATION)


# ---- fire -------------------------------------------------------------------------------------

def burn_person(game, person, hostile):
    gender = person.gender
    if not hostile:
        he = word(game, texts.PRONOUN_ER if gender == grammar.MASCULINE else texts.PRONOUN_SIE)
        return practised(game, texts.FIREBALL_PAST_PERSON, person.name, he)
    him = word(game, texts.PRONOUN_IHR if gender == grammar.FEMININE else texts.PRONOUN_IHM)
    practised(game, texts.FIREBALL_SWATTED, him, ending(gender), grammar.definite(game, gender), person.name,
              ending(gender))


def burn_thing(game, noun, thing, now):
    if now.state == ThingState.BURNING:
        return game.tell(texts.ALREADY_BURNING, grammar.definite_capital(game, thing.gender), thing.name)
    if noun != Noun.FACKEL:
        return game.tell(texts.NO_ARSON)
    now.state = ThingState.BURNING
    practised(game, texts.TORCH_BURNS_NOW)


# spell -> what is said when aimed at ourselves, what happens to a person, to a thing
SPELLS = {UNSI: (texts.INVISIBLE_OURSELVES, hide_person, hide_thing),
          LIFT: (texts.SPELL_TOO_WEAK_FOR_US, lift_person, lift_thing),
          FIRE: (texts.SMIRGA_COMPLAINS, burn_person, burn_thing)}
