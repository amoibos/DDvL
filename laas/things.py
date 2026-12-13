"""Where things are. Only portable things change their places."""
from .ids import Place

PLACE_SLOTS = 19                # how many places one thing can be at


def is_at(game, number, place):
    return place in game.state.things[number].places


def move(game, number, target, source):
    """Takes the thing from `source` to `target` and counts what is carried. A `source` of 0 adds a
    place to the thing.
    """
    party = game.state.party
    if target == Place.CARRIED:
        party.carried += 1
    if source == Place.CARRIED:
        party.carried -= 1
    if not game.data.things[number].portable:
        return
    places = game.state.things[number].places
    if source in places:
        places[places.index(source)] = target
    elif not source and len(places) < PLACE_SLOTS:
        places.append(target)


def first_at(game, place):
    """Number of the first thing at the place, 0 if there is none."""
    return next((number for number in range(len(game.data.things)) if is_at(game, number, place)), 0)


def is_out_of_reach(game, number):
    return not is_at(game, number, Place.CARRIED) and not is_at(game, number, game.state.room)


def inner_place(thing):
    """The place inside the thing, None if nothing can be put into it."""
    signed = (thing.holder + 0x8000) % 0x10000 - 0x8000
    return thing.holder if signed > Place.CARRIED else None
