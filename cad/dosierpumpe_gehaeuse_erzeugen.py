"""Druckmodell des Pumpengehäuses im Stil der Displayhalter (Stand 2026-12-07).

Aufbau wie beim Display (Rahmen + Gehäuse), dazu eine eigene Frontplatte:
  Frontplatte untere Front mit Pumpenköpfen und Motoren (6,5 mm = Distanzplatte)
              plus 8,5 mm Rand, zusammen 15 mm tief (Trennung bündig mit der
              Bedienleiste). Kanal-LEDs hinter 0,2-mm-Wand. Druck: Front aufs Bett,
              keine Stützen. Von innen mit 4 x M3 x 10 je Hälfte (Laschen).
  Mittelteil  Seiten, Boden mit DC-Buchse, Decke, Bedienleiste mit OLED und
              Not-Aus (15 mm eingerückt). Druck: Vorderkante aufs Bett, alles
              liegt bündig auf, keine Stützen.
              Mit Frontplatte steht es allein (Verkabeln).
  Rückteil    25 mm tief, Pumpenplatine 150 x 100 auf 4 Abstandshaltern
              (Lochbild 142 x 92), bei abgenommenem Rückteil frei zugänglich.
              Darüber Halter für das Uhrmodul. Sicherungshalter links in der Seitenwand (an F1 angelötet).
              Antenne innen unter der Platine, offene Gabel für die SMA-Buchse. Druck: Rückwand aufs Bett, keine Stützen.
  Sockel      zwei eigene Teile mit Schwalbenschwanz-Nut (wie Display), je 4 x
              M3 x 8 von innen durch die Rückwand in Einschmelzmuttern im Sockel
              (vor der Platine anschrauben). Druck: Nut nach oben, Flanken 30°.
  Trennung    an der Schattenfuge rundum (y = 60). Rückteil mit 8 x M3 x 10
              (ISO 4762) von hinten durch Ecksäulen in Einschmelzmuttern
              M3 x 4 x 5 im Frontteil. Von vorn keine Schraube sichtbar.
  Wandhalter  Platte mit zwei Schienen und Rastbuckeln, 4 Senkschrauben Ø 4.
  Tischständer höhenverstellbar, zwei Teile: Unterteil (Fußplatte, zwei Rippen,
              Platte mit seitlichen Leisten) und Schiebeteil (Schienen, 2 Langlöcher),
              mit 2 Rändelschrauben M4 stufenlos geklemmt. Pumpe 45 bis 105 mm über
              dem Tisch (Platz für den DC-Stecker von unten).

Alle Teile sind 352 mm breit und werden in der Mitte (zwischen Kopf 2
und 3) geteilt, Mittelflansch mit M3: 8 Druckteile plus Halter. Jedes Druckteil passt in 256 x 256 x 256.

Äußere Form wie cad/dosierpumpe_ansicht_erzeugen.py (Übersichtszeichnung).

Aufruf (aus dem Projektordner):
    python cad/dosierpumpe_gehaeuse_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/dosierpumpe_gehaeuse.json --save cad/dosierpumpe_gehaeuse.sc

Koordinaten: x = Breite (0 = links), y = Tiefe (0 = Front unten, +y nach hinten),
z = Höhe (0 = Unterkante Gehäuse).
"""

import json
import math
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
S = B / 2                                # Teilung links/rechts
T, KOPF_UNTEN = 85.0, 38.0
KOPF_OBEN = KOPF_UNTEN + KOPF            # 95
ACHSE_Z = KOPF_UNTEN + KOPF / 2          # 66,5
STUFE_Z = KOPF_OBEN + 24.0 + 3.0         # 122
EINZUG = 15.0
H = STUFE_Z + 36.0                       # 158
PUMPEN_X = [RAND + KOPF / 2 + i * TEILUNG for i in range(4)]
ECKE_R, FRONT_R, HINTEN_R = 6.0, 2.0, 3.0
FUGE = 1.0
TRENN_Y = T - 25.0                       # 60: Front-/Rückteil, sichtbar als Schattenfuge

# ------------------------------------------------------------- Wände
FRONT = 6.5                              # = Distanzplatte
LEISTE = 4.0                             # Wand der Bedienleiste (Not-Aus erlaubt 1–5 mm)
WAND = BODEN = DECKE = REGAL = 3.0
DRUCKER = 256.0

