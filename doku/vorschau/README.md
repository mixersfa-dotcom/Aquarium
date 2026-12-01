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

## OLED der Dosierpumpe (128 × 64, 1 Bit)

Pixelgenau mit der Schrift der Firmware (Roboto 11 px) gezeichnet, 6-fach vergrößert.

| Datei | Zustand |
|---|---|
| `oled_uebersicht.png` | alle Zustände auf einen Blick |
| `oled_normal.png` | bereit |
| `oled_dosiert.png` | Kanal 3 dosiert, Kanal 4 aus |
| `oled_notaus.png` | Not-Aus |
| `oled_keinezeit.png` | keine gültige Uhrzeit |
| `oled_grosse_mengen.png` | Grenzfall große Mengen (passt noch: 109 von 128 Pixeln) |

## Neu erzeugen

- Display: `quellen/start.html` und `quellen/seiten.html` im Browser öffnen
  (800 × 480, Bildschirmfoto).
- OLED: in `quellen/oled.py` den Pfad zur Roboto-Schrift eintragen (liegt nach
  dem Kompilieren unter `.esphome/font/`), dann `python quellen/oled.py`.
