**Deutsch** | [English](verkabelung-dosierpumpe.en.md)

# Verkabelung Dosierpumpe

Stand: 2026-12-01 (elektrische Prüfung eingearbeitet). Pinbelegung **vom Nutzer bestätigt** am 2026-11-29. Die Pinbelegung steht auch in der CLAUDE.md.

## Bauteile (Vorschlag)

| Bauteil | Vorschlag | Anmerkung |
|---|---|---|
| Controller | ESP32-WROOM-32U mit externer 2,4-GHz-Antenne | vorhanden; gleiche Pins wie WROOM-32, Antenne vor dem Einschalten anstecken |
| Motortreiber | 4 × BIGTREETECH TMC2209 V1.3 | vorhanden; UART, Messwiderstand 0,11 Ω. Die mitgelieferten „Protector“-Platinen werden hier nicht gebraucht. |
| Motoren | 4 × NEMA 17 flach, 42 × 23 mm, 1,8°, 1,0 A, 3,6 Ω | bestätigt |
| Pumpen | 4 × Schlauchpumpe (Peristaltik) am Schrittmotor | bestätigt |
| Statusanzeige | OLED 0,96" SSD1306, 128×64, I2C | Text: ml heute, nächste Gabe, Fehler |
| Status-LEDs | 4 × WS2812B (eine pro Kanal) | optional, Zustand auf einen Blick |
| Not-Aus-Taster | Pilztaster mit **Öffner** (NC) | Kabelbruch löst ebenfalls Not-Aus aus |
| Uhrenmodul | RTC DS3231 mit Knopfzelle (I2C) | festgelegt; Uhrzeit ohne WLAN |
| Netzteil | 12 V, mind. 3 A | Motorversorgung |
| Spannungswandler | Step-down 12 V → 5 V, mind. 1 A (z. B. LM2596/MP1584) | versorgt den ESP32; auf **5,3 V** stellen, Poti danach mit Lack sichern |
| Kondensatoren | 4 × 100 µF / 35 V Elko | je einer direkt an VM/GND jedes Treibers |
| Kondensatoren | 1 × 470 µF / 25 V, 1 × 220 µF / 10 V, 1 × 100 nF | Sammel-Elko an X1, Elko an J4 (LEDs), Filter am Not-Aus-Eingang |
| Dioden | SB560 (Verpolschutz), 1N5822 (5 V zum ESP32), P6KE15A (Überspannung an X1) | siehe „Stromversorgung“ |
| Widerstände | 2 × 1 kΩ, 2 × 10 kΩ, 1 × 330 Ω | siehe unten |

## Pinbelegung ESP32

Vermieden werden: Strapping-Pins (GPIO 0, 2, 5, 12, 15), Flash-Pins (GPIO 6–11),
serielle Konsole (GPIO 1, 3). GPIO 34–39 sind nur Eingänge.

| Funktion | GPIO | Ziel |
|---|---|---|
| EN (alle 4 Treiber gemeinsam) | 13 | EN an allen TMC2209, + 10 kΩ Pull-up nach 3,3 V |
| Kanal 1 STEP / DIR | 25 / 26 | TMC2209 #1 |
| Kanal 2 STEP / DIR | 27 / 33 | TMC2209 #2 |
| Kanal 3 STEP / DIR | 32 / 4 | TMC2209 #3 |
| Kanal 4 STEP / DIR | 18 / 19 | TMC2209 #4 |
| TMC-UART TX | 17 | über **1 kΩ** auf die gemeinsame PDN_UART-Leitung |
| TMC-UART RX | 16 | direkt auf die gemeinsame PDN_UART-Leitung |
| I2C SDA / SCL | 21 / 22 | OLED SSD1306 (Adresse 0x3C) und RTC DS3231 (0x68) am selben Bus |
| WS2812 Daten | 23 | über 330 Ω an DIN der ersten LED |
| Not-Aus-Taster | 34 | Öffner gegen GND, + 10 kΩ Pull-up nach 3,3 V, 1 kΩ in Reihe und 100 nF nach GND (Störschutz) |
| Reserviert für RS485 TX / RX | 14 / 35 | nur falls ESP-NOW nicht zuverlässig ist |
| Reserve | 36, 39 | frei (nur Eingang) |

