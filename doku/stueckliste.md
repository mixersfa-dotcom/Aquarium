**Deutsch** | [English](stueckliste.en.md)

# Stückliste

Stand: 2026-12-03. Grundlage sind `doku/verkabelung-dosierpumpe.md` und die
Festlegungen in der CLAUDE.md.

Status: **vorhanden** = laut Nutzer schon da · **bestellt** = unterwegs ·
**kaufen** = fehlt noch · **prüfen** = unklar, ob schon da ·
**offen** = Bauteil noch nicht festgelegt, Nutzer fragen.

Excel-Fassung pro Gerät: `doku/stueckliste-dosierpumpe.xlsx` und
`doku/stueckliste-lichtsteuerung.xlsx`, mit Spalten für Preis und Erledigt.
Sie entstehen aus dieser Datei: nach jeder Änderung hier
`python doku/stueckliste_excel_erzeugen.py` ausführen.

## Touch-Display

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☑ | 1 | **Touch-Display Waveshare ESP32-S3-Touch-LCD-4.3B** | 4,3", 800 × 480, kapazitiv (GT911), ESP32-S3 N16R8, RS485 und CAN isoliert, Versorgung über Schraubklemme (VIN, Schaltregler, 12 V passt) | Anzeige und Bedienung (ersetzt das E32R40T, Entscheidung 2026-12-01) | vorhanden (geliefert, geflasht 2026-12-09; bestellt 2026-12-01, AliExpress, „Typ B“, IPS) |
| ☐ | 1 | Touch-Display LCDWIKI 4.0" ESP32-32E | Variante E32R40T (resistiver Touch) | bisheriges Display, wird ersetzt (Reserve/Test) | vorhanden |
| ☐ | 1 | Gehäuse für das 4.3B | eigene Konstruktion in SolidCraft, Druckteile siehe unten | Schutz; Wand/Schrank (5°) oder Tisch (65°), Schnellaufnahme | Entwurf (2026-12-06), noch nicht gedruckt |
| ☐ | 1 | USB-Netzteil | 5 V, mind. 1 A, USB-C oder USB-A | Dauerversorgung des Displays | vorhanden |
| ☐ | 1 | USB-C-Kabel | Länge passend zum Aufstellort | Versorgung | vorhanden |

### Druckteile Touch-Display 4.3B (`cad/stl/`, einfarbig, Entwurf)

| ✓ | Menge | Teil | Datei | Hinweis |
|---|---|---|---|---|
| ☐ | 1 | Rahmen | `display43b-rahmen.stl` | mit der Front aufs Druckbett |
| ☐ | 1 | Klemmrahmen (Variante A) | `display43b-klemmrahmen.stl` | zum Rahmen, liegt hinter dem Glas; flach aufs Druckbett. Entweder A oder B |
| ☐ | 1 | Abdeckung (Variante B) | `display43b-abdeckung.stl` | statt Rahmen, mit der Front aufs Druckbett; Display wird von vorn eingeklebt |
| ☐ | 1 | Klebeband | doppelseitig, VHB (z. B. 3M 4910 o. ä.), 0,5 mm dick, ca. 3 mm breit, ca. 40 cm | nur Variante B: Glas auf die Auflage kleben | kaufen (nur bei B) |
| ☐ | 1 | Gehäuse | `display43b-gehaeuse.stl` | mit dem Sockel aufs Druckbett, ohne Stützen |
| ☐ | 1 | Wandhalter | `display43b-wandhalter.stl` | Wand oder Schrank, 5° Neigung, Schnellaufnahme |
| ☐ | 1 | Tischständer | `display43b-tischstaender.stl` | 65°, Mittelsteg und runde Fußplatte, mit dem Fuß aufs Druckbett |
| ☐ | 1 | Rahmenhalter | `display43b-rahmenhalter.stl` | statt Tischständer: auf den hinteren Aquarienrahmen (21 mm) stecken, zuerst `display43b-rahmenprobe.stl` drucken |
| ☐ | 6 | Einschmelzmutter | M3x4x5 (M3, 4 mm lang, Ø 5 mm) | 4 im Rahmen, je 1 in Wandhalter und Tischständer | kaufen |
| ☐ | 4 | Schraube | M3 × 8, Zylinderkopf ISO 4762 | Gehäuse an Rahmen (von hinten, Front ohne Schrauben) | kaufen |
| ☐ | 1 | Schraube | M3 × 10, Zylinderkopf ISO 4762 | Sicherung Gehäuse auf der Schiene (wahlweise) | kaufen |
| ☐ | 2 | Senkschraube + Dübel | Ø 4 mm (für den Schrank Holzschraube) | Wandhalter an Wand oder Schrank | kaufen |
| ☐ | 4 | Gummifuß | Ø 10 mm, max. 1 mm eingelassen, selbstklebend | Tischständer | besorgt (2026-12-06) |
| ☐ | 1 | Moosgummi-Streifen | ca. 0,5 mm dick, 3 mm breit, selbstklebend | Andruck auf das Glas | kaufen |
| ☐ | – | Filament | erst PLA, später PETG oder ASA | Druck | vorhanden |

