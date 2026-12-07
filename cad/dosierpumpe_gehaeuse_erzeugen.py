"""Druckmodell des Pumpengehäuses im Stil der Displayhalter (Entwurf 2026-12-07).

Äußere Form wie cad/dosierpumpe_ansicht_erzeugen.py (Übersichtszeichnung):
  - 4 Pumpenköpfe C90A in einer Reihe, 28 mm Platz dazwischen (Achsabstand 85),
    Verriegelung rechts, Deckel der Köpfe klappt 24 mm nach oben auf
  - Bedienleiste (OLED links, Not-Aus rechts) 15 mm eingerückt, 27 mm über den Köpfen
  - runde Ecken R6, vordere Kante R2, hintere Kante R3, Schattenfuge rundum,
    senkrechte Schattenfugen im Raster 85 (die mittlere ist die Teilung)
  - Netzteil-Buchse (DC 5,5/2,1, Einbau Ø 12) im Boden links, Stecker von unten

Innen:
  - Front 6,5 mm = Distanzplatte zwischen Motor und Pumpenkopf, Bund Ø 23, 4 x M3
  - Europlatine 160 x 100 (Lochraster der Pumpensteuerung, doku/verkabelung-dosierpumpe.md)
    senkrecht an der Rückwand der linken Hälfte, 4 Abstandshalter 8 mm (M3, Löcher
    4 mm vom Rand, selbst bohren), Bauteile bis 30 mm hoch
  - Mittelflansch mit 6 x M3 (Schraube + Mutter), oben offen für Kabel
  - je Hälfte 3 Schraubdome für den Deckel (M3 x 10 Linsenkopf, Kernloch 2,5)
  - Schlüssellöcher in der Rückwand für die Wandmontage, SMA-Antenne rechts hinten

Druckteile (jedes passt in 256 x 256 x 256): Gehäuse links/rechts, Deckel links/rechts.

Aufruf (aus dem Projektordner):
    python cad/dosierpumpe_gehaeuse_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/dosierpumpe_gehaeuse.json --save cad/dosierpumpe_gehaeuse.sc

Koordinaten: x = Breite (0 = links), y = Tiefe (0 = Front unten, +y nach hinten),
z = Höhe (0 = Unterkante).
"""

import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
STL = HIER / "stl"

# ------------------------------------------------------------- Pumpe C90A + NEMA 17 flach
KOPF, KOPF_T, TUELLE = 57.0, 23.0, 10.0
NEMA, MOTOR_T, LOCHBILD, BUND = 42.3, 23.0, 31.0, 23.0

# ------------------------------------------------------------- Außenform (wie Ansicht)
LUFT = 28.0
TEILUNG = KOPF + LUFT                    # 85
RAND = 20.0
B = 2 * RAND + KOPF + 3 * TEILUNG        # 352
S = B / 2                                # Teilung
T, KOPF_UNTEN = 85.0, 38.0
KOPF_OBEN = KOPF_UNTEN + KOPF            # 95
ACHSE_Z = KOPF_UNTEN + KOPF / 2          # 66,5
STUFE_Z = KOPF_OBEN + 24.0 + 3.0         # 122
EINZUG = 15.0
H = STUFE_Z + 36.0                       # 158
PUMPEN_X = [RAND + KOPF / 2 + i * TEILUNG for i in range(4)]
ECKE_R, FRONT_R, HINTEN_R = 6.0, 2.0, 3.0
FUGE, FUGE_Y = 1.0, T - 25.0

# ------------------------------------------------------------- Wände
FRONT = 6.5                              # = Distanzplatte
LEISTE = 4.0                             # Wand der Bedienleiste (Not-Aus erlaubt 1–5 mm)
WAND, BODEN, DECKEL, REGAL = 3.0, 3.0, 3.0, 3.0
DRUCKER = 256.0

