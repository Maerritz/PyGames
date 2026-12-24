---
name: arcade-release
description: Exportiert ein fertiges Pygame-Spiel aus dem Ordner `spiele/` mit Pygbag für das Web und trägt es automatisch auf der GitHub-Pages-Startseite (`docs/index.html`) ein. Nutze diesen Skill, wenn das Spiel veröffentlicht, gebaut, exportiert oder für iPad/Browser/GitHub Pages bereitgemacht werden soll.
---

# Skill: Spiel für die Familien-Arcade veröffentlichen

Wenn der Nutzer ein Spiel veröffentlichen, exportieren oder auf die Arcade-Startseite stellen möchte, führe diese Schritte der Reihe nach aus:

## 1. Spielordner prüfen
- Finde heraus, welches Spiel unter `spiele/<spielname>/` veröffentlicht werden soll (falls unklar, frage kurz nach).
- Stelle sicher, dass in `spiele/<spielname>/` eine `main.py` existiert und sie den Regeln aus `.github/copilot-instructions.md` entspricht (`async def main()`, `await asyncio.sleep(0)`).

## 2. Web-Build mit Pygbag erstellen
- Führe im Terminal den Build-Befehl ohne interaktiven Server aus:
  ```bash
  pygbag --build spiele/<spielname>
  ```
- Prüfe, ob das Verzeichnis `spiele/<spielname>/build/web` erfolgreich erstellt wurde. Falls `pygbag` nicht installiert ist, installiere es zuerst mit `pip install pygbag`.

## 3. Dateien in den `docs/`-Ordner kopieren
- Erstelle (falls noch nicht vorhanden) das Zielverzeichnis `docs/<spielname>/` und leere es, falls dort bereits eine ältere Version liegt.
- Kopiere den gesamten Inhalt von `spiele/<spielname>/build/web/` nach `docs/<spielname>/`.

## 4. Arcade-Startseite (`docs/index.html`) aktualisieren
- Öffne `docs/index.html` und prüfe, ob bereits eine `<a href="./<spielname>/" class="game-card">`-Karte für dieses Spiel existiert:
  - **Falls noch nicht vorhanden:** Füge innerhalb von `<main class="games-grid">` (vor einer eventuellen `.coming-soon`-Platzhalterkarte) eine neue Spielkarte ein:
    ```html
    <a href="./<spielname>/" class="game-card">
        <div class="game-icon">[PASSENDES_EMOJI]</div>
        <h2 class="game-title">[SCHÖNER_SPIELNAME]</h2>
        <p class="game-desc">[KURZE_KINDGERECHTE_BESCHREIBUNG_IN_1_SATZ]</p>
        <div class="play-btn">▶ Spielen</div>
    </a>
    ```
  - **Falls bereits vorhanden:** Aktualisiere bei Bedarf Titel oder Beschreibung, falls sich das Spiel geändert hat.

## 5. Abschluss & Hinweis zum Hochladen
- Bestätige dem Nutzer in 2 kurzen Sätzen auf Deutsch, dass das Spiel für Web/iPad exportiert und auf der Startseite eingetragen wurde.
- Weise kurz darauf hin, dass die Änderungen jetzt nur noch per Git (`git add .`, `git commit`, `git push`) hochgeladen werden müssen, damit das Spiel auf GitHub Pages live geht.