### Druckteile Touch-Display E32R40T (`cad/stl/`, einfarbig, Entwurf 2026-12-07)

Neues Gehäuse im Stil des 4.3B. Die alten Teile `display-*.stl` bleiben als Alternative.

| ✓ | Menge | Teil | Datei | Hinweis |
|---|---|---|---|---|
| ☐ | 1 | Rahmen | `display-e32-rahmen.stl` | mit der Front aufs Druckbett |
| ☐ | 1 | Gehäuse | `display-e32-gehaeuse.stl` | mit dem Sockel aufs Druckbett, ohne Stützen; mit Stiftköcher |
| ☐ | 1 | Wandhalter | `display-e32-wandhalter.stl` | Wand oder Schrank, 5° Neigung, Schnellaufnahme |
| ☐ | 1 | Tischständer | `display-e32-tischstaender.stl` | 65°, mit dem Fuß aufs Druckbett |
| ☐ | 4 | Schraube | M3 × 12, Linsenkopf, für Kunststoff (selbstschneidend) | Gehäuse, Platine und Rahmen (von hinten) | vorhanden |
| ☐ | 2 | Schraube + Dübel | Ø 4 mm, für die Wand | nur für den Wandhalter | vorhanden |
| ☐ | 4 | Gummifuß | Ø 10 mm, selbstklebend | Tischständer | prüfen (Rest aus der Packung fürs 4.3B?) |
| ☐ | 1 | Touchstift | 80 mm, Ø 5 mm | steckt im Köcher des Gehäuses (von rechts) | vorhanden |
| ☐ | – | Filament | erst PLA, später PETG oder ASA | Druck | vorhanden |

## Dosierpumpe: Elektronik

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32-Board | ESP32-WROOM-32U DevKitC V4 (USB-C, Antenne) aus dem 3er-Pack, siehe Lichtsteuerung. Erster defekt (2026-12-22, verkehrt eingesteckt), Reserve ebenfalls defekt (2026-12-25, 3,3 V brechen beim Start ein). Neu: ESP32 von AZ-Delivery, am 2026-12-25 geflasht, läuft am USB; vor dem Einstecken Pinfolge vergleichen und Platine auf Kurzschluss prüfen. **USB zur Schraubklemme, 3V3 neben der Antenne** | Steuerung | vorhanden, prüfen |
| ☐ | 4 | Schrittmotortreiber | BIGTREETECH TMC2209 V1.3 | Motoransteuerung per UART | vorhanden |
| ☐ | 4 | Kühlkörper für TMC2209 | klein, selbstklebend (liegen oft bei) | Wärme | vorhanden (2026-12-05) |
| ☐ | 1 | RTC-Modul | DS3231 (I2C), mit Halter für CR2032 | Uhrzeit ohne WLAN | bestellt (2026-11-30) |
| ☐ | 1 | Knopfzelle | CR2032 | Pufferbatterie RTC | bestellt (2026-11-30) |
| ☐ | 1 | OLED-Display | **QIQIAZI 0,96"** (Amazon B0F13SD2ZF, 3er-Pack), SSD1306, 128×64, I2C, 3,3–5 V, **zweifarbig: oben 16 Zeilen gelb, Rest blau**, Modul 28,7 × 27,8 × 4,1 mm, Adresse 0x3C | Statusanzeige | vorhanden (erhalten 2026-12-02) |
| ☐ | 4 | RGB-LEDs | **WS2812B auf runder Einzelplatine Ø 10 mm** (GERUI, Amazon B0DRJMGT9C, 100 Stück), 5 V, Lötpads 5V/GND/Din/Dout auf der Rückseite | Status pro Kanal | bestellt (2026-11-30) |
| ☐ | 1 | Not-Aus-Taster | **Gebildet 16 mm**, Variante NC (Amazon B0FFMTCFLK, 2 Stück): Öffner, verriegelnd (Drehen zum Entriegeln), Pilzkopf Ø 24,5 mm, Einbauloch 16 mm, Plattenstärke 1–5 mm, Kabel angeschlossen | Not-Aus an der Pumpe | bestellt (2026-11-30) |

