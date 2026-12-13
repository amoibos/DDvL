"""The overviews: state of the heroes, spells, backpack, exits and what is in the room."""
from . import grammar, texts
from .ids import Person, Place

DIRECTION_NAMES = ("Norden", "Nordosten", "Osten", "Südosten", "Süden", "Südwesten", "Westen", "Nordwesten")
FREE_WAY, OPEN_DOOR, STAIRS, LADDER, CLOSED_DOOR, LOCKED_DOOR = 1, 2, 3, 4, 6, 7
EXIT_KINDS = (FREE_WAY, OPEN_DOOR, CLOSED_DOOR, LOCKED_DOOR)
NIGHT = 128                     # from this value of the daytime on it is dark

# (up to this value, word); what lies above the last limit gets the last word
STRENGTH = ((0x11, "Milchbubi"), (0x1A, "Schaumschläger"), (0x25, "Kraftprotz"), (None, "Gladiator"))
MAGIC = ((2, "Scharlatan"), (4, "Kleriker"), (6, "Illusionist"), (None, "Magier"))
HUNGER = ((0, "Am Verhungern"), (0x32, "Sehr hungrig"), (0x64, "Hungrig"), (None, "Satt"))
THIRST = ((0, "Am Verdursten"), (0x1E, "Sehr durstig"), (0x3C, "Durstig"), (None, "Kein Durst"))
FAME = ((2, texts.FAME_NOBODY), (4, texts.FAME_OVERLOOKED), (6, texts.FAME_CONSIDERABLE), (9, texts.FAME_KNOWN),
        (None, texts.FAME_HEROIC))
SPELLS = (texts.SPELL_1, texts.SPELL_2, texts.SPELL_3, texts.SPELL_4, texts.SPELL_5)

NOT_LYING_AROUND = (0x18, 0x1E)         # states of a thing which is not listed
UNLISTED = (Person.ASZHANTI, Person.SMIRGA)


def stage(value, stages):
    return next(word for limit, word in stages if limit is None or value <= limit)


def status(game):
    party = game.state.party
    game.tell(texts.STATUS_HEADER)
    game.tell(texts.STATUS_RULE)
    game.tell(texts.STATUS_HEALTH, party.hp_1, party.hp_2)

    def column(value, stages):
        return stage(value, stages).center(15)

    game.tell(texts.STATUS_STRENGTH, column(party.strength_aszhanti, STRENGTH), column(party.strength_smirga, STRENGTH))
    game.tell(texts.STATUS_REPUTATION, game.data.texts[stage(party.reputation, FAME)].center(20))
    game.tell(texts.STATUS_MAGIC, column(party.magic_level, MAGIC), game.data.texts[texts.UNTALENTED].center(15))
    game.tell(texts.STATUS_HUNGER, column(party.food, HUNGER))
    game.tell(texts.STATUS_THIRST, column(party.water_aszhanti, THIRST), column(party.water_smirga, THIRST))


def spells(game):
    game.tell(texts.SPELLS_KNOWN)
    known = [game.data.texts[spell] for bit, spell in enumerate(SPELLS) if game.state.party.known_spells >> bit & 1]
    if not known:
        game.tell(texts.NO_SPELLS)
        return
    # each name ends in a comma, the last one becomes a full stop
    sentence = " ".join(known)[:-1] + ". "
    if len(known) > 1:
        sentence = grammar.before_last_comma(sentence, game.data.texts[texts.AND])
    game.say(sentence)


def inventory(game):
    party = game.state.party
    carried = [f"{grammar.a_thing(thing.gender)} {thing.name}"
               for thing, now in zip(game.data.things, game.state.things)
               if Place.CARRIED in now.places and thing.name]
    if carried:
        game.tell(texts.IN_OUR_BACKPACKS)
        game.say(grammar.capitalized(grammar.listing(game, "", carried)))
    else:
        game.tell(texts.WE_HAVE_NOTHING)
    if party.gerfs:
        game.tell(texts.MONEY_WE_HAVE, party.gerfs, "" if party.gerfs == 1 else "s")
    for worn, dressed, plain in ((party.worn_smirga, texts.SMIRGA_WEARS, texts.SMIRGA_PLAIN_CLOTHES),
                                 (party.worn_aszhanti, texts.ASZHANTI_WEARS, texts.ASZHANTI_PLAIN_CLOTHES)):
        if worn:
            garment = game.data.things[game.data.nouns[worn][1]]
            game.tell(dressed, grammar.a_thing(garment.gender), garment.name)
        else:
            game.tell(plain)


def exits(game):
    if game.state.clock.daytime >= NIGHT:
        game.tell(texts.TOO_DARK_FOR_EXITS)
        return
    ways = []
    for direction, kind in enumerate(game.state.rooms[game.state.room].ways):
        if kind in EXIT_KINDS:
            ways.append(DIRECTION_NAMES[direction])
        elif kind in (STAIRS, LADDER):
            ways.append(game.data.texts[texts.EXIT_UP if kind == STAIRS else texts.EXIT_DOWN])
    if not ways:
        game.tell(texts.NO_DIRECT_EXIT)
        return
    sentence = game.data.texts[texts.EXITS_LEAD_TO] + game.data.texts[texts.AND_TO].join(ways) + "."
    if len(ways) > 1:
        sentence = grammar.before_last_comma(sentence, game.data.texts[texts.AND])
    game.say(sentence)


def room_contents(game):
    """Says what lies in the room and who is there."""
    room = game.state.room
    lying = [thing for thing, now in zip(game.data.things, game.state.things)
             if thing.portable and room in now.places and now.state not in NOT_LYING_AROUND]
    items = [f"{grammar.a_being(thing.gender)} {thing.name}" for thing in lying]
    start = ""
    if lying:
        start = game.data.texts[texts.HERE_ARE if lying[0].gender == grammar.PLURAL else texts.HERE_IS]
    gold = game.state.rooms[room].gold
    if gold:
        if not items:
            start = game.data.texts[texts.HERE_LIE]
        items.append(game.fill(texts.GERFS, gold))
    if items:
        game.say(grammar.listing(game, start, items))
    present = [person_in_list(game, number) for number, person in enumerate(game.state.persons)
               if number not in UNLISTED and person.room == room]
    if present:
        here = game.data.texts[texts.ARE_HERE if len(present) > 1 else texts.IS_HERE]
        sentence = grammar.capitalized(", ".join(present) + here + ".")
        if len(present) > 1:
            sentence = grammar.before_last_comma(sentence, game.data.texts[texts.AND])
        game.say(sentence)


def person_in_list(game, number):
    """The name; a hostile one gets an article, a dead one is called dead."""
    person, now = game.data.persons[number], game.state.persons[number]
    if not now.hostile:
        return person.name
    words = grammar.a_being(person.gender) + " "
    if not now.hp:
        ending = {grammar.MASCULINE: "r", grammar.NEUTER: "s"}.get(person.gender, "")
        words += game.data.texts[texts.DEAD_PERSON] + ending + " "
    return words + person.name
