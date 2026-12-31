**Deutsch** | [English](README.en.md)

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
| `display43b.sc` | SolidCraft-Datei Gehäuse für das Waveshare 4.3B (Rahmen, Gehäuse, Wandhalter, Tischständer) |
| `display43b_erzeugen.py` | Erzeugt `display43b.json`. Alle Maße stehen oben in der Datei. |
| `stl/display43b-rahmen.stl` | 4.3B: Rahmen vorn, hält das Glas |
| `stl/display43b-klemmrahmen.stl` | 4.3B Variante A: Klemmrahmen 4,3 mm, liegt hinter dem Glas um das LCD und klemmt das Glas gegen die Lippe |
| `stl/display43b-abdeckung.stl` | 4.3B Variante B: Abdeckung statt Rahmen, Glas von vorn bündig eingeklebt (VHB 0,5 mm) |
| `stl/display43b-gehaeuse.stl` | 4.3B: Gehäuse hinten mit Schwalbenschwanz-Nut und USB-C-Öffnung in einer Aussparung (44 × 8 mm, nach hinten offen, `bilder/display43b-usb-aussparung.png`) |
| `stl/display43b-wandhalter.stl` | 4.3B: Wandhalter (Wand oder Schrank), 5° Neigung, Schnellaufnahme |
| `stl/display43b-tischstaender.stl` | 4.3B: Tischständer 65°, geschwungener Mittelsteg, runde Fußplatte, Schnellaufnahme |
| `stl/display43b-rahmenhalter.stl` | 4.3B: Halter zum Aufstecken auf den hinteren Aquarienrahmen (21 mm), Schnellaufnahme wie der Tischständer |
| `stl/display43b-rahmenprobe.stl` | Probestück des Rahmenhalters, zuerst drucken |
| `display_e32.sc` | SolidCraft-Datei Gehäuse für das E32R40T im Stil des 4.3B (Rahmen, Gehäuse, Wandhalter, Tischständer) |
| `display_e32_erzeugen.py` | Erzeugt `display_e32.json`. Alle Maße stehen oben in der Datei. |
| `stl/display-e32-rahmen.stl` | E32: Rahmen vorn mit Säulen für die Platine |
| `stl/display-e32-gehaeuse.stl` | E32: Gehäuse hinten mit Stiftköcher, USB-C rechts, Schwalbenschwanz-Nut |
| `stl/display-e32-wandhalter.stl` | E32: Wandhalter, 5° Neigung, Schnellaufnahme |
| `stl/display-e32-tischstaender.stl` | E32: Tischständer 65°, Schnellaufnahme |
| `schlauchhalter.sc` | SolidCraft-Datei Schlauchführung am Becken (Glashalter, Klemmschraube, Ringeinsatz, Rosette) |
| `schlauchhalter_erzeugen.py` | Erzeugt `schlauchhalter.json`. Alle Maße stehen oben in der Datei. |
| `stl/schlauchhalter-glas.stl` | Glashalter für 4 Schläuche, außen 4 mm |
| `stl/schlauchhalter-schraube.stl` | Klemmschraube zum Drucken (eigenes Gewinde, kein M10) |
| `stl/schlauchhalter-ring-54mm.stl` | Ringeinsatz mit federnden Zungen, Öffnung 54,36 mm |
| `stl/schlauch-rosette.stl` | Rosette: loser Organizer für 4 Schläuche, außen 4 mm |
| `flaschenhalter.sc`, `flaschenhalter_erzeugen.py` | Flaschenhalter für 4 Düngerflaschen unter der Pumpe (alle Maße oben im Skript) |
| `stl/flaschenhalter-*.stl` | Hälfte links und rechts, Klammer (2 ×), Einsatzring, Farbstreifen (4 ×), 2 Proberinge |
| `pumpengehaeuse-neu/` | **Alternatives Pumpengehäuse** mit Magnethauben, eigener Ordner mit [Anleitung](pumpengehaeuse-neu/README.md) |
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

## Zusammenbau Touch-Display (alte Variante, `gehaeuse_erzeugen.py`)

Ersetzt durch das neue E32-Gehäuse weiter unten. Die alten Dateien
`display-*.stl` bleiben als Alternative.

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
28,4 mm tief plus 6 mm Sockel. Bilder: `bilder/display43b-*.png`
(`-wand`, `-tisch`, `-tisch-hinten`, `-tisch-seite`, `-schnitt`, `-tisch-schnitt`, `-innen`).

Versorgung vorerst nur über USB-C. Die Öffnung sitzt **von vorn gesehen
rechts** (die Maßzeichnung zeigt die Rückseite, dort ist sie links).

