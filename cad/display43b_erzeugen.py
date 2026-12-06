"""Gehäuse für das Waveshare ESP32-S3-Touch-LCD-4.3B, gebaut mit SolidCraft.

Erzeugt display43b.json (Befehlsskript für solidcraft-cli). Bauen:
    python cad/display43b_erzeugen.py
    solidcraft-cli run cad/display43b.json --save cad/display43b.sc

Maße laut offizieller Maßzeichnung (waveshareteam/ESP32-S3-Touch-LCD-4.3B,
hardware/dimensions/ESP32-S3-Touch-LCD-4.3-B.pdf):
  Glas 112,4 x 75,1 mm, Ecken R4; Sichtfläche 95,54 x 54,36 mm, Rand links,
  rechts, oben 8,43 mm (unten also 12,31 mm); Glas + LCD 4,8 mm dick;
  Tiefe bis zur Schraubklemme 17,4 mm; Rückseite ca. 104 mm breit.

Koordinaten: x nach rechts, y nach oben, z nach hinten (z = 0 ist die Front).

Teile:
  Rahmen       vorne, hält das Glas; 4 Senkschrauben M3 x 12 (DIN 7991)
  Gehaeuse     hinten, 4 Einschmelzmuttern M3x4x5 in den Ecksäulen,
               Öffnungen für USB-C (links) und das 12-V-Kabel (unten)
  Halterplatte Keil mit 5° Neigung für Wand oder Schrank, 4 Einschmelzmuttern
               M3x4x5; das Gehäuse wird von innen mit 4 x M3 x 8 angeschraubt.
               Um 180° gedreht neigt sich das Display nach oben statt nach unten.
"""
import json
import math
from pathlib import Path

# ------------------------------------------------------------- Parameter
GLAS_B, GLAS_H = 112.4, 75.1
SPIEL = 0.3                       # Luft um das Glas
TASCHE_B, TASCHE_H, TASCHE_R = GLAS_B + 2 * SPIEL, GLAS_H + 2 * SPIEL, 4.3
VA_B, VA_H = 95.54, 54.36
VA_DY = (12.31 - 8.43) / 2        # Sichtfläche sitzt 1,94 mm über der Glasmitte
FENSTER_RAND = 1.0                # Fenster etwas größer als die Sichtfläche
AUSSEN_B, AUSSEN_H, AUSSEN_R = 128.0, 90.0, 6.0
LIPPE = 2.0                       # Rahmen vor dem Glas
GLAS_DICK = 4.8
DICHTUNG = 0.5                    # Moosgummi hinter dem Glas
RAHMEN_T = LIPPE + GLAS_DICK + DICHTUNG          # 7,3
WAND = 2.4
RUECKWAND = 3.0
INNEN_HINTEN = LIPPE + 17.4 + 6.0                # 6 mm Platz für Kabel
HINTEN = INNEN_HINTEN + RUECKWAND
ANDRUCK_B, ANDRUCK_H = 108.0, 70.0               # Öffnung, deren Rand das Glas andrückt
FASE = 7.6                        # 45°-Übergang zur Wand, druckt ohne Stützen
ECKE_X, ECKE_Y = 58.5, 39.5       # Schrauben Rahmen -> Gehäuse
SAEULE_D = 9.0
MUTTER_LOCH_D, MUTTER_LOCH_T = 4.2, 5.5          # für Einschmelzmutter M3x4x5
M3_DURCH = 3.4
SENK_D = 6.6
HALTER_B, HALTER_H, HALTER_R = 90.0, 60.0, 4.0
HALTER_MIN = 6.0
NEIGUNG = 5.0                     # Grad
HALTER_X, HALTER_Y = 35.0, 20.0   # Schrauben Gehäuse -> Halterplatte
WANDSCHRAUBE_Y = 18.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0

befehle = []


def b(cmd, **p):
    befehle.append({"command": cmd, "params": p})


n_skizze = 0


def platte(z, breite, hoehe, radius, tiefe, op, koerper, dy=0.0, taper=None, name=None):
    """Abgerundetes Rechteck in der Ebene z, nach hinten extrudiert."""
    global n_skizze
    n_skizze += 1
    s = f"s{n_skizze}"
    b("sketch.create", plane="XY", offset=z, name=s)
    b("sketch.rectangle.rounded", p0=[-breite / 2, dy - hoehe / 2], p1=[breite / 2, dy + hoehe / 2], radius=radius)
    b("sketch.finish")
    p = {"sketch": s, "distance": tiefe, "operation": op}
    if taper is not None:
        p["taper"] = taper
    if op == "new":
        p["body_name"] = koerper
    else:
        p["targets"] = [koerper]
    if name:
        p["name"] = name
    b("solid.extrude", **p)


def kasten(koerper, x0, x1, y0, y1, z0, z1, op="cut"):
    b("solid.box", corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0,
      operation=op, targets=[koerper])


def zylinder(koerper, x, y, z, d, h, achse="Z", op="cut"):
    b("solid.cylinder", diameter=d, height=h, base=[x, y, z], axis=achse, operation=op, targets=[koerper])


ecken = [(sx * ECKE_X, sy * ECKE_Y) for sx in (-1, 1) for sy in (-1, 1)]

