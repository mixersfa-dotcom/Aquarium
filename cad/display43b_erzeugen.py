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
Alle Teile stehen in der Lage, in der sie zusammengebaut sind (Gehäuse auf
der Schiene eingerastet). Der Tischständer ist um 25° nach hinten gekippt
gebaut, seine Standfläche ist also schräg zu den Achsen.

Teile:
  Rahmen        vorne, hält das Glas; 4 Senkschrauben M3 x 12 (DIN 7991)
  Gehaeuse      hinten, 4 Einschmelzmuttern M3x4x5 in den Ecksäulen,
                USB-C links, DC-Einbaubuchse 5,5 x 2,1 rechts unten,
                hinten ein Sockel mit Schwalbenschwanz-Nut (Schnellaufnahme)
  Wandhalter    Keil mit 5° Neigung nach unten (Wand oder Schrank), Schiene und
                Rastbuckel. Nicht drehen; für Neigung nach oben NEIGUNG_WAND = -5.
  Tischstaender 65° zur Tischfläche, gleiche Schiene und Rastbuckel,
                Vertiefungen für 4 Gummifüße Ø 10 mm.

Schnellaufnahme: Gehäuse von oben auf die Schiene schieben, bis es am Anschlag
hörbar in zwei Rastbuckel klickt. Es hält durch Nut und Gewicht. Abnehmen:
kräftig nach oben ziehen. Wand- und Tischhalter enden 3 mm unter der
Gehäuseoberkante und sind von vorn nicht zu sehen. Zusätzlich kann eine M3 x 10 von innen durch die Rückwand in
eine Einschmelzmutter in der Schiene geschraubt werden (Sicherung).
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
FENSTER_RAND = 1.0
AUSSEN_B, AUSSEN_H, AUSSEN_R = 128.0, 90.0, 6.0
LIPPE = 2.0
GLAS_DICK = 4.8
DICHTUNG = 0.5                    # Moosgummi hinter dem Glas
RAHMEN_T = LIPPE + GLAS_DICK + DICHTUNG          # 7,3
WAND = 2.4
RUECKWAND = 3.0
INNEN_HINTEN = LIPPE + 17.4 + 8.0                # 8 mm Platz für Kabel und Buchse
HINTEN = INNEN_HINTEN + RUECKWAND                # Rückseite Gehäuse
ANDRUCK_B, ANDRUCK_H = 108.0, 70.0
FASE = 7.6
ECKE_X, ECKE_Y = 58.5, 39.5
SAEULE_D = 9.0
MUTTER_LOCH_D, MUTTER_LOCH_T = 4.2, 5.5          # Einschmelzmutter M3x4x5
M3_DURCH = 3.4
SENK_D = 6.6
BUCHSE_LOCH = 8.2                 # DC-Einbaubuchse 5,5 x 2,1 mit M8-Gewinde
BUCHSE_Y = -37.5

# Schnellaufnahme (Schwalbenschwanz 60°)
SOCKEL_B, SOCKEL_H, SOCKEL_T = 60.0, 56.0, 6.0
NUT_B = 30.0                      # Breite der Nut an der Sockelfläche
NUT_T = 5.0
NUT_OBEN = 22.0                   # Nut endet hier (Anschlag), unten offen
SCHIENE_SPIEL = 0.3
SCHIENE_T = 4.5
SCHWALBE = math.tan(math.radians(30))            # Flanke 60° zur Fläche
SICHERUNG_T = 7.0                 # Loch für die Mutter in der Schiene (M3 x 10)
PLATTE_B = 90.0
PLATTE_UNTEN, PLATTE_OBEN = -35.0, 42.0          # 3 mm unter der Gehäuseoberkante: von vorn unsichtbar
PLATTE_MIN = 6.0
NEIGUNG_WAND = 5.0
RAST_X, RAST_Y = 24.0, -22.0     # Rastbuckel am Halter, Mulden im Sockel
RAST_D, RAST_H = 3.0, 0.4        # Buckel (Spiel der Schiene in z ca. 0,5 mm)
MULDE_D, MULDE_T = 3.6, 0.6
WANDSCHRAUBE_X, WANDSCHRAUBE_Y = 37.0, 10.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0
# Tischständer
NEIGUNG_TISCH = 65.0              # Display zur Tischfläche
FUSS_T = 4.0
FUSS_VORN, FUSS_HINTEN = -22.0, 62.0             # entlang der Tischfläche
WANGE_T = 5.0
GUMMIFUSS_D, GUMMIFUSS_T = 10.5, 1.0