**Hinweis DS3231:** Viele Module haben eine Ladeschaltung für Akkus. Mit einer
CR2032 die Ladediode oder den Widerstand neben dem Batteriehalter entfernen.

## Dosierpumpe: Stromversorgung

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Netzteil | 12 V, mind. 2 A (3 A mit Reserve) | Motoren | vorhanden (2026-12-05) |
| ☐ | 1 | DC-Einbaubuchse | passend zum Netzteilstecker (meist 5,5/2,1 mm), Einbau Ø 12 | Anschluss, im Boden links (25 von links, 45 von vorn), Stecker von unten (Entwurf 2026-12-07) | bestellt (2026-12-05) |
| ☐ | 1 | Sicherung | Feinsicherung 3 A träge, 5×20 mm | Schutz der 12-V-Leitung | bestellt (2026-12-05) |
| ☑ | 1 | Sicherungshalter zum Einbau | Gewinde Ø 12 mm, mit Kabeln, passend für 5×20 mm (prüfen) | sitzt links im Rückteil, Sicherung von außen wechselbar; beide Kabel in die Löcher von F1 gelötet (kein Halter auf der Platine) | vorhanden, eingebaut (2026-12-22) |
| ☐ | 1 | Step-down-Wandler | **THT-Platine:** Modul 12 V → 5 V, mind. 1 A (MP1584 oder LM2596), auf 5,3 V stellen, Poti mit Lack sichern, Anschluss über 4 Drähte (U6: IN+, IN−, OUT+, OUT−). **SMD-Platine:** diskret mit TPS54202 (kein Modul nötig) | Versorgung ESP32 und LEDs | bestellt (2026-12-05) |
| ☐ | 1 | Schottky-Diode | SB560 (5 A, 60 V), SMD: SS54 | D1, Verpolschutz in der 12-V-Zuleitung | bestellt (2026-12-05) |
| ☐ | 1 | Schottky-Diode | 1N5822 (3 A, 40 V), SMD: SS34 | D2, Step-down → ESP32 5V (kein Rückspeisen beim Flashen) | bestellt (2026-12-05) |
| ☐ | 1 | Suppressordiode | P6KE15A, SMD: SMBJ15A | D3, Überspannungsschutz an X1 | bestellt (2026-12-05) |
| ☐ | 1 | Elko | 470 µF, **35 V** (TVS klemmt bis ca. 22–24 V) | Sammel-Elko C5 an X1 | bestellt (2026-12-05) |