# ------------------------------------------------------------- Bedienelemente
BEDIEN_Z = (STUFE_Z + H) / 2             # 140
OLED_X, NOTAUS_X = S - 60.0, B - 55.0
OLED_B, OLED_H = 29.2, 28.5
OLED_FENSTER, OLED_VERSATZ = (25.0, 14.0), 2.0
NOTAUS_LOCH = 16.3
LED_Z, LED_PLATINE, LED_FENSTER = KOPF_OBEN + 12.0, 10.6, 5.0
LED_HAUT = 0.2                           # vorn bleibt eine 0,2-mm-Wand stehen, das Licht scheint durch (kein Loch)
DC_LOCH, DC_X, DC_Y = 12.0, 25.0, 45.0
# Antenne innen unter der Platine (Nutzer 2026-12-22): Gabel an Rückwand und Boden, vorn offen,
# SMA-Buchse einschieben und mit der Mutter festziehen. Antenne liegt waagerecht, höchstens 120 mm lang.
SMA_SCHLITZ, ANT_X, ANT_Z = 6.5, 34.0, 13.5
ANT_OBEN, ANT_T, ANT_LANG, ANT_D = 22.5, 3.5, 120.0, 13.0
SEITE_Y = 71.5                           # Mitte der Rückteil-Tiefe (61 bis 82) für den Sicherungshalter
SICH_LOCH, SICH_KRAGEN, SICH_INNEN = 12.3, 15.4, 22.0   # Einbauhalter Gewinde Ø 12, Kragen, Tiefe hinter der Wand
SICH_MUTTER, SICH_Z = 17.0, 136.0        # Mutter über Eck (geschätzt), Höhe über der Platine
SCHLITZ_Z = [(25 + i * 15.75, 37 + i * 15.75) for i in range(5)]   # 12 mm lang: beim Druck kurze Brücken statt 75 mm
TROPF_Y, TROPF_T = 3.0, 2.0              # Tropfrille vorn unter der Front, hinten 45° (druckt ohne Stützen)
DC_RILLE_D, DC_RILLE_T = (20.0, 23.0), 1.2   # Tropfrille um die DC-Buchse

# ------------------------------------------------------------- Pumpenplatine (Rückteil links)
PL_B, PL_H, PL_D = 150.0, 100.0, 1.6
PL_ABST, PL_Z0, PL_X0 = 8.0, 25.5, 17.5
PL_LOECHER = [(PL_X0 + dx, PL_Z0 + dz) for dx in (4.0, PL_B - 4.0) for dz in (4.0, PL_H - 4.0)]   # 142 x 92 (pcb/pumpe_pcb.py)
PL_Y = T - WAND - PL_ABST - PL_D

# ------------------------------------------------------------- Uhrmodul DS3231 (ZS-042) über der Platine
# Eckpfosten statt Schrauben (Löcher je nach Modul verschieden), Batterie zur Rückwand,
# Stiftleiste nach links. Kabelbinder durch zwei Ösen, hinter der Batterie herum.
RTC_B, RTC_H, RTC_SPIEL = 38.0, 22.0, 0.3
RTC_X, RTC_Z, RTC_ABST = 138.0, 140.5, 10.0
RTC_POSTEN, RTC_WAND, RTC_RAND = 3.0, 1.6, 2.5   # Auflage in der Ecke, Wand außen, Rand über der Auflage
RTC_OESE_B, RTC_OESE_D = 10.0, 2.4

# ------------------------------------------------------------- Verschraubung Rück-/Frontteil
SAEULE_D = 9.0
MUTTER_LOCH_D, MUTTER_LOCH_T = 4.2, 5.5  # Einschmelzmutter M3 x 4 x 5
M3_DURCH, KOPF_D = 3.4, 6.2
SCHRAUBE_L = 10.0
# Frontplatte (untere Front, 6,5 mm) ist ein eigenes Teil: flach druckbar ohne Stützen.
# Je Hälfte 4 Laschen innen am Mittelteil, Schraube M3 x 10 von innen (von hinten
# erreichbar, solange das Rückteil ab ist) in eine Einschmelzmutter in der Platte.
LASCHE_T = 6.0                           # Laschenlänge im Mittelteil (hinter y = EINZUG)
LASCHE_B = 9.0
LASCHEN = [(x, z) for x in (17.5, S - 17.5, S + 17.5, B - 17.5) for z in (BODEN + LASCHE_B / 2, STUFE_Z - REGAL - LASCHE_B / 2)]
r = SAEULE_D / 2 - 0.8                  # Säulen tauchen 0,8 mm in Wand und Boden ein (nicht tangential)
SAEULEN = [(WAND + r, BODEN + r), (WAND + r, H - DECKE - r), (S - WAND - r, BODEN + r), (S - WAND - r, H - DECKE - r),
           (S + WAND + r, BODEN + r), (S + WAND + r, H - DECKE - r), (B - WAND - r, BODEN + r),
           (B - WAND - r, H - DECKE - r)]
FLANSCH_MITTE_Y = EINZUG + 5.5            # 20,5
DURCHGANG_Y0 = FLANSCH_MITTE_Y + 5.5      # 26: Kabeldurchgang beginnt hinter den Löchern
FLANSCH_LOECHER = [((FRONT + EINZUG) / 2, 40.0), ((FRONT + EINZUG) / 2, 100.0),   # Frontplatte: mittig im Rand
                   (FLANSCH_MITTE_Y, 40.0), (FLANSCH_MITTE_Y, 100.0),             # Mittelteil: frei von den Ecksäulen
                   (T - 6.5, 40.0), (T - 6.5, 110.0)]                             # Rückteil: vor der Platine verschrauben

