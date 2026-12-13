"""What the heroes do with themselves and their surroundings: sitting, jumping, climbing, clothes
and breaking things.
"""
from . import grammar, texts, things, walking
from .handling import (accusative, dative_article, say_not_carried, say_not_here, say_person_absent, thing_of,
                       word)
from .health import die
from .ids import Direction, Hero, Item, Noun, Particle, Place, Room, ThingKind
from .looking import break_seal
from .overview import NIGHT

WEARABLE = (Noun.LEDERWAMS, Noun.ECHSENPANZER, Noun.KETTENHEMD)
SOFT_SEATS = (Noun.GRAS, Noun.SAND, Noun.SCHATTEN)         # one sits down "in" these
# things which help with smashing: (number of the thing, what is said), the best first
TOOLS = ((0x96, texts.WITH_THE_AXE), (0x21, texts.WITH_THE_SWORD), (Item.RUDER, texts.WITH_THE_OAR),
         (0xCA, texts.WITH_ZERON))
HIGH_GROUND = (Room.AUF_EINEM_KIESWEG_41, Room.AUF_EINER_EBENE_42, Room.FELSKLIPPE_106, Room.FELSKLIPPE_107,
               Room.BURGRUINE)
CLIFFS = (Room.FELSKLIPPE_106, Room.FELSKLIPPE_107, Room.BURGRUINE)
OPEN_WATER = (Room.AUF_DEM_SEE_37, Room.AUF_DEM_SEE_38, Room.AUF_DEM_SEE_39)
BUILT_OVER = (Room.IN_DER_KNEIPE, Room.BEI_SKEEVE_61, Room.BEI_SKEEVE_62, Room.BEI_SKEEVE_63,
              Room.IN_POTIDANS_HUETTE, Room.IM_HEXENHAUS, Room.SCARBLOOM_INN, Room.GULTIBAS_LADEN,
              Room.IN_DER_SCHMIEDE, Room.GULTIBAS_WOHNUNG, Room.DIE_MAGIERGILDE)
SOLID_ROCK = (Room.IN_DER_HOEHLE_65, Room.IN_DER_HOEHLE_102, Room.IN_DER_HOEHLE_103,
              Room.DIE_SCHATZKAMMER_DES_DRACHEN, Room.FELSKLIPPE_107, Room.BURGRUINE, Room.IM_DRACHENHORT)
HIT_POINTS_FOR_THE_ROPE = 4


def other_hero(game):
    """Name of the hero who does not lead."""
    return "Aszhanti" if game.state.party.leader == Hero.SMIRGA else "Smirga"


# ---- sitting ----------------------------------------------------------------------------------

def sit(game):
    """"setze dich auf"."""
    sentence, party = game.sentence, game.state.party
    noun = sentence.noun
    if not noun or Particle.AN in (sentence.particle, sentence.particle2):
        noun = Noun.STUHL
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    if party.seated_on:
        return game.tell(texts.GET_UP_FIRST)
    if game.person_meant(noun) is not None:
        return game.tell(texts.NOBODY_IS_OPPRESSED)
    number, thing, now = thing_of(game, noun)
    gender = thing.gender
    if thing.kind == ThingKind.CREATURE:
        game.tell(texts.WOULD_NOT_SURVIVE, grammar.definite(game, gender), thing.name)
    elif noun in game.data.not_for_sitting:
        game.tell(texts.CANNOT_SIT_ON_PERSON, grammar.a_thing(gender), thing.name)
    elif noun in game.data.sittable:
        if not things.is_at(game, number, game.state.room):
            return say_not_here(game, thing, now)
        party.seated_on = noun
        preposition = texts.IN if noun in SOFT_SEATS else texts.ON
        game.tell(texts.I_SAT_DOWN, word(game, preposition), grammar.definite_accusative(game, gender), thing.name)
    elif thing.kind == ThingKind.ABSTRACT:
        game.tell(texts.WHAT_DO_YOU_SAY)
    elif thing.kind == ThingKind.LANDSCAPE:
        game.tell(texts.CANNOT_GET_UP_THERE)
    else:
        game.tell(texts.CANNOT_SIT_ON_THING, grammar.a_thing(gender), thing.name)


