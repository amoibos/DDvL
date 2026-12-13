"""The verbs which move things around: take, put down, fill, empty, give and hide."""
from . import grammar, texts, things
from .ids import Hero, Item, Noun, Particle, Person, Place, Room, ThingKind, ThingState
from .interpret import NOUN_ASKED

MOST_CARRIED = 8                        # with more than this nothing else is picked up
FULL_NOUNS = (Noun.FLASCHE, Noun.FELDFLASCHE, Noun.KAFFEEKANNE)         # only liquids go into these
SCARAB_WAITS = 10                       # turns Mygra works on the scarab
HIT_ABOVE = 0x2710                      # a thrown thing hurts if the roll is above this
MYGRA_DONE = 2                          # `Quests.mygra_quest`: nothing more to do
UNNAMED_HERO = "Smirga"


def thing_of(game, noun):
    """(number, data, state) of the thing the noun stands for."""
    number = game.data.nouns[noun][1]
    return number, game.data.things[number], game.state.things[number]


def nouns_of_things(game):
    for noun, (is_person, number) in enumerate(game.data.nouns):
        if noun and not is_person:
            yield noun, number


def word(game, number):
    return game.data.texts[number]


def nominative(game, gender):
    """"er", "es", "sie"."""
    return word(game, {grammar.MASCULINE: texts.PRONOUN_ER, grammar.NEUTER: texts.PRONOUN_ES}.get(
        gender, texts.PRONOUN_SIE))


def accusative(game, gender):
    """"ihn", "es", "sie"."""
    return word(game, {grammar.MASCULINE: texts.PRONOUN_IHN, grammar.NEUTER: texts.PRONOUN_ES}.get(
        gender, texts.PRONOUN_SIE))


def dative_article(game, gender):
    """"der", "den", "dem"."""
    return word(game, {grammar.FEMININE: texts.ARTICLE_DER, grammar.PLURAL: texts.ARTICLE_DEN}.get(
        gender, texts.ARTICLE_DEM))


def into_article(game, gender):
    """"der", "dem": out of or in a container."""
    return word(game, texts.ARTICLE_DER if gender == grammar.FEMININE else texts.ARTICLE_DEM)


def be(game, gender):
    return word(game, texts.ARE if gender == grammar.PLURAL else texts.IS)


def take_up(state):
    """A hidden thing which is picked up is an ordinary one again."""
    if state.state == ThingState.HIDDEN:
        state.state = ThingState.VALUABLE


def put_out(state):
    """A burning thing goes out when it is put down."""
    if state.state == ThingState.BURNING:
        state.state = ThingState.VALUABLE


def article_before(thing, state):
    """"einen" and the like, nothing before something abstract or unlisted."""
    if state.state == ThingState.UNLISTED or thing.kind == ThingKind.ABSTRACT:
        return ""
    return grammar.a_thing(thing.gender)


def say_not_carried(game, thing, state):
    game.tell(texts.SORRY_I_DO_NOT_HAVE, article_before(thing, state), thing.name)


def say_not_here(game, thing, state):
    game.tell(texts.SORRY_NOT_TO_BE_FOUND, article_before(thing, state), thing.name)


def say_person_absent(game, number):
    person, now = game.data.persons[number], game.state.persons[number]
    article = grammar.a_thing(person.gender) if now.hostile else " "
    game.say(grammar.capitalized(game.fill(texts.NOWHERE_TO_BE_SEEN, article, person.name).lstrip()))


# ---- taking -----------------------------------------------------------------------------------

