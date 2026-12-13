"""Swimming, listening and smelling: what a place offers."""
from . import texts
from .ids import Room
from .overview import NIGHT


def span(first, last):
    return range(first, last + 1)


FOREST = span(Room.IM_WALD_50, Room.IM_WALD_57)
TOWN = span(Room.SCARBLOOM_70, Room.SACKGASSE)
SWAMP = span(Room.IM_SUMPF_92, Room.VOR_DEM_HEXENHAUS)

# (rooms, what is said) in the order in which they apply
SWIMMING = (
    ((Room.IM_BRUNNEN,), texts.ALREADY_AFLOAT),
    ((Room.UNTER_EINER_BAUMGRUPPE, Room.AN_EINEM_FLUSS_17, Room.AN_EINEM_FLUSS_18, Room.AUF_DEM_KIESWEG_14,
      Room.AUF_DEM_KIESWEG_22, Room.AUF_DEM_KIESWEG_24, Room.VOR_DER_BRUECKE, Room.AN_EINER_GABELUNG),
     texts.RIVER_TOO_WILD),
    ((Room.MARSCHLAND,), texts.TOO_DANGEROUS_TO_SWIM),
    (SWAMP, texts.NO_SWIMMING_IN_MARSH),
    (span(Room.IN_EINEM_FISCHERDORF, Room.AUF_DEM_SEE_39), texts.LAKE_INVITES_BUT),
)
SMELLS = (
    ((Room.SCHMIEDE, Room.IN_DER_SCHMIEDE), texts.SMELL_OF_SMITHY),
    ((Room.BEIM_SCHARLATAN,), texts.SMELL_OF_MYGRAS_HOUSE),
    ((Room.HUEHNERSTALL,), texts.SMELL_OF_HENHOUSE),
    ((Room.SPEISEKAMMER,), texts.SMELL_OF_PANTRY),
    ((Room.IM_BRUNNEN,), texts.ECHO_IN_THE_WELL),
    (span(Room.AUF_EINEM_FELDWEG_19, Room.VOR_DEM_BAUERNHOF), texts.SMELL_OF_GRAIN),
    (span(Room.AUF_EINEM_KIESWEG_40, Room.VOR_DEN_STADTTOREN), texts.SMELL_OF_PLAINS),
    ((Room.VOR_EINER_HOEHLE_64, Room.IN_DER_HOEHLE_65), texts.SMELL_OF_CAVE_TROLL),
    (FOREST, texts.SMELL_OF_FOREST),
    ((Room.DIE_MAGIERGILDE,), texts.CHARGE_IN_THE_AIR),
    ((Room.RELIEH_TEMPEL,), texts.SMELL_OF_INCENSE),
    (TOWN, texts.SMELL_OF_CITY),
    ((Room.MARSCHLAND,), texts.SMELL_OF_FLOWERS),
    (SWAMP, texts.SMELL_OF_DECAY),
    ((Room.VOR_EINER_HOEHLE_101, Room.IN_DER_HOEHLE_102), texts.PUNGENT_SMELL),
    ((Room.IN_DER_HOEHLE_103,), texts.SMELL_STUNS_US),
    ((Room.FELSKLIPPE_106,), texts.SMELL_OF_BIRD_DROPPINGS),
    ((Room.IM_DRACHENHORT,), texts.SMELL_OF_CHARRED_MEAL),
)


def sounds(state):
    """What is heard depends on the time of day and on what has happened in the village."""
    day = state.clock.daytime < NIGHT
    return (
        ((Room.AUF_DEM_DORFPLATZ,), texts.SOUNDS_OF_THE_SQUARE if day else texts.HYLLOK_IS_SILENT),
        ((Room.HUEHNERSTALL,), texts.HEAR_CHICKENS),
        ((Room.IM_BRUNNEN,), texts.ECHO_IN_THE_WELL),
        ((Room.AN_EINEM_FLUSS_17, Room.AN_EINEM_FLUSS_18), texts.HEAR_RIVER_EAST),
        ((Room.AM_SEEUFER_34,),
         texts.CANNOT_UNDERSTAND_MEN if state.quests.village_state else texts.OVERHEARD_MONSTER_TALK),
        (span(Room.AUF_DEM_SEE_37, Room.AUF_DEM_SEE_39), texts.WATER_AGAINST_BOAT),
        (FOREST, texts.LISTEN_CLOSELY),
        ((Room.SCARBLOOM_INN,), texts.LAUGHTER_IN_INN),
        ((Room.GULTIBAS_LADEN,), texts.QUIET_SHOP),
        ((Room.DIE_MAGIERGILDE,), texts.SILENT_GUILD),
        ((Room.RELIEH_TEMPEL,), texts.PRIESTS_HUMMING),
        ((Room.SCHMIEDE, Room.IN_DER_SCHMIEDE), texts.HAMMERING),
        ((Room.GULTIBAS_WOHNUNG,), texts.CREAKING_BOARDS),
        (TOWN, texts.CITY_NOISE if day else texts.CITY_AT_NIGHT),
        ((Room.MARSCHLAND,), texts.SOUND_OF_MEADOW_INSECTS if day else texts.SOUND_OF_NIGHT_INSECTS),
        (SWAMP, texts.SOUND_OF_SWAMP_WIND),
        (span(Room.IN_DER_HOEHLE_102, Room.DIE_SCHATZKAMMER_DES_DRACHEN), texts.GROWL_FROM_CAVE),
        ((Room.IM_DRACHENHORT,), texts.ROARING_FIRE),
    )


def tell_about_place(game, rules, otherwise):
    game.tell(next((text for rooms, text in rules if game.state.room in rooms), otherwise))


def swim(game):
    """"schwimme"."""
    tell_about_place(game, SWIMMING, texts.DRY_SWIMMING)


def listen(game):
    """"horche"."""
    tell_about_place(game, sounds(game.state), texts.HEAR_NOTHING_SPECIAL)


def smell(game):
    """"rieche"."""
    tell_about_place(game, SMELLS, texts.SMELL_NOTHING_SPECIAL)
