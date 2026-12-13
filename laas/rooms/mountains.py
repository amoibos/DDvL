"""The plateau, the dragon's cave and the castle ruin (rooms 100 to 109)."""
from .. import daily, health, texts, things
from ..ids import Direction, Hero, Noun, Particle, Person, Place, Room, Verb
from .base import companion, contents, describe, looking_around, room

TORCH, BURNING = 5, 0x1A        # thing and its state when lit
SHIELD, SCALES = 208, 214       # things
NIGHT = 128                     # `Clock.daytime` from which it is dark
WOUNDED, DRUNK_ENOUGH = 1, 3    # `Quests.wyrm_tail_visible`
BLOOD_HEALS, BLOOD_STRENGTHENS, FULL_FLASK = 5, 5, 100
NOUN_ASKED = 2                  # `Game.pending_question`


def by_day(game):
    return game.state.clock.daytime < NIGHT


def follows_the_way(sentence):
    """"folge dem Weg" without a direction."""
    return sentence.verb == Verb.FOLGEN and sentence.noun == Noun.WEG and not sentence.direction


def told(game, text, *values):
    game.tell(text, *values)
    return True


@room(100)
def plateau(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.PLATEAU_BY_DAY if by_day(game) else texts.PLATEAU_BY_NIGHT)
            if not been_here:
                game.tell(texts.HOW_BARE_IT_IS, companion(game))
            return contents(game)
        if describe(game, {
                Noun.SEIL_108: texts.LOOK_ROPE_SWINGS, Noun.BERGE: texts.LOOK_MOUNTAINS,
                Noun.WEG: texts.LOOK_TRACKS, Noun.GRUBE: texts.LOOK_PIT, Noun.BAUM: texts.LOOK_BARE_TREES,
                Noun.GRAS: texts.LOOK_GRASS, Noun.FELSEN: texts.LOOK_ROCK_WALL_BEHIND}):
            return True
    if follows_the_way(sentence):
        sentence.direction = Direction.NORDOST
    if verb == Verb.GEHEN and noun == Noun.BERGE:
        return told(game, texts.TOO_FAR_TO_WALK)
    if verb in (Verb.LOSBINDEN, Verb.NEHMEN) and noun == Noun.SEIL_108:
        return told(game, texts.CANNOT_REACH_THE_ROPE)
    if verb in (Verb.NEHMEN, Verb.BEWEGEN) and noun == Noun.STEIN:
        return told(game, texts.MOVE_SOME_ROCKS)
    return False


@room(101)
def cave_entrance(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.BEFORE_THE_ROCK_WALL)
            return contents(game)
        inside = sentence.particle == Particle.IN
        if describe(game, {
                Noun.BERGE: texts.LOOK_MOUNTAINS, Noun.WEG: texts.LOOK_TRACKS_INTO_CAVE,
                Noun.BAUM: texts.LOOK_TRAMPLED_TREES,
                Noun.HOEHLE: texts.LOOK_INTO_CAVE if inside else texts.LOOK_CAVE_ENTRANCE,
                Noun.FELSEN: texts.LOOK_ROCK_WALL}):
            return True
    if follows_the_way(sentence):
        sentence.direction = Direction.NORD
    if verb == Verb.GEHEN:
        if noun == Noun.BERGE:
            return told(game, texts.TOO_FAR_TO_WALK)
        if noun == Noun.HOEHLE:
            game.tell(texts.ENTER_CAVE_CAREFULLY)
            sentence.direction = Direction.NORD
    return False


@room(102)
def cave_hall(game, been_here):
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.SMALL_CAVE_HALL)
            return contents(game)
        if sentence.particle == Particle.AUS and not noun:
            return told(game, texts.OUTSIDE_AS_BEFORE)
        inside = sentence.particle == Particle.IN
        if describe(game, {
                Noun.BERGE: texts.LOOK_MOUNTAINS_FROM_CAVE, Noun.WEG: texts.LOOK_TRACKS_NORTH,
                Noun.BAUM: texts.NO_TREES_IN_CAVE,
                Noun.HOEHLE: texts.LOOK_CAVE_NARROWS if inside else texts.CAVE_TOO_DARK_AHEAD,
                Noun.FELSEN: texts.LOOK_CAVE_WALLS, Noun.WAND: texts.LOOK_CAVE_WALLS}):
            return True
    if follows_the_way(sentence) or (verb == Verb.GEHEN and noun in (Noun.HOEHLE, Noun.INNERE)):
        game.tell(texts.WALKING_INTO_THE_DARK)
        sentence.direction = Direction.NORD
    return False


# ---- the dragon's cave ------------------------------------------------------------------------