def take(game):
    """"nimm"."""
    sentence, party, state = game.sentence, game.state.party, game.state
    noun = sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    person = game.person_meant(noun)
    if person is not None:
        gender = game.data.persons[person].gender
        if not state.persons[person].hp:
            return game.tell(texts.NO_CARRYING_THE_DEAD)
        return game.tell(texts.ASK_BEFORE_TAKING, accusative(game, gender), nominative(game, gender),
                         accusative(game, gender))
    number, thing, now = thing_of(game, noun)
    if party.carried > MOST_CARRIED:
        return game.tell(texts.TOO_GREEDY)
    if noun == Noun.ALLES:
        return take_all(game)
    if noun == Noun.GELD:
        return take_money(game)
    if sentence.particle in (Particle.AUS, Particle.IN):
        return take_out_of(game, by_hand=True)
    carried, here = things.is_at(game, number, Place.CARRIED), things.is_at(game, number, state.room)
    gender = thing.gender
    if carried and not here:
        return game.tell(texts.ALREADY_CARRYING, grammar.definite_accusative(game, gender), thing.name)
    if thing.kind == ThingKind.ABSTRACT:
        return game.tell(texts.IN_HIGH_SPIRITS)
    if thing.kind == ThingKind.LANDSCAPE:
        return game.tell(texts.STOP_JOKING)
    if not here:
        return say_not_here(game, thing, now)
    if thing.kind == ThingKind.FURNITURE:
        if not thing.name:
            return game.tell(texts.WHY_TAKE_THAT)
        return game.tell(texts.NO_USE_TAKING, dative_article(game, gender), thing.name, accusative(game, gender))
    if thing.kind == ThingKind.FIXTURE:
        if not thing.name:
            return game.tell(texts.TOO_HEAVY_TRY_YOURSELF)
        strong = word(game, texts.PRONOUN_ICH) if party.leader == Hero.SMIRGA else UNNAMED_HERO
        return game.tell(texts.TOO_HEAVY_FOR_PERSON, strong, grammar.definite_accusative(game, gender), thing.name)
    if thing.kind == ThingKind.CREATURE and now.state != ThingState.TAME:
        ending = "en" if gender == grammar.PLURAL else "t"
        return game.tell(texts.KEEPS_ESCAPING_ME, grammar.definite_capital(game, gender), thing.name, ending)
    if now.state == ThingState.UNLISTED:
        if number == Item.DRACHENBLUT and state.room == Room.BEIM_SCHARLATAN:
            things.move(game, Item.DRACHENBLUT, Place.OFFSTAGE, state.room)
        return game.tell(texts.WOULD_RUN_THROUGH_FINGERS, grammar.definite_accusative(game, gender), thing.name)
    if thing.kind == ThingKind.CONTAINER:
        things.move(game, number, Place.CARRIED, state.room)
        take_up(now)
        game.tell(texts.NOW_WE_HAVE, grammar.a_thing(gender), thing.name)


def take_all(game):
    sentence, state = game.sentence, game.state
    taken = []
    for noun, number in nouns_of_things(game):
        thing, now = game.data.things[number], state.things[number]
        if (thing.kind != ThingKind.CONTAINER or not things.is_at(game, number, state.room)
                or now.state in (ThingState.HIDDEN, ThingState.UNLISTED)
                or (sentence.particle == Particle.AUSSER and noun == sentence.noun2)):
            continue
        things.move(game, number, Place.CARRIED, state.room)
        taken.append(f"{grammar.a_thing(thing.gender)} {thing.name}")
        if state.party.carried > MOST_CARRIED:
            break
    say_moved(game, taken, texts.TAKEN_SUFFIX)


def say_moved(game, items, suffix):
    """"Wir haben a, b und c genommen." """
    start = word(game, texts.WE_HAVE) + ", ".join(items) if items else word(game, texts.I_HAVE_NOTHING)
    sentence = start + word(game, suffix) + "."
    if len(items) > 1:
        sentence = grammar.before_last_comma(sentence, word(game, texts.AND))
    game.say(grammar.capitalized(sentence))


