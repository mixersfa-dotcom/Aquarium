"""Gehäuse für das LCDWIKI 4.0" ESP32-32E (E32R40T), gebaut mit SolidCraft.

Gleiche Gestaltung wie das Gehäuse des 4.3B (display43b_erzeugen.py):
Front ohne Schrauben, runde Kanten, Schattenfuge, Schnellaufnahme mit
Schwalbenschwanz für Wandhalter und Tischständer. Dazu ein Köcher für den
Touchstift.

Erzeugt display_e32.json. Bauen:
    python cad/display_e32_erzeugen.py
    solidcraft-cli run cad/display_e32.json --save cad/display_e32.sc

Maße laut Maßzeichnung des Herstellers (lcdwiki, E32R40T_Size.pdf, V1.0
2025-04-15) und dem 3D-Modell (E32R40T_3D.zip, siehe gehaeuse_erzeugen.py):
  Platine 111,11 x 60,88 mm, Ecken R3,5, 4 Löcher Ø3,2 im Abstand
  104,11 x 53,28 mm; Touch-Sichtfläche 85,2 x 56,9 mm, 2,75 mm zur Seite
  ohne USB versetzt; Touch-Oberfläche 4,05 mm vor der Platine, Platine
  1,6 mm, Bauteile hinten bis 6,3 mm ab Platinenvorderseite;
  USB-C mittig an der kurzen Kante, von vorn gesehen rechts.

Koordinaten: x nach rechts von hinten gesehen (von vorn gesehen ist +x
links), y nach oben, z nach hinten (z = 0 ist die Front). Querformat.

Teile:
  Rahmen        vorne, Front ohne Schrauben, Fenster mit 45°-Fase, Tasche für
                das Modul, 4 Säulen an den Platinenlöchern (Kernloch für
                selbstschneidende M3). Zwischen Front und Touch 0,3 mm Luft,
                damit der resistive Touch nie gedrückt wird.
  Gehaeuse      hinten; 4 Schrauben M3 x 12 (Kunststoffschraube, Linsenkopf)
                gehen von hinten durch die Gehäusesäulen und die Platine in die
                Rahmensäulen und halten alles zusammen. Schattenfuge, USB-C
                rechts, Lüftungsschlitze unten und hinten oben, Köcher für den
                Touchstift (von rechts einstecken), Sockel mit Schwalbenschwanz-Nut.
  Wandhalter    wie beim 4.3B, Platte kürzer
  Tischstaender wie beim 4.3B, Platte und Fuß kürzer
"""
import json
import math
from pathlib import Path

# ------------------------------------------------------------- Parameter
PCB_B, PCB_H, PCB_R = 111.11, 60.88, 3.5
SPIEL = 0.4                       # Luft um die Platine
LOCH_X, LOCH_Y = 104.11 / 2, 53.28 / 2
VA_B, VA_H, VA_DX = 85.2, 56.9, 2.755            # Fenster, Mitte nach +x (links von vorn)
LIPPE = 2.0                       # Frontplatte
TOUCH_LUFT = 0.3
Z_PCB_VORNE = LIPPE + TOUCH_LUFT + 4.05          # 6,35
Z_PCB_HINTEN = Z_PCB_VORNE + 1.6                  # 7,95
Z_BAUTEILE = Z_PCB_VORNE + 6.3                    # 12,65
AUSSEN_B, AUSSEN_H, AUSSEN_R = 118.0, 70.0, 6.0
RAHMEN_T = Z_PCB_HINTEN           # Rahmen endet an der Platinenrückseite
WAND = 2.4
RUECKWAND = 3.0
INNEN_HINTEN = 18.0               # Platz hinter den Bauteilen für den Stiftköcher
HINTEN = INNEN_HINTEN + RUECKWAND                # 20
SAEULE_D = 6.0                    # Rahmensäule (passt neben das LCD)
KERN_D = 2.5                      # Kernloch für M3-Kunststoffschraube
STUETZE_D = 7.0                   # Gehäusesäule an der Platine (Bauteile frei)
GEH_SAEULE_D = 9.0
M3_DURCH = 3.4
KOPF_D = 6.4                      # Linsenkopf M3 (dk 5,7)
SAEULE_BODEN = 5.3                # so viel Säule unter dem Schraubenkopf: M3 x 12 passt
FRONT_R = 2.0
HINTEN_R = 3.0
FUGE = 1.0
FENSTER_FASE = 1.5
USB_B, USB_H = 13.0, 8.0          # Öffnung für den Stecker (Umspritzung 12 x 6,5)
USB_Z = Z_PCB_HINTEN + 1.6        # Mitte der Buchse
# Touchstift: waagerechter Köcher hinter der Platine, von rechts (USB-Seite) einstecken
STIFT_D, STIFT_L = 5.0, 80.0       # laut Nutzer 2026-12-07: 8 cm, Ø 5 mm
STIFT_RAUS = 6.0                  # so weit schaut der Stift zum Greifen heraus
STIFT_Y = 18.0                    # Abstand zur Senkung der Ecksäule
KOECHER_D = 7.6
STIFT_Z = Z_BAUTEILE + 0.5 + KOECHER_D / 2
KLEMM_T, KLEMM_SPIEL = 2.0, 0.15  # enge Stelle hält den Stift
STIFT_SPIEL = 0.6

