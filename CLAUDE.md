# Aquarium-Steuerung mit ESP32 und ESPHome

Dieses Projekt steuert ein Aquarium: eine mehrkanalige Dosierpumpe für Dünger und eine Lichtsteuerung, die sich nach dem Wetter eines frei wählbaren Ortes richtet. Alles muss lokal auf den ESP32 laufen. Home Assistant ist eine Schnittstelle, keine Voraussetzung.

Sprache: Antworten, Kommentare und Entitätsnamen auf Deutsch.

## Geräte (mindestens drei ESP32)

1. **Dosierpumpe** (ESP32): 4 Kanäle (mindestens 3), je eine **Schlauchpumpe** (Peristaltik) an einem Schrittmotor **NEMA 17 flach** mit Treiber TMC2209. Zusätzlich ein Status-LED-Display am Modul.
   - Controller (laut Nutzer, 2026-11-29): **ESP32-WROOM-32U** mit externer 2,4-GHz-Antenne (U.FL). Gleicher Chip und gleiche GPIOs wie ESP32-WROOM-32, in ESPHome `board: esp32dev`. Die Antenne muss angeschlossen sein, bevor das Gerät funkt.
   - Board (laut Nutzer, 2026-12-01): **ESP32-WROOM-32U DevKitC V4** aus dem 3er-Pack (wie bei der Lichtsteuerung). Schaltplan und Lochraster-Layout der Pumpe (Europlatine 160 × 100 mm): `doku/verkabelung-dosierpumpe.md`.
   - **Gehäuse-Entwurf (2026-12-07):** `cad/dosierpumpe_ansicht_erzeugen.py`, Zeichnung `cad/bilder/dosierpumpe-zeichnung.pdf`. Mindestens 28 mm zwischen den Pumpenköpfen (Achsabstand 85), weil die Verriegelung rechts sitzt und der Deckel nach oben aufklappt (24 mm über dem Kopf). Die Bedienleiste mit OLED und Not-Aus ist 15 mm eingerückt und beginnt 27 mm über den Köpfen. Gestaltung wie die Displayhalter. Zwei Hälften je 176 × 158 × 85 mm, weil der Drucker 256 × 256 × 256 mm Bauraum hat. Netzteil-Buchse im Boden links, Stecker von unten. Druckmodell `cad/dosierpumpe_gehaeuse_erzeugen.py` (Entscheidung des Nutzers 2026-12-07, aufgebaut wie die Displayhalter): Frontteil (Köpfe, Motoren, Bedienleiste, DC-Buchse) und Rückteil (Pumpenplatine 150 × 100, Lochbild 142 × 92) trennen sich an der Schattenfuge (y = 60). Das Rückteil wird von hinten mit 8 × M3 in Einschmelzmuttern geschraubt. Für den Druck ohne viel Stützmaterial (2026-12-07): Frontplatte (15 mm tief, Trennung bündig mit der Bedienleiste, von innen an Laschen geschraubt) und die zwei Schwalbenschwanz-Sockel (Maße wie beim Display, von innen durch die Rückwand geschraubt) sind eigene Teile, zusammen 8 Druckteile plus Halter. Wandhalter oder Tischständer, der Tischständer ist höhenverstellbar (2026-12-07: Unterteil + Schiebeteil, 2 Rändelschrauben M4, Pumpe 45 bis 105 mm über dem Tisch). Kabel zwischen Front und Platine bekommen Stecker. STL `cad/stl/pumpe2-*.stl`, STEP für SolidWorks und andere CAD-Programme `cad/step/pumpe2-*.step` (je Teil und `pumpe2-gesamt.step`). **Freigegeben 2026-12-22:** im Rückteil links sitzen Sicherungshalter (Seitenwand, Kabel an F1 gelötet), Halter fürs Uhrmodul ZS-042 über der Platine und die Antenne **innen** unter der Platine (offene Gabel, höchstens 120 mm). Tropfrille vorn unten (hinten 45°) und um die DC-Buchse. Bilder `cad/bilder/pumpe2-innen.png`, `pumpe2-aussen.png`. `cad/pumpengehaeuse_erzeugen.py` hat noch den alten Achsabstand 68. Neu bauen: `python cad/dosierpumpe_zeichnung_bauen.py`.
   - **Alternatives Gehäuse (freigegeben 2026-12-29):** eigener Ordner `cad/pumpengehaeuse-neu/` (Skripte, STL, Bilder, Anleitung): Magnethauben, 352 × 110 × 158 mm, noch nicht gedruckt. `pumpe2` bleibt das Hauptgehäuse. Bilder immer in allen drei Farbvarianten.
   - **Flaschenhalter (freigegeben 2026-12-30):** `cad/flaschenhalter_erzeugen.py`, 4 Plätze unter der Pumpe für Masterline (Ø 88 × 240 mm) und mit Einsatzring Aqua Rebell (Ø 80 × 270 mm). Pumpenunterkante ca. 350 mm über der Stellfläche.
   - OLED (bestellt): 0,96" SSD1306 **zweifarbig** – obere 16 Pixelreihen gelb (Zustand, Uhrzeit), untere 48 blau (Kanäle).
   - **OLED-Schutz gegen Einbrennen (gebaut 2026-12-30, noch nicht am Gerät getestet):** Das OLED geht an, wenn das Touch-Display angeht, und 10 min später aus (fest). Läuft ein Motor, bei Not-Aus, Treiberfehler oder fehlender Uhrzeit bleibt es an. Der Bildschirmzustand steckt im Lebenszeichen `puls` (2 = an, 1 = aus), Substitution `bild_an` je Display.
   - Motordaten (bestätigt 2026-11-29): 42 × 23 mm, 2-phasig, 4 Leitungen, Haltemoment 0,16 Nm, 1,8° (200 Schritte/Umdrehung), 3,6 V / 1,0 A, Wicklungswiderstand 3,6 Ω.
   - Treiber: **BIGTREETECH TMC2209 V1.3** (Messwiderstand 0,11 Ω), per UART angesteuert. Treiberstrom: nie über 1,0 A einstellen. 16 Mikroschritte. Die UART-Einstellung wird vor jedem Lauf geschrieben und zurückgelesen. Ohne Bestätigung wird nicht gepumpt, weil sonst MS1/MS2 die Mikroschritte bestimmen (Kanal 1 würde doppelt so viel fördern).
   - Die Pumpen können in beide Richtungen fördern. Trotzdem gibt es pro Kanal eine Einstellung für die Drehrichtung.
   - Verkabelung **bestätigt am 2026-11-29**, Details in `doku/verkabelung-dosierpumpe.md`:

     | Funktion | GPIO |
     |---|---|
     | EN aller TMC2209 (gemeinsam, low = an, 10 kΩ Pull-up) | 13 |
     | Kanal 1 STEP / DIR | 25 / 26 |
     | Kanal 2 STEP / DIR | 27 / 33 |
     | Kanal 3 STEP / DIR | 32 / 4 |
     | Kanal 4 STEP / DIR | 18 / 19 |
     | TMC-UART TX (über 1 kΩ) / RX, Adressen 0–3 über MS1/MS2 | 17 / 16 |
     | I2C SDA / SCL: OLED SSD1306 (0x3C) und RTC DS3231 (0x68) | 21 / 22 |
     | WS2812 Daten (4 LEDs, eine pro Kanal) | 23 |
     | Not-Aus-Taster (Öffner gegen GND, 10 kΩ Pull-up, High = Not-Aus) | 34 |
     | Reserviert für RS485 TX / RX | 14 / 35 |
