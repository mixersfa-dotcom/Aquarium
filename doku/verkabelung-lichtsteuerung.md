# Verkabelung Lichtsteuerung

Stand: 2026-12-01. **Teilweise festgelegt:**

- Festgelegt (Nutzer, 2026-12-01): 12-V-LED-Streifen. Pro Kanal schaltet ein MOSFET IRLB8721, selbst auf Lochraster gelötet. **11 Kanäle** (Festlegung 2026-12-01, Kanal 8–11 als Reserve), **gerechnet mit 30 W pro Kanal** (2,5 A, zusammen 330 W, 27,5 A). Kanäle lassen sich koppeln (siehe unten).
- Board festgelegt (2026-12-01): **ESP32-WROOM-32U DevKitC V4** (USB-C, externe Antenne, in ESPHome `esp32dev`). Es hängt über Stecker J1 an der Platine. ESP32 und Step-down sitzen neben der Platine. Die Antenne muss angesteckt sein, bevor das Board eingeschaltet wird.

Schaltplan: [`schaltplan-lichtsteuerung.svg`](schaltplan-lichtsteuerung.svg)

![Schaltplan Lichtsteuerung](schaltplan-lichtsteuerung.svg)

Lochraster-Layout: [`lochraster-lichtsteuerung.svg`](lochraster-lichtsteuerung.svg)

![Lochraster-Layout Lichtsteuerung](lochraster-lichtsteuerung.svg)

Beide Bilder werden von `schaltplan_erzeugen.py` und `lochraster_erzeugen.py`
erzeugt. Für Änderungen das Skript anpassen und neu ausführen.

## Prinzip

12-V-Streifen haben ihre Vorwiderstände schon eingebaut. Sie brauchen deshalb
keinen Konstantstrom-Treiber, sondern nur einen Schalter in der Minus-Leitung.
Der MOSFET schaltet diesen Schalter im PWM-Takt des ESP32 (1 kHz) ein und aus.
Das Tastverhältnis bestimmt die Helligkeit.

Ein Kanal:

```
+12 V ──[F 4 A]──► LED+  Streifen  LED− ──► Drain (D)
                                            IRLB8721
GPIO ──[100 Ω]──┬──────────────────────────► Gate (G)
                │
              [10 kΩ]
                │
GND ────────────┴──────────────────────────── Source (S)
```

## Bauteile

| Bauteil | Menge | Wert / Typ | Zweck |
|---|---|---|---|
| MOSFET | 11 | IRLB8721 (TO-220) | schaltet die Minus-Leitung eines Streifens. Bei 3,3 V am Gate voll leitend. Bei 2,5 A etwa 0,15 W Verlust, kein Kühlkörper nötig |
| Widerstand | 11 | 100 Ω | zwischen GPIO und Gate, begrenzt den Umladestrom |
| Widerstand | 11 | 10 kΩ | Gate nach GND: Kanal bleibt aus beim Einschalten, Flashen und Neustart |
| Sicherungsverteiler | 1 | Kfz-Sicherungsdose mit gemeinsamem Plus, mind. 12 Plätze, für Flachsicherungen | verteilt +12 V auf die Streifen, nicht auf der Platine |
| Sicherung | 11 | 4 A Flachsicherung (Standard oder Mini, passend zum Verteiler) | schützt die Leitung zu jedem Streifen (2,5 A Dauerstrom) |
| Sicherung | 1 | 1 A Flachsicherung | F13, Zuleitung zum Step-down |
| Sicherung | 1 | 40 A träge, mit Halter (z. B. Maxi-Flachsicherung 40 A mit Einzelhalter) | Hauptsicherung in der 12-V-Zuleitung |
| Netzteil | 1 | 12 V, mind. 400 W (z. B. Mean Well LRS-450-12, 37,5 A) | 11 × 30 W = 330 W, mit 20 % Reserve |
| Step-down | 1 | 12 V → 5 V, mind. 1 A (z. B. MP1584 oder LM2596) | versorgt den ESP32, sitzt neben der Platine |
| Schraubklemmen | 13 | 2-polig, Raster 5,08 mm, mind. 16 A | X2a und X2b (GND-Einspeisung links und rechts), 11 × LED− |
| Stiftleiste | 1 | 1 × 12, Raster 2,54 mm, plus Dupont-Kabel zum ESP32 | J1: GND, G1–G11 |
| Lochrasterplatine | 1 | Europlatine 160 × 100 mm, Raster 2,54 mm | Aufbau (63 × 39 Löcher) |
| Kupferdraht | ca. 20 cm | massiv 2,5 mm², blank oder abisoliert | GND-Schiene |

## Pinbelegung (festgelegt 2026-12-01)

Nur reine Ausgänge, keine Strapping-Pins. Bei einem Board mit PSRAM (WROVER)
sind GPIO 16 und 17 belegt, dann müssen andere Pins her.

| Kanal | GPIO | MOSFET |
|---|---|---|
| 1 | 16 | Q1 |
| 2 | 17 | Q2 |
| 3 | 18 | Q3 |
| 4 | 19 | Q4 |
| 5 | 21 | Q5 |
| 6 | 22 | Q6 |
| 7 | 23 | Q7 |
| 8 | 25 | Q8 (Reserve) |
| 9 | 26 | Q9 (Reserve) |
| 10 | 27 | Q10 (Reserve) |
| 11 | 32 | Q11 (Reserve) |