# Schnellaufnahme (gleich wie 4.3B)
SOCKEL_B, SOCKEL_H, SOCKEL_T = 60.0, 56.0, 6.0
NUT_B = 30.0
NUT_T = 5.0
NUT_OBEN = 22.0
SCHIENE_SPIEL = 0.02              # seitlich je Flanke, überall gleich; bisher tatsächlich 0,07 bis 0,02 (Nutzer 2026-12-07: zu locker). Nur die Schiene am Halter ändert sich
SCHIENE_T = 4.5
SCHWALBE = math.tan(math.radians(30))
PLATTE_B = 84.0
PLATTE_UNTEN, PLATTE_OBEN = -29.0, 32.0          # 3 mm unter der Gehäuseoberkante
PLATTE_MIN = 6.0
NEIGUNG_WAND = 5.0
RAST_X, RAST_Y = 24.0, -22.0
RAST_D, RAST_H = 3.0, 0.3
MULDE_D, MULDE_T = 3.6, 0.6
WANDSCHRAUBE_X, WANDSCHRAUBE_Y = 34.0, 8.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0
NEIGUNG_TISCH = 65.0
TISCH_PLATTE_B = 56.0
STEG_B = 48.0                     # schmaler als die Platte: deren runde Ecken bleiben frei
STEG_OBEN_Y = 26.0
STEG_KANTE_R = 4.0
FUSS_T = 5.0
FUSS_B, FUSS_R = 92.0, 22.0
FUSS_VORN, FUSS_HINTEN = -4.0, 64.0
FUSS_KANTE_R = 2.0
KABEL_X, KABEL_B, KABEL_T = -34.0, 4.5, 12.0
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
SOCKEL_OBEN = SOCKEL_H / 2

ecken = [(sx * LOCH_X, sy * LOCH_Y) for sx in (-1, 1) for sy in (-1, 1)]
SOCKEL_Z = HINTEN + SOCKEL_T
SOCKEL_OBEN = SOCKEL_H / 2

# --------------------------------------------------------------- Rahmen
platte(0, AUSSEN_B, AUSSEN_H, AUSSEN_R, RAHMEN_T, "new", "Rahmen", name="Rahmen")
b("solid.fillet", body="Rahmen", edges=[[0.0, AUSSEN_H / 2, 0.0]], radius=FRONT_R)
# Tasche für das Modul (Platine mit LCD und Touch)
platte(LIPPE, PCB_B + 2 * SPIEL, PCB_H + 2 * SPIEL, PCB_R + SPIEL, RAHMEN_T, "cut", "Rahmen", name="Tasche")
# Fenster mit 45°-Fase nach vorn
s_f = skizze(plane="XY", offset=LIPPE)
b("sketch.rectangle.rounded", p0=[VA_DX - VA_B / 2, -VA_H / 2], p1=[VA_DX + VA_B / 2, VA_H / 2], radius=1.0)
b("sketch.finish")
b("solid.extrude", sketch=s_f, distance=LIPPE - FENSTER_FASE + 0.01, direction="negative", operation="cut",
  targets=["Rahmen"], name="Fenster")
s_f = skizze(plane="XY", offset=FENSTER_FASE)
b("sketch.rectangle.rounded", p0=[VA_DX - VA_B / 2, -VA_H / 2], p1=[VA_DX + VA_B / 2, VA_H / 2], radius=1.0)
b("sketch.finish")
b("solid.extrude", sketch=s_f, distance=FENSTER_FASE + 0.01, direction="negative", taper=45, operation="cut",
  targets=["Rahmen"], name="Fensterfase")
# Säulen an den Platinenlöchern, Kernloch endet 1 mm vor der Front
for x, y in ecken:
    zylinder("Rahmen", x, y, LIPPE, SAEULE_D, Z_PCB_VORNE - LIPPE, op="join")
