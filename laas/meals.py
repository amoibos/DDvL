"""Eating and drinking."""
from . import grammar, health, texts, things
from .handling import be, into_article, say_not_carried, say_not_here, say_person_absent, thing_of, word
from .ids import Hero, Item, Noun, Place, Room, ThingState

FULL_MEAL, FULL_FLASK = 0x96, 100       # `Party.food` and `Party.water_*`
HEAL_PAUSE = 0x32                       # turns until food or water heals again
ROOT_TURNS, ROOT_STRENGTH = 10, 0x32
MOONWEED_FOOD = 0x14
WATERS = (Noun.FLUSS, Noun.SEE, Noun.BRUNNEN, Noun.PFUETZE)     # one drinks from them as they are
BAD_DRINK = 0xC6                        # thing: a fluid better left in its bottle

EAT_REFUSALS = {
    Noun.HUHN: texts.NO_LIVE_POULTRY, Noun.TROETE: texts.NO_SLIMY_TOADSTOOL, Noun.KUH: texts.NOT_VULTURES,
    Noun.EIS: texts.NOT_FOOD, Noun.FLATTLER: texts.TOO_PRETTY_TO_EAT, Noun.GRILLE: texts.NO_CRICKET,
    Noun.SPINNE: texts.NO_SPIDER,
}
BITTER_FOOD = (Noun.BLAETTER, Noun.BLUME, Noun.BAUM, Noun.MOOS)
GOOD_FOOD = (Noun.FORELLE_274, Noun.EI, Noun.SAECKCHEN_REIS, Noun.BROT, Noun.SCHINKEN, Noun.SALAMI, Noun.KRAEUTER)


def consume(game, number):
    """The thing is used up, wherever it was."""
    carried = things.is_at(game, number, Place.CARRIED)
    things.move(game, number, Place.OFFSTAGE, Place.CARRIED if carried else game.state.room)


# ---- eating -----------------------------------------------------------------------------------

def eat(game):
    """"esse"."""
    noun = game.sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.CANNOT_EAT_EVERYTHING)
    person = game.person_meant(noun)
    if person is not None:
        return eat_person(game, person)
    number, thing, now = thing_of(game, noun)
    if things.is_out_of_reach(game, number):
        return say_not_carried(game, thing, now)
    if now.state == ThingState.UNLISTED:
        game.tell(texts.THAT_IS_FOR_DRINKING)
        return drink(game)
    special = {Noun.HEILKRAUT: eat_healing_herb, Noun.KRAFTWURZEL: eat_strength_root,
               Noun.MONDSCHEINKRAUT: eat_moonweed}
    if noun in special:
        return special[noun](game, number)
    if noun in BITTER_FOOD:
        health.wound(game, 2, Hero.BOTH)
        article = {grammar.MASCULINE: texts.ARTICLE_DEN, grammar.NEUTER: texts.ARTICLE_DEM}.get(
            thing.gender, texts.ARTICLE_DER)
        return game.tell(texts.BITTER_TASTE, word(game, article), thing.name)
    if noun in GOOD_FOOD:
        return eat_meal(game, number, thing)
    if noun in EAT_REFUSALS:
        return game.tell(EAT_REFUSALS[noun])
    game.tell(texts.CANNOT_EAT_THAT, grammar.a_thing(thing.gender), thing.name)


def eat_person(game, number):
    person, now = game.data.persons[number], game.state.persons[number]
    if now.room != game.state.room:
        return say_person_absent(game, number)
    if not now.hostile:
        return game.tell(texts.WOULD_BE_THOUGHT_CANNIBALS, person.name)
    if now.hp:
        article = "" if person.gender == grammar.PLURAL else grammar.definite(game, person.gender)
        return game.tell(texts.WOULD_NOT_LIKE_THAT, article, person.name)
    if game.sentence.noun != Noun.WILDSCHWEIN:
        return game.tell(texts.DEAD_ARE_UNAPPETIZING)
    health.heal(game, 1, Hero.BOTH)
    now.room = Place.OFFSTAGE
    game.state.party.food = FULL_MEAL
    game.tell(texts.EAT_BOAR)


def eat_healing_herb(game, number):
    party = game.state.party
    if party.leader == Hero.ASZHANTI:
        party.hp_1 = party.hp_max_1
    else:
        party.hp_2 = party.hp_max_2
    consume(game, number)
    game.tell(texts.HEALING_HERB)


def eat_strength_root(game, number):
    party = game.state.party
    party.herb_strength_turns = ROOT_TURNS
    if party.leader == Hero.SMIRGA:
        party.herb_strength_who = 1
        party.strength_smirga += ROOT_STRENGTH
    else:
        party.herb_strength_who = 2
        party.strength_aszhanti += ROOT_STRENGTH
    consume(game, number)
    game.tell(texts.EAT_STRENGTH_ROOT)


def eat_moonweed(game, number):
    consume(game, number)
    game.state.party.food += MOONWEED_FOOD
    game.tell(texts.MOONWEED_NO_EFFECT)


def eat_meal(game, number, thing):
    state, party, noun = game.state, game.state.party, game.sentence.noun
    if state.clock.turn >= party.next_meal_heal:
        health.heal(game, 2, Hero.BOTH)
        party.next_meal_heal = (state.clock.turn + HEAL_PAUSE) & 0xFFFF
    if noun == Noun.SAECKCHEN_REIS:
        # the sack goes back into the merchant's store
        carried = things.is_at(game, Item.SAECKCHEN_REIS, Place.CARRIED)
        things.move(game, Item.SAECKCHEN_REIS, Room.GULTIBAS_LAGER, Place.CARRIED if carried else state.room)
    else:
        consume(game, number)
    if noun == Noun.FORELLE_274:
        state.quests.trout_caught = 0
    party.food = FULL_MEAL
    game.tell(texts.TASTY_MEAL, grammar.definite_accusative(game, thing.gender), thing.name)


