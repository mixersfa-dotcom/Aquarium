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
| `stl/pumpe-distanzplatte.stl` | Distanzplatte Motor–Pumpenkopf, 6,5 mm, 4 × drucken |

## Neu bauen nach Änderungen

```
python cad/gehaeuse_erzeugen.py
"C:\Program Files\SolidCraft\solidcraft-cli.exe" run cad/gehaeuse.json --save cad/gehaeuse.sc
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