for x, y in ecken:
    b("solid.hole", position=[x, y, Z_PCB_VORNE], diameter=KERN_D, depth=Z_PCB_VORNE - 1.0, targets=["Rahmen"])

# -------------------------------------------------------------- Gehäuse
platte(RAHMEN_T, AUSSEN_B, AUSSEN_H, AUSSEN_R, HINTEN - RAHMEN_T, "new", "Gehaeuse", name="Gehaeuse")
b("solid.fillet", body="Gehaeuse", edges=[[0.0, AUSSEN_H / 2, HINTEN]], radius=HINTEN_R)
s_fuge = skizze(plane="XY", offset=RAHMEN_T)
b("sketch.rectangle.rounded", p0=[-AUSSEN_B / 2 - 1, -AUSSEN_H / 2 - 1], p1=[AUSSEN_B / 2 + 1, AUSSEN_H / 2 + 1],
  radius=AUSSEN_R + 1)
b("sketch.rectangle.rounded", p0=[-AUSSEN_B / 2 + FUGE, -AUSSEN_H / 2 + FUGE],
  p1=[AUSSEN_B / 2 - FUGE, AUSSEN_H / 2 - FUGE], radius=AUSSEN_R - FUGE)
b("sketch.finish")
b("solid.extrude", sketch=s_fuge, distance=FUGE, operation="cut", targets=["Gehaeuse"], name="Schattenfuge")
platte(RAHMEN_T, AUSSEN_B - 2 * WAND, AUSSEN_H - 2 * WAND, AUSSEN_R - WAND, INNEN_HINTEN - RAHMEN_T,
       "cut", "Gehaeuse", name="Innenraum")
# Säulen: vorn schmal (Bauteile auf der Platine frei), hinten breiter
for x, y in ecken:
    zylinder("Gehaeuse", x, y, RAHMEN_T, STUETZE_D, Z_BAUTEILE - RAHMEN_T, op="join")
    zylinder("Gehaeuse", x, y, Z_BAUTEILE, GEH_SAEULE_D, INNEN_HINTEN - Z_BAUTEILE, op="join")
# Stiftköcher: Rohr an der Rückwand, von rechts (von vorn gesehen, USB-Seite) offen
eingang = -AUSSEN_B / 2
k_innen = eingang + STIFT_L - STIFT_RAUS          # geschlossenes Ende
rohr_start = eingang + WAND
b("solid.cylinder", diameter=KOECHER_D, height=k_innen + 2.0 - rohr_start, base=[rohr_start, STIFT_Y, STIFT_Z],
  axis="X", operation="join", targets=["Gehaeuse"])
for x, y in ecken:
    b("solid.hole", position=[x, y, HINTEN], type="counterbore", diameter=M3_DURCH, cb_diameter=KOPF_D,
      cb_depth=HINTEN - RAHMEN_T - SAEULE_BODEN, bridge=0.2, targets=["Gehaeuse"])
# Bohrung des Köchers: weit, kurz hinter dem Eingang eine enge Stelle
weit, eng = STIFT_D + STIFT_SPIEL, STIFT_D + KLEMM_SPIEL
b("solid.cylinder", diameter=weit, height=k_innen - (eingang - 1.0), base=[eingang - 1.0, STIFT_Y, STIFT_Z], axis="X",
  operation="cut", targets=["Gehaeuse"])
b("solid.cone", diameter=weit + 2.0, top_diameter=weit, height=1.0, base=[eingang, STIFT_Y, STIFT_Z],
  axis="X", operation="cut", targets=["Gehaeuse"])      # Einführschräge
klemm = eingang + 6.0
b("solid.cylinder", diameter=weit, height=KLEMM_T, base=[klemm, STIFT_Y, STIFT_Z], axis="X",
  operation="new", body_name="Klemme")
b("solid.cylinder", diameter=eng, height=KLEMM_T + 2, base=[klemm - 1, STIFT_Y, STIFT_Z], axis="X",
  operation="cut", targets=["Klemme"])
b("solid.combine", target="Gehaeuse", tools=["Klemme"], operation="join")
# USB-C rechts (von vorn), durch Rahmen und Gehäuse, runde Ecken
s_usb = skizze(plane="YZ", offset=-AUSSEN_B / 2 - 1)     # Skizze: x = +Y, y = +Z, Normale +X
b("sketch.rectangle.rounded", p0=[-USB_B / 2, USB_Z - USB_H / 2], p1=[USB_B / 2, USB_Z + USB_H / 2], radius=2.0)
b("sketch.finish")
b("solid.extrude", sketch=s_usb, distance=WAND + SPIEL + 2.0, operation="cut", targets=["Rahmen", "Gehaeuse"],
  name="USB")