## Dosierpumpe: Kleinteile

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Elko | 100 µF, mind. 35 V | je einer an VM/GND jedes Treibers | bestellt (2026-12-05) |
| ☐ | 2 | Widerstand | 10 kΩ | R2 Pull-up EN (GPIO 13), R4 Pull-up Not-Aus (GPIO 34) | bestellt (2026-12-05) |
| ☐ | 1 | Widerstand | 4,7 kΩ | Ersatz für R2 (EN-Pull-up), falls EN unter 3,0 V liegt | bestellt (2026-12-05) |
| ☐ | 2 | Widerstand | 1 kΩ | R1 UART-TX zu den Treibern, R5 Not-Aus-Eingang | bestellt (2026-12-05) |
| ☐ | 3 | Kondensator | 100 nF (Keramik) | C7 Not-Aus-Eingang, C8 am ESP32-5V, C15 am Pegelwandler | bestellt (2026-12-05) |
| ☐ | 1 | Elko | 22 µF, 16 V | C9 am 5-V-Pin des ESP32 | bestellt (2026-12-05) |
| ☐ | 1 | Widerstand | 100 kΩ | R14, Pull-down am Pegelwandler-Eingang (WS2812 ruhig beim Reset) | bestellt (2026-12-05) |
| ☐ | 1 | Widerstand | 0 Ω | R13 (JP10): GPIO 13 mit EN-Leitung. Für Hardware-Not-Aus entfernen | bestellt (2026-12-05) |
| ☐ | 1 | Elko | 220 µF, mind. 10 V | an J4, Versorgung der WS2812 | bestellt (2026-12-05) |
| ☐ | 1 | Pegelwandler | 74AHCT125 (DIP-14, THT) bzw. 74AHCT1G125 (SOT-23-5, SMD) | WS2812-Daten auf 5 V (U7). Ohne U7 Lötbrücke JP1 schließen | bestellt (2026-12-05) |
| ☐ | 1 | Widerstand | 330 Ω | R3, Datenleitung WS2812 | bestellt (2026-12-05) |
| ☐ | 1 | **Platine Dosierpumpe** | geroutet, 150 × 100 mm, 2 Lagen, 1 oz: `pcb/pumpe/fertigung/pumpe_gerber.zip` (THT) oder `pcb/pumpe_smd/fertigung/pumpe_smd_gerber.zip` (SMD, bestückt). Ersetzt das Lochraster-Layout. Siehe `pcb/README.md` | Aufbau | vorhanden, gebaut (Rev A, THT) |
| ☐ | 4 × 2 | Buchsenleiste | 1×8, Raster 2,54 mm (Reihenabstand 12,7 mm) | Steckplätze für die TMC2209 | bestellt (2026-12-05) |
| ☐ | 2 | Buchsenleiste | 1×19, Raster 2,54 mm (DevKitC V4, Abstand 25,4 mm) | Steckplatz ESP32 | bestellt (2026-12-05) |
| ☐ | 1 | Schraubklemme | 2-polig, Raster 5,08 mm | X1, 12 V Eingang | bestellt (2026-12-05) |
| ☐ | 1 | Stiftleisten und JST-XH | 2 × Stiftleiste 4-polig (J2 OLED, J3 RTC), 1 × Stiftleiste 3-polig (J6 RS485), 3 × JST-XH 2-polig (J5, J7), 1 × JST-XH 3-polig (J4 LEDs), dazu Kabel. **J3: ZS-042 hat umgekehrte Pinfolge (SCL, SDA, VCC, GND), mit Multimeter prüfen** | J2–J7 | bestellt (2026-12-05) |
| ☐ | 4 | Steckverbinder 4-polig | JST-XH (Platinenseite stehend) mit passenden Kabeln | Motoranschluss M1–M4 | bestellt (2026-12-05) |
| ☐ | 1 | Schaltlitze | 0,25 mm² (Signale) und 0,5 mm² (12 V zu den Treibern, 5 V und GND des ESP32) | Verdrahtung | vorhanden (2026-12-05) |
| ☐ | 1 | Gehäuse | spritzwassergeschützt (IP54), mit Kabelverschraubungen | Schutz vor Feuchtigkeit | bestellt (2026-12-05) |


