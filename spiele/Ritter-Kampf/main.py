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


# Die steinernen Boegen und das Publikum machen eine Roemer-Arena.
def arena_zeichnen(flaeche):
    flaeche.fill((194, 149, 101))
    pygame.draw.rect(flaeche, (139, 94, 64), (0, 85, BREITE, 270))
    pygame.draw.rect(flaeche, STEIN, (0, 258, BREITE, 125))

    for x in range(28, BREITE, 112):
        pygame.draw.rect(flaeche, (213, 180, 133), (x, 102, 74, 140), border_radius=30)
        pygame.draw.rect(flaeche, (139, 94, 64), (x + 12, 118, 50, 124), border_radius=24)
        pygame.draw.rect(flaeche, (224, 192, 146), (x - 5, 230, 84, 18))

    for reihe in range(3):
        y = 273 + reihe * 23
        for x in range(14, BREITE, 27):
            farben = [(225, 75, 62), (245, 195, 74), (60, 130, 195), (245, 230, 204)]
            farbe = farben[(x // 27 + reihe * 3) % len(farben)]
            pygame.draw.circle(flaeche, farbe, (x, y), 5)

    pygame.draw.rect(flaeche, SAND, (0, BODEN_Y, BREITE, ARENA_HOEHE - BODEN_Y))
    pygame.draw.line(flaeche, (255, 225, 157), (0, BODEN_Y), (BREITE, BODEN_Y), 5)
    pygame.draw.ellipse(flaeche, (204, 157, 89), (160, BODEN_Y + 18, 580, 40), 2)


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
    schulter_x = x + 30 if richtung > 0 else x + 4
    schild = pygame.Rect(schulter_x, koerper_y + 3, 15, 32 if not kaempfer.duckt else 25)
    if kaempfer.blockt:
        schild.y -= 9
        schild.height += 12

    pygame.draw.ellipse(flaeche, (95, 65, 42), (x + 3, kaempfer.rect.bottom - 9, 42, 9))
    pygame.draw.rect(flaeche, (67, 55, 47), (x + 8, y + kaempfer.rect.height - 18, 12, 18), border_radius=3)
    pygame.draw.rect(flaeche, (67, 55, 47), (x + 27, y + kaempfer.rect.height - 18, 12, 18), border_radius=3)
    pygame.draw.rect(flaeche, koerper_farbe, (x + 8, koerper_y, 31, koerper_hoehe), border_radius=6)
    pygame.draw.rect(flaeche, kaempfer.farbe, (x + 9, koerper_y + koerper_hoehe - 9, 29, 9))
    pygame.draw.circle(flaeche, (235, 190, 150), (x + 23, kopf_y), 13)
    pygame.draw.arc(flaeche, helm_farbe, (x + 8, kopf_y - 16, 30, 28), 0, math.pi, 6)
    pygame.draw.rect(flaeche, helm_farbe, (x + 8, kopf_y - 3, 30, 8), border_radius=3)
    pygame.draw.line(flaeche, DUNKEL, (x + 24, kopf_y), (x + 24 + richtung * 7, kopf_y), 2)

    if ist_gladiator:
        pygame.draw.polygon(flaeche, (204, 53, 42), [(x + 17, kopf_y - 13), (x + 23, kopf_y - 30), (x + 27, kopf_y - 13)])
    else:
        pygame.draw.line(flaeche, (80, 175, 235), (x + 10, koerper_y + 2), (x + 23, koerper_y + 20), 5)

    if jubelt:
        for funke in range(3):
            winkel = jubel_zeit * 6 + funke * math.tau / 3
            funke_x = int(x + 23 + math.cos(winkel) * 25)
            funke_y = int(kopf_y - 7 + math.sin(winkel) * 11)
            pygame.draw.circle(flaeche, GOLD, (funke_x, funke_y), 3)

    pygame.draw.ellipse(flaeche, kaempfer.schild_farbe, schild)
    pygame.draw.ellipse(flaeche, GOLD, schild, 2)
    pygame.draw.line(
        flaeche, (250, 230, 175),
        (schild.centerx, schild.top + 5),
        (schild.centerx, schild.bottom - 5), 2,
    )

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
        arena_zeichnen(arena)
        for x, text in ((175, "RITTER"), (725, "GLADIATOR")):
            farbe = BLAU if text == "RITTER" else ROT
            punktestand = ritter_treffer if text == "RITTER" else gladiator_treffer
            label = schrift.render(text + "  " + str(punktestand) + "/3", True, WEISS)
            arena.blit(label, label.get_rect(center=(x, 35)))
            for punkt in range(3):
                pygame.draw.circle(arena, GOLD if punkt < punktestand else (100, 79, 57), (x - 27 + punkt * 27, 67), 8)
            pygame.draw.line(arena, farbe, (x - 60, 80), (x + 60, 80), 4)

        ritter_fall = fall_timer / FALL_DAUER if fall_kaempfer is ritter else 0
        gladiator_fall = fall_timer / FALL_DAUER if fall_kaempfer is gladiator else 0
        ritter_jubel = jubel_timer if jubel_kaempfer is ritter else 0
        gladiator_jubel = jubel_timer if jubel_kaempfer is gladiator else 0
        kaempfer_zeichnen(arena, ritter, False, ritter_fall, ritter_jubel)
        kaempfer_zeichnen(arena, gladiator, True, gladiator_fall, gladiator_jubel)
        if ritter.block_blitz > 0 or gladiator.block_blitz > 0:
            funke_x = ritter.rect.centerx + (ritter.gesicht * 30)
            pygame.draw.circle(arena, (255, 245, 130), (funke_x, BODEN_Y - 49), 13, 3)

        for name, label, knopf in TOUCH_TASTEN:
            farbe = (65, 82, 105) if name not in ("angriff", "blocken") else (111, 63, 53)
            pygame.draw.rect(scherm, farbe, knopf, border_radius=12)
            pygame.draw.rect(scherm, (220, 205, 175), knopf, 2, border_radius=12)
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
