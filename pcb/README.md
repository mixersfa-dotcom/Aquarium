**Deutsch** | [English](README.en.md)

# Platinen (KiCad 10)

> **Eingefroren (2026-12-29):** Pumpe Rev A ist gebaut, Lichtsteuerung Rev A und Strommessung Rev A sind bestellt. Keine Änderungen mehr an den Platinen, ab jetzt nur noch Software.

Zwei geroutete Platinen, jede in zwei Varianten, dazu die Strommess-Platine der Lichtsteuerung. Der ESP32 (DevKitC V4) **steckt direkt auf der Platine**.

| Platine | Größe | Kupfer | A: THT (selbst löten) | B: SMD (Hersteller bestückt) |
|---|---|---|---|---|
| Dosierpumpe | 150 × 100 mm | 1 oz | `pumpe/` | `pumpe_smd/` |
| Lichtsteuerung | 160 × 100 mm | **2 oz** | `licht/` | `licht_smd/` |
| Strommessung Licht | 158 × 46 mm | 1 oz | – | `strom/` (nur SMD) |

Prüfstand (KiCad-DRC): 0 echte Verstöße, 0 nicht verbundene Elemente, alle fünf Platinen.
Nur Warnungen zur Wärmefalle (Pumpe THT: 1) und Beschriftungs-Überlappungen im Bestückungsdruck.

## Dateien je Platine (`pcb/<name>/`)

| Datei | Inhalt |
|---|---|
| `<name>_geroutet.kicad_pcb` | fertige Platine, in KiCad öffnen |
| `<name>.kicad_pcb` | platziert, ohne Signalbahnen (Ausgang für das Routen) |
| `fertigung/<name>_gerber.zip` | Gerber und Bohrdaten zum Hochladen beim Hersteller |
| `fertigung/<name>_bom.csv` | Stückliste (LCSC-Spalte leer, selbst zu bestätigen) |
| `fertigung/<name>_pos.csv` | Bestückungsdaten (nur für die SMD-Varianten gebraucht) |
| `fertigung/<name>_oben.svg`, `_unten.svg` | Kupferbilder |

Bilder zum Anschauen: `bilder/*_3d_oben.png`.

## Wichtige Entscheidungen

**Dosierpumpe**
- Gehäuse: Platine 150 × 100 mm, Befestigungslöcher 142 × 92 mm. Passt zu `cad/pumpengehaeuse_erzeugen.py`.
- Antenne (U.FL) des ESP32 zeigt nach rechts, USB nach links.
- Leistungsbahnen von Hand verlegt: +12 V 1,5 mm (Sicherung 3 A), Stichleitungen zu den Treibern 1,0 mm, Motorbahnen 0,8 mm.
- **Motorstecker M1–M4:** Pin 1–2 = Spule B (OB2, OB1), Pin 3–4 = Spule A (OA1, OA2). Die Spulenpaare bleiben zusammen. Dreht ein Motor falsch herum, die Drehrichtung des Kanals umschalten.
- Pegelwandler U7 (74AHCT125) ist vorgesehen. Ohne U7 die Lötbrücke JP1 schließen.
- R13 (0 Ω) verbindet GPIO 13 mit der EN-Leitung. Für einen Hardware-Not-Aus R13 entfernen und einen zweiten Öffner an J7 anschließen (Firmware muss dann angepasst werden).
- Verpolschutz D1, Rückspeiseschutz D2 (USB beim Flashen), Überspannungsschutz D3, Sammel-Elko C5, Störschutz am Not-Aus.
- Pin 5 der Treiber ist nicht belegt (Pin 4 = PDN_UART). Falls das BTT-Modul Pin 5 braucht, mit Draht nachrüsten.

**Lichtsteuerung**
- 11 Kanäle. Klemmen für LED-Minus oben am Rand, Raster 13,2 mm.
- Masseschiene **PGND** (27,5 A) als Kupferfläche auf beiden Seiten, Unterseite ohne Leiterbahnen. Einspeisung an beiden Enden mit Ringkabelschuh M4 (X12, X13).
- Logikmasse **GND** getrennt. Verbindung nur über den Net-Tie NT1 an X12.
- Drain-Bahnen 3 mm (oben und unten), am Anschluss 1,5 mm. In der SMD-Variante zusätzlich Kupferflächen am DPAK (je ca. 1,6 cm² pro Seite) und 3 Vias je Kanal in die Masseschiene.
- Klemmen X1–X11 mit der Drahtöffnung zum oberen Rand. Gate-Widerstände 220 Ω.
- +12 V zu den Streifen geht **nicht** über die Platine, sondern über den Kfz-Sicherungsverteiler (Summe mindestens 40 A).
- Step-down und Dioden sitzen auf der Platine. 12 V für den Step-down kommt an X14 (aus F13, 1 A).

