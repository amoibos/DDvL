"""Looking closely: at, into, behind, searching and reading."""
from . import grammar, texts, things
from .handling import dative_article, say_not_carried, say_not_here, say_person_absent
from .handling import thing_of, word
from .ids import Hero, Item, Noun, Place, Room, ThingKind, ThingState

MONSTER = 0x80                  # noun "Monster": whoever is hostile here
NOTHING = "Nichts"
SKEEVE_ALLOWS = 2               # `Quests.skeeve_state`: the books may be touched
SPELL_FROM_BOOK = 3             # bit of `Party.known_spells`


def examine(game):
    """"betrachte". False if there is no noun to look at."""
    noun, state = game.sentence.noun, game.state
    if not noun:
        return False
    if noun == Noun.KOMMODE and state.room == Room.SMIRGAS_ZIMMER:
        game.tell(texts.LOOK_AT_CHEST_OF_DRAWERS)
        return True
    if noun == MONSTER:
        foe = next((number for number, person in enumerate(state.persons)
                    if person.room == state.room and person.hp and person.hostile), None)
        if foe is None:
            game.tell(texts.NO_MONSTER_HERE)
            return True
        noun = game.data.nouns.index((True, foe))
    number = game.person_meant(noun)
    if number is not None:
        if state.persons[number].room != state.room:
            say_person_absent(game, number)
        else:
            game.say(game.data.scenery.get(noun) or game.data.texts[texts.NOTHING_TO_RECOGNIZE])
        return True
    examine_thing(game, noun)
    return True


def examine_thing(game, noun):
    number, thing, now = thing_of(game, noun)
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    description = game.data.descriptions.get(noun)
    if description is None:
        return game.tell(texts.UNREMARKABLE if game.d20() > 10 else texts.NOTHING_OF_INTEREST)
    if now.state in (ThingState.BROKEN, ThingState.BURNING):
        pronoun = {grammar.MASCULINE: texts.PRONOUN_ER_CAPITAL, grammar.NEUTER: texts.PRONOUN_ES_CAPITAL}.get(
            thing.gender, texts.PRONOUN_SIE_CAPITAL)
        plural = thing.gender == grammar.PLURAL
        if now.state == ThingState.BROKEN:
            what = texts.ARE_BROKEN if plural else texts.IS_BROKEN
        else:
            what = texts.ARE_BURNING if plural else texts.IS_BURNING
        description += " " + word(game, pronoun) + word(game, what)
    if thing.holder and any(things.is_at(game, other, thing.holder) for other in range(len(game.data.things))):
        description += " " + word(game, texts.SOMETHING_INSIDE)
    game.say(description)


def look_inside(game):
    """"schau in"."""
    noun = game.sentence.noun
    if game.person_meant(noun) is not None:
        return game.tell(texts.CANNOT_STAY_SERIOUS)
    if noun == Noun.BUCH:
        return read(game)
    number, thing, now = thing_of(game, noun)
    if things.is_out_of_reach(game, number):
        if not thing.name:
            return game.tell(texts.NOT_HERE_AT_ALL)
        return game.tell(texts.CANNOT_SEE_ARTICLE_THING, grammar.definite_accusative(game, thing.gender), thing.name)
    if not thing.holder:
        if not thing.name:
            return game.tell(texts.NOTHING_CAN_BE_IN_THERE)
        article = {grammar.PLURAL: "", grammar.FEMININE: "einer"}.get(thing.gender, "einem")
        return game.tell(texts.NOTHING_CAN_BE_IN_THING, article, thing.name)
    inside = things.first_at(game, thing.holder)
    article, name = "", NOTHING
    if inside:
        content, content_state = game.data.things[inside], game.state.things[inside]
        name = content.name
        if (content.kind != ThingKind.ABSTRACT and content_state.state != ThingState.UNLISTED
                and content.gender != grammar.PLURAL):
            article = "eine" if content.gender == grammar.FEMININE else "ein"
    game.tell(texts.THING_CONTAINS, dative_article(game, thing.gender), thing.name, article, name)


def look_behind(game):
    """"schau hinter"."""
    noun = game.sentence.noun
    if not noun:
        return game.tell(texts.BEHIND_WHAT)
    if game.person_meant(noun) is not None:
        return game.tell(texts.STOP_THAT_NONSENSE)
    number, thing, now = thing_of(game, noun)
    if not things.is_at(game, number, game.state.room):
        return say_not_here(game, thing, now)
    game.tell(texts.NOTHING_BEHIND, grammar.definite_accusative(game, thing.gender), thing.name)