2. **Lichtsteuerung** (ESP32): **11 PWM-Kanäle** (festgelegt 2026-12-01, Kanal 8–11 Reserve; jeder Kanal kann an einen anderen gekoppelt werden), Tagesverlauf mit Dimmung nach aktuellen Wetterdaten.
   - Firmware `lichtsteuerung.yaml` (Stand 2026-12-01).
   - **Festgelegt (2026-12-01):** 12-V-LED-Streifen, **gerechnet mit 30 W pro Kanal** (2,5 A, zusammen 330 W). Pro Kanal ein MOSFET **IRLB8721**, selbst auf einer Europlatine 160 × 100 mm gelötet (100 Ω GPIO→Gate, 10 kΩ Gate→GND). ESP32 und Step-down sitzen daneben, der ESP32 hängt über Stecker J1 daran. +12 V zu den Streifen über Kfz-Sicherungsverteiler (11 × 4 A, dazu 1 A für den Step-down), Hauptsicherung 40 A, Netzteil mind. 400 W. Schaltplan und Lochraster-Layout: `doku/verkabelung-lichtsteuerung.md`.
   - **Board (festgelegt 2026-12-01):** **ESP32-WROOM-32U DevKitC V4** (USB-C, externe Antenne), in ESPHome `board: esp32dev`. Die Antenne muss angeschlossen sein, bevor das Gerät funkt.
   - **Pins (festgelegt 2026-12-01):** Kanal 1–11 = GPIO 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32. PWM 1 kHz. GPIO 13/14 = I²C (SDA/SCL) der Strommessung, Stecker J5 (2026-12-14). Frei: GPIO 4, 33 sowie die Eingänge 34, 35, 36, 39.
   - Wetterort: Das Display sucht den Ort per Namen (Open-Meteo-Ortssuche) und sendet die Koordinaten per ESP-NOW. In Home Assistant können die Koordinaten auch direkt gesetzt werden.
3. **Touch-Display** (fertiges ESP32-Touch-Display-Board mit eigenem Controller): zeigt Werte der beiden anderen Geräte an und nimmt Eingaben entgegen. Der Ort für die Wetterdaten wird über Display bzw. Tastatur eingegeben.
   - **Neu (Entscheidung 2026-12-01): Waveshare ESP32-S3-Touch-LCD-4.3B** (IPS, Typ B), Oberfläche mit **LVGL** (siehe unten). Bestellt am 2026-12-01, **geliefert und erstmals geflasht am 2026-12-09** (USB, COM13).
   - Firmware `touch-display-43b.yaml` (läuft am Gerät seit 2026-12-09: WLAN und ESP-NOW zu Pumpe und Licht gehen; Bedienung noch nicht durchgeprüft). **PSRAM für malloc ist Pflicht** (`sdkconfig_options` in der YAML): ohne sie scheitert das WLAN mit ESP_ERR_NO_MEM und lange Texte stürzen ab. Aufbau: `packages/display43b/` mit `hardware.yaml`, `einstellungen.yaml`, `funk.yaml`, `oberflaeche.yaml`, Logik in `include/bedienung.h`. Stil laut Vorschau: dunkel, Karten, Türkis als Akzent. Gleicher Gerätename `aquarium-display` wie das alte Display: es darf nur eines laufen. **Nach einem Wechsel zwischen E32 und 4.3B Pumpe und Lichtsteuerung neu starten** (2026-12-09): sie merken sich den Rolling Code des alten Displays im RAM und verwerfen sonst alle Pakete des neuen („Rolling code … is old“, Status rot, Freigabe kommt nicht an).
   - **Bildspringen (behoben 2026-12-30, nur 4.3B, laut Nutzer am Gerät bisher ruhig):** Der RGB-Treiber füllt alle 0,67 ms einen Zwischenpuffer (2 × 10 Zeilen) aus dem PSRAM. Beim Flash-Schreiben ist sonst der Cache aus, das Nachfüllen fällt aus und das Bild springt. Deshalb `execute_from_psram` (Schalter `bild_xip`), dazu zum Testen `bild_takt` und `flash_intervall` in `touch-display-43b.yaml`. **`CONFIG_LCD_RGB_RESTART_IN_VSYNC` nicht einschalten:** in ESP-IDF 5.5.6 wird damit der Pufferzähler nicht mehr zurückgesetzt, `CONFIG_LCD_RGB_ISR_IRAM_SAFE` nicht ohne `bild_xip` (Absturzgefahr).
   - **Gestaltungsregeln (Prüfung nach Apple-Richtlinien, 2026-12-04), beide Varianten:** Text mindestens 4,5 : 1 Kontrast (Haupttaste `#13706A`, Kanalfarben als Schrift über `bedienung::lesbar()` aufgehellt). Rot nur für den Not-Aus, Abbrechen ist eine normale Taste. Unterseiten: Verlassen („Zurück“/„Abbrechen“) unten links, Bestätigen unten rechts, im Assistenten „Schritt zurück“ in der Mitte. Zustände nie nur über Farbe (Ring über der Obergrenze: Warnzeichen und „über Grenze“). 4.3B: Text mindestens 18 px (14 px nur für graue Überschriften in Großbuchstaben), Tasten mindestens 44 px hoch. Einzeilige Labels mit `long_mode: dot` brauchen eine feste Höhe. Seitenwechsel: `bedienung::seite_jetzt()` statt `lv_screen_active()` (on_load kommt beim Start des Wechsels).
   - **Vorschaubilder aus der echten Firmware:** `doku/vorschau/host/erzeugen.sh` baut beide Oberflächen mit ESPHome `host` + SDL und fotografiert sie. Nach Änderungen an der Oberfläche neu erzeugen.
   - **Blockdiagramm der Seiten** `doku/seiten.md` (Mermaid, beide Varianten): nach jeder Änderung am Display neu erstellen (Vorgabe des Nutzers, 2026-12-14).
   - **Ersteinrichtung (gebaut 2026-12-22, noch nicht am Gerät getestet), beide Varianten:** Inhalt der Schritte in `include/ersteinrichtung.h` und `packages/ersteinrichtung.yaml` (gemeinsam), WLAN-Suche und -Wechsel in `include/wlan_wahl.h`. Startet nur auf einem neuen Display von selbst, sonst über Optionen > Geräte und Funk (4.3B) bzw. Optionen > Hilfe (E32). Öffnet die vorhandenen Seiten; solange `assi_offen` gilt, führen deren Rückwege in die Einrichtung. Aktiviert keinen Kanal und setzt keine Tagesmenge, die Kalibriersperre setzt die Pumpe durch. Nach jedem WLAN-Wechsel startet das Display neu (ESP-NOW-Kanal). Das WLAN gilt nur fürs Display und nach geänderter Firmware wieder aus `secrets.yaml`. Passwort nie ins Log.
   - Hilfeseite (Fragezeichen oben rechts): QR-Code auf `doku/anleitung.md` (Adresse in der Substitution `hilfe_url`) und Kurzanleitung. Die Anleitung bei Änderungen an der Bedienung mitpflegen.
   - SD-Karte wird nicht gebraucht (Einstellungen im Flash).
   - SD-Karte bleibt vorerst ungenutzt (bestätigt 2026-12-03). Vor einer Nutzung prüfen, ob eine SD-Komponente beim 4.3B mit dem CS über den IO-Expander (EXIO4) funktioniert. ESPHome hat keine offizielle SD-Komponente.
   - **Speicher-Diagnose (2026-12-03):** `packages/speicher_diagnose.yaml` (freier Speicher, größter freier Block, Minimum seit Start) ist in beide Display-Varianten eingebunden.
   - Bildschirm geht nach einstellbarer Zeit aus (Hintergrundbeleuchtung nur an/aus). Die erste Berührung weckt nur, außer auf der Stelle des Not-Aus-Knopfs: dort löst sie den Not-Aus sofort aus.
   - Symbolschrift `fonts/materialdesignicons-webfont.ttf` liegt im Projekt (Lizenz daneben), weil GitHub-Downloads beim Bauen in der Cloud gesperrt sind.
   - Bisher: **LCDWIKI 4.0" ESP32-32E, Variante E32R40T** (`touch-display.yaml`). Bleibt dauerhaft als günstige Variante neben dem 4.3B (teure Variante), Entscheidung des Nutzers 2026-12-06.
   - **Gehäuse (SolidCraft, 2026-12-06/07):** 4.3B `cad/display43b_erzeugen.py`, E32 `cad/display_e32_erzeugen.py` (mit Stiftköcher). Gleiche Gestaltung und gleiche Schnellaufnahme (Schwalbenschwanz) für Wandhalter und Tischständer. Gehäuseänderungen in beiden Skripten nachziehen. 4.3B: Aussparung um den USB-Stecker (44 mm breit, 8 mm tief, bis zur Rückseite offen, 2026-12-22); beim E32 nicht nötig, dort sitzt die Buchse nur ca. 3 mm tief. Rahmenhalter nur fürs 4.3B (freigegeben 2026-12-30): Sattel für den hinteren Aquarienrahmen (21 mm dick), Maße `SATTEL_*`/`SCHENKEL_*` im Skript.

