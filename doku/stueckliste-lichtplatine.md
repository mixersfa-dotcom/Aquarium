**Deutsch** | [English](stueckliste-lichtplatine.en.md)

# Stückliste Lichtplatine

Stand: 2026-12-15. Nur die Teile **auf und an den Platinen** der Lichtsteuerung.
Netzteil, Sicherungsverteiler, Leitungen und Streifen stehen in `doku/stueckliste.md`
(Abschnitt Lichtsteuerung). Die Listen entstehen aus den Platinen-Skripten
(`pcb/licht_pcb.py`, `pcb/strom_pcb.py`), die CSV-Dateien zum Hochladen liegen in
`pcb/<platine>/fertigung/<platine>_bom.csv`. Ändert sich ein Skript, diese Liste mitpflegen.

Verkabelung als Bild: [`verkabelung-licht-strom.svg`](verkabelung-licht-strom.svg).

Die LCSC-Nummern sind leer: Teile im Katalog des Herstellers auswählen und gegen
diese Liste abgleichen (Bauform, Spannung, Toleranz).

## 1. Lichtplatine (160 × 100 mm, 2 Lagen, 2 oz)

**Bestellt ist Variante A (THT), 2026-12-29.** Variante B bleibt nur zur Information.
**A = THT** zum Selbstlöten (`pcb/licht/fertigung/licht_gerber.zip`),
**B = SMD** vom Hersteller bestückt (`pcb/licht_smd/fertigung/licht_smd_gerber.zip`).

### Gleich in beiden Varianten

| ✓ | Ref. | Menge | Bauteil | Wert / Typ | Bauform | Hinweis |
|---|---|---|---|---|---|---|
| ☐ | – | 1 | Platine | Lichtsteuerung Rev A | 160 × 100 mm | **2 oz Kupfer**, bestellt (2026-12-29) |
| ☐ | U1 | 1 | ESP32-Board | ESP32-WROOM-32U DevKitC V4 | gesteckt | vorhanden (3er-Pack), Antenne anschließen |
| ☐ | – | 2 | Buchsenleiste | 1 × 19, Raster 2,54 mm | THT | Reihenabstand 25,4 mm, ESP32 steckt darauf |
| ☐ | X1–X11 | 11 | Schraubklemme | 2-polig, Raster 5,08 mm, mind. 10 A | THT | LED-Minus je Kanal |
| ☐ | X14 | 1 | Schraubklemme | 2-polig, Raster 5,08 mm | THT | 12 V für den Step-down |
| ☐ | X12, X13 | 2 | Ringkabelschuh + Schraube | M4, 6 mm², Messing-Set | – | PGND-Einspeisung (Pads auf der Platine) |
| ☐ | J5 | 1 | Stiftleiste | 1 × 4, Raster 2,54 mm, gerade | THT | I²C zur Strommess-Platine (GND, 3V3, SCL, SDA) |
| ☐ | NT1 | – | Net-Tie | nur Kupfer | – | kein Bauteil |
| ☐ | H1–H4 | 4 | Abstandsbolzen + Schrauben | M3 | – | Befestigung im Gehäuse |

### Variante A (THT) – bestellt, diese Teile kaufen

| ✓ | Ref. | Menge | Bauteil | Wert / Typ | Bauform |
|---|---|---|---|---|---|
| ☐ | Q1–Q11 | 11 | MOSFET N-Kanal, Logic-Level | IRLB8721 (30 V), Ersatz bei Reichelt: IRLB8743PBF | TO-220 |
| ☐ | R21–R31 | 11 | Widerstand | 220 Ω (GPIO → Gate) | axial 0207 |
| ☐ | R41–R51 | 11 | Widerstand | 10 kΩ (Gate → Masse) | axial 0207 |
| ☐ | C8 | 1 | Keramik-Kondensator | 100 nF | Scheibe RM 5 |
| ☐ | C9 | 1 | Elko | 22 µF / 16 V | radial D5 RM 2 |
| ☐ | D3 | 1 | Schottky-Diode | 1N5819 | DO-41 |
| ☐ | D4 | 1 | Schottky-Diode | 1N5822 | DO-201AD |
| ☐ | U6 | 1 | Step-down-Modul | MP1584 oder LM2596, auf 5,3 V stellen | Modul, 4 Lötpunkte |

### Variante B (SMD, Hersteller bestückt) – nicht bestellt