def search_in(game):
    """"suche in ... nach ...": is it inside?"""
    sentence, state = game.sentence, game.state
    if Noun.ALLES in (sentence.noun, sentence.noun2):
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    number = game.person_meant(sentence.noun)
    if number is not None:
        person, now = game.data.persons[number], state.persons[number]
        if now.room != state.room:
            return say_person_absent(game, number)
        article = grammar.definite_capital(game, person.gender) if now.hostile else ""
        return game.tell(texts.WILL_NOT_BE_GROPED, article, person.name)
    if game.person_meant(sentence.noun2) is not None:
        return game.tell(texts.NOT_FUNNY)
    holder_number, holder, holder_state = thing_of(game, sentence.noun)
    wanted_number, wanted, _ = thing_of(game, sentence.noun2)
    if things.is_out_of_reach(game, holder_number):
        return say_not_here(game, holder, holder_state)
    if things.inner_place(holder) is None and holder.holder != Place.CARRIED:
        article = {grammar.PLURAL: "", grammar.FEMININE: "einer"}.get(holder.gender, "einem")
        return game.tell(texts.CANNOT_CONTAIN_ANYTHING, article, holder.name)
    found = things.is_at(game, wanted_number, holder.holder)
    game.tell(texts.FOUND_IN if found else texts.CANNOT_FIND_IN,
              grammar.definite_accusative(game, wanted.gender), wanted.name)


def search_for(game):
    """"suche"."""
    noun, state = game.sentence.noun, game.state
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    number = game.person_meant(noun)
    if number is not None:
        person, now = game.data.persons[number], state.persons[number]
        if now.room != state.room:
            return say_person_absent(game, number)
        article = grammar.definite_capital(game, person.gender) if now.hostile else ""
        return game.tell(texts.STANDS_RIGHT_HERE, article, person.name)
    number, thing, now = thing_of(game, noun)
    if things.is_at(game, number, Place.CARRIED):
        return game.tell(texts.CARRYING_IT_ALL_ALONG, grammar.definite_accusative(game, thing.gender), thing.name)
    if not things.is_at(game, number, state.room):
        return say_not_here(game, thing, now)
    if now.state == ThingState.HIDDEN:
        now.state = ThingState.VALUABLE
    reply = texts.IN_FRONT_OF_US_IS if thing.kind == ThingKind.CREATURE else texts.IN_FRONT_OF_US_LIES
    ending = "en" if thing.gender == grammar.PLURAL else "t"
    game.tell(reply, ending, grammar.a_being(thing.gender), thing.name)


def read(game):
    """"lies"."""
    noun, state = game.sentence.noun, game.state
    if state.room == Room.BEI_SKEEVE_61:
        return read_in_library(game)
    if noun == Noun.BUCH:
        return game.tell(texts.BOOK_OF_FLORA if state.room == Room.BEIM_SCHARLATAN else texts.BOOK_NOT_INTERESTING)
    if noun in (Noun.SPRUCHROLLE, Noun.AUDIENZ):
        number = Item.SPRUCHROLLE if noun == Noun.SPRUCHROLLE else Item.AUDIENZ
        if not things.is_at(game, number, Place.CARRIED):
            return say_not_carried(game, game.data.things[number], state.things[number])
        if noun == Noun.AUDIENZ:
            return game.tell(texts.AUDIENCE_LETTER)
        return break_seal(game)
    game.tell(texts.NOTHING_LEGIBLE)


def break_seal(game):
    """The scroll kills whoever opens it."""
    game.state.party.hp_1 = 0
    game.tell(texts.BREAK_SEAL_OF_SCROLL)


def read_in_library(game):
    party = game.state.party
    if game.sentence.noun != Noun.BUCH:
        return game.tell(texts.NOTHING_LEGIBLE)
    if game.state.quests.skeeve_state != SKEEVE_ALLOWS:
        return game.tell(texts.SKEEVE_HANDS_OFF)
    if party.leader == Hero.SMIRGA:
        return game.tell(texts.BOOK_TITLES_UNREADABLE)
    if party.known_spells >> SPELL_FROM_BOOK & 1:
        return game.tell(texts.BOOK_NOTHING_SPECIAL)
    game.tell(texts.BOOKS_IN_STRANGE_LANGUAGE)
    party.known_spells |= 1 << SPELL_FROM_BOOK
    game.tell(texts.LEAF_THROUGH_BOOK)


def open_or_read(game):
    """"öffne" or "schließe" something which is no door."""
    noun = game.sentence.noun
    if noun == Noun.SPRUCHROLLE:
        if not things.is_at(game, Item.SPRUCHROLLE, Place.CARRIED):
            return game.tell(texts.WE_DO_NOT_HAVE_THAT)
        return break_seal(game)
    if noun == Noun.BUCH:
        return read(game)
    game.tell(texts.NO_HANDHOLD)
