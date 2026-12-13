"""Walking from room to room."""
from . import characters, overview, texts
from .ids import Direction, Person, Room, Verb
from .interpret import Action
from .overview import CLOSED_DOOR, EXIT_KINDS, FREE_WAY, LADDER, OPEN_DOOR, STAIRS

SHOP = 0x3E7                    # target of a way which only leads to an encounter
# the way meant by "verlassen" where the room has one obvious exit
EXIT_OF_ROOM = (
    ((Room.BEIM_SCHARLATAN, Room.BEI_SKEEVE_63), Direction.NORD),
    ((Room.AUF_DEM_DORFPLATZ, Room.SMIRGAS_ELTERNHAUS, Room.GULTIBAS_LADEN, Room.IN_DER_SCHMIEDE), Direction.OST),
    ((Room.ASZHANTIS_ELTERNHAUS, Room.ASZHANTIS_ZIMMER, Room.SPEISEKAMMER, Room.VOR_DEM_BAUERNHOF,
      Room.SCARBLOOM_70, Room.GULTIBAS_WOHNUNG, Room.IN_POTIDANS_HUETTE, Room.VOR_EINER_HOEHLE_64,
      Room.IM_HEXENHAUS, Room.VOR_DEM_HEXENHAUS, Room.IM_SUMPF_95), Direction.SUED),
    ((Room.IN_EINEM_BOOTSSCHUPPEN, Room.SCARBLOOM_INN, Room.DIE_MAGIERGILDE, Room.RELIEH_TEMPEL, Room.SACKGASSE,
      Room.IM_GARTEN, Room.BEI_SKEEVE_61, Room.BEI_SKEEVE_62), Direction.WEST),
    ((Room.SCHMIEDE,), Direction.NORDOST),
    ((Room.VOR_DER_BRUECKE, Room.IN_EINEM_FISCHERDORF, Room.IN_DER_KNEIPE), Direction.NORDWEST),
    ((Room.FELSKLIPPE_107, Room.FELSKLIPPE_106), Direction.SUEDOST),
    ((Room.SMIRGAS_ZIMMER,), Direction.RUNTER),
)
# doors which slam shut: (room entered, coming from) -> ((room, way), ...), what is said
SLAMMING = {
    (Room.AUF_DEM_DORFPLATZ, 4): (((67, 4), (4, 0)), texts.MYGRA_SHUTS_THE_DOOR),
    (Room.SCARBLOOM_71, 0x48): (((72, 6), (71, 2)), None),
}
SAID_ON_LEAVING = {Room.IN_DER_SCHMIEDE: texts.NICHIDOR_FAREWELL, Room.GULTIBAS_LADEN: texts.GULTIBA_FAREWELL}
LAIRS = (Room.DIE_SCHATZKAMMER_DES_DRACHEN, Room.IM_DRACHENHORT)


def default_direction(game):
    """"verlassen": sets the direction if it is clear, else asks for it."""
    state, direction = game.state, 0
    for rooms, way in EXIT_OF_ROOM:
        if state.room in rooms:
            direction = way
    if not direction:
        exits = [index for index, kind in enumerate(state.rooms[state.room].ways) if kind in EXIT_KINDS]
        if len(exits) > 1:
            game.tell(texts.NAME_A_DIRECTION)
            return Action.DONE
        # as in the original the number of the way is used as direction, which counts from 1
        direction = exits[-1] if exits else 0
    game.sentence.direction = direction
    return None


def go(game):
    """Walk in the direction of the sentence."""
    state, sentence = game.state, game.sentence
    ways = state.rooms[state.room].ways
    if sentence.direction in (Direction.HOCH, Direction.RUNTER):
        wanted = STAIRS if sentence.direction == Direction.HOCH else LADDER
        if wanted not in ways:
            game.tell(texts.NO_WAY_THERE)
            return Action.DONE
        way = ways.index(wanted)
    else:
        way = sentence.direction - 1
        kind = ways[way]
        if kind == CLOSED_DOOR:
            open_door(game, way)
        elif kind in (STAIRS, LADDER):
            game.tell(texts.NO_WAY_THERE)
            return Action.DONE
        elif kind not in (FREE_WAY, OPEN_DOOR) and run_into(game, kind):
            return Action.DONE
    target = game.data.rooms[state.room].ways[way].target
    if target == SHOP:
        game.tell(texts.ARRIVE_AT_SHOP if state.clock.daytime < overview.NIGHT else texts.ARRIVE_AT_SMALL_HOUSE)
        return Action.DONE
    if target not in state.rooms:               # behind some doors there is no room
        game.tell(texts.NO_WAY_THERE)
        return Action.DONE
    leave(game)
    return enter(game, target)


def open_door(game, way):
    """A closed door is opened on both sides."""
    state = game.state
    target = game.data.rooms[state.room].ways[way].target
    if target in state.rooms:                   # some doors lead nowhere yet
        state.rooms[target].ways[(way + 4) % 8] = OPEN_DOOR
    state.rooms[state.room].ways[way] = OPEN_DOOR
    game.tell(texts.AFTER_OPENING_DOOR)


def run_into(game, kind):
    """Something is in the way. False if the kind of way is unknown: it is walked."""
    if not 0 < kind <= len(game.data.obstacles):
        return False
    obstacle = game.data.obstacles[kind - 1]
    if obstacle.after_verb:
        game.tell(texts.SHOULD_I_RUN_INTO, game.data.texts[texts.SURELY_YOU_DO_NOT_WANT], obstacle.message)
    else:
        game.say(obstacle.message)
    return True


def leave(game):
    state = game.state
    if state.party.seated_on:
        state.party.seated_on = 0
        game.tell(texts.AFTER_GETTING_UP)
    if game.person_is_here(Person.YAROM):
        game.tell(texts.YAROM_PACKS_UP if state.quests.yarom_traded else texts.YAROM_NOTHING_BOUGHT)
    if state.room in SAID_ON_LEAVING:
        game.tell(SAID_ON_LEAVING[state.room])
    state.rooms[state.room].visits = 0


def enter(game, target):
    state, sentence = game.state, game.sentence
    state.previous_room, state.room = state.room, target
    sentence.word_count, sentence.verb, sentence.noun = 1, Verb.SCHAUEN, 0
    slam_doors(game)
    room = state.rooms[state.room]
    if state.quests.short_text and (room.visits or room.seen):
        game.say(game.data.rooms[state.room].title)
        if not characters.move(game):
            overview.room_contents(game)
        return Action.DONE
    if state.room in LAIRS:
        return Action.ENTER_LAIR
    return Action.DONE if characters.move(game) else Action.ENTER_ROOM


def slam_doors(game):
    doors = SLAMMING.get((game.state.room, game.state.previous_room))
    if doors:
        ways, said = doors
        for room, way in ways:
            game.state.rooms[room].ways[way] = CLOSED_DOOR
        if said:
            game.tell(said)