| ✓ | Ref. | Menge | Bauteil | Wert / Typ | Bauform |
|---|---|---|---|---|---|
| ☐ | Q1–Q11 | 11 | MOSFET N-Kanal, Logic-Level | IRLR8721 (30 V) | DPAK (TO-252) |
| ☐ | R21–R31 | 11 | Widerstand | 220 Ω | 0603 |
| ☐ | R41–R51 | 11 | Widerstand | 10 kΩ | 0603 |
| ☐ | U6 | 1 | Step-down-Regler | TPS54202 | SOT-23-6 |
| ☐ | L1 | 1 | Speicherdrossel | 10 µH, 2,5 A | Bourns SRN6028 |
| ☐ | R10 | 1 | Widerstand | 78,7 kΩ 1 % | 0603 |
| ☐ | R11 | 1 | Widerstand | 10 kΩ 1 % | 0603 |
| ☐ | C10, C11 | 2 | Keramik-Kondensator | 10 µF / 50 V | 1206 |
| ☐ | C9, C12, C13 | 3 | Keramik-Kondensator | 22 µF / 16 V | 1206 |
| ☐ | C8, C14 | 2 | Keramik-Kondensator | 100 nF | 0603 |
| ☐ | D3 | 1 | Schottky-Diode | SS14 | SMA |
| ☐ | D4 | 1 | Schottky-Diode | SS34 | SMA |

## 2. Strommess-Platine (158 × 46 mm, 2 Lagen, 1 oz, SMD)

Sitzt in den Plus-Leitungen zwischen Sicherungsverteiler und Streifen. Gerber:
`pcb/strom/fertigung/strom_gerber.zip`, Bestückung `strom_pos.csv`. **Unbestückt
bestellt** (laut Nutzer 2026-12-30): alle Teile selbst löten, Einkauf siehe [Bestellliste](bestellliste-reichelt-licht-strom.md).

| ✓ | Ref. | Menge | Bauteil | Wert / Typ | Bauform | Hinweis |
|---|---|---|---|---|---|---|
| ☐ | – | 1 | Platine | Strommessung Licht Rev A | 158 × 46 mm | 1 oz reicht (Bahnen 3 mm, oben und unten), bestellt (2026-12-29) |
| ☐ | U1–U11 | 11 | Strom-/Leistungsmesser I²C | **INA226AIDGSR** | VSSOP/MSOP-10 | Adressen 0x40–0x4A fest verdrahtet (U1 = Kanal 1 = 0x40) |
| ☐ | R1–R11 | 11 | Shunt | **20 mΩ, 1 %, mind. 2 W** | 2512 | bei 4 A 80 mV (Messbereich des INA226: 81,9 mV) |
| ☐ | C1–C11 | 11 | Keramik-Kondensator | 100 nF | 0603 | je INA226 an VS |
| ☐ | C20 | 1 | Keramik-Kondensator | 10 µF / 16 V | 1206 | 3,3 V am Stecker |
| ☐ | R20, R21 | 2 | Widerstand | 4,7 kΩ | 0603 | I²C-Pull-ups (die einzigen am Bus) |
| ☐ | X1–X11 | 11 | Schraubklemme | 2-polig, Raster 5,08 mm, mind. 10 A, bis 1,5 mm² | THT | links EIN (von der Sicherung), rechts AUS (zum Streifen) |
| ☐ | J1 | 1 | Stiftleiste | 1 × 4, Raster 2,54 mm, gerade | THT | GND, 3V3, SCL, SDA wie J5 |
| ☐ | H1–H4 | 4 | Abstandsbolzen + Schrauben | M3 | – | Befestigung im Gehäuse |

## 3. Verbindung der beiden Platinen

| ✓ | Menge | Teil | Hinweis |
|---|---|---|---|
| ☐ | 1 | Kabel 4-adrig mit 2 × Buchse 1 × 4 (Dupont), höchstens ca. 30 cm | J5 (Lichtplatine) ↔ J1 (Strommessung), 1:1 |
| ☐ | 11 | Leitung 1,5 mm², rot | Sicherungsverteiler → Klemme EIN |
| ☐ | – | Leitung zum Streifen | wie bisher (1,5 mm²), beginnt jetzt an Klemme AUS |

## Bestellhinweise

- Beide Platinen beim selben Hersteller bestellen, die Lichtplatine mit **2 oz**, die Strommess-Platine mit **1 oz**.
- Strommess-Platine: Abstand zwischen den INA226-Pins 0,15 mm, Mindestbahn 0,15 mm. Das schaffen die üblichen Hersteller (Minimum 0,1 mm).
- Die Lage der INA226 (Pin 1) und der Shunts in der Vorschau des Herstellers prüfen.
- Die Firmware (`packages/licht_strom.yaml`) erwartet Shunt 20 mΩ und Adressen 0x40–0x4A. Ein anderer Shunt-Wert muss dort eingetragen werden.