### Touch-Display Waveshare ESP32-S3-Touch-LCD-4.3B (neu)

Quelle: offizieller Schaltplan `ESP32-S3-Touch-LCD-4.3B-Sch.pdf` und Beispiele im Repository waveshareteam/ESP32-S3-Touch-LCD-4.3B (gelesen 2026-12-01). Nur diese Pins verwenden.

- Modul: ESP32-S3-WROOM-1-N16R8 (16 MB Flash, 8 MB Octal-PSRAM). WLAN vorhanden, ESP-NOW möglich.
- Display: 4,3", 800 × 480, RGB parallel 16 Bit, Pixeltakt 16 MHz. Die Pins entsprechen dem ESPHome-Modell `ESP32-S3-TOUCH-LCD-4.3` (`mipi_rgb`): DE 5, HSYNC 46, VSYNC 3, PCLK 7, R 1/2/42/41/40, G 39/0/45/48/47/21, B 14/38/18/17/10.
- I2C (Touch, IO-Expander, RTC): SDA = IO8, SCL = IO9.
- Touch: GT911 kapazitiv, IRQ = IO4, Reset = EXIO1.
- IO-Expander: CH422G (I2C). EXIO0 = DI0, EXIO1 = Touch-Reset, EXIO2 = Hintergrundbeleuchtung an/aus (DISP), EXIO3 = LCD-Reset, EXIO4 = SD-CS, EXIO5 = DI1. OD0/OD1 = DO0/DO1.
- **Hintergrundbeleuchtung nur an/aus** (über EXIO2), laut Schaltplan nicht per PWM dimmbar.
- RS485 (isoliert): RXD = IO43, TXD = IO44. Das sind die Pins von UART0, das Log läuft deshalb über USB (USB-Serial-JTAG).
- CAN (isoliert): TX = IO15, RX = IO16.
- USB: IO19/IO20 (USB-C).
- SD-Karte: MOSI IO11, SCK IO12, MISO IO13, CS über EXIO4.
- RTC PCF85063A am I2C-Bus, Interrupt IO6.
- Versorgung: VIN über Schraubklemme, Schaltregler SY8293 auf 5 V, Schutzdiode SMAJ36CA. 12 V passen.
- Freie GPIOs: praktisch keine. Nutzbar wären IO15/IO16, wenn CAN nicht gebraucht wird.

### Touch-Display E32R40T (bisher, bestätigt)

Quelle: Handbuch CR2025-MI3275 und http://www.lcdwiki.com/4.0inch_ESP32-32E_Display (Abschnitt 4.2). Nur diese Pins verwenden, nichts anderes annehmen.

- Controller: ESP32-WROOM-32E, 4 MB Flash, **kein PSRAM**. Ein Vollbild-Puffer mit 16 Bit passt nicht in den Speicher.
- Display: ST7796S, 320×480, 4-Draht-SPI. CS = IO15, DC = IO2, Reset = EN (gemeinsam mit dem ESP32-Reset, kein eigener Pin). Hintergrundbeleuchtung = IO27 (high = an, PWM möglich).
- Touch: XPT2046, resistiv, am selben SPI-Bus wie das Display. CS = IO33, IRQ = IO36 (low bei Berührung). Die Kalibrierung wird am Gerät ausgemessen.
- SPI-Bus für Display und Touch: SCLK = IO14, MOSI = IO13, MISO = IO12.
- RGB-LED (gemeinsame Anode, low = an): Rot = IO22, Grün = IO16, Blau = IO17.
- BOOT-Taste: IO0.
- MicroSD: CS = IO5, SCK = IO18, MOSI = IO23, MISO = IO19.
- SPI-Stecker: CS = IO21, die übrigen Pins teilt er mit der SD-Karte.
- I2C-Stecker: SCL = IO25, SDA = IO32.
- Audio (FM8002E): Enable = IO4 (low = an), DAC = IO26.
- Akkuspannung: IO34 (ADC, Teiler 1:2).
- Freie Pins: IO35 und IO39, beide nur als Eingang nutzbar.

### Leiterplatten (2026-12-01, KiCad 10)

**Hardware eingefroren (Entscheidung des Nutzers 2026-12-29):** Lichtplatine (**THT**, 2 oz) und Strommess-Platine (SMD), beide Rev A, sind bestellt, die Pumpenplatine Rev A ist gebaut. An allen drei Platinen wird nichts mehr geändert: keine Pins, Bauteile, Leiterbahnen oder Stecker, `pcb/*_pcb.py` nicht mehr anfassen. Ab jetzt nur noch Software; Probleme und Wünsche zuerst in der Firmware lösen. Die Pinbelegung der Firmware muss zu Rev A passen (geprüft 2026-12-29).

