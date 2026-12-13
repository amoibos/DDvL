"""Numbers of the words and rooms of the original. A missing number means its meaning is not proven
yet; it then appears as a number in the code.
"""


class Verb:
    """Verbs."""

    SCHAUEN = 0x01
    LEGEN = 0x02
    ZERBRECHEN = 0x03
    NEHMEN = 0x04
    OEFFNEN = 0x05
    SCHLIESSEN = 0x06
    GEHEN = 0x07
    MACHEN = 0x08
    GEBEN = 0x09
    WERFEN = 0x0a
    AUFSCHLIESSEN = 0x0b
    ABSCHLIESSEN = 0x0c
    VERLASSEN = 0x0d
    HELFEN = 0x0e
    ESSEN = 0x0f
    WARTEN = 0x10
    BEWEGEN = 0x11
    FOLGEN = 0x12
    TASTEN = 0x13
    INVENTAR = 0x14
    SETZEN = 0x15
    STEHEN = 0x16
    STATUS = 0x17
    PUMPEN = 0x19
    BRINGEN = 0x1a
    AUSGAENGE = 0x1d
    RUFEN = 0x1e
    TAUSCHEN = 0x1f
    BINDEN = 0x21
    FESTBINDEN = 0x22
    LOSBINDEN = 0x23
    KAEMPFEN = 0x24
    GREIFEN = 0x25
    HEBEN = 0x27
    DRUECKEN = 0x28
    GRABEN = 0x2a
    SPIELEN = 0x2b
    DREHEN = 0x2c
    EINSCHLAGEN = 0x2d
    SCHLAGEN = 0x2e
    KLETTERN = 0x2f
    FRAGEN = 0x32
    FUELLEN = 0x34
    TRINKEN = 0x35
    ZAUBERLISTE = 0x36
    LEEREN = 0x37
    SUCHEN = 0x38
    VERSTECKEN = 0x39
    SPRINGEN = 0x3a
    GRAFIK = 0x3b
    BEENDEN = 0x3d
    KUESSEN = 0x3e
    SPRECHEN = 0x3f
    GRUESSEN = 0x40
    SCHLAFEN = 0x41
    BITTEN = 0x43
    DRUCKER = 0x44
    LOESCHEN = 0x45
    SCHALTEN = 0x46
    KRIECHEN = 0x47
    TASTE_BELEGEN = 0x48
    KNUFFEN = 0x49
    KLOPFEN = 0x4a
    ZIEHEN = 0x4c
    BIETEN = 0x50
    BEZAHLEN = 0x51
    BESTELLEN = 0x55
    ZEIGEN = 0x56
    KAUFEN = 0x57
    ANZIEHEN = 0x59
    RIECHEN = 0x5b
    HORCHEN = 0x5c
    SCHWIMMEN = 0x5d
    BILD = 0x5e
    BENUTZEN = 0x62
    SPEICHERN = 0x63
    LADEN = 0x64
    AUSZIEHEN = 0x65
    ANNEHMEN = 0x66
    STIMMEN = 0x67
    NOCHMAL = 0x6a
    VORSPANN = 0x6b
    TEXTLAENGE = 0x6c
    TRETEN = 0x6d
    VERKAUFEN = 0x6e
    LESEN = 0x70
    KRATZEN = 0x73
    BEGRUESSEN = 0x72
    FARBE = 0x75
    ZEIT = 0x76
    MORDEN = 0x77
    ZAUBERN = 0x78
    ENTSCHULDIGEN = 0x79
    ARBEITEN = 0x7a