# ------------------------------------------------------------- Bedienelemente
BEDIEN_Z = (STUFE_Z + H) / 2             # 140
OLED_X, NOTAUS_X = S - 60.0, B - 55.0
OLED_B, OLED_H = 29.2, 28.5              # Tasche für das Modul 28,7 x 27,8
OLED_FENSTER, OLED_VERSATZ = (25.0, 14.0), 2.0
NOTAUS_LOCH = 16.3
LED_Z, LED_PLATINE, LED_FENSTER = KOPF_OBEN + 12.0, 10.6, 5.0
DC_LOCH, DC_X, DC_Y = 12.0, 25.0, 45.0
SMA_LOCH = 6.5

# ------------------------------------------------------------- Europlatine (linke Hälfte)
PL_B, PL_H, PL_D = 160.0, 100.0, 1.6
PL_ABST, PL_Z0 = 8.0, 20.0
PL_X0 = 12.5
PL_LOECHER = [(PL_X0 + dx, PL_Z0 + dz) for dx in (4.0, PL_B - 4.0) for dz in (4.0, PL_H - 4.0)]
PL_Y = T - WAND - PL_ABST - PL_D         # Vorderseite der Platine

DOME = [(WAND + 4.5, 25.0), (WAND + 4.5, 77.0), (S - WAND - 4.5, 25.0),
        (S + WAND + 4.5, 25.0), (B - WAND - 4.5, 25.0), (B - WAND - 4.5, 77.0)]
FLANSCH_LOECHER = [(35.0, 6.5), (60.0, 6.5), (14.0, 40.0), (14.0, 100.0), (T - 6.5, 40.0), (T - 6.5, 120.0)]
SCHLUESSEL_X = [50.0, 130.0, S + 46.0, S + 130.0]
SCHLUESSEL_Z = 135.0

# ------------------------------------------------------------- Prüfungen
assert max(S, H, T) <= DRUCKER, "Hälfte passt nicht in den Drucker"
assert PL_X0 > DOME[1][0] + 4.0 and PL_X0 + PL_B < S - WAND, "Platine stößt an Dom oder Flansch"
assert PL_Z0 + PL_H < H - DECKEL

cmds = []
n_sk = 0


def c(command, **params):
    cmds.append({"command": command, "params": params})


def skizze_xz(y):
    global n_sk
    n_sk += 1
    s = f"s{n_sk}"
    c("sketch.create", name=s, plane="XZ", offset=y)       # Skizzen-x = +X, Skizzen-y = -Z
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
        p["targets"] = koerper if isinstance(koerper, list) else [koerper]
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


G = "Gehaeuse"
# ---- Außenform
platte(EINZUG, T - EINZUG, 0, B, 0, H, ECKE_R, "new", G)
platte(0, EINZUG + 1, 0, B, 0, STUFE_Z, ECKE_R, "join", G)
c("solid.fillet", body=G, edges=[[B / 2, 0, 0], [B / 2, 0, STUFE_Z], [B / 2, EINZUG, H]], radius=FRONT_R)
c("solid.fillet", body=G, edges=[[B / 2, T, 0]], radius=HINTEN_R)

# ---- Innenraum (zwei Kammern, dazwischen der Mittelflansch aus 2 x WAND)
for xi0, xi1 in ((WAND, S - WAND), (S + WAND, B - WAND)):
    box(xi0, xi1, FRONT, T - WAND, BODEN, STUFE_Z - REGAL, "cut", G)           # unten, hinter der Front
    box(xi0, xi1, EINZUG + LEISTE, T - WAND, BODEN, H - DECKEL, "cut", G)      # hinter der Bedienleiste
# Kabeldurchgang im Flansch (oben offen bis zum Deckel)
box(S - WAND - 1, S + WAND + 1, 22.0, T - 10.0, 12.0, H - DECKEL, "cut", G)
for fy, fz in FLANSCH_LOECHER:
    zyl(3.4, 2 * WAND + 2, [S - WAND - 1, fy, fz], "X", "cut", G)

