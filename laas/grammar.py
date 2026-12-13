"""The little words of German sentences, by gender."""
from . import texts

MASCULINE, FEMININE, NEUTER, PLURAL = 1, 2, 3, 4


def a_thing(gender):
    """"einen", "eine", "ein" (nothing in the plural)."""
    return {MASCULINE: "einen", FEMININE: "eine", PLURAL: ""}.get(gender, "ein")


def a_being(gender):
    """"eine", "ein" (nothing in the plural)."""
    return {FEMININE: "eine", PLURAL: ""}.get(gender, "ein")


def definite(game, gender):
    """"der", "die", "das"."""
    numbers = {MASCULINE: texts.ARTICLE_DER, NEUTER: texts.ARTICLE_DAS}
    return game.data.texts[numbers.get(gender, texts.ARTICLE_DIE)]


def definite_accusative(game, gender):
    """"den", "die", "das"."""
    numbers = {MASCULINE: texts.ARTICLE_DEN, NEUTER: texts.ARTICLE_DAS}
    return game.data.texts[numbers.get(gender, texts.ARTICLE_DIE)]


def definite_capital(game, gender):
    """"Der", "Die", "Das"."""
    numbers = {MASCULINE: texts.ARTICLE_DER_CAPITAL, NEUTER: texts.ARTICLE_DAS_CAPITAL}
    return game.data.texts[numbers.get(gender, texts.ARTICLE_DIE_CAPITAL)]


def before_last_comma(sentence, phrase):
    """Replaces the last comma of a list by `phrase`."""
    start, comma, end = sentence.rpartition(",")
    return start + phrase + end if comma else sentence


def capitalized(sentence):
    return sentence[:1].upper() + sentence[1:]


def listing(game, start, items):
    """"<start>a, b und c." """
    sentence = start + ", ".join(items) + "."
    if len(items) > 1:
        sentence = before_last_comma(sentence, game.data.texts[texts.AND])
    return sentence
