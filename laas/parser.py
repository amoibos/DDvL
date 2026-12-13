"""Turns typed lines into sentences: verb, nouns, prepositions and direction.

A line may hold several commands, separated by commas, "und" or "dann"; each becomes a sentence
of its own.
"""
import re
from dataclasses import dataclass

from .sentence_rules import apply_rules

KEY_LETTERS = 4                 # a dictionary key is built from four letters, a nibble each
ANY_LETTER_MASKS = (0x000F, 0x00FF, 0x0FFF, 0xFFFF)     # an entry may end in "any letter" nibbles
NO_LETTERS = 0x1111             # entry for a word that ends right after its prefix
LETTER_CODES = {"o": 0x31, "ö": 0x1B, "ä": 0x1D, "ü": 0x1C, "ß": 0x1F}
CONJUNCTIONS = ("und", "dann")  # like a comma, but not at the very start of a line
MAX_NUMBER = 0xFFFF
INPUT_SIZE = 256                # characters the input line holds
END = "\0"
MARKS = (",", "?")
AFTER_BLANK_CONJUNCTION = re.compile(r'(?<= )(?:%s)(?![^\s,?."])' % "|".join(CONJUNCTIONS))
TOKENS = re.compile(r'[,?]|[^\s,?."]+')


class Kind:
    """What a word of the dictionary is. Every other kind is a noun."""
    VERB = 1
    DIRECTION = 2
    PARTICLE = 4
    FILLER = 5                  # counted, without effect
    SPECIAL = 6
    ANSWER = 7
    UNUSED = 8                  # counted, without effect
    QUESTION = 9                # question word, without effect
    GENDER = 10                 # article or pronoun
    NUMBER = 11


@dataclass
class Sentence:
    """One command as understood. 0 means not there. The game may change it."""
    verb: int = 0
    verb2: int = 0
    noun: int = 0
    noun2: int = 0
    noun3: int = 0              # stays until a later sentence sets it
    direction: int = 0
    other_direction: int = 0
    particle: int = 0
    particle2: int = 0
    number: int = 0
    answer: int = 0             # yes or no
    special_word: int = 0
    gender: int = 0
    word_count: int = 0         # words that meant something
    noun_position: int = 0
    particle_position: int = 0
    particle2_position: int = 0
    unknown_word: bool = False  # as in the original: a word was not the first entry of its list


def word_key(word, skip):
    """The dictionary key of a word, without its first `skip` letters. Doubled letters count once,
    "e" before "r" and "c" before "k" or "h" are dropped.
    """
    codes = []
    for position in range(skip, len(word)):
        letter, following = word[position], word[position + 1:position + 2]
        if letter == "c":
            if following not in ("k", "h"):
                codes.append(0)
        elif following != letter and not (letter == "e" and following == "r"):
            codes.append(LETTER_CODES.get(letter) or (ord(letter) - 0x40 if "a" <= letter <= "z" else 0))
    codes = (codes + [0] * KEY_LETTERS)[:KEY_LETTERS]
    return sum((code & 0xF) << shift for code, shift in zip(codes, (12, 8, 4, 0)))


def matches(key, entry):
    if entry == NO_LETTERS and key == 0:
        return True
    return key == entry or any(entry & mask == mask and key | mask == entry for mask in ANY_LETTER_MASKS)


def look_up(dictionary, word):
    """(meaning, is it the first entry of its list); (None, False) for a word nothing matches."""
    for words in dictionary.get(word[0], ()):
        if word.startswith(words.prefix):
            key = word_key(word, words.skip)
            for index, meaning in enumerate(words.meanings):
                if matches(key, meaning.key):
                    return meaning, index == 0
            break
    return None, False


def split_line(line):
    """(words and punctuation, number). Only the first number of a line counts."""
    line = line.lower()
    numbers = (int(digits) & MAX_NUMBER for digits in re.findall(r"\d+", line))
    number = next((value for value in numbers if value), 0)
    tokens = TOKENS.findall(AFTER_BLANK_CONJUNCTION.sub(",", re.sub(r"\d+", " ", line)))
    if tokens == ["q"]:
        tokens = ["qu"]
    # the original cuts "drachen" and the like down to the stem
    return ["drach" if token.startswith("drache") else token for token in tokens], number


