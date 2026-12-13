"""The passing of time: the times of day, dawn and dusk, hunger and thirst, progress of the heroes."""
from . import characters, combat, texts, things
from .characters import persons_here, signed_byte
from .game import GameOver
from .health import heal
from .ids import Hero, Noun, Person, Place, Room
from .overview import CLOSED_DOOR, LOCKED_DOOR, OPEN_DOOR

# `Clock.daytime` advances every second turn; as a signed byte it is negative at night
SUNRISE, NOON, EVENING, SUNSET = 0, 0x46, 0x73, 0x80
# above these values it is that late
DAY_HOURS = (
    (0x73, texts.LATE_EVENING), (0x5A, texts.LATE_AFTERNOON), (0x4B, texts.EARLY_AFTERNOON),
    (0x41, texts.IT_IS_NOON), (0x2D, texts.BEFORE_NOON), (0x1E, texts.EARLY_MORNING),
    (-1, texts.SUN_JUST_ROSE), (-0x14, texts.IT_IS_GETTING_LIGHT), (-0x32, texts.NO_DAYLIGHT_YET),
    (-0x64, texts.MIDDLE_OF_THE_NIGHT), (-0x78, texts.AROUND_MIDNIGHT))

SCARAB_STUDY = ((3, texts.MYGRA_GAZES_AT_SCARAB), (6, texts.MYGRA_CHANTS), (12, texts.SCARAB_GLOWS),
                (13, texts.MYGRA_GRINS))
ROOT_STRENGTH = 50
REPUTATION_FOR_SUMMONS = 10
SUMMONS = 0xC9                  # thing: the invitation to the king
NEXT_HEAL_AFTER = 30            # turns
TURN_RANGE = 0x10000

PRACTICE_FOR_A_LEVEL = 25
MAGIC_MILESTONES = (3, 5, 7)
REPUTATION_MILESTONES = (3, 5, 7, 9)
FIGHTER_MILESTONES = (17, 27, 38)
HUNGRY, THIRSTY = 40, 20
LEAVES_WITH_LOOT_ABOVE = 11     # on a d20

# those who are around by day, and where they are at dawn
DAY_FOLK = {
    Person.HAR: Room.SMIRGAS_ELTERNHAUS, Person.AGIMA: Room.SMIRGAS_ELTERNHAUS,
    Person.SKLAR: Room.ASZHANTIS_ELTERNHAUS, Person.PHIRA: Room.ASZHANTIS_ELTERNHAUS,
    Person.YAROM: Room.VOR_DEN_STADTTOREN, Person.BETTLER: Room.SCARBLOOM_70,
    Person.BAUER: Room.VOR_DEM_BAUERNHOF, Person.WILDSCHWEIN: Room.IM_WALD_50,
    Person.SLIME: Room.IM_SUMPF_93, Person.ORK: Room.EINE_WEITE_EBENE}
NIGHT_FOLK = (Person.ZOMBIE, Person.KOBOLD, Person.DAEMON, Person.GOLEM, Person.WERWOLF, Person.BANDIT,
              Person.SKELETT, Person.OGER)
# fighting strength of the night: Smirga's plus this
NIGHT_STRENGTH = {
    Person.OGER: 30, Person.ZOMBIE: 10, Person.DAEMON: 50, Person.KOBOLD: 10, Person.GOLEM: 30,
    Person.SKELETT: 20, Person.BANDIT: 15, Person.RAUBFLIEGE: 0, Person.WERWOLF: 40, Person.HARPYIE: 30,
    Person.SLIME: 40}
FEARED = 5                      # reputation at which stronger creatures come at night