def take_money(game):
    party, room = game.state.party, game.state.rooms[game.state.room]
    amount = game.sentence.number
    if not amount:
        if not room.gold:
            return game.tell(texts.NO_MONEY_HERE)
        party.gerfs += room.gold
        game.tell(texts.TOOK_ALL_GERFS, room.gold)
        room.gold = 0
    elif room.gold < amount:
        game.tell(texts.NOT_THAT_MUCH_MONEY_HERE)
    else:
        party.gerfs += amount
        room.gold -= amount
        game.tell(texts.TOOK_GERFS, amount)


# ---- putting down -----------------------------------------------------------------------------

def put_down(game):
    """"lege"."""
    sentence, state = game.sentence, game.state
    noun = sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    if game.person_meant(noun) is not None:
        return game.tell(texts.THAT_IS_NONSENSE)
    if noun == Noun.ALLES:
        return put_down_all(game)
    if noun == Noun.GELD:
        return put_down_money(game)
    number, thing, now = thing_of(game, noun)
    if not things.is_at(game, number, Place.CARRIED):
        return say_not_carried(game, thing, now)
    drop(game, number)
    game.tell(texts.GOT_RID_OF, grammar.definite_accusative(game, thing.gender), thing.name)


def drop(game, number):
    """Puts a carried thing down in the current room."""
    things.move(game, number, game.state.room, Place.CARRIED)
    put_out(game.state.things[number])


def put_down_all(game):
    sentence = game.sentence
    dropped = []
    for noun, number in nouns_of_things(game):
        if (not things.is_at(game, number, Place.CARRIED)
                or (sentence.particle == Particle.AUSSER and noun == sentence.noun2)):
            continue
        thing = game.data.things[number]
        drop(game, number)
        dropped.append(f"{grammar.a_thing(thing.gender)} {thing.name}")
    say_moved(game, dropped, texts.PUT_DOWN_SUFFIX)


def put_down_money(game):
    party, room = game.state.party, game.state.rooms[game.state.room]
    amount = game.sentence.number
    if not amount:
        room.gold += party.gerfs
        party.gerfs = 0
        game.tell(texts.PUT_ALL_MONEY_DOWN)
    elif amount > party.gerfs:
        game.tell(texts.NOT_THAT_MUCH_MONEY)
    else:
        room.gold += amount
        party.gerfs -= amount
        game.tell(texts.PUT_GERFS_DOWN, amount)


# ---- containers -------------------------------------------------------------------------------

def fill_into(game):
    """"fülle X in Y", "tue X in Y"."""
    sentence, state = game.sentence, game.state
    nouns = [sentence.noun, sentence.noun2]
    if not sentence.noun2:
        game.pending_question = NOUN_ASKED
        person = game.person_meant(sentence.noun) is not None
        first_inner = not person and things.inner_place(thing_of(game, sentence.noun)[1]) is not None
        return game.tell(texts.WITH_WHAT if first_inner else texts.FILL_WITH_WHAT)
    if any(game.person_meant(noun) is not None for noun in nouns):
        return game.tell(texts.NO_GENIE)
    content, container = (thing_of(game, noun) for noun in nouns)
    if things.inner_place(container[1]) is None:
        if things.inner_place(content[1]) is not None:
            content, container, nouns = container, content, nouns[::-1]
        else:
            thing = (container if sentence.particle == Particle.IN else content)[1]
            return game.tell(texts.NOT_A_CONTAINER, grammar.a_being(thing.gender), thing.name, be(game, thing.gender))
    number, thing, now = content
    vessel_number, vessel, _ = container
    if state.room == Room.SMIRGAS_ELTERNHAUS:
        things.move(game, Item.WASSER, state.room, 0)
        if not state.quests.tap_turns:
            things.move(game, Item.WASSER, Place.OFFSTAGE, state.room)
    if thing.kind != ThingKind.CONTAINER:
        return game.tell(texts.POINTLESS_SHORT)
    if things.is_out_of_reach(game, vessel_number):
        return say_not_here(game, vessel, container[2])
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    if things.first_at(game, things.inner_place(vessel)):
        return game.tell(texts.ALREADY_FILLED)
    if nouns[1] in FULL_NOUNS and now.state != ThingState.UNLISTED:
        return game.tell(texts.LIQUIDS_ONLY, vessel.name)
    if nouns[0] == Noun.DRACHENBLUT:
        source = state.room
    else:
        source = Place.CARRIED if things.is_at(game, number, Place.CARRIED) else 0
    things.move(game, number, things.inner_place(vessel), source)
    game.tell(texts.PUT_INTO, grammar.definite_accusative(game, thing.gender), thing.name,
              grammar.definite_accusative(game, vessel.gender), vessel.name)