# ------------------------------------------------------------- Schnellaufnahme (wie Display)
SOCKEL_B, SOCKEL_H, SOCKEL_T = 60.0, 56.0, 6.0
NUT_B, NUT_T, NUT_OBEN = 30.0, 5.0, 22.0
SCHIENE_SPIEL, SCHIENE_T = 0.1, 4.5         # wie Display (0,1 je Flanke)
SCHWALBE = math.tan(math.radians(30))
RAST_X, RAST_Y = 24.0, -22.0
RAST_D, RAST_H, MULDE_D, MULDE_T = 3.0, 0.3, 3.6, 0.6
PLATTE_UNTEN, PLATTE_OBEN, PLATTE_MIN = -35.0, 42.0, 6.0
SOCKEL_X = [S / 2, S + S / 2]            # ein Sockel je Hälfte, eigenes Teil (ohne Stützen druckbar)
SOCKEL_SCHRAUBEN = [(dx, dz) for dx in (-24.0, 24.0) for dz in (-8.0, 20.0)]   # M3 x 8 von innen, Mutter im Sockel
SOCKEL_ZM = H - 3.0 - PLATTE_OBEN        # Halter endet 3 mm unter der Oberkante
YS = T + SOCKEL_T                        # Sockelfläche = Vorderseite der Halter
HALTER_X0, HALTER_X1 = SOCKEL_X[0] - 33.0, SOCKEL_X[1] + 33.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0
WANDSCHRAUBEN = [(x, SOCKEL_ZM + dz) for x in (S - 45.0, S + 45.0) for dz in (-20.0, 25.0)]
TISCH_Z = -45.0                          # Tischfläche unter dem Gehäuse
FUSS_T, FUSS_VORN, FUSS_HINTEN, FUSS_R = 5.0, 10.0, YS + 60.0, 20.0
RIPPE_X = [S - 60.0, S + 60.0]
RIPPE_D, RIPPE_TIEF, RIPPE_HOCH = 36.0, 55.0, 110.0   # Stege wie am Display: breit, hohl geschwungen
STEG_KANTE_R, FUSS_KANTE_R = 4.0, 2.0
GUMMIFUSS_D, GUMMIFUSS_T = 10.5, 1.0
TS_TRENN_Z = TISCH_Z + 117.0             # rote Linie: Oberkante Unterteil, knapp über den Rippen
TS_HUB = 60.0                            # Verstellweg nach oben (Pumpe 45 bis 105 mm über dem Tisch)
TS_LEISTE = 8.0                          # Führungsleisten links und rechts am Unterteil
TS_LUFT = 4.0                            # Schiebeteil ganz unten: Abstand zur Fußplatte
TS_SCHRAUBE_X = [S - 90.0, S + 90.0]     # außen neben den Stegen (S ± 60, 36 breit)
TS_SCHRAUBE_Z = TISCH_Z + 93.0           # Rändelschrauben M4 x 16, fest im Unterteil
TS_LANGLOCH = 4.4
TS_MUTTER_LOCH, TS_MUTTER_T, TS_DOM_D = 5.6, 8.0, 11.0   # Einschmelzmutter M4 x 8

# ------------------------------------------------------------- Prüfungen
assert max(S, H, T + SOCKEL_T) <= DRUCKER
assert HALTER_X1 - HALTER_X0 <= DRUCKER and FUSS_HINTEN - FUSS_VORN <= DRUCKER
assert SOCKEL_ZM + PLATTE_OBEN - TISCH_Z <= DRUCKER
assert TS_SCHRAUBE_Z - TS_HUB - 4 > TISCH_Z + FUSS_T + TS_LUFT + 10 and TS_SCHRAUBE_Z + 10 < TS_TRENN_Z
assert PL_X0 + PL_B < S - WAND and PL_Z0 > BODEN + SAEULE_D and PL_Z0 + PL_H < H - DECKE - SAEULE_D
assert HALTER_X0 > DC_X + DC_LOCH, "Tischständer stört den DC-Stecker"
assert SICH_Z - SICH_MUTTER / 2 > PL_Z0 + PL_H and SICH_Z + SICH_MUTTER / 2 < H - DECKE - SAEULE_D, "Sicherungshalter"
assert RTC_Z - RTC_H / 2 - RTC_SPIEL - RTC_OESE_D > PL_Z0 + PL_H and RTC_Z + RTC_H / 2 + RTC_SPIEL + RTC_WAND < H - DECKE, "Uhrmodul"
assert RTC_X + RTC_B / 2 + RTC_SPIEL + RTC_WAND < S - WAND - SAEULE_D, "Uhrmodul an der Ecksäule"
assert ANT_X + ANT_T + ANT_LANG < S - WAND - SAEULE_D, "Antenne stößt an die Ecksäule"
assert max(ANT_OBEN, ANT_Z + ANT_D / 2) < PL_Z0 and ANT_Z - ANT_D / 2 > BODEN, "Antenne stößt an Platine oder Boden"
assert TRENN_Y + FUGE < SEITE_Y - SICH_MUTTER / 2 and SEITE_Y + SICH_MUTTER / 2 < T - WAND, "Sicherungshalter Tiefe"

