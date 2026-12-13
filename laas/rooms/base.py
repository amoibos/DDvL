"""What the room routines share. A routine is called after the sentence was understood, before it is
carried out: `routine(game, been_here)`. It returns True if the room has dealt with the command; it
may also change the sentence, say its direction.
"""
from .. import overview
from ..ids import Noun, Person, Verb

ROUTINES = {}                   # room number -> routine


def room(number):
    """Registers the routine of a room."""
    def register(routine):
        ROUTINES[number] = routine
        return routine
    return register


def looking_around(sentence):
    """A one word "schau"."""
    return sentence.verb == Verb.SCHAUEN and sentence.word_count == 1


def contents(game):
    """What lies in the room and who is there; ends a description of the room."""
    overview.room_contents(game)
    return True


def companion(game):
    """"Aszhanti" or "Smirga", whoever is not the one telling the story."""
    number = Person.ASZHANTI if game.state.party.leader == Noun.SMIRGA else Person.SMIRGA
    return game.data.persons[number].name


def describe(game, table):
    """"schau X": says what the table knows about X. False if it knows nothing."""
    text = table.get(game.sentence.noun)
    if text is None:
        return False
    game.tell(text)
    return True


def walks_to(sentence, ways):
    """"gehe zum ...": the direction in which the named place lies."""
    if sentence.noun in ways:
        sentence.direction = ways[sentence.noun]


def add_gerfs(game, amount):
    """What one finds; only half of it counts for whoever was punished for stealing."""
    party = game.state.party
    if party.gold_halved:
        amount = int(amount / 2)
    party.gerfs += amount
