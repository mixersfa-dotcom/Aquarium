# Stückliste

Stand: 2026-12-01. Grundlage sind `doku/verkabelung-dosierpumpe.md` und die
Festlegungen in der CLAUDE.md.

Status: **vorhanden** = laut Nutzer schon da · **bestellt** = unterwegs ·
**kaufen** = fehlt noch · **prüfen** = unklar, ob schon da ·
**offen** = Bauteil noch nicht festgelegt, Nutzer fragen.

## Touch-Display

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | **Touch-Display Waveshare ESP32-S3-Touch-LCD-4.3B** | 4,3", 800 × 480, kapazitiv (GT911), ESP32-S3 N16R8, RS485 und CAN isoliert, Versorgung über Schraubklemme (VIN, Schaltregler, 12 V passt) | Anzeige und Bedienung (ersetzt das E32R40T, Entscheidung 2026-12-01) | bestellt (2026-12-01, AliExpress, „Typ B“, IPS) |
| ☐ | 1 | Touch-Display LCDWIKI 4.0" ESP32-32E | Variante E32R40T (resistiver Touch) | bisheriges Display, wird ersetzt (Reserve/Test) | vorhanden |
| ☐ | 1 | Gehäuse für das 4.3B | Waveshare-Angebot mit Gehäuse oder Neukonstruktion (die STL-Teile unten passen nur zum E32R40T) | Schutz, Wand/Tisch | offen |
| ☐ | 1 | USB-Netzteil | 5 V, mind. 1 A, USB-C oder USB-A | Dauerversorgung des Displays | vorhanden |
| ☐ | 1 | USB-C-Kabel | Länge passend zum Aufstellort | Versorgung | vorhanden |

### Druckteile Touch-Display E32R40T (`cad/stl/`, einfarbig)

| ✓ | Menge | Teil | Datei | Hinweis |
|---|---|---|---|---|
| ☐ | 1 | Rahmen mit Fenster | `display-rahmen.stl` | mit der Front aufs Druckbett |
| ☐ | 1 | Rückdeckel | `display-rueckdeckel.stl` | mit der Außenseite aufs Druckbett (im Slicer umdrehen) |
| ☐ | 1 | Tischständer | `display-tischstaender.stl` | Neigung 65° |
| ☐ | 1 | Wandhalter | `display-wandhalter.stl` | Gehäuse wird seitlich eingeschoben |
| ☐ | 4 | Schraube | M3 × 12, Linsenkopf, für Kunststoff (selbstschneidend) | Deckel + Platine in den Rahmen | vorhanden |
| ☐ | 2 | Schraube + Dübel | Ø 4 mm, für die Wand | nur für den Wandhalter | vorhanden |
| ☐ | – | Filament | PETG oder PLA | Druck | vorhanden |

## Dosierpumpe: Elektronik

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32-Board | ESP32-WROOM-32U DevKitC V4 (USB-C, Antenne) aus dem 3er-Pack, siehe Lichtsteuerung | Steuerung | bestellt (2026-12-01) |
| ☐ | 4 | Schrittmotortreiber | BIGTREETECH TMC2209 V1.3 | Motoransteuerung per UART | vorhanden |
| ☐ | 4 | Kühlkörper für TMC2209 | klein, selbstklebend (liegen oft bei) | Wärme | prüfen |
| ☐ | 1 | RTC-Modul | DS3231 (I2C), mit Halter für CR2032 | Uhrzeit ohne WLAN | bestellt (2026-11-30) |
| ☐ | 1 | Knopfzelle | CR2032 | Pufferbatterie RTC | bestellt (2026-11-30) |
| ☐ | 1 | OLED-Display | **QIQIAZI 0,96"** (Amazon B0F13SD2ZF, 3er-Pack), SSD1306, 128×64, I2C, 3,3–5 V, **zweifarbig: oben 16 Zeilen gelb, Rest blau**, Modul 28,7 × 27,8 × 4,1 mm, Adresse 0x3C | Statusanzeige | bestellt (2026-11-30) |
| ☐ | 4 | RGB-LEDs | **WS2812B auf runder Einzelplatine Ø 10 mm** (GERUI, Amazon B0DRJMGT9C, 100 Stück), 5 V, Lötpads 5V/GND/Din/Dout auf der Rückseite | Status pro Kanal | bestellt (2026-11-30) |
| ☐ | 1 | Not-Aus-Taster | **Gebildet 16 mm**, Variante NC (Amazon B0FFMTCFLK, 2 Stück): Öffner, verriegelnd (Drehen zum Entriegeln), Pilzkopf Ø 24,5 mm, Einbauloch 16 mm, Plattenstärke 1–5 mm, Kabel angeschlossen | Not-Aus an der Pumpe | bestellt (2026-11-30) |

**Hinweis DS3231:** Viele Module haben eine Ladeschaltung für Akkus. Mit einer
CR2032 die Ladediode oder den Widerstand neben dem Batteriehalter entfernen.