@room(103)
def dragon_cave(game, been_here):
    """Scales can be torn off the tail, and its blood drunk once it is wounded."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    lit = things.is_at(game, TORCH, Place.CARRIED) and game.state.things[TORCH].state == BURNING
    if not lit and verb not in (Verb.WERFEN, Verb.ZAUBERN):
        return told(game, texts.PITCH_DARK_IN_THE_CAVE)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.NARROW_CAVE)
            return contents(game)
        slain = quests.tatzelwurm_slain
        dragon = texts.LOOK_TAIL if slain else texts.WHAT_TAIL
        if describe(game, {
                Noun.SCHWANZ: dragon, Noun.TATZELWURM: dragon, Noun.DRACHE: dragon,
                Noun.SCHUPPEN: texts.LOOK_DRAGON_SCALES if slain else texts.NO_SCALES_HERE,
                Noun.WEG: texts.LOOK_TRACKS_INWARDS,
                Noun.HOEHLE: texts.CANNOT_SEE_WHERE_IT_LEADS if sentence.particle == Particle.IN
                else texts.LOOK_CAVE_SEVEN_FEET,
                Noun.FELSEN: texts.LOOK_CAVE_WALLS, Noun.WAND: texts.LOOK_CAVE_WALLS}):
            return True
    if follows_the_way(sentence) or (verb == Verb.GEHEN and noun in (Noun.HOEHLE, Noun.INNERE)):
        sentence.direction = Direction.NORD
    if verb == Verb.NEHMEN:
        if noun == Noun.SCHUPPEN:
            return told(game, texts.SCALES_ARE_STUCK)
        if noun == Noun.STEIN:
            return told(game, texts.HELP_THE_BEAST)
    if verb in (Verb.ZERBRECHEN, Verb.BENUTZEN, Verb.ZIEHEN) and noun == Noun.SCHUPPEN:
        return take_scales(game)
    if verb == Verb.TRINKEN and noun == Noun.DRACHENBLUT:
        return drink_blood(game)
    if verb == Verb.SCHWIMMEN and noun == Noun.DRACHENBLUT:
        wounded = quests.wyrm_tail_visible
        return told(game, texts.BATHE_IN_DRAGON_BLOOD if wounded else texts.WOUND_IT_FIRST)
    if verb == Verb.BENUTZEN:
        return wound_the_dragon(game)
    if verb == Verb.ESSEN and noun in (Noun.TATZELWURM, Noun.DRACHE):
        return told(game, texts.RATHER_NOT_EAT)
    return False


def take_scales(game):
    quests = game.state.quests
    if quests.scales_taken:
        return told(game, texts.THREE_SCALES_ARE_ENOUGH)
    quests.scales_taken = 1
    things.move(game, SCALES, Place.CARRIED, 0)
    return told(game, texts.LOOSEN_THREE_SCALES)


def drink_blood(game):
    """It makes the leading hero stronger for good."""
    party, quests = game.state.party, game.state.quests
    if quests.wyrm_tail_visible == DRUNK_ENOUGH:
        return told(game, texts.NO_BLOODLUST)
    if not quests.wyrm_tail_visible:
        return told(game, texts.WOUND_IT_FIRST)
    quests.wyrm_tail_visible += 1
    smirga = party.leader == Noun.SMIRGA
    health.heal(game, BLOOD_HEALS, Hero.SMIRGA if smirga else Hero.ASZHANTI)
    if smirga:
        party.hp_max_2 += BLOOD_STRENGTHENS
        party.water_smirga = FULL_FLASK
    else:
        party.hp_max_1 += BLOOD_STRENGTHENS
        party.water_aszhanti = FULL_FLASK
    return told(game, texts.I_DRINK_THE_DRAGON_BLOOD)


def wound_the_dragon(game):
    """"benutze": with a weapon as second noun."""
    sentence, quests = game.sentence, game.state.quests
    if quests.wyrm_tail_visible:
        return told(game, texts.ALREADY_WOUNDED)
    if not sentence.noun2:
        game.pending_question = NOUN_ASKED
        return told(game, texts.WITH_WHAT)
    is_person, number = game.data.nouns[sentence.noun2]
    if not is_person and any(weapon.thing == number for weapon in game.data.weapons):
        quests.wyrm_tail_visible = WOUNDED
        return told(game, texts.DEEP_WOUND)
    return told(game, texts.CANNOT_KILL_A_FLY)


@room(104)
def dragon_hall(game, been_here):
    game.tell(texts.ENTER_GREAT_HALL)
    game.tell(texts.HELD_BACK_BY_THE_ARM, companion(game))
    return told(game, texts.THE_DRAGON_RISES)


# ---- in front of the cliff --------------------------------------------------------------------

@room(105)
def glowing_plain(game, been_here):
    """Wide plain with lights in the sky, which are explained on the first visit by day."""
    sentence, quests = game.sentence, game.state.quests
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if day:
                quests.plateau_visits += 1
                game.tell(texts.PLAIN_REFLECTS)
                if quests.plateau_visits == 1:
                    game.tell(texts.SOMETHING_IN_THE_SKY)
                    game.tell(texts.NUDGES_ME, companion(game))
                    game.tell(texts.STOP_STARING)
                game.tell(texts.HEALERS_HUT_IN_THE_EAST)
            else:
                game.tell(texts.PLAIN_BY_MOONLIGHT)
            return contents(game)
        far = texts.TOO_FAR_FOR_DETAILS
        cliff = texts.LOOK_CLIFF if day else far
        if describe(game, {
                Noun.BAUM: texts.LOOK_SUNNY_TREES, Noun.FELSEN: cliff, Noun.SCHATTEN: cliff,
                Noun.LICHTER: texts.LIGHTS_FADED, Noun.HAUS: far, Noun.BURGRUINE: far}):
            return True
    if verb == Verb.KNUFFEN:
        return told(game, texts.FLINCHES_WHEN_HIT, companion(game))
    if verb == Verb.GEHEN:
        if noun == Noun.FELSEN:
            sentence.direction = Direction.NORDWEST
        if noun == Noun.HAUS:
            sentence.direction = Direction.OST
    return False


@room(106)
def cliff_foot(game, been_here):
    """In front of the cliff with the path cut into the rock."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            if not been_here:
                game.tell(texts.PEOPLE_AT_THE_CLIFF)
            game.tell(texts.BEFORE_THE_CLIFF if day else texts.CLIFF_SHADOW)
            return contents(game)
        if describe(game, {
                Noun.KUH: texts.ATTENTIVE_READER, Noun.BAUER: texts.FARMERS_RAN_AWAY,
                Noun.FELSEN: texts.LOOK_CLIFF_RISES, Noun.WEG: texts.LOOK_CASTLE_PATH,
                Noun.STEIN: texts.LOOK_BOULDERS}):
            return True
    if verb in (Verb.GEHEN, Verb.FOLGEN):
        if noun in (Noun.FELSEN, Noun.WEG):
            if not day:
                return told(game, texts.PATH_BARELY_VISIBLE)
            sentence.direction = Direction.HOCH
        if noun == Noun.EBENE:
            sentence.direction = Direction.SUEDOST
        if noun == Noun.BAUER:
            return told(game, texts.FARMERS_RAN_AWAY)
        if noun == Noun.KUH:
            return told(game, texts.ATTENTIVE_READER)
    return False