Zwei geroutete Platinen in `pcb/` (Anleitung `pcb/README.md`), je in THT (Selbstlöten) und SMD (Hersteller bestückt). Dazu die **Strommess-Platine** der Lichtsteuerung (`pcb/strom_pcb.py`, 158 × 46 mm, nur SMD, 11 × INA226 + Shunt 20 mΩ, J1 1:1 an J5; Entscheidung des Nutzers 2026-12-15). Eigene Stückliste aller Platinenteile der Lichtsteuerung: `doku/stueckliste-lichtplatine.md` (mitpflegen). Der ESP32-DevKitC V4 steckt auf der Platine. Dosierpumpe 150 × 100 mm, 1 oz; Lichtsteuerung 160 × 100 mm, **2 oz**. Sie entstehen aus Skripten (`pumpe_pcb.py`, `licht_pcb.py`, Freerouting, `pruefen.py`, `fertigung.py`). DRC: 0 echte Verstöße. Änderungen an Pins oder Bauteilen immer in den Skripten machen und die Platinen neu erzeugen, Stückliste mitpflegen. Das Lochraster-Layout in `doku/` bleibt als Alternative.

## Architektur

- Firmware: ESPHome, ein YAML pro Gerät, gemeinsame Teile als Packages.
- Jedes Gerät läuft mit seinem Zeitplan auch dann weiter, wenn WLAN, Home Assistant oder die anderen Geräte ausfallen. Die Uhrzeit kommt per NTP.
- **Uhrzeit der Dosierpumpe (festgelegt 2026-11-29):** Zusätzlich ein RTC-Modul **DS3231** mit Batterie am I2C-Bus der Pumpe. Es wird bei jeder NTP-Synchronisierung nachgestellt und liefert die Uhrzeit, wenn nach einem Neustart kein WLAN da ist.
- **Kommunikation zwischen den Geräten (festgelegt 2026-11-29):** **ESP-NOW**, also direkter Funk zwischen den ESP32 ohne Router. Display, Dosierpumpe und Lichtsteuerung tauschen Werte und Befehle darüber aus. Rückfallebene, falls ESP-NOW unzuverlässig ist: RS485 per Kabel. Die Pins dafür bleiben reserviert (Display: IO25/IO32 am I2C-Stecker, Pumpe: GPIO 14/35). USB scheidet aus, weil die Boards keinen USB-Host haben.
  - Kopplung: automatisch über den Gerätenamen im Paketkopf (`include/funk.h`, Namespace `kopplung`). Beim Nachbau werden keine MAC-Adressen eingetragen. Die MACs stehen auf dem Display unter Optionen > Geräte und Funk und an der Pumpe als Diagnose-Entitäten.
  - Umsetzung: ESPHome `espnow` + `packet_transport` (Broadcast, verschlüsselt mit `espnow_schluessel` aus secrets.yaml, Rolling Code, Ping-Pong als Verbindungsstatus). Not-Aus und Freigabe vom Display gehen als **steigende Zähler** an die Pumpe, nie als Ein/Aus-Zustand. Das Display zeigt den Not-Aus-Zustand, den die Pumpe meldet. Texte (Lösungsnamen, Wetterort) kann `packet_transport` nicht übertragen. Die Lösungsnamen liegen deshalb weiter auf dem Display.
- Schnittstelle nach außen: ESPHome-native API. Alle Sollwerte, Zähler und Schalter erscheinen in Home Assistant als Entitäten. MQTT ist optional und kommt später dazu, falls nötig.
- **Display als Zentrale (festgelegt 2026-12-02):** Das Display ist die zentrale Stelle für Eingaben. Es überträgt alle Werte per ESP-NOW an die zuständigen Geräte und sammelt deren Status ein. Sollwerte und Alarmgrenzen liegen auf dem Display und zusätzlich in den jeweiligen Geräten, das Display ist die führende Stelle. Jedes Gerät läuft mit den gespeicherten Werten weiter, wenn das Display ausfällt. Harte Sicherheitsgrenzen setzt immer das jeweilige Gerät selbst durch.
- **Signalstärke (gebaut 2026-12-25):** WLAN (zum Router) und Funk (ESP-NOW zwischen den Geräten) getrennt, Stufen und Farben in `include/empfang.h` (App: `app/lib/stil.dart`, gleich halten): ab −60 dBm sehr gut (grün), ab −75 gut (gelb), darunter schwach (orange), kein Rot. Messung in `packages/empfang.yaml` (beide Displays), Pumpe–Licht misst die Pumpe.
- **Funkwache und Befehlsbestätigung (gebaut 2026-12-27):** Anlass war, dass die Pumpe alle Befehle verwarf, wahrscheinlich weil das alte E32 (gleicher Name, höherer Rolling Code) kurz am Strom war. `include/funkwache.h`, `packages/funkwache.yaml` (Pumpe und Licht): Display zu hören, aber 2 min nichts angenommen → Neustart (Pumpe nie bei laufendem Motor), hilft er nicht: Push, nächster Versuch nach 6 h. Die Pumpe meldet die gesehenen Zähler zurück (`ok_*`), fehlt das 10 s: „Befehl nicht angekommen“ (beide Displays, App). Ein unbestätigter Pumpenstart (Art 6, 8) wird zurückgezogen, damit er nie verspätet losläuft. Spuren der Pumpe: `packages/pumpe_spuren.yaml` („Letzter Neustart“, „Letzter Fehler“). **Pumpe, Licht und Display zusammen aktualisieren.**
- **Doppelfunk (Entscheidung des Nutzers 2026-12-29: Display im Wohnzimmer, Pumpe und Licht im Schuppen):** ESP-NOW bei gutem Empfang (ab −75 dBm), sonst dieselben verschlüsselten Pakete zusätzlich per UDP über das Heimnetz (Port 18612), zurück nach 1 min gutem Funk. Not-Aus und Freigabe immer sofort über beide Wege. Baustein `components/doppelfunk/` (Umschaltung in `pfad.h`), `packages/doppelfunk.yaml`; in `packet_transport` steht deshalb `platform: doppelfunk`. Jeder Partner, zu dem gesendet wird, muss unter `providers` stehen. Alle Geräte im selben Netz, **Pumpe, Licht und Display zusammen aktualisieren.**
- **Kein HTTP zwischen den Geräten (2026-12-03):** Eine Übertragung per HTTP mit Passwort pro Gerät wurde verworfen. Untereinander nur ESP-NOW und UDP (siehe Doppelfunk).
- Wetterdaten holt das Lichtgerät selbst per HTTP von einem Dienst ohne API-Schlüssel (z. B. Open-Meteo). Der Ort ist einstellbar.
- Home Assistant ist für Claude noch nicht erreichbar. Entitäten und Konfiguration daher so bauen, dass sie ohne Zugriff getestet werden können.

## Dosierlogik (festgelegt)