# ---- Schattenfugen
s = skizze_xz(FUGE_Y)
rund_rechteck(-1, B + 1, -1, H + 1, ECKE_R + 1)
rund_rechteck(FUGE, B - FUGE, FUGE, H - FUGE, ECKE_R - FUGE)
c("sketch.finish")
c("solid.extrude", sketch=s, distance=FUGE, operation="cut", targets=[G])
for y0, y1, z0, z1 in ((-1, FUGE, 0, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1),
                       (-1, T + 1, -1, FUGE), (-1, T + 1, H - FUGE, H + 1), (T - FUGE, T + 1, 0, H)):
    box(S - FUGE / 2, S + FUGE / 2, y0, y1, z0, z1, "cut", G)
for fx in ((PUMPEN_X[0] + PUMPEN_X[1]) / 2, (PUMPEN_X[2] + PUMPEN_X[3]) / 2):
    for y0, y1, z0, z1 in ((-1, FUGE, KOPF_OBEN, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1)):
        box(fx - FUGE / 2, fx + FUGE / 2, y0, y1, z0, z1, "cut", G)

# ---- Pumpen: Bund, 4 x M3, Kanal-LED (Platine Ø 10 von innen, Lichtloch Ø 5)
for px in PUMPEN_X:
    zyl(BUND, FRONT + 2, [px, -1, ACHSE_Z], "Y", "cut", G)
    for dx in (-LOCHBILD / 2, LOCHBILD / 2):
        for dz in (-LOCHBILD / 2, LOCHBILD / 2):
            zyl(3.4, FRONT + 2, [px + dx, -1, ACHSE_Z + dz], "Y", "cut", G)
    zyl(LED_PLATINE, 3.5, [px, FRONT - 3.5, LED_Z], "Y", "cut", G)
    zyl(LED_FENSTER, FRONT + 2, [px, -1, LED_Z], "Y", "cut", G)

# ---- OLED: Tasche von innen, Fenster mit 45°-Fase von außen
yl = EINZUG + LEISTE
box(OLED_X - OLED_B / 2, OLED_X + OLED_B / 2, yl - 2.0, yl + 1, BEDIEN_Z - OLED_H / 2, BEDIEN_Z + OLED_H / 2, "cut", G)
fb, fh = OLED_FENSTER
fz = BEDIEN_Z + OLED_VERSATZ
box(OLED_X - fb / 2, OLED_X + fb / 2, EINZUG - 1, yl, fz - fh / 2, fz + fh / 2, "cut", G)
platte(EINZUG + 1.5, 1.51, OLED_X - fb / 2, OLED_X + fb / 2, fz - fh / 2, fz + fh / 2, 1.0, "cut", G,
       richtung="negative", taper=45)
# ---- Not-Aus 16 mm
zyl(NOTAUS_LOCH, LEISTE + 2, [NOTAUS_X, EINZUG - 1, BEDIEN_Z], "Y", "cut", G)
# ---- DC-Buchse im Boden, SMA-Antenne in der Rückwand
zyl(DC_LOCH, BODEN + 2, [DC_X, DC_Y, -1], "Z", "cut", G)
zyl(SMA_LOCH, WAND + 2, [B - 35.0, T - WAND - 1, 110.0], "Y", "cut", G)
# ---- Schlüssellöcher (Kopf Ø 8, Schlitz 4,5 nach oben)
for kx in SCHLUESSEL_X:
    zyl(8.0, WAND + 2, [kx, T - WAND - 1, SCHLUESSEL_Z], "Y", "cut", G)
    box(kx - 2.25, kx + 2.25, T - WAND - 1, T + 1, SCHLUESSEL_Z, SCHLUESSEL_Z + 10, "cut", G)
# ---- Lüftungsschlitze in den Seitenwänden
for wx in (-1, B - WAND - 1):
    for sy in (30, 38, 46, 54, 62, 70):
        box(wx, wx + WAND + 2, sy, sy + 3, 25, 100, "cut", G)