Kommunikation mit Display und Lichtsteuerung: ESP-NOW (Funk, keine Leitung).

Anschluss von Uhrmodul (J3) und OLED (J2) an der Leiterplatte:

![Anschluss Uhrmodul und OLED](bilder/anschluss-uhr-oled.png)

Hinweis DS3231: Viele DS3231-Module haben eine Ladeschaltung für einen Akku
(LIR2032). Mit einer normalen CR2032-Batterie diese Ladeschaltung entfernen
(Diode oder Widerstand neben dem Batteriehalter), sonst kann die Batterie
beschädigt werden. Modul mit 3,3 V versorgen.

## TMC2209 im Detail

Jeder Treiber:

| TMC2209-Pin | Anschluss |
|---|---|
| VM | +12 V (Elko 100 µF direkt daneben) |
| GND (Motorseite) | GND Netzteil |
| VIO | 3,3 V vom ESP32 |
| GND (Logikseite) | GND ESP32 |
| EN | GPIO 13 (gemeinsam) |
| STEP / DIR | siehe Tabelle oben |
| PDN_UART | gemeinsame UART-Leitung aller 4 Treiber |
| MS1 / MS2 | UART-Adresse, siehe unten |
| A1/A2/B1/B2 | Motorspulen (Spulenpaare mit Multimeter prüfen) |

UART-Adressen über MS1/MS2 (VIO = 3,3 V):

| Treiber | MS1 | MS2 | Adresse |
|---|---|---|---|
| Kanal 1 | GND | GND | 0 |
| Kanal 2 | VIO | GND | 1 |
| Kanal 3 | GND | VIO | 2 |
| Kanal 4 | VIO | VIO | 3 |

Über UART stellt die Firmware Motorstrom, Mikroschritte und den leisen
StealthChop-Modus ein und kann Fehler (Übertemperatur, Kurzschluss) lesen.
Das Poti (Vref) auf dem Modul ist dann nicht maßgeblich.

**Prüfen:** Manche TMC2209-Module haben am EN bereits einen eigenen Pull-down.
Dann würde der 10-kΩ-Pull-up nur eine halbe Spannung ergeben. Mit allen vier
gesteckten Modulen EN gegen GND messen: mindestens 3,0 V. Liegt der Wert
darunter, den Pull-up gegen **4,7 kΩ** tauschen.

**Rückfallebene Vref:** Das Poti auf jedem Modul auf ca. 0,6 A stellen. Setzt
sich ein Treiber während eines Laufs zurück (z. B. Spannungseinbruch), gilt bis
zur nächsten UART-Einstellung wieder das Poti.

## Stromversorgung

```
12 V Netzteil ──[F1 3 A träge]──[D1 SB560]──► X1 (470 µF + TVS P6KE15A)
   X1 ──┬──► VM aller 4 TMC2209 (je 100 µF Elko)          Litze 0,5 mm²
        └──► Step-down 12 V → 5,3 V ──[D2 1N5822]──► ESP32 „5V“ und J4 (LEDs, 220 µF)
ESP32 3,3 V ──────► VIO aller TMC2209, OLED VCC, Pull-ups
GND: Netzteil, Step-down, ESP32, alle Treiber, OLED, LEDs gemeinsam
```

- **D1 (Verpolschutz):** Steckt ein Netzteil mit falscher Polung, sperrt die
  Diode. Sonst wären alle vier Treiber und der Step-down sofort kaputt.
  Verlust ca. 0,35 W bei 0,7 A, an VM bleiben ca. 11,5 V.
- **F1:** Einbau-Sicherungshalter in der linken Gehäusewand, seine beiden Kabel
  sind in die Löcher von F1 gelötet (Stand 2026-12-22).
- **D2 (Rückspeiseschutz):** Beim Flashen steckt USB, während der Step-down
  läuft. Ohne D2 arbeiten beide Quellen gegeneinander. Hinter D2 liegen ca.
  4,9 V an, das reicht für ESP32 und LEDs.
