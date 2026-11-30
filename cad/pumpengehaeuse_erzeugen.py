"""Erzeugt das SolidCraft-Skript für das Gehäuse der Dosierpumpe (Variante 1:
vier Pumpenköpfe in einer Reihe an der Front, Elektronik dahinter).

Aufruf (aus dem Projektordner):
    python cad/pumpengehaeuse_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/pumpengehaeuse.json --save cad/pumpengehaeuse.sc

Alle Maße in mm. Koordinaten:
    x = Breite (0 = linke Außenkante), y = Tiefe (0 = Vorderseite der Front,
    +y nach hinten), z = Höhe (0 = Standfläche).

Das Gehäuse ist in eine linke und eine rechte Hälfte geteilt (je 146,5 mm
breit), damit jede Hälfte auf ein kleines Druckbett passt. Die Hälften werden
an einem Flansch in der Mitte mit M3-Schrauben verbunden. Jede Hälfte hat
einen eigenen Deckel. Alles einfarbig, jedes Teil eine eigene STL.

Die Frontplatte ist 6,5 mm dick und ersetzt damit die Distanzplatte zwischen
Motor und Pumpenkopf (6 mm Abstand + 0,5 mm Spiel).

Körper, deren Name mit "Referenz" beginnt, sind nur Platzhalter für den
Passtest (Pumpenköpfe, Motoren, Not-Aus, Platine). Sie werden nicht exportiert.
"""

import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
STL = HIER / "stl"

# ---------------------------------------------------------------- Pumpe C90A + NEMA 17 flach
KOPF = 57.0             # Pumpenkopf 57 x 57, 23 tief (Maßzeichnung des Händlers)
KOPF_T = 23.0
TUELLE = 10.0           # Schlauchtüllen ragen unten heraus
NEMA = 42.3
MOTOR_T = 23.0
LOCHBILD = 31.0         # Motor- und Kopfbefestigung, 4 x M3
BUND = 23.0             # Bohrung für den Zentrierbund des Motors (Ø 22)

# ---------------------------------------------------------------- Gehäuse
FRONT = 6.5             # = Distanzplatte
WAND = 3.0
BODEN = 3.0
DECKEL = 3.0
ECKE_R = 4.0
TEILUNG = 68.0          # Achsabstand der Pumpen (11 mm Luft für Deckel und Bügel)
RAND = 16.0
B = RAND * 2 + KOPF + 3 * TEILUNG        # 293
S = B / 2                                # Teilungsfuge
T = 85.0                                 # Tiefe außen
H = 140.0                                # Höhe ohne Deckel
KOPF_UNTEN = 38.0                        # Unterkante Pumpenkopf (Platz für Schläuche)
ACHSE_Z = KOPF_UNTEN + KOPF / 2          # 66,5
PUMPEN_X = [RAND + KOPF / 2 + i * TEILUNG for i in range(4)]
LED_Z = 101.0                            # Lichtfenster der WS2812 über jedem Kopf
BEDIEN_Z = 121.0                         # Höhe von Not-Aus und OLED
NOTAUS_X = (PUMPEN_X[0] + PUMPEN_X[1]) / 2
OLED_X = (PUMPEN_X[2] + PUMPEN_X[3]) / 2

# Lochrasterplatine 150 x 100 senkrecht an der Rückwand, über die Fuge hinweg
PL_B, PL_H, PL_Z0 = 150.0, 100.0, 10.0
PL_ABST = 8.0                            # Abstandshalter
PL_LOECHER = [(S + dx, PL_Z0 + dz) for dx in (-71, 71) for dz in (4, PL_H - 4)]

# Schraubdome für die Deckel (x, y)
DOME = {
    "links": [(WAND + 4.5, 11.0), (WAND + 4.5, T - WAND - 4.5), (S - WAND - 4.5, 22.0)],
    "rechts": [(B - WAND - 4.5, 11.0), (B - WAND - 4.5, T - WAND - 4.5), (S + WAND + 4.5, 22.0)],
}
# Schrauben im Mittelflansch (y, z)
FLANSCH_LOECHER = [(35.0, 6.5), (60.0, 6.5), (11.5, 40.0), (11.5, 110.0), (T - 6.5, 40.0), (T - 6.5, 120.0)]

cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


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


teile = []