befehle = []


def b(cmd, **p):
    befehle.append({"command": cmd, "params": p})


n_skizze = 0


def skizze(**p):
    global n_skizze
    n_skizze += 1
    s = f"s{n_skizze}"
    b("sketch.create", name=s, **p)
    return s


def platte(z, breite, hoehe, radius, tiefe, op, koerper, dy=0.0, taper=None, name=None):
    """Abgerundetes Rechteck in der Ebene z, nach hinten extrudiert."""
    s = skizze(plane="XY", offset=z)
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


def profil_y(punkte_xz, y0, laenge, op, koerper, name=None):
    """Profil in der x-z-Ebene (Punkte als (x, z)), von y0 aus nach oben extrudiert."""
    s = skizze(plane="XZ", offset=y0)        # Skizze: x = +X, y = -Z, Normale +Y
    pts = [[x, -z] for x, z in punkte_xz]
    b("sketch.line", points=pts + [pts[0]])
    b("sketch.finish")
    p = {"sketch": s, "distance": laenge, "operation": op, "targets": [koerper]}
    if name:
        p["name"] = name
    b("solid.extrude", **p)


def profil_x(punkte_yz, breite, op, koerper, name=None):
    """Profil in der y-z-Ebene (Punkte als (y, z)), symmetrisch um x = 0 extrudiert."""
    s = skizze(plane="YZ")                   # Skizze: x = +Y, y = +Z
    pts = [[y, z] for y, z in punkte_yz]
    b("sketch.line", points=pts + [pts[0]])
    b("sketch.finish")
    p = {"sketch": s, "distance": breite, "direction": "symmetric", "operation": op, "targets": [koerper]}
    if name:
        p["name"] = name
    b("solid.extrude", **p)


def kasten(koerper, x0, x1, y0, y1, z0, z1, op="cut"):
    b("solid.box", corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0,
      operation=op, targets=[koerper])


def zylinder(koerper, x, y, z, d, h, achse="Z", op="cut"):
    b("solid.cylinder", diameter=d, height=h, base=[x, y, z], axis=achse, operation=op, targets=[koerper])


ecken = [(sx * ECKE_X, sy * ECKE_Y) for sx in (-1, 1) for sy in (-1, 1)]
SOCKEL_Z = HINTEN + SOCKEL_T      # Fläche, an der Gehäuse und Halter anliegen
SOCKEL_OBEN = SOCKEL_H / 2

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
# DC-Einbaubuchse rechts unten, hinter der Platine
zylinder("Gehaeuse", AUSSEN_B / 2 - WAND - 3, BUCHSE_Y, INNEN_HINTEN - 4.0, BUCHSE_LOCH, WAND + 5, achse="X")
# Lüftung: Schlitze unten und seitlich oben (oben keine, wegen Spritzwasser)
innen_unten = -AUSSEN_H / 2 + WAND
for x in (-24, -16, -8, 0, 8, 16, 24):
    kasten("Gehaeuse", x - 1, x + 1, -AUSSEN_H / 2 - 1, innen_unten + 0.5, 14, 24)
for sx in (-1, 1):
    for z in (16, 19.5, 23):
        kasten("Gehaeuse", sx * (AUSSEN_B / 2 + 1), sx * (AUSSEN_B / 2 - WAND - 0.5), 24, 36, z - 1, z + 1)
# Sockel mit Schwalbenschwanz-Nut, unten offen, oben Anschlag
platte(HINTEN, SOCKEL_B, SOCKEL_H, 3.0, SOCKEL_T, "join", "Gehaeuse", name="Sockel")
nb, nt = NUT_B / 2, NUT_B / 2 + NUT_T * SCHWALBE
profil_y([(-nb, SOCKEL_Z + 0.1), (nb, SOCKEL_Z + 0.1), (nt, SOCKEL_Z - NUT_T), (-nt, SOCKEL_Z - NUT_T)],
         -SOCKEL_OBEN - 1, NUT_OBEN + SOCKEL_OBEN + 1, "cut", "Gehaeuse", name="Nut")
