**Deutsch** | [English](verkabelung-lichtsteuerung.en.md)

# Verkabelung Lichtsteuerung

Stand: 2026-12-01 (elektrische Prüfung eingearbeitet). **Teilweise festgelegt:**

- Festgelegt (Nutzer, 2026-12-01): 12-V-LED-Streifen. Pro Kanal schaltet ein MOSFET IRLB8721, selbst auf Lochraster gelötet. **11 Kanäle** (Festlegung 2026-12-01, Kanal 8–11 als Reserve), **gerechnet mit 30 W pro Kanal** (2,5 A, zusammen 330 W, 27,5 A). Kanäle lassen sich koppeln (siehe unten).
- Board festgelegt (2026-12-01): **ESP32-WROOM-32U DevKitC V4** (USB-C, externe Antenne, in ESPHome `esp32dev`). Es hängt über Stecker J1 an der Platine. ESP32 und Step-down sitzen neben der Platine. Die Antenne muss angesteckt sein, bevor das Board eingeschaltet wird.

Schaltplan: [`schaltplan-lichtsteuerung.svg`](schaltplan-lichtsteuerung.svg)

![Schaltplan Lichtsteuerung](schaltplan-lichtsteuerung.svg)

Lochraster-Layout: [`lochraster-lichtsteuerung.svg`](lochraster-lichtsteuerung.svg)

![Lochraster-Layout Lichtsteuerung](lochraster-lichtsteuerung.svg)

Beide Bilder werden von `schaltplan_erzeugen.py` und `lochraster_erzeugen.py`
erzeugt. Für Änderungen das Skript anpassen und neu ausführen.

> **Geroutete Platine:** Für die Lichtsteuerung gibt es jetzt eine fertige
> Leiterplatte (KiCad, THT und SMD, 2 oz Kupfer) in [`pcb/`](../pcb/README.md).
> Der ESP32 steckt direkt auf der Platine, Step-down und Dioden sitzen ebenfalls
> darauf. J1 mit Dupont-Kabel und X2a/X2b entfallen: Die Masse wird mit
> Ringkabelschuhen M4 (X12, X13) an beiden Enden der Schiene eingespeist.
> Gate-Widerstände sind jetzt 220 Ω. Das Lochraster-Layout unten bleibt als Alternative.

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
| MOSFET | 11 | IRLB8721 (TO-220) | schaltet die Minus-Leitung eines Streifens. Bei 3,3 V am Gate leitet er gut, garantiert ist das laut Datenblatt aber erst ab 4,5 V. Ungünstig gerechnet ca. 0,3 W bei 2,5 A (+17 K), kein Kühlkörper nötig. Beim ersten Test prüfen (siehe unten) |
| Widerstand | 11 | 100 Ω | zwischen GPIO und Gate, begrenzt den Umladestrom |
| Widerstand | 11 | 10 kΩ | Gate nach GND: Kanal bleibt aus beim Einschalten, Flashen und Neustart |
| Sicherungsverteiler | 1 | Kfz-Sicherungsdose mit gemeinsamem Plus, mind. 12 Plätze, **Summenstrom mind. 40 A, Einspeisung über Gewindebolzen M5/M6** | verteilt +12 V auf die Streifen, nicht auf der Platine. Durch die Schiene fließen bis 28 A |
| Sicherung | 11 | 4 A Flachsicherung (Standard oder Mini, passend zum Verteiler) | schützt die Leitung zu jedem Streifen (2,5 A Dauerstrom) |
| Sicherung | 1 | 1 A Flachsicherung | F13, Zuleitung zum Step-down |
| Sicherung | 1 | 40 A träge, mit Halter (z. B. Maxi-Flachsicherung 40 A mit Einzelhalter) | Hauptsicherung in der 12-V-Zuleitung |
| Netzteil | 1 | 12 V, mind. 400 W (z. B. Mean Well LRS-450-12, 37,5 A) | 11 × 30 W = 330 W, mit 20 % Reserve |
| Step-down | 1 | 12 V → 5 V, mind. 1 A (z. B. MP1584 oder LM2596) | versorgt den ESP32, sitzt neben der Platine. Auf **5,3 V** stellen, Poti mit Lack sichern |
| Diode | 1 | 1N5819 | D3, Verpolschutz vor Step-down IN+ |
| Diode | 1 | 1N5822 | D4, zwischen Step-down OUT+ und ESP32 5V: keine Rückspeisung, wenn beim Flashen USB steckt |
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

I²C der Strommessung (Stecker J5): SDA = GPIO 13, SCL = GPIO 14.

