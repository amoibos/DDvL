"""A thunderstorm comes up: thunder, then rain."""
from . import texts
from .ids import Person, Room

RAIN = 6                        # weather stage at which it starts to rain
RAINED_ON_FARMER = 2            # farmer state after the rain
THUNDER = {2: texts.DISTANT_THUNDER, 3: texts.THUNDER_APPROACHES}


def worsen(game):
    clock = game.state.clock
    clock.weather_stage += 1
    if clock.weather_stage == RAIN:
        clock.weather_stage = 0
        game.state.quests.farmer_state = RAINED_ON_FARMER
        game.state.persons[Person.BAUER].room = Room.VOR_DEM_BAUERNHOF       # the farmer goes home
        on_field = game.state.room == Room.AUF_EINEM_FELDWEG_20
        game.tell(texts.RAIN_ON_THE_FIELD if on_field else texts.SUDDEN_THUNDERSTORM)
    elif clock.weather_stage > 1:
        game.tell(THUNDER.get(clock.weather_stage, texts.SKY_IS_BLACK))