# Mulden für die Rastbuckel
for sx in (-1, 1):
    b("solid.cone", diameter=MULDE_D, top_diameter=MULDE_D / 2, height=-MULDE_T,
      base=[sx * RAST_X, RAST_Y, SOCKEL_Z], operation="cut", targets=["Gehaeuse"])
# Sicherungsschraube von innen
zylinder("Gehaeuse", 0, 0, INNEN_HINTEN - 0.5, M3_DURCH, SOCKEL_Z - NUT_T - INNEN_HINTEN + 1)


# ------------------------------------------------ Schiene mit Rastbuckeln
def schienenplatte(koerper, dicke_unten, dicke_oben):
    """Platte hinter dem Gehäuse mit Schiene, Rastbuckeln und Sicherungsmutter."""
    hoehe = PLATTE_OBEN - PLATTE_UNTEN
    dy = (PLATTE_OBEN + PLATTE_UNTEN) / 2
    platte(SOCKEL_Z, PLATTE_B, hoehe, 4.0, max(dicke_unten, dicke_oben), "new", koerper, dy=dy, name=koerper)
    if dicke_oben != dicke_unten:
        # Keil: Rückseite schräg (unten dicke_unten, oben dicke_oben)
        winkel = math.degrees(math.atan((dicke_oben - dicke_unten) / hoehe))
        b("solid.box", corner=[-70, PLATTE_UNTEN - 20, SOCKEL_Z + dicke_unten], length=140, width=hoehe + 60,
          height=40, operation="new", body_name=f"{koerper}_keil")
        b("solid.move", bodies=[f"{koerper}_keil"], axis=[1, 0, 0], angle=f"{winkel} deg",
          origin=[0, PLATTE_UNTEN, SOCKEL_Z + dicke_unten])
        b("solid.combine", target=koerper, tools=[f"{koerper}_keil"], operation="cut")
    # Schiene (Spiel 0,3 mm an den Flanken, 0,5 mm zum Nutgrund)
    sb = NUT_B / 2 - SCHIENE_SPIEL
    st = sb + SCHIENE_T * SCHWALBE
    unten = -SOCKEL_OBEN
    profil_y([(-sb, SOCKEL_Z + 0.5), (sb, SOCKEL_Z + 0.5), (st, SOCKEL_Z - SCHIENE_T), (-st, SOCKEL_Z - SCHIENE_T)],
             unten, NUT_OBEN - SCHIENE_SPIEL - unten, "join", koerper, name=f"{koerper}_schiene")
    zylinder(koerper, 0, 0, SOCKEL_Z - SCHIENE_T, MUTTER_LOCH_D, SICHERUNG_T)
    # Zwei flache Rastbuckel: der Sockel gleitet nur die letzten 6 mm darüber
    # und klickt am Ende in seine Mulden
    for sx in (-1, 1):
        b("solid.cone", diameter=RAST_D, top_diameter=RAST_D / 2, height=-RAST_H,
          base=[sx * RAST_X, RAST_Y, SOCKEL_Z], operation="join", targets=[koerper])


# ------------------------------------------------------------ Wandhalter
keil = (PLATTE_OBEN - PLATTE_UNTEN) * math.tan(math.radians(abs(NEIGUNG_WAND)))
dicke_unten, dicke_oben = (PLATTE_MIN, PLATTE_MIN + keil) if NEIGUNG_WAND >= 0 else (PLATTE_MIN + keil, PLATTE_MIN)
schienenplatte("Wandhalter", dicke_unten, dicke_oben)
for sx in (-1, 1):
    x = sx * WANDSCHRAUBE_X
    zylinder("Wandhalter", x, WANDSCHRAUBE_Y, SOCKEL_Z - 1, WANDSCHRAUBE_D, max(dicke_unten, dicke_oben) + 2)
    b("solid.cone", diameter=WANDSCHRAUBE_SENK, top_diameter=WANDSCHRAUBE_D,
      height=(WANDSCHRAUBE_SENK - WANDSCHRAUBE_D) / 2, base=[x, WANDSCHRAUBE_Y, SOCKEL_Z], operation="cut",
      targets=["Wandhalter"])

