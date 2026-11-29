# Verkabelung Dosierpumpe

Stand: 2026-11-29. **Vom Nutzer bestätigt.** Die Pinbelegung steht auch in der CLAUDE.md.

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
| Spannungswandler | Step-down 12 V → 5 V, mind. 1 A (z. B. LM2596/MP1584) | versorgt den ESP32 |
| Kondensatoren | 4 × 100 µF / 35 V Elko | je einer direkt an VM/GND jedes Treibers |
| Widerstände | 1 × 1 kΩ, 2 × 10 kΩ, 1 × 330 Ω | siehe unten |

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
| Not-Aus-Taster | 34 | Öffner gegen GND, + 10 kΩ Pull-up nach 3,3 V |
| Reserviert für RS485 TX / RX | 14 / 35 | nur falls ESP-NOW nicht zuverlässig ist |
| Reserve | 36, 39 | frei (nur Eingang) |

Kommunikation mit Display und Lichtsteuerung: ESP-NOW (Funk, keine Leitung).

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
Dann würde der 10-kΩ-Pull-up nur eine halbe Spannung ergeben. Vor dem Einbau
Schaltplan bzw. Datenblatt des konkreten Moduls ansehen.

## Stromversorgung

```
12 V Netzteil ──┬──► VM aller 4 TMC2209 (je 100 µF Elko)
                └──► Step-down 12 V → 5 V ──► ESP32 „VIN“/„5V“
ESP32 3,3 V ──────► VIO aller TMC2209, OLED VCC, Pull-ups
GND: Netzteil, Step-down, ESP32, alle Treiber, OLED, LEDs gemeinsam
WS2812: 5 V vom Step-down, GND gemeinsam
```

## Sicherheitsgedanken in der Verdrahtung

- **EN mit Pull-up:** Beim Start, bei Reset oder Absturz sind alle Treiber
  aus. Erst die Firmware schaltet sie gezielt ein.
- **Not-Aus als Öffner:** Gedrückter Taster *oder* Kabelbruch → Eingang
  geht auf High → Firmware stoppt sofort alle Kanäle und zieht EN auf High.
  Zusätzlich gibt es den Not-Aus-Schalter als Entität in Home Assistant.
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

## Offene Punkte

- Beim BTT TMC2209 V1.3 vor dem Löten prüfen, ob der EN-Pin einen eigenen
  Pull-down hat (siehe Hinweis oben) und ob der UART-Pin (PDN_UART) direkt
  am Stiftleiste anliegt oder per Lötbrücke freigeschaltet werden muss
  (Schaltplan/Produktseite von BTT).
