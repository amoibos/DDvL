"""A running game: the fixed data, what changes, and what gets said."""
import random
import re
from enum import Enum, auto

from . import parser, state


class Question(Enum):
    """What `Game.ask` is asked for in the middle of a command."""
    WEAPON = auto()
    SPELL = auto()


class GameOver(Exception):
    """The story has come to its end."""


class Game:
    def __init__(self, data, roll=None, ask=None):
        self.data = data
        self.ask = ask                  # ask(question) shows what was said and returns the typed line
        self.roll = roll or (lambda: random.randrange(0x8000))     # the dice of the game
        self.state = state.new_game(data)
        self.parser = parser.Parser(data.dictionary)
        self.pending_question = 0       # a question back: 2 asks for the noun, else for the second one
        self.out = []                   # what was said and not yet shown

    @property
    def sentence(self):
        return self.parser.sentence

    def say(self, text):
        self.out.append(text.replace("\r", " ").replace("\n", " "))

    def fill(self, number, *values):
        """A text of the game; each "%s" or "%d" in it takes one of the values. One text has a lone
        "%" at the end of a line where a "%s" belongs.
        """
        values = iter(values)
        return re.sub("%[sd]|%(?=[\\r\\n])", lambda found: str(next(values, found[0])), self.data.texts[number])

    def tell(self, number, *values):
        self.say(self.fill(number, *values))

    def d6(self):
        return self.roll() % 6 + 1

    def d20(self):
        return self.roll() % 20 + 1

    def person_is_here(self, person):
        return self.state.persons[person].room == self.state.room

    def person_meant(self, noun):
        """Number of the character the noun stands for, None for a thing."""
        is_person, number = self.data.nouns[noun]
        return number if is_person else None