**Gestaltung:** Front ohne sichtbare Schrauben, Vorderkante des Rahmens
R 2, Fenster mit 45°-Fase, 1 mm Schattenfuge an der Teilung, hintere Kante
R 3. Lüftung nur als schmale Schlitze unten und hinten oben, USB-C-Öffnung
mit runden Ecken.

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
- Rahmen: mit der Front aufs Druckbett (Mutterlöcher zeigen nach oben).
- Gehäuse: mit dem Sockel aufs Druckbett. Andruckrand (45°-Fase) und
  Nut (60°) drucken ohne Stützen.
- Wandhalter: mit der schrägen Rückseite (zur Wand) aufs Druckbett.
- Tischständer: mit der Fußplatte aufs Druckbett. Platte und Steg lehnen
  25° nach hinten und drucken ohne Stützen.
- Rahmenhalter (2026-12-30, noch nicht gedruckt): auf der Seite liegend, Stützen an der
  Schiene. Öffnung 21,2 mm, Schenkel vorn 18 mm, hinten 40 mm. Bild:
  `bilder/display43b-rahmenhalter.png`.
- Schiene (2026-12-07 enger, gilt für 4.3B und E32): seitliches Spiel je
  Flanke jetzt überall 0,02 mm (`SCHIENE_SPIEL`), vorher tatsächlich 0,07
  bis 0,02 mm. Rastbuckel 0,3 mm statt 0,4 mm (`RAST_H`). Geändert hat
  sich nur die Schiene an Wandhalter und Tischständer, das Gehäuse bleibt
  gleich. **Getestet 2026-12-07** (Tischständer 4.3B, Anycubic Cobra 4,
  PLA): Passung sitzt satt.
- Schiene (2026-12-07 nachmittags, Wunsch des Nutzers): etwas lockerer,
  Spiel je Flanke jetzt 0,1 mm (4.3B, E32 und Pumpe). Wieder nur die Schiene
  an Wandhalter und Tischständer neu drucken.

**Zusammenbau:**
1. 4 Einschmelzmuttern M3x4x5 von hinten in die Ecken des Rahmens, je 1 in
   die Schiene von Wandhalter und Tischständer (Loch 4,2 mm).
2. Display mit dem Glas nach vorn in den Rahmen legen, Moosgummi-Streifen
   (0,5 mm) auf den Andruckrand des Gehäuses, Gehäuse aufsetzen und mit
   4 × M3 × 8 Zylinderkopf (ISO 4762) von hinten durch die Ecksäulen
   verschrauben. In jeder Senkung liegt eine 0,2 mm dünne Druckbrücke,
   die Schraube stößt sie beim ersten Eindrehen durch (oder kurz mit
   einem 3-mm-Bohrer öffnen).
3. Wandhalter mit 2 Senkschrauben Ø 4 mm an Wand oder Schrank schrauben.
   Das dicke Ende gehört nach oben, das Display neigt sich 5° nach unten.
   Nicht um 180° drehen (die Nut wäre dann unten zu, das Gehäuse fiele
   heraus). Für eine Neigung nach oben `NEIGUNG_WAND = -5.0` setzen und
   neu erzeugen.
4. Gehäuse einhängen, USB-C-Kabel einstecken.

**Prüfen am Modell** (SolidCraft ab 0.56): `solidcraft-cli run
display43b_pruefen.json --in display43b.sc --results` meldet Wandstärken
(Grenze 1,2 mm), Kollisionen der Teile und alle Bohrungen. Dünn sind nur
die Druckbrücken und die spitze Kante am Andruckrand, beides gewollt.

**Foto (Raytracing):** `display43b_foto.json` stellt den Tischständer auf,
setzt weißes PLA, ein dunkles Display-Glas, drei Flächenlampen und einen
Boden. Dann `solidcraft-cli run display43b_foto.json --in display43b.sc
--save foto.sc` und `solidcraft-cli render foto.sc --setup foto --out
foto.png` (etwa 5 Minuten). Ergebnis: `bilder/display43b-foto-tisch.png`.

**Vor dem ersten Druck am echten Gerät prüfen:** Lage von USB-C und
Rückseite der Platine (nur ungefähr bekannt), Abstand der Ecksäulen zur
Platine, Platz für den USB-C-Stecker, Tasten BOOT/RESET (keine Öffnung, nur bei offenem Gehäuse).

## Gehäuse E32R40T (Entwurf 2026-12-07, noch nicht gedruckt)

Gleiche Gestaltung wie beim 4.3B. Außenmaß 118 × 70 mm, 21 mm tief plus
6 mm Sockel, Querformat. Maße aus der Maßzeichnung des Herstellers
(`E32R40T_Size.pdf`) und dem 3D-Modell (`hersteller/`). Passtest in
SolidCraft mit dem 3D-Modell: keine Überschneidung mit Rahmen und Gehäuse.
Bilder: `bilder/display-e32-*.png`.

- **USB-C** von vorn gesehen rechts (vom Nutzer bestätigt), Öffnung mit
  runden Ecken in Rahmen und Gehäuse.