## Dosierpumpe: Mechanik und Dosierung

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Schrittmotor | NEMA 17 flach, 42 × 23 mm, 1,0 A | Antrieb | vorhanden |
| ☐ | 4 | Schlauchpumpenkopf | **C90A** (Mini-Peristaltikkopf für NEMA 17, AliExpress 1005009088289897): 57 × 57 × 23 mm, Befestigung 4 × Ø 3 mm im Lochbild 31 mm (Motor), Schlauchtüllen ragen 10 mm unten heraus, Deckel mit Klappbügel, 0–160 ml/min | Fördern | bestellt (2026-11-29) |
| ☐ | – | ~~Distanzplatte (Druckteil)~~ | entfällt im Pumpengehäuse: die 6,5 mm dicke Frontplatte übernimmt den Abstand. `cad/stl/pumpe-distanzplatte.stl` nur für den Aufbau ohne Gehäuse | – | optional |
| ☐ | 16 | Schraube | M3, Pumpenkopf durch Frontplatte (6,5 mm) in den Motor; Länge je nach Kopfflansch, am Teil messen | Pumpenkopf und Motor an der Front | vorhanden (2026-12-05) |
| ☐ | 1 | Pumpenschlauch | Silikon oder chemikalienbeständig (z. B. PharMed), passend zum Pumpenkopf | Förderschlauch | vorhanden (2026-12-05) |
| ☐ | 1 | Ersatzschlauch | wie oben | Schlauchwechsel (Erinnerung nach 90 Tagen) | bestellt (2026-12-05) |
| ☐ | 1 | Zuleitungsschlauch | 4 × 2 mm (außen 4, innen 2; ersetzt 6 × 4 mm), säurebeständig | Vorratsbehälter → Pumpe → Aquarium | bestellt (2026-12-31) |
| ☐ | 10 | Schlauchverbinder gerade | schwarz, beidseitig; **eine Seite 2 mm für den Schlauch 4 × 2, andere Seite nach Innendurchmesser des Pumpenschlauchs (messen)**; Muster gemessen: Stufen Ø 3,69 / 4,8 mm. Die transparenten Verbinder waren laut Nutzer der Grund, warum die Pumpe nicht ansaugte (2026-12-31) | Pumpenschlauch ↔ Zuleitung, 2 je Kanal + Reserve | kaufen |
| ☐ | 4 | Vorratsbehälter | Originalflaschen der Dünger; Schlauch von oben durch den Deckel, kleine Belüftungsöffnung im Deckel (Entscheidung 2026-12-03) | Düngerlösungen | vorhanden (Dünger), Deckel bohren |
| ☐ | 4 | Schlauchgewicht | klein, chemikalienbeständig (z. B. Edelstahl oder Glas), für Schlauch 6×4 mm bestellt, am 4-mm-Schlauch prüfen | hält das Schlauchende am Flaschenboden | bestellt (2026-12-05) |
| ☐ | 1 | Luft-im-Schlauch-Sensor (Test) | DFRobot SEN0370 (XKC-Y26A-V), kapazitive Klemme, Schlauch 6–10 mm außen (passt nicht auf den 4-mm-Schlauch), digital, 3,3 V | erst ein Stück testen, bei Erfolg 4 Stück (einer pro Kanal) | bestellt (2026-12-05) |
| ☐ | 1 | Halter für die Schlauchenden | 3D-Druck: Glashalter, Klemmschraube, Ringeinsatz (`cad/stl/schlauchhalter-*.stl`), ersetzt den gekauften Halter; seit 2026-12-31 für Schlauch außen 4 mm, die Klemmschraube bleibt | kein Zurücklaufen | Glashalter und Ringeinsatz neu drucken |
| ☐ | 5 | Schlauch-Rosette | 3D-Druck, Ø 25 × 8 mm (`cad/stl/schlauch-rosette.stl`), Anzahl je nach Leitungslänge | hält die 4 Schläuche unterwegs zusammen | drucken |
| ☐ | 1 | Flaschenhalter | 3D-Druck: 2 Hälften, 2 Klammern, 4 Farbstreifen, je Aqua-Rebell-Flasche 1 Einsatzring (`cad/stl/flaschenhalter-*.stl`) | 4 Düngerflaschen unter der Pumpe | drucken (Proberinge passen, 2026-12-30) |
| ☐ | 8 | Gummifuß | Ø 10 mm, selbstklebend | Flaschenhalter | prüfen (Rest aus den Packungen?) |
| ☐ | 1 | Messzylinder | 10 ml oder 25 ml, mit 0,1-ml-Teilung | Kalibrierung | bestellt (2026-12-05) |

## Dosierpumpe: Gehäuse (Druckteile und Schrauben)

Neues Design (2026-12-07, `cad/dosierpumpe_gehaeuse_erzeugen.py`), aufgebaut wie die
Displayhalter: Frontteil (Pumpenköpfe, Motoren, OLED, Not-Aus, DC-Buchse im Boden) und
Rückteil (Pumpenplatine 150 × 100, Sicherungshalter, Uhrmodul, Antenne innen), von hinten verschraubt; die Trennung ist die
Schattenfuge. Hinten zwei Sockel mit Schwalbenschwanz-Nut für Wandhalter oder Tischständer.
Außenmaß 352 × 85 × 158 mm (B × T × H), 28 mm zwischen den Pumpenköpfen. Front- und
Rückteil in der Mitte geteilt (je 176 mm, Drucker 256 × 256 × 256). Dateien in `cad/stl/`.
Die alte Variante (`pumpe-*.stl`, 293 mm) ist überholt. Bilder: `cad/bilder/pumpe2-innen.png`, `pumpe2-aussen.png`.