- **12 V nur als isolierte Litze:** Keine blanke 12-V-Schiene neben den
  Logik-Pins. Eine Lötbrücke von 12 V auf EN oder 3,3 V würde ESP32 und alle
  Treiber zerstören.
- **5 V und GND des ESP32** als Litze 0,5 mm², nicht als dünner Draht
  (bis 0,75 A).
- **WS2812-Datenpegel:** Der ESP32 liefert 3,3 V, die LEDs erwarten bei 4,9 V
  etwa 3,4 V. Das klappt meist. Flackern die LEDs oder ist das Kabel zur ersten
  LED länger als ca. 30 cm, den Pegelwandler 74AHCT125 einsetzen (5 V versorgt,
  zwischen GPIO 23 und dem 330-Ω-Widerstand).

## Sicherheitsgedanken in der Verdrahtung

- **EN mit Pull-up:** Beim Start, bei Reset oder Absturz sind alle Treiber
  aus. Erst die Firmware schaltet sie gezielt ein.
- **Not-Aus als Öffner:** Gedrückter Taster *oder* Kabelbruch → Eingang
  geht auf High → Firmware stoppt sofort alle Kanäle und zieht EN auf High.
  Zusätzlich gibt es den Not-Aus-Schalter als Entität in Home Assistant.
  **Offen:** Der Taster wirkt bisher nur über die Firmware. Ein Not-Aus, der
  die Treiber auch bei hängender Firmware abschaltet, braucht eine kleine
  Änderung (Öffner in Reihe zur EN-Leitung). Entscheidung des Nutzers steht aus.
- **Nur ein Kanal gleichzeitig:** Die Firmware soll die Kanäle nacheinander
  dosieren. Das hält den Strombedarf klein und vermeidet Verwechslungen.
- **Motoren nie unter Spannung an- oder abstecken.** Das zerstört den
  TMC2209.

## Touch-Display

Das Touch-Display (E32R40T) braucht keine Leitung zur Dosierpumpe. Es wird
nur über USB-C mit 5 V versorgt (Netzteil mind. 1 A) und spricht mit den
anderen Geräten über WLAN.

## Motorstrom (Vorschlag)

Motor: 1,0 A Nennstrom, 3,6 Ω, 200 Schritte/Umdrehung.

| Einstellung | Wert | Begründung |
|---|---|---|
| Laufstrom (TMC2209 RMS) | 0,6 A | ca. 60 % des Nennstroms. Für eine Schlauchpumpe bei niedriger Drehzahl reicht das Moment, Motor und Treiber bleiben kühl. Bei Schrittverlusten erhöhen, **nie über 1,0 A**. Einstellung per UART über die Entität „Motorstrom“ (0,2–0,9 A). Mit vsense=1 und 0,11 Ω kann der Treiber ohnehin nicht über ca. 0,98 A. Das Poti (Vref) wirkt im UART-Betrieb nicht. |
| Haltestrom | 0 A (Treiber aus) | Zwischen den Gaben wird EN abgeschaltet. Die Rollen klemmen den Schlauch ohnehin ab, der Motor muss nichts halten. |
| Mikroschritte | 16 (3200 Schritte/Umdrehung), intern auf 256 interpoliert | leise und gleichmäßig |
| Modus | StealthChop | leise |

Strombedarf: Da immer nur ein Motor läuft, braucht die Motorseite am 12-V-Netzteil
deutlich unter 1 A. Ein 12-V-Netzteil mit 2 A reicht, 3 A sind Reserve.
Der TMC2209 braucht bei 0,6 A keinen großen Kühlkörper, ein kleiner aufgeklebter
schadet nicht.

> **Geroutete Platine:** Für die Pumpe gibt es jetzt eine fertige Leiterplatte
> (KiCad, THT und SMD) in [`pcb/`](../pcb/README.md). Das Lochraster-Layout
> unten bleibt als Alternative zum Selbstbau. Auf der Platine steckt der ESP32
> direkt, der Step-down ist ein Modul (THT) bzw. ein TPS54202 (SMD).
> Abweichung: Motorstecker Pin 1–4 = OB2, OB1, OA1, OA2 (Spulenpaare 1–2 und 3–4).