## Strommessung pro Kanal (INA226, 2026-12-14)

Verkabelung mit Netzteil, Sicherungsverteiler, Strommess-Platine, Streifen und
Lichtplatine: [`verkabelung-licht-strom.svg`](verkabelung-licht-strom.svg)
(erzeugt von `verkabelung_strom_erzeugen.py`).

![Verkabelung Licht und Strommessung](verkabelung-licht-strom.svg)

Erkennt einen ausgefallenen Streifen (Kanal soll leuchten, zieht aber kaum
Strom) und einen MOSFET, der nicht mehr abschaltet (Kanal soll aus sein, es
fließt trotzdem Strom). Meldung per ntfy, am Display und in Home Assistant
(„LED-Kanal gestört“, „LED-Störung“). Dazu die Lichtleistung in Watt.

- **Strommess-Platine** (`pcb/strom/`, 158 × 46 mm, SMD vom Hersteller
  bestückt, Entscheidung des Nutzers 2026-12-15): 11 × INA226 mit je einem
  Shunt 20 mΩ (2512), **high-side** in der Plus-Leitung zwischen
  Sicherungsverteiler und Streifen. Je Kanal eine Klemme: **links EIN** (von
  der Sicherung), **rechts AUS** (zum Streifen). VBUS misst auf der Seite AUS.
  Stückliste: `doku/stueckliste-lichtplatine.md`.
- **Shunt 20 mΩ:** bei 2,5 A 50 mV Abfall und 0,125 W, bei 4 A (Sicherung)
  80 mV, knapp unter dem Messbereich des INA226 (81,9 mV).
- **Adressen fest verdrahtet**, nichts zu löten: Kanal 1 = 0x40 … Kanal 11 =
  0x4A (A1/A0 an GND, VS, SDA oder SCL, siehe Kopf von `pcb/strom_pcb.py`).
- **I²C:** Stecker J1 der Strommess-Platine 1:1 an J5 der Lichtplatine
  (GND, 3V3, SCL = GPIO 14, SDA = GPIO 13), 4-adriges Kabel, höchstens ca.
  30 cm. Eigener Bus, 400 kHz. Die Pull-ups (4,7 kΩ) sitzen auf der
  Strommess-Platine, sonst nirgends.
- **Messleitungen** gehen getrennt von der Unterkante der Shunt-Pads ab
  (Kelvin-Anschluss), der Laststrom fließt von oben in die Pads.
- **Einlernen:** Die Firmware merkt sich je Kanal den Strom bei voller
  Helligkeit (lernt nur nach oben, ab 30 % Helligkeit). Nach dem Tausch eines
  Streifens „Ströme neu einlernen“ drücken.
- Fehlt die Strommess-Platine, läuft das Licht normal weiter. Im Log stehen dann
  I²C-Fehler, die Überwachung meldet nichts.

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
- **Step-down und ESP32** sitzen neben der Platine. Der Step-down bekommt +12 V über F13 (1 A) und D3 aus dem Sicherungsverteiler und versorgt den ESP32 über D4 (5V-Pin).
- **Gemeinsame Masse als Stern:** Step-down IN− **nur** an den Punkt SD− auf der
  Platine (neben J1-GND), ESP32-GND über J1. **Keine** eigene GND-Leitung vom
  Step-down zum Netzteil. Sonst fließt ein Teil der 27,5 A Rückstrom über das
  Dupont-Kabel und den ESP32 (Resets, WLAN-Störungen).
- **Flashen:** Mit D4 darf USB stecken, während der Step-down läuft. Ohne D4
  vorher den ESP32 vom Step-down trennen.
- **Leitungslänge zu den Streifen:** 0,75 mm² verliert 0,15 V pro Meter
  Leitungslänge (bei 2,5 A). Ab ca. 2 m **1,5 mm²** nehmen.
- **Streifen mit gemeinsamem Plus (RGB/RGBW):** Teilen sich mehrere Kanäle
  einen Plus-Draht, müssen Sicherung und Draht für die Summe ausgelegt sein
  (z. B. 3 × 2,5 A = 7,5 A: Sicherung 7,5 A, 1,5 mm²). Bei einfarbigen
  Streifen gilt 4 A / 0,75 mm² wie oben.
