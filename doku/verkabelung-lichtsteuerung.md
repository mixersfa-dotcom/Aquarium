# Verkabelung Lichtsteuerung

Stand: 2026-12-01. **Teilweise festgelegt:**

- Festgelegt (Nutzer, 2026-12-01): 12-V-LED-Streifen mit je ca. 25 W. Pro Kanal schaltet ein MOSFET IRLB8721, selbst auf Lochraster gelötet.
- Noch offen: das ESP32-Board und damit die GPIOs (Vorschlag unten). Ebenfalls offen: ob die 25 W pro Streifen oder insgesamt gelten. Der Schaltplan rechnet vorsichtig mit 25 W pro Kanal.

Schaltplan: [`schaltplan-lichtsteuerung.svg`](schaltplan-lichtsteuerung.svg)

![Schaltplan Lichtsteuerung](schaltplan-lichtsteuerung.svg)

## Prinzip

12-V-Streifen haben ihre Vorwiderstände schon eingebaut. Sie brauchen deshalb
keinen Konstantstrom-Treiber, sondern nur einen Schalter in der Minus-Leitung.
Der MOSFET schaltet diesen Schalter im PWM-Takt des ESP32 (1 kHz) ein und aus.
Das Tastverhältnis bestimmt die Helligkeit.

Ein Kanal:

```
+12 V ──[F 3 A]──► LED+  Streifen  LED− ──► Drain (D)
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
| MOSFET | 7 | IRLB8721 (TO-220) | schaltet die Minus-Leitung eines Streifens. Bei 3,3 V am Gate schon voll leitend, bei 2 A ohne Kühlkörper |
| Widerstand | 7 | 100 Ω | zwischen GPIO und Gate, begrenzt den Umladestrom |
| Widerstand | 7 | 10 kΩ | Gate nach GND: Kanal bleibt aus beim Einschalten, Flashen und Neustart |
| Sicherung | 7 | 3 A flink, mit Halter (z. B. Kfz-Flachsicherung Mini) | schützt die dünne Leitung zu jedem Streifen |
| Sicherung | 1 | 20 A träge, mit Halter | Hauptsicherung in der 12-V-Zuleitung |
| Netzteil | 1 | 12 V, mind. 250 W (z. B. Mean Well LRS-350-12) | bei 7 × 25 W = 175 W, mit Reserve |
| Step-down | 1 | 12 V → 5 V, mind. 1 A | versorgt den ESP32 |
| Schraubklemmen | 14 + 2 | Raster 5,08 mm | LED+ / LED− pro Kanal, +12 V und GND |
| Lochrasterplatine | 1 | ca. 10 × 15 cm | Aufbau |

## Pinbelegung (Vorschlag, nicht bestätigt)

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

## Aufbau und Leitungen

- **Hoher Strom nicht über die Lochraster-Leiterbahnen.** Die Lötaugen halten
  keine 15 A. Deshalb:
  - +12 V läuft vom Netzteil über F1 auf einen Verteiler oder eine Klemmleiste, von dort über F2–F8 direkt zu den Streifen. Diese Leitung geht gar nicht über die Platine.
  - Die Rückleitung (LED−) kommt auf die Platine zum Drain.
  - Alle Source-Beine sitzen an einer **GND-Schiene aus verzinntem Kupferdraht (1,5 mm²)**. Die Schiene ist auf der ganzen Länge verlötet und mit 2,5 mm² an −V des Netzteils angeschlossen.
- **Querschnitte:** Zuleitung Netzteil ↔ Platine 2,5 mm². Zu jedem Streifen
  mindestens 0,75 mm² (2,1 A).
- **Gemeinsame Masse:** GND von Netzteil, Step-down und ESP32 verbinden.
  Sonst sieht der MOSFET die 3,3 V am Gate nicht.
- **Pinbelegung IRLB8721:** Von vorn gesehen (Schrift lesbar, Beine unten):
  links G, Mitte D, rechts S. Die Metallfahne ist mit D verbunden. Sie darf
  nichts berühren, das an GND liegt.
- **Am Aquarium:** Netzteil mit geschlossenem Gehäuse und Schutzleiter.
  Platine in ein Gehäuse, Leitungen mit Zugentlastung. Die 230-V-Seite nur
  fest verdrahten.

## Erster Test

1. Ohne Streifen: ESP32 flashen und Testlicht einschalten. Am Drain jedes
   Kanals gegen +12 V messen: Bei 100 % fließt Strom, bei 0 % nicht. Einfacher
   geht es mit einer 12-V-Glühlampe oder einem kurzen Streifenstück als Last.
2. Kanal für Kanal einen Streifen anschließen. Nach einigen Minuten bei 100 %
   prüfen, ob der MOSFET handwarm bleibt.