def stand_up(game):
    """"steh auf"."""
    party = game.state.party
    if not party.seated_on:
        return game.tell(texts.NOT_SITTING)
    seat = thing_of(game, party.seated_on)[1]
    party.seated_on = 0
    game.tell(texts.WE_GET_UP, dative_article(game, seat.gender), seat.name)


# ---- jumping and climbing ---------------------------------------------------------------------

def jump(game):
    """"springe"."""
    sentence, state = game.sentence, game.state
    noun = sentence.noun
    if not noun:
        return game.tell(texts.JUMP_AROUND)
    if game.person_meant(noun) is not None:
        return game.tell(texts.NO_JUMPING_ON_PEOPLE)
    thing = thing_of(game, noun)[1]
    if thing.kind == ThingKind.CREATURE:
        return game.tell(texts.NO_JUMPING_ON_CREATURES, grammar.definite_accusative(game, thing.gender), thing.name)
    if thing.kind == ThingKind.ABSTRACT:
        return game.tell(texts.YOU_ARE_LOSING_IT)
    if state.room in HIGH_GROUND and (noun in (Noun.FELSEN, Noun.TIEFE) or sentence.direction == Direction.RUNTER):
        return game.tell(texts.NO_WINGS)
    if noun == Noun.BRUNNEN:
        if state.room == Room.AUF_DEM_DORFPLATZ:
            state.room = Room.IM_BRUNNEN
            return game.tell(texts.JUMP_INTO_WELL)
        if state.room == Room.SCARBLOOM_85:
            return game.tell(texts.WET_FEET_IN_WELL)
    game.tell(texts.AM_I_A_CLOWN)


def climb(game):
    """"klettere auf". Returns what `walking.go` returns if the way leads somewhere."""
    sentence, state = game.sentence, game.state
    room, noun = state.room, sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    person = game.person_meant(noun)
    if person is not None:
        return game.tell(texts.NO_PORNOGRAPHY, game.data.persons[person].name)
    ladder = sentence.direction == Direction.HOCH
    if Room.IM_WALD_50 <= room <= Room.IM_WALD_57:
        if noun == Noun.ZAUN:
            return game.tell(texts.FENCE_ENCHANTED)
        if noun == Noun.BAUM:
            return climb_tree(game)
    if room == Room.AUF_EINEM_PLATEAU and (noun == Noun.SEIL_108 or ladder):
        return climb_rope(game)
    # (where, on what, also with "hoch", what is said)
    refusals = (
        ((Room.IM_BRUNNEN,), None, False, texts.WELL_TOO_SLIPPERY),
        ((Room.VOR_DEM_PALAST,), Noun.ZAUN, False, texts.GUARD_THREATENS),
        ((Room.SCARBLOOM_83,), Noun.MAUER, False, texts.WALL_TOO_SMOOTH),
        ((Room.SCARBLOOM_85,), Noun.BRUNNEN, False, texts.NOT_IN_THE_MOOD),
        (range(Room.IM_SUMPF_92, Room.IM_SUMPF_96 + 1), None, False, texts.TREES_OUT_OF_REACH),
        ((Room.VOR_DEM_HEXENHAUS,), None, False, texts.TOO_CONSPICUOUS_HERE),
        ((Room.AUF_EINEM_PLATEAU,), Noun.BAUM, False, texts.TREES_TOO_DRY),
        ((Room.AUF_EINEM_PLATEAU,), Noun.FELSEN, False, texts.NOTHING_TO_HOLD_ON),
        ((Room.VOR_EINER_HOEHLE_101,), Noun.BAUM, False, texts.STUMPS_NOT_CLIMBABLE),
        ((Room.VOR_EINER_HOEHLE_101,), Noun.FELSEN, True, texts.NO_FOOTHOLD),
        (CLIFFS, None, False, texts.ROCK_TOO_STEEP if state.clock.daytime < NIGHT else texts.PATH_BARELY_VISIBLE),
        (range(Room.SCARBLOOM_70, 0x59 + 1), None, False, texts.NOT_A_FACADE_CLIMBER),
        ((Room.IN_DER_HOEHLE_102, Room.IN_DER_HOEHLE_103), Noun.FELSEN, True, texts.WALLS_TOO_BARE),
    )
    for rooms, wanted, upwards, said in refusals:
        if room in rooms and (wanted is None or noun == wanted or (upwards and ladder)):
            return game.tell(said)
    game.tell(texts.NOTHING_TO_CLIMB)