def say_nothing_fits(game, thing):
    article = {grammar.PLURAL: "", grammar.FEMININE: "einer"}.get(thing.gender, "einem")
    game.tell(texts.CANNOT_EMPTY, article, thing.name, accusative(game, thing.gender))


def take_out_of(game, by_hand=False):
    """"nimm X aus Y" (`by_hand`), "leere Y"."""
    sentence = game.sentence
    second = sentence.noun2
    if game.person_meant(sentence.noun) is not None or (second and game.person_meant(second) is not None):
        return game.tell(texts.NO_GENIE)
    first = thing_of(game, sentence.noun)
    if second:
        item, container = first, thing_of(game, second)
        if things.inner_place(item[1]) is not None:
            item, container = container, item
        elif things.inner_place(container[1]) is None:
            return say_nothing_fits(game, container[1])
        if things.is_out_of_reach(game, container[0]):
            return say_not_here(game, *container[1:])
        if things.is_at(game, item[0], things.inner_place(container[1])):
            return empty(game, item, container, by_hand)
        thing, vessel = item[1], container[1]
        return game.tell(texts.NOT_IN_THERE, grammar.definite(game, thing.gender), thing.name, be(game, thing.gender),
                         into_article(game, vessel.gender), vessel.name)
    number, thing, now = first
    if now.state == ThingState.UNLISTED or things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    if things.inner_place(thing) is None:
        return say_nothing_fits(game, thing)
    inner = things.first_at(game, things.inner_place(thing))
    if inner:
        return empty(game, (inner, game.data.things[inner], game.state.things[inner]), first, by_hand)
    game.tell(texts.NOTHING_INSIDE, into_article(game, thing.gender), thing.name)


def empty(game, item, container, by_hand):
    """Takes something out of a container, or tips it out."""
    number, thing, now = item
    vessel = container[1]
    place = things.inner_place(vessel)
    article = into_article(game, vessel.gender)
    if now.state == ThingState.UNLISTED:
        game.say(game.fill(texts.I_EMPTY_OUT_OF, grammar.definite_accusative(game, thing.gender), thing.name,
                           article, vessel.name)
                 + game.fill(texts.SEEPS_INTO_GROUND, nominative(game, thing.gender)))
        things.move(game, number, Place.OFFSTAGE, place)
        return
    if by_hand:
        if game.state.party.carried > MOST_CARRIED:
            return game.tell(texts.TOO_GREEDY)
        game.tell(texts.I_TAKE_OUT_OF, grammar.definite_accusative(game, thing.gender), thing.name, article,
                  vessel.name)
    else:
        ending = "en" if thing.gender == grammar.PLURAL else "t"
        one = {grammar.PLURAL: "", grammar.MASCULINE: "ein"}.get(thing.gender, "eine")
        game.tell(texts.EMPTYING_REVEALS, grammar.definite_accusative(game, vessel.gender), vessel.name, ending,
                  one, thing.name)
    things.move(game, number, Place.CARRIED if by_hand else game.state.room, place)


# ---- giving and hiding ------------------------------------------------------------------------