cmds = []
n_sk = 0


def c(command, **params):
    cmds.append({"command": command, "params": params})


def skizze(plane, offset):
    global n_sk
    n_sk += 1
    s = f"s{n_sk}"
    c("sketch.create", name=s, plane=plane, offset=offset)
    return s


def rund_rechteck_xz(x0, x1, z0, z1, rr):
    c("sketch.rectangle.rounded", p0=[x0, -z1], p1=[x1, -z0], radius=rr)    # XZ: Skizzen-y = -Z


def platte(y, tiefe, x0, x1, z0, z1, rr, op, koerper, richtung=None, taper=None):
    s = skizze("XZ", y)
    rund_rechteck_xz(x0, x1, z0, z1, rr)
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


def profil_z(punkte_xy, z0, laenge, op, koerper):
    """Profil in der x-y-Ebene bei Höhe z0, nach oben extrudiert."""
    s = skizze("XY", z0)
    pts = [[round(x, 4), round(y, 4)] for x, y in punkte_xy]
    c("sketch.line", points=pts + [pts[0]])
    c("sketch.finish")
    c("solid.extrude", sketch=s, distance=round(laenge, 3), operation=op, targets=[koerper])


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


def kegel(d, d_oben, h, basis, achse, op, ziel):
    c("solid.cone", diameter=d, top_diameter=d_oben, height=h, base=[round(v, 3) for v in basis], axis=achse,
      operation=op, targets=[ziel])


HINTEN_RICHTUNG = [0, 1, 0]
VORN_RICHTUNG = [0, -1, 0]
G = "Gehaeuse"

# ================================================================ Gehäuse (noch ganz)
platte(EINZUG, T - EINZUG, 0, B, 0, H, ECKE_R, "new", G)
platte(0, EINZUG + 1, 0, B, 0, STUFE_Z, ECKE_R, "join", G)
c("solid.fillet", body=G, edges=[[B / 2, 0, 0], [B / 2, 0, STUFE_Z], [B / 2, EINZUG, H]], radius=FRONT_R)
c("solid.fillet", body=G, edges=[[B / 2, T, 0]], radius=HINTEN_R)

# Innenraum: zwei Kammern, dazwischen der Mittelflansch (2 x WAND)
for xi0, xi1 in ((WAND, S - WAND), (S + WAND, B - WAND)):
    box(xi0, xi1, FRONT, T - WAND, BODEN, STUFE_Z - REGAL, "cut", G)
    box(xi0, xi1, EINZUG + LEISTE, T - WAND, BODEN, H - DECKE, "cut", G)
box(S - WAND - 1, S + WAND + 1, DURCHGANG_Y0, T - 10.0, 14.0, H - DECKE - 12.0, "cut", G)      # Kabeldurchgang
for fy, fz in FLANSCH_LOECHER:
    zyl(M3_DURCH, 2 * WAND + 2, [S - WAND - 1, fy, fz], "X", "cut", G)

# Ecksäulen: hinten (Rückteil) bis zur Rückwand, vorn 20 mm ins Frontteil
for sx, sz in SAEULEN:
    y0 = (FRONT if sz < H / 2 else EINZUG + LEISTE) - 0.5   # unten bis in die Frontplatte, oben bis in die Bedienleiste
    zyl(SAEULE_D, T - WAND - y0 + 0.5, [sx, y0, sz], "Y", "join", G)

# Laschen über die Trennung (y = EINZUG): vorderer Teil mit Einschmelzmutter gehört zur
# Frontplatte, hinterer Teil mit Durchgangsloch zum Mittelteil, Schraube von hinten
for lx, lz in LASCHEN:
    zu = lz - LASCHE_B / 2 - (0.5 if lz < H / 2 else 0)      # Lasche taucht in Boden bzw. Regal ein
    zo = lz + LASCHE_B / 2 + (0 if lz < H / 2 else 0.5)
    box(lx - LASCHE_B / 2, lx + LASCHE_B / 2, FRONT - 0.5, EINZUG + LASCHE_T, zu, zo, "join", G)
    zyl(M3_DURCH, LASCHE_T + 1, [lx, EINZUG - 0.01, lz], "Y", "cut", G)
    zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [lx, EINZUG - MUTTER_LOCH_T, lz], "Y", "cut", G)

# Schattenfugen: rundum (liegt ganz im Rückteil, direkt an der Trennung)
s = skizze("XZ", TRENN_Y)
rund_rechteck_xz(-1, B + 1, -1, H + 1, ECKE_R + 1)
rund_rechteck_xz(FUGE, B - FUGE, FUGE, H - FUGE, ECKE_R - FUGE)
c("sketch.finish")
c("solid.extrude", sketch=s, distance=FUGE, operation="cut", targets=[G])
for y0, y1, z0, z1 in ((-1, FUGE, 0, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1),
                       (-1, T + 1, -1, FUGE), (-1, T + 1, H - FUGE, H + 1), (T - FUGE, T + 1, 0, H)):
    box(S - FUGE / 2, S + FUGE / 2, y0, y1, z0, z1, "cut", G)