def add_word(sentence, kind, value):
    position = sentence.word_count
    if kind == Kind.VERB:
        if sentence.verb:
            sentence.verb2 = value
        else:
            sentence.verb = value
    elif kind == Kind.DIRECTION:
        if sentence.direction and not sentence.other_direction:
            sentence.other_direction = value
        else:
            sentence.direction = value
    elif kind == Kind.PARTICLE:
        if sentence.particle:
            sentence.particle2, sentence.particle2_position = value, position
        else:
            sentence.particle, sentence.particle_position = value, position
    elif kind == Kind.SPECIAL:
        sentence.special_word = value
    elif kind == Kind.ANSWER:
        sentence.answer = value
    elif kind == Kind.QUESTION:
        return
    elif kind == Kind.GENDER:
        sentence.gender = value
        return
    elif kind == Kind.NUMBER:
        sentence.number = sentence.number or value
        return
    elif kind not in (Kind.FILLER, Kind.UNUSED):
        if not value:
            return
        if not sentence.noun:
            sentence.noun, sentence.noun_position = value, position
        else:
            if sentence.noun2:
                sentence.noun3 = sentence.noun2
            sentence.noun2 = value
    sentence.word_count = position + 1


class InputLine:
    """The typed line as the original keeps it. Taking a word moves the rest to the front and leaves
    the old characters behind, so a shorter line typed later can run into them: after "nord, ost"
    a "west" goes east again. The original does this and the port does the same.
    """

    def __init__(self):
        self.chars = [END] * INPUT_SIZE

    def write(self, text):
        text = text[:INPUT_SIZE - 1]
        self.chars[:len(text) + 1] = [*text, END]

    @property
    def has_words(self):
        return any(char not in (" ", *MARKS) for char in self.chars[:self.chars.index(END)])

    def clear(self):
        self.chars[0] = END

    def take_word(self):
        """(the next word, the comma or question mark after it or "")."""
        end = next(at for at, char in enumerate(self.chars) if char in (" ", END))
        word, mark = "".join(self.chars[:end]), ""
        if end + 1 < INPUT_SIZE and self.chars[end + 1] in MARKS:
            mark = self.chars[end + 1]
            end += 2
        self.drop_front(end)
        return word, mark

    def drop_front(self, last_dropped):
        """Moves what follows `last_dropped` to the front; a second end mark goes behind it."""
        source, target = min(last_dropped, INPUT_SIZE - 1), 0
        while self.chars[source] != END and source + 1 < INPUT_SIZE:
            source += 1
            self.chars[target] = self.chars[source]
            target += 1
        self.chars[target] = END


class Parser:
    """Keeps the typed line, the current sentence and the one before it."""

    def __init__(self, dictionary):
        self.dictionary = dictionary
        self.sentence = Sentence()
        self.previous = Sentence()
        self.input = InputLine()
        self.number = 0

    def enter(self, line):
        tokens, self.number = split_line(line)
        self.input.write(" ".join(tokens))

    @property
    def pending(self):
        """Is there a command left of the typed line?"""
        return self.input.has_words

    def drop_pending(self):
        """Forgets the commands left of the typed line."""
        self.input.clear()

    def understand(self, token, room):
        """Adds one word to the sentence. Was it the first entry of its list?"""
        meaning, first = look_up(self.dictionary, token)
        if meaning:
            add_word(self.sentence, meaning.kind, meaning.number)
        apply_rules(self.sentence, room)
        return first

    def add_answer(self, line, room):
        """Adds the words of an answer to the current sentence, which keeps what it already has."""
        tokens = split_line(line)[0]
        if not self.pending:        # an answer passes through the input line as a command does
            self.input.write(" ".join(tokens))
            while self.pending:
                self.input.take_word()
        for token in tokens:
            if token not in MARKS:
                self.understand(token, room)
        self.sentence.unknown_word = False

    def next_sentence(self, room):
        self.previous = self.sentence
        self.sentence = sentence = Sentence(noun3=self.previous.noun3, number=self.number)
        self.number = 0
        while self.input.chars[0] != END:
            word, mark = self.input.take_word()
            if word == "q" and not self.pending:
                word = "qu"
            if word and word not in MARKS:
                sentence.unknown_word = not self.understand(word, room) or sentence.unknown_word
            if mark == "," and word not in MARKS:
                break
        return sentence