def climb_tree(game):
    """In the enchanted forest the other hero does the climbing."""
    light = game.state.clock.daytime < NIGHT
    second_climbs = game.state.party.leader == Hero.SMIRGA
    game.tell(texts.CLIMB_HIGHEST_TREE, other_hero(game))
    game.tell(texts.CLIMB_OLD_TREE)
    game.tell(texts.BRANCHES_CRACK if second_climbs else texts.BRANCH_BREAKS)
    if second_climbs:
        game.tell(texts.VIEW_FROM_THE_TOP if light else texts.TOO_DARK_TO_SEE)


def climb_rope(game):
    """Up the rope to the plateau: the weak fall."""
    party = game.state.party
    if party.hp_1 < HIT_POINTS_FOR_THE_ROPE or party.hp_2 < HIT_POINTS_FOR_THE_ROPE:
        return die(game, texts.CLIMB_ROPE_HALFWAY)
    game.sentence.direction = Direction.HOCH
    game.tell(texts.CLIMB_ROPE_TIRED)
    return walking.go(game)


# ---- clothes ----------------------------------------------------------------------------------

def worn(party):
    return party.worn_smirga if party.leader == Hero.SMIRGA else party.worn_aszhanti


def wear(party, noun):
    if party.leader == Hero.SMIRGA:
        party.worn_smirga = noun
    else:
        party.worn_aszhanti = noun


def put_on(game):
    """"ziehe an"."""
    state, party = game.state, game.state.party
    noun = game.sentence.noun          # not asked for: without one the original takes word 0, the key
    if game.person_meant(noun) is not None:
        return game.tell(texts.VERY_FUNNY)
    number, thing, now = thing_of(game, noun)
    gender = thing.gender
    if not things.is_at(game, number, Place.CARRIED):
        if not things.is_at(game, number, state.room):
            return say_not_here(game, thing, now)
        if noun not in WEARABLE:
            return game.tell(texts.CANNOT_WEAR, grammar.a_thing(gender), thing.name)
        things.move(game, number, Place.CARRIED, state.room)
        game.tell(texts.AFTER_TAKING, accusative(game, gender))
    if noun == Noun.CAPE:
        return game.tell(texts.CAPE_IS_FOR_SABRINA)
    if noun in (Noun.SCHILD, Noun.AGITOR):
        return game.tell(texts.HAVING_IT_IS_ENOUGH)
    if noun not in WEARABLE:
        return game.tell(texts.CANNOT_WEAR, grammar.a_thing(gender), thing.name)
    if worn(party) == noun:
        return game.tell(texts.ALREADY_WEARING, grammar.definite_accusative(game, gender), thing.name)
    if worn(party):
        old_number, old, _ = thing_of(game, worn(party))
        things.move(game, old_number, Place.CARRIED, 0)
        game.tell(texts.AFTER_TAKING_OFF, grammar.definite_accusative(game, old.gender), old.name)
    things.move(game, number, Place.OFFSTAGE, Place.CARRIED)
    wear(party, noun)
    game.tell(texts.I_PUT_ON, grammar.definite_accusative(game, gender), thing.name)


def take_off(game):
    """"ziehe aus"."""
    sentence, party = game.sentence, game.state.party
    noun = sentence.noun
    if noun and game.person_meant(noun) is not None:
        return game.tell(texts.NO_UNDRESSING_OTHERS)
    if not noun and sentence.particle == Particle.SICH:
        noun = worn(party)
    # otherwise a missing noun is word 0 of the original, the key
    if noun == Noun.KLEIDER:
        return game.tell(texts.NOT_AN_EXHIBITIONIST)
    number, thing, _ = thing_of(game, noun)
    name = grammar.definite_accusative(game, thing.gender), thing.name
    if noun != worn(party):
        return game.tell(texts.NOT_WEARING, *name)
    things.move(game, number, Place.CARRIED, 0)
    wear(party, 0)
    game.tell(texts.I_TAKE_OFF, *name)