def give(game):
    """"gib <person> <thing>"."""
    sentence, state = game.sentence, game.state
    if not sentence.noun2:
        game.pending_question = NOUN_ASKED
        return game.tell(texts.WHAT if game.person_meant(sentence.noun) is not None else texts.TO_WHOM)
    if game.person_meant(sentence.noun2) is not None and game.person_meant(sentence.noun) is None:
        sentence.noun, sentence.noun2 = sentence.noun2, sentence.noun
    number = game.person_meant(sentence.noun)
    if number is None:
        thing = thing_of(game, sentence.noun)[1]
        return game.tell(texts.WOULD_NOT_NEED_IT, grammar.definite_capital(game, thing.gender), thing.name)
    if game.person_meant(sentence.noun2) is not None:
        return game.tell(texts.SLAVE_TRADE_FORBIDDEN_FRIEND)
    person, now = game.data.persons[number], state.persons[number]
    if now.room != state.room:
        return say_person_absent(game, number)
    if now.hostile:
        article = "" if person.gender == grammar.PLURAL else grammar.definite(game, person.gender)
        return game.tell(texts.DO_NOT_GIVE_AWAY, article, person.name)
    if sentence.noun2 in (Noun.ALLES, Noun.GELD):
        return give_money(game, person)
    given, thing, state_of_thing = thing_of(game, sentence.noun2)
    if not things.is_at(game, given, Place.CARRIED):
        return say_not_carried(game, thing, state_of_thing)
    if sentence.noun == Noun.MYGRA and sentence.noun2 == Noun.SCARABAEUS:
        quests = state.quests
        if quests.mygra_quest == MYGRA_DONE:
            return game.tell(texts.MYGRA_CANNOT_DO_MORE)
        quests.mygra_quest = 1
        quests.mygra_waits_until = (state.clock.turn + SCARAB_WAITS) & 0xFFFF
        things.move(game, Item.SCARABAEUS, Place.IN_HANDS_OF + Person.MYGRA, Place.CARRIED)
        return game.tell(texts.NICE_SCARAB)
    things.move(game, given, Place.IN_HANDS_OF + number, Place.CARRIED)
    game.tell(texts.THANKS_AND_PUTS_AWAY, person.name, grammar.definite_accusative(game, thing.gender), thing.name)


def give_money(game, person):
    sentence, party = game.sentence, game.state.party
    if Noun.GELD not in (sentence.noun2, sentence.noun3):
        return game.tell(texts.WE_NEED_OUR_THINGS)
    if not party.gerfs:
        return game.tell(texts.CANNOT_AFFORD_THAT)
    sentence.number = sentence.number or party.gerfs
    if sentence.number > party.gerfs:
        return game.tell(texts.NOT_ENOUGH_MONEY)
    party.gerfs -= sentence.number
    game.tell(texts.I_PAY_GERFS, "", person.name, sentence.number)


def hide(game):
    """"verstecke"."""
    sentence, state = game.sentence, game.state
    if sentence.particle == Particle.SICH:
        return game.tell(texts.NO_POINT_IN_HIDING)
    if not sentence.noun:
        return game.tell(texts.WHAT)
    if game.person_meant(sentence.noun) is not None:
        return game.tell(texts.CAN_ONLY_HIDE_THINGS)
    number, thing, now = thing_of(game, sentence.noun)
    gender = thing.gender
    if thing.kind == ThingKind.CONTAINER:
        if things.is_at(game, number, Place.CARRIED):
            things.move(game, number, state.room, Place.CARRIED)
        elif not things.is_at(game, number, state.room):
            return say_not_here(game, thing, now)
        now.state = ThingState.HIDDEN
        game.tell(texts.WELL_HIDDEN, grammar.definite_capital(game, gender), thing.name, be(game, gender),
                  accusative(game, gender))
    elif thing.kind in (ThingKind.CREATURE, ThingKind.FIXTURE):
        reply = texts.WOULD_NOT_STAY_HIDDEN if thing.kind == ThingKind.CREATURE else texts.DOES_NOT_BUDGE
        game.tell(reply, grammar.definite_capital(game, gender), thing.name)
    elif thing.kind == ThingKind.FURNITURE:
        game.tell(texts.POINTLESS_TO_HIDE, grammar.a_thing(gender), thing.name)
    elif thing.kind == ThingKind.LANDSCAPE:
        game.tell(texts.CANNOT_REACH, grammar.definite_accusative(game, gender), thing.name)
    elif thing.kind == ThingKind.ABSTRACT:
        game.tell(texts.CANNOT_HIDE_THAT, thing.name)


# ---- pulling and pushing ----------------------------------------------------------------------

def pull(game):
    """"ziehe an"."""
    sentence, state = game.sentence, game.state
    if not sentence.noun:
        return game.tell(texts.ONTO_WHAT)
    number = game.person_meant(sentence.noun)
    if number is not None:
        person, now = game.data.persons[number], state.persons[number]
        if now.room != state.room:
            return say_person_absent(game, number)
        pronoun = word(game, {grammar.MASCULINE: texts.PRONOUN_IHM, grammar.PLURAL: texts.HIS}.get(
            person.gender, texts.PRONOUN_IHR))
        article = ""
        if now.hostile:
            article = word(game, texts.ARTICLE_DEM_CAPITAL if person.gender == grammar.MASCULINE
                           else texts.ARTICLE_DER_CAPITAL)
        return game.tell(texts.WOULD_MIND_PULLING, article, person.name, pronoun)
    number, thing, now = thing_of(game, sentence.noun)
    if thing.kind == ThingKind.ABSTRACT:
        return game.tell(texts.CANNOT_PULL_THAT, thing.name)
    if thing.kind == ThingKind.LANDSCAPE:
        return game.tell(texts.CANNOT_GET_AT, grammar.definite_accusative(game, thing.gender), thing.name)
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    if thing.kind in (ThingKind.FIXTURE, ThingKind.CREATURE):
        reply = texts.DOES_NOT_BUDGE if thing.kind == ThingKind.FIXTURE else texts.RUNS_AWAY
        return game.tell(reply, grammar.definite_capital(game, thing.gender), thing.name)
    game.tell(texts.PULL_IN_VAIN, dative_article(game, thing.gender), thing.name)


def push(game):
    """"bewege", "schiebe"."""
    sentence, state = game.sentence, game.state
    if not sentence.noun:
        return game.tell(texts.FITNESS_FAN if sentence.particle == Particle.SICH else texts.WHAT)
    number = game.person_meant(sentence.noun)
    if number is not None:
        person, now = game.data.persons[number], state.persons[number]
        if now.room != state.room:
            return say_person_absent(game, number)
        article = grammar.definite_capital(game, person.gender) if now.hostile else ""
        own = word(game, texts.MY if person.gender == grammar.FEMININE else texts.HIS_OBJECT)
        return game.tell(texts.WOULD_NOT_LIKE_PUSHING, article, person.name, accusative(game, person.gender), own)
    number, thing, now = thing_of(game, sentence.noun)
    if thing.kind == ThingKind.ABSTRACT:
        return game.tell(texts.CANNOT_MOVE_NAME, thing.name)
    if thing.kind == ThingKind.LANDSCAPE:
        return game.tell(texts.CANNOT_GET_AT, grammar.definite_accusative(game, thing.gender), thing.name)
    if things.is_out_of_reach(game, number):
        return say_not_here(game, thing, now)
    if thing.kind in (ThingKind.FIXTURE, ThingKind.CREATURE):
        reply = texts.DOES_NOT_BUDGE if thing.kind == ThingKind.FIXTURE else texts.RUNS_AWAY
        return game.tell(reply, grammar.definite_capital(game, thing.gender), thing.name)
    game.tell(texts.MOVED_NOTHING_FOUND, grammar.definite_accusative(game, thing.gender), thing.name)


# ---- throwing ---------------------------------------------------------------------------------

