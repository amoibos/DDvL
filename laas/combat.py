"""Fighting, round by round. Every round the player is asked for Smirga's weapon and Aszhanti's
spell; `game.ask(question)` returns the typed line.
"""
from . import grammar, texts, things
from .characters import persons_here, signed_byte
from .game import GameOver, Question
from .handling import say_person_absent
from .health import die, wound
from .ids import Hero, Noun, Person, Place, Room
from .magic import FIRE, KUBL, LIFT, SPELL_BITS, TOPA, UNSI, knows

# values of `Party.fight`
NO_FIGHT, WE_ARE_ATTACKED, WE_ATTACK = 0, 1, 2

# attacking these is out of the question
REFUSALS = {
    Person.POTIDAN: texts.NOT_THE_OLD_MAN, Person.GULTIBA: texts.GULTIBA_DRAWS_DAGGER,
    Person.YAROM: texts.YAROM_DRAWS_DAGGER, Person.BETTLER: texts.HE_IS_DEFENCELESS,
    **dict.fromkeys((Person.HAR, Person.SKLAR, Person.PHIRA, Person.AGIMA), texts.NOT_OUR_PARENTS),
    **dict.fromkeys((Person.FOROLL, Person.MYGRA), texts.NOT_ACQUAINTANCES)}
DEADLY_OPPONENTS = {Person.SKEEVE: texts.SKEEVE_CONFUSES_US, Person.NICHIDOR: texts.NICHIDOR_BEHEADS_US}
# whoever takes a beating: lost hit points, what happens
BEATINGS = {Person.PHADRAIG: (4, texts.FISHERS_BEAT_US), Person.BAUER: (3, texts.FARMERS_BEAT_US)}
# the same for people who are only scenery: noun -> what is said
BYSTANDERS = {Noun.WAECHTER: texts.GUARD_POINTS_HIS_SPEAR, Noun.PRIESTER: texts.PRIESTS_SING,
              Noun.FRAU: texts.NOT_WOMEN, Noun.MANN: texts.NOT_STRANGERS, Noun.MAGIER: texts.MAGICIANS_DISARM_US}
FISHERMEN_BEATING = BEATINGS[Person.PHADRAIG]

ARMOUR = {Noun.LEDERWAMS: 1, Noun.ECHSENPANZER: 2, Noun.KETTENHEMD: 3}     # damage it takes off
CHARMS = {0xD0: 2, 0x0A: 1}             # carried things which take off damage too: Agitor, shield
BARE_HANDS = 0                          # position in the weapons
ZERON = 202                             # the thing: a weapon against the dragons only
ZERON_STRENGTH = 8                      # its damage is this many times higher there
DRAGON_ROOMS = (Room.DIE_SCHATZKAMMER_DES_DRACHEN, Room.IM_DRACHENHORT)
UNKNOWN = -1                            # a spell Aszhanti has not learnt
FLIGHT_WORD = "fl"                      # an answer beginning like this means running away
INVINCIBLE_HP = 100                     # the troll at the bridge recovers every round
CAUGHT_FLEEING = 3                      # added to the die of the monster
FAILED_SPELL_ROLL = 5                   # up to this roll of the die a spell does not work
# heads which have to be cut off: hits needed
LINDWURM_HEADS, TATZELWURM_HITS = 6, 5
HOARD = 100                             # gold beside the buried dragon
BURIED_PASSAGE = 0x23                   # obstacle: the debris blocks the way north
SPELL_LIST = (texts.SPELL_1, texts.SPELL_2, texts.SPELL_3, texts.SPELL_4, texts.SPELL_5)