# (room, way) of the doors which open at dawn or close at dusk
DOORS_OPENED_AT_DAWN = ((67, 6), (70, 4), (45, 0), (67, 0))
DOORS_CLOSED_AT_DAWN = ((85, 6), (34, 3), (74, 6), (77, 2), (67, 5), (67, 4))
DOORS_CLOSED_AT_DUSK = ((67, 6), (67, 0))
DOORS_LOCKED_AT_DUSK = ((70, 4), (34, 3), (85, 6), (77, 2), (74, 6), (45, 0), (67, 5), (67, 4))
# rooms one is thrown out of at dusk
CLOSING_TIME = {
    Room.GULTIBAS_LADEN: (Room.SCARBLOOM_74, texts.GULTIBA_CLOSES),
    Room.DIE_MAGIERGILDE: (Room.SCARBLOOM_77, texts.GUILD_CLOSES),
    Room.BEIM_SCHARLATAN: (Room.AUF_DEM_DORFPLATZ, texts.CHARLATAN_CLOSES),
    Room.SCHMIEDE: (Room.AUF_DEM_DORFPLATZ, texts.FOROLL_CLOSES),
    Room.IN_DER_SCHMIEDE: (Room.SCARBLOOM_85, texts.NICHIDOR_CLOSES)}


def time_of_day(game):
    """"wie spät ist es?"."""
    now = signed_byte(game.state.clock.daytime)
    game.tell(next((text for limit, text in DAY_HOURS if now > limit), texts.SUN_SET_RECENTLY))


def pass_time(game):
    """Every second turn it gets later; comes before the turn is counted."""
    clock = game.state.clock
    if clock.turn & 1:
        return
    clock.daytime = (clock.daytime + 1) % 256
    if clock.daytime == SUNRISE:
        clock.day += 1
        game.tell(texts.THE_SUN_RISES)
        dawn(game)
    elif clock.daytime == NOON:
        game.tell(texts.THE_SUN_IS_HIGHEST)
    elif clock.daytime == EVENING:
        game.tell(texts.DUSK_FALLS)
    elif clock.daytime == SUNSET:
        game.tell(texts.THE_SUN_SETS)
        dusk(game)


def usher_out(game, room, said, *values):
    """Somebody else decides that we find ourselves in another room. `said` may be None."""
    state = game.state
    state.rooms[state.room].visits = 0
    state.previous_room, state.room = state.room, room
    if said is not None:
        game.tell(said, *values)
    characters.move(game)
    combat.resolve(game)


def set_doors(game, doors, kind):
    for room, way in doors:
        game.state.rooms[room].ways[way] = kind


def arm(game, number, extra):
    """Sets the hit points of a creature according to how strong Smirga has become."""
    game.state.persons[number].hp = signed_byte(game.state.party.strength_smirga + extra)


def usually(game, high, low, above=3):
    """A d6 decides which of the two is rolled."""
    return high() if game.d6() > above else low()


def give_gold(game, number, amount):
    game.state.persons[number].gold = signed_byte(amount)


def dawn(game):
    state = game.state
    persons = state.persons
    for number, room in DAY_FOLK.items():
        persons[number].room = room
    arm(game, Person.WILDSCHWEIN, 10)
    for number, extra in ((Person.GOBLIN, 0), (Person.ORK, 5)):
        arm(game, number, extra)
    for number in (Person.GOBLIN, Person.ORK):
        give_gold(game, number, usually(game, game.d6, lambda: 2))
    for number in (Person.RAUBFLIEGE, Person.HARPYIE, Person.SLIME):
        arm(game, number, NIGHT_STRENGTH[number])
    give_gold(game, Person.SLIME, usually(game, lambda: game.d20() * 2, game.d6))
    for number in NIGHT_FOLK:
        persons[number].room = Place.OFFSTAGE
    set_doors(game, DOORS_OPENED_AT_DAWN, OPEN_DOOR)
    set_doors(game, DOORS_CLOSED_AT_DAWN, CLOSED_DOOR)
    if state.room == Room.VOR_DEN_STADTTOREN:
        game.tell(texts.CITY_GATES_OPEN)
    if state.room == Room.DAS_TAL_DES_MONDSCHEINKRAUTS:
        game.tell(texts.SKELETON_SINKS_AT_DAWN)
    else:
        characters.move(game)
        combat.resolve(game)


