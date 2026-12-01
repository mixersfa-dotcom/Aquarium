# Vorschaubilder

Gezeichnet nach den Maßen, Farben und Schriften der Firmware, mit Beispielwerten.
Am echten Gerät kann das Bild leicht abweichen (z. B. Schriftbreite).

## Touch-Display Waveshare 4.3B (800 × 480)

| Datei | Seite |
|---|---|
| `display43b_start.png` | Startseite |
| `display43b_dosierung.png` | Dosierung |
| `display43b_einrichten.png` | Einrichtungs-Assistent, Schritt 2 |
| `display43b_licht.png`, `display43b_licht2.png` | Licht (oben und gescrollt, Mondkanal) |
| `display43b_lichtkanal.png` | Einstellungen eines Lichtkanals |
| `display43b_mond.png` | Mondlicht |
| `display43b_optionen.png` | Optionen |
| `display43b_hilfe.png` | Hilfe mit QR-Code |
| `e32r40t_start.png` | gleicher Stil auf dem bisherigen Display (480 × 320) |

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

- Display: `quellen/start.html` und `quellen/seiten.html` im Browser öffnen
  (800 × 480, Bildschirmfoto).
- OLED: aus dem Projektordner `python doku/vorschau/quellen/oled.py`
  (braucht die Roboto-Schrift, die nach dem Kompilieren unter `.esphome/font/` liegt).