# --------------------------------------------------------- Tischständer
# Gebaut in den Achsen des Gehäuses; der Tisch ist um 25° gekippt.
# Richtung "oben" (senkrecht zum Tisch) und "nach hinten" (entlang des Tischs):
k = math.radians(90 - NEIGUNG_TISCH)
OBEN = (0.0, math.cos(k), -math.sin(k))
HINTENW = (0.0, math.sin(k), math.cos(k))


def u_v(y, z):
    return y * OBEN[1] + z * OBEN[2], y * HINTENW[1] + z * HINTENW[2]


T_DICKE = PLATTE_MIN
schienenplatte("Tischstaender", T_DICKE, T_DICKE)
# Tischhöhe: tiefster Punkt von Gehäuse und Platte, darunter der Fuß
tief = min(u_v(y, z)[0] for y, z in [(-AUSSEN_H / 2, 0), (-AUSSEN_H / 2, HINTEN), (PLATTE_UNTEN, SOCKEL_Z),
                                      (PLATTE_UNTEN, SOCKEL_Z + T_DICKE)])
fuss_oben = tief - 1.0
tisch = fuss_oben - FUSS_T


def kasten_tisch(koerper, x0, x1, u0, u1, v0, v1, op, name):
    """Kasten in Tisch-Achsen: erst achsparallel, dann um x gekippt."""
    b("solid.box", corner=[x0, u0, v0], length=x1 - x0, width=u1 - u0, height=v1 - v0,
      operation="new", body_name=name)
    b("solid.move", bodies=[name], axis=[1, 0, 0], angle=f"{-(90 - NEIGUNG_TISCH)} deg", origin=[0, 0, 0])
    b("solid.combine", target=koerper, tools=[name], operation=op)


hw = PLATTE_B / 2
kasten_tisch("Tischstaender", -hw, hw, tisch, fuss_oben, FUSS_VORN, FUSS_HINTEN, "join", "Fuss")
# Seitenwangen: vom Fuß bis zur Plattenoberkante, vorn schräg an der Platte
oben_u = u_v(PLATTE_OBEN, SOCKEL_Z + T_DICKE)[0]
for sx in (-1, 1):
    x0, x1 = (hw - WANGE_T, hw) if sx > 0 else (-hw, -hw + WANGE_T)
    name = f"Wange{'R' if sx > 0 else 'L'}"
    b("solid.box", corner=[x0, fuss_oben - 0.5, FUSS_VORN], length=WANGE_T, width=oben_u - fuss_oben + 0.5,
      height=FUSS_HINTEN - FUSS_VORN, operation="new", body_name=name)
    b("solid.move", bodies=[name], axis=[1, 0, 0], angle=f"{-(90 - NEIGUNG_TISCH)} deg", origin=[0, 0, 0])
    # vorn alles vor der Platte weg (die Wange überlappt die Platte 2 mm)
    b("solid.box", corner=[x0 - 1, -200, -100], length=WANGE_T + 2, width=400, height=100 + SOCKEL_Z + T_DICKE - 2,
      operation="new", body_name=f"{name}_vorn")
    b("solid.combine", target=name, tools=[f"{name}_vorn"], operation="cut")
    # oberhalb der Platte nichts
    b("solid.box", corner=[x0 - 1, PLATTE_OBEN, -100], length=WANGE_T + 2, width=200, height=300,
      operation="new", body_name=f"{name}_oben")
    b("solid.combine", target=name, tools=[f"{name}_oben"], operation="cut")
    b("solid.combine", target="Tischstaender", tools=[name], operation="join")
# Vertiefungen für Gummifüße
for x in (-hw + 8, hw - 8):
    for v in (FUSS_VORN + 8, FUSS_HINTEN - 8):
        bx = x
        by = tisch * OBEN[1] + v * HINTENW[1]
        bz = tisch * OBEN[2] + v * HINTENW[2]
        b("solid.cylinder", diameter=GUMMIFUSS_D, height=GUMMIFUSS_T, base=[bx, by, bz], axis=list(OBEN),
          operation="cut", targets=["Tischstaender"])

hier = Path(__file__).parent
(hier / "display43b.json").write_text(json.dumps({"commands": befehle}, indent=1), encoding="utf-8")
print(f"{len(befehle)} Befehle, Gehäuse {HINTEN:.1f} mm + Sockel {SOCKEL_T:.0f} mm, "
      f"Wandhalter {dicke_unten:.1f}-{dicke_oben:.2f} mm, Tisch bei u = {tisch:.1f}")