- **Brücken an X2a und X2b** (Klemme → Schiene) als Kupferdraht 2,5 mm², sie tragen bis ca. 14 A.
- **Signalleitungen** auf der Platine als isolierter Draht, weil die Reihen dicht nebeneinander liegen.
- **Litzen** in Schraubklemmen immer mit **Aderendhülsen**, am Sicherungsverteiler mit Flachsteckhülsen 6,3 mm.
- **Zuleitung 6 mm²** kurz und frei verlegen (nicht im Bündel), weil F1 40 A nahe an der Grenze des Querschnitts liegt.
- **Pinbelegung IRLB8721:** Von vorn gesehen (Schrift lesbar, Beine unten):
  links G, Mitte D, rechts S. Die Metallfahne ist mit D verbunden. Sie darf
  nichts berühren, das an GND liegt.
- **Am Aquarium:** Netzteil mit Schutzleiter, Netzklemmen abdecken, Zugentlastung.
  Das LRS-450-12 hat einen Lüfter: nicht in ein geschlossenes Gehäuse einbauen.
  Steckdose über einen **FI-Schutzschalter 30 mA**. Die 230-V-Seite nur fest
  verdrahten und vor dem ersten Einschalten von einer Elektrofachkraft prüfen lassen.

## Lochraster-Layout

Europlatine 160 × 100 mm. Spalte 0–62 von links nach rechts, Reihe 0–38 von
oben nach unten, Ansicht von oben. Beim Löten von unten ist alles gespiegelt.

| Teil | Lage |
|---|---|
| J1 zum ESP32 | Spalte 1, Reihe 25–36: GND, G1 … G11 |
| GND-Schiene | Reihe 24, Spalte 1–62 |
| X2a (GND-Einspeisung links) | Spalte 1, Reihe 18 und 20 |
| X2b (GND-Einspeisung rechts) | Spalte 62, Reihe 24 und 26 (Raster 5,08 mm) |
| SD− (Step-down IN−) | Spalte 2, Reihe 22, Brücke zur Schiene |
| Kanal k (k = 1 … 11), x = 3 + 5 · (k − 1) | Klemme LED− in Spalte x+2 und x+4, Reihe 2; MOSFET G/D/S in Spalte x+1/x+2/x+3, Reihe 16; 10 kΩ Spalte x, Reihe 19–24; 100 Ω Spalte x+1, Reihe 19–26; Signal Reihe 25 + k |

Reihenfolge beim Löten:

1. GND-Schiene (Reihe 24) und Drain-Leitungen (Spalte x+2, Reihe 2–16) legen.
2. Klemmen, MOSFETs und Widerstände einsetzen und verlöten.
3. Gate-Knoten, Source-Brücken und Signalleitungen ziehen.
4. X2a, X2b und J1 bestücken.
5. Step-down (neben der Platine) vor dem Anschluss des ESP32 auf 5,3 V
   einstellen (Poti, Multimeter), hinter D4 liegen dann ca. 4,9 V. Poti mit
   Lack sichern.

Zwischen zwei MOSFET-Fahnen bleiben nur etwa 2,5 mm. Die MOSFETs gerade
einlöten, die Fahnen dürfen sich nie berühren (jede Fahne ist ein anderer Drain).

## Erster Test

1. Ohne Streifen: ESP32 flashen und Testlicht einschalten. Am Drain jedes
   Kanals gegen +12 V messen: Bei 100 % fließt Strom, bei 0 % nicht. Einfacher
   geht es mit einer 12-V-Glühlampe oder einem kurzen Streifenstück als Last.
2. Kanal für Kanal einen Streifen anschließen. Nach einigen Minuten bei 100 %
   prüfen, ob der MOSFET handwarm bleibt.
3. Bei 100 % und voller Last die Spannung zwischen Drain und Source messen:
   **höchstens 0,10 V**. Liegt sie darüber, leitet der MOSFET bei 3,3 V nicht
   gut genug. Dann den MOSFET tauschen oder einen Gate-Treiber einsetzen.
4. Gekoppelte Kanäle (Streifen über 30 W): Fällt einer der beiden MOSFETs aus,
   trägt der andere den ganzen Strom (5 A, ca. 1 W). Für solche Streifen einen
   kleinen isolierten Kühlkörper vorsehen (Fahne = Drain).

## Offene Punkte

- Streifentyp: **einfarbig** (Nutzer, 2026-12-01). Pro Kanal ein eigener Plus-Draht, 4-A-Sicherung und 0,75 mm² bleiben richtig.
- Leitungen zu den Streifen: **ca. 1,5 m mit 1,5 mm²** (Nutzer, 2026-12-01). Spannungsabfall 2 · 2,5 A · 1,5 m · 0,0225 / 1,5 mm² = 0,11 V (ca. 0,9 %), unkritisch. Die 4-A-Sicherung schützt die Leitung.
- Steckdose am Aquarium: **hängt an einem FI 30 mA** (Nutzer, 2026-12-01).
