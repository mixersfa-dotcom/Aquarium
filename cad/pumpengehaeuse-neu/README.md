**Deutsch** | [English](README.en.md)

# Alternatives Pumpengehäuse „Pumpengehäuse neu“

Glattes Gehäuse für die Dosierpumpe mit abnehmbaren Magnethauben, freigegeben
am 2026-12-29. Es ist eine **Alternative** zum Gehäuse `pumpe2` (siehe
[Stückliste](../../doku/stueckliste.md)). Platine, Pumpen und Elektronik sind
dieselben. **Noch nicht gedruckt**, zuerst einen Probedruck machen.

![Farbvarianten](bilder/farbvarianten.png)
![Aufbau](bilder/aufbau.png)
![Linke Haube abgenommen](bilder/haube-abgenommen.png)
![Tischständer](bilder/tischstaender.png)
![Unterseite](bilder/unterseite.png)

- Außenmaß 352 × 110 × 158 mm (B × T × H), in der Mitte geteilt, jedes Teil
  passt auf einen Drucker mit 256 × 256 × 256 mm.
- Zwei Hauben (je 2 Pumpen) halten mit Magneten und lassen sich zum
  Schlauchwechsel nach vorn abziehen. Runde Fenster zeigen die Pumpenrotoren.
- Je Kanal ein Lichtstreifen, die LED scheint durch 0,4 mm Kunststoff.
  **Hauben deshalb in einer hellen Farbe drucken.**
- OLED links in einem hellen Rahmen, Not-Aus rechts.
- DC-Buchse und Sicherungshalter unten links, mit Tropfrille. Antenne innen.
- Wandhalter und höhenverstellbarer Tischständer mit lockererer
  Schwalbenschwanz-Aufnahme (0,3 statt 0,1 mm Spiel je Flanke). Beide passen
  auch an das Gehäuse `pumpe2`.

## Farben

| Variante | hell: Hauben, Mittelteil, Rückteil, Sockel, OLED-Rahmen, Halter | dunkel: Bedienleiste, Frontplatte |
|---|---|---|
| 1 | Hellgrau | Anthrazit |
| 2 | Weiß | Petrol |
| 3 | Creme | Olivgrün |

Material: PETG oder ASA.

## Druckteile (`stl/`)

| Datei | Drucklage |
|---|---|
| `pumpe-neu-haube-links.stl`, `-rechts.stl` | Front aufs Bett |
| `pumpe-neu-bedienleiste-links.stl`, `-rechts.stl` | Front aufs Bett |
| `pumpe-neu-frontplatte-links.stl`, `-rechts.stl` | Front aufs Bett |
| `pumpe-neu-oled-rahmen.stl` | Front aufs Bett |
| `pumpe-neu-mittelteil-links.stl`, `-rechts.stl` | Vorderkante aufs Bett |
| `pumpe-neu-rueckteil-links.stl`, `-rechts.stl` | Rückwand aufs Bett |
| `pumpe-neu-sockel-links.stl`, `-rechts.stl` | Nut nach oben |
| `pumpe-neu-wandhalter.stl` | Rückseite aufs Bett |
| `pumpe-neu-tischstaender-unterteil.stl` | Fuß aufs Bett |
| `pumpe-neu-tischstaender-schiebeteil.stl` | Rückseite aufs Bett |

## Schrauben und Magnete

| Menge | Teil | Zweck |
|---|---|---|
| 16 | Magnet Ø 8 × 3 mm | 8 in den Hauben, 8 in der Frontplatte, einkleben |
| 32 | Einschmelzmutter M3 × 4 × 5 | 8 Ecksäulen, 8 Frontplatte, 8 Bedienleiste, 8 Sockel |
| 24 | Schraube M3 × 10 | 8 Rückteil von hinten, 16 Frontplatte und Bedienleiste von innen |
| 8 | Schraube M3 × 8 | Sockel von innen an die Rückwand |
| 7 | Schraube M3 × 12 mit Mutter | Hälften in der Mitte verbinden |
| 4 | Schraube M3 × 6, selbstschneidend | Pumpenplatine (Lochbild 142 × 92) |
| 2 | Rändelschraube M4 × 16, Einschmelzmutter M4 × 8 | Tischständer klemmen |

Vor dem Einkleben die Magnete paarweise zusammenhalten und die Polung
anzeichnen, sonst stoßen sich Haube und Frontplatte ab.

## Neu bauen

Alle Maße stehen oben in den Skripten. Aus dem Projektordner:

```powershell
python cad/pumpengehaeuse-neu/pumpengehaeuse_neu_erzeugen.py
& "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/pumpengehaeuse-neu/pumpengehaeuse_neu.json --save cad/pumpengehaeuse-neu/pumpengehaeuse_neu.sc
python cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter_erzeugen.py
& "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter.json --save cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter.sc
```