for fx in ((PUMPEN_X[0] + PUMPEN_X[1]) / 2, (PUMPEN_X[2] + PUMPEN_X[3]) / 2):
    for y0, y1, z0, z1 in ((-1, FUGE, -1, STUFE_Z), (EINZUG - 1, EINZUG + FUGE, STUFE_Z, H + 1)):
        box(fx - FUGE / 2, fx + FUGE / 2, y0, y1, z0, z1, "cut", G)

# Pumpen: Bund, 4 x M3, Kanal-LED (Tasche von innen, vorn 0,2 mm Wand)
for px in PUMPEN_X:
    zyl(BUND, FRONT + 2, [px, -1, ACHSE_Z], "Y", "cut", G)
    for dx in (-LOCHBILD / 2, LOCHBILD / 2):
        for dz in (-LOCHBILD / 2, LOCHBILD / 2):
            zyl(3.4, FRONT + 2, [px + dx, -1, ACHSE_Z + dz], "Y", "cut", G)
    zyl(LED_PLATINE, 3.5, [px, FRONT - 3.5, LED_Z], "Y", "cut", G)
    zyl(LED_FENSTER, FRONT - 3.5 - LED_HAUT + 0.01, [px, LED_HAUT, LED_Z], "Y", "cut", G)   # Lichtkanal bis 0,2 mm vor die Front

# OLED: Tasche von innen, Fenster mit 45°-Fase
yl = EINZUG + LEISTE
box(OLED_X - OLED_B / 2, OLED_X + OLED_B / 2, yl - 2.0, yl + 1, BEDIEN_Z - OLED_H / 2, BEDIEN_Z + OLED_H / 2, "cut", G)
fb, fh = OLED_FENSTER
fz = BEDIEN_Z + OLED_VERSATZ
box(OLED_X - fb / 2, OLED_X + fb / 2, EINZUG - 1, yl, fz - fh / 2, fz + fh / 2, "cut", G)
platte(EINZUG + 1.5, 1.51, OLED_X - fb / 2, OLED_X + fb / 2, fz - fh / 2, fz + fh / 2, 1.0, "cut", G,
       richtung="negative", taper=45)
zyl(NOTAUS_LOCH, LEISTE + 2, [NOTAUS_X, EINZUG - 1, BEDIEN_Z], "Y", "cut", G)
zyl(DC_RILLE_D[1], DC_RILLE_T, [DC_X, DC_Y, 0], "Z", "cut", G)               # Tropfrille: Ring ausschneiden, Mitte wieder füllen
zyl(DC_RILLE_D[0], DC_RILLE_T + 0.5, [DC_X, DC_Y, 0], "Z", "join", G)
zyl(DC_LOCH, BODEN + 2, [DC_X, DC_Y, -1], "Z", "cut", G)
ANT_Y = SEITE_Y
box(ANT_X, ANT_X + ANT_T, ANT_Y - 7.0, T - WAND + 0.5, BODEN - 0.5, ANT_OBEN, "join", G)     # Gabel
box(ANT_X - 1, ANT_X + ANT_T + 1, ANT_Y - 8.0, ANT_Y, ANT_Z - SMA_SCHLITZ / 2, ANT_Z + SMA_SCHLITZ / 2, "cut", G)
zyl(SMA_SCHLITZ, ANT_T + 2, [ANT_X - 1, ANT_Y, ANT_Z], "X", "cut", G)
zyl(SICH_LOCH, WAND + 2, [-1, SEITE_Y, SICH_Z], "X", "cut", G)               # Sicherungshalter von außen, Mutter innen
s = skizze("YZ", -1)                                                        # YZ: Skizzen-x = +Y, Skizzen-y = +Z
c("sketch.line", points=[[TROPF_Y, -1], [TROPF_Y, TROPF_T], [TROPF_Y + 1, TROPF_T], [TROPF_Y + 4, -1], [TROPF_Y, -1]])
c("sketch.finish")
c("solid.extrude", sketch=s, distance=B + 2, operation="cut", targets=[G])                             # Dünger tropft hier ab, statt nach hinten zu laufen
for wx in (-1, B - WAND - 1):                                               # Lüftung seitlich
    for sy in (30, 38, 46, 54, 66, 72):
        for z0, z1 in SCHLITZ_Z:
            box(wx, wx + WAND + 2, sy, sy + 3, z0, z1, "cut", G)

# Abstandshalter der Platine an der Rückwand
for lx, lz in PL_LOECHER:
    zyl(7.0, PL_ABST, [lx, T - WAND - PL_ABST, lz], "Y", "join", G)
    zyl(2.5, PL_ABST - 0.5, [lx, T - WAND - PL_ABST - 0.01, lz], "Y", "cut", G)

