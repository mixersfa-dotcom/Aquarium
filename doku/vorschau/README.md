**Deutsch** | [English](README.en.md)

# Vorschaubilder

Die Bilder der beiden Touch-Displays kommen aus der **echten Firmware**: Die
Oberfläche wird mit ESPHome `host` in einem SDL-Fenster auf dem PC gebaut
(ohne Funk, mit Beispielwerten) und fotografiert. Was hier zu sehen ist,
zeigt also auch das Gerät, bis auf die Uhrzeit und die Beispielwerte.
Werkzeuge in `host/`, siehe „Neu erzeugen“.

Beispielwerte: Kanal 1 Eisen 1,2 von 2,0 ml, Kanal 2 NPK erreicht, Kanal 3
Mangan dosiert gerade, Kanal 4 Kalium über der Obergrenze (beim 4.3B) bzw.
ausgeschaltet (beim E32R40T).

## Touch-Display Waveshare 4.3B (800 × 480)

| Datei | Seite |
|---|---|
| `display43b_start.png` | Startseite |
| `display43b_start_notaus.png` | Startseite bei aktivem Not-Aus, Kanal 4 ausgeschaltet |
| `display43b_dosierung.png` | Dosierung |
| `display43b_kanalmenue.png` | Kanal-Menü |
| `display43b_einrichten.png` | Einrichtungs-Assistent, Schritt 2 |
| `display43b_duenger.png` | Dünger aus Liste |
| `display43b_rueckfrage.png` | Rückfrage „Kanal aktivieren?“ |
| `display43b_kalibrieren.png` | Geschwindigkeit und Kalibrieren |
| `display43b_flasche.png` | Flasche wechseln, ansaugen, entleeren |
| `display43b_entleeren.png` | Rückfrage vor dem Entleeren |
| `display43b_einschleichen.png` | Einschleichen: Stand, neu starten, Dauer, Schwelle |
| `display43b_schlauch.png` | Schlauchwechsel: Stand, gewechselt, Abstand, Vorwarnung |
| `display43b_schlauch_hinweis.png` | Schlauchwechsel: Hinweisfenster auf der Startseite |
| `display43b_licht.png` | Licht |
| `display43b_lichtkanal.png` | Einstellungen eines Lichtkanals |
| `display43b_mond.png` | Mondlicht |
| `display43b_tageslicht.png` | Tageslicht |
| `display43b_wassermenge.png` | Netto-Wassermenge mit Wirkung je Kanal (Entwurf als HTML) |
| `display43b_optionen.png` | Optionen |
| `display43b_hilfe.png` | Hilfe mit QR-Code |
| `display43b_tastatur.png` | Tastatur (Wetterort) |
| `display43b_erst_*.png` (10 Bilder) | Ersteinrichtung: willkommen, wlan, passwort, wetterort, aquarium, dosierkanaele, lichtkanaele, lichtan, kalibrieren, fertig |
| `display43b_gewitter.png`, `display43b_eingewoehnung.png`, `display43b_profile.png`, `display43b_farbtemperatur.png`, `display43b_verlauf24.png`, `display43b_urlaub.png`, `display43b_kopieren.png`, `display43b_gruppen.png`, `display43b_standschutz.png` | weitere Programme |

## Touch-Display E32R40T (480 × 320)

| Datei | Seite |
|---|---|
| `e32r40t_start.png` | Startseite mit Mondphase |
| `e32r40t_dosierung.png` | Dosierung |
| `e32r40t_kanalmenue.png` | Kanal-Menü |
| `e32r40t_rueckfrage.png` | Rückfrage „Kanal aktivieren?“ |
| `e32r40t_tageslicht.png` | Tageslicht |
| `e32r40t_wassermenge.png` | Optionen > Aquarium mit Wassermenge und Rückfrage (Entwurf als HTML) |
| `e32r40t_kalibrieren.png` | Geschwindigkeit und Kalibrieren |
| `e32r40t_flasche.png` | Flasche wechseln, ansaugen, entleeren |
| `e32r40t_entleeren.png` | Rückfrage vor dem Entleeren |
| `e32r40t_einschleichen.png` | Einschleichen: Stand, neu starten, Dauer, Schwelle |
| `e32r40t_schlauch.png` | Schlauchwechsel: Stand, gewechselt, Abstand, Vorwarnung |
| `e32r40t_schlauch_hinweis.png` | Schlauchwechsel: Hinweisfenster auf der Startseite |
| `e32r40t_hilfe.png` | Hilfe mit QR-Code |
| `e32r40t_duenger.png` | Dünger aus Liste |
| `e32r40t_erst_*.png` (10 Bilder) | Ersteinrichtung: willkommen, wlan, passwort, wetterort, aquarium, dosierkanaele, lichtkanaele, lichtan, kalibrieren, fertig |
| `e32r40t_gewitter.png`, `e32r40t_eingewoehnung.png`, `e32r40t_profile.png`, `e32r40t_farbtemperatur.png`, `e32r40t_verlauf24.png`, `e32r40t_urlaub.png`, `e32r40t_kopieren.png`, `e32r40t_gruppen.png`, `e32r40t_standschutz.png` | weitere Programme |
| `e32r40t_licht_mehr.png` | Licht > Mehr |

## OLED der Dosierpumpe (128 × 64, zweifarbig gelb/blau)

Pixelgenau mit der Schrift der Firmware (Roboto 11 px) gezeichnet, 6-fach
vergrößert. Beim zweifarbigen 0,96"-Modul leuchten die oberen 16 Reihen fest
gelb (Zustand, Uhrzeit), die unteren 48 blau (Kanäle).

| Datei | Zustand |
|---|---|
| `oled_uebersicht.png` | alle Zustände auf einen Blick |
| `oled_normal.png` | bereit |
| `oled_dosiert.png` | Kanal 3 dosiert (hell hinterlegt), Kanal 4 aus |
| `oled_notaus.png` | Not-Aus |
| `oled_keinezeit.png` | keine gültige Uhrzeit |
| `oled_schlauch.png` | Schlauchwechsel an Kanal 2 fällig |
| `oled_grosse_mengen.png` | Grenzfall große Mengen (100,00 / 150,00 ml passt) |

## Neu erzeugen

- Touch-Displays (Linux, braucht ESPHome, `libsdl2-dev`, `xvfb`, `imagemagick`):
  `doku/vorschau/host/erzeugen.sh` aus dem Projektordner. Ein anderer
  ESPHome-Befehl kann als Argument übergeben werden. Neue Seiten oder andere
  Beispielwerte: `host/vorschau_43b.yaml` bzw. `host/vorschau_e32_zusatz.yaml`
  (Skript `rundgang`, jede Seite meldet sich mit „SEITE name“ im Log).
- OLED: aus dem Projektordner `python doku/vorschau/quellen/oled.py`
  (braucht die Roboto-Schrift, die nach dem Kompilieren unter `.esphome/font/` liegt).

Die Bilder `*_kopieren`, `*_gruppen`, `*_standschutz` (2026-12-24), `*_flasche`, `*_entleeren` (2026-12-30) und `*_einschleichen`, `*_kalibrieren`, `*_schlauch*` (2026-12-31) sind auf einem PC ohne SDL
entstanden: E32 aus dem echten Zeichencode, 4.3B aus der Seitenbeschreibung nachgebaut.
Beim nächsten Lauf von `host/erzeugen.sh` werden sie ersetzt.
