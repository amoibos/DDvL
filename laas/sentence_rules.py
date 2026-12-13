"""Rewrites what was said into what is meant: "mache ... auf" is "öffne", "stimme zu" answers yes.
Applied after every word of a sentence.
"""
from .ids import Noun, Particle, Room, Verb

YES = 1
GREETED_SPECIAL_WORD = 8        # special word of a sentence turned into a greeting

# verb -> ((particle, meant verb), ...): the particle is used up. The first rule that fits either of
# the two particles counts.
CLOSE = ((Particle.AUF, Verb.AUFSCHLIESSEN),), ((Particle.ZU, Verb.ABSCHLIESSEN), (Particle.AB, Verb.ABSCHLIESSEN))
MAKE = ((Particle.AUF, Verb.OEFFNEN), (Particle.ZU, Verb.SCHLIESSEN), (Particle.AUS, Verb.LOESCHEN),
        (Particle.AB, Verb.LOSBINDEN))


def particle_verb(sentence, rules):
    """Applies the first rule fitting the first particle, else the second one."""
    meant = dict(rules)
    for name in ("particle", "particle2"):
        particle = getattr(sentence, name)
        if particle in meant:
            sentence.verb = meant[particle]
            setattr(sentence, name, 0)
            return True
    return False


def has(sentence, *particles):
    return sentence.particle in particles or sentence.particle2 in particles


def drop_noun(sentence, noun):
    """Removes a noun that only belongs to the verb; the following ones move up."""
    if sentence.noun == noun:
        sentence.noun, sentence.noun2 = sentence.noun2, sentence.noun3
    elif sentence.noun2 == noun:
        sentence.noun2 = sentence.noun3


def pull(sentence):
    for name in ("particle", "particle2"):
        if getattr(sentence, name) == Particle.AUF:
            setattr(sentence, name, 0)
            sentence.verb = Verb.OEFFNEN
    # "ziehe den Mantel an": the particle follows the noun
    for name in ("particle", "particle2"):
        if (getattr(sentence, name) in (Particle.AN, Particle.UEBER)
                and 0 < sentence.noun_position < getattr(sentence, name + "_position")):
            setattr(sentence, name, 0)
            sentence.verb = Verb.ANZIEHEN
    if has(sentence, Particle.AUS):
        sentence.verb, sentence.particle, sentence.particle2 = Verb.AUSZIEHEN, 0, 0


def close(sentence):
    unlock, lock = CLOSE
    if not particle_verb(sentence, unlock):
        particle_verb(sentence, lock)


def make(sentence):
    for name in ("particle", "particle2"):
        particle = getattr(sentence, name)
        if particle in dict(MAKE):
            sentence.verb = dict(MAKE)[particle]
            setattr(sentence, name, 0)
        elif particle == Particle.IN:
            sentence.verb = Verb.FUELLEN
        elif particle == Particle.LEER:
            sentence.verb = Verb.LEEREN
            setattr(sentence, name, 0)
        else:
            continue
        return


def switch(sentence):
    for name in ("particle", "particle2"):
        particle = getattr(sentence, name)
        if particle == Particle.EIN:
            sentence.verb = Verb.MACHEN
            setattr(sentence, name, Particle.AN)
        elif particle == Particle.AUS:
            sentence.verb = Verb.LOESCHEN
            setattr(sentence, name, 0)
        else:
            continue
        return


def walk(sentence):
    for name in ("particle", "particle2"):
        particle = getattr(sentence, name)
        if particle == Particle.AUS:
            sentence.verb = Verb.VERLASSEN
        elif particle != Particle.IN:
            continue
        setattr(sentence, name, 0)
        return


def greet(sentence):
    sentence.verb, sentence.special_word = Verb.GRUESSEN, GREETED_SPECIAL_WORD


def take(sentence):
    if has(sentence, Particle.AN):
        sentence.verb = Verb.ANNEHMEN
    # "nimm ... Abend" is a greeting
    if sentence.noun == Noun.ABEND:
        sentence.noun, sentence.noun2 = sentence.noun2, sentence.noun3
        greet(sentence)
    if sentence.noun2 == Noun.ABEND:
        sentence.noun2 = sentence.noun3
        greet(sentence)
    drop_noun(sentence, Noun.WEG)


def apply_rules(sentence, room):
    """The order matters: a rule may produce the verb a later one looks at."""
    s = sentence
    if s.verb == Verb.GEBEN and s.noun2 == Noun.GELD and room == Room.VOR_DEM_PALAST:
        s.verb, s.noun2 = Verb.BEZAHLEN, s.noun3
    if s.verb == Verb.ZIEHEN:
        pull(s)
    if s.verb == Verb.SCHLIESSEN:
        close(s)
    if s.verb == Verb.MACHEN:
        make(s)
    if s.verb == Verb.SCHALTEN:
        switch(s)
    if s.verb == Verb.GEHEN:
        walk(s)
    if s.verb == Verb.BINDEN:
        if not particle_verb(s, ((Particle.AN, Verb.FESTBINDEN), (Particle.FEST, Verb.FESTBINDEN))):
            particle_verb(s, ((Particle.LOS, Verb.LOSBINDEN),))
    if s.verb == Verb.MACHEN:
        particle_verb(s, ((Particle.FEST, Verb.FESTBINDEN),))
    if s.verb == Verb.GREIFEN:
        particle_verb(s, ((Particle.AN, Verb.KAEMPFEN),))
    if s.verb == Verb.HEBEN:
        particle_verb(s, ((Particle.AUF, Verb.NEHMEN),))
    if s.verb == Verb.LEEREN:
        drop_noun(s, Noun.WEG)
    if s.verb in (Verb.GRUESSEN, Verb.FRAGEN) and s.verb2 == Verb.ARBEITEN:
        s.noun3, s.noun2, s.noun, s.verb2 = s.noun2, s.noun, Noun.AUFTRAG, 0
    if s.verb == Verb.NEHMEN:
        take(s)
    if s.verb == Verb.ARBEITEN:
        particle_verb(s, ((Particle.ZUSAMMEN, Verb.HELFEN),))
    if s.verb == Verb.BEGRUESSEN:
        s.verb, s.noun2 = Verb.GRUESSEN, Noun.HALLO
    if s.verb == Verb.LEGEN:
        if has(s, Particle.IN):
            s.verb = Verb.FUELLEN
        for name in ("particle", "particle2"):
            if getattr(s, name) == Particle.AN:
                setattr(s, name, 0)
                s.verb = Verb.ANZIEHEN
    if s.verb == Verb.STIMMEN and particle_verb(s, ((Particle.ZU, Verb.GRUESSEN),)):
        s.answer = YES
    if s.verb == Verb.SCHLAGEN:
        particle_verb(s, ((Particle.EIN, Verb.EINSCHLAGEN),))
        particle_verb(s, ((Particle.AB, Verb.ZERBRECHEN),))
    if s.verb == Verb.SCHAUEN and s.particle == Particle.UM:    # "schaue dich um": just look
        s.word_count, s.particle, s.noun, s.noun2 = 1, 0, 0, 0
    if s.verb == Verb.KLETTERN and s.noun == Noun.TREPPE:
        s.verb = Verb.GEHEN
    if s.verb == Verb.OEFFNEN and has(s, Particle.MIT) and s.noun2:
        s.verb = Verb.AUFSCHLIESSEN
        if s.particle == Particle.MIT:
            s.particle = 0
        else:
            s.particle2 = 0
    if not s.particle and s.particle2:
        s.particle, s.particle2 = s.particle2, 0
