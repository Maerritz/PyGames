import asyncio
import math
import pygame


# Hier koennen Kinder die Welt, den Sprung und die Farben veraendern.
BREITE = 800
HOEHE = 600
STEUERUNG_HOEHE = 112
BILDSCHIRM_HOEHE = HOEHE + STEUERUNG_HOEHE
WELT_BREITE = 2600
BODEN_Y = 530
SCHWERKRAFT = 1800
SPRUNG_KRAFT = 690
SPIELER_TEMPO = 300

HIMMEL = (120, 205, 255)
GRAS = (70, 180, 90)
ERDE = (126, 83, 55)
WEISS = (255, 255, 255)
BRAUN = (132, 72, 35)
ROSA = (255, 130, 170)


# Die Plattformen sind kleine, sichere Sprunginseln ueber den Schlammgruben.
PLATTFORMEN = [
    pygame.Rect(0, BODEN_Y, 450, 90),
    pygame.Rect(560, BODEN_Y, 420, 90),
    pygame.Rect(1080, BODEN_Y, 430, 90),
    pygame.Rect(1620, BODEN_Y, 390, 90),
    pygame.Rect(2100, BODEN_Y, 500, 90),
    pygame.Rect(280, 420, 130, 22),
    pygame.Rect(650, 430, 140, 22),
    pygame.Rect(900, 345, 130, 22),
    pygame.Rect(1190, 420, 140, 22),
    pygame.Rect(1450, 360, 150, 22),
    pygame.Rect(1740, 410, 140, 22),
    pygame.Rect(1990, 350, 140, 22),
    pygame.Rect(2250, 420, 140, 22),
]

# Die Kackwuerste liegen auf Plattformen und auf dem Weg zum Ziel.
KACKWUERSTE = [
    (210, 490), (330, 380), (620, 490), (705, 390),
    (950, 305), (1135, 490), (1240, 380), (1490, 320),
    (1665, 490), (1780, 370), (2040, 310), (2160, 490),
    (2300, 380),
]

SCHLAMM = [
    pygame.Rect(350, BODEN_Y - 15, 80, 18),
    pygame.Rect(820, BODEN_Y - 15, 80, 18),
    pygame.Rect(1350, BODEN_Y - 15, 80, 18),
    pygame.Rect(1840, BODEN_Y - 15, 80, 18),
]

ZIEL = pygame.Rect(2390, BODEN_Y - 122, 150, 122)


# Ein neues Spiel setzt Toilette, Punktestand und eingesammelte Wuerste zurueck.
def neues_spiel():
    spieler = pygame.Rect(55, BODEN_Y - 52, 42, 52)
    return spieler, 0.0, 0.0, False, 0, set()


# Die Kackwurst wird aus bunten Formen gezeichnet und braucht kein Bild.
def kackwurst_zeichnen(bildschirm, x, y, kamera_x):
    groesse = 1
    mitte_x = int(x - kamera_x)
    mitte_y = int(y)
    pygame.draw.ellipse(
        bildschirm, BRAUN,
        (mitte_x - int(17 * groesse), mitte_y - int(10 * groesse),
         int(34 * groesse), int(20 * groesse)),
    )
    pygame.draw.circle(
        bildschirm, (166, 96, 47),
        (mitte_x - int(7 * groesse), mitte_y - int(4 * groesse)),
        max(2, int(5 * groesse)),
    )
    pygame.draw.circle(
        bildschirm, (205, 139, 75),
        (mitte_x + int(5 * groesse), mitte_y + int(3 * groesse)),
        max(2, int(4 * groesse)),
    )
    pygame.draw.circle(
        bildschirm, (255, 220, 160),
        (mitte_x - int(10 * groesse), mitte_y - int(5 * groesse)),
        max(1, int(2 * groesse)),
    )


# Unsere Heldin ist eine freundliche Toilette von der Seite.
def toilette_zeichnen(bildschirm, spieler, kamera_x):
    x = spieler.x - kamera_x
    y = spieler.y
    pygame.draw.rect(bildschirm, (45, 80, 125), (x + 2, y + 3, 19, 23), border_radius=3)
    pygame.draw.rect(bildschirm, WEISS, (x + 5, y + 5, 13, 18), border_radius=2)
    pygame.draw.circle(bildschirm, (95, 160, 205), (x + 15, y + 9), 2)
    pygame.draw.line(bildschirm, (45, 80, 125), (x + 17, y + 25), (x + 21, y + 29), 3)
    pygame.draw.polygon(
        bildschirm, (65, 125, 185),
        [(x + 13, y + 22), (x + 41, y + 20), (x + 38, y + 38),
         (x + 31, y + 45), (x + 18, y + 43), (x + 14, y + 34)],
    )
    pygame.draw.ellipse(bildschirm, WEISS, (x + 15, y + 22, 24, 18))
    pygame.draw.ellipse(bildschirm, (155, 220, 245), (x + 20, y + 22, 15, 6))
    pygame.draw.ellipse(bildschirm, (45, 80, 125), (x + 12, y + 18, 30, 9), 3)
    pygame.draw.rect(bildschirm, WEISS, (x + 18, y + 41, 18, 7), border_radius=3)
    pygame.draw.rect(bildschirm, (65, 125, 185), (x + 13, y + 47, 28, 5), border_radius=2)