def throw(game):
    """"wirf": throwing something away or at somebody."""
    sentence, state = game.sentence, game.state
    noun = sentence.noun               # not asked for: without one the original takes word 0, the key
    if game.person_meant(noun) is not None:
        return throw_at(game, game.person_meant(noun))
    if noun == Noun.ALLES:
        return throw_all(game)
    number, thing, now = thing_of(game, noun)
    if cannot_be_thrown(game, thing, now):
        return None
    if not things.is_at(game, number, Place.CARRIED):
        return say_not_carried(game, thing, now)
    things.move(game, number, state.room, Place.CARRIED)
    game.tell(texts.THROW_IT_AWAY, grammar.definite_accusative(game, thing.gender), thing.name)


def cannot_be_thrown(game, thing, now):
    """Says why, if this is nothing one can throw."""
    if now.state == ThingState.UNLISTED:
        game.tell(texts.LIQUID_CANNOT_BE_THROWN, thing.name)
    elif thing.kind == ThingKind.ABSTRACT:
        game.tell(texts.MUST_BE_A_JOKE)
    elif thing.kind == ThingKind.FIXTURE:
        game.tell(texts.CANNOT_BE_MOVED_AWAY, grammar.definite_capital(game, thing.gender), thing.name)
    elif thing.kind == ThingKind.LANDSCAPE:
        game.tell(texts.SHOW_ME_HOW)
    elif thing.kind == ThingKind.CREATURE:
        game.tell(texts.DO_NOT_PLAY_WITH_FOOD)
    elif thing.kind == ThingKind.FURNITURE:
        article = {grammar.MASCULINE: texts.ARTICLE_DEN_CAPITAL, grammar.NEUTER: texts.ARTICLE_DAS_CAPITAL}.get(
            thing.gender, texts.ARTICLE_DIE_CAPITAL)
        game.tell(texts.THROWING_IS_NO_FUN, word(game, article), thing.name)
    else:
        return False
    return True


def throw_all(game):
    """"wirf alles weg": everything carried falls into the room."""
    sentence, state = game.sentence, game.state
    thrown = False
    for noun, number in nouns_of_things(game):
        spared = sentence.particle == Particle.AUSSER and sentence.noun2 == noun
        if not spared and things.is_at(game, number, Place.CARRIED):
            things.move(game, number, state.room, Place.CARRIED)
            put_out(state.things[number])
            thrown = True
    game.tell(texts.THREW_EVERYTHING_AWAY)
    if not thrown:
        game.tell(texts.NOTHING_TO_THROW)


def throw_at(game, number):
    """"wirf <thing> nach <person>", with the person as the first noun."""
    second = game.sentence.noun2
    person, now = game.data.persons[number], game.state.persons[number]
    if not game.person_is_here(number):
        return say_person_absent(game, number)
    if not second:
        article = grammar.definite(game, person.gender) if now.hostile else ""
        return game.tell(texts.DOES_NOT_LIKE_THROWING, article, person.name)
    he = nominative(game, person.gender)
    if second == Noun.ALLES:
        article = dative_article(game, person.gender) if now.hostile else ""
        return game.tell(texts.THROW_AT_HEAD_INSULT, article, person.name, he, he)
    if not now.hostile:
        return game.tell(texts.DO_NOT_THROW_AT_PEACEFUL)
    if game.person_meant(second) is not None:
        return game.tell(texts.MUST_BE_A_JOKE)
    missile, thing, state_of_thing = thing_of(game, second)
    if thing.kind != ThingKind.CONTAINER:
        return cannot_be_thrown(game, thing, state_of_thing)
    if not things.is_at(game, missile, Place.CARRIED):
        return say_not_carried(game, thing, state_of_thing)
    things.move(game, missile, Place.IN_HANDS_OF + number, Place.CARRIED)
    game.tell(texts.THROW_AT_MONSTER, dative_article(game, person.gender), person.name,
              grammar.definite_accusative(game, thing.gender), thing.name, he)
    put_out(state_of_thing)
    if game.roll() > HIT_ABOVE:
        now.hp -= 1
        game.tell(texts.MONSTER_LOSES_ONE_POINT)