## Kanäle koppeln („brücken“)

Jeder Kanal hat in der Firmware die Einstellung „Kanal k gekoppelt an“. Ein
gekoppelter Kanal läuft genau wie der gewählte: gleiches Maximum, gleicher
Tagesverlauf, gleiches Wetter. Ketten werden aufgelöst (K9 → K8 → K7 heißt:
K9 läuft wie K7).

Wozu:
- **Streifen über 30 W:** Beide LED−-Klemmen (z. B. K7 und K8) an das Minus des
  Streifens, K8 an K7 koppeln. Jeder MOSFET trägt dann etwa die Hälfte. Die
  Plus-Leitung braucht dann eine Sicherung und einen Querschnitt für den
  Gesamtstrom, z. B. 60 W: 5 A, Sicherung 7,5 A, Leitung 1 mm².
- **Reservekanal mitlaufen lassen:** z. B. ein zweiter Streifen gleicher Farbe.

Am Display steht bei einem gekoppelten Kanal „= K7“ statt des Maximums.

## Aufbau und Leitungen

- **Hoher Strom nicht über die Lochraster-Leiterbahnen.** Die Lötaugen halten
  keine 27,5 A. Deshalb:
  - +12 V läuft vom Netzteil über F1 zum Kfz-Sicherungsverteiler und von dort über F2–F12 direkt zu den Streifen. Diese Leitung geht gar nicht über die Platine.
  - Die Rückleitung (LED−) kommt auf die Platine zum Drain.
  - Alle Source-Beine sitzen an einer **GND-Schiene aus massivem Kupferdraht (2,5 mm²)**. Die Schiene ist in jedem Loch verlötet und wird an **beiden Enden** eingespeist: X2a links und X2b rechts, je zwei Leitungen 2,5 mm² an −V des Netzteils. So fließen durch keine Klemme mehr als etwa 7 A.
- **Querschnitte:**
  - Netzteil → F1 → Sicherungsverteiler: 6 mm².
  - GND-Einspeisung X2a und X2b: alle vier Pole mit je 2,5 mm² zum Netzteil (−V). Das LRS-450-12 hat mehrere −V-Klemmen.
  - Zu jedem Streifen (LED+ und LED−): mindestens 0,75 mm² (2,5 A).
  - Source-Beine zur GND-Schiene: kurze Drahtstücke 1,5 mm².
- **Step-down und ESP32** sitzen neben der Platine. Der Step-down bekommt +12 V über F13 (1 A) aus dem Sicherungsverteiler und versorgt den ESP32 (5V/VIN).
- **Gemeinsame Masse:** GND von Netzteil, Step-down und ESP32 verbinden.
  Sonst sieht der MOSFET die 3,3 V am Gate nicht.
- **Pinbelegung IRLB8721:** Von vorn gesehen (Schrift lesbar, Beine unten):
  links G, Mitte D, rechts S. Die Metallfahne ist mit D verbunden. Sie darf
  nichts berühren, das an GND liegt.
- **Am Aquarium:** Netzteil mit geschlossenem Gehäuse und Schutzleiter.
  Platine in ein Gehäuse, Leitungen mit Zugentlastung. Die 230-V-Seite nur
  fest verdrahten.

## Lochraster-Layout

Europlatine 160 × 100 mm. Spalte 0–62 von links nach rechts, Reihe 0–38 von
oben nach unten, Ansicht von oben. Beim Löten von unten ist alles gespiegelt.

| Teil | Lage |
|---|---|
| J1 zum ESP32 | Spalte 1, Reihe 25–36: GND, G1 … G11 |
| GND-Schiene | Reihe 24, Spalte 1–62 |
| X2a (GND-Einspeisung links) | Spalte 1, Reihe 18 und 20 |
| X2b (GND-Einspeisung rechts) | Spalte 62, Reihe 22 und 26 |
| Kanal k (k = 1 … 11), x = 3 + 5 · (k − 1) | Klemme LED− in Spalte x+2 und x+4, Reihe 2; MOSFET G/D/S in Spalte x+1/x+2/x+3, Reihe 16; 10 kΩ Spalte x, Reihe 19–24; 100 Ω Spalte x+1, Reihe 19–26; Signal Reihe 25 + k |

Reihenfolge beim Löten:

1. GND-Schiene (Reihe 24) und Drain-Leitungen (Spalte x+2, Reihe 2–16) legen.
2. Klemmen, MOSFETs und Widerstände einsetzen und verlöten.
3. Gate-Knoten, Source-Brücken und Signalleitungen ziehen.
4. X2a, X2b und J1 bestücken.
5. Step-down (neben der Platine) vor dem Anschluss des ESP32 auf 5,0 V
   einstellen (Poti, Multimeter).

Zwischen zwei MOSFET-Fahnen bleiben nur etwa 2,5 mm. Die MOSFETs gerade
einlöten, die Fahnen dürfen sich nie berühren (jede Fahne ist ein anderer Drain).

## Erster Test

1. Ohne Streifen: ESP32 flashen und Testlicht einschalten. Am Drain jedes
   Kanals gegen +12 V messen: Bei 100 % fließt Strom, bei 0 % nicht. Einfacher
   geht es mit einer 12-V-Glühlampe oder einem kurzen Streifenstück als Last.
2. Kanal für Kanal einen Streifen anschließen. Nach einigen Minuten bei 100 %
   prüfen, ob der MOSFET handwarm bleibt.
