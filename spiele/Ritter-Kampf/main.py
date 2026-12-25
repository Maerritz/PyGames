import asyncio
import math
import random

import pygame


# Hier koennen Kinder Arena, Tempo und Sprungkraft veraendern.
BREITE = 900
ARENA_HOEHE = 560
STEUERUNG_HOEHE = 112
BILDSCHIRM_HOEHE = ARENA_HOEHE + STEUERUNG_HOEHE
BODEN_Y = 470
SPIELER_TEMPO = 310
GLADIATOR_TEMPO = 185
SCHWERKRAFT = 1700
SPRUNG_KRAFT = 650
STAND_HOEHE = 88
DUCK_HOEHE = 56
FALL_DAUER = 0.75

WEISS = (255, 255, 245)
SAND = (220, 178, 104)
STEIN = (164, 125, 83)
DUNKEL = (75, 50, 37)
BLAU = (55, 125, 210)
ROT = (190, 65, 50)
GOLD = (246, 194, 66)

# Die sechs grossen Tasten funktionieren auf Touchscreen und mit der Maus.
TOUCH_TASTEN = [
    ("links", "<", pygame.Rect(10, ARENA_HOEHE + 8, 92, 60)),
    ("rechts", ">", pygame.Rect(112, ARENA_HOEHE + 8, 92, 60)),
    ("springen", "SPRUNG", pygame.Rect(214, ARENA_HOEHE + 8, 112, 60)),
    ("ducken", "DUCKEN", pygame.Rect(336, ARENA_HOEHE + 8, 112, 60)),
    ("angriff", "SCHLAG", pygame.Rect(458, ARENA_HOEHE + 8, 150, 60)),
    ("blocken", "SCHILD", pygame.Rect(618, ARENA_HOEHE + 8, 160, 60)),
]


# Beide Kaempfer haben dieselben Bewegungs- und Trefferwerte.
class Kaempfer:
    def __init__(self, x, farbe, schild_farbe):
        self.rect = pygame.Rect(x, BODEN_Y - STAND_HOEHE, 46, STAND_HOEHE)
        self.farbe = farbe
        self.schild_farbe = schild_farbe
        self.gesicht = 1
        self.tempo_y = 0.0
        self.am_boden = True
        self.duckt = False
        self.blockt = False
        self.block_timer = 0.0
        self.block_blitz = 0.0
        self.angriff_timer = 0.0
        self.angriff_kuehlung = 0.0
        self.angriff_hat_getroffen = False
        self.unverwundbar = 0.0
        self.ki_aktion_timer = random.uniform(0.4, 0.9)
        self.ki_duck_timer = 0.0
        self.ki_reaktion_timer = 0.0

    def angreifen(self):
        if self.angriff_kuehlung <= 0 and not self.blockt:
            self.angriff_timer = 0.28
            self.angriff_kuehlung = 0.52
            self.angriff_hat_getroffen = False


# Ein frischer Kampf stellt Ritter und Gegner wieder an ihre Startplaetze.
def neuer_kampf():
    ritter = Kaempfer(205, BLAU, (65, 145, 225))
    gladiator = Kaempfer(650, ROT, (205, 115, 48))
    gladiator.angriff_kuehlung = 0.8
    return ritter, gladiator


# Der Verlierer steht am Anfang der Animation noch aufrecht in der Arena.
def umfallen_vorbereiten(kaempfer):
    kaempfer.duckt = False
    kaempfer.blockt = False
    kaempfer.rect.height = STAND_HOEHE
    kaempfer.rect.bottom = BODEN_Y
    kaempfer.tempo_y = 0
    kaempfer.angriff_timer = 0


# Ein warmer Farbverlauf gibt Himmel, Stein und Sand mehr Tiefe.
def farbverlauf(flaeche, y_start, y_ende, oben, unten, streifen=5):
    hoehe = max(1, y_ende - y_start)
    for y in range(y_start, y_ende, streifen):
        anteil = (y - y_start) / hoehe
        farbe = tuple(
            int(anfang + (ende - anfang) * anteil)
            for anfang, ende in zip(oben, unten)
        )
        pygame.draw.rect(flaeche, farbe, (0, y, BREITE, min(streifen, y_ende - y)))