class Noun:
    """Nouns: names of things and characters."""

    TUERE = 0x02
    HAND = 0x04
    BODEN = 0x05
    WASSER = 0x06
    TREPPE = 0x07
    FENSTER = 0x09
    PALISADE = 0x0a
    TISCH = 0x0b
    BAUM = 0x0c
    LATTENVERSCHLAG = 0x0d
    SCHILD = 0x0e
    BRUNNEN = 0x10
    WEG = 0x11
    DORF = 0x12
    HYLLOK = 0x15
    HUHN = 0x16
    ALLES = 0x17
    ES = 0x18
    ASZHANTI = 0x19
    SMIRGA = 0x1a
    BOTH = 0x1b
    KAFFEE = 0x1b
    RUECKEN = 0x1c
    REAGENZIEN = 0x1d
    AGIMA = 0x1e
    HAR = 0x1f
    SKLAR = 0x20
    PHIRA = 0x21
    FOROLL = 0x22
    MYGRA = 0x23
    SCHMIEDE = 0x24
    EIMER = 0x25
    KETTE = 0x26
    KRAEUTER = 0x29
    GELD = 0x2b
    BLAETTER = 0x2c
    KOECHER = 0x2d
    FELDFLASCHE = 0x2e
    STUHL = 0x30
    MAUER = 0x31
    SYMBOL = 0x35
    HAUS = 0x36
    WAND = 0x37
    GRAS = 0x39
    DURCHGANG = 0x3a
    KOMMODE = 0x3c
    LICHT = 0x44
    HOLZ = 0x45
    ANBAU = 0x47
    WIESE = 0x4b
    HUEGEL = 0x4c
    BILD = 0x4e
    BERGE = 0x50
    TAL = 0x51
    FLUSS = 0x52
    MAGIE = 0x5a
    ZAUBER = 0x5b
    FORELLE_94 = 0x5e
    ERNTE = 0x60
    BAUER = 0x63
    FELD = 0x64
    KORNFELD = 0x65
    WOLKE = 0x66
    FELSEN = 0x67
    DRACHENBLUT = 0x68
    SEIL_108 = 0x6c
    STEIN = 0x6d
    SCHLAFZIMMER = 0x6f
    SPEISEKAMMER = 0x70
    EIS = 0x71
    REGAL = 0x72
    SPIEGEL = 0x73
    SCHRANK = 0x74
    BUCH = 0x75
    PAPIER = 0x76
    BETT = 0x77
    SCHUBLADE = 0x78
    DRACHE = 0x7c
    BRUECKE = 0x7e
    TROLL = 0x7f
    WESEN = 0x80
    ZUHAUSE = 0x81
    SCHATTEN = 0x82
    DECKE = 0x83
    BRUECKENTROLL = 0x86
    STEINKREUZ = 0x87
    WALD = 0x88
    SEE = 0x89
    NETZ = 0x8a
    SERPENTINE = 0x8c
    KNEIPE = 0x8d
    FISCHER = 0x90
    MANN = 0x91
    TUATARA = 0x92
    PHADRAIG = 0x93
    ABZUG = 0x94
    AUFTRAG = 0x95
    BOOT = 0x96
    RUDER = 0x98
    BEET = 0x99
    HEILKRAUT = 0x9a
    ZAUN = 0x9c
    RINDE = 0x9d
    AUGE = 0xa0
    ABHANG = 0xa1
    BIER = 0xa3
    EBENE = 0xa4
    TIEFE = 0xa5
    SCARBLOOM = 0xa8
    HAENDLER = 0xa9
    TIEGEL = 0xaa
    FLASCHE = 0xac
    SAECKCHEN_REIS = 0xaf
    TRANK = 0xb0
    WAECHTER = 0xb3
    BETTLER = 0xb7
    PALAST = 0xb8
    MAGIERGILDE = 0xb9
    FRAU = 0xba
    PRIESTER = 0xc0
    TAVERNE = 0xbb
    YAROM = 0xa7
    GULTIBA = 0xbc
    LADEN = 0xbd
    NICHIDOR = 0xc2
    SKEEVE = 0xc7
    CAPE = 0xc9
    SABRINA = 0xca
    SPRUCHROLLE = 0xcb
    KLEIDER = 0xcc
    SCARABAEUS = 0xce
    KRAFTWURZEL = 0xcf
    LABORATORIUM = 0xd1
    SIEGEL = 0xd7
    PFUETZE = 0xd8
    INSEKTEN = 0xd9
    SAND = 0xdb
    SUMPF = 0xdc
    FLUESSIGKEIT = 0xde
    AUDIENZ = 0xe1
    HOEHLE = 0xe5
    INNERE = 0xe8
    AGITOR = 0xe9
    KUH = 0xea
    LINDWURM = 0xed
    TATZELWURM = 0xee
    BURGRUINE = 0xef
    SCHUPPEN = 0xf1
    MONDSCHEINKRAUT = 0xf5
    PFEILE = 0xf8
    STROH = 0xfa
    HOEHLENTROLL = 0xfc
    WILDSCHWEIN = 0x101
    SALAMI = 0x106
    ABEND = 0x10b
    MAGIER = 0x10c
    SEIL_269 = 0x10d
    ELTERN = 0x10e
    VATER = 0x10f
    MUTTER = 0x110
    FORELLE_274 = 0x112
    ZIMMER = 0x114
    KAFFEEKANNE = 0x115
    HIMMEL = 0x118
    RUNDE = 0x11b
    UFER = 0x11e
    KETTENHEMD = 0x34
    BROT = 0x3e
    EI = 0x3f
    SPINNE = 0x46
    DOLCH = 0x55
    SCHWERT = 0x56
    SCHINKEN = 0x5f
    BLUME = 0x79
    OERLI = 0x8e
    HARPUNE = 0x97
    MOOS = 0x9e
    HALLO = 0x9f
    GRILLE = 0xa6
    AXT = 0xab
    GIN = 0xae
    DEGEN = 0xb1
    RAPIER = 0xb2
    STOFF = 0xbe
    ECHSENPANZER = 0xc4
    TROETE = 0xd5
    FLATTLER = 0xd6
    ZERON = 0xe3
    POTIDAN = 0xf3
    SKELETT = 0xf4
    LEDERWAMS = 0x108
    BERTA = 0x11c
    SCHLUESSEL = 0x01
    FACKEL = 0x08
    TELLER = 0xb4
    KRUG = 0xb5
    SCHUESSEL = 0xb6
    PREIS = 0x59
    ZIEGE = 0x85
    RUESTUNG = 0x42
    WAREN = 0xad
    UNTERRICHT = 0xc3
    LOHN = 0xd2
    KOENIG = 0xe2
    BERUF = 0xf6
    HEILUNG = 0xf7
    UNTERKUNFT = 0x11a
    WAFFEN = 0x11d
    LAAS = 0x11f
    DICKICHT = 0x8b
    GRUBE = 0xe4
    LICHTER = 0xeb
    KNOCHEN = 0xec
    SCHWANZ = 0xf2
    SCHNEE = 0x54
    MISTHAUFEN = 0x6a
    SCHEUNENTOR = 0x6b
    HUND = 0x111
    FEUERSTELLE = 0x03
    BETTZEUG = 0x40
    KAMIN = 0x5c
    KISSEN = 0x7b
    ZIMMERDECKE = 0x84
    RAUCH = 0x9b
    TEPPICH = 0xc5
    SOFA = 0xc8
    SKEEVES_BELONGINGS = 0xcd
    AUSGANG = 0xd0
    SCHLAMMWESEN = 0xd4
    GERAEUSCHE = 0xda
    KESSEL = 0xdd
    PENTAGRAMM = 0xdf
    KERZEN = 0xe0
    KEULE = 0xf9
    ASCHE = 0xfb
    PFLASTER = 0x0f
    AMBOSS = 0x27
    GLASKOLBEN = 0x28
    KOERBE = 0x2a
    DAECHER = 0x2f
    PFOSTEN = 0x32
    FELLE = 0x33
    SPUELE = 0x38
    FACHWERK = 0x3d
    LATSCHEN = 0x43
    EISEN = 0x48
    HAMMER = 0x4a
    VOGEL = 0x4f
    GARDINE = 0x5d
    SCHEMEL = 0x6e
    TREKSIS = 0x100
    KRIEGER = 0x10a
    TRESEN = 0x8f
    TEMPEL = 0xbf
    ALTAR = 0xc1
    KLEBER = 0xd3