def dusk(game):
    """Night falls: an infected hero turns, or the creatures of the night appear."""
    state, party = game.state, game.state.party
    if party.infection:
        return transform(game)
    persons = state.persons
    for number in DAY_FOLK:
        if number not in (Person.SLIME, Person.ORK):
            persons[number].room = Place.OFFSTAGE

    def appear(number, room, gold):
        persons[number].room = room
        give_gold(game, number, gold)

    d6, d20 = game.d6, game.d20
    double_d20 = lambda: d20() * 2
    appear(Person.ZOMBIE, Room.DAS_HUEGELLAND_23, usually(game, d6, lambda: 3))
    appear(Person.OGER, Room.IN_EINEM_FISCHERDORF, usually(game, d20, d6))
    appear(Person.SKELETT, Room.DAS_TAL_DES_MONDSCHEINKRAUTS, usually(game, d6, lambda: 2))
    appear(Person.BANDIT, Room.DIE_MAGIERGILDE, usually(game, d20, d6))
    appear(Person.KOBOLD, Room.AUF_EINER_EBENE_43, usually(game, lambda: d6() + 3, lambda: 3))
    give_gold(game, Person.SLIME, usually(game, double_d20, d6))
    if party.reputation >= FEARED:
        persons[Person.KOBOLD].room = Place.OFFSTAGE
        appear(Person.GOLEM, Room.VOR_DEN_STADTTOREN, usually(game, double_d20, d20, above=4))
        appear(Person.DAEMON, Room.AUF_EINER_EBENE_43, usually(game, double_d20, d20))
        appear(Person.WERWOLF, Room.IM_WALD_50, usually(game, d6, lambda: 0))
    for number, extra in NIGHT_STRENGTH.items():
        arm(game, number, extra)
    set_doors(game, DOORS_CLOSED_AT_DUSK, CLOSED_DOOR)
    set_doors(game, DOORS_LOCKED_AT_DUSK, LOCKED_DOOR)

    if state.room == Room.DAS_TAL_DES_MONDSCHEINKRAUTS:
        return game.tell(texts.SKELETON_RISES_AT_DUSK)
    if state.room in CLOSING_TIME:
        usher_out(game, *CLOSING_TIME[state.room])
    elif state.room == Room.IN_DER_KNEIPE:
        game.tell(texts.INN_IS_CLOSING)
    elif state.room in (Room.VOR_DEN_STADTTOREN, Room.SCARBLOOM_70):
        game.tell(texts.GUARDS_LEAVE_POSTS)
    characters.move(game)
    combat.resolve(game)


def transform(game):
    """A bite shows its effect: one hero turns into a monster, which ends the story."""
    party = game.state.party
    party.hp_2 = 0
    bitten_aszhanti = party.infection & 1 or party.infection & 4
    party.leader = Noun.SMIRGA if bitten_aszhanti else Noun.ASZHANTI
    victim = Person.ASZHANTI if bitten_aszhanti else Person.SMIRGA
    corpse = party.infection > 3
    game.tell(texts.TURNS_INTO_CORPSE if corpse else texts.TURNS_INTO_BEAST, game.data.persons[victim].name)
    raise GameOver


# ---- after every command ----------------------------------------------------------------------

def end_turn(game):
    """Hunger, thirst, magic, healing. Raises `GameOver` when a hero is dead."""
    state, party, quests = game.state, game.state.party, game.state.quests
    if quests.mygra_quest == 1:
        watch_mygra(game)
    if not state.clock.turn & 1:
        go_without(game)
    if party.herb_strength_turns:
        party.herb_strength_turns -= 1
        if not party.herb_strength_turns:
            lose_root_strength(game)
    if party.reputation >= REPUTATION_FOR_SUMMONS and not quests.royal_summons_sent:
        if state.room in game.data.summons_rooms:
            quests.royal_summons_sent = 1
            game.tell(texts.ROYAL_MESSENGER)
            things.move(game, SUMMONS, Place.CARRIED, 0)
    if party.hp_1 <= 0 or party.hp_2 <= 0:
        raise GameOver
    if state.clock.turn == party.next_heal_turn:
        heal(game, 1, Hero.BOTH)
        party.next_heal_turn = (state.clock.turn + NEXT_HEAL_AFTER) % TURN_RANGE


