# Gehäuse und Druckteile

Erstellt mit **SolidCraft**. Alle Teile sind einfarbig und liegen als
eigene STL-Dateien in `stl/`.

| Datei | Teil |
|---|---|
| `gehaeuse.sc` | SolidCraft-Datei mit allen Teilen (zum Ansehen und Ändern) |
| `gehaeuse_erzeugen.py` | Erzeugt das Bauskript `gehaeuse.json`. Alle Maße stehen oben in der Datei. |
| `stl/display-rahmen.stl` | Touch-Display: Rahmen mit Fenster und Abstandshaltern |
| `stl/display-rueckdeckel.stl` | Touch-Display: Rückdeckel mit Stützen |
| `stl/display-tischstaender.stl` | Tischständer, 65° Neigung |
| `stl/display-wandhalter.stl` | Wandhalter (U-Schiene, Gehäuse seitlich einschieben) |
| `stl/pumpe-distanzplatte.stl` | Distanzplatte Motor–Pumpenkopf, 6,5 mm (nur ohne Pumpengehäuse nötig) |
| `pumpengehaeuse.sc` | SolidCraft-Datei Pumpengehäuse, mit Platzhaltern für Köpfe, Motoren, Not-Aus, OLED und Platine |
| `pumpengehaeuse_erzeugen.py` | Erzeugt `pumpengehaeuse.json`. Alle Maße stehen oben in der Datei. |
| `stl/pumpe-gehaeuse-links.stl` | Pumpengehäuse, linke Hälfte (Kanal 1–2, Not-Aus, DC-Buchse) |
| `stl/pumpe-gehaeuse-rechts.stl` | Pumpengehäuse, rechte Hälfte (Kanal 3–4, OLED, Antenne) |
| `stl/pumpe-deckel-links.stl`, `stl/pumpe-deckel-rechts.stl` | Deckel des Pumpengehäuses |
| `display43b.sc` | SolidCraft-Datei Gehäuse für das Waveshare 4.3B (Rahmen, Gehäuse, Wandhalter, Tischständer) |
| `display43b_erzeugen.py` | Erzeugt `display43b.json`. Alle Maße stehen oben in der Datei. |
| `stl/display43b-rahmen.stl` | 4.3B: Rahmen vorn, hält das Glas |
| `stl/display43b-gehaeuse.stl` | 4.3B: Gehäuse hinten mit Schwalbenschwanz-Nut, USB-C und DC-Buchse |
| `stl/display43b-wandhalter.stl` | 4.3B: Wandhalter (Wand oder Schrank), 5° Neigung, Schnellaufnahme |
| `stl/display43b-tischstaender.stl` | 4.3B: Tischständer 65°, Schnellaufnahme |
| `bilder/` | Vorschaubilder |

## Neu bauen nach Änderungen

```
python cad/gehaeuse_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/gehaeuse.json --save cad/gehaeuse.sc
python cad/display43b_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/display43b.json --save cad/display43b.sc
python cad/pumpengehaeuse_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/pumpengehaeuse.json --save cad/pumpengehaeuse.sc
```

## Zusammenbau Touch-Display

1. Display mit der Touch-Fläche nach vorn in den Rahmen legen. Die vier
   Löcher der Platine sitzen auf den Abstandshaltern.
2. Rückdeckel auflegen. Die Stützen drücken auf die Platine.
3. Mit 4 × M3 × 12 (Kunststoffschrauben) von hinten durch Deckel und
   Platine in die Abstandshalter schrauben. Nicht zu fest anziehen.
4. Das USB-C-Kabel geht rechts durch die Aussparung.

Zwischen Frontplatte und Touch-Oberfläche bleiben 0,3 mm Luft, damit der
resistive Touch nicht dauerhaft gedrückt wird.

## Grundlage

Maße aus dem 3D-Modell des Herstellers (lcdwiki, `E32R40T_3D.zip`). Die
Datei wird nicht mit hochgeladen. Neu laden von
https://www.lcdwiki.com/res/E32R40T/E32R40T_3D.zip nach
`cad/hersteller/`. Passtest in SolidCraft: keine Überschneidung zwischen
Display und Gehäuse.

Noch nicht am echten Teil geprüft: das Flachbandkabel des Displays an der
Platinenkante (im 3D-Modell nicht enthalten) und die Lage der BOOT- und
RESET-Taste (im Gehäuse nicht zugänglich, zum Flashen wird USB benutzt).

## Pumpengehäuse (Variante 1, Frontreihe)

![Vorderseite](bilder/pumpengehaeuse-vorn.png)

- Außenmaß 293 × 85 × 143 mm (B × T × H). Zwei Hälften je 146,5 mm, am
  Mittelflansch mit 6 × M3 × 12 und Muttern verbunden.
- Pumpenköpfe C90A (57 × 57 mm) im Abstand von 68 mm. Dazwischen bleiben
  11 mm für Deckel und Klappbügel. Unterkante der Köpfe 38 mm über dem
  Tisch, darunter ist Platz für die Schläuche.
- Die Frontplatte ist 6,5 mm dick und ersetzt die Distanzplatte. Die 4
  M3-Schrauben gehen durch Kopf und Front in den Motor (Lochbild 31 mm,
  Bohrung Ø 23 für den Motorbund).