- Pro Kanal gibt es eine **Tagesmenge X (ml)**. Sie wird auf mehrere Dosierzeiten verteilt: Menge pro Gabe = X geteilt durch die Anzahl der Dosierzeiten.
- X darf **weder überschritten noch unterschritten** werden. Rundungsreste gehören in die letzte Gabe des Tages.
- Vorerst gibt es **nur Tagesdosierungen** (z. B. Eisen, Mangan, weitere Dünger). Wöchentliche Dosierungen sind zurückgestellt (Entscheidung 2026-11-29) und werden nicht gebaut, bis der Nutzer es anders sagt.
- Die **Obergrenze der Tagesmenge pro Kanal ist einstellbar** (nicht fest einprogrammiert, insbesondere nicht fest bei 200 ml).
- Der Helfer „Maximale Tagesmenge (ml)“ muss gegen versehentliches Erhöhen gesichert sein. Umsetzung: In Home Assistant nur nach „Obergrenzen entsperren“ (60 s). Am Display nur über eine ausdrückliche Rückfrage („Obergrenze anheben? … Ist die Menge richtig?“ → „Ja, anheben“). Der Assistent schlägt dabei die auf ganze ml aufgerundete Tagesmenge vor.
- **Wassertyp (festgelegt 2026-11-30):** Am Display unter Optionen > Aquarium umschaltbar zwischen **Süßwasser** und **Seewasser**.
  - Süßwasser: Assistent fragt Netto-Wassermenge, Empfehlung und Gaben pro Tag. Die Empfehlung bezieht sich auf **1 l, eine frei wählbare Menge (z. B. 33 l, Start 10 l) oder 100 l**. Die Obergrenze wird nur nach Rückfrage angehoben.
  - Beide Assistenten fragen außerdem das **Zeitfenster** (erste und letzte Gabe, in 30-Minuten-Schritten). Die Gaben werden gleichmäßig dazwischen verteilt, bei 1 Gabe gibt es nur eine Uhrzeit.
  - **Netto-Wassermenge für alle Kanäle (2026-12-06):** liegt in der Pumpe (Zahl „Netto-Wassermenge“), wird per ESP-NOW gemeldet (`wasser_s`, je Kanal `mpl_s_k*` = ml pro Liter oder −1) und vom Display als Art 11 gesendet (`packages/wasser_funk.yaml`, `include/wasser.h`). Einstellbar unter Optionen > Aquarium (beide Displays, App), vorher Rückfrage mit Wirkung je Kanal. Obergrenze wird nie angehoben, darüber bleibt die alte Tagesmenge. Assistenten füllen den Wert vor („gilt für alle Kanäle“).
  - Seewasser: keine Wassermenge und keine Empfehlung. Der Assistent fragt die **Tagesmenge direkt** und die Gaben pro Tag. Die **Obergrenze wird automatisch auf die Tagesmenge gesetzt** (Entscheidung des Nutzers). Sie schützt damit weiter vor Fehlern im Zeitplan, nicht aber vor einer falsch eingegebenen Tagesmenge. Die Zusammenfassung fragt deshalb „Ist die Menge richtig?“.
- **Einzelgabe und Dosierzeit relativ zu Licht-an (festgelegt 2026-12-03):** Pro Kanal ist eine Einzelgabe möglich (1 Gabe pro Tag, die ganze Tagesmenge auf einmal). Statt einer festen Uhrzeit kann die Gabe relativ zu Licht-an liegen, z. B. „10 Minuten vor Licht-an“, und folgt dann automatisch der Licht-an-Zeit der Lichtsteuerung.
  - **Licht-an** = Beginn des Sonnenaufgangs, also der Moment, in dem der erste Lichtkanal über 0 % geht (nicht das Erreichen der vollen Helligkeit).
  - Anlass: MasterLine Carbo. Laut Etikett „darf nur täglich dosiert werden, vor Einschalten des Lichts“. Dieser Kanal bekommt eine Einzelgabe 10 Minuten vor Licht-an.
  - Die Pumpe merkt sich die zuletzt bekannte Licht-an-Zeit im Flash und dosiert danach weiter, wenn Display oder Lichtsteuerung ausfallen.
  - Wird die Licht-an-Zeit verschoben, nachdem die Gabe des Tages schon gelaufen ist, gibt es keine zweite Gabe. „Heute gedosiert“ und die harte Obergrenze gelten unverändert.
- **Kanal ein/aus am Display:** Kanal-Menü > „Kanal deaktivieren“ wirkt sofort. „Kanal aktivieren“ nur nach Rückfrage.
- **Kanalfarben am Display:** Kanal 1 Hellblau, 2 Violett, 3 Türkis, 4 Pink. Deaktivierte Kanäle erscheinen abgeschwächt.
- **Kalibrierung (festgelegt):** Pro Kanal ein Testlauf, der laut aktuellem Kalibrierwert z. B. 10 ml fördert. Der Nutzer misst die echte Menge und gibt sie ein, daraus wird „Schritte pro ml“ neu berechnet.
- **Dosiergeschwindigkeit (festgelegt 2026-12-04):** Pro Kanal drei Stufen: langsam 7,5, mittel 18,75, schnell 37,5 U/min (Start: schnell). Gilt für Gaben, Füllen und Kalibrierlauf. **Jede Stufe hat eine eigene Kalibrierung.** Nach einem Wechsel wird nur neu kalibriert, wenn für die Stufe noch kein Wert gespeichert ist; bis dahin dosiert der Kanal keine Gaben (Füllen und Kalibrierlauf gehen). Einstellbar am Display (Kanal-Menü) und in Home Assistant.
- **Einzelgabe vor Licht-an umgesetzt (2026-12-04):** Dosierzeit je Kanal „Uhrzeit“ oder „vor Licht-an“ (5–240 min). Die Pumpe holt Licht-an direkt von der Lichtsteuerung (ESP-NOW, Gerätename aquarium-licht).
- **Dosierzeiten und Zeitversatz (gebaut 2026-12-30, noch nicht am Gerät getestet):** `include/dosierzeiten.h` (gemeinsam für Pumpe und Displays), `packages/dosierzeiten_funk.yaml`. Seite „Dosierzeiten“ auf beiden Displays und in der App: Zeitleiste je Kanal, „gleichzeitig mit“ oder „zeitversetzt“. Zeitversatz aus/1–30 min liegt in der Pumpe (Start aus, Art 14): fallen Gaben zusammen, rückt der hintere Kanal nach hinten, Kanäle „vor Licht-an“ nie. Gemeldet werden weiter die eingestellten Zeiten ohne Versatz, sonst würde der Assistent ihn doppelt übernehmen. Wird der Versatz tagsüber kleiner, gilt der alte bis nach der offenen Gabe, damit keine als verpasst verfällt. Test: `test/dosierzeiten_test.cpp`.
- **Schlauchwechsel-Erinnerung (festgelegt):** Pro Kanal eine Erinnerung nach einer einstellbaren Anzahl **Tage** seit dem letzten Schlauchwechsel. Ein Knopf „Schlauch gewechselt“ setzt sie zurück. Das Datum wird im Flash gesichert. Startwert: 90 Tage.
- **Schlauch füllen/Ansaugen (festgelegt):** Ein eigener Befehl pro Kanal. Diese Menge zählt **nicht** zur Tagesmenge und hat eine eigene Begrenzung pro Befehl (Startwert 20 ml). Der Not-Aus stoppt auch das Füllen.
- **Gaben während Not-Aus (festgelegt 2026-11-29):** Eine Gabe, die während eines aktiven Not-Aus fällig war, gilt als verpasst und wird zur letzten Gabe des Tages addiert, sofern der Not-Aus bis dahin aufgehoben ist. Ist er zur Zeit der letzten Gabe noch aktiv, verfällt der Rest. Eine durch den Not-Aus abgebrochene, laufende Gabe zählt nur mit der tatsächlich geförderten Menge zu „heute gedosiert“.
- Not-Aus gibt es auch als großen Knopf auf dem Touch-Display. Er wird per ESP-NOW an die Pumpe gemeldet. Das ist kein Ersatz für den Not-Aus-Taster an der Pumpe selbst.