**Strommessung Licht** (`strom_pcb.py`, 2026-12-15)
- 11 × INA226 (MSOP/VSSOP-10) mit Shunt 20 mΩ (2512), high-side zwischen Sicherungsverteiler und Streifen. Klemmen X1–X11: links EIN, rechts AUS.
- Leistungsbahnen 3 mm von Hand verlegt (oben und unten, Vias vor dem Shunt). Messleitungen von der Unterkante der Shunt-Pads (Kelvin), vom Skript verlegt.
- Adressen 0x40–0x4A fest verdrahtet, Pull-ups 4,7 kΩ nur hier. J1 1:1 an J5 der Lichtplatine.
- Regeln: 0,15 mm Abstand und Bahnbreite (Pin-Abstand des INA226). Massefläche oben mit voller Anbindung, eigene Vias unter A0 bei U1, U5, U9.

**SMD-Varianten**
- Diskreter Step-down mit TPS54202 (5,3 V, fester Spannungsteiler, kein Poti).
- Elkos der Treiber: 100 µF / 25 V in 6,3 × 7,7 mm.
- Die LCSC-Nummern in den Stücklisten sind **leer**. Bauteile im Katalog des Herstellers auswählen und gegen die Stückliste abgleichen. Die Pins von TPS54202 und DPAK vor der Bestellung am Datenblatt prüfen.

## Bekannte Grenzen (aus der Prüfung durch den Electrical Engineer)

- **Gate-Widerstände 220 Ω** statt 100 Ω und ein Pufferelko 1000 µF am Sicherungsverteiler, weil die 30-V-MOSFETs bei langen Streifenkabeln Spannungsspitzen sehen können. Bei sehr langen Kabeln zusätzlich ein Löschglied oder einen 40–60-V-MOSFET erwägen.
- **TPS54202 (SMD):** Der Regler ist kompakt, aber nicht perfekt nach Datenblatt platziert (Kondensatoren etwas weit vom Chip, Rückführung FB nah am Schaltknoten). Am Muster Spannung (5,3 V) und Welligkeit nachmessen. Wer das nicht will, nimmt die THT-Variante mit Modul.
- **PGND-Einspeisung:** Die Kabelschuhe M4 hängen mechanisch an der Platine. Eine Zugentlastung am Gehäuse vorsehen. Die 10-kΩ-Widerstände R41 und R51 liegen nahe an den Schrauben, der Kabelschuh kann sie berühren (gleiche Masse, nur mechanisch unsauber).
- **Pumpe J3 (RTC):** Die Pinfolge GND, VCC, SCL, SDA passt zum OLED, das DS3231-Modul ZS-042 hat sie umgekehrt. Mit Dupont-Kabeln verbinden oder neu belegen und mit dem Multimeter prüfen.
- **I²C-Pull-ups** sitzen auf den Modulen (Pumpe: OLED, RTC), nicht auf der Platine. Fehlen sie, 4,7 kΩ nach 3,3 V nachrüsten. Bei der Lichtsteuerung sitzen sie auf der Strommess-Platine.
- **Sicherung Pumpe:** 3 A träge reicht, weil die Firmware nur einen Kanal gleichzeitig dosiert. Laufen Kanäle gleichzeitig, 4 A träge und Netzteil 3 A.
- **SMD-Stücklisten** enthalten auch die gesteckten Teile (Klemmen, Sockel, ESP32). Der Hersteller bestückt nur die SMD-Zeilen. Drehung von SOT-23, DPAK und Spule in der Vorschau des Herstellers prüfen.

## Vor der Bestellung am echten Teil prüfen

- Pin-Zahl und Reihenabstand (25,4 mm) des gelieferten DevKitC (Klone weichen ab).
- BTT TMC2209 V1.3: Pins 4/5/6 und ob EN am Modul einen Pull-down hat. Maße des Step-down-Moduls (nur THT).
- Bauform von RTC-Modul und OLED (Pinreihenfolge GND, VCC, SCL, SDA).
- Footprints der Sicherungshalter, Klemmen und Stecker mit den gekauften Teilen vergleichen.
- Eine Elektrofachkraft soll die Lichtanlage (400 W, 230-V-Seite) vor dem Einschalten prüfen.

## Neu erzeugen

Alle Platinen entstehen aus Skripten (KiCad-Python, Freerouting, Java 25):

```powershell
$K = "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe"
$env:VARIANTE = "A"; & $K pcb/pumpe_pcb.py     # B für SMD
$env:VARIANTE = "A"; & $K pcb/licht_pcb.py
& $K pcb/routen.py pcb/pumpe/pumpe.kicad_pcb 40
& $K pcb/routen.py pcb/licht/licht.kicad_pcb 40 50
& $K pcb/strom_pcb.py
& $K pcb/routen.py pcb/strom/strom.kicad_pcb 40 20
& $K pcb/pruefen.py pcb/pumpe/pumpe_geroutet.kicad_pcb
& $K pcb/fertigung.py
```

Freerouting (`freerouting-2.6.0.jar`) liegt unter `C:\Users\49172\tools\freerouting\`.