## Schaltplan

Erzeugt von `schaltplan_pumpe_erzeugen.py`. Gleiche Netznamen (Fähnchen) sind
miteinander verbunden.

![Schaltplan Dosierpumpe](schaltplan-dosierpumpe.svg)

## Lochraster-Layout

Europlatine 160 × 100 mm (63 × 39 Löcher), Ansicht von oben. Erzeugt von
`lochraster_pumpe_erzeugen.py`.

![Lochraster-Layout Dosierpumpe](lochraster-dosierpumpe.svg)

**Aufbau-Prinzip:**
- Blanke Brücken auf der Unterseite nur für: +12 V am Eingang (Spalte 0–4),
  GND-Schiene (Reihe 11), Motorspulen, Elkos. **+12 V läuft ab dem Eingang als
  isolierte Litze 0,5 mm²** zu VM jedes Treibers und zum Step-down.
- Drei blanke Sammelschienen für die Logik: **EN** (Reihe 12), **UART**
  (Reihe 13), **3,3 V** (Reihe 14), jeweils Spalte 22–60.
- Alle Signale als **isolierte Drähte** (z. B. Kupferlack- oder
  Wire-Wrap-Draht). Sie dürfen sich kreuzen. STEP/DIR laufen in eigenen
  Gassen (Reihe 15–19 und 36–38).
- ESP32 DevKitC V4 liegt unten links in zwei Buchsenleisten 1 × 19
  (Abstand 10 Löcher), **USB zum Platinenrand**, damit man flashen kann,
  ohne etwas auszubauen. Unter dem ESP32 dürfen Drähte durchlaufen.

| Teil | Lage (Spalte, Reihe) |
|---|---|
| X1 Versorgung 12 V | linker Rand, (0,1) +12 V, (0,3) GND |
| Eingang | Sammel-Elko 470 µF (2/1 Plus, 2/3 Minus), TVS P6KE15A (4/1 Kathode, 4/3 Anode) |
| Step-down 12 → 5 V | Spalte 2–6, Reihe 5–9 (IN+ 2/5, IN− 2/9, OUT+ 6/5, OUT− 6/9), Modul über Drahtbeine, Lage schematisch |
| D2 1N5822 | Reihe 5, Spalte 6 (Anode, OUT+) bis 10 (Kathode, Ring) |
| Elko 220 µF an J4 | Plus 41/26, Minus 43/26 |
| 1 kΩ + 100 nF Not-Aus | 1 kΩ Reihe 24, Spalte 55–59; 100 nF Spalte 55, Reihe 24–26 |
| TMC 1–4 | linke Leiste Spalte 24/34/44/54, rechte Leiste +5, Reihe 2–9 |
| Elko je Treiber | Spalte +6, Reihe 2 (Plus) und 3 (Minus) |
| Motorstecker M1–M4 | JST-XH 4-polig, Spalte +7, Reihe 4–7 |
| ESP32 | obere Leiste Reihe 23, untere Reihe 33, Spalte 2–20 |
| J2 OLED, J3 RTC | Reihe 27, Spalte 30–33 und 35–38 (GND, VCC, SCL, SDA) |
| J4 LEDs | Reihe 27, Spalte 41–43 (5 V, DIN, GND) |
| J5 Not-Aus | Spalte 62, Reihe 24 (SIG) und 25 (GND) |
| J6 RS485 (Reserve) | Spalte 62, Reihe 27–29 (TX 14, RX 35, GND) |
| 10 kΩ EN-Pull-up | stehend zwischen EN- und 3,3-V-Schiene (Spalte 60) |
| 10 kΩ Not-Aus-Pull-up | Spalte 60, Reihe 16–20 |
| 1 kΩ UART-TX | Reihe 35, Spalte 22–26 |
| 330 Ω WS2812 | Reihe 31, Spalte 22–26 |

**Drahtliste (isolierte Drähte):**