- **Gebaut 2026-12-14** (Ideenliste, Startwerte vom Nutzer):
  - **Einschleich-Rampe:** Erhöhung ab +20 % über 7 Tage in gleichen Schritten (`dosierung::rampe_menge`), Senkungen sofort, Anzeige „Einschleichen 3/7“. **Seite „Einschleichen“ (gebaut 2026-12-31, Pumpe und 4.3B geflasht, Dauer und Schwelle am Gerät getestet, „Neu starten“ noch nicht)** auf beiden Displays und in der App: Stand je Kanal, „Neu starten“ mit Rückfrage (Art 15, `rampe_neu`, von 0 aus, senkt die Menge nur), Dauer 0–30 Tage und Schwelle für alle Kanäle (Art 16). `include/einschleichen.h`, Test `test/einschleichen_test.cpp`. **Pumpe zuerst flashen.**
  - **Urlaub:** Dosierung (Start 50 %) und Licht (Start 70 %, nur dunkler) bis zu einem Enddatum (Tag seit 1970), Rückkehr von selbst mit ntfy, Restmengen-Prüfung. Am 4.3B unter Optionen, am E32 unter Licht > Mehr, App unter Optionen. Übertragung per Zähler (`packages/urlaub_funk.yaml`). Obergrenze bleibt.
  - **Lichtprofile:** 3 Sätze Kanal-Maxima in der Lichtsteuerung (`packages/licht_urlaub_profile.yaml`), Änderungen landen im aktiven Profil. **Farbtemperatur** (`include/farbtemperatur.h`) aus den Kanalfarben, Rot/Grün/Pink bleiben.
  - **Strommessung:** 11 × INA226 auf eigener Platine (0x40–0x4A, Shunt 20 mΩ) an GPIO 13/14, Stecker J5 (`packages/licht_strom.yaml`). Meldet „defekt“/„geht nicht aus“, Leistung in W. **24-h-Verlauf** (`packages/verlauf24.yaml`) im RAM des Displays.
  - **StallGuard** (`dosierung::sg_pruefen`): Schwelle „Blockade-Schwelle“, 0 = aus (Start), bei Blockade Kanal aus + ntfy. Nicht in der langsamen Stufe.
  - **Sicherung (App):** JSON über die Zwischenablage, ohne Kalibrierwerte. Dosiermengen werden nie zurückgeschrieben (sonst könnte die Obergrenze steigen).
  - StallGuard und INA226 sind ungetestet (keine Hardware).
- **Gebaut 2026-12-24** (Pläne vom Nutzer freigegeben; Pumpe, Licht und 4.3B am 2026-12-24 geflasht, E32 noch nicht, Funktionen am Gerät noch ungetestet):
  - **Standschutz** (`include/standschutz.h`, Ablauf in `include/dosierung.h`): je Kanal, Start aus, Standzeit 7 Tage (1–60). Erst zurück, dann gleich weit vor, langsam, fest **267 Schritte = 30°** (Pumpenkopf C90A mit 6 Rollen, laut Nutzer), nicht einstellbar. Einschalten nur am Display mit Rückfrage „Schlauchende über dem Wasser?“. Zählt nicht zu Tages- oder Restmenge, wird nie nachgeholt (nächste Gabe höchstens ca. 0,3 ml zu klein, nie zu groß). Test mit kurzen Zeiten: `esphome -s standschutz_tag_s 60 …`. Ein späterer Luftsensor muss den Standschutz ignorieren.
  - **Prüfsumme** (`include/pruefsumme.h`): Befehle an die Pumpe (`es_pruef`, `ur_pruef`) und alle Lichtmaxima (`lm_pruef`) gelten nur vollständig, sonst wartet der Empfänger auf die Wiederholung (5 s). **Pumpe, Lichtsteuerung und Display deshalb immer zusammen aktualisieren.** Neue Skripte an die Pumpe rufen `uebernahme_zaehlen` auf (`packages/pumpe_befehl.yaml`).
  - **Lichtkanal kopieren und Gruppen** (`include/lichtgruppen.h`, `packages/lichtgruppen.yaml`): nur Maxima, nie Zeiten. Höchstens 4 Gruppen, sie liegen auf dem Display.
  - Rechenlogik testen: `test/logik_test.cpp` (Aufruf im Kopf der Datei).

## Sicherheitsregeln für die Dosierung

- Harte Obergrenze pro Kanal, die nie überschritten wird, auch nicht durch einen Fehler im Zeitplan.
- Zähler „heute gedosiert“ pro Kanal, der einen Neustart überlebt (Werte im Flash sichern).
- Not-Aus-Schalter, der alle Kanäle sofort stoppt.
- Dosieren nur bei gültiger Uhrzeit: per NTP synchronisiert **oder** aus dem RTC-Modul DS3231. Eine RTC-Zeit gilt nur als gültig, wenn sie plausibel ist (Jahr ≥ 2026). Damit ist ausgeschlossen, dass ein frisch eingesetztes RTC ohne gestellte Uhr oder eines mit leerer Batterie auf eine Zeit wie 2000-01-01 springt und zur falschen Zeit dosiert. Ohne NTP und ohne gültige RTC-Zeit wird nicht dosiert.
- Manuelles Füllen/Ansaugen ist auch ohne gültige Uhrzeit erlaubt, weil es ein bewusster Handgriff ist und nicht zur Tagesmenge zählt.
- Pro Kanal eine Kalibrierung (Schritte pro ml), damit die Mengen stimmen.
- **Dünger-Behälter (festgelegt 2026-12-03):** Originalflaschen der Dünger (z. B. Aqua Rebell Makro Basic NPK, MasterLine Carbo 1000 ml, weiß und undurchsichtig). Der Ansaugschlauch (Silikon 6×4 mm) geht von oben durch den Deckel, ein Gewicht hält das Ende am Flaschenboden. Der Deckel braucht eine kleine Belüftungsöffnung.
- **Anbruchdatum (gebaut 2026-12-07):** „Neue Flasche eingesetzt“ speichert in der Pumpe das Datum (Tage seit 1970, `include/datum.h`). Nur Anzeige (Flaschen-Seite beider Displays, App, Home Assistant „Flasche angebrochen am“), **keine Grenze, keine Tage-Anzeige, kein Hinweis** (Entscheidung des Nutzers).
- **Restmengen-Zähler (gebaut 2026-12-04):** Restmenge pro Kanal im Flash, jede geförderte Menge wird abgezogen (Gaben, Füllen, Ansaugen, Kalibrierlauf). Sie ist eine Schätzung und sperrt das Dosieren nicht. Beim Flaschenwechsel Füllmenge am Display einstellen (Start 1000 ml, je Kanal gemerkt), „Neue Flasche eingesetzt“ setzt die Restmenge. Vorwarnung ab weniger als 10 Tagen (Restmenge geteilt durch Tagesmenge): am Display orange, in Home Assistant „Flasche bald leer“; Push über ntfy kommt mit den Alarmen.
- **Ansaugen nach Flaschenwechsel (gebaut 2026-12-04):** Start/Stopp per Taste (Display und Home Assistant), läuft schnell, höchstens „Ansaugen höchstens“ (Start 60 s, 10–300 s). Zählt nicht zur Tagesmenge, wird von der Restmenge abgezogen. Not-Aus stoppt, gültige Uhrzeit nicht nötig.
- **Entleeren (gebaut 2026-12-30, noch nicht an der Pumpe getestet):** wie Ansaugen, aber rückwärts in die Flasche (Art 13, Stopp Art 9, gleiche Zeitgrenze). Taste auf der Flaschen-Seite mit Rückfrage „Schlauchende über dem Wasser?“, in Home Assistant ohne Rückfrage. Der Kanal wird dabei ausgeschaltet (sonst zählen Gaben, die nur Luft fördern), nach dem Ansaugen von Hand aktivieren. Tages- und Restmenge bleiben. Ein späterer Luftsensor muss das Entleeren ignorieren. Test: `test/entleeren_test.cpp`.
- **Luft-im-Schlauch-Sensor (geplant, noch nicht gebaut):** pro Kanal ein Sensor am Ansaugschlauch zwischen Deckel und Pumpe. Meldet er beim Dosieren Luft (Flasche leer oder Schlauch herausgerutscht), stoppt die Pumpe den Kanal und sendet selbst einen ntfy-Alarm. Erster Test mit **DFRobot SEN0370 (XKC-Y26A-V)**, kapazitive Klemme für 6–10 mm Außendurchmesser, digitaler Ausgang, 3,3 V. Erst mit Wasser und echtem Dünger testen, dann einbauen. Plan B: Kupferfolien-Elektroden an ESP32-Touch-Pins. Braucht 4 digitale Eingänge an der Pumpe (wenige Pins frei, ggf. I²C-Pin-Erweiterung).
- **Dünger-Datenbank (gebaut 2026-12-05, `include/duenger.h`, Quellen im Kopf der Datei):** feste Tabelle in der Display-Firmware (beide Varianten) mit Dünger, Hersteller, Art, Dosierempfehlung laut Hersteller und Zeitregel (z. B. „Einzelgabe 10 Minuten vor Licht-an“). Werte sind nur Vorschläge, nur aus Etikett oder Herstellerangabe. Die Tagesmenge bestätigt der Nutzer, die harten Grenzen gelten immer.
- **Verpasste Gaben (festgelegt am 2026-11-29):** Eine verpasste Gabe wird nicht zu ihrer eigentlichen Zeit nachgeholt, sondern zur **letzten Gabe des Tages addiert**. Die letzte Gabe ist damit immer „Tagesmenge X minus heute gedosiert“ (deckt auch die Rundungsreste ab), begrenzt durch die harte Obergrenze. Ist die Zeit der letzten Gabe schon vorbei, wenn das Gerät wieder läuft, wird der **Rest verworfen**. Am nächsten Tag beginnt alles neu, es wird nichts übertragen.

