"""The hit points of the two heroes."""
from .ids import Hero


def heal(game, amount, who):
    """Adds hit points to one hero or to both, never more than they can have."""
    party = game.state.party
    if who in (Hero.ASZHANTI, Hero.BOTH):
        party.hp_1 += amount
    if who in (Hero.SMIRGA, Hero.BOTH):
        party.hp_2 += amount
    party.hp_1 = min(party.hp_1, party.hp_max_1)
    party.hp_2 = min(party.hp_2, party.hp_max_2)


def wound(game, amount, who):
    party = game.state.party
    if who in (Hero.ASZHANTI, Hero.BOTH):
        party.hp_1 -= amount
    if who in (Hero.SMIRGA, Hero.BOTH):
        party.hp_2 -= amount


def die(game, text):
    """The leading hero's foolishness ends the game."""
    game.state.party.hp_1 = 0
    game.tell(text)