# the monster's attack
ATTACK_VERBS = {Person.RAUBFLIEGE: texts.STINGS, Person.TREKSIS: texts.BITES, Person.WILDSCHWEIN: texts.BITES}
# monsters which may infect: bit for Smirga, for Aszhanti
INFECTIONS = {Person.WERWOLF: (1, 2), Person.ZOMBIE: (4, 8)}
# what a confused monster does: without and with a blow of Smirga
CONFUSIONS = {
    **dict.fromkeys((Person.RAUBFLIEGE, Person.HARPYIE),
                    (texts.FLIGHT_CONFUSED, texts.FLIGHT_CONFUSED_AND_HIT)),
    Person.SKELETT: (texts.BONES_SHAKE, texts.BONES_SHAKE_AND_HIT),
    **dict.fromkeys((Person.DAEMON, Person.GOLEM, Person.ZOMBIE, Person.LINDWURM, Person.TATZELWURM),
                    (texts.BALANCE_LOST, texts.BALANCE_LOST_AND_HIT))}
HAIR_RAISING = (texts.HAIR_RISES, texts.HAIR_RISES_AND_HIT)


def attack(game):
    """"kämpfe", "töte ..."."""
    game.state.party.fight = WE_ATTACK
    resolve(game)


def resolve(game):
    """Fights if a fight is due: the player attacks somebody, or somebody attacks us."""
    party = game.state.party
    mode, party.fight = party.fight, NO_FIGHT
    if mode == NO_FIGHT:
        return
    number = opponent_meant(game) if mode == WE_ATTACK else first_attacker(game)
    if number is None:
        return
    party.fight = mode
    Fight(game, number).run()


def first_attacker(game):
    return next((number for number, now in enumerate(game.state.persons)
                 if now.room == game.state.room and now.hp and now.hostile), None)


def opponent_meant(game):
    """The character the player wants to fight. None if there is no fight, and why was said."""
    noun = game.sentence.noun
    if not noun or noun == Noun.WESEN:                      # whoever is here
        here = persons_here(game)
        if len(here) != 1:
            return game.tell(texts.WHOM if here else texts.NOBODY_TO_ATTACK)
        number = here[0]
        if noun == Noun.WESEN and number and not game.state.persons[number].hostile:
            return game.tell(texts.NO_MONSTER_HERE)
        return challenge(game, number)
    if noun == Noun.ALLES:
        return game.tell(texts.ALL_NOT_ALLOWED_HERE)
    number = game.person_meant(noun)
    if number is not None:
        return challenge(game, number)
    if noun == Noun.FISCHER:
        return beating(game, *FISHERMEN_BEATING)
    game.tell(BYSTANDERS.get(noun, texts.DEFENCELESS_VICTIMS))


def beating(game, hit_points, said):
    wound(game, hit_points, Hero.BOTH)
    game.tell(said)


def challenge(game, number):
    """The character itself if it comes to a fight, else None."""
    person, now = game.data.persons[number], game.state.persons[number]
    if now.room != game.state.room:
        return say_person_absent(game, number)
    if not now.hp:
        article = grammar.definite(game, person.gender) if now.hostile else ""
        return game.tell(texts.ALREADY_DEAD, article, person.name)
    if number in DEADLY_OPPONENTS:
        return die(game, DEADLY_OPPONENTS[number])
    if number in BEATINGS:
        return beating(game, *BEATINGS[number])
    if number in REFUSALS:
        return game.tell(REFUSALS[number])
    return number