@room(107)
def cliff_path(game, been_here):
    """Steep path along the cliff; impassable at night."""
    sentence = game.sentence
    verb, noun = sentence.verb, sentence.noun
    day = by_day(game)
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.ON_THE_STEEP_PATH if day else texts.NIGHT_HIDES_ALL)
            return contents(game)
        if describe(game, {Noun.FELSEN: texts.LOOK_CLIFF_RISES, Noun.WEG: texts.LOOK_CASTLE_PATH,
                           Noun.STEIN: texts.LOOK_BOULDERS}):
            return True
    if verb in (Verb.GEHEN, Verb.FOLGEN) and noun in (Noun.FELSEN, Noun.WEG):
        if not day:
            return told(game, texts.TOO_DARK_TO_GO_ON)
        sentence.direction = Direction.HOCH
    if sentence.direction and not day:
        return told(game, texts.TOO_DARK_TO_GO_ON)
    return False


@room(108)
def castle_ruin_approach(game, been_here):
    """Almost at the top of the cliff. Going on means facing the three headed dragon."""
    sentence, party = game.sentence, game.state.party
    verb, noun = sentence.verb, sentence.noun
    if verb == Verb.SCHAUEN:
        if looking_around(sentence):
            game.tell(texts.NEARLY_AT_THE_TOP)
            return contents(game)
        if describe(game, {
                Noun.FELSEN: texts.LOOK_CLIFF_RISES, Noun.WEG: texts.LOOK_CASTLE_PATH,
                Noun.STEIN: texts.LOOK_BOULDERS, Noun.BURGRUINE: texts.LOOK_UNDER_THE_RUIN,
                Noun.KNOCHEN: texts.LOOK_CHARRED_BONES}):
            return True
    up = sentence.direction == Direction.HOCH
    if up or (verb in (Verb.GEHEN, Verb.FOLGEN) and noun in (Noun.BURGRUINE, Noun.WEG)):
        return face_the_dragon(game, party)
    return False


def face_the_dragon(game, party):
    """Only the shield of scales withstands its fire."""
    smirga_tells = party.leader == Noun.SMIRGA
    game.tell(texts.SNEAK_INTO_THE_RUIN)
    game.tell(texts.SWALLOW_THE_FEAR if smirga_tells else texts.SMIRGA_GATHERS_COURAGE)
    game.tell(texts.THIRD_HEAD_ROARS)
    game.tell(texts.SMOKE_FROM_NOSTRILS)
    who = game.data.texts[texts.PRONOUN_ICH] if smirga_tells else game.data.persons[Person.SMIRGA].name
    game.tell(texts.HEADS_STRIKE, who)
    if things.is_at(game, SHIELD, Place.CARRIED):
        daily.usher_out(game, Room.IM_DRACHENHORT, texts.SHIELD_SAVES_US)
    else:
        party.hp_1 = 0
        game.tell(texts.NO_SHIELD_WE_BURN)
    return True


@room(109)
def castle_ruin(game, been_here):
    return told(game, texts.INSIDE_THE_RUIN)