## Lichtlogik

- 11 Kanäle, Helligkeit pro Kanal über den Tag. Ein Kanal kann an einen anderen gekoppelt werden und läuft dann genau wie dieser.
- Pro Kanal sind Name und Farbe am Display einstellbar (nur Anzeige, gespeichert auf dem Display). Name und Balken erscheinen in der Kanalfarbe. Bei „automatisch“ wird die Farbe am Namen erkannt (z. B. „Blau“ → blau).
- **Mondlicht (2026-12-01):** Ein Kanal kann als Mondkanal gewählt werden. Nachts leuchtet er nach der Mondphase (aus dem Datum berechnet, weltweit gleich; Wolken dimmen mit) oder mit fester Stärke. Optional läuft er tagsüber im normalen Tagesverlauf mit. Übergang weich mit der Tageskurve. Einstellbar am Display (Seite „Mondlicht“, Übernahme per Zähler wie bei den Kanälen) und in Home Assistant.
- Wetter (z. B. Bewölkung) dimmt das Licht, ohne die Kanalverhältnisse zu zerstören.
- **Tageslicht-Einstellungen (2026-12-06):** Tagesverlauf „Feste Zeiten“ oder „Wie am Wetterort“ (Start: Wetterort, Sonnenauf-/-untergang zur gleichen Uhrzeit hier), feste Zeiten Licht-an/-aus (30-min-Schritte, bei „Wetterort“ grau = nur ohne Wetterdaten), Dauer Auf-/Untergang, „Wolken dimmen um bis zu“ (Start **60 %**, also mindestens 40 % Helligkeit), **Zeitverschiebung** bei „Wetterort“ (−12…+12 h, 15 min, Start **+3:00 h**: der ganze Tag des Wetterorts samt Wetter kommt später, Dauer bleibt; Dosierung „vor Licht-an“ folgt). Einstellbar in App, beiden Displays (Seite „Tageslicht“) und Home Assistant. Übertragung per Zähler wie beim Mond (`packages/tageslicht_funk.yaml`).
- **Gewitter (gebaut 2026-12-07, Start: aus):** Gewittert es am Wetterort (WMO-Code 95–99 der Viertelstunde, Zeitverschiebung eingerechnet), dunkelt das Licht zusätzlich ab („Gewitter zusätzlich dunkler“, Start 20 %, über den Wetterfaktor) und am vollen Tag (nicht nachts, nicht bei Auf-/Untergang, nie beim Testlicht) blitzen die gewählten Kanäle: 1–3 Pulse à 50–150 ms, zufällige Abstände, höchstens „Blitze pro Stunde“ (Start 20), Stärke bezogen aufs Kanal-Maximum (Start 60 %). „Vorführen“ 60 s unabhängig vom Wetter. Logik `include/licht.h` (Namespace `gewitter`), 20-ms-Intervall in `lichtsteuerung.yaml`, Blitz-Kanal je Kanal in `packages/lichtkanal.yaml`.
- **Eingewöhnung (gebaut 2026-12-07):** Starthelligkeit (Start 50 %), Dauer (Start 28 Tage), optional „Beleuchtung anfangs“ (0 = normal, sonst h). Helligkeit steigt täglich linear auf 100 % (Kalendertage, Starttag im Flash), Ende von selbst mit ntfy. Kürzere Beleuchtung wird um die Tagesmitte gekürzt, Licht-an (`an_min`) verschiebt sich, die Gabe „vor Licht-an“ folgt. Mond, Wolken und Kanalverhältnisse bleiben.
  - Übertragung beider Programme per Zähler (`packages/licht_programme_funk.yaml`, je ein Zähler mit Aktion). Display 4.3B: zwei neue Knöpfe auf der Licht-Seite; E32: Reiter „Mehr“ (Reiter „Tageslicht“ heißt dort jetzt „Sonne“). App: Karten auf der Licht-Seite.
- **Echter Lichtverlauf (2026-12-05):** Das Display zeichnet alle 5 Minuten „Tageslicht“ auf (Flash, `app_verlauf`), App, 4.3B und E32 (Kachel „Licht“) zeigen ihn türkis über dem geplanten Verlauf.
- **Wetterort in anderer Zeitzone (gebaut 2026-12-04): „gleiche Uhrzeit, zeitversetzt“.** Um 10:00 hier gilt das Wetter von 10:00 Ortszeit am Wetterort. Die Lichtsteuerung holt alle 15 Minuten (und nach jeder Zeitsynchronisierung) die Bewölkung im Viertelstundenraster (Open-Meteo `minutely_15`, gestern bis morgen) und speichert den Tag mit dem Datum von hier. Zwischen den Viertelstunden wird weich übergeblendet. Diagnose-Sensor „Zeitunterschied Wetterort“.
- Bei Ausfall der Wetterdaten wird auf einen festen Standard-Tagesverlauf zurückgefallen.