class Particle:
    """Prepositions and filler words."""

    AUF = 0x01
    ZU = 0x02
    IN = 0x03
    AUS = 0x04
    AB = 0x05
    AUSSER = 0x07
    DURCH = 0x08
    SICH = 0x09
    AN = 0x0d
    LOS = 0x0e
    EIN = 0x10
    UM = 0x11
    LEER = 0x12
    MIT = 0x13
    UNTER = 0x14
    UEBER = 0x15
    NACH = 0x16
    HINTER = 0x17
    ZURUECK = 0x1a
    FEST = 0x1c
    TAG = 0x1d
    NACHT = 0x1e
    KURZ = 0x1f
    LANG = 0x20
    MITTAG = 0x21
    ZUSAMMEN = 0x23
    MEHR = 0x22
    WACH = 0x19


class Direction:
    """Directions."""

    NORD = 0x01
    NORDOST = 0x02
    OST = 0x03
    SUEDOST = 0x04
    SUED = 0x05
    SUEDWEST = 0x06
    WEST = 0x07
    NORDWEST = 0x08
    HOCH = 0x09
    RUNTER = 0x0a


class Room:
    """Rooms: the titles of the status line."""

    ASZHANTIS_ELTERNHAUS = 0x01
    SMIRGAS_ELTERNHAUS = 0x02
    SCHMIEDE = 0x03
    BEIM_SCHARLATAN = 0x04
    HUEHNERSTALL = 0x05
    ASZHANTIS_ZIMMER = 0x06
    SMIRGAS_ZIMMER = 0x07
    SPEISEKAMMER = 0x08
    IM_BRUNNEN = 0x09
    VOR_HYLLOK = 0x0a
    DAS_HUEGELLAND_11 = 0x0b
    DAS_HUEGELLAND_12 = 0x0c
    DAS_HUEGELLAND_13 = 0x0d
    AUF_DEM_KIESWEG_14 = 0x0e
    DAS_HUEGELLAND_15 = 0x0f
    DAS_HUEGELLAND_16 = 0x10
    AN_EINEM_FLUSS_17 = 0x11
    AN_EINEM_FLUSS_18 = 0x12
    AUF_EINEM_FELDWEG_19 = 0x13
    AUF_EINEM_FELDWEG_20 = 0x14
    VOR_DEM_BAUERNHOF = 0x15
    AUF_DEM_KIESWEG_22 = 0x16
    DAS_HUEGELLAND_23 = 0x17
    AUF_DEM_KIESWEG_24 = 0x18
    VOR_DER_BRUECKE = 0x19
    UNTER_EINER_BAUMGRUPPE = 0x1a
    IN_POTIDANS_HUETTE = 0x1b
    DAS_TAL_DES_MONDSCHEINKRAUTS = 0x1c
    AN_EINER_GABELUNG = 0x1d
    AUF_EINEM_KIESWEG_30 = 0x1e
    AUF_DEM_WEG_INS_TAL = 0x1f
    IN_EINEM_FISCHERDORF = 0x20
    AM_SEEUFER_33 = 0x21
    AM_SEEUFER_34 = 0x22
    IN_DER_KNEIPE = 0x23
    IN_EINEM_BOOTSSCHUPPEN = 0x24
    AUF_DEM_SEE_37 = 0x25
    AUF_DEM_SEE_38 = 0x26
    AUF_DEM_SEE_39 = 0x27
    AUF_EINEM_KIESWEG_40 = 0x28
    AUF_EINEM_KIESWEG_41 = 0x29
    AUF_EINER_EBENE_42 = 0x2a
    AUF_EINER_EBENE_43 = 0x2b
    AUF_EINER_EBENE_44 = 0x2c
    VOR_DEN_STADTTOREN = 0x2d
    AUF_EINER_EBENE_46 = 0x2e
    VOR_EINEM_GEBIRGE = 0x2f
    VOR_EINER_HUETTE = 0x30
    IM_WALD_50 = 0x32
    IM_WALD_51 = 0x33
    IM_WALD_52 = 0x34
    IM_WALD_53 = 0x35
    IM_WALD_54 = 0x36
    IM_WALD_55 = 0x37
    IM_WALD_56 = 0x38
    IM_WALD_57 = 0x39
    IM_GARTEN = 0x3c
    BEI_SKEEVE_61 = 0x3d
    BEI_SKEEVE_62 = 0x3e
    BEI_SKEEVE_63 = 0x3f
    VOR_EINER_HOEHLE_64 = 0x40
    IN_DER_HOEHLE_65 = 0x41
    AUF_DEM_DORFPLATZ = 0x43
    YAROMS_LAGER = 0x44
    GULTIBAS_LAGER = 0x45
    SCARBLOOM_70 = 0x46
    SCARBLOOM_71 = 0x47
    SCARBLOOM_INN = 0x48
    SCARBLOOM_73 = 0x49
    SCARBLOOM_74 = 0x4a
    GULTIBAS_LADEN = 0x4b
    SCARBLOOM_76 = 0x4c
    SCARBLOOM_77 = 0x4d
    DIE_MAGIERGILDE = 0x4e
    SCARBLOOM_79 = 0x4f
    SCARBLOOM_80 = 0x50
    VOR_DEM_PALAST = 0x51
    RELIEH_TEMPEL = 0x52
    SCARBLOOM_83 = 0x53
    SCARBLOOM_84 = 0x54
    SCARBLOOM_85 = 0x55
    IN_DER_SCHMIEDE = 0x56
    SACKGASSE = 0x57
    GULTIBAS_WOHNUNG = 0x58
    HEXENHAUS = 0x5a
    MARSCHLAND = 0x5b
    IM_SUMPF_92 = 0x5c
    IM_SUMPF_93 = 0x5d
    IM_SUMPF_94 = 0x5e
    IM_SUMPF_95 = 0x5f
    IM_SUMPF_96 = 0x60
    VOR_DEM_HEXENHAUS = 0x61
    IM_HEXENHAUS = 0x62
    AUF_EINEM_PLATEAU = 0x64
    VOR_EINER_HOEHLE_101 = 0x65
    IN_DER_HOEHLE_102 = 0x66
    IN_DER_HOEHLE_103 = 0x67
    DIE_SCHATZKAMMER_DES_DRACHEN = 0x68
    EINE_WEITE_EBENE = 0x69
    FELSKLIPPE_106 = 0x6a
    FELSKLIPPE_107 = 0x6b
    BURGRUINE = 0x6c
    IM_DRACHENHORT = 0x6d