**Alternative (2026-12-29):** [Pumpengehäuse neu](../cad/pumpengehaeuse-neu/README.md) mit Magnethauben, noch nicht gedruckt.
Nur eines von beiden drucken. Es braucht andere Mengen, vor allem zusätzlich 16 Magnete Ø 8 × 3 mm und
32 statt 24 Einschmelzmuttern M3. Die eigene Schraubenliste steht dort.

**Stand 2026-12-22:** Wer schon gedruckt hat, braucht nur das **Rückteil links** neu. Die übrigen Teile
passen weiter (neu sind dort nur Tropfrille und kürzere Lüftungsschlitze; das alte Antennenloch im
Rückteil rechts zukleben). `pumpe2-rueckteil-links.3mf` enthält noch das alte Teil.

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Frontplatte links (Druckteil) | `pumpe2-frontplatte-links.stl`: Kanal 1 und 2, LEDs hinter 0,2-mm-Wand, 15 mm tief. Front aufs Bett, ohne Stützen | Gehäuse | drucken |
| ☐ | 1 | Frontplatte rechts (Druckteil) | `pumpe2-frontplatte-rechts.stl`: Kanal 3 und 4. Front aufs Bett, ohne Stützen | Gehäuse | drucken |
| ☐ | 1 | Mittelteil links (Druckteil) | `pumpe2-mittelteil-links.stl`: OLED-Fenster, DC-Buchse im Boden. Vorderkante aufs Bett, ohne Stützen | Gehäuse | drucken |
| ☐ | 1 | Mittelteil rechts (Druckteil) | `pumpe2-mittelteil-rechts.stl`: Not-Aus (16 mm, Wand 4 mm). Wie links drucken | Gehäuse | drucken |
| ☐ | 1 | Rückteil links (Druckteil) | `pumpe2-rueckteil-links.stl`: Platine (Lochbild 142 × 92), Sicherungshalter, Uhrmodul, offener Antennenhalter. Rückwand aufs Bett | Gehäuse | drucken |
| ☐ | 1 | Rückteil rechts (Druckteil) | `pumpe2-rueckteil-rechts.stl`: leer, ohne Antennenloch. Rückwand aufs Bett | Gehäuse | drucken |
| ☐ | 2 | Sockel (Druckteil) | `pumpe2-sockel-links.stl`, `pumpe2-sockel-rechts.stl`: Schwalbenschwanz-Nut. Nut nach oben, ohne Stützen | Gehäuse | drucken |
| ☐ | 1 | Wandhalter (Druckteil) | `pumpe2-wandhalter.stl`, 242 mm breit, zwei Schienen mit Rastbuckeln | Wandmontage | drucken |
| ☐ | 1 | Tischständer Unterteil (Druckteil) | `pumpe2-tischstaender-unterteil.stl`: Fuß (Kante R2), 2 geschwungene Stege wie am Display, Platte mit seitlichen Leisten. Fuß aufs Bett | Aufstellen | drucken |
| ☐ | 1 | Tischständer Schiebeteil (Druckteil) | `pumpe2-tischstaender-schiebeteil.stl`: Schienen, 2 Langlöcher, Höhe stufenlos 0 bis +60 mm (Pumpe 45 bis 105 mm über dem Tisch). Rückseite aufs Bett | Aufstellen | drucken |
| ☐ | 2 | Rändelschraube | M4 × 16, DIN 464 | Schiebeteil am Tischständer klemmen | kaufen |
| ☐ | 2 | Einschmelzmutter | M4 × 8 (Loch Ø 5,6) | Tischständer Unterteil, für die Rändelschrauben | kaufen |
| ☐ | 24 | Einschmelzmutter | M3 × 4 × 5 (Loch Ø 4,2) | 8 Ecksäulen, 8 Frontplatte, 8 Sockel | kaufen |
| ☐ | 16 | Schraube | M3 × 10, Zylinderkopf ISO 4762 | 8 Rückteil von hinten, 8 Frontplatte von innen | kaufen |
| ☐ | 8 | Schraube | M3 × 8, Zylinderkopf ISO 4762 | Sockel von innen an die Rückwand (vor der Platine) | kaufen |
| ☐ | 6 | Schraube + Mutter | M3 × 12 mit Mutter | Hälften am Mittelflansch verbinden (je 2 in Frontplatte, Mittelteil, Rückteil; die im Rückteil vor der Platine einsetzen) | bestellt (2026-12-05) |
| ☐ | 4 | Schraube | M3 × 6, für Kunststoff (selbstschneidend) | Pumpenplatine 150 × 100 am Rückteil (Lochbild 142 × 92) | bestellt (2026-12-05) |
| ☐ | 4 | Schraube + Dübel | Ø 4 mm, Senkkopf | Wandhalter an der Wand | kaufen |
| ☐ | 4 | Gummifüße | selbstklebend, Ø 10 mm | Tischständer | bestellt (2026-12-05) |
| ☐ | 1 | Steckverbinder-Set | JST-XH 2,54 mm (2-, 3-, 4-polig) mit Crimpkontakten | Kabel Frontteil ↔ Platine trennbar (Motoren, OLED, Not-Aus, LEDs) | kaufen |
| ☐ | 1 | Antennen-Pigtail | U.FL (IPEX) auf SMA-Buchse, Einbau Ø 6,5 mm | Antenne innen unter der Platine (höchstens 120 mm lang, Ø 13), Buchse in den offenen Halter schieben und mit der Mutter festziehen | vorhanden (2026-12-05) |
| ☐ | 1 | Kabelbinder | 2,5 mm breit | Uhrmodul DS3231 (ZS-042, 38 × 22 mm) im Halter sichern; vorher den Sockel anschrauben, eine Schraube liegt dahinter | prüfen |