## App (festgelegt 2026-12-02, gebaut 2026-12-05, Android und Windows getestet 2026-12-07)

- **Flutter**, zwingend eine gemeinsame Codebasis für Android und iPhone. **Zuerst nur Android**, die iPhone-Version ist zurückgestellt (braucht Mac mit Xcode oder Cloud-Build und ein Apple-Entwicklerkonto; der Entwicklungsrechner läuft mit Windows). **Windows-App (2026-12-06):** gleiche Codebasis, `app/windows/`, Fenster hochkant 420 × 820, `Lumidos.exe`. Installiert nach `%USERPROFILE%\Apps\Lumidos` (nicht AppData: die Claude-App leitet AppData in ihren eigenen Ordner um) mit Desktop-Verknüpfung, kein Installer. Bauen braucht Visual Studio 2022 mit C++ und den Windows-Entwicklermodus.
- **Nur im Heimnetz**, kein Zugriff von unterwegs.
- Die App spricht **nur mit dem Display** (Zentrale), nicht mit Pumpe oder Lichtsteuerung, und nicht über Home Assistant. Sie schreibt Werte an das Display und liest alle Statuswerte über das Display.
- **Schnittstelle: ESPHome-Web-Server** am Display (Version 3) mit Anmeldung Art **`digest`**, Live-Updates über `/events`. Benutzer und Passwort nur in `secrets.yaml` (`web_benutzer`, `web_passwort`). Umgesetzt in `packages/app_schnittstelle.yaml` (beide Display-Varianten): Werte über „App …“-Zahlen setzen, dann „App …“-Taste. Empfangene Werte von Pumpe und Licht gehen als JSON in „App Status Pumpe/Licht“ (interne Entitäten bleiben verborgen, auch das ntfy-Thema). App-Quellen in `app/` (Flutter 3.50, SDK unter `~/dev/flutter`, Android-SDK unter `~/dev/android-sdk`). Verworfen: native API (keine Dart-/Flutter-Bibliothek gefunden), MQTT (braucht Broker).
- **Gerätesuche (2026-12-25):** `aquarium-display.local` (mDNS) und `aquarium-display.fritz.box`, Rückfall manuelle Eingabe. Ist das Display nicht erreichbar, sucht die App selbst und merkt sich die neue Adresse erst, wenn dort Anmeldung und Live-Werte klappen (`app/lib/suche.dart`, Test `app/test/suche_test.dart`). Nach einem Gerätetausch liefert die FritzBox zu einem Namen oft zwei Adressen.
- Die App steuert alles: Wetterort (schreibt den Ortsnamen ins Textfeld am Display, das Display sucht und sendet die Koordinaten), alle 11 Lichtkanäle, alle 4 Dosierkanäle.
- **Zurück zum Start (2026-12-22, nur App, Entscheidung des Nutzers: Displays bleiben wie sie sind):** ohne Bedienung nach einstellbarer Zeit auf die Startseite (Optionen, je Gerät gespeichert, Start 20 s, 0 = aus); Unterseiten, Dialoge und Textfelder mindestens 2 min. Test: `app/test/ruhezeit_test.dart`.
- Die App kann keine Sicherheitsgrenze umgehen. Zahlenwerte der Dosierung haben Mindest- und Höchstwerte in der ESPHome-Konfiguration.

## Alarme (festgelegt 2026-12-02/03, Push gebaut 2026-12-05)

- **Umsetzung:** `packages/alarme.yaml` (Warteschlange `include/meldung.h`, Versand nur wenn das Gerät frei ist), Display zusätzlich `packages/alarme_display.yaml`. Server und Thema in `secrets.yaml` (`ntfy_server`, `ntfy_thema`). Messgrößen-Alarme (Temperatur usw.) fehlen noch, es gibt noch keine Sensoren.
- **Telegram (gebaut 2026-12-25, zusätzlich zu ntfy, von Pumpe, Licht und 4.3B am Gerät getestet):** eigene Warteschlange je Dienst (`include/meldung.h`), `telegram_token`/`telegram_chat` in `secrets.yaml`, leer = aus. Das Log von `http_request` ist abgeschaltet, weil es bei Fehlern die Adresse samt Bot-Schlüssel ausgibt. Der Bot sendet nur.
- **Benachrichtigung:** in der App und als Push über **ntfy** und Telegram. **Jedes Gerät sendet seine Alarme selbst** per HTTPS an ntfy (nicht das Display), damit Alarme auch bei Display-Ausfall ankommen. Langer, zufälliger Themenname in `secrets.yaml`. Keine sensiblen Inhalte in den Meldungen.
- **Normalität** = fester, einstellbarer Sollwert je Messgröße (kein gleitender Mittelwert).
- **Temperatur:** Alarm bei 1,5 °C Abweichung vom Sollwert, keine Vorwarnung.
- **Übrige Messgrößen:** Vorwarnung bei 10 % Abweichung, Alarm bei 15 %.
- **Dünger-Behälter:** Vorwarnung, wenn die berechnete Restmenge nur noch für 10 Tage reicht. Alarm vom Luft-im-Schlauch-Sensor.
- Die harten Sicherheitsgrenzen der Dosierung gelten unabhängig davon immer.

## Arbeitsweise

- Arbeite im Modus „Ask permissions“. Vor dem Flashen immer kurz sagen, welches Gerät und welcher Port gemeint sind.
- Zugangsdaten (WLAN, API-Schlüssel, OTA-Passwort, Home-Assistant-Token) stehen nur in `secrets.yaml`. Niemals in andere Dateien schreiben, in Logs ausgeben oder committen. `secrets.yaml` gehört in `.gitignore`.
- Erst `esphome config`, dann `esphome compile`, dann erst flashen.
- **Display flashen:** Beide Varianten heißen `aquarium-display` und teilen sich den Build-Ordner. Vor dem Upload die richtige Variante direkt davor kompilieren (`esphome run touch-display.yaml` bzw. `touch-display-43b.yaml`), sonst landet das Abbild der anderen Variante im Upload. Welche läuft, zeigen die Logs (`ESP32` = E32R40T, `ESP32-S3` = 4.3B).
- **Display-Änderungen immer in BEIDEN Varianten umsetzen (Vorgabe des Nutzers, 2026-12-01):** neues Display 4.3B (`touch-display-43b.yaml`, `packages/display43b/`, `include/bedienung.h`) **und** bisheriges E32R40T (`touch-display.yaml`, `include/aquarium_ui.h`). Funktionen gleich, Aussehen an die jeweilige Größe angepasst. Beide prüfen und kompilieren.
- Bei jeder Änderung an Dosiermengen oder Sicherheitswerten die Wirkung im Klartext erklären.
- Keine Annahmen über Hardware, die hier als „offen“ steht. Nachfragen.
- **Stückliste `doku/stueckliste.md` immer aktuell halten:** Ändert sich etwas an Hardware, Verkabelung oder Bauteilen, oder meldet der Nutzer ein Teil als gekauft oder vorhanden, die Stückliste im selben Zug anpassen (Status vorhanden/bestellt/kaufen/prüfen, neue Teile ergänzen, wegfallende streichen) und es kurz erwähnen.