# Halter für das Uhrmodul
y_auf = T - WAND - RTC_ABST                                                 # Auflage der Modulplatine
for sx in (-1, 1):
    for sz in (-1, 1):
        ex, ez = RTC_X + sx * (RTC_B / 2 + RTC_SPIEL), RTC_Z + sz * (RTC_H / 2 + RTC_SPIEL)
        ax0, ax1 = sorted((ex - sx * RTC_POSTEN, ex + sx * RTC_WAND))
        az0, az1 = sorted((ez - sz * RTC_POSTEN, ez + sz * RTC_WAND))
        box(ax0, ax1, y_auf - RTC_RAND, T - WAND + 0.5, az0, az1, "join", G)
box(RTC_X - RTC_B / 2 - RTC_SPIEL, RTC_X + RTC_B / 2 + RTC_SPIEL, y_auf - RTC_RAND - 1, y_auf,
    RTC_Z - RTC_H / 2 - RTC_SPIEL, RTC_Z + RTC_H / 2 + RTC_SPIEL, "cut", G)
for sz in (-1, 1):
    ez = RTC_Z + sz * (RTC_H / 2 + RTC_SPIEL)
    az0, az1 = sorted((ez, ez + sz * RTC_OESE_D))
    box(RTC_X - RTC_OESE_B / 2, RTC_X + RTC_OESE_B / 2, T - WAND - 5.0, T - WAND + 0.5, az0, az1, "join", G)
    box(RTC_X - 2.5, RTC_X + 2.5, T - WAND - 3.0, T - WAND, az0 - 0.1, az1 + 0.1, "cut", G)

# Sockel mit Schwalbenschwanz-Nut (unten offen, oben Anschlag), Mulden für die Rastbuckel
nb, nt = NUT_B / 2, NUT_B / 2 + NUT_T * SCHWALBE
for sxm in SOCKEL_X:
    platte(T - 0.5, SOCKEL_T + 0.5, sxm - SOCKEL_B / 2, sxm + SOCKEL_B / 2,
           SOCKEL_ZM - SOCKEL_H / 2, SOCKEL_ZM + SOCKEL_H / 2, 3.0, "join", G)
    profil_z([(sxm - nb, YS + 0.1), (sxm + nb, YS + 0.1), (sxm + nt, YS - NUT_T), (sxm - nt, YS - NUT_T)],
             SOCKEL_ZM - SOCKEL_H / 2 - 1, SOCKEL_H / 2 + NUT_OBEN + 1, "cut", G)
    for sx in (-1, 1):
        kegel(MULDE_D, MULDE_D / 2, MULDE_T, [sxm + sx * RAST_X, YS, SOCKEL_ZM + RAST_Y], VORN_RICHTUNG, "cut", G)
    for dx, dz in SOCKEL_SCHRAUBEN:                                         # Durchgang Rückwand, Mutter im Sockel
        zyl(M3_DURCH, WAND + 1.02, [sxm + dx, T - WAND - 1, SOCKEL_ZM + dz], "Y", "cut", G)
        zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [sxm + dx, T - 0.01, SOCKEL_ZM + dz], "Y", "cut", G)

# Schrauben von hinten: Kopf versenkt, Durchgang, Einschmelzmutter im Frontteil
kopf_tief = T - (TRENN_Y + (SCHRAUBE_L - (MUTTER_LOCH_T - 1.5)))           # Kopf so tief, dass 4 mm in der Mutter stecken
for sx, sz in SAEULEN:
    zyl(KOPF_D, kopf_tief + 1, [sx, T - kopf_tief, sz], "Y", "cut", G)
    zyl(M3_DURCH, T - TRENN_Y + 1, [sx, TRENN_Y - 0.5, sz], "Y", "cut", G)
    zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [sx, TRENN_Y - MUTTER_LOCH_T, sz], "Y", "cut", G)

# ---- Teilen: Front/Rück an der Fuge, dann links/rechts
c("solid.split_body", body=G, plane={"origin": [0, TRENN_Y, 0], "normal": [0, 1, 0]})
c("body.rename", body=G, name="Rueckteil")
c("body.rename", body=f"{G} (1)", name="Frontteil")
c("solid.split_body", body="Frontteil", plane={"origin": [0, EINZUG, 0], "normal": [0, 1, 0]})   # bündig mit der Bedienleiste
c("body.rename", body="Frontteil", name="Mittelteil")
c("body.rename", body="Frontteil (1)", name="Frontplatte")
for k in ("Frontplatte", "Mittelteil", "Rueckteil"):
    c("solid.split_body", body=k, plane={"origin": [S, 0, 0], "normal": [1, 0, 0]})
    c("body.rename", body=k, name=f"Pumpe {k} rechts")
    c("body.rename", body=f"{k} (1)", name=f"Pumpe {k} links")
for seite in ("links", "rechts"):                                          # Sockel hinter der Rückwand abtrennen
    c("solid.split_body", body=f"Pumpe Rueckteil {seite}", plane={"origin": [0, T, 0], "normal": [0, 1, 0]})
    c("body.rename", body=f"Pumpe Rueckteil {seite}", name=f"Pumpe Sockel {seite}")
    c("body.rename", body=f"Pumpe Rueckteil {seite} (1)", name=f"Pumpe Rueckteil {seite}")