# --------------------------------------------------------------- Rahmen
platte(0, AUSSEN_B, AUSSEN_H, AUSSEN_R, RAHMEN_T, "new", "Rahmen", name="Rahmen")
platte(0, VA_B + 2 * FENSTER_RAND, VA_H + 2 * FENSTER_RAND, 1.5, LIPPE, "cut", "Rahmen", dy=VA_DY, name="Fenster")
platte(LIPPE, TASCHE_B, TASCHE_H, TASCHE_R, GLAS_DICK + DICHTUNG, "cut", "Rahmen", name="Glastasche")
for x, y in ecken:
    zylinder("Rahmen", x, y, 0, M3_DURCH, RAHMEN_T)
    b("solid.cone", diameter=SENK_D, top_diameter=M3_DURCH, height=(SENK_D - M3_DURCH) / 2,
      base=[x, y, 0], operation="cut", targets=["Rahmen"])

# -------------------------------------------------------------- Gehäuse
platte(RAHMEN_T, AUSSEN_B, AUSSEN_H, AUSSEN_R, HINTEN - RAHMEN_T, "new", "Gehaeuse", name="Gehaeuse")
platte(RAHMEN_T, ANDRUCK_B, ANDRUCK_H, 2.0, FASE, "cut", "Gehaeuse", taper=45, name="Andruckrand")
platte(RAHMEN_T + FASE, AUSSEN_B - 2 * WAND, AUSSEN_H - 2 * WAND, AUSSEN_R - WAND,
       INNEN_HINTEN - RAHMEN_T - FASE, "cut", "Gehaeuse", name="Innenraum")
for x, y in ecken:
    zylinder("Gehaeuse", x, y, RAHMEN_T, SAEULE_D, INNEN_HINTEN - RAHMEN_T, op="join")
    zylinder("Gehaeuse", x, y, RAHMEN_T, MUTTER_LOCH_D, MUTTER_LOCH_T)
# USB-C links (Lage laut Zeichnung nur ungefähr: großzügig)
kasten("Gehaeuse", -AUSSEN_B / 2 - 1, -53, -4.5, 8.5, 9.0, 17.0)
# 12-V-Kabel unten, daneben eine Öse für einen Kabelbinder
zylinder("Gehaeuse", -20, -AUSSEN_H / 2 - 1, 20, 6.5, WAND + 2, achse="Y")
innen_unten = -AUSSEN_H / 2 + WAND
kasten("Gehaeuse", -15, -9, innen_unten - 0.5, innen_unten + 6, 16, 24, op="join")
kasten("Gehaeuse", -13, -11, innen_unten - 0.1, innen_unten + 4, 15, 25)
# Lüftung: Schlitze unten und seitlich oben (oben keine, wegen Spritzwasser)
for x in (0, 8, 16, 24, 32):
    kasten("Gehaeuse", x - 1, x + 1, -AUSSEN_H / 2 - 1, innen_unten + 0.5, 14, 24)
for sx in (-1, 1):
    for z in (16, 19.5, 23):
        kasten("Gehaeuse", sx * (AUSSEN_B / 2 + 1), sx * (AUSSEN_B / 2 - WAND - 0.5), 24, 36, z - 1, z + 1)
# Schrauben zur Halterplatte durch die Rückwand
for sx in (-1, 1):
    for sy in (-1, 1):
        zylinder("Gehaeuse", sx * HALTER_X, sy * HALTER_Y, INNEN_HINTEN - 0.5, M3_DURCH, RUECKWAND + 1)

# --------------------------------------------------------- Halterplatte
dicke_max = HALTER_MIN + HALTER_H * math.tan(math.radians(NEIGUNG))
platte(HINTEN, HALTER_B, HALTER_H, HALTER_R, dicke_max, "new", "Halterplatte", name="Halterplatte")
# Keil: alles hinter der schrägen Ebene weg (unten 6 mm, oben dicker)
b("solid.box", corner=[-70, -HALTER_H / 2 - 10, HINTEN + HALTER_MIN], length=140, width=HALTER_H + 40, height=40,
  operation="new", body_name="Keilschnitt")
b("solid.move", bodies=["Keilschnitt"], axis=[1, 0, 0], angle=f"{NEIGUNG} deg",
  origin=[0, -HALTER_H / 2, HINTEN + HALTER_MIN])
b("solid.combine", target="Halterplatte", tools=["Keilschnitt"], operation="cut")
for sx in (-1, 1):
    for sy in (-1, 1):
        zylinder("Halterplatte", sx * HALTER_X, sy * HALTER_Y, HINTEN, MUTTER_LOCH_D, MUTTER_LOCH_T)
for sy in (-1, 1):
    y = sy * WANDSCHRAUBE_Y
    zylinder("Halterplatte", 0, y, HINTEN, WANDSCHRAUBE_D, dicke_max + 1)
    b("solid.cone", diameter=WANDSCHRAUBE_SENK, top_diameter=WANDSCHRAUBE_D,
      height=(WANDSCHRAUBE_SENK - WANDSCHRAUBE_D) / 2, base=[0, y, HINTEN], operation="cut",
      targets=["Halterplatte"])

hier = Path(__file__).parent
(hier / "display43b.json").write_text(json.dumps({"commands": befehle}, indent=1), encoding="utf-8")
print(f"{len(befehle)} Befehle, Tiefe Gehäuse {HINTEN:.1f} mm, Halterplatte {HALTER_MIN:.1f}-{dicke_max:.2f} mm")
