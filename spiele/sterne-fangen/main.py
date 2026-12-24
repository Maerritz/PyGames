import asyncio
import math
import random

import pygame


# Hier koennen Kinder die wichtigsten Spielwerte ausprobieren.
BREITE = 800
HOEHE = 600
SPIELER_GESCHWINDIGKEIT = 360
STERN_GESCHWINDIGKEIT = 210
METEOR_GESCHWINDIGKEIT = 260
SPIELER_GROESSE = 48

HINTERGRUND = (14, 20, 48)
WEISS = (245, 245, 255)
GELB = (255, 220, 55)
ROT = (235, 65, 65)


# Ein neuer Start setzt Punkte, Figur und fallende Dinge zurueck.
def neues_spiel():
    spieler = pygame.Rect(
        BREITE // 2 - SPIELER_GROESSE // 2,
        HOEHE - 85,
        SPIELER_GROESSE,
        SPIELER_GROESSE,
    )
    return spieler, [], 0, 0.0, 0.0


# Sterne und Meteoriten bekommen zufaellige Startplaetze am oberen Rand.
def stern_erzeugen():
    radius = random.randint(12, 19)
    return {
        "x": random.randint(radius, BREITE - radius),
        "y": -radius,
        "radius": radius,
        "tempo": STERN_GESCHWINDIGKEIT + random.randint(-25, 45),
        "art": "stern",
    }


def meteor_erzeugen():
    radius = random.randint(16, 24)
    return {
        "x": random.randint(radius, BREITE - radius),
        "y": -radius,
        "radius": radius,
        "tempo": METEOR_GESCHWINDIGKEIT + random.randint(-30, 50),
        "art": "meteor",
    }


# Ein Stern sieht mit seinen zehn Ecken besonders funkelig aus.
def stern_punkte(x, y, radius):
    punkte = []
    for ecke in range(10):
        winkel = -math.pi / 2 + ecke * math.pi / 5
        abstand = radius if ecke % 2 == 0 else radius * 0.45
        punkte.append(
            (int(x + math.cos(winkel) * abstand),
             int(y + math.sin(winkel) * abstand))
        )
    return punkte