## Dosierpumpe: Stromversorgung

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Netzteil | 12 V, mind. 2 A (3 A mit Reserve) | Motoren | kaufen |
| ☐ | 1 | DC-Einbaubuchse | passend zum Netzteilstecker (meist 5,5/2,1 mm) | Anschluss | kaufen |
| ☐ | 1 | Sicherung mit Halter | Feinsicherung 3 A träge, 5×20 mm | Schutz der 12-V-Leitung | kaufen |
| ☐ | 1 | Step-down-Wandler | 12 V → 5 V, mind. 1 A (z. B. MP1584 oder LM2596) | Versorgung ESP32 und LEDs | kaufen |

## Dosierpumpe: Kleinteile

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Elko | 100 µF, mind. 35 V | je einer an VM/GND jedes Treibers | kaufen |
| ☐ | 2 | Widerstand | 10 kΩ | Pull-up EN (GPIO 13) und Not-Aus (GPIO 34) | kaufen |
| ☐ | 1 | Widerstand | 1 kΩ | UART-TX zu den Treibern | kaufen |
| ☐ | 1 | Widerstand | 330 Ω | Datenleitung WS2812 | kaufen |
| ☐ | 1 | Lochrasterplatine | Europlatine 160 × 100 mm, Raster 2,54 mm (Layout: `doku/lochraster-dosierpumpe.svg`) | Aufbau | kaufen |
| ☐ | 4 × 2 | Buchsenleiste | 1×8, Raster 2,54 mm | Steckplätze für die TMC2209 | kaufen |
| ☐ | 2 | Buchsenleiste | 1×19, Raster 2,54 mm (DevKitC V4, Abstand 25,4 mm) | Steckplatz ESP32 | kaufen |
| ☐ | 1 | Schraubklemme | 2-polig, Raster 5,08 mm | X1, 12 V Eingang | kaufen |
| ☐ | 1 | Stiftleisten-Set | 2 × 4-polig (OLED, RTC), 2 × 3-polig (LEDs, RS485), 1 × 2-polig (Not-Aus), dazu Dupont-Kabel | J2–J6 | kaufen |
| ☐ | 1 | Kupferdraht verzinnt | 0,6–0,8 mm, blank | Schienen auf der Unterseite | prüfen |
| ☐ | 1 | Isolierter Draht | Kupferlack- oder Wire-Wrap-Draht | Signale auf der Platine | prüfen |
| ☐ | 4 | Steckverbinder 4-polig | JST-XH (Platinenseite stehend) mit passenden Kabeln | Motoranschluss M1–M4 | kaufen |
| ☐ | 1 | Schaltlitze | 0,25 mm² (Signale) und 0,5 mm² (12 V) | Verdrahtung | prüfen |
| ☐ | 1 | Gehäuse | spritzwassergeschützt (IP54), mit Kabelverschraubungen | Schutz vor Feuchtigkeit | kaufen |

Optional: 1 × Pegelwandler 74AHCT125, falls die WS2812 mit 3,3-V-Daten
unzuverlässig laufen.

## Dosierpumpe: Mechanik und Dosierung

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Schrittmotor | NEMA 17 flach, 42 × 23 mm, 1,0 A | Antrieb | vorhanden |
| ☐ | 4 | Schlauchpumpenkopf | **C90A** (Mini-Peristaltikkopf für NEMA 17, AliExpress 1005009088289897): 57 × 57 × 23 mm, Befestigung 4 × Ø 3 mm im Lochbild 31 mm (Motor), Schlauchtüllen ragen 10 mm unten heraus, Deckel mit Klappbügel, 0–160 ml/min | Fördern | bestellt (2026-11-29) |
| ☐ | – | ~~Distanzplatte (Druckteil)~~ | entfällt im Pumpengehäuse: die 6,5 mm dicke Frontplatte übernimmt den Abstand. `cad/stl/pumpe-distanzplatte.stl` nur für den Aufbau ohne Gehäuse | – | optional |
| ☐ | 16 | Schraube | M3, Pumpenkopf durch Frontplatte (6,5 mm) in den Motor; Länge je nach Kopfflansch, am Teil messen | Pumpenkopf und Motor an der Front | prüfen |
| ☐ | 1 | Pumpenschlauch | Silikon oder chemikalienbeständig (z. B. PharMed), passend zum Pumpenkopf | Förderschlauch | prüfen |
| ☐ | 1 | Ersatzschlauch | wie oben | Schlauchwechsel (Erinnerung nach 90 Tagen) | kaufen |
| ☐ | 1 | Zuleitungsschlauch | z. B. 4/6 mm, säurebeständig | Vorratsbehälter → Pumpe → Aquarium | prüfen |
| ☐ | 4 | Vorratsbehälter | mit Deckel und Schlauchdurchführung | Düngerlösungen | prüfen |
| ☐ | 1 | Halter für die Schlauchenden | am Beckenrand, über dem Wasser | kein Zurücklaufen | kaufen |
| ☐ | 1 | Messzylinder | 10 ml oder 25 ml, mit 0,1-ml-Teilung | Kalibrierung | kaufen |

## Dosierpumpe: Gehäuse (Druckteile und Schrauben)