# ---- Abstandshalter Platine, Schraubdome Deckel
for lx, lz in PL_LOECHER:
    zyl(7.0, PL_ABST, [lx, T - WAND - PL_ABST, lz], "Y", "join", G)
    zyl(2.5, PL_ABST - 0.5, [lx, T - WAND - PL_ABST - 0.01, lz], "Y", "cut", G)
for dx, dy in DOME:
    zyl(8.0, H - DECKEL - BODEN, [dx, dy, BODEN], "Z", "join", G)
    zyl(2.5, 12.0, [dx, dy, H - DECKEL - 11.5], "Z", "cut", G)
    zyl(3.4, DECKEL + 2, [dx, dy, H - DECKEL - 1], "Z", "cut", G)            # Durchgang im Deckel
    zyl(6.5, 1.6, [dx, dy, H - 1.5], "Z", "cut", G)                          # Senkung Linsenkopf

# ---- Teilen: Deckel oben ab, dann links/rechts
c("solid.split_body", body=G, plane={"origin": [0, 0, H - DECKEL], "normal": [0, 0, 1]})
c("body.rename", body=G, name="Deckel")
c("body.rename", body=f"{G} (1)", name=G)
for k in (G, "Deckel"):
    c("solid.split_body", body=k, plane={"origin": [S, 0, 0], "normal": [1, 0, 0]})
    c("body.rename", body=k, name=f"Pumpe {k} rechts")
    c("body.rename", body=f"{k} (1)", name=f"Pumpe {k} links")

# ---------------------------------------------------------------- Referenzkörper (nicht exportiert)
for i, px in enumerate(PUMPEN_X, 1):
    box(px - KOPF / 2, px + KOPF / 2, -KOPF_T, 0, KOPF_UNTEN, KOPF_OBEN, "new", name=f"Referenz Kopf {i}")
    box(px - 8, px + 8, -KOPF_T + 4, -4, KOPF_UNTEN - TUELLE, KOPF_UNTEN, "new", name=f"Referenz Tuellen {i}")
    box(px - NEMA / 2, px + NEMA / 2, FRONT, FRONT + MOTOR_T, ACHSE_Z - NEMA / 2, ACHSE_Z + NEMA / 2, "new",
        name=f"Referenz Motor {i}")
zyl(24.5, 12.0, [NOTAUS_X, EINZUG - 12.0, BEDIEN_Z], "Y", "new", name="Referenz Not-Aus Kopf")
zyl(15.5, 31.0, [NOTAUS_X, EINZUG + 0.5, BEDIEN_Z], "Y", "new", name="Referenz Not-Aus")
box(OLED_X - 14.35, OLED_X + 14.35, yl - 2, yl + 2.1, BEDIEN_Z - 13.9, BEDIEN_Z + 13.9, "new", name="Referenz OLED")
box(PL_X0, PL_X0 + PL_B, PL_Y, PL_Y + PL_D, PL_Z0, PL_Z0 + PL_H, "new", name="Referenz Platine")
box(PL_X0 + 4, PL_X0 + PL_B - 4, PL_Y - 30, PL_Y, PL_Z0 + 5, PL_Z0 + PL_H - 5, "new", name="Referenz Bauteile")
zyl(11.0, 15.0, [DC_X, DC_Y, BODEN], "Z", "new", name="Referenz DC-Buchse")

# ---------------------------------------------------------------- Export
STL.mkdir(exist_ok=True)
for k in (G, "Deckel"):
    for seite in ("links", "rechts"):
        datei = f"pumpe2-{k.lower()}-{seite}.stl"
        c("file.export_stl", path=str(STL / datei), bodies=[f"Pumpe {k} {seite}"], quality="fine")

(HIER / "dosierpumpe_gehaeuse.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle, {B:.0f} x {H:.0f} x {T:.0f} mm, Hälften {S:.0f} mm, Pumpen bei x = {PUMPEN_X}")