# Mausrad, Touch, Tastatur und Joystick koennen zusammen benutzt werden.
async def main():
    pygame.init()
    bildschirm = pygame.display.set_mode((BREITE, HOEHE))
    pygame.display.set_caption("Sternensammler")
    uhr = pygame.time.Clock()
    schrift = pygame.font.Font(None, 36)
    grosse_schrift = pygame.font.Font(None, 72)

    joystick = None
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()

    spieler, dinge, punkte, stern_timer, meteor_timer = neues_spiel()
    running = True
    game_over = False
    maus_gedrueckt = False
    touch_gedrueckt = False
    maus_position = (0, 0)
    touch_position = (0, 0)
    maus_ziehen = False
    touch_ziehen = False

    # Die Hauptschleife verarbeitet Eingaben, Bewegung und Zeichnen.
    while running:
        dt = min(uhr.tick(60) / 1000, 0.05)

        for ereignis in pygame.event.get():
            if ereignis.type == pygame.QUIT:
                running = False
            elif ereignis.type == pygame.KEYDOWN:
                if game_over and ereignis.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                    spieler, dinge, punkte, stern_timer, meteor_timer = neues_spiel()
                    game_over = False
            elif ereignis.type == pygame.MOUSEBUTTONDOWN and ereignis.button == 1:
                maus_gedrueckt = True
                maus_position = ereignis.pos
                maus_ziehen = spieler.collidepoint(ereignis.pos)
                if game_over:
                    spieler, dinge, punkte, stern_timer, meteor_timer = neues_spiel()
                    game_over = False
            elif ereignis.type == pygame.MOUSEBUTTONUP and ereignis.button == 1:
                maus_gedrueckt = False
                maus_ziehen = False
            elif ereignis.type == pygame.MOUSEMOTION:
                maus_position = ereignis.pos
            elif ereignis.type == pygame.FINGERDOWN:
                touch_gedrueckt = True
                touch_position = (int(ereignis.x * BREITE), int(ereignis.y * HOEHE))
                touch_ziehen = spieler.collidepoint(touch_position)
                if game_over:
                    spieler, dinge, punkte, stern_timer, meteor_timer = neues_spiel()
                    game_over = False
            elif ereignis.type == pygame.FINGERUP:
                touch_gedrueckt = False
                touch_ziehen = False
            elif ereignis.type == pygame.FINGERMOTION:
                touch_position = (int(ereignis.x * BREITE), int(ereignis.y * HOEHE))

        if not game_over:
            tasten = pygame.key.get_pressed()
            richtung = 0
            if tasten[pygame.K_LEFT] or tasten[pygame.K_a]:
                richtung -= 1
            if tasten[pygame.K_RIGHT] or tasten[pygame.K_d]:
                richtung += 1

            turbo = tasten[pygame.K_SPACE]
            if joystick is not None:
                if joystick.get_numaxes() > 0:
                    achse = joystick.get_axis(0)
                    if achse < -0.25:
                        richtung -= 1
                    elif achse > 0.25:
                        richtung += 1
                if joystick.get_numbuttons() > 0 and joystick.get_button(0):
                    turbo = True

            if maus_gedrueckt and maus_ziehen:
                spieler.centerx = maus_position[0]
            elif maus_gedrueckt:
                richtung += -1 if maus_position[0] < BREITE // 2 else 1
            if touch_gedrueckt and touch_ziehen:
                spieler.centerx = touch_position[0]
            elif touch_gedrueckt:
                richtung += -1 if touch_position[0] < BREITE // 2 else 1

            tempo = SPIELER_GESCHWINDIGKEIT * (1.6 if turbo else 1)
            spieler.x += int(richtung * tempo * dt)
            spieler.clamp_ip(pygame.Rect(0, 0, BREITE, HOEHE))

            stern_timer += dt
            meteor_timer += dt
            if stern_timer >= 0.75:
                dinge.append(stern_erzeugen())
                stern_timer = 0
            if meteor_timer >= 1.1:
                dinge.append(meteor_erzeugen())
                meteor_timer = 0

            # Eingesammelte Sterne geben Punkte, ein Meteor beendet die Runde.
            for ding in dinge[:]:
                ding["y"] += ding["tempo"] * dt
                abstand_x = ding["x"] - spieler.centerx
                abstand_y = ding["y"] - spieler.centery
                beruehrt = math.hypot(abstand_x, abstand_y) < ding["radius"] + SPIELER_GROESSE * 0.38
                if beruehrt and ding["art"] == "stern":
                    punkte += 10
                    dinge.remove(ding)
                elif beruehrt and ding["art"] == "meteor":
                    game_over = True
                elif ding["y"] - ding["radius"] > HOEHE:
                    dinge.remove(ding)

        # Bunte Formen und ein gut lesbarer Punktestand machen das Spiel startklar.
        bildschirm.fill(HINTERGRUND)
        for stern_x in range(30, BREITE, 90):
            pygame.draw.circle(bildschirm, (90, 105, 150), (stern_x, (stern_x * 13) % HOEHE), 2)

        pygame.draw.circle(bildschirm, (75, 190, 255), spieler.center, SPIELER_GROESSE // 2)
        pygame.draw.circle(bildschirm, WEISS, (spieler.centerx - 9, spieler.centery - 5), 4)
        pygame.draw.circle(bildschirm, WEISS, (spieler.centerx + 9, spieler.centery - 5), 4)
        pygame.draw.arc(
            bildschirm, WEISS,
            (spieler.centerx - 12, spieler.centery, 24, 15),
            math.pi, math.pi * 2, 2
        )

        for ding in dinge:
            if ding["art"] == "stern":
                pygame.draw.polygon(
                    bildschirm,
                    GELB,
                    stern_punkte(ding["x"], ding["y"], ding["radius"]),
                )
            else:
                pygame.draw.circle(
                    bildschirm, (255, 135, 45),
                    (int(ding["x"]), int(ding["y"] - ding["radius"] * 0.55)),
                    ding["radius"] // 2,
                )
                pygame.draw.circle(
                    bildschirm, ROT,
                    (int(ding["x"]), int(ding["y"])),
                    ding["radius"],
                )

        bildschirm.blit(schrift.render("Punkte: " + str(punkte), True, WEISS), (20, 18))
        bildschirm.blit(
            schrift.render("Bewegen: Pfeile / WASD / Stick / Touch", True, WEISS),
            (20, HOEHE - 35),
        )

        if game_over:
            abdunklung = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
            abdunklung.fill((0, 0, 0, 170))
            bildschirm.blit(abdunklung, (0, 0))
            titel = grosse_schrift.render("Game Over!", True, (255, 105, 105))
            hinweis = schrift.render("Klick, R, Enter oder Leertaste: Neustart", True, WEISS)
            bildschirm.blit(titel, titel.get_rect(center=(BREITE // 2, HOEHE // 2 - 35)))
            bildschirm.blit(hinweis, hinweis.get_rect(center=(BREITE // 2, HOEHE // 2 + 25)))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