| Von | Nach | Zweck |
|---|---|---|
| ESP32 GPIO 25 / 26 | TMC 1 STEP / DIR | Kanal 1 |
| ESP32 GPIO 27 / 33 | TMC 2 STEP / DIR | Kanal 2 |
| ESP32 GPIO 32 / 4 | TMC 3 STEP / DIR | Kanal 3 |
| ESP32 GPIO 18 / 19 | TMC 4 STEP / DIR | Kanal 4 |
| ESP32 GPIO 13 | EN-Schiene | Treiber ein/aus |
| ESP32 GPIO 17 (TX) | 1 kΩ → UART-Schiene | UART senden |
| ESP32 GPIO 16 (RX) | UART-Seite des 1 kΩ | UART lesen |
| ESP32 3V3 | 3,3-V-Schiene | Logik-Versorgung |
| X1 +12 V (3/1) | VM von TMC 1–4 (Litze 0,5 mm², Kette am oberen Rand) | Motorversorgung |
| X1 +12 V (1/1) | Step-down IN+ (Litze 0,5 mm²) | 5-V-Versorgung |
| ESP32 5V | Kathode D2 und J4 5 V (Litze 0,5 mm²) | 5-V-Versorgung |
| ESP32 GND | Stecker-GND (Reihe 28), Litze 0,5 mm² | Masse |
| Stecker-GND | Haupt-GND (Reihe 11), Litze 0,5 mm² | Masse |
| je Treiber EN / UART / VIO | EN- / UART- / 3,3-V-Schiene | Treiber-Logik |
| je Treiber MS1 / MS2 | GND oder 3,3 V laut Adresstabelle | UART-Adresse |
| ESP32 GPIO 21 / 22 | J2 und J3 SDA / SCL | I2C |
| J2 / J3 VCC | 3,3-V-Schiene | OLED, RTC |
| ESP32 GPIO 23 | 330 Ω → J4 DIN | WS2812 |
| ESP32 GPIO 34 | 1 kΩ → J5 SIG (mit 10 kΩ nach 3,3 V, 100 nF nach GND) | Not-Aus |
| ESP32 GPIO 14 / 35 | J6 TX / RX | RS485-Reserve, nur bei Bedarf |

**Reihenfolge beim Löten:**
1. Blanke Schienen (+12 V, GND, EN, UART, 3,3 V) und die Motorbrücken legen.
2. Buchsenleisten (Treiber 2 × 1×8, ESP32 2 × 1×19), Elkos, Stecker,
   Widerstände einlöten. **Elko-Polung beachten.**
3. Isolierte Drähte nach der Drahtliste ziehen.
4. Ohne gesteckte Module: Durchgang prüfen. **Kein** Durchgang zwischen je
   zwei von +12 V, GND, EN, UART und 3,3 V (alle Paare messen). Dann 12 V
   anlegen, den Step-down auf 5,3 V stellen (hinter D2 ca. 4,9 V) und das Poti
   mit Lack sichern.
5. Erst dann ESP32 und Treiber stecken. EN messen (mindestens 3,0 V, sonst
   4,7 kΩ als Pull-up). Motoren nie unter Spannung stecken.

## Offene Punkte

- Hardware-Not-Aus (Öffner in Reihe zur EN-Leitung): **vorerst nicht gebaut** (Nutzer, 2026-12-01).
  Der Not-Aus wirkt über die Firmware. Die Platine ist vorbereitet (J7, R13). Nachrüsten mit einem
  Taster mit 2 Öffnern, dann ohne Firmware-Änderung.
- Ob das DevKitC aus dem 3er-Pack schon eine Diode zwischen USB und 5V hat,
  ist unbekannt. D2 wird deshalb immer eingebaut.

- Beim BTT TMC2209 V1.3 vor dem Löten prüfen, ob der EN-Pin einen eigenen
  Pull-down hat (siehe Hinweis oben) und ob der UART-Pin (PDN_UART) direkt
  am Stiftleiste anliegt oder per Lötbrücke freigeschaltet werden muss
  (Schaltplan/Produktseite von BTT).
