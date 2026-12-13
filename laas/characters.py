"""Characters travel the world: they change rooms, attack, and collect money and things."""
from . import grammar, texts
from .ids import Person, Place, Room

NEVER_ATTACKING = (Person.HOEHLENTROLL, Person.BRUECKENTROLL, Person.SKELETT, Person.TUATARA)
HOMES = {Person.HAR: Room.SMIRGAS_ELTERNHAUS, Person.SKLAR: Room.ASZHANTIS_ELTERNHAUS}    # they do not leave
STORES = {Person.YAROM: Place.YAROMS_STOCK, Person.GULTIBA: Place.GULTIBAS_STOCK}   # what they pocket
STRAY_THING = 0xE0                                      # picked up whatever its state
WORTH_TAKING = 0x16                                     # state of a thing somebody pockets


def persons_here(game):
    """Numbers of the living characters in the room, the heroes not counted."""
    return [number for number, now in enumerate(game.state.persons)
            if now.room == game.state.room and now.hp and number not in (Person.ASZHANTI, Person.SMIRGA)]


def signed_byte(value):
    """The value as the signed byte the game keeps."""
    return (value + 128) % 256 - 128


def move(game):
    """Every character may move on along its route; hostile ones attack. Is a fight running?"""
    room = game.state.room
    for number, (person, now) in enumerate(zip(game.data.persons, game.state.persons)):
        if person.route and now.room != Place.OFFSTAGE and now.hp:
            roll = game.roll() & 0xFF
            for time, stop in person.route:
                if time > roll:
                    reach_stop(game, number, stop)
                    if now.room != room:
                        walk_and_loot(game, number)
                    break
        if now.hostile and now.hp and now.room == room and number not in NEVER_ATTACKING:
            game.state.party.fight = 1
            game.tell(texts.SUDDEN_ATTACK, "eine" if person.gender == grammar.FEMININE else "ein", person.name)
            break
    return game.state.party.fight


def yarom_arrives(game):
    """The travelling merchant approaches, in detail the first time."""
    quests = game.state.quests
    quests.yarom_traded = 0
    game.tell(texts.YAROM_GREETS if quests.yarom_met else texts.YAROM_INTRODUCES_HIMSELF)
    quests.yarom_met = 1


def reach_stop(game, number, target):
    """The character goes to the next room of its route; coming or going is reported."""
    person, now = game.data.persons[number], game.state.persons[number]
    room = game.state.room
    if now.room == target:
        if target == room and number == Person.YAROM:
            yarom_arrives(game)
        return
    if now.room == room:                            # it is here and leaves
        if now.hostile:
            target = room
        elif number == Person.YAROM:
            if game.state.quests.yarom_met:
                game.tell(texts.YAROM_DRIVES_OFF)
            else:
                target = room
                game.state.quests.yarom_met = 1
                game.tell(texts.YAROM_INTRODUCES_HIMSELF)
        elif HOMES.get(number) == room:
            target = room
        else:
            game.tell(texts.LEAVES_SILENTLY if game.d6() <= 3 else texts.TURNS_AND_LEAVES, person.name)
    elif target == room and not now.hostile:        # it comes here
        if number == Person.YAROM:
            yarom_arrives(game)
        game.tell(texts.COMES_SILENTLY if game.d6() <= 3 else texts.COMES_CLEARING_THROAT, person.name)
    now.room = target


def take_money(game, number):
    """The character takes the money lying in its room."""
    person, now = game.data.persons[number], game.state.persons[number]
    here = game.state.rooms.get(now.room)
    if here and here.gold:
        now.gold = signed_byte(now.gold + here.gold)
        if now.room == game.state.room:
            article = grammar.definite_capital(game, person.gender) if now.hostile else " "
            game.tell(texts.TAKES_OUR_MONEY, article, person.name)
        here.gold = 0


def walk_and_loot(game, number):
    """At its new place the character picks up money and things lying around."""
    person, now = game.data.persons[number], game.state.persons[number]
    room = now.room
    if game.state.room <= Room.IM_DRACHENHORT:
        take_money(game, number)
    for index, (thing, there) in enumerate(zip(game.data.things, game.state.things)):
        if not thing.portable or (there.state != WORTH_TAKING and index != STRAY_THING) or room not in there.places:
            continue
        if game.d20() <= 10 and room != Place.OFFSTAGE:
            there.places[there.places.index(room)] = STORES.get(number, number + Place.IN_HANDS_OF)
            if room == game.state.room:
                pocketed(game, person, thing)
        elif room == game.state.room:
            left_lying(game, person, thing)
        return


def pocketed(game, person, thing):
    ending = "en" if thing.gender == grammar.PLURAL else ""
    game.tell(texts.POCKETS_A_THING, person.name, grammar.definite_accusative(game, thing.gender), thing.name,
              grammar.definite(game, thing.gender), ending)


def left_lying(game, person, thing):
    it = game.data.texts[{grammar.MASCULINE: texts.PRONOUN_IHN, grammar.NEUTER: texts.PRONOUN_ES}.get(
        thing.gender, texts.PRONOUN_SIE)]
    he = game.data.texts[texts.PRONOUN_ER if person.gender == grammar.MASCULINE else texts.PRONOUN_SIE]
    ending = "en" if thing.gender == grammar.PLURAL else "t"
    game.tell(texts.LEAVES_A_THING_LYING, person.name, grammar.definite_accusative(game, thing.gender), thing.name,
              grammar.definite(game, thing.gender), ending, he, it, it)