# ================================================================ Halter
def schienen(koerper):
    """Zwei Schienen mit Rastbuckeln an der Vorderseite (y = YS) eines Halters."""
    k_nut = NUT_T * SCHWALBE / (NUT_T + 0.1)
    sb = NUT_B / 2 - 0.4 * k_nut - SCHIENE_SPIEL
    st = NUT_B / 2 + (0.1 + SCHIENE_T) * k_nut - SCHIENE_SPIEL
    unten = SOCKEL_ZM - SOCKEL_H / 2
    for sxm in SOCKEL_X:
        profil_z([(sxm - sb, YS + 0.5), (sxm + sb, YS + 0.5), (sxm + st, YS - SCHIENE_T), (sxm - st, YS - SCHIENE_T)],
                 unten, SOCKEL_ZM + NUT_OBEN - SCHIENE_SPIEL - unten, "join", koerper)
        for sx in (-1, 1):
            kegel(RAST_D, RAST_D / 2, RAST_H, [sxm + sx * RAST_X, YS, SOCKEL_ZM + RAST_Y], VORN_RICHTUNG, "join",
                  koerper)


# ---- Wandhalter
W = "Pumpe Wandhalter"
platte(YS, PLATTE_MIN, HALTER_X0, HALTER_X1, SOCKEL_ZM + PLATTE_UNTEN, SOCKEL_ZM + PLATTE_OBEN, 4.0, "new", W)
schienen(W)
for wx, wz in WANDSCHRAUBEN:
    zyl(WANDSCHRAUBE_D, PLATTE_MIN + 2, [wx, YS - 1, wz], "Y", "cut", W)
    kegel(WANDSCHRAUBE_SENK, WANDSCHRAUBE_D, (WANDSCHRAUBE_SENK - WANDSCHRAUBE_D) / 2, [wx, YS, wz],
          HINTEN_RICHTUNG, "cut", W)

# ---- Tischständer, höhenverstellbar: Unterteil (Fuß, Rippen, Platte bis TS_TRENN_Z, seitliche
# Leisten) und Schiebeteil (Schienen, 2 Langlöcher). Das Schiebeteil läuft vor dem Unterteil
# zwischen den Leisten (1 mm Fuge wie die Schattenfugen am Gehäuse) und wird mit 2 Rändel-
# schrauben M4 in Einschmelzmuttern M4 geklemmt, stufenlos 0 bis TS_HUB.
TS = "Pumpe Tischstaender Unterteil"
SCH = "Pumpe Tischstaender Schiebeteil"
z_fuss = TISCH_Z + FUSS_T                                   # Oberkante Fußplatte
yu = YS + PLATTE_MIN                                        # Vorderseite Unterteil-Platte
platte(yu, PLATTE_MIN, HALTER_X0, HALTER_X1, z_fuss - 1, TS_TRENN_Z, 4.0, "new", TS)
for lx0, lx1 in ((HALTER_X0, HALTER_X0 + TS_LEISTE), (HALTER_X1 - TS_LEISTE, HALTER_X1)):
    platte(YS, PLATTE_MIN + 0.5, lx0, lx1, z_fuss - 1, TS_TRENN_Z, 2.0, "join", TS)
s = skizze("XY", TISCH_Z)                                   # Fußplatte, obere Kante R2 wie beim Display
c("sketch.rectangle.rounded", p0=[HALTER_X0, FUSS_VORN], p1=[HALTER_X1, FUSS_HINTEN], radius=FUSS_R)
c("sketch.finish")
c("solid.extrude", sketch=s, distance=FUSS_T, operation="new", body_name="Fuss")
c("solid.fillet", body="Fuss", edges=[[S, FUSS_VORN, z_fuss]], radius=FUSS_KANTE_R)
c("solid.combine", target=TS, tools=["Fuss"], operation="join")
for rx in RIPPE_X:                                          # Stege: hinten hohl geschwungen, Kante R4
    s = skizze("YZ", rx)                   # YZ: Skizzen-x = +Y, Skizzen-y = +Z
    y0, z0 = yu + PLATTE_MIN - 1, z_fuss - 0.5
    pa, pb, pd = (y0, z0 + RIPPE_HOCH), (y0, z0), (y0 + RIPPE_TIEF, z0)
    q = (y0 + 0.12 * RIPPE_TIEF, z0 + 0.18 * RIPPE_HOCH)
    kurve = []
    for i in range(9):
        t = i / 8
        kurve.append([round((1 - t) ** 2 * pd[k] + 2 * (1 - t) * t * q[k] + t * t * pa[k], 3) for k in (0, 1)])
    c("sketch.line", points=[list(pa), list(pb), list(pd)])
    c("sketch.spline.fit_point", points=kurve)
    c("sketch.finish")
    c("solid.extrude", sketch=s, distance=RIPPE_D, direction="symmetric", operation="new", body_name="Steg")
    m = kurve[4]
    c("solid.fillet", body="Steg", edges=[[rx - RIPPE_D / 2, m[0], m[1]], [rx + RIPPE_D / 2, m[0], m[1]]], radius=STEG_KANTE_R)
    c("solid.combine", target=TS, tools=["Steg"], operation="join")