def watch_mygra(game):
    quests = game.state.quests
    quests.mygra_study_turns += 1
    if game.state.room != Room.BEIM_SCHARLATAN:
        return
    for before, text in SCARAB_STUDY:
        if quests.mygra_study_turns < before:
            return game.tell(text)


def go_without(game):
    """Food and water run low; without them the heroes weaken."""
    party = game.state.party
    party.food -= 1
    party.water_smirga -= 1
    party.water_aszhanti -= 1
    if party.food <= 0:
        party.hp_1 -= 1
        party.hp_2 -= 1
        game.tell(texts.HUNGER_WEAKENS_US)
    if party.water_smirga <= 0:
        party.hp_2 -= 1
        game.tell(texts.THIRST_HURTS_SMIRGA)
    if party.water_aszhanti <= 0:
        party.hp_1 -= 1
        game.tell(texts.THIRST_HURTS_ASZHANTI)


def lose_root_strength(game):
    party = game.state.party
    if party.herb_strength_who == 1:
        party.strength_smirga -= ROOT_STRENGTH
        number = Person.SMIRGA
    else:
        party.strength_aszhanti -= ROOT_STRENGTH
        number = Person.ASZHANTI
    game.tell(texts.ROOT_STRENGTH_FADES, game.data.persons[number].name)


def loot_around(game):
    """A creature alone with us helps itself to money and things."""
    here = persons_here(game)
    if len(here) == 1 and here[0] != Person.GOBLIN:      # the original leaves out character 0
        characters.take_money(game, here[0])
        if game.d20() > LEAVES_WITH_LOOT_ABOVE:
            characters.walk_and_loot(game, here[0])


# ---- progress ---------------------------------------------------------------------------------

def passed(now, before, milestones):
    """Has a milestone been reached since the last report?"""
    return any(now >= milestone > before for milestone in milestones)


def announce_progress(game):
    """Reports new levels, great hunger and thirst and more reputation."""
    party = game.state.party
    news = []
    if party.spell_practice > PRACTICE_FOR_A_LEVEL:
        party.spell_practice = 0
        party.magic_level += 1
        if passed(party.magic_level, party.magic_level_before, MAGIC_MILESTONES):
            news.append(texts.NEW_MAGIC_LEVEL)
            game.state.quests.guild_debt += 1
            party.magic_level_before = party.magic_level
    for name, limit, text in (("food", HUNGRY, texts.GREAT_HUNGER),
                              ("water_smirga", THIRSTY, texts.SMIRGA_VERY_THIRSTY),
                              ("water_aszhanti", THIRSTY, texts.ASZHANTI_VERY_THIRSTY)):
        now = getattr(party, name)
        if now <= limit < getattr(party, name + "_before"):
            news.append(text)
        setattr(party, name + "_before", now)
    for name, milestones, text in (("reputation", REPUTATION_MILESTONES, texts.MORE_REPUTATION),
                                   ("strength_smirga", FIGHTER_MILESTONES, texts.SMIRGA_NEW_FIGHTER_LEVEL),
                                   ("strength_aszhanti", FIGHTER_MILESTONES, texts.ASZHANTI_NEW_FIGHTER_LEVEL)):
        now = getattr(party, name)
        if passed(now, getattr(party, name + "_before"), milestones):
            news.append(text)
        setattr(party, name + "_before", now)
    if news:
        game.say("")                    # an empty line sets the news apart
    for text in news:
        game.tell(text)