for seite in ("links", "rechts"):
    links = seite == "links"
    x0, x1 = (0.0, S) if links else (S, B)
    aussen = x0 if links else x1
    G = f"Pumpe Gehaeuse {seite}"
    L = f"Pumpe Deckel {seite}"

    # ---- Gehäusehälfte: Front, Boden, Rückwand, Außenwand, Flansch ----
    box(x0, x1, 0, T, 0, H, "new", name=G)
    c("solid.fillet", edges=[[aussen, 0, H / 2], [aussen, T, H / 2]], radius=ECKE_R, body=G, tangent_chain=False)
    ix0, ix1 = (WAND, S) if links else (S, B - WAND)
    box(ix0, ix1, FRONT, T - WAND, BODEN, H + 1, "cut", G)
    # Mittelflansch als umlaufender Rand (unten, vorn, hinten), oben offen
    fx0, fx1 = (S - WAND, S) if links else (S, S + WAND)
    box(fx0, fx1, 0, T, 0, H, "join", G)
    box(fx0 - 1, fx1 + 1, 16.0, T - 10.0, 10.0, H + 1, "cut", G)
    for fy, fz in FLANSCH_LOECHER:
        zyl(3.4, WAND + 2, [fx0 - 1, fy, fz], "X", "cut", G)

    # Pumpen: Bohrung für den Motorbund und 4 x M3
    for px in PUMPEN_X:
        if not (x0 < px < x1):
            continue
        zyl(BUND, FRONT + 2, [px, -1, ACHSE_Z], "Y", "cut", G)
        for dx in (-LOCHBILD / 2, LOCHBILD / 2):
            for dz in (-LOCHBILD / 2, LOCHBILD / 2):
                zyl(3.4, FRONT + 2, [px + dx, -1, ACHSE_Z + dz], "Y", "cut", G)
        # Lichtfenster für die Kanal-LED (WS2812 sitzt innen dahinter)
        box(px - 6, px + 6, -1, FRONT + 1, LED_Z - 2, LED_Z + 2, "cut", G)

    if links:
        # Not-Aus, 22 mm Einbau
        zyl(22.5, FRONT + 2, [NOTAUS_X, -1, BEDIEN_Z], "Y", "cut", G)
        # DC-Buchse in der Rückwand (5,5/2,1 mm Einbaubuchse, Bohrung bei Bedarf aufweiten)
        zyl(11.0, WAND + 2, [35.0, T - WAND - 1, 30.0], "Y", "cut", G)
    else:
        # OLED 0,96": Tasche von innen (28 x 28,5, 2 mm tief) und Sichtfenster 25 x 14
        box(OLED_X - 14, OLED_X + 14, FRONT - 2, FRONT + 1, BEDIEN_Z - 14.25, BEDIEN_Z + 14.25, "cut", G)
        box(OLED_X - 12.5, OLED_X + 12.5, -1, FRONT, BEDIEN_Z - 7, BEDIEN_Z + 7, "cut", G)
        # Antenne (SMA-Buchse, U.FL-Kabel zum ESP32-WROOM-32U)
        zyl(6.5, WAND + 2, [B - 35.0, T - WAND - 1, 110.0], "Y", "cut", G)

    # Lüftungsschlitze in der Außenwand
    wx = -1 if links else B - WAND - 1
    for sy in (30, 38, 46, 54, 62, 70):
        box(wx, wx + WAND + 2, sy, sy + 3, 25, 100, "cut", G)

    # Abstandshalter für die Platine an der Rückwand
    for lx, lz in PL_LOECHER:
        if x0 < lx < x1:
            zyl(7.0, PL_ABST, [lx, T - WAND - PL_ABST, lz], "Y", "join", G)
            zyl(2.5, PL_ABST - 0.5, [lx, T - WAND - PL_ABST - 0.01, lz], "Y", "cut", G)

    # Schraubdome für den Deckel
    for dx, dy in DOME[seite]:
        zyl(8.0, H - BODEN, [dx, dy, BODEN], "Z", "join", G)
        zyl(2.5, 12.0, [dx, dy, H - 11.5], "Z", "cut", G)

    # ---- Deckel ----
    box(x0, x1, 0, T, H, H + DECKEL, "new", name=L)
    c("solid.fillet", edges=[[aussen, 0, H + DECKEL / 2], [aussen, T, H + DECKEL / 2]], radius=ECKE_R, body=L,
      tangent_chain=False)
    for dx, dy in DOME[seite]:
        zyl(3.4, DECKEL + 2, [dx, dy, H - 1], "Z", "cut", L)
        zyl(6.5, 2.0, [dx, dy, H + DECKEL - 1.5], "Z", "cut", L)    # Senkung Linsenkopf
    # Lüftungsschlitze über der Platine
    sx_liste = [80 + 8 * i for i in range(8)] if links else [153 + 8 * i for i in range(8)]
    for sx in sx_liste:
        box(sx, sx + 3, 50, 76, H - 1, H + DECKEL + 1, "cut", L)

    teile += [(G, f"pumpe-gehaeuse-{seite}.stl"), (L, f"pumpe-deckel-{seite}.stl")]

# ---------------------------------------------------------------- Referenzkörper (Passtest)
for i, px in enumerate(PUMPEN_X, 1):
    box(px - KOPF / 2, px + KOPF / 2, -KOPF_T, 0, KOPF_UNTEN, KOPF_UNTEN + KOPF, "new", name=f"Referenz Kopf {i}")
    box(px - 8, px + 8, -KOPF_T + 4, -4, KOPF_UNTEN - TUELLE, KOPF_UNTEN, "new", name=f"Referenz Tuellen {i}")
    box(px - NEMA / 2, px + NEMA / 2, FRONT, FRONT + MOTOR_T, ACHSE_Z - NEMA / 2, ACHSE_Z + NEMA / 2, "new",
        name=f"Referenz Motor {i}")
box(NOTAUS_X - 15, NOTAUS_X + 15, FRONT, FRONT + 40, BEDIEN_Z - 15, BEDIEN_Z + 15, "new", name="Referenz Not-Aus")
box(OLED_X - 13.6, OLED_X + 13.6, FRONT - 2, FRONT + 10, BEDIEN_Z - 13.9, BEDIEN_Z + 13.9, "new",
    name="Referenz OLED")
pl_y = T - WAND - PL_ABST - 1.6
box(S - PL_B / 2, S + PL_B / 2, pl_y, pl_y + 1.6, PL_Z0, PL_Z0 + PL_H, "new", name="Referenz Platine")
# Bauteile auf der Platine (TMC2209 mit Kühlkörper, ESP32): bis 30 mm hoch
box(S - PL_B / 2 + 4, S + PL_B / 2 - 4, pl_y - 30, pl_y, PL_Z0 + 5, PL_Z0 + PL_H - 5, "new",
    name="Referenz Bauteile")

# ---------------------------------------------------------------- Export
STL.mkdir(exist_ok=True)
for name, datei in teile:
    c("file.export_stl", path=str(STL / datei), bodies=[name], quality="fine")

(HIER / "pumpengehaeuse.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle, Breite {B} mm, Pumpen bei x = {PUMPEN_X}")
