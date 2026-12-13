"""Everything that changes during a game and is saved. The fixed data is in `model.GameData`.

A saved game is this as JSON. Numbers without a more telling type are counters or stages of a
puzzle: 0 means not yet.
"""
import json
from dataclasses import asdict, dataclass, field, fields

FORMAT = 1                      # of the saved games
FUNCTION_KEYS = 10
COFFEE, IN_COFFEE_POT = 0x67, 0xA2      # thing and place: the coffee is put into the pot at the start


@dataclass
class ThingState:
    state: int
    places: list


@dataclass
class PersonState:
    hp: int
    gold: int
    hostile: int
    room: int


@dataclass
class RoomState:
    ways: list                  # kind of each of the eight ways: doors open and close
    visits: int = 0
    seen: bool = False
    gold: int = 0


@dataclass
class Clock:
    turn: int = 0
    daytime: int = 0
    day: int = 0
    weather_stage: int = 0


@dataclass
class Party:
    leader: int = 0             # noun of the hero who leads
    hp_1: int = 0
    hp_2: int = 0
    hp_max_1: int = 0
    hp_max_2: int = 0
    food: int = 0
    water_smirga: int = 0
    water_aszhanti: int = 0
    strength_smirga: int = 0
    strength_aszhanti: int = 0
    magic_level: int = 0
    reputation: int = 0
    # as last reported to the player, to announce changes
    food_before: int = 0
    water_smirga_before: int = 0
    water_aszhanti_before: int = 0
    strength_smirga_before: int = 0
    strength_aszhanti_before: int = 0
    magic_level_before: int = 0
    reputation_before: int = 0
    gerfs: int = 0              # money
    gold_halved: int = 0        # finds count half only
    carried: int = 0            # number of things carried
    worn_aszhanti: int = 0
    worn_smirga: int = 0
    seated_on: int = 0
    hiding: int = 0
    cloak_worn: int = 0
    known_spells: int = 0
    spell_practice: int = 0
    infection: int = 0
    herb_strength_turns: int = 0
    herb_strength_who: int = 0
    fight: int = 0
    last_rest_turn: int = 0
    slept_at_turn: int = 0
    napped_at_turn: int = 0
    next_heal_turn: int = 0
    next_water_heal: int = 0
    next_meal_heal: int = 0


@dataclass
class Quests:
    village_state: int = 0
    farmer_state: int = 0
    awaiting_answer: int = 0
    short_text: int = 0
    unread_start_value: int = 0
    talked_about_way: int = 0
    talked_about_river: int = 0
    gravel_road_described: int = 0
    boat_sailed_back: int = 0
    beers_drunk: int = 0
    trout_caught: int = 0
    rope_on_tree: int = 0
    quiver_taken: int = 0
    plateau_visits: int = 0
    herb_quest: int = 0
    herb_picked: int = 0
    # smithy
    foroll_paid: int = 0
    smithy_visits: int = 0
    smith_state: int = 0
    smith_busy_until: int = 0
    sword_ready_day: int = 0
    sword_price: int = 0
    scales_with_smith: int = 0
    nichidor_visits: int = 0
    nichidor_helped: int = 0
    tap_turns: int = 0
    drawer_open: int = 0
    dresser_open: int = 0
    # town
    innkeeper_room_known: int = 0
    innkeeper_price: int = 0
    innkeeper_visits: int = 0
    beggar_paid: int = 0
    guild_debt: int = 0
    guild_fee: int = 0
    stash_open: int = 0
    stash_money: int = 0
    palace_refused: int = 0
    bribes_too_small: int = 0
    priests_blessed: int = 0
    royal_summons_sent: int = 0
    yarom_met: int = 0
    yarom_traded: int = 0
    dragon_asked_yarom: int = 0
    dragon_asked_gultiba: int = 0
    gultiba_quest: int = 0
    gultiba_timer: int = 0
    gultiba_shop_visits: int = 0
    # magicians and witch
    mygra_quest: int = 0
    mygra_taught: int = 0
    mygra_anger: int = 0
    mygra_waits_until: int = 0
    mygra_study_turns: int = 0
    skeeve_state: int = 0
    skeeve_visitor: int = 0
    skeeve_patience: int = 0
    skeeve_visits: int = 0
    lab_done: int = 0
    lab_visits: int = 0
    witch_timer: int = 0
    witch_door_open: int = 0
    witch_fireplace_timer: int = 0
    # monsters
    troll_slain: int = 0
    lindwurm_hits: int = 0
    lindwurm_hp: int = 0
    tatzelwurm_hits: int = 0
    tatzelwurm_slain: int = 0
    wyrm_tail_visible: int = 0
    scales_taken: int = 0
    first_gas_felt: int = 0


@dataclass
class GameState:
    room: int
    previous_room: int
    things: list                # ThingState, same order as GameData.things
    persons: list               # PersonState
    rooms: dict                 # number -> RoomState
    clock: Clock = field(default_factory=Clock)
    party: Party = field(default_factory=Party)
    quests: Quests = field(default_factory=Quests)
    function_keys: list = field(default_factory=lambda: [""] * FUNCTION_KEYS)     # texts of F1 to F10


def new_game(data):
    start = data.start
    state = GameState(
        room=start.room, previous_room=start.previous_room,
        things=[ThingState(thing.state, list(thing.places)) for thing in data.things],
        persons=[PersonState(person.hp, person.gold, person.hostile, person.room) for person in data.persons],
        rooms={number: RoomState([way.kind for way in room.ways]) for number, room in data.rooms.items()})
    party = state.party
    party.leader = start.leader
    party.hp_1, party.hp_2 = start.hp
    party.hp_max_1, party.hp_max_2 = start.hp_max
    party.food = start.food
    party.water_smirga, party.water_aszhanti = start.water_smirga, start.water_aszhanti
    state.quests.stash_money = start.stash_money
    state.quests.unread_start_value = start.unread_start_value
    state.things[COFFEE].places.append(IN_COFFEE_POT)
    return state


def to_json(state):
    return json.dumps({"format": FORMAT, **asdict(state)}, indent=1, ensure_ascii=False)


def from_json(text):
    """Raises ValueError for anything that is not a saved game."""
    saved = json.loads(text)
    if not isinstance(saved, dict) or saved.pop("format", None) != FORMAT:
        raise ValueError("not a saved game of this version")
    if set(saved) != {f.name for f in fields(GameState)}:
        raise ValueError("saved game is incomplete")
    try:
        saved["things"] = [ThingState(**entry) for entry in saved["things"]]
        saved["persons"] = [PersonState(**entry) for entry in saved["persons"]]
        saved["rooms"] = {int(number): RoomState(**entry) for number, entry in saved["rooms"].items()}
        saved["clock"] = Clock(**saved["clock"])
        saved["party"] = Party(**saved["party"])
        saved["quests"] = Quests(**saved["quests"])
    except (TypeError, AttributeError) as error:
        raise ValueError(f"saved game is damaged: {error}") from error
    return GameState(**saved)
