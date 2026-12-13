"""One game from the first command to the end: reading lines, the course of a turn, saving."""
from pathlib import Path

from . import (commands, combat, daily, interpret, overview, resting, rooms, state, talk, texts, walking)
from .game import GameOver
from .ids import Person, Verb
from .interpret import Action

DEFAULT_KEY = 10                # function key meant if no number is typed
KEY_TEXT_LENGTH = 50
PICTURES = 22
YES, NO = "J", "N"
END, RESTART, CANCEL = "S", "N", "A"
RESTS = (Action.REST_UNTIL_DAY, Action.REST_UNTIL_NIGHT, Action.REST_UNTIL_NOON)

# these are part of the program of the original, not of its texts
PICTURES_ON, PICTURES_OFF = "Grafik an.", "Grafik aus."
WHICH_PICTURE, NO_SUCH_PICTURE = "What Picture ? ", "Illegale Bild Nr.!"


class Quit(Exception):
    """The player is done, or there is no more input."""


class Session:
    """`console` shows lines and reads them: `show(text)`, `read()` (None at the end of the input)
    and `picture(number)`.
    """

    def __init__(self, game, console, saves):
        self.game, self.console, self.saves = game, console, Path(saves)
        self.pictures = True
        game.ask = self.ask

    # ---- input and output -------------------------------------------------------------------------

    def flush(self):
        for text in self.game.out:
            self.console.show(text)
        self.game.out.clear()

    def read(self):
        self.flush()
        line = self.console.read()
        if line is None:
            raise Quit
        return line.strip()

    def ask(self, question=None):
        return self.read()

    def answer(self, *allowed):
        """Waits for one of the letters."""
        while True:
            letter = self.read()[:1].upper()
            if letter in allowed:
                return letter

    # ---- the course of the game -------------------------------------------------------------------

    def run(self):
        game = self.game
        game.tell(texts.TITLE_SCREEN)
        try:
            self.between_commands()
            while True:
                line = self.read()
                if not line:
                    game.tell(texts.WHAT_TO_MAKE_OF_THAT)
                    continue
                self.enter(line)
        except Quit:
            self.flush()

    def enter(self, line):
        """Carries out a typed line, which may hold several commands."""
        parser = self.game.parser
        parser.enter(line)
        follows = False
        while True:
            sentence = parser.next_sentence(self.game.state.room)
            # a follow-up which says nothing is passed over
            if not follows or sentence.verb or sentence.noun or sentence.direction:
                self.command()
                self.between_commands()
            follows = True
            if not parser.pending:
                return

    def between_commands(self):
        try:
            daily.pass_time(self.game)
        except GameOver:
            self.end_of_game()

    def command(self):
        """One turn: the current sentence and everything which follows from it."""
        game = self.game
        current = game.state
        for hero in (Person.ASZHANTI, Person.SMIRGA):     # they are where the party is
            current.persons[hero].room = current.room
        current.clock.turn += 1
        try:
            action = interpret.interpret(game)
            if action is None:
                self.act()
            elif self.perform(action):
                self.act()
            combat.resolve(game)
            daily.end_turn(game)
            daily.loot_around(game)
            daily.announce_progress(game)
        except GameOver:
            if self.end_of_game():
                self.act()

    def act(self):
        """The room has the first word, then the verb."""
        if not rooms.run(self.game):
            action = commands.carry_out(self.game)
            if isinstance(action, Action):
                self.perform(action)

    def perform(self, action):
        """What is left to do. True if the sentence still has to be carried out."""
        game = self.game
        if action == Action.GO:
            self.perform(walking.go(game))
        elif action == Action.ENTER_ROOM:
            rooms.run(game)
        elif action == Action.ENTER_LAIR:
            rooms.run(game)
            game.state.party.fight = combat.THEY_ATTACK
        elif action in RESTS:
            resting.rest(game, action, combat.resolve)
        elif action == Action.WAIT_FOR:
            resting.wait_for(game)
        elif action == Action.ASK:
            talk.ask(game)
        elif action == Action.INVENTORY:
            overview.inventory(game)
        elif action == Action.STATUS:
            overview.status(game)
        elif action == Action.EXITS:
            overview.exits(game)
        elif action == Action.SPELL_LIST:
            overview.spells(game)
        elif action == Action.TIME:
            daily.time_of_day(game)
        elif action == Action.PRINTER:
            game.tell(texts.PRINTER_NOT_READY)
        elif action == Action.DEFINE_KEY:
            self.define_key()
        elif action == Action.SAVE:
            self.save()
        elif action == Action.LOAD:
            self.load()
        elif action == Action.PICTURE:
            self.show_picture()
        elif action == Action.ANIMATION:
            self.pictures = not self.pictures
            game.say(PICTURES_ON if self.pictures else PICTURES_OFF)
        elif action == Action.END_GAME:
            return self.end_of_game()
        return False

    # ---- the end of the game and saved games ------------------------------------------------------

    def end_of_game(self):
        """"Spielende, Abbruch oder Neustart?" True if the game goes on with a look around."""
        game = self.game
        while True:
            game.tell(texts.END_CANCEL_OR_RESTART)
            party = game.state.party
            dead = party.hp_1 <= 0 or party.hp_2 <= 0
            choice = self.answer(END, RESTART, *(() if dead else (CANCEL,)))
            if choice == RESTART:
                self.start_over()
                return False
            if choice == END:
                game.tell(texts.ARE_YOU_SURE)
                if self.answer(YES, NO) == YES:
                    raise Quit
                if dead:
                    continue
            sentence = game.sentence
            sentence.verb, sentence.word_count = Verb.SCHAUEN, 1
            sentence.noun = sentence.noun2 = sentence.particle = 0
            return True

    def start_over(self):
        self.game.state = state.new_game(self.game.data)
        self.game.tell(texts.TITLE_SCREEN)

    def save_file(self):
        """Asks for the name of a saved game; None if it cannot be a file name."""
        self.game.tell(texts.ENTER_THE_FILE_NAME)
        name = self.read()
        return self.saves / f"{name}.json" if name and Path(name).name == name else None

    def save(self):
        game, path = self.game, self.save_file()
        try:
            if path is None:
                raise OSError("no file name")
            if path.exists():
                game.tell(texts.OVERWRITE_THE_FILE)
                if self.answer(YES, NO) == NO:
                    return
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(state.to_json(game.state), encoding="utf-8")
            game.tell(texts.GAME_SAVED)
        except OSError:
            game.tell(texts.SOMETHING_WENT_WRONG)

    def load(self):
        game, path = self.game, self.save_file()
        try:
            if path is None:
                raise OSError("no file name")
            game.state = state.from_json(path.read_text(encoding="utf-8"))
            game.tell(texts.GAME_LOADED)
        except (OSError, ValueError):
            game.tell(texts.SOMETHING_WENT_WRONG)

    # ---- function keys and pictures ---------------------------------------------------------------

    def define_key(self):
        game = self.game
        game.tell(texts.WHICH_FUNCTION_KEY)
        typed = self.read()
        key = int(typed) if typed.isdigit() and int(typed) else DEFAULT_KEY
        if key > len(game.state.function_keys):
            return game.tell(texts.KEY_NOT_ALLOWED)
        game.tell(texts.ENTER_THE_KEY_TEXT, key)
        game.state.function_keys[key - 1] = self.read().lower()[:KEY_TEXT_LENGTH]

    def show_picture(self):
        self.game.say(WHICH_PICTURE)
        typed = self.read()
        if not typed.isdigit() or not 1 <= int(typed) <= PICTURES:
            return self.game.say(NO_SUCH_PICTURE)
        self.console.picture(int(typed))
