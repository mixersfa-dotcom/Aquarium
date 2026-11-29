"""Erzeugt das SolidCraft-Skript für Displaygehäuse, Ständer, Wandhalter und
Pumpen-Distanzplatte.

Aufruf (aus dem Projektordner):
    python cad/gehaeuse_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/gehaeuse.json --save cad/gehaeuse.sc

Alle Maße in mm. Koordinaten: Ursprung = linke untere Ecke der Display-
Platine (laut 3D-Modell von lcdwiki, E32R40T). Die Front des Rahmens liegt auf
z = 0 (Druckbett), +z zeigt nach hinten.

Jedes Teil ist ein eigener Körper ohne Farben und wird als eigene STL
exportiert (einfarbiger Druck).
"""

import json
import math
from pathlib import Path

HIER = Path(__file__).resolve().parent
STL = HIER / "stl"

# ---------------------------------------------------------------- Display (E32R40T)
PCB_L, PCB_B = 111.11, 60.88                     # Platine
LOECHER = [(3.5, 3.8), (3.5, 57.08), (107.61, 3.8), (107.61, 57.08)]  # Ø3,2 (M3)
FENSTER = (10.2, 2.0, 85.2, 56.9)                # sichtbarer Touch-Bereich x, y, L, B
USB_Y = (23.9, 36.9)                             # USB-C-Öffnung (Stecker 12 x 6,5)

# ---------------------------------------------------------------- Gehäuse
SPIEL = 0.4          # Luft um die Platine
WAND = 2.4           # Seitenwand
FRONT = 2.0          # Frontplatte
TOUCH_LUFT = 0.3     # Abstand Frontplatte zu Touch-Oberfläche (Touch nie andrücken)
ECKE_R = 4.0         # Außenradius der Ecken

# Tiefen (z) im Rahmen, abgeleitet aus dem 3D-Modell:
# Touch-Oberfläche 4,05 mm über Platinenvorderseite, Bauteile hinten bis 6,3 mm.
Z_PCB_VORNE = FRONT + TOUCH_LUFT + 4.05          # 6,35
Z_PCB_HINTEN = Z_PCB_VORNE + 1.6                  # 7,95
TIEFE_INNEN = Z_PCB_VORNE + 6.3 + 0.75            # 13,4 (bis Innenseite Deckel)
DECKEL = 2.4

X0, Y0 = -SPIEL - WAND, -SPIEL - WAND
AUSSEN_L = PCB_L + 2 * (SPIEL + WAND)             # 116,71
AUSSEN_B = PCB_B + 2 * (SPIEL + WAND)             # 66,48

cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def ecken_runden(body, z):
    pts = [[X0, Y0, z], [X0 + AUSSEN_L, Y0, z], [X0 + AUSSEN_L, Y0 + AUSSEN_B, z], [X0, Y0 + AUSSEN_B, z]]
    c("solid.fillet", edges=pts, radius=ECKE_R, body=body, tangent_chain=False)


# ---- Teil 1: Rahmen (Front mit Fenster, Wände, Abstandshalter) ----
R = "Display Rahmen"
c("solid.box", length=AUSSEN_L, width=AUSSEN_B, height=TIEFE_INNEN, corner=[X0, Y0, 0], operation="new", body_name=R)
ecken_runden(R, TIEFE_INNEN / 2)
# Innenraum
c("solid.box", length=PCB_L + 2 * SPIEL, width=PCB_B + 2 * SPIEL, height=TIEFE_INNEN,
  corner=[-SPIEL, -SPIEL, FRONT], operation="cut", targets=[R])
# Fenster
fx, fy, fl, fb = FENSTER
c("solid.box", length=fl, width=fb, height=FRONT + 2, corner=[fx, fy, -1], operation="cut", targets=[R])
# Abstandshalter (Platine wird von hinten angeschraubt)
for hx, hy in LOECHER:
    c("solid.cylinder", diameter=6.0, height=Z_PCB_VORNE - FRONT, base=[hx, hy, FRONT], operation="join", targets=[R])
for hx, hy in LOECHER:
    # Kernloch für M3-Kunststoffschraube, endet 1 mm vor der Front
    c("solid.cylinder", diameter=2.5, height=Z_PCB_VORNE, base=[hx, hy, 1.0], operation="cut", targets=[R])
# USB-C: nach hinten offene Aussparung in der rechten Wand
c("solid.box", length=WAND + 2, width=USB_Y[1] - USB_Y[0], height=TIEFE_INNEN - 5.0 + 1,
  corner=[PCB_L + SPIEL - 1, USB_Y[0], 5.0], operation="cut", targets=[R])

# ---- Teil 2: Rückdeckel mit Stützen ----
D = "Display Rueckdeckel"
c("solid.box", length=AUSSEN_L, width=AUSSEN_B, height=DECKEL, corner=[X0, Y0, TIEFE_INNEN], operation="new", body_name=D)
ecken_runden(D, TIEFE_INNEN + DECKEL / 2)
for hx, hy in LOECHER:
    c("solid.cylinder", diameter=7.0, height=TIEFE_INNEN - Z_PCB_HINTEN, base=[hx, hy, Z_PCB_HINTEN],
      operation="join", targets=[D])
for hx, hy in LOECHER:
    c("solid.cylinder", diameter=3.4, height=12, base=[hx, hy, Z_PCB_HINTEN - 1], operation="cut", targets=[D])
    # Senkung für den Schraubenkopf (M3 Linsenkopf, Ø 5,5)
    c("solid.cylinder", diameter=6.5, height=5, base=[hx, hy, TIEFE_INNEN + 0.2], operation="cut", targets=[D])

# ---- Teil 3: Tischständer (Profil in der YZ-Ebene, 90 mm breit) ----
WINKEL = math.radians(65)                          # Neigung des Displays gegen die Waagerechte
d = (math.cos(WINKEL), math.sin(WINKEL))           # entlang der Stützfläche
n = (-math.sin(WINKEL), math.cos(WINKEL))          # senkrecht dazu, nach vorn
GEH_TIEFE = TIEFE_INNEN + DECKEL                   # 15,8
OFF_Y = 100.0                                      # Ständer neben das Gehäuse legen
BODEN = 4.0
p0 = (12.0, BODEN)


def add(p, v, s):
    return (p[0] + v[0] * s, p[1] + v[1] * s)


p1 = add(p0, d, 50)
p1b = add(p1, n, -4)
t = (p1b[1] - BODEN) / d[1]
q = (p1b[0] - t * d[0], BODEN)
e = add(p0, n, GEH_TIEFE + 0.5)
f = add(e, d, 5)
g = add(f, n, 3)
h = add(e, n, 3)
i = (h[0], BODEN)
profil = [(-10, 0), (60, 0), (60, BODEN), q, p1b, p1, p0, e, f, g, h, i, (-10, BODEN)]
ST = "Display Tischstaender"
c("sketch.create", plane="YZ", name="Profil Tischstaender")
c("sketch.line", points=[[round(y + OFF_Y, 3), round(z, 3)] for y, z in profil], closed=True)
c("sketch.finish")
c("solid.extrude", distance=90, operation="new", body_name=ST)

# ---- Teil 4: Wandhalter (U-Schiene, Gehäuse wird seitlich eingeschoben) ----
WH = "Display Wandhalter"
OFF_Y2 = 190.0
S = 3.0                                            # Materialstärke
INNEN_H = AUSSEN_B + 0.6
H = INNEN_H + 2 * S
TIEF = GEH_TIEFE + 0.5
wp = [(0, 0), (S + TIEF + S, 0), (S + TIEF + S, 2 * S), (S + TIEF, 2 * S), (S + TIEF, S), (S, S),
      (S, H - S), (S + TIEF, H - S), (S + TIEF, H - 2 * S), (S + TIEF + S, H - 2 * S), (S + TIEF + S, H), (0, H)]
c("sketch.create", plane="YZ", name="Profil Wandhalter")
c("sketch.line", points=[[round(y + OFF_Y2, 3), round(z, 3)] for y, z in wp], closed=True)
c("sketch.finish")
c("solid.extrude", distance=80, operation="new", body_name=WH)
for xs in (20, 60):
    c("solid.cylinder", diameter=4.5, height=S + 2, base=[xs, OFF_Y2 - 1, H / 2], axis="Y",
      operation="cut", targets=[WH])

# ---- Teil 5: Distanzplatte Motor - Pumpenkopf (6 mm + 0,5 mm Spiel) ----
DP = "Pumpe Distanzplatte"
DP_D = 6.5
NEMA = 42.3
cx, cy = NEMA / 2, -60 + NEMA / 2
c("solid.box", length=NEMA, width=NEMA, height=DP_D, corner=[0, -60, 0], operation="new", body_name=DP)
c("solid.fillet", edges=[[0, -60, DP_D / 2], [NEMA, -60, DP_D / 2], [NEMA, -60 + NEMA, DP_D / 2], [0, -60 + NEMA, DP_D / 2]],
  radius=3.0, body=DP, tangent_chain=False)
c("solid.cylinder", diameter=22.5, height=DP_D + 2, base=[cx, cy, -1], operation="cut", targets=[DP])
for sx in (-15.5, 15.5):
    for sy in (-15.5, 15.5):
        c("solid.cylinder", diameter=3.4, height=DP_D + 2, base=[cx + sx, cy + sy, -1], operation="cut", targets=[DP])

# ---- Export: eine STL pro Teil ----
STL.mkdir(exist_ok=True)
for name, datei in [(R, "display-rahmen.stl"), (D, "display-rueckdeckel.stl"), (ST, "display-tischstaender.stl"),
                    (WH, "display-wandhalter.stl"), (DP, "pumpe-distanzplatte.stl")]:
    c("file.export_stl", path=str(STL / datei), bodies=[name], quality="fine")

(HIER / "gehaeuse.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle geschrieben nach {HIER / 'gehaeuse.json'}")