- **Front ohne Schrauben:** 4 Schrauben M3 × 12 (Kunststoffschraube,
  Linsenkopf) gehen von hinten durch die Gehäusesäulen und die
  Platinenlöcher in die Säulen des Rahmens. Für Einschmelzmuttern ist
  neben dem LCD kein Platz (Säulen nur Ø 6 mm).
- **Touch frei:** Zwischen Frontplatte und Touch bleiben 0,3 mm Luft, der
  resistive Touch wird nie gedrückt. Kein Moosgummi.
- **Stiftköcher** für den Touchstift (80 mm, Ø 5 mm): waagerechte Bohrung
  hinter der Platine, Eingang von vorn gesehen **rechts**, über der
  USB-Buchse. Der Stift schaut 6 mm zum Greifen heraus. Eine enge Stelle
  6 mm hinter dem Eingang (Ø 5,15 mm, sonst Ø 5,6 mm) hält ihn. Sitzt er
  zu fest oder zu locker: `KLEMM_SPIEL` ändern und neu erzeugen.
- **Schnellaufnahme** wie beim 4.3B (gleiche Nut, Schiene und Rastbuckel,
  seit 2026-12-07 enger, siehe unten),
  Wandhalter und Tischständer mit kürzerer Platte. Keine Sicherungsschraube,
  weil die Platine die Stelle innen verdeckt.

**Drucken:** wie beim 4.3B. Rahmen mit der Front aufs Druckbett, Gehäuse
mit dem Sockel, Wandhalter mit der Rückseite, Tischständer mit der
Fußplatte. Alles ohne Stützen.

**Zusammenbau:**
1. Display mit der Touch-Fläche nach vorn in den Rahmen legen, die Löcher
   der Platine sitzen auf den Säulen.
2. Gehäuse aufsetzen und mit 4 × M3 × 12 von hinten verschrauben. Die
   Druckbrücke in jeder Senkung stößt die Schraube durch. Nicht zu fest
   anziehen.
3. Wandhalter anschrauben oder Tischständer aufstellen, Gehäuse von oben
   aufschieben, bis es einrastet. USB-C-Kabel rechts einstecken.

**Prüfen:** `solidcraft-cli run display43b_pruefen.json --in display_e32.sc
--results` (Wandstärken, Kollisionen, Bohrungen). Foto: `display_e32_foto.json`
wie beim 4.3B.

## Flaschenhalter (freigegeben 2026-12-30, Proberinge passen)

![Farbvarianten](bilder/flaschenhalter-farbvarianten.png)
![Flaschenhalter](bilder/flaschenhalter.png)

- 352 × 141 × 60 mm, so breit wie die Dosierpumpe. Die 4 Plätze sitzen in der Flucht der
  Pumpenköpfe (Abstand 85 mm), abwechselnd vorn und 44 mm weiter hinten.
- Plätze Ø 90,5 mm für Masterline (Ø 88). Für Aqua Rebell (Ø 80) den Einsatzring einlegen.
- Unterkante der Pumpe etwa 350 mm über der Stellfläche, dann bleiben über der 270 mm
  hohen Flasche rund 75 mm für den Schlauch.
- **Drucken:** Hälften mit dem Boden aufs Bett, Einsatzring mit dem Kragen aufs Bett. Die
  Hälften von unten mit 2 Klammern verbinden, 8 Gummifüße Ø 10 mm einkleben.

## Schlauchhalter am Becken (4-mm-Schlauch, freigegeben 2026-12-31, noch nicht gedruckt)

![Schlauchhalter](bilder/schlauchhalter.png)
![Ringeinsatz](bilder/schlauchhalter-ring.png)
![Rosette](bilder/schlauch-rosette.png)

- **Glashalter:** klemmt auf 12 mm Glas (6 bis 13 mm möglich) und führt die
  4 Schläuche senkrecht nach unten. Die Enden 6 mm herausschauen lassen, dann
  liegen sie 17 mm über dem Wasser (bei 25 mm Glasoberkante bis Wasser).
- **Drucken:** Glashalter auf der Seitenfläche, Schraube mit dem Kopf nach
  unten, beide ohne Stützen.
- **Ringeinsatz:** steckt 20 mm tief im Ring, so viel Platz muss dahinter frei sein.
  Mit dem Flansch nach unten drucken, ohne Stützen.
- **Rosette:** hält die 4 Schläuche unterwegs lose zusammen, die Punkte zeigen
  den Kanal. Flach drucken und zuerst eine als Probe: Die Schläuche sollen
  klemmen, aber nicht platt werden. Der Ringeinsatz klemmt noch enger
  (Bohrung 3,7 statt 4,0 mm).
- **Andere Ringgröße:** `python cad/schlauchhalter_erzeugen.py 54.36` mit dem
  gemessenen Innendurchmesser aufrufen, dann mit SolidCraft neu bauen.