# Mehrere Steinschichten, Boegen und Zuschauer bilden das Kolosseum.
def arena_zeichnen(flaeche):
    farbverlauf(flaeche, 0, BODEN_Y, (88, 119, 153), (190, 132, 83), 5)
    pygame.draw.circle(flaeche, (255, 226, 155), (760, 72), 49)
    pygame.draw.circle(flaeche, (255, 241, 194), (760, 72), 34)

    pygame.draw.rect(flaeche, (124, 86, 65), (0, 74, BREITE, 306))
    for reihe in range(7):
        y = 78 + reihe * 42
        versatz = 44 if reihe % 2 else 0
        for x in range(-75 + versatz, BREITE, 88):
            helligkeit = (reihe * 13 + (x // 88) * 7) % 18
            farbe = (155 + helligkeit, 112 + helligkeit // 2, 78 + helligkeit // 3)
            stein = pygame.Rect(x + 2, y + 2, 82, 38)
            pygame.draw.rect(flaeche, farbe, stein, border_radius=3)
            pygame.draw.line(flaeche, (204, 162, 119), stein.topleft, (stein.right - 4, stein.top), 2)
            pygame.draw.line(flaeche, (100, 68, 53), (stein.left, stein.bottom), (stein.right, stein.bottom), 2)

    # Tiefe, helle Innenboegen und Kapitelle lassen die Fenster plastischer wirken.
    for nummer, x in enumerate(range(25, BREITE, 110)):
        mitte_x = x + 42
        pygame.draw.circle(flaeche, (65, 73, 82), (mitte_x, 154), 43)
        pygame.draw.rect(flaeche, (65, 73, 82), (x - 1, 154, 86, 112))
        pygame.draw.circle(flaeche, (103, 116, 121), (mitte_x, 156), 33)
        pygame.draw.rect(flaeche, (103, 116, 121), (x + 9, 156, 66, 101))
        pygame.draw.arc(flaeche, (229, 193, 145), (x - 3, 112, 90, 86), 0, math.pi, 5)
        pygame.draw.rect(flaeche, (222, 187, 142), (x - 5, 250, 94, 13))
        pygame.draw.rect(flaeche, (119, 83, 64), (x + 4, 266, 9, 90))
        pygame.draw.rect(flaeche, (119, 83, 64), (x + 72, 266, 9, 90))
        pygame.draw.rect(flaeche, (211, 176, 132), (x - 1, 352, 86, 12))

        for reihe in range(3):
            for zuschauer in range(5):
                px = x + 13 + zuschauer * 14
                py = 200 + reihe * 18
                farben = [(220, 82, 66), (243, 191, 83), (81, 146, 183), (238, 221, 193)]
                farbe = farben[(nummer + reihe + zuschauer * 2) % len(farben)]
                pygame.draw.circle(flaeche, (70, 53, 48), (px, py + 4), 5)
                pygame.draw.circle(flaeche, farbe, (px, py + 3), 4)
                pygame.draw.rect(flaeche, farbe, (px - 4, py + 7, 8, 8), border_radius=3)

    pygame.draw.rect(flaeche, (110, 75, 57), (0, 365, BREITE, 105))
    for x in range(0, BREITE, 90):
        pygame.draw.rect(flaeche, (181, 139, 99), (x + 3, 373, 84, 84))
        pygame.draw.line(flaeche, (215, 174, 127), (x + 5, 375), (x + 83, 375), 3)
        pygame.draw.line(flaeche, (120, 83, 62), (x + 5, 454), (x + 83, 454), 3)

    for x, farbe in ((84, BLAU), (816, ROT)):
        pygame.draw.line(flaeche, GOLD, (x, 105), (x, 220), 4)
        pygame.draw.polygon(
            flaeche, farbe,
            [(x, 110), (x + 47, 119), (x + 38, 163), (x, 151)],
        )
        pygame.draw.line(flaeche, (255, 224, 164), (x + 6, 116), (x + 37, 124), 2)

    farbverlauf(flaeche, BODEN_Y, ARENA_HOEHE, (218, 174, 103), (165, 111, 63), 4)
    pygame.draw.ellipse(flaeche, (161, 104, 60), (101, 479, 698, 72), 3)
    pygame.draw.ellipse(flaeche, (235, 197, 128), (145, 486, 610, 56), 2)
    pygame.draw.ellipse(flaeche, (192, 140, 81), (293, 494, 314, 38), 2)
    for x in range(14, BREITE, 23):
        for reihe in range(3):
            y = BODEN_Y + 10 + (x * 7 + reihe * 19) % 76
            farbe = (230, 190, 121) if (x + reihe) % 2 else (177, 123, 69)
            pygame.draw.circle(flaeche, farbe, (x, y), 1 + (x + reihe) % 2)
    pygame.draw.line(flaeche, (255, 222, 155), (0, BODEN_Y), (BREITE, BODEN_Y), 4)


# Ein Kaempfer wird aus Ruestung, Helm, Schwert und Schild gezeichnet.
def kaempfer_zeichnen(flaeche, kaempfer, ist_gladiator, fall_fortschritt=0.0, jubel_zeit=0.0):
    if fall_fortschritt > 0:
        bild = pygame.Surface((140, 120), pygame.SRCALPHA)
        vorlage = Kaempfer(47, kaempfer.farbe, kaempfer.schild_farbe)
        vorlage.rect = pygame.Rect(47, 16, 46, STAND_HOEHE)
        vorlage.gesicht = kaempfer.gesicht
        kaempfer_zeichnen(bild, vorlage, ist_gladiator)

        winkel = 90 * fall_fortschritt * kaempfer.gesicht
        gedreht = pygame.transform.rotate(bild, winkel)
        winkel_bogen = math.radians(winkel)
        halbe_hoehe = (
            abs(math.cos(winkel_bogen)) * STAND_HOEHE
            + abs(math.sin(winkel_bogen)) * kaempfer.rect.width
        ) / 2
        zielpunkt = (kaempfer.rect.centerx, round(BODEN_Y - halbe_hoehe))
        flaeche.blit(gedreht, gedreht.get_rect(center=zielpunkt))
        return

    x = kaempfer.rect.x
    y = kaempfer.rect.y
    if jubel_zeit > 0:
        y -= int(abs(math.sin(jubel_zeit * 7)) * 10)
    richtung = kaempfer.gesicht
    jubelt = jubel_zeit > 0
    kopf_y = y + (14 if kaempfer.duckt else 20)
    koerper_y = y + (24 if kaempfer.duckt else 31)
    koerper_hoehe = 22 if kaempfer.duckt else 38
    blinkt = kaempfer.unverwundbar > 0 and int(kaempfer.unverwundbar * 18) % 2 == 0
    koerper_farbe = WEISS if blinkt else kaempfer.farbe
    helm_farbe = (178, 183, 190) if not ist_gladiator else (174, 87, 47)
    schulter_x = x + 32 if richtung > 0 else x - 8
    schild_hoehe = 34 if not kaempfer.duckt else 26
    schild = pygame.Rect(schulter_x, koerper_y + 2, 22, schild_hoehe)
    if kaempfer.blockt:
        schild.y -= 9
        schild.height += 10

    pygame.draw.ellipse(flaeche, (100, 67, 43), (x - 3, kaempfer.rect.bottom - 8, 52, 11))
    if ist_gladiator:
        cape_farbe = (126, 40, 35)
    else:
        cape_farbe = (30, 72, 132)
    ruecken_x = x + 10 if richtung > 0 else x + 36
    cape = [
        (ruecken_x, y + 29),
        (ruecken_x - richtung * 18, y + 48),
        (ruecken_x - richtung * 11, y + 76),
        (ruecken_x + richtung * 8, y + 66),
    ]
    pygame.draw.polygon(flaeche, (64, 42, 39), cape)
    pygame.draw.polygon(flaeche, cape_farbe, [(px + 2, py) for px, py in cape])

    bein_y = y + kaempfer.rect.height - 23
    pygame.draw.rect(flaeche, (78, 70, 63), (x + 6, bein_y, 14, 17), border_radius=4)
    pygame.draw.rect(flaeche, (78, 70, 63), (x + 26, bein_y, 14, 17), border_radius=4)
    pygame.draw.rect(flaeche, helm_farbe, (x + 8, bein_y - 8, 11, 12), border_radius=3)
    pygame.draw.rect(flaeche, helm_farbe, (x + 27, bein_y - 8, 11, 12), border_radius=3)
    pygame.draw.line(flaeche, (224, 214, 194), (x + 10, bein_y - 3), (x + 17, bein_y - 3), 2)
    pygame.draw.line(flaeche, (224, 214, 194), (x + 29, bein_y - 3), (x + 36, bein_y - 3), 2)

    pygame.draw.rect(flaeche, DUNKEL, (x + 6, koerper_y - 2, 34, koerper_hoehe + 4), border_radius=8)
    pygame.draw.rect(flaeche, koerper_farbe, (x + 8, koerper_y, 30, koerper_hoehe), border_radius=7)
    if ist_gladiator:
        pygame.draw.polygon(
            flaeche, (190, 133, 69),
            [(x + 13, koerper_y + 5), (x + 33, koerper_y + 5),
             (x + 30, koerper_y + koerper_hoehe - 5), (x + 16, koerper_y + koerper_hoehe - 5)],
        )
        for scale_y in range(koerper_y + 9, koerper_y + koerper_hoehe - 4, 8):
            pygame.draw.line(flaeche, (116, 72, 46), (x + 16, scale_y), (x + 30, scale_y), 2)
    else:
        pygame.draw.polygon(
            flaeche, (197, 207, 213),
            [(x + 13, koerper_y + 4), (x + 23, koerper_y + 1), (x + 33, koerper_y + 4),
             (x + 30, koerper_y + 23), (x + 23, koerper_y + 29), (x + 16, koerper_y + 23)],
        )
        pygame.draw.line(flaeche, (237, 241, 238), (x + 16, koerper_y + 7), (x + 29, koerper_y + 7), 2)
        pygame.draw.line(flaeche, (110, 125, 137), (x + 23, koerper_y + 8), (x + 23, koerper_y + 25), 2)
    pygame.draw.rect(flaeche, GOLD, (x + 9, koerper_y + koerper_hoehe - 8, 28, 6), border_radius=2)
    pygame.draw.rect(flaeche, (252, 224, 145), (x + 20, koerper_y + koerper_hoehe - 9, 7, 8), border_radius=2)

    pygame.draw.circle(flaeche, (60, 43, 38), (x + 23, kopf_y), 15)
    pygame.draw.circle(flaeche, (235, 190, 150), (x + 23, kopf_y), 13)
    pygame.draw.arc(flaeche, helm_farbe, (x + 7, kopf_y - 17, 32, 30), 0, math.pi, 7)
    pygame.draw.rect(flaeche, helm_farbe, (x + 7, kopf_y - 3, 32, 9), border_radius=3)
    pygame.draw.line(flaeche, (62, 54, 50), (x + 20, kopf_y), (x + 34, kopf_y), 4)
    pygame.draw.circle(flaeche, (255, 235, 187), (x + 31, kopf_y - 1), 2)
    pygame.draw.line(flaeche, (231, 221, 201), (x + 10, kopf_y - 8), (x + 35, kopf_y - 8), 2)

    if ist_gladiator:
        pygame.draw.polygon(
            flaeche, (143, 35, 38),
            [(x + 14, kopf_y - 13), (x + 17, kopf_y - 32),
             (x + 23, kopf_y - 18), (x + 29, kopf_y - 34), (x + 33, kopf_y - 12)],
        )
        pygame.draw.line(flaeche, (245, 124, 69), (x + 17, kopf_y - 16), (x + 18, kopf_y - 29), 2)
    else:
        pygame.draw.polygon(
            flaeche, (68, 153, 222),
            [(x + 13, kopf_y - 13), (x + 17, kopf_y - 30),
             (x + 23, kopf_y - 18), (x + 29, kopf_y - 29), (x + 33, kopf_y - 12)],
        )
        pygame.draw.line(flaeche, (148, 212, 246), (x + 18, kopf_y - 16), (x + 18, kopf_y - 26), 2)

    if jubelt:
        for funke in range(3):
            winkel = jubel_zeit * 6 + funke * math.tau / 3
            funke_x = int(x + 23 + math.cos(winkel) * 25)
            funke_y = int(kopf_y - 7 + math.sin(winkel) * 11)
            pygame.draw.circle(flaeche, GOLD, (funke_x, funke_y), 3)

    schild_spitze = [
        (schild.centerx, schild.top),
        (schild.right, schild.top + 6),
        (schild.right - 2, schild.bottom - 9),
        (schild.centerx, schild.bottom),
        (schild.left + 2, schild.bottom - 9),
        (schild.left, schild.top + 6),
    ]
    pygame.draw.polygon(flaeche, (60, 43, 38), schild_spitze)
    pygame.draw.polygon(
        flaeche, kaempfer.schild_farbe,
        [(schild.centerx, schild.top + 3), (schild.right - 3, schild.top + 7),
         (schild.right - 4, schild.bottom - 10), (schild.centerx, schild.bottom - 3),
         (schild.left + 4, schild.bottom - 10), (schild.left + 3, schild.top + 7)],
    )
    pygame.draw.polygon(flaeche, GOLD, schild_spitze, 2)
    pygame.draw.line(
        flaeche, (250, 230, 175),
        (schild.centerx, schild.top + 8),
        (schild.centerx, schild.bottom - 8), 2,
    )
    pygame.draw.line(flaeche, (250, 230, 175), (schild.centerx - 5, schild.centery), (schild.centerx + 5, schild.centery), 2)

    hand_x = x + (10 if richtung > 0 else 36)
    hand_y = koerper_y + (11 if kaempfer.duckt else (-12 if jubelt else -7))
    if kaempfer.angriff_timer > 0:
        schwert_ende = (hand_x + richtung * 55, hand_y - 4)
    elif jubelt:
        schwert_ende = (hand_x + richtung * 8, hand_y - 42)
    else:
        schwert_ende = (hand_x + richtung * 20, hand_y - 25)
    pygame.draw.line(flaeche, DUNKEL, (hand_x, hand_y), schwert_ende, 6)
    pygame.draw.line(flaeche, (225, 235, 240), (hand_x, hand_y), schwert_ende, 3)
    pygame.draw.line(flaeche, GOLD, (hand_x - 5, hand_y + 3), (hand_x + 5, hand_y - 3), 4)


# Das Schwert trifft nur einmal pro Schwung; ein gehobenes Schild faengt es ab.
def angriff_pruefen(angreifer, ziel):
    if angreifer.angriff_timer <= 0 or angreifer.angriff_hat_getroffen:
        return False

    breite = 54
    hoehe = 20
    y = angreifer.rect.y + (35 if angreifer.duckt else 8)
    if angreifer.gesicht > 0:
        klinge = pygame.Rect(angreifer.rect.right, y, breite, hoehe)
    else:
        klinge = pygame.Rect(angreifer.rect.left - breite, y, breite, hoehe)

    if not klinge.colliderect(ziel.rect):
        return False

    angreifer.angriff_hat_getroffen = True
    if ziel.blockt and ziel.gesicht == -angreifer.gesicht:
        ziel.block_blitz = 0.22
        return False
    if ziel.unverwundbar > 0:
        return False

    ziel.unverwundbar = 0.7
    ziel.rect.x += angreifer.gesicht * 24
    ziel.rect.clamp_ip(pygame.Rect(20, 0, BREITE - 40, ARENA_HOEHE))
    return True


# Das einfache Gegner-Gehirn rueckt naeher, greift an und versucht manchmal zu blocken.
def gladiator_denken(gladiator, ritter, dt):
    abstand = ritter.rect.centerx - gladiator.rect.centerx
    gladiator.gesicht = -1 if abstand < 0 else 1
    entfernung = abs(abstand)
    gladiator.ki_aktion_timer = max(0.0, gladiator.ki_aktion_timer - dt)
    gladiator.ki_duck_timer = max(0.0, gladiator.ki_duck_timer - dt)
    gladiator.ki_reaktion_timer = max(0.0, gladiator.ki_reaktion_timer - dt)
    soll_springen = False

    if ritter.angriff_timer > 0 and entfernung < 120 and gladiator.block_timer <= 0:
        if random.random() < 0.045:
            gladiator.block_timer = 0.24

    if ritter.angriff_timer > 0 and entfernung < 135 and gladiator.am_boden and gladiator.ki_reaktion_timer <= 0:
        gladiator.ki_reaktion_timer = 0.65
        if random.random() < 0.5:
            soll_springen = True
        else:
            gladiator.ki_duck_timer = 0.4
    elif gladiator.ki_aktion_timer <= 0:
        if gladiator.am_boden and entfernung > 110 and random.random() < 0.4:
            soll_springen = True
        elif gladiator.am_boden and entfernung < 145 and random.random() < 0.5:
            gladiator.ki_duck_timer = 0.38
        gladiator.ki_aktion_timer = random.uniform(0.45, 0.9)

    if entfernung > 100:
        gladiator.rect.x += int(gladiator.gesicht * GLADIATOR_TEMPO * dt)
    elif entfernung < 72:
        gladiator.rect.x -= int(gladiator.gesicht * GLADIATOR_TEMPO * 0.45 * dt)

    gladiator.rect.x = max(25, min(BREITE - 71, gladiator.rect.x))
    if entfernung < 128 and gladiator.angriff_kuehlung <= 0 and not gladiator.blockt:
        gladiator.angreifen()
        gladiator.angriff_kuehlung = random.uniform(0.9, 1.3)
    return soll_springen, gladiator.ki_duck_timer > 0 and not gladiator.blockt


# Die Spielschleife haelt Kampf und Eingaben schoen gleichmaessig.
async def main():
    pygame.init()
    scherm = pygame.display.set_mode((BREITE, BILDSCHIRM_HOEHE))
    arena = scherm.subsurface((0, 0, BREITE, ARENA_HOEHE))
    arena_hintergrund = pygame.Surface((BREITE, ARENA_HOEHE))
    arena_zeichnen(arena_hintergrund)
    pygame.display.set_caption("Ritter-Kampf")
    klok = pygame.time.Clock()
    schrift = pygame.font.Font(None, 30)
    grote_schrift = pygame.font.Font(None, 62)

    joystick = None
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()

    ritter, gladiator = neuer_kampf()
    ritter_treffer = 0
    gladiator_treffer = 0
    ergebnis = None
    fall_kaempfer = None
    fall_timer = 0.0
    jubel_kaempfer = None
    jubel_timer = 0.0
    laeuft = True
    sprung_angefragt = False
    angriff_angefragt = False
    maus_taste = None
    touch_taste = None

    while laeuft:
        dt = min(klok.tick(60) / 1000, 0.05)
        for ereignis in pygame.event.get():
            if ereignis.type == pygame.QUIT:
                laeuft = False
            elif ereignis.type == pygame.KEYDOWN:
                if ereignis.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE):
                    sprung_angefragt = True
                if ereignis.key in (pygame.K_LCTRL, pygame.K_RCTRL):
                    angriff_angefragt = True
                if ergebnis is not None and fall_timer >= FALL_DAUER and ereignis.key in (pygame.K_r, pygame.K_RETURN):
                    ritter, gladiator = neuer_kampf()
                    ritter_treffer = gladiator_treffer = 0
                    ergebnis = None
                    fall_kaempfer = None
                    fall_timer = 0.0
                    jubel_kaempfer = None
                    jubel_timer = 0.0
                    sprung_angefragt = False
                    angriff_angefragt = False
            elif ereignis.type == pygame.MOUSEBUTTONDOWN and ereignis.button == 1:
                if ergebnis is not None and fall_timer >= FALL_DAUER:
                    ritter, gladiator = neuer_kampf()
                    ritter_treffer = gladiator_treffer = 0
                    ergebnis = None
                    fall_kaempfer = None
                    fall_timer = 0.0
                    jubel_kaempfer = None
                    jubel_timer = 0.0
                    sprung_angefragt = False
                    angriff_angefragt = False
                    maus_taste = None
                    touch_taste = None
                elif ergebnis is None:
                    maus_taste = next(
                        (name for name, _, knopf in TOUCH_TASTEN if knopf.collidepoint(ereignis.pos)),
                        None,
                    )
                    if maus_taste == "springen":
                        sprung_angefragt = True
                    elif maus_taste == "angriff":
                        angriff_angefragt = True
            elif ereignis.type == pygame.MOUSEBUTTONUP and ereignis.button == 1:
                maus_taste = None
            elif ereignis.type == pygame.FINGERDOWN:
                position = (int(ereignis.x * BREITE), int(ereignis.y * BILDSCHIRM_HOEHE))
                if ergebnis is not None and fall_timer >= FALL_DAUER:
                    ritter, gladiator = neuer_kampf()
                    ritter_treffer = gladiator_treffer = 0
                    ergebnis = None
                    fall_kaempfer = None
                    fall_timer = 0.0
                    jubel_kaempfer = None
                    jubel_timer = 0.0
                    sprung_angefragt = False
                    angriff_angefragt = False
                    maus_taste = None
                    touch_taste = None
                elif ergebnis is None:
                    touch_taste = next(
                        (name for name, _, knopf in TOUCH_TASTEN if knopf.collidepoint(position)),
                        None,
                    )
                    if touch_taste == "springen":
                        sprung_angefragt = True
                    elif touch_taste == "angriff":
                        angriff_angefragt = True
            elif ereignis.type == pygame.FINGERUP:
                touch_taste = None
            elif ereignis.type == pygame.FINGERMOTION:
                position = (int(ereignis.x * BREITE), int(ereignis.y * BILDSCHIRM_HOEHE))
                touch_taste = next(
                    (name for name, _, knopf in TOUCH_TASTEN if knopf.collidepoint(position)),
                    None,
                )

        taste = pygame.key.get_pressed()
        richtung = int(taste[pygame.K_RIGHT] or taste[pygame.K_d] or maus_taste == "rechts" or touch_taste == "rechts")
        richtung -= int(taste[pygame.K_LEFT] or taste[pygame.K_a] or maus_taste == "links" or touch_taste == "links")
        springen = sprung_angefragt or taste[pygame.K_UP] or taste[pygame.K_w] or taste[pygame.K_SPACE]
        ducken = taste[pygame.K_DOWN] or taste[pygame.K_s] or maus_taste == "ducken" or touch_taste == "ducken"
        blocken = (
            taste[pygame.K_LALT] or taste[pygame.K_RALT]
            or maus_taste == "blocken" or touch_taste == "blocken"
        )
        angriff_angefragt = angriff_angefragt or maus_taste == "angriff" or touch_taste == "angriff"

        if joystick is not None:
            if joystick.get_numaxes() > 0:
                achse = joystick.get_axis(0)
                if achse < -0.25:
                    richtung -= 1
                elif achse > 0.25:
                    richtung += 1
            if joystick.get_numhats() > 0:
                hat_x, hat_y = joystick.get_hat(0)
                richtung += hat_x
                springen = springen or hat_y > 0
                ducken = ducken or hat_y < 0
            knopf_anzahl = joystick.get_numbuttons()
            if knopf_anzahl > 0:
                springen = springen or joystick.get_button(0)
            if knopf_anzahl > 1:
                angriff_angefragt = angriff_angefragt or joystick.get_button(1)
            if knopf_anzahl > 2:
                blocken = blocken or joystick.get_button(2)
            if knopf_anzahl > 3:
                ducken = ducken or joystick.get_button(3)

        richtung = max(-1, min(1, richtung))

        if ergebnis is None:
            ritter.gesicht = 1 if gladiator.rect.centerx > ritter.rect.centerx else -1
            gladiator.gesicht = -1 if ritter.rect.centerx < gladiator.rect.centerx else 1

            for kaempfer in (ritter, gladiator):
                kaempfer.angriff_timer = max(0.0, kaempfer.angriff_timer - dt)
                kaempfer.angriff_kuehlung = max(0.0, kaempfer.angriff_kuehlung - dt)
                kaempfer.unverwundbar = max(0.0, kaempfer.unverwundbar - dt)
                kaempfer.block_timer = max(0.0, kaempfer.block_timer - dt)
                kaempfer.block_blitz = max(0.0, kaempfer.block_blitz - dt)

            ritter.blockt = blocken and not ducken
            gladiator.blockt = gladiator.block_timer > 0
            if angriff_angefragt:
                ritter.angreifen()

            gladiator_springt, gladiator_duckt = gladiator_denken(gladiator, ritter, dt)
            for kaempfer, bewegung, tempo, soll_springen, soll_ducken in (
                (ritter, richtung, SPIELER_TEMPO, springen, ducken),
                (gladiator, 0, GLADIATOR_TEMPO, gladiator_springt, gladiator_duckt),
            ):
                if kaempfer.am_boden:
                    boden = kaempfer.rect.bottom
                    kaempfer.duckt = soll_ducken
                    kaempfer.rect.height = DUCK_HOEHE if kaempfer.duckt else STAND_HOEHE
                    kaempfer.rect.bottom = boden
                kaempfer.rect.x += int(bewegung * tempo * (0.45 if kaempfer.blockt else 1) * dt)
                kaempfer.rect.x = max(20, min(BREITE - 66, kaempfer.rect.x))
                if soll_springen and kaempfer.am_boden and not kaempfer.duckt:
                    kaempfer.tempo_y = -SPRUNG_KRAFT
                    kaempfer.am_boden = False
                kaempfer.tempo_y += SCHWERKRAFT * dt
                kaempfer.rect.y += int(kaempfer.tempo_y * dt)
                if kaempfer.rect.bottom >= BODEN_Y:
                    kaempfer.rect.bottom = BODEN_Y
                    kaempfer.tempo_y = 0
                    kaempfer.am_boden = True

            sprung_angefragt = False
            angriff_angefragt = False
            if ritter.rect.colliderect(gladiator.rect):
                if ritter.rect.centerx < gladiator.rect.centerx:
                    ritter.rect.right = gladiator.rect.left
                else:
                    ritter.rect.left = gladiator.rect.right

            if angriff_pruefen(ritter, gladiator):
                ritter_treffer += 1
                if ritter_treffer >= 3:
                    ergebnis = "RITTER GEWINNT!"
                    fall_kaempfer = gladiator
                    jubel_kaempfer = ritter
                    umfallen_vorbereiten(fall_kaempfer)
            if ergebnis is None and angriff_pruefen(gladiator, ritter):
                gladiator_treffer += 1
                if gladiator_treffer >= 3:
                    ergebnis = "GLADIATOR GEWINNT!"
                    fall_kaempfer = ritter
                    jubel_kaempfer = gladiator
                    umfallen_vorbereiten(fall_kaempfer)

        if fall_kaempfer is not None and fall_timer < FALL_DAUER:
            fall_timer = min(FALL_DAUER, fall_timer + dt)
        if jubel_kaempfer is not None:
            jubel_timer += dt

        # Die Arena zeigt Trefferstand, Figuren und die grosse Neustartmeldung.
        scherm.fill((40, 35, 40))
        arena.blit(arena_hintergrund, (0, 0))
        for x, text in ((175, "RITTER"), (725, "GLADIATOR")):
            farbe = BLAU if text == "RITTER" else ROT
            punktestand = ritter_treffer if text == "RITTER" else gladiator_treffer
            tafel = pygame.Rect(x - 104, 12, 208, 68)
            pygame.draw.rect(arena, (54, 43, 41), tafel, border_radius=12)
            pygame.draw.rect(arena, GOLD, tafel, 2, border_radius=12)
            pygame.draw.line(arena, farbe, (tafel.left + 12, tafel.top + 4), (tafel.right - 12, tafel.top + 4), 3)
            label = schrift.render(text + "  " + str(punktestand) + "/3", True, WEISS)
            arena.blit(label, label.get_rect(center=(x, 34)))
            for punkt in range(3):
                innen_farbe = GOLD if punkt < punktestand else (100, 79, 57)
                pygame.draw.circle(arena, (35, 29, 30), (x - 25 + punkt * 25, 62), 9)
                pygame.draw.circle(arena, innen_farbe, (x - 25 + punkt * 25, 61), 6)

        pygame.draw.circle(arena, (62, 43, 39), (BREITE // 2, 45), 27)
        pygame.draw.circle(arena, GOLD, (BREITE // 2, 45), 27, 2)
        vs_text = schrift.render("VS", True, WEISS)
        arena.blit(vs_text, vs_text.get_rect(center=(BREITE // 2, 45)))

        ritter_fall = fall_timer / FALL_DAUER if fall_kaempfer is ritter else 0
        gladiator_fall = fall_timer / FALL_DAUER if fall_kaempfer is gladiator else 0
        ritter_jubel = jubel_timer if jubel_kaempfer is ritter else 0
        gladiator_jubel = jubel_timer if jubel_kaempfer is gladiator else 0
        kaempfer_zeichnen(arena, ritter, False, ritter_fall, ritter_jubel)
        kaempfer_zeichnen(arena, gladiator, True, gladiator_fall, gladiator_jubel)
        if ritter.block_blitz > 0 or gladiator.block_blitz > 0:
            funke_x = ritter.rect.centerx + (ritter.gesicht * 30)
            pygame.draw.circle(arena, (255, 245, 130), (funke_x, BODEN_Y - 49), 13, 3)

        pygame.draw.line(scherm, GOLD, (0, ARENA_HOEHE), (BREITE, ARENA_HOEHE), 3)
        for name, label, knopf in TOUCH_TASTEN:
            if name == "angriff":
                farbe = (147, 63, 47)
                aktiv = angriff_angefragt or maus_taste == name or touch_taste == name
            elif name == "blocken":
                farbe = (48, 91, 137)
                aktiv = blocken
            else:
                farbe = (68, 73, 82)
                aktiv = (
                    (name == "links" and richtung < 0)
                    or (name == "rechts" and richtung > 0)
                    or (name == "springen" and springen)
                    or (name == "ducken" and ducken)
                )
            schatten = knopf.move(0, 4)
            pygame.draw.rect(scherm, (20, 17, 20), schatten, border_radius=12)
            hell_farbe = tuple(min(255, anteil + (28 if aktiv else 12)) for anteil in farbe)
            pygame.draw.rect(scherm, hell_farbe, knopf, border_radius=12)
            pygame.draw.rect(scherm, (238, 205, 137), knopf, 2, border_radius=12)
            pygame.draw.line(scherm, (255, 236, 183), (knopf.left + 12, knopf.top + 4), (knopf.right - 12, knopf.top + 4), 2)
            tekst = schrift.render(label, True, WEISS)
            scherm.blit(tekst, tekst.get_rect(center=knopf.center))
        hint = schrift.render("Pfeile: bewegen / springen / ducken   Strg: Angriff   Alt: Schild", True, WEISS)
        scherm.blit(hint, hint.get_rect(center=(BREITE // 2, ARENA_HOEHE + 91)))

        if ergebnis is not None and fall_timer >= FALL_DAUER:
            abdunklung = pygame.Surface((BREITE, ARENA_HOEHE), pygame.SRCALPHA)
            abdunklung.fill((20, 15, 20, 175))
            arena.blit(abdunklung, (0, 0))
            meldung = grote_schrift.render(ergebnis, True, (255, 225, 135))
            neustart = schrift.render("Tippe oder druecke R zum Neustart", True, WEISS)
            arena.blit(meldung, meldung.get_rect(center=(BREITE // 2, ARENA_HOEHE // 2 - 20)))
            arena.blit(neustart, neustart.get_rect(center=(BREITE // 2, ARENA_HOEHE // 2 + 35)))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