Variante 1: vier Pumpenköpfe in einer Reihe vorn, Elektronik dahinter.
Außenmaß 293 × 85 × 143 mm (B × T × H), in zwei Hälften geteilt (je 146,5 mm
breit, passt auf jedes Druckbett ab 150 mm). Dateien in `cad/stl/`.

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Gehäuse links (Druckteil) | `pumpe-gehaeuse-links.stl`: Kanal 1 und 2, Not-Aus (16 mm, Front dort 4 mm), DC-Buchse hinten | Gehäuse | drucken |
| ☐ | 1 | Gehäuse rechts (Druckteil) | `pumpe-gehaeuse-rechts.stl`: Kanal 3 und 4, OLED-Fenster, Antennenbohrung hinten | Gehäuse | drucken |
| ☐ | 2 | Deckel (Druckteil) | `pumpe-deckel-links.stl`, `pumpe-deckel-rechts.stl` | Deckel mit Lüftung | drucken |
| ☐ | 6 | Schraube + Mutter | M3 × 12 mit Mutter | Gehäusehälften am Mittelflansch verbinden | kaufen |
| ☐ | 6 | Schraube | M3 × 10, Linsenkopf, für Kunststoff (selbstschneidend) | Deckel | kaufen |
| ☐ | 4 | Schraube | M3 × 6, für Kunststoff (selbstschneidend) | Lochrasterplatine an der Rückwand | kaufen |
| ☐ | 1 | Antennen-Pigtail | U.FL (IPEX) auf SMA-Buchse, Einbau Ø 6,5 mm | Antenne außen an der Rückwand | prüfen |
| ☐ | 4 | Gummifüße | selbstklebend, ca. 10 mm | rutschfest | kaufen |

## Lichtsteuerung

Festgelegt (2026-12-01): 11 Kanäle (Kanal 8–11 Reserve, koppelbar), 12-V-LED-Streifen, gerechnet mit 30 W pro Kanal.
Pro Kanal ein MOSFET IRLB8721, selbst gelötet auf einer Europlatine. Schaltplan,
Lochraster-Layout und Aufbau: `doku/verkabelung-lichtsteuerung.md`. Board
(festgelegt 2026-12-01): ESP32-WROOM-32U DevKitC V4, hängt über Stecker J1 an der Platine.

| ✓ | Menge | Bauteil | Spezifikation | Zweck | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32-Board | ESP32-WROOM-32U DevKitC V4, USB-C, mit Antennen-Kit (3er-Pack: 1 Licht, 1 Pumpe, 1 Reserve) | Steuerung | bestellt (2026-12-01) |
| ☐ | 11 | MOSFET | IRLB8721 (TO-220), Logic-Level | schaltet je einen Streifen | kaufen |
| ☐ | 11 | Widerstand | 100 Ω | GPIO → Gate | kaufen |
| ☐ | 11 | Widerstand | 10 kΩ | Gate → GND, Licht beim Start aus | kaufen |
| ☐ | 1 | Sicherungsverteiler | Kfz-Sicherungsdose, gemeinsames Plus, mind. 12 Plätze | +12 V zu den Streifen | kaufen |
| ☐ | 11 | Flachsicherung | 4 A, passend zum Verteiler | je Streifen | kaufen |
| ☐ | 1 | Flachsicherung | 1 A, passend zum Verteiler | Step-down (F13) | kaufen |
| ☐ | 1 | Sicherung mit Halter | 40 A träge (z. B. Maxi-Flachsicherung) | Hauptsicherung 12 V | kaufen |
| ☐ | 13 | Schraubklemme | 2-polig, Raster 5,08 mm, mind. 16 A | X2a, X2b, 11 × LED− | kaufen |
| ☐ | 1 | Stiftleiste + Dupont-Kabel | 1 × 12, Raster 2,54 mm | J1 zum ESP32 | kaufen |
| ☐ | 1 | Lochrasterplatine | Europlatine 160 × 100 mm, Raster 2,54 mm | Aufbau | kaufen |
| ☐ | 1 | Kupferdraht massiv | 2,5 mm², ca. 20 cm | GND-Schiene | prüfen |
| ☐ | – | Litze | 6 mm² (Zuleitung), 2,5 mm² (GND-Einspeisung, 4 Leitungen), 0,75 mm² (Streifen) | Verdrahtung | prüfen |
| ☐ | – | LED-Streifen | 12 V, bis 30 W pro Kanal | Licht | vorhanden |
| ☐ | 1 | Netzteil | 12 V, mind. 400 W, geschlossen (z. B. Mean Well LRS-450-12) | Versorgung | kaufen |
| ☐ | 1 | Step-down-Wandler | 12 V → 5 V, mind. 1 A (MP1584 oder LM2596) | Versorgung ESP32, neben der Platine | kaufen |
| ☐ | 1 | Gehäuse | mit Kabelverschraubungen | Schutz vor Feuchtigkeit | kaufen |

## Werkzeug (falls nicht vorhanden)

Lötkolben und Lötzinn, Multimeter (Spulenpaare der Motoren finden, Spannungen
prüfen), Abisolierzange, Crimpzange für die Motorstecker.