# ---- drinking ---------------------------------------------------------------------------------

def quench(game):
    party = game.state.party
    if party.leader == Hero.ASZHANTI:
        party.water_aszhanti = FULL_FLASK
    else:
        party.water_smirga = FULL_FLASK


def drink_water(game):
    state, party = game.state, game.state.party
    if state.clock.turn >= party.next_water_heal:
        health.heal(game, 1, party.leader)
        party.next_water_heal = (state.clock.turn + HEAL_PAUSE) & 0xFFFF
    quench(game)
    game.tell(texts.COOL_WATER)


def drink_coffee(game):
    quench(game)
    game.tell(texts.COFFEE_QUENCHES_THIRST)


def drink_dragon_blood(game):
    """Raises the number of hit points a hero can have."""
    party = game.state.party
    if party.leader == Hero.SMIRGA:
        party.hp_max_2 += 5
    else:
        party.hp_max_1 += 5
    quench(game)
    game.tell(texts.DRINK_DRAGON_BLOOD)


def drink_bad_stuff(game):
    health.wound(game, 1, game.state.party.leader)
    game.tell(texts.NASTY_STUFF)


def drink_potion(game):
    state = game.state
    carried = things.is_at(game, Item.TRANK, Place.CARRIED)
    things.move(game, Item.TRANK, Room.YAROMS_LAGER, Place.CARRIED if carried else state.room)
    health.heal(game, 10, state.party.leader)
    quench(game)
    game.tell(texts.DRINK_POTION)


# what a fluid does: by the word which was named, and by the thing found in a bottle
BY_NOUN = {Noun.WASSER: drink_water, Noun.DRACHENBLUT: drink_dragon_blood, Noun.FLUESSIGKEIT: drink_bad_stuff}
BY_THING = {Item.WASSER: drink_water, Item.KAFFEE: drink_coffee, Item.DRACHENBLUT: drink_dragon_blood,
            BAD_DRINK: drink_bad_stuff}


def swallow(game, effect):
    if effect:
        return effect(game)
    game.tell(texts.NOTHING_HAPPENS)


def drink(game):
    """"trinke X", "trinke X aus Y"."""
    sentence = game.sentence
    noun, second = sentence.noun, sentence.noun2
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED)
    for named in (second, noun):
        person = game.person_meant(named) if named else None
        if person is not None:
            return drink_person(game, person)
    if noun in WATERS or second in WATERS:
        return drink_from_waters(game)
    if second:
        return drink_out_of(game)
    number, thing, now = thing_of(game, noun)
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    if noun == Noun.TRANK:
        return drink_potion(game)
    if now.state == ThingState.UNLISTED:            # a fluid on its own
        if noun == Noun.KAFFEE:
            return drink_coffee(game)
        if noun == Noun.DRACHENBLUT or noun not in BY_NOUN:
            consume(game, number)
        return swallow(game, BY_NOUN.get(noun))
    if things.inner_place(thing) is None:
        return game.tell(texts.CANNOT_DRINK, grammar.a_thing(thing.gender), thing.name)
    content = things.first_at(game, things.inner_place(thing))
    if not content:
        return game.tell(texts.BOTTLE_IS_EMPTY, thing.name)
    game.tell(texts.I_EMPTY, grammar.definite_accusative(game, thing.gender), thing.name)
    things.move(game, content, Place.OFFSTAGE, things.inner_place(thing))
    swallow(game, BY_THING.get(content))


def drink_person(game, number):
    person, now = game.data.persons[number], game.state.persons[number]
    if now.room != game.state.room:
        return say_person_absent(game, number)
    if not now.hostile:
        return game.tell(texts.CANNOT_DRINK_NAME, person.name)
    game.tell(texts.CANNOT_DRINK, grammar.definite_accusative(game, person.gender), person.name)


def drink_from_waters(game):
    sentence, room = game.sentence, game.state.room
    named = [noun for noun in (sentence.noun, sentence.noun2) if noun]
    if any(things.is_at(game, thing_of(game, noun)[0], room) for noun in named):
        return drink_water(game)
    say_not_here(game, *thing_of(game, sentence.noun2 or sentence.noun)[1:])


def drink_out_of(game):
    """Out of a container which was named."""
    number, thing, _ = thing_of(game, game.sentence.noun)
    vessel_number, vessel, vessel_now = thing_of(game, game.sentence.noun2)
    place = things.inner_place(vessel)
    if place is None:
        return game.say(grammar.capitalized(
            game.fill(texts.NOT_A_CONTAINER, grammar.a_thing(vessel.gender), vessel.name, be(game, vessel.gender))))
    if things.is_out_of_reach(game, vessel_number):
        return say_not_here(game, vessel, vessel_now)
    if things.is_at(game, number, place):
        game.tell(texts.I_EMPTY, grammar.definite_accusative(game, vessel.gender), vessel.name)
        things.move(game, number, Place.OFFSTAGE, place)
        return swallow(game, BY_NOUN.get(game.sentence.noun))
    game.tell(texts.NOT_IN_THERE, grammar.definite(game, thing.gender), thing.name, be(game, thing.gender),
              into_article(game, vessel.gender), vessel.name)