class Fight:
    """The fight against one character until one side falls or we get away."""

    def __init__(self, game, number):
        self.game, self.number = game, number
        self.person, self.now = game.data.persons[number], game.state.persons[number]
        self.hp = self.now.hp               # of the monster; kept apart until the fight is over
        self.to_hit = self.person.to_hit    # a die of the monster has to reach this to hit us

    def name_with(self, article):
        return article(self.game, self.person.gender), self.person.name

    def run(self):
        party = self.game.state.party
        while party.fight:
            if not self.round():
                break
        self.now.hp = signed_byte(self.hp)

    def round(self):
        """One exchange of blows. False: we got away."""
        game, party = self.game, self.game.state.party
        foe = game.data.foes[self.number]
        monster_roll, smirga_roll, smirga_damage = game.d20(), game.d20(), game.d6()
        spell_roll, spell_power = game.d20(), game.d6()
        target = Hero.SMIRGA if game.d20() > 10 else Hero.ASZHANTI
        smirga_damage += int(party.strength_smirga / 5)
        spell_roll += party.magic_level
        spell_power += int(party.strength_aszhanti / 5)
        damage = sum(game.d6() for _ in range(foe.dice)) + foe.bonus
        if self.number == Person.BRUECKENTROLL:
            self.hp = INVINCIBLE_HP

        weapon = self.choose_weapon()
        fleeing = weapon is None
        if fleeing:
            if game.d6() > foe.flight:
                self.run_away()
                return False
            game.tell(texts.FLIGHT_FAILS, *self.name_with(grammar.definite))

        spell = self.choose_spell()
        if spell and spell_roll > FAILED_SPELL_ROLL and not fleeing:
            if spell in (LIFT, UNSI):
                monster_roll -= 1
            if spell == UNSI:
                smirga_roll += 1
            if spell == TOPA:
                self.to_hit += 2
                damage = max(damage - game.d6(), 0)

        if fleeing:                             # no weapon in hand, and our back to the monster
            monster_roll += CAUGHT_FLEEING
            damage += 1
        else:
            used = game.data.weapons[weapon]
            monster_roll += used.hit
            smirga_roll += used.defence
            smirga_damage = self.weapon_damage(weapon, smirga_damage)
        damage -= sum(relief for thing, relief in CHARMS.items() if things.is_at(game, thing, Place.CARRIED))
        worn = party.worn_smirga if target == Hero.SMIRGA else party.worn_aszhanti
        self.monster_strikes(target, monster_roll, max(damage - ARMOUR.get(worn, 0), 0))

        if not fleeing:
            self.smirga_strikes(smirga_roll, smirga_damage)
            self.cast(spell, spell_power, spell_roll)

        if self.hp > 0:
            self.dragon_rages()
        else:
            self.hp = 0
            self.grow_back()
            if not self.hp:
                self.victory()
        if party.hp_1 <= 0 or party.hp_2 <= 0:
            game.tell(texts.WE_ARE_DEAD)
            party.fight = NO_FIGHT
        else:
            game.say("")
        return True

    def weapon_damage(self, weapon, strength):
        """What a blow of Smirga does with the weapon."""
        used = self.game.data.weapons[weapon]
        if weapon == BARE_HANDS:
            return 1
        if used.thing == ZERON:
            return strength * ZERON_STRENGTH if self.game.state.room in DRAGON_ROOMS else 1
        return strength + used.damage

    def run_away(self):
        game, state = self.game, self.game.state
        state.party.fight = NO_FIGHT
        state.room = state.previous_room
        game.tell(texts.WE_ESCAPED)

    # ---- the questions of a round ---------------------------------------------------------------

    def choose_weapon(self):
        """Position of the weapon in `GameData.weapons`, None to run away."""
        game = self.game
        weapons = game.data.weapons
        carried = [things.is_at(game, weapon.thing, Place.CARRIED) for weapon in weapons]
        game.tell(texts.WHICH_WEAPON)
        names = "".join(game.data.things[weapon.thing].name + ", " for weapon, has in zip(weapons, carried) if has)
        game.say(names + game.data.texts[texts.HANDS_OR_FLEE])
        line = game.ask(Question.WEAPON)
        if line.lower().startswith(FLIGHT_WORD):
            return None
        game.parser.add_answer(line, game.state.room)
        sentence = game.sentence
        if Noun.HAND in (sentence.noun, sentence.noun2):
            return BARE_HANDS
        named = [game.data.nouns[noun] for noun in (sentence.noun, sentence.noun2)]
        for position, weapon in enumerate(weapons):
            if (False, weapon.thing) in named:
                if carried[position]:
                    return position
                game.tell(texts.THINK_I_AM_STUPID)
                break
        return BARE_HANDS

    def choose_spell(self):
        """The special word of the spell, 0 for none, UNKNOWN."""
        game = self.game
        known = [spell for bit, spell in enumerate(SPELL_LIST) if knows(game, bit)]
        game.tell(texts.WHICH_SPELL)
        offered = "".join(game.data.texts[number] + " " for number in known) + game.data.texts[texts.NO_SPELL]
        if known:
            offered = grammar.before_last_comma(offered, game.data.texts[texts.OR])
        game.say(offered)
        game.parser.add_answer(game.ask(Question.SPELL), game.state.room)
        spell = game.sentence.special_word
        if spell not in SPELL_BITS:
            return 0
        return spell if knows(game, SPELL_BITS[spell]) else UNKNOWN

    # ---- blows and spells -----------------------------------------------------------------------

    def monster_strikes(self, target, roll, damage):
        game, party = self.game, self.game.state.party
        verb = game.data.texts[ATTACK_VERBS.get(self.number, texts.STRIKES)]
        article, name = self.name_with(grammar.definite_capital)
        if roll < self.to_hit:
            return game.tell(texts.MONSTER_MISSES, article, name, verb)
        smirga = target == Hero.SMIRGA
        hero = game.data.persons[Person.SMIRGA if smirga else Person.ASZHANTI].name
        if damage:
            game.tell(texts.MONSTER_WOUNDS, article, name, verb, hero, damage)
        else:
            game.tell(texts.ARMOUR_PROTECTS, article, name, verb, hero)
        wound(game, damage, target)
        if self.number in INFECTIONS:
            party.infection |= INFECTIONS[self.number][0 if smirga else 1]

    def smirga_strikes(self, roll, damage):
        if roll >= self.person.to_be_hit:
            self.game.tell(texts.SMIRGA_HITS, *self.name_with(grammar.definite_accusative), damage)
            self.hp -= damage
        else:
            self.game.tell(texts.SMIRGA_MISSES, *self.name_with(grammar.definite_accusative))

    def cast(self, spell, power, roll):
        game, party = self.game, self.game.state.party
        if not spell:
            return game.tell(texts.STAYS_SILENT)
        if self.hp <= 0:
            return game.tell(texts.SPELL_HAS_NO_EFFECT)
        party.spell_practice += 1
        if roll <= FAILED_SPELL_ROLL:
            return game.tell(texts.SPELL_HAS_NO_EFFECT)
        if spell == LIFT:
            self.cast_lift(power)
        elif spell == FIRE:
            self.cast_fire(power)
        elif spell == KUBL:
            power += party.magic_level
            self.hp -= power
            article = grammar.definite_accusative(game, self.person.gender) if self.now.hostile else ""
            game.tell(texts.KUBL_WOUNDS, article, self.person.name, power)
        elif spell in (UNSI, TOPA):
            said = texts.UNSI_CONFUSES if spell == UNSI else texts.TOPA_CONFUSES
            game.tell(said, *self.name_with(grammar.definite))
        else:
            game.tell(texts.MUMBLES_NONSENSE)

    def cast_lift(self, power):
        """Shaking the monster: now and then Smirga gets an extra blow."""
        game = self.game
        opening = game.data.texts[texts.CASTS_A_SPELL_AND]
        if self.number == Person.TUATARA:
            return game.say(opening + game.data.texts[texts.TUATARA_UNIMPRESSED])
        gender = self.person.gender
        pronouns = {grammar.MASCULINE: (texts.PRONOUN_ER, texts.PRONOUN_IHN),
                    grammar.NEUTER: (texts.PRONOUN_ES, texts.PRONOUN_ES)}
        he, him = (game.data.texts[number]
                   for number in pronouns.get(gender, (texts.PRONOUN_SIE, texts.PRONOUN_SIE)))
        dative = game.data.texts[{grammar.FEMININE: texts.ARTICLE_DER, grammar.PLURAL: texts.ARTICLE_DEN}.get(
            gender, texts.ARTICLE_DEM)]
        alone, with_blow = CONFUSIONS.get(self.number, HAIR_RAISING)
        if power > 2:
            game.say(opening + game.fill(alone, dative, self.person.name, he))
        else:
            game.say(opening + game.fill(with_blow, dative, self.person.name, he, him, power))
            self.hp -= power

    def cast_fire(self, power):
        """A small flame, which only helps against the ogre."""
        game = self.game
        if self.number == Person.OGER and power >= 3:
            self.hp -= 1
            game.say(game.data.texts[texts.CASTS_A_SPELL_AND] + game.data.texts[texts.FLAME_DAZZLES_OGRE])
        else:
            game.tell(texts.SMALL_FLAME)

    # ---- the end of a round ---------------------------------------------------------------------

    def dragon_rages(self):
        game, state = self.game, self.game.state
        if state.room == Room.DIE_SCHATZKAMMER_DES_DRACHEN and game.d20() > 11:
            game.tell(texts.DRAGON_ROARS)
        if state.room == Room.IM_DRACHENHORT:
            if game.d20() > 11:
                game.tell(texts.LINDWURM_BREATHES_FIRE)
                wound(game, 1, Hero.BOTH)
            state.quests.lindwurm_hp = self.hp

    def grow_back(self):
        """The dragons need more than one deadly blow."""
        game, quests = self.game, self.game.state.quests
        if self.number == Person.LINDWURM:
            quests.lindwurm_hits += 1
            if quests.lindwurm_hits < LINDWURM_HEADS:
                if quests.lindwurm_hits % 2 == 0:
                    game.tell(texts.LINDWURM_HEAD_FALLS)
                self.hp = self.now.hp
        elif self.number == Person.TATZELWURM:
            quests.tatzelwurm_hits += 1
            if quests.tatzelwurm_hits < TATZELWURM_HITS:
                self.hp = self.now.hp

    def victory(self):
        """Experience, gold and what the monster carried."""
        game, state, party = self.game, self.game.state, self.game.state.party
        party.strength_aszhanti += 1
        party.strength_smirga += game.data.foes[self.number].experience
        party.hp_max_1 += 1
        party.hp_max_2 += 1
        self.death_of_the_monster()
        if self.now.gold > 0:
            party.gerfs += self.now.gold
            finder = game.data.persons[Person.SMIRGA if game.d6() > 3 else Person.ASZHANTI].name
            game.tell(texts.FINDS_GERFS, finder, self.now.gold)
            self.now.gold = 0
        carrier = Place.IN_HANDS_OF + self.number
        dropped = [number for number in range(len(game.data.things)) if things.is_at(game, number, carrier)]
        for number in dropped:
            things.move(game, number, state.room, carrier)
        if dropped:
            game.tell(texts.SOMETHING_DROPS)
        party.fight = NO_FIGHT

    def death_of_the_monster(self):
        game, state, number = self.game, self.game.state, self.number
        if number == Person.TUATARA:
            state.quests.village_state = 4
            self.now.room = Place.OFFSTAGE
            game.tell(texts.TUATARA_DIES)
        elif number == Person.TATZELWURM:
            self.bury_tatzelwurm()
        elif number == Person.LINDWURM:
            game.tell(texts.LINDWURM_SLAIN)         # the last page of the story
            raise GameOver
        elif number in (Person.WERWOLF, Person.SLIME):
            game.tell(texts.WEREWOLF_DIES if number == Person.WERWOLF else texts.SLIME_DIES)
            self.now.room = Place.OFFSTAGE
        else:
            if number == Person.HOEHLENTROLL:
                state.quests.troll_slain = 1
            game.tell(texts.MONSTER_DEFEATED, *self.name_with(grammar.definite))

    def bury_tatzelwurm(self):
        """The first dragon brings down its cave; we get away into the passage."""
        state = self.game.state
        self.game.tell(texts.TATZELWURM_SLAIN)
        state.room = Room.IN_DER_HOEHLE_103
        state.rooms[Room.IN_DER_HOEHLE_103].ways[0] = BURIED_PASSAGE
        state.rooms[Room.IN_DER_HOEHLE_103].gold = HOARD           # what is left of the treasure
        state.quests.tatzelwurm_slain = 1