for gx in (HALTER_X0 + 15, HALTER_X1 - 15):
    for gy in (FUSS_VORN + 15, FUSS_HINTEN - 15):
        zyl(GUMMIFUSS_D, GUMMIFUSS_T, [gx, gy, TISCH_Z - 0.01], "Z", "cut", TS)
for kx in TS_SCHRAUBE_X:                                    # Dom hinten, Einschmelzmutter M4 von vorn
    zyl(TS_DOM_D, TS_MUTTER_T - PLATTE_MIN + 2, [kx, yu + PLATTE_MIN - 0.5, TS_SCHRAUBE_Z], "Y", "join", TS)
    zyl(TS_MUTTER_LOCH, TS_MUTTER_T, [kx, yu - 0.01, TS_SCHRAUBE_Z], "Y", "cut", TS)

sx0, sx1 = HALTER_X0 + TS_LEISTE + FUGE, HALTER_X1 - TS_LEISTE - FUGE
platte(YS, PLATTE_MIN, sx0, sx1, z_fuss + TS_LUFT, SOCKEL_ZM + PLATTE_OBEN, 4.0, "new", SCH)
schienen(SCH)
for kx in TS_SCHRAUBE_X:                                    # Langloch: unten = ganz oben, oben = ganz unten
    zo, zu = TS_SCHRAUBE_Z + 2, TS_SCHRAUBE_Z - TS_HUB - 2
    box(kx - TS_LANGLOCH / 2, kx + TS_LANGLOCH / 2, YS - 1, YS + PLATTE_MIN + 1, zu, zo, "cut", SCH)
    for zz in (zu, zo):
        zyl(TS_LANGLOCH, PLATTE_MIN + 2, [kx, YS - 1, zz], "Y", "cut", SCH)

# ================================================================ Referenzkörper (nicht exportiert)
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
zyl(SICH_MUTTER, 3.0, [WAND, SEITE_Y, SICH_Z], "X", "new", name="Referenz Sicherung Mutter")
zyl(12.0, SICH_INNEN - 3.0, [WAND + 3.0, SEITE_Y, SICH_Z], "X", "new", name="Referenz Sicherung")
zyl(SICH_KRAGEN, 11.0, [-11.0, SEITE_Y, SICH_Z], "X", "new", name="Referenz Sicherung Kappe")
box(RTC_X - RTC_B / 2, RTC_X + RTC_B / 2, y_auf - 1.6, y_auf, RTC_Z - RTC_H / 2, RTC_Z + RTC_H / 2, "new",
    name="Referenz Uhrmodul")
zyl(20.0, 6.5, [RTC_X + 4, y_auf, RTC_Z], "Y", "new", name="Referenz Uhr Batterie")
box(RTC_X - RTC_B / 2 - 22, RTC_X - RTC_B / 2, y_auf - 4.6, y_auf - 1.6, RTC_Z - 7.6, RTC_Z + 7.6, "new",
    name="Referenz Uhr Stecker")
zyl(8.0, 12.0, [ANT_X - 12.0, ANT_Y, ANT_Z], "X", "new", name="Referenz Antennenkabel")
zyl(ANT_D, ANT_LANG, [ANT_X + ANT_T, ANT_Y, ANT_Z], "X", "new", name="Referenz Antenne")
zyl(11.0, 40.0, [DC_X, DC_Y, 0], [0, 0, -1], "new", name="Referenz DC-Stecker")

# ================================================================ Export
STL.mkdir(exist_ok=True)
TEILE = {"Pumpe Frontplatte links": "pumpe2-frontplatte-links.stl", "Pumpe Frontplatte rechts": "pumpe2-frontplatte-rechts.stl",
         "Pumpe Mittelteil links": "pumpe2-mittelteil-links.stl", "Pumpe Mittelteil rechts": "pumpe2-mittelteil-rechts.stl",
         "Pumpe Sockel links": "pumpe2-sockel-links.stl", "Pumpe Sockel rechts": "pumpe2-sockel-rechts.stl",
         "Pumpe Rueckteil links": "pumpe2-rueckteil-links.stl", "Pumpe Rueckteil rechts": "pumpe2-rueckteil-rechts.stl",
         W: "pumpe2-wandhalter.stl", TS: "pumpe2-tischstaender-unterteil.stl",
         SCH: "pumpe2-tischstaender-schiebeteil.stl"}
for name, datei in TEILE.items():
    c("file.export_stl", path=str(STL / datei), bodies=[name], quality="fine")

(HIER / "dosierpumpe_gehaeuse.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle, {B:.0f} x {H:.0f} x {T:.0f} mm, Sockel bei z = {SOCKEL_ZM:.0f}, "
      f"Halter {HALTER_X1 - HALTER_X0:.0f} mm breit, Schraubenkopf {kopf_tief:.1f} mm tief")