- Über jedem Kopf eine Kanal-LED: die runde WS2812-Platine (Ø 10 mm) sitzt
  von innen in einer Tasche (Ø 10,6, 3,5 mm tief), nach vorn ein Lichtloch
  Ø 5 mm. Festkleben, z. B. mit Heißkleber.
- Links oben Not-Aus 16 mm (Bohrung 16,3 mm). Der Taster erlaubt nur 1–5 mm
  Plattenstärke, deshalb ist die Front dort von innen auf 4 mm ausgespart
  (Ø 28 mm für die Mutter).
- Rechts oben OLED 0,96" (QIQIAZI) in einer Tasche von innen
  (29,2 × 28,5 mm, 2 mm tief). Sichtfenster 25 × 14 mm, 2 mm über der
  Modulmitte. Die Anschlussstifte zeigen nach oben.
- Rückwand: DC-Buchse (Ø 11, links unten) und SMA-Antennenbuchse (Ø 6,5,
  rechts oben). Lochrasterplatine 150 × 100 mm senkrecht an der Rückwand auf
  4 Abstandshaltern (8 mm, Lochabstand 142 × 92 mm), über die Fuge hinweg.
  Erst die Hälften verschrauben, dann die Platine einsetzen.
- Lüftung: Schlitze in beiden Seitenwänden und im Deckel über der Platine.
- Druck: Gehäusehälften auf dem Boden stehend, Deckel flach. Ohne
  Stützmaterial, bis auf die Bohrungen in der Front (waagerecht, klein).

Passtest in SolidCraft: keine Überschneidung zwischen Gehäuse und
Platzhaltern (Köpfe, Tüllen, Motoren, Not-Aus, OLED, Platine mit 30 mm
hohen Bauteilen).

Noch am echten Teil zu prüfen: Lage der Motorachse im Pumpenkopf (als mittig
angenommen), Größe der DC-Einbaubuchse, Lage des OLED-Sichtfensters (keine Maßzeichnung
vom Händler, aus Fotos abgeschätzt), Bohrungen in der Lochrasterplatine.

## Gehäuse Waveshare 4.3B (Entwurf 2026-12-06, noch nicht gedruckt)

Maße aus der offiziellen Maßzeichnung von Waveshare. Außenmaß 128 × 90 mm,
30,4 mm tief plus 6 mm Sockel. Bilder: `bilder/display43b-*.png`
(`-wand`, `-tisch`, `-schnitt`, `-tisch-schnitt`, `-innen`).

Seitenangaben **von vorn gesehen**: USB-C rechts, DC-Buchse links unten
(die Maßzeichnung zeigt die Rückseite, dort ist es umgekehrt).

**Schnellaufnahme:** Hinten am Gehäuse sitzt ein Sockel mit
Schwalbenschwanz-Nut (60°, unten offen, oben Anschlag). Wandhalter und
Tischständer haben dieselbe Schiene und enden 3 mm unter der
Gehäuseoberkante, von vorn sieht man sie nicht. Gehäuse von oben aufsetzen
und nach unten schieben, bis es am Anschlag hörbar in zwei flache
Rastbuckel klickt. Es hält durch Nut und Gewicht. Abnehmen: kräftig nach
oben ziehen. Für feste Montage
zusätzlich eine M3 × 10 von innen durch die Rückwand in die
Einschmelzmutter der Schiene schrauben.

**Drucken** (erst PLA, später PETG oder ASA):
- Rahmen: mit der Front aufs Druckbett.
- Gehäuse: mit dem Sockel aufs Druckbett. Andruckrand (45°-Fase) und
  Nut (60°) drucken ohne Stützen.
- Wandhalter: mit der schrägen Rückseite (zur Wand) aufs Druckbett.
- Tischständer: auf der Seite liegend.
- Rastet es zu fest oder zu locker: `RAST_H` (Höhe der Buckel, 0,4 mm)
  anpassen und neu erzeugen.

**Zusammenbau:**
1. 4 Einschmelzmuttern M3x4x5 in die Ecksäulen des Gehäuses, je 1 in die
   Schiene von Wandhalter und Tischständer (Loch 4,2 mm).
2. DC-Einbaubuchse einsetzen, innen mit zwei kurzen Litzen an VIN und GND
   der Schraubklemme. Polarität vor dem ersten Einschalten messen.
3. Moosgummi-Streifen (0,5 mm) auf den Andruckrand, Display mit dem Glas
   nach vorn in den Rahmen legen, Rahmen aufsetzen und mit
   4 × M3 × 12 Senkkopf (DIN 7991) von vorn verschrauben.
4. Wandhalter mit 2 Senkschrauben Ø 4 mm an Wand oder Schrank schrauben.
   Das dicke Ende gehört nach oben, das Display neigt sich 5° nach unten.
   Nicht um 180° drehen (die Nut wäre dann unten zu, das Gehäuse fiele
   heraus). Für eine Neigung nach oben `NEIGUNG_WAND = -5.0` setzen und
   neu erzeugen.
5. Gehäuse einhängen, Netzteil an die DC-Buchse.

**Vor dem ersten Druck am echten Gerät prüfen:** Lage von USB-C und
Rückseite der Platine (nur ungefähr bekannt), Abstand der Ecksäulen und
der DC-Buchse zur Platine, Bohrung der DC-Buchse (8,2 mm für M8-Gewinde),
Tasten BOOT/RESET (keine Öffnung, nur bei offenem Gehäuse).