# Lüftung: schmale Langlöcher unten und hinten oben
innen_unten = -AUSSEN_H / 2 + WAND
SCHLITZ_B = 1.5
s_l = skizze(plane="XZ", offset=-AUSSEN_H / 2 - 1)      # Skizze: x = +X, y = -Z, Normale +Y
for x in range(-32, 33, 8):
    b("sketch.slot.overall", p0=[x, -10.5], p1=[x, -15.5], width=SCHLITZ_B)
b("sketch.finish")
b("solid.extrude", sketch=s_l, distance=innen_unten + 0.5 + AUSSEN_H / 2 + 1, operation="cut",
  targets=["Gehaeuse"], name="Lueftung unten")
s_l = skizze(plane="XY", offset=HINTEN + 1)
for x in range(-40, 41, 8):
    b("sketch.slot.overall", p0=[x, 25], p1=[x, 31], width=SCHLITZ_B)
b("sketch.finish")
b("solid.extrude", sketch=s_l, distance=HINTEN + 1 - INNEN_HINTEN + 0.5, direction="negative", operation="cut",
  targets=["Gehaeuse"], name="Lueftung hinten")
# Sockel mit Schwalbenschwanz-Nut, unten offen, oben Anschlag
platte(HINTEN, SOCKEL_B, SOCKEL_H, 3.0, SOCKEL_T, "join", "Gehaeuse", name="Sockel")
nb, nt = NUT_B / 2, NUT_B / 2 + NUT_T * SCHWALBE
profil_y([(-nb, SOCKEL_Z + 0.1), (nb, SOCKEL_Z + 0.1), (nt, SOCKEL_Z - NUT_T), (-nt, SOCKEL_Z - NUT_T)],
         -SOCKEL_OBEN - 1, NUT_OBEN + SOCKEL_OBEN + 1, "cut", "Gehaeuse", name="Nut")
for sx in (-1, 1):
    b("solid.cone", diameter=MULDE_D, top_diameter=MULDE_D / 2, height=-MULDE_T,
      base=[sx * RAST_X, RAST_Y, SOCKEL_Z], operation="cut", targets=["Gehaeuse"])
# Keine Sicherungsschraube von innen: die Platine verdeckt die Stelle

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

# Mittelsteg: vorn an der Rückseite der Platte (2 mm darin), unten auf dem Fuß,
# hinten eine nach innen geschwungene Kurve
z_p = SOCKEL_Z + T_DICKE - 2.0
A = u_v(STEG_OBEN_Y, z_p)
B = u_v(PLATTE_UNTEN, z_p)   # Steg deckt die Plattenunterkante ganz ab
C = (fuss_oben - 0.5, B[1] + 8.0)
D = (fuss_oben - 0.5, FUSS_HINTEN - 14.0)
kurve = []
for i in range(0, 9):
    t = i / 8
    # quadratische Bezier-Kurve von D nach A, Kontrollpunkt unten vorn: hohler Schwung
    q = (D[0] + 0.18 * (A[0] - D[0]), A[1] + 0.12 * (D[1] - A[1]))
    u = (1 - t) ** 2 * D[0] + 2 * (1 - t) * t * q[0] + t * t * A[0]
    v = (1 - t) ** 2 * D[1] + 2 * (1 - t) * t * q[1] + t * t * A[1]
    kurve.append(y_z(u, v))
s_steg = skizze(plane="YZ")
ecken_steg = [y_z(*A), y_z(*B), y_z(*C), y_z(*D)]
b("sketch.line", points=[list(p) for p in ecken_steg])
b("sketch.spline.fit_point", points=[list(p) for p in kurve])
b("sketch.finish")
b("solid.extrude", sketch=s_steg, distance=STEG_B, direction="symmetric", operation="new",
  body_name="Steg")
# Rückenkante des Stegs runden (Punkt auf der Kurve, je Seite)
mitte = kurve[4]
b("solid.fillet", body="Steg", edges=[[STEG_B / 2, mitte[0], mitte[1]], [-STEG_B / 2, mitte[0], mitte[1]]],
  radius=STEG_KANTE_R)
b("solid.combine", target="Tischstaender", tools=["Steg"], operation="join")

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

hier = Path(__file__).parent
(hier / "display_e32.json").write_text(json.dumps({"commands": befehle}, indent=1), encoding="utf-8")
print(f"{len(befehle)} Befehle, Gehäuse {HINTEN:.1f} mm + Sockel {SOCKEL_T:.0f} mm, "
      f"Wandhalter {dicke_unten:.1f}-{dicke_oben:.2f} mm, Tisch bei u = {tisch:.1f}")