## Lichtsteuerung

Alle Teile auf und an den Platinen (Lichtplatine A/B und Strommess-Platine) einzeln: `doku/stueckliste-lichtplatine.md`.

Festgelegt (2026-12-01): 11 Kanäle (Kanal 8–11 Reserve, koppelbar), 12-V-LED-Streifen, gerechnet mit 30 W pro Kanal.
Pro Kanal ein MOSFET IRLB8721, selbst gelötet auf einer Europlatine. Schaltplan,
Lochraster-Layout und Aufbau: `doku/verkabelung-lichtsteuerung.md`. Board
(festgelegt 2026-12-01): ESP32-WROOM-32U DevKitC V4, hängt über Stecker J1 an der Platine.

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32-Board | ESP32-WROOM-32U DevKitC V4, USB-C, mit Antennen-Kit (3er-Pack: 1 Licht, 1 Pumpe, 1 Reserve). **Pumpen-ESP32 defekt (2026-12-22, verkehrt herum eingesteckt), Reserve ebenfalls, 2026-12-25; neuer 3er-Pack nötig** | Steuerung | vorhanden, keine Reserve mehr |
| ☐ | 11 | MOSFET | IRLB8721 (TO-220), Logic-Level, 30 V. Ersatz: IRLB8743PBF, [Reichelt-Bestellliste](bestellliste-reichelt-licht-strom.md) | schaltet je einen Streifen | kaufen |
| ☐ | 11 | Widerstand | **220 Ω** (statt 100 Ω: langsameres Abschalten, weniger Spannungsspitze durch die Leitungsinduktivität) | GPIO → Gate | kaufen |
| ☐ | 11 | Widerstand | 10 kΩ | Gate → GND, Licht beim Start aus | kaufen |
| ☐ | 1 | Sicherungsverteiler | Kfz-Sicherungsdose, gemeinsames Plus, mind. 12 Plätze, **Summenstrom mind. 40 A, Einspeisung über Gewindebolzen M5/M6** | +12 V zu den Streifen | kaufen |
| ☐ | 1 | Ringkabelschuh | 6 mm², passend zum Bolzen des Verteilers | Einspeisung Verteiler | kaufen |
| ☐ | 12 | Flachsteckhülse | 6,3 mm, für 0,5–1,5 mm² | Ausgänge des Verteilers | kaufen |
| ☐ | 11 | Flachsicherung | 4 A, passend zum Verteiler | je Streifen | kaufen |
| ☐ | 1 | Flachsicherung | 1 A, passend zum Verteiler | Step-down (F13) | kaufen |
| ☐ | 1 | Sicherung mit Halter | 40 A träge (z. B. Maxi-Flachsicherung) | Hauptsicherung 12 V | kaufen |
| ☐ | 23 | Schraubklemme | 2-polig, Raster 5,08 mm, mind. 10 A (Datenblatt der gekauften Klemme prüfen) | Lichtplatine 12: X1–X11 (LED−), X14 (12 V für Step-down); Strommess-Platine 11: X1–X11 | kaufen |
| ☐ | 2 | Buchsenleiste | 1×19, Raster 2,54 mm (DevKitC V4, Abstand 25,4 mm) | ESP32 steckt auf der Platine | kaufen |
| ☐ | 2 | Ringkabelschuh | M4, für 6 mm² (je Seite 2 × 2,5 mm² vom Netzteil zusammen crimpen) | PGND-Einspeisung X12 und X13 | kaufen |
| ☐ | 1 | Schrauben-Set | 2 × M4 Schraube, Mutter, Zahnscheibe und Unterlegscheiben, Messing | PGND-Einspeisung | kaufen |
| ☐ | 1 | Elko | 1000 µF, 25 V | am Sicherungsverteiler, fängt Spannungsspitzen der Streifenleitungen ab | kaufen |
| ☐ | 1 | **Platine Lichtsteuerung** | geroutet, 160 × 100 mm, 2 Lagen, **2 oz Kupfer**, THT zum Selbstlöten: `pcb/licht/fertigung/licht_gerber.zip`. Ersetzt das Lochraster-Layout. Siehe `pcb/README.md` | Aufbau | bestellt (2026-12-29) |
| ☐ | 2 | Kondensator + Elko | 100 nF Keramik (C8), 22 µF / 16 V (C9) | am ESP32-5V-Pin | kaufen |
| ☐ | – | Litze | 6 mm² (Zuleitung), 2,5 mm² (GND-Einspeisung, 4 Leitungen), 0,75 mm² (Streifen; ab 2 m Länge 1,5 mm²) | Verdrahtung | prüfen |
| ☐ | – | LED-Streifen | 12 V, bis 30 W pro Kanal | Licht | vorhanden |
| ☐ | 1 | Netzteil | 12 V, mind. 400 W, geschlossen (z. B. Mean Well LRS-450-12) | Versorgung | kaufen |
| ☐ | 1 | Step-down-Wandler | 12 V → 5 V, mind. 1 A (MP1584 oder LM2596), auf 5,3 V stellen, Poti mit Lack sichern | Versorgung ESP32, neben der Platine | kaufen |
| ☐ | 1 | Schottky-Diode | 1N5819 | D3, Verpolschutz vor dem Step-down | kaufen |
| ☐ | 1 | Schottky-Diode | 1N5822 | D4, Step-down → ESP32 5V (kein Rückspeisen beim Flashen) | kaufen |
| ☐ | 1 | Gehäuse | mit Kabelverschraubungen | Schutz vor Feuchtigkeit | kaufen |
| ☐ | 1 | **Platine Strommessung** | 158 × 46 mm, 11 × INA226 + Shunt 20 mΩ, SMD, unbestückt bestellt (selbst löten): `pcb/strom/fertigung/strom_gerber.zip`, Teile in `doku/stueckliste-lichtplatine.md` | LED-Ausfall und Lichtleistung je Kanal | bestellt (2026-12-29) |
| ☐ | 2 | Stiftleiste | 1×4, Raster 2,54 mm | J5 (Lichtplatine) und J1 (Strommessung) | kaufen |
| ☐ | 1 | Kabel | 4-adrig mit 2 × Dupont-Buchse 1×4, bis 30 cm | J5 ↔ J1 (I²C) | kaufen |

## Für beide Geräte

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Aderendhülsen-Sortiment | 0,5 / 0,75 / 1,5 / 2,5 / 6 mm², mit Crimpzange | Litzen in Schraubklemmen | prüfen |
| ☐ | 1 | Sicherungslack | oder Nagellack | Poti der Step-downs festlegen | prüfen |

## Werkzeug (falls nicht vorhanden)

Lötkolben und Lötzinn, Multimeter (Spulenpaare der Motoren finden, Spannungen
prüfen), Abisolierzange, Crimpzange für die Motorstecker.
