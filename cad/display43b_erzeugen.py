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
  Rahmen        vorne, hält das Glas; Front ohne Schrauben, 4 Einschmelzmuttern
                M3x4x5 von hinten in den Ecken, gerundete Vorderkante, Fensterfase
  Gehaeuse      hinten, mit 4 x M3 x 8 (ISO 4762) von hinten durch die Ecksäulen
                am Rahmen verschraubt, Schattenfuge, hintere Kante gerundet,
                USB-C (von hinten gesehen links), Versorgung vorerst nur über USB,
                hinten ein Sockel mit Schwalbenschwanz-Nut (Schnellaufnahme)
  Wandhalter    Keil mit 5° Neigung nach unten (Wand oder Schrank), Schiene und
                Rastbuckel. Nicht drehen; für Neigung nach oben NEIGUNG_WAND = -5.
  Tischstaender 65° zur Tischfläche, gleiche Schiene und Rastbuckel,
                geschwungener Mittelsteg, runde Fußplatte hinter dem Display
                (von vorn kaum zu sehen), Kabelkerbe, 4 Gummifüße Ø 10 mm.
  Rahmenhalter  wie der Tischständer, statt der Fußplatte ein Sattel, der auf den
                hinteren Aquarienrahmen (21 mm dick) gesteckt wird. Druck: auf der Seite.
  Rahmenprobe   12 mm schmales Stück des Sattels, zuerst drucken.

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
DISPLAY_DY = 2.0                  # Display 2 mm über der Gehäusemitte, sonst passt der USB-Stecker nicht (2026-12-09)
VA_DY = DISPLAY_DY + (12.31 - 8.43) / 2   # Sichtfläche sitzt 1,94 mm über der Glasmitte
FENSTER_RAND = 1.0
AUSSEN_B, AUSSEN_H, AUSSEN_R = 128.0, 90.0, 6.0
LIPPE = 2.0
GLAS_DICK = 4.8
DICHTUNG = 0.5                    # Moosgummi hinter dem Glas
RAHMEN_T = LIPPE + GLAS_DICK + DICHTUNG          # 7,3
WAND = 2.4
RUECKWAND = 3.0
INNEN_HINTEN = LIPPE + 17.4 + 6.0                # 6 mm Platz für Kabel
HINTEN = INNEN_HINTEN + RUECKWAND                # Rückseite Gehäuse
ANDRUCK_B, ANDRUCK_H = 108.0, 70.0
FASE = 7.6
ECKE_X, ECKE_Y = 58.5, 39.5
SAEULE_D = 9.0
MUTTER_LOCH_D, MUTTER_LOCH_T = 4.2, 5.5          # Einschmelzmutter M3x4x5
M3_DURCH = 3.4
KOPF_D = 6.2                      # Bohrung für den Kopf M3 x 8 (ISO 4762, dk 5,5)
SCHRAUBE_GRIFF = 4.0              # so viel der Schraube steckt in der Säule
FRONT_R = 2.0                     # Vorderkante des Rahmens
HINTEN_R = 3.0                    # hintere Gehäusekante (mehr bricht durch die Wand)
FUGE = 1.0                        # Schattenfuge an der Teilung
FENSTER_FASE = 1.5                # 45°-Fase am Fenster

# Schnellaufnahme (Schwalbenschwanz 60°)
SOCKEL_B, SOCKEL_H, SOCKEL_T = 60.0, 56.0, 6.0
NUT_B = 30.0                      # Breite der Nut an der Sockelfläche
NUT_T = 5.0
NUT_OBEN = 22.0                   # Nut endet hier (Anschlag), unten offen
SCHIENE_SPIEL = 0.1               # seitlich je Flanke, überall gleich. 2026-12-07: 0,02 sitzt satt, Nutzer will etwas lockerer (0,1). Nur die Schiene am Halter ändert sich
SCHIENE_T = 4.5
SCHWALBE = math.tan(math.radians(30))            # Flanke 60° zur Fläche
SICHERUNG_T = 7.0                 # Loch für die Mutter in der Schiene (M3 x 10)
PLATTE_B = 90.0
PLATTE_UNTEN, PLATTE_OBEN = -35.0, 42.0          # 3 mm unter der Gehäuseoberkante: von vorn unsichtbar
PLATTE_MIN = 6.0
NEIGUNG_WAND = 5.0
RAST_X, RAST_Y = 24.0, -22.0     # Rastbuckel am Halter, Mulden im Sockel
RAST_D, RAST_H = 3.0, 0.3        # Buckel (Spiel der Schiene in z ca. 0,5 mm)
MULDE_D, MULDE_T = 3.6, 0.6
WANDSCHRAUBE_X, WANDSCHRAUBE_Y = 37.0, 10.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0
# Tischständer: schmale Schienenplatte, geschwungener Mittelsteg, runde Fußplatte
NEIGUNG_TISCH = 65.0              # Display zur Tischfläche
TISCH_PLATTE_B = 56.0             # so breit wie der Steg (trägt Schiene und Rastbuckel)
STEG_OBEN_Y = 34.0                # Steg endet unter der Plattenoberkante
STEG_KANTE_R = 4.0
FUSS_T = 5.0
FUSS_B, FUSS_R = 96.0, 24.0
FUSS_VORN, FUSS_HINTEN = -4.0, 72.0              # entlang der Tischfläche, vorn hinter dem Display
FUSS_KANTE_R = 2.0
KABEL_X, KABEL_B, KABEL_T = -34.0, 4.5, 12.0     # Kabelkerbe hinten im Fuß (USB-Seite)
GUMMIFUSS_D, GUMMIFUSS_T = 10.5, 1.0

# Rahmenhalter: Sattel auf dem Aquarienrahmen (v = nach hinten, wie beim Tischständer)
RAHMEN_DICK, RAHMEN_LUFT = 21.0, 0.2
SATTEL_VORN, SATTEL_WAND, SATTEL_T = 21.0, 6.0, 6.0
SCHENKEL_VORN, SCHENKEL_HINTEN = 18.0, 40.0      # Tiefe am Rahmen; vorn kurz wegen der Abdeckung
SATTEL_R = 2.0                    # Rundung außen
PROBE_B = 12.0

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
b("solid.fillet", body="Rahmen", edges=[[0.0, AUSSEN_H / 2, 0.0]], radius=FRONT_R)
# Fenster: hinten (am Glas) so groß wie die Sichtfläche + Rand, nach vorn 45° breiter
fb, fh = VA_B + 2 * FENSTER_RAND, VA_H + 2 * FENSTER_RAND
platte(FENSTER_FASE, fb, fh, 1.5, LIPPE - FENSTER_FASE, "cut", "Rahmen", dy=VA_DY, name="Fenster")
s_f = skizze(plane="XY", offset=FENSTER_FASE)
b("sketch.rectangle.rounded", p0=[-fb / 2, VA_DY - fh / 2], p1=[fb / 2, VA_DY + fh / 2], radius=1.5)
b("sketch.finish")
b("solid.extrude", sketch=s_f, distance=FENSTER_FASE + 0.01, direction="negative", taper=45, operation="cut",
  targets=["Rahmen"], name="Fensterfase")
platte(LIPPE, TASCHE_B, TASCHE_H, TASCHE_R, GLAS_DICK + DICHTUNG, "cut", "Rahmen", dy=DISPLAY_DY, name="Glastasche")
# Einschmelzmuttern von hinten in die Ecken: vorn bleibt die Fläche glatt
for x, y in ecken:
    b("solid.hole", position=[x, y, RAHMEN_T], diameter=MUTTER_LOCH_D, depth=MUTTER_LOCH_T, targets=["Rahmen"])

# ------------------------------------- Halterung des Displays, 2 Varianten
# Am echten Display gemessen (2026-12-09): Glas allein 1,14 mm, LCD hinter dem
# Glas 105,7 x 68,6 mm, links/rechts je ca. 3,35 mm Glasrand. Die Lage des LCD
# oben/unten ist nicht gemessen: die Öffnungen lassen dort bis ±2,3 mm Versatz zu.
GLAS_NUR = 1.14
LCD_B, LCD_H = 105.7, 68.6
LCD_OEFF_B = LCD_B + 2 * 0.4
LCD_OEFF_H = GLAS_H - 2 * 0.9            # 73,3: trägt oben/unten nur einen schmalen Steg
# A: Klemmrahmen hinter dem Glas (Einlegeteil, Rahmen und Gehäuse bleiben).
# Raum bis zum Gehäuse 5,3 - 1,14 = 4,16 mm; 4,3 mm drückt beim Verschrauben 0,14 mm.
KLEMM_H = 4.3
KLEMM_LUFT = 0.2
platte(LIPPE + GLAS_NUR, TASCHE_B - 2 * KLEMM_LUFT, TASCHE_H - 2 * KLEMM_LUFT, TASCHE_R - KLEMM_LUFT, KLEMM_H,
       "new", "Klemmrahmen", dy=DISPLAY_DY, name="Klemmrahmen")
platte(LIPPE + GLAS_NUR - 0.5, LCD_OEFF_B, LCD_OEFF_H, 1.0, KLEMM_H + 1.0, "cut", "Klemmrahmen", dy=DISPLAY_DY,
       name="Klemmrahmen innen")
# B: Abdeckung statt des Rahmens, Glas von vorn bündig eingeklebt (VHB 0,5 mm).
# Glas sitzt an derselben Stelle wie bei A, die Front liegt deshalb bei z = LIPPE.
KLEBEBAND = 0.5
MUTTER_LOCH_T_B = 4.0                    # Platte ist nur 5,3 mm dick
platte(LIPPE, AUSSEN_B, AUSSEN_H, AUSSEN_R, RAHMEN_T - LIPPE, "new", "Abdeckung", name="Abdeckung")
b("solid.fillet", body="Abdeckung", edges=[[0.0, AUSSEN_H / 2, LIPPE]], radius=FRONT_R)
platte(LIPPE - 0.5, TASCHE_B, TASCHE_H, TASCHE_R, 0.5 + GLAS_NUR + KLEBEBAND, "cut", "Abdeckung", dy=DISPLAY_DY,
       name="Glasvertiefung")
platte(LIPPE + 1.0, LCD_OEFF_B, LCD_OEFF_H, 1.0, RAHMEN_T - LIPPE, "cut", "Abdeckung", dy=DISPLAY_DY, name="LCD-Oeffnung")
for x, y in ecken:
    b("solid.hole", position=[x, y, RAHMEN_T], diameter=MUTTER_LOCH_D, depth=MUTTER_LOCH_T_B,
      targets=["Abdeckung"])

# -------------------------------------------------------------- Gehäuse
platte(RAHMEN_T, AUSSEN_B, AUSSEN_H, AUSSEN_R, HINTEN - RAHMEN_T, "new", "Gehaeuse", name="Gehaeuse")
b("solid.fillet", body="Gehaeuse", edges=[[0.0, AUSSEN_H / 2, HINTEN]], radius=HINTEN_R)
# Schattenfuge rundum an der Teilung zum Rahmen
s_fuge = skizze(plane="XY", offset=RAHMEN_T)
b("sketch.rectangle.rounded", p0=[-AUSSEN_B / 2 - 1, -AUSSEN_H / 2 - 1], p1=[AUSSEN_B / 2 + 1, AUSSEN_H / 2 + 1],
  radius=AUSSEN_R + 1)
b("sketch.rectangle.rounded", p0=[-AUSSEN_B / 2 + FUGE, -AUSSEN_H / 2 + FUGE],
  p1=[AUSSEN_B / 2 - FUGE, AUSSEN_H / 2 - FUGE], radius=AUSSEN_R - FUGE)
b("sketch.finish")
b("solid.extrude", sketch=s_fuge, distance=FUGE, operation="cut", targets=["Gehaeuse"], name="Schattenfuge")
platte(RAHMEN_T, ANDRUCK_B, ANDRUCK_H, 2.0, FASE, "cut", "Gehaeuse", dy=DISPLAY_DY, taper=45, name="Andruckrand")
platte(RAHMEN_T + FASE, AUSSEN_B - 2 * WAND, AUSSEN_H - 2 * WAND, AUSSEN_R - WAND,
       INNEN_HINTEN - RAHMEN_T - FASE, "cut", "Gehaeuse", name="Innenraum")
# Ecksäulen: Schraube M3 x 8 von hinten, Kopf tief in der Säule
for x, y in ecken:
    zylinder("Gehaeuse", x, y, RAHMEN_T, SAEULE_D, INNEN_HINTEN - RAHMEN_T, op="join")
# Bohrung mit Senkung von hinten; die Brücke (2 Lagen) trägt den Senkungsboden beim Druck
# und wird von der Schraube durchstoßen
for x, y in ecken:
    b("solid.hole", position=[x, y, HINTEN], type="counterbore", diameter=M3_DURCH,
      cb_diameter=KOPF_D, cb_depth=HINTEN - RAHMEN_T - SCHRAUBE_GRIFF, bridge=0.2, targets=["Gehaeuse"])
# Griffmulde um die USB-Buchse (2026-12-22): die Buchse sitzt ca. 11 mm hinter der Außenwand, der
# Stecker verschwand im Gehäuse. Zum Rahmen und nach hinten offen: nur senkrechte Wände, ohne Stützen druckbar.
MULDE_Y, MULDE_B, MULDE_X, MULDE_R = 2.0, 44.0, 56.0, 3.0      # Mitte, Breite, Tiefe bis x, Ecken innen
my0, my1 = MULDE_Y - MULDE_B / 2, MULDE_Y + MULDE_B / 2
assert max(-my0, my1) + 2.0 < ECKE_Y - SAEULE_D / 2, "Griffmulde schneidet die Ecksäulen"
kasten("Gehaeuse", -AUSSEN_B / 2 + WAND - 0.5, -MULDE_X + 2.0, my0 - 2, my1 + 2, RAHMEN_T, INNEN_HINTEN + 0.5, op="join")
s_m = skizze(plane="XY", offset=RAHMEN_T - 0.5)
b("sketch.rectangle.rounded", p0=[-AUSSEN_B / 2 - 10, my0], p1=[-MULDE_X, my1], radius=MULDE_R)
b("sketch.finish")
b("solid.extrude", sketch=s_m, distance=HINTEN - RAHMEN_T + 1.5, operation="cut", targets=["Gehaeuse"], name="Griffmulde")
b("solid.fillet", body="Gehaeuse", edges=[[-AUSSEN_B / 2, y, 16.0] for y in (my0, my1)], radius=1.5)
# USB-C (von hinten gesehen links), Öffnung mit runden Ecken
s_usb = skizze(plane="YZ", offset=-AUSSEN_B / 2 - 1)     # Skizze: x = +Y, y = +Z, Normale +X
b("sketch.rectangle.rounded", p0=[-4.5, 9.0], p1=[8.5, 17.0], radius=2.0)
b("sketch.finish")
b("solid.extrude", sketch=s_usb, distance=AUSSEN_B / 2 + 1 - 53, operation="cut", targets=["Gehaeuse"], name="USB")
# Lüftung dezent: schmale Schlitze unten und hinten oben, von vorn unsichtbar
innen_unten = -AUSSEN_H / 2 + WAND
SCHLITZ_B = 1.5
s_l = skizze(plane="XZ", offset=-AUSSEN_H / 2 - 1)      # Skizze: x = +X, y = -Z, Normale +Y
for x in range(-36, 37, 8):
    b("sketch.slot.overall", p0=[x, -15], p1=[x, -23], width=SCHLITZ_B)
b("sketch.finish")
b("solid.extrude", sketch=s_l, distance=innen_unten + 0.5 + AUSSEN_H / 2 + 1, operation="cut",
  targets=["Gehaeuse"], name="Lueftung unten")
s_l = skizze(plane="XY", offset=HINTEN + 1)
for x in range(-40, 41, 8):
    b("sketch.slot.overall", p0=[x, 30], p1=[x, 38], width=SCHLITZ_B)
b("sketch.finish")
b("solid.extrude", sketch=s_l, distance=HINTEN + 1 - INNEN_HINTEN + 0.5, direction="negative", operation="cut",
  targets=["Gehaeuse"], name="Lueftung hinten")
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
def schienenplatte(koerper, dicke_unten, dicke_oben, breite=PLATTE_B):
    """Platte hinter dem Gehäuse mit Schiene, Rastbuckeln und Sicherungsmutter."""
    hoehe = PLATTE_OBEN - PLATTE_UNTEN
    dy = (PLATTE_OBEN + PLATTE_UNTEN) / 2
    platte(SOCKEL_Z, breite, hoehe, 4.0, max(dicke_unten, dicke_oben), "new", koerper, dy=dy, name=koerper)
    if dicke_oben != dicke_unten:
        # Keil: Rückseite schräg (unten dicke_unten, oben dicke_oben)
        winkel = math.degrees(math.atan((dicke_oben - dicke_unten) / hoehe))
        b("solid.box", corner=[-70, PLATTE_UNTEN - 20, SOCKEL_Z + dicke_unten], length=140, width=hoehe + 60,
          height=40, operation="new", body_name=f"{koerper}_keil")
        b("solid.move", bodies=[f"{koerper}_keil"], axis=[1, 0, 0], angle=f"{winkel} deg",
          origin=[0, PLATTE_UNTEN, SOCKEL_Z + dicke_unten])
        b("solid.combine", target=koerper, tools=[f"{koerper}_keil"], operation="cut")
    # Schiene (Spiel 0,3 mm an den Flanken, 0,5 mm zum Nutgrund)
    # Seitliches Spiel überall genau SCHIENE_SPIEL (Nutflanke beginnt 0,1 mm vor der
    # Sockelfläche, die Schiene 0,5 mm in der Platte)
    k_nut = NUT_T * SCHWALBE / (NUT_T + 0.1)       # Steigung der Nutflanke, wie sie gezeichnet ist
    sb = NUT_B / 2 - 0.4 * k_nut - SCHIENE_SPIEL
    st = NUT_B / 2 + (0.1 + SCHIENE_T) * k_nut - SCHIENE_SPIEL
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
schienenplatte("Tischstaender", T_DICKE, T_DICKE, breite=TISCH_PLATTE_B)
ck, sk = math.cos(k), math.sin(k)


def y_z(u, v):
    """Tisch-Achsen (u nach oben, v nach hinten) in Gehäuse-Achsen (y, z)."""
    return u * ck + v * sk, -u * sk + v * ck


# Tischhöhe: tiefster Punkt von Gehäuse und Platte, darunter der Fuß
tief = min(u_v(y, z)[0] for y, z in [(-AUSSEN_H / 2, 0), (-AUSSEN_H / 2, HINTEN), (PLATTE_UNTEN, SOCKEL_Z),
                                      (PLATTE_UNTEN, SOCKEL_Z + T_DICKE)])
fuss_oben = tief - 1.0
tisch = fuss_oben - FUSS_T



def mittelsteg(koerper, v_vorn, v_hinten):
    """Steg vorn an der Rückseite der Platte (2 mm darin), unten auf dem Fuß, hinten nach innen geschwungen."""
    z_p = SOCKEL_Z + T_DICKE - 2.0
    A = u_v(STEG_OBEN_Y, z_p)
    B = u_v(PLATTE_UNTEN, z_p)
    C = (fuss_oben - 0.5, B[1] + v_vorn)
    D = (fuss_oben - 0.5, v_hinten)
    kurve = []
    for i in range(0, 9):
        t = i / 8
        # quadratische Bezier-Kurve von D nach A, Kontrollpunkt unten vorn: hohler Schwung
        q = (D[0] + 0.18 * (A[0] - D[0]), A[1] + 0.12 * (D[1] - A[1]))
        u = (1 - t) ** 2 * D[0] + 2 * (1 - t) * t * q[0] + t * t * A[0]
        v = (1 - t) ** 2 * D[1] + 2 * (1 - t) * t * q[1] + t * t * A[1]
        kurve.append(y_z(u, v))
    s_steg = skizze(plane="YZ")
    b("sketch.line", points=[list(y_z(*p)) for p in (A, B, C, D)])
    b("sketch.spline.fit_point", points=[list(p) for p in kurve])
    b("sketch.finish")
    b("solid.extrude", sketch=s_steg, distance=TISCH_PLATTE_B, direction="symmetric", operation="new",
      body_name="Steg")
    # Rückenkante des Stegs runden (Punkt auf der Kurve, je Seite)
    mitte = kurve[4]
    b("solid.fillet", body="Steg", edges=[[TISCH_PLATTE_B / 2, mitte[0], mitte[1]], [-TISCH_PLATTE_B / 2, mitte[0], mitte[1]]],
      radius=STEG_KANTE_R)
    b("solid.combine", target=koerper, tools=["Steg"], operation="join")


mittelsteg("Tischstaender", 8.0, FUSS_HINTEN - 14.0)

# Fußplatte: abgerundet, vorn hinter dem Display zurückversetzt
oben = [0.0, ck, -sk]
hinten = [0.0, sk, ck]
s_fuss = skizze(plane={"origin": [0.0, tisch * ck, -tisch * sk], "x_dir": [1, 0, 0],
                       "y_dir": [0.0, -sk, -ck]})              # Skizze: y = -v, Normale nach oben
b("sketch.rectangle.rounded", p0=[-FUSS_B / 2, -FUSS_HINTEN], p1=[FUSS_B / 2, -FUSS_VORN], radius=FUSS_R)
b("sketch.finish")
b("solid.extrude", sketch=s_fuss, distance=FUSS_T, operation="new", body_name="Fuss")
# obere Kante rund (Punkt vorn in der Mitte der Oberkante)
fy, fz = y_z(fuss_oben, FUSS_VORN)
b("solid.fillet", body="Fuss", edges=[[0.0, fy, fz]], radius=FUSS_KANTE_R)
# Kabelkerbe hinten (USB-Kabel nach hinten führen)
ky, kz = y_z(tisch - 1, FUSS_HINTEN - KABEL_T)
b("solid.box", corner=[KABEL_X - KABEL_B / 2, tisch - 1, FUSS_HINTEN - KABEL_T], length=KABEL_B,
  width=FUSS_T + 2, height=KABEL_T + 5, operation="new", body_name="Kerbe")
b("solid.move", bodies=["Kerbe"], axis=[1, 0, 0], angle=f"{-(90 - NEIGUNG_TISCH)} deg", origin=[0, 0, 0])
b("solid.combine", target="Fuss", tools=["Kerbe"], operation="cut")
b("solid.combine", target="Tischstaender", tools=["Fuss"], operation="join")
# Vertiefungen für Gummifüße
for x in (-FUSS_B / 2 + 14, FUSS_B / 2 - 14):
    for v in (FUSS_VORN + 12, FUSS_HINTEN - 12):
        by, bz = y_z(tisch, v)
        b("solid.cylinder", diameter=GUMMIFUSS_D, height=GUMMIFUSS_T, base=[x, by, bz], axis=oben,
          operation="cut", targets=["Tischstaender"])

# ---------------------------------------------------------- Rahmenhalter
sattel_oben, rahmen_oben = fuss_oben, fuss_oben - SATTEL_T
v1 = SATTEL_VORN + SATTEL_WAND
v2 = v1 + RAHMEN_DICK + RAHMEN_LUFT
v3 = v2 + SATTEL_WAND


def sattel(koerper, breite, oben):
    """U-Profil über dem Rahmen, Schenkel innen unten 1 mm angefast (leichter aufstecken)."""
    vorn, hinten_u = rahmen_oben - SCHENKEL_VORN, rahmen_oben - SCHENKEL_HINTEN
    punkte = [(oben, SATTEL_VORN), (oben, v3), (hinten_u, v3), (hinten_u, v2 + 1), (hinten_u + 3, v2),
              (rahmen_oben, v2), (rahmen_oben, v1), (vorn + 3, v1), (vorn, v1 - 1), (vorn, SATTEL_VORN)]
    s = skizze(plane="YZ")
    pts = [list(y_z(*p)) for p in punkte]
    b("sketch.line", points=pts + [pts[0]])
    b("sketch.finish")
    b("solid.extrude", sketch=s, distance=breite, direction="symmetric", operation="new", body_name=koerper)
    b("solid.fillet", body=koerper, edges=[[0.0, *y_z(oben, v3)], [0.0, *y_z(hinten_u, v3)], [0.0, *y_z(vorn, SATTEL_VORN)]],
      radius=SATTEL_R)


schienenplatte("Rahmenhalter", T_DICKE, T_DICKE, breite=TISCH_PLATTE_B)
mittelsteg("Rahmenhalter", 2.0, v3 - SATTEL_R - 0.5)
sattel("Sattel", TISCH_PLATTE_B, sattel_oben)
b("solid.combine", target="Rahmenhalter", tools=["Sattel"], operation="join")
sattel("Rahmenprobe", PROBE_B, sattel_oben)
b("solid.move", bodies=["Rahmenprobe"], translate=[150, 0, 0])

hier = Path(__file__).parent
STL = hier / "stl"
for koerper, datei in [("Rahmen", "rahmen"), ("Klemmrahmen", "klemmrahmen"), ("Abdeckung", "abdeckung"),
                       ("Gehaeuse", "gehaeuse"), ("Wandhalter", "wandhalter"), ("Tischstaender", "tischstaender"),
                       ("Rahmenhalter", "rahmenhalter"), ("Rahmenprobe", "rahmenprobe")]:
    b("file.export_stl", path=str(STL / f"display43b-{datei}.stl"), bodies=[koerper], quality="fine")
(hier / "display43b.json").write_text(json.dumps({"commands": befehle}, indent=1), encoding="utf-8")
print(f"{len(befehle)} Befehle, Gehäuse {HINTEN:.1f} mm + Sockel {SOCKEL_T:.0f} mm, "
      f"Wandhalter {dicke_unten:.1f}-{dicke_oben:.2f} mm, Tisch bei u = {tisch:.1f}")