# Der Riesen-Hintern ist ein albernes, bekleidetes Cartoon-Ziel.
def ziel_zeichnen(bildschirm, kamera_x):
    x = ZIEL.x - kamera_x
    y = ZIEL.y
    pygame.draw.rect(bildschirm, (100, 70, 145), (x + 10, y + 77, 130, 45), border_radius=16)
    pygame.draw.ellipse(bildschirm, (255, 185, 198), (x + 8, y + 3, 70, 82))
    pygame.draw.ellipse(bildschirm, (255, 185, 198), (x + 72, y + 3, 70, 82))
    pygame.draw.arc(bildschirm, (205, 103, 134), (x + 63, y + 26, 24, 48), 0, math.pi, 4)
    pygame.draw.line(bildschirm, (90, 60, 130), (x + 12, y + 80), (x + 138, y + 80), 5)
    pygame.draw.circle(bildschirm, (255, 240, 110), (x + 36, y + 30), 4)
    pygame.draw.circle(bildschirm, (255, 240, 110), (x + 112, y + 30), 4)


# Die Hauptschleife verarbeitet Tastatur, Gamepad, Maus und Touch.
async def main():
    pygame.init()
    bildschirm = pygame.display.set_mode((BREITE, BILDSCHIRM_HOEHE))
    spielfeld = bildschirm.subsurface((0, 0, BREITE, HOEHE))
    pygame.display.set_caption("Kackwurst - Toiletten-Abenteuer")
    uhr = pygame.time.Clock()
    schrift = pygame.font.Font(None, 32)
    grosse_schrift = pygame.font.Font(None, 66)

    joystick = None
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()

    spieler, tempo_y, kamera_x, am_boden, wuerste, eingesammelt = neues_spiel()
    letzter_sicherer_x = spieler.x
    laeuft = True
    gewonnen = False
    verloren = False
    leben = 3
    sterben_timer = 0.0
    sterben_x = spieler.x
    sterben_y = spieler.y
    maus_links = False
    maus_rechts = False
    maus_sprung = False
    touch_links = False
    touch_rechts = False
    touch_sprung = False
    sprung_angefragt = False

    while laeuft:
        dt = min(uhr.tick(60) / 1000, 0.05)
        for ereignis in pygame.event.get():
            if ereignis.type == pygame.QUIT:
                laeuft = False
            elif ereignis.type == pygame.KEYDOWN:
                if ereignis.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    sprung_angefragt = True
                if (gewonnen or verloren) and ereignis.key in (pygame.K_r, pygame.K_RETURN):
                    spieler, tempo_y, kamera_x, am_boden, wuerste, eingesammelt = neues_spiel()
                    letzter_sicherer_x = spieler.x
                    gewonnen = False
                    verloren = False
                    leben = 3
                    sterben_timer = 0.0
            elif ereignis.type == pygame.MOUSEBUTTONDOWN and ereignis.button == 1:
                mx, my = ereignis.pos
                if gewonnen or verloren:
                    spieler, tempo_y, kamera_x, am_boden, wuerste, eingesammelt = neues_spiel()
                    letzter_sicherer_x = spieler.x
                    gewonnen = False
                    verloren = False
                    leben = 3
                    sterben_timer = 0.0
                elif my >= HOEHE:
                    maus_links = mx < 130
                    maus_rechts = 130 <= mx < 260
                    maus_sprung = mx >= 260
                    sprung_angefragt = maus_sprung
                elif mx < BREITE // 2:
                    maus_links = True
                else:
                    maus_rechts = True
            elif ereignis.type == pygame.MOUSEBUTTONUP and ereignis.button == 1:
                maus_links = False
                maus_rechts = False
                maus_sprung = False
            elif ereignis.type == pygame.FINGERDOWN:
                tx = int(ereignis.x * BREITE)
                ty = int(ereignis.y * BILDSCHIRM_HOEHE)
                touch_links = ty >= HOEHE and tx < 130
                touch_rechts = ty >= HOEHE and 130 <= tx < 260
                touch_sprung = (ty >= HOEHE and tx >= 260) or ty < HOEHE
                if touch_sprung:
                    sprung_angefragt = True
                if gewonnen or verloren:
                    spieler, tempo_y, kamera_x, am_boden, wuerste, eingesammelt = neues_spiel()
                    letzter_sicherer_x = spieler.x
                    gewonnen = False
                    verloren = False
                    leben = 3
                    sterben_timer = 0.0
            elif ereignis.type == pygame.FINGERUP:
                touch_links = False
                touch_rechts = False
                touch_sprung = False
            elif ereignis.type == pygame.FINGERMOTION:
                tx = int(ereignis.x * BREITE)
                ty = int(ereignis.y * BILDSCHIRM_HOEHE)
                touch_links = ty >= HOEHE and tx < 130
                touch_rechts = ty >= HOEHE and 130 <= tx < 260
                touch_sprung = ty >= HOEHE and tx >= 260

        if sterben_timer > 0:
            sterben_timer = max(0.0, sterben_timer - dt)
            sprung_angefragt = False
            if sterben_timer == 0:
                spieler.x = letzter_sicherer_x
                spieler.y = BODEN_Y - spieler.height
                tempo_y = 0
                am_boden = True
                if leben <= 0:
                    verloren = True

        taste = pygame.key.get_pressed()
        richtung = int(taste[pygame.K_RIGHT] or taste[pygame.K_d] or maus_rechts or touch_rechts)
        richtung -= int(taste[pygame.K_LEFT] or taste[pygame.K_a] or maus_links or touch_links)
        sprung = taste[pygame.K_SPACE] or taste[pygame.K_UP] or taste[pygame.K_w]
        sprung = sprung or maus_sprung or touch_sprung
        if joystick is not None:
            if joystick.get_numaxes() > 0:
                achse = joystick.get_axis(0)
                if achse < -0.25:
                    richtung -= 1
                elif achse > 0.25:
                    richtung += 1
            if joystick.get_numbuttons() > 0 and joystick.get_button(0):
                sprung = True

        # Erst bewegen wir zur Seite; danach pruefen wir Boeden und Plattformen.
        if not (gewonnen or verloren or sterben_timer > 0):
            alte_rechts = spieler.right
            alte_links = spieler.left
            spieler.x += int(richtung * SPIELER_TEMPO * dt)
            for platform in PLATTFORMEN:
                if spieler.colliderect(platform):
                    if richtung > 0 and alte_rechts <= platform.left:
                        spieler.right = platform.left
                    elif richtung < 0 and alte_links >= platform.right:
                        spieler.left = platform.right

            if (sprung_angefragt or sprung) and am_boden:
                tempo_y = -SPRUNG_KRAFT
                am_boden = False
            sprung_angefragt = False
            tempo_y += SCHWERKRAFT * dt
            alte_unterkante = spieler.bottom
            spieler.y += int(tempo_y * dt)
            am_boden = False
            for platform in PLATTFORMEN:
                if spieler.colliderect(platform):
                    if tempo_y >= 0 and alte_unterkante <= platform.top:
                        spieler.bottom = platform.top
                        tempo_y = 0
                        am_boden = True
                    elif tempo_y < 0 and spieler.top >= platform.bottom:
                        spieler.top = platform.bottom
                        tempo_y = 0

            spieler.left = max(0, spieler.left)
            kamera_x = max(0, min(spieler.centerx - BREITE // 3, WELT_BREITE - BREITE))

            for nummer, wurst in enumerate(KACKWUERSTE):
                wurst_rect = pygame.Rect(wurst[0] - 17, wurst[1] - 12, 34, 24)
                if nummer not in eingesammelt and spieler.colliderect(wurst_rect):
                    eingesammelt.add(nummer)
                    wuerste += 1

            if any(spieler.colliderect(pfanne) for pfanne in SCHLAMM) or spieler.top > HOEHE:
                leben -= 1
                sterben_timer = 2.0
                sterben_x = spieler.x
                sterben_y = max(0, min(spieler.y, HOEHE - spieler.height))
                tempo_y = 0
            else:
                boden_vorhanden = any(
                    platform.y == BODEN_Y
                    and platform.left <= spieler.left
                    and spieler.right <= platform.right
                    for platform in PLATTFORMEN
                )
                if am_boden and spieler.bottom == BODEN_Y and boden_vorhanden:
                    letzter_sicherer_x = spieler.x
            if sterben_timer == 0 and spieler.colliderect(ZIEL):
                gewonnen = True

        # Die Welt bleibt frei sichtbar; darunter liegt ein eigener Steuerungsstreifen.
        bildschirm.fill((20, 38, 60))
        spielfeld.fill(HIMMEL)
        pygame.draw.circle(spielfeld, (255, 242, 165), (690, 85), 42)
        for wolke_x in range(-100, WELT_BREITE, 360):
            x = wolke_x - int(kamera_x * 0.35)
            pygame.draw.ellipse(spielfeld, (235, 250, 255), (x, 105, 100, 32))
            pygame.draw.ellipse(spielfeld, (235, 250, 255), (x + 28, 88, 85, 48))
            pygame.draw.ellipse(spielfeld, (235, 250, 255), (x + 62, 105, 90, 32))

        for platform in PLATTFORMEN:
            x = platform.x - kamera_x
            pygame.draw.rect(spielfeld, ERDE, (x, platform.y, platform.width, platform.height))
            pygame.draw.rect(spielfeld, GRAS, (x, platform.y, platform.width, 12))
            for gras_x in range(int(x) + 10, int(x + platform.width), 36):
                pygame.draw.line(spielfeld, (45, 145, 75), (gras_x, platform.y + 12), (gras_x - 5, platform.y + 22), 3)

        for pfanne in SCHLAMM:
            x = pfanne.x - kamera_x
            pygame.draw.ellipse(spielfeld, (93, 112, 52), (x, pfanne.y, pfanne.width, pfanne.height))
            pygame.draw.circle(spielfeld, (148, 166, 82), (x + 25, pfanne.y + 5), 4)
            pygame.draw.circle(spielfeld, (148, 166, 82), (x + pfanne.width - 22, pfanne.y + 7), 3)

        for nummer, wurst in enumerate(KACKWUERSTE):
            if nummer not in eingesammelt:
                kackwurst_zeichnen(spielfeld, wurst[0], wurst[1], kamera_x)

        ziel_zeichnen(spielfeld, kamera_x)
        if sterben_timer > 0:
            sterbe_zeit = 2.0 - sterben_timer
            anim_y = max(
                0,
                min(
                    sterben_y + int(math.sin(sterbe_zeit * 12) * 8),
                    HOEHE - spieler.height,
                ),
            )
            anim_spieler = pygame.Rect(sterben_x, anim_y, spieler.width, spieler.height)
            mitte = (
                int(sterben_x - kamera_x + spieler.width // 2),
                anim_spieler.centery,
            )
            puls = 28 + int((sterbe_zeit * 30) % 24)
            pygame.draw.circle(spielfeld, (255, 95, 95), mitte, puls, 4)
            toilette_zeichnen(spielfeld, anim_spieler, kamera_x)
            abdunklung = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
            abdunklung.fill((12, 18, 40, 100))
            spielfeld.blit(abdunklung, (0, 0))
            plumps_text = grosse_schrift.render("PLUMPS!", True, (255, 120, 120))
            hinweis = schrift.render("Du bist gestorben - gleich geht's weiter!", True, WEISS)
            spielfeld.blit(plumps_text, plumps_text.get_rect(center=(BREITE // 2, HOEHE // 2 - 25)))
            spielfeld.blit(hinweis, hinweis.get_rect(center=(BREITE // 2, HOEHE // 2 + 28)))
        else:
            toilette_zeichnen(spielfeld, spieler, kamera_x)

        # Die Anzeige zeigt Beute, Leben und eine gut lesbare Steuerung.
        pygame.draw.rect(spielfeld, (34, 68, 105), (12, 12, 260, 62), border_radius=12)
        spielfeld.blit(schrift.render("Kackwuerste: " + str(wuerste), True, WEISS), (26, 20))
        spielfeld.blit(schrift.render("Leben: " + str(leben), True, WEISS), (26, 46))

        for x, label in ((64, "<"), (194, ">"), (330, "SPRUNG")):
            breite = 100 if label == "SPRUNG" else 86
            rechteck = pygame.Rect(x - breite // 2, HOEHE + 8, breite, 64)
            pygame.draw.rect(bildschirm, (30, 55, 90, 180), rechteck, border_radius=14)
            pygame.draw.rect(bildschirm, WEISS, rechteck, 2, border_radius=14)
            text = schrift.render(label, True, WEISS)
            bildschirm.blit(text, text.get_rect(center=rechteck.center))

        steuerung_text = schrift.render(
            "Links/Rechts: Pfeile oder A/D  |  Springen: Leertaste",
            True,
            WEISS,
        )
        bildschirm.blit(steuerung_text, steuerung_text.get_rect(center=(BREITE // 2, HOEHE + 96)))

        if gewonnen or verloren:
            schicht = pygame.Surface((BREITE, HOEHE), pygame.SRCALPHA)
            schicht.fill((12, 25, 50, 190))
            spielfeld.blit(schicht, (0, 0))
            titel_text = "Geschafft, Toiletten-Held!" if gewonnen else "Oh nein, Plumps!"
            titel = grosse_schrift.render(titel_text, True, (255, 230, 120))
            hinweis = schrift.render("Tippe oder druecke R zum Neustart", True, WEISS)
            spielfeld.blit(titel, titel.get_rect(center=(BREITE // 2, HOEHE // 2 - 28)))
            spielfeld.blit(hinweis, hinweis.get_rect(center=(BREITE // 2, HOEHE // 2 + 28)))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())