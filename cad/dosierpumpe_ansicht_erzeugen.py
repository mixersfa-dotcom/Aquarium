"""Ansichtsmodell der Dosierpumpe im Stil der Displayhalter (runde Ecken R6,
vordere Kante R2, hintere Kante R3, Schattenfuge, Fenster mit 45°-Fase) und
Grundlage der Übersichtszeichnung.

Vorgaben des Nutzers (2026-12-07):
  - mindestens 28 mm Platz zwischen den Pumpenköpfen (Verriegelung rechts,
    Deckel klappt nach oben auf, Schlauch muss herausgenommen werden können)
  - geöffneter Deckel ragt 24 mm über den Kopf nach oben
  - Bedienleiste (OLED, Not-Aus) 15 mm nach hinten eingerückt

Nur eine Übersicht, kein Fertigungsmodell (das ist cad/pumpengehaeuse_erzeugen.py,
noch mit dem alten Achsabstand).

Aufruf (aus dem Projektordner):
    python cad/dosierpumpe_ansicht_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/dosierpumpe_ansicht.json --save cad/dosierpumpe_ansicht.sc

Koordinaten: x = Breite, y = Tiefe (0 = Front unten, +y nach hinten,
Pumpenköpfe davor), z = Höhe (0 = Unterkante).
"""

import json
from pathlib import Path

HIER = Path(__file__).resolve().parent

KOPF = 57.0                  # Pumpenkopf C90A 57 x 57 x 23
KOPF_T = 23.0
LUFT = 28.0                  # Platz zwischen den Köpfen (Vorgabe)
TEILUNG = KOPF + LUFT        # 85
RAND = 20.0
B = 2 * RAND + KOPF + 3 * TEILUNG        # 352
KOPF_UNTEN = 38.0                        # Platz für die Schläuche
KOPF_OBEN = KOPF_UNTEN + KOPF            # 95
DECKEL_AUF = 24.0                        # geöffneter Deckel über dem Kopf (gemessen)
STUFE_Z = KOPF_OBEN + DECKEL_AUF + 3.0   # 122: Beginn der eingerückten Bedienleiste
EINZUG = 15.0                            # Bedienleiste nach hinten eingerückt
H = STUFE_Z + 36.0                       # 158
T = 85.0
PUMPEN_X = [RAND + KOPF / 2 + i * TEILUNG for i in range(4)]
LED_Z = KOPF_OBEN + 12.0                 # bündig in der Front, über jedem Kopf
BEDIEN_Z = (STUFE_Z + H) / 2
OLED_X, NOTAUS_X = B / 2 - 60.0, B - 55.0
OLED_FENSTER = (25.0, 14.0)
ECKE_R, FRONT_R, HINTEN_R = 6.0, 2.0, 3.0
FUGE, FUGE_Y = 1.0, T - 25.0             # Schattenfuge rundum
DC_LOCH, DC_MUTTER = 12.0, 15.0          # DC-Einbaubuchse 5,5/2,1 (M12), Stecker von unten
DC_X, DC_Y = 25.0, 45.0                  # im Boden der linken Hälfte (wie dosierpumpe_gehaeuse_erzeugen.py)
DRUCKER = 256.0                          # Bauraum 256 x 256 x 256
TEIL_X = B / 2                           # Teilung in zwei Hälften zwischen Kopf 2 und 3
for teil in ((TEIL_X, H, T), (B - TEIL_X, H, T)):
    assert max(teil) <= DRUCKER, f"Hälfte {teil} passt nicht in den Drucker"
assert PUMPEN_X[1] + KOPF / 2 < TEIL_X < PUMPEN_X[2] - KOPF / 2

cmds = []
n_sk = 0


def c(command, **params):
    cmds.append({"command": command, "params": params})


def skizze_xz(y):
    """Skizze in der x-z-Ebene bei Tiefe y (Skizzen-x = +X, Skizzen-y = -Z, Normale +Y)."""
    global n_sk
    n_sk += 1
    s = f"s{n_sk}"
    c("sketch.create", name=s, plane="XZ", offset=y)
    return s


def rund_rechteck(x0, x1, z0, z1, r):
    c("sketch.rectangle.rounded", p0=[x0, -z1], p1=[x1, -z0], radius=r)


def platte(y, tiefe, x0, x1, z0, z1, r, op, koerper, richtung=None, taper=None):
    s = skizze_xz(y)
    rund_rechteck(x0, x1, z0, z1, r)
    c("sketch.finish")
    p = {"sketch": s, "distance": tiefe, "operation": op}
    if richtung:
        p["direction"] = richtung
    if taper is not None:
        p["taper"] = taper
    if op == "new":
        p["body_name"] = koerper
    else:
        p["targets"] = [koerper]
    c("solid.extrude", **p)


def box(x0, x1, y0, y1, z0, z1, op, ziel=None, name=None):
    p = dict(length=round(x1 - x0, 3), width=round(y1 - y0, 3), height=round(z1 - z0, 3),
             corner=[round(x0, 3), round(y0, 3), round(z0, 3)], operation=op)
    if ziel:
        p["targets"] = [ziel]
    if name:
        p["body_name"] = name
    c("solid.box", **p)


def zyl(d, h, basis, achse, op, ziel=None, name=None):
    p = dict(diameter=d, height=round(h, 3), base=[round(v, 3) for v in basis], operation=op)
    if achse != "Z":
        p["axis"] = achse
    if ziel:
        p["targets"] = [ziel]
    if name:
        p["body_name"] = name
    c("solid.cylinder", **p)


VORN = [0, -1, 0]
G = "Gehaeuse"
# Hinterer Teil über die ganze Höhe, vorn auf EINZUG zurückgesetzt
platte(EINZUG, T - EINZUG, 0, B, 0, H, ECKE_R, "new", G)
# Vorderer Sockel bis zur Stufe
platte(0, EINZUG + 1, 0, B, 0, STUFE_Z, ECKE_R, "join", G)
c("solid.fillet", body=G, edges=[[B / 2, 0, 0], [B / 2, 0, STUFE_Z], [B / 2, EINZUG, H]], radius=FRONT_R)
c("solid.fillet", body=G, edges=[[B / 2, T, 0]], radius=HINTEN_R)

# Schattenfuge rundum
s = skizze_xz(FUGE_Y)
rund_rechteck(-1, B + 1, -1, H + 1, ECKE_R + 1)
rund_rechteck(FUGE, B - FUGE, FUGE, H - FUGE, ECKE_R - FUGE)
c("sketch.finish")
c("solid.extrude", sketch=s, distance=FUGE, operation="cut", targets=[G])

# Teilung der Hälften als senkrechte Schattenfuge (vorn, oben, unten, hinten)
for y0, y1, z0, z1 in ((-1, FUGE, 0, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1),
                       (-1, T + 1, -1, FUGE), (-1, T + 1, H - FUGE, H + 1), (T - FUGE, T + 1, 0, H)):
    box(TEIL_X - FUGE / 2, TEIL_X + FUGE / 2, y0, y1, z0, z1, "cut", G)

# Weitere Schattenfugen zwischen Kopf 1/2 und 3/4, vorn über die ganze Höhe (Nutzer 2026-12-07),
# damit die Teilungsfuge nicht auffällt (alle drei im Raster der Köpfe)
for fx in ((PUMPEN_X[0] + PUMPEN_X[1]) / 2, (PUMPEN_X[2] + PUMPEN_X[3]) / 2):
    for y0, y1, z0, z1 in ((-1, FUGE, -1, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1)):
        box(fx - FUGE / 2, fx + FUGE / 2, y0, y1, z0, z1, "cut", G)

# OLED-Fenster mit 45°-Fase in der eingerückten Leiste
fb, fh = OLED_FENSTER
platte(EINZUG + 1.5, 2.0, OLED_X - fb / 2, OLED_X + fb / 2, BEDIEN_Z - fh / 2, BEDIEN_Z + fh / 2, 1.5, "cut", G)
platte(EINZUG + 1.5, 1.51, OLED_X - fb / 2, OLED_X + fb / 2, BEDIEN_Z - fh / 2, BEDIEN_Z + fh / 2, 1.5, "cut", G,
       richtung="negative", taper=45)

# Kanal-LEDs bündig (Lichtloch Ø 5)
for px in PUMPEN_X:
    zyl(5.0, 2.0, [px, -0.5, LED_Z], "Y", "cut", G)

# Netzteil-Buchse im Boden links hinten, Stecker wird von unten eingesteckt
zyl(DC_LOCH, 6.0, [DC_X, DC_Y, 3.0], [0, 0, -1], "cut", G)
zyl(DC_MUTTER, 2.0, [DC_X, DC_Y, 0.0], [0, 0, -1], "new", name="DC-Buchse Mutter")
zyl(8.0, 6.0, [DC_X, DC_Y, -2.0], [0, 0, -1], "new", name="DC-Buchse")

# Not-Aus (16 mm Einbau, Kopf Ø 24,5) mit Kragen
zyl(30.0, 2.0, [NOTAUS_X, EINZUG, BEDIEN_Z], VORN, "new", name="Not-Aus Kragen")
zyl(24.5, 12.0, [NOTAUS_X, EINZUG - 2.0, BEDIEN_Z], VORN, "new", name="Not-Aus")

# Pumpenköpfe mit Verriegelung rechts, Schläuche nach unten
for i, px in enumerate(PUMPEN_X, 1):
    k = f"Pumpenkopf {i}"
    box(px - KOPF / 2, px + KOPF / 2, -KOPF_T, 0, KOPF_UNTEN, KOPF_OBEN, "new", name=k)
    zyl(44.0, 3.0, [px, -KOPF_T, KOPF_UNTEN + KOPF / 2], VORN, "join", k)
    box(px + KOPF / 2, px + KOPF / 2 + 6.0, -KOPF_T + 4.0, -4.0, KOPF_UNTEN + 16.0, KOPF_OBEN - 16.0, "new",
        name=f"Verriegelung {i}")
    for j, dx in enumerate((-14.0, 14.0)):
        zyl(6.0, KOPF_UNTEN - 4.0, [px + dx, -KOPF_T / 2, 4.0], "Z", "new", name=f"Schlauch {i}{'ab'[j]}")

(HIER / "dosierpumpe_ansicht.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"B {B:.0f} x H {H:.0f} x T {T:.0f} (+{KOPF_T:.0f} Köpfe), Achsabstand {TEILUNG:.0f}, Stufe bei {STUFE_Z:.0f}, Hälften je {TEIL_X:.0f} mm")