class Actor:
    """Fields of an entry of the character table."""

    SIZE = 0x20
    HP = 0x00
    GOLD = 0x03
    HOSTILE = 0x04
    GENDER = 0x05
    ROOM = 0x06
    NAME = 0x08
    ROUTE = 0x0c


class Thing:
    """Fields of an entry of the object table (48 bytes)."""

    KIND = 0x00
    STATE = 0x01
    GENDER = 0x02
    HOLDER = 0x04
    NAME = 0x06


class Place:
    """Where things and characters can be, apart from the rooms."""

    CARRIED = 0x96          # by the heroes
    LOST = 0x3e7            # gone for good
    OFFSTAGE = 0x12b        # out of play
    IN_HANDS_OF = 0xc8      # plus the number of the character
    YAROMS_STOCK = 0x44     # what the merchants have to sell
    GULTIBAS_STOCK = 0x45


class Person:
    """Characters: number in the character table."""

    GOBLIN = 0x00
    HAR = 0x01
    ZOMBIE = 0x02
    SKLAR = 0x03
    PHIRA = 0x04
    AGIMA = 0x05
    ASZHANTI = 0x06
    SMIRGA = 0x07
    FOROLL = 0x08
    MYGRA = 0x09
    BAUER = 0x0a
    BRUECKENTROLL = 0x0b
    TUATARA = 0x0c
    PHADRAIG = 0x0d
    OGER = 0x0e
    YAROM = 0x0f
    BETTLER = 0x10
    GULTIBA = 0x11
    NICHIDOR = 0x12
    SKEEVE = 0x13
    SABRINA = 0x14
    LINDWURM = 0x15
    TATZELWURM = 0x16
    POTIDAN = 0x17
    SKELETT = 0x18
    HOEHLENTROLL = 0x19
    WERWOLF = 0x1a
    ORK = 0x1b
    SLIME = 0x1c
    TREKSIS = 0x1d
    WILDSCHWEIN = 0x1e
    KOBOLD = 0x1f
    BANDIT = 0x20
    GOLEM = 0x21
    DAEMON = 0x22
    HARPYIE = 0x23
    RAUBFLIEGE = 0x24
    OERLI = 0x25
    BERTA = 0x26


class Item:
    """Number of an object in the object table (not the number of its word)."""

    WASSER = 0x03
    KAFFEE = 0x67
    DRACHENBLUT = 0x23
    NETZ = 0x7b
    RUDER = 0x86
    SAECKCHEN_REIS = 0x9b
    TRANK = 0x9c
    SPRUCHROLLE = 0xb3
    SCARABAEUS = 0xb6
    AUDIENZ = 0xc9


class ThingKind:
    """Thing.KIND"""

    CONTAINER = 0x09
    CREATURE = 0x0b
    FURNITURE = 0x0d
    LANDSCAPE = 0x0f
    FIXTURE = 0x11
    ABSTRACT = 0x13


class ThingState:
    """Thing.STATE"""

    VALUABLE = 0x16
    UNLISTED = 0x18
    BURNING = 0x1a
    BROKEN = 0x1d
    HIDDEN = 0x1e
    TAME = 0x1f


class Hero:
    """State.HERO: who acts."""

    ASZHANTI = 0x19
    SMIRGA = 0x1a
    BOTH = 0x1b