# ---- breaking ---------------------------------------------------------------------------------

def break_thing(game):
    """"zerbrich"."""
    noun = game.sentence.noun
    if not noun:
        return game.tell(texts.POINTLESS)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    person = game.person_meant(noun)
    if person is not None:
        return break_person(game, person)
    if noun == Noun.SIEGEL:
        if not things.is_at(game, Item.SPRUCHROLLE, Place.CARRIED):
            return game.tell(texts.WE_DO_NOT_HAVE_THAT)
        return break_seal(game)
    number, thing, now = thing_of(game, noun)
    if not things.is_at(game, number, Place.CARRIED):
        return say_not_carried(game, thing, now)
    if noun not in game.data.breakable:
        return game.tell(texts.POINTLESS)
    things.move(game, number, Place.OFFSTAGE, Place.CARRIED)
    name = grammar.definite_accusative(game, thing.gender), thing.name
    game.tell(texts.I_BREAK_IT, *name, other_hero(game), *name)


def break_person(game, number):
    person, now = game.data.persons[number], game.state.persons[number]
    if now.room != game.state.room:
        return say_person_absent(game, number)
    article = ""
    if now.hostile:
        article = word(game, texts.ARTICLE_DIE if person.gender == grammar.FEMININE else texts.ARTICLE_DER)
    game.tell(texts.CANNOT_BREAK_JUST_SO, article, person.name)


def smash(game):
    """"zerschlage", "schlage ein"."""
    sentence, state = game.sentence, game.state
    noun = sentence.noun
    if not noun:
        return game.tell(texts.WHAT)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    if game.person_meant(noun) is not None:
        return game.tell(texts.BETTER_NOT)
    number, thing, now = thing_of(game, noun)
    if not things.is_at(game, number, state.room):
        return say_not_here(game, thing, now)
    if not sentence.noun2:
        game.tell(next((said for tool, said in TOOLS if things.is_at(game, tool, Place.CARRIED)),
                       texts.USING_MY_HAND))
    reply = {Noun.FENSTER: texts.WOULD_BE_MESSY, Noun.WAND: texts.CAN_NOT_BE_SERIOUS,
             Noun.FELSEN: texts.CAN_NOT_BE_SERIOUS, Noun.HOEHLE: texts.CAN_NOT_BE_SERIOUS,
             Noun.TUERE: texts.TRY_THE_NORMAL_WAY}.get(noun)
    if reply:
        return game.tell(reply)
    game.tell(texts.CANNOT_SMASH, grammar.definite_accusative(game, thing.gender), thing.name)


# ---- digging and playing ----------------------------------------------------------------------

def dig(game):
    """"grabe"."""
    room = game.state.room
    if room <= Room.SPEISEKAMMER or room in BUILT_OVER:
        said = texts.CANNOT_DIG_THE_FLOOR
    elif room in OPEN_WATER:
        said = texts.CANNOT_DIG_WATER
    elif room in SOLID_ROCK:
        said = texts.ROCK_TOO_HARD
    else:
        said = texts.DIG_IN_VAIN if game.d20() > 10 else texts.DIG_AND_DIG
    game.tell(said)


def play(game):
    """"spiele": neither animals nor people are in the mood."""
    noun = game.sentence.noun
    if not noun:
        return game.tell(texts.WITH_WHAT)
    number = game.person_meant(noun)
    if number is None:
        return game.tell(texts.TOO_OLD_FOR_THAT)
    person = game.data.persons[number]
    hostile = game.state.persons[number].hostile
    article = grammar.definite(game, person.gender) if hostile and person.gender != grammar.PLURAL else ""
    ending = "en" if person.gender == grammar.PLURAL else "t"
    game.tell(texts.WILL_NOT_PLAY, ending, article, person.name)
