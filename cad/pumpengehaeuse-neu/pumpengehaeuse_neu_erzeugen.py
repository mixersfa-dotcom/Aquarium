"""Pumpengehäuse neu: glatter Körper mit abnehmbaren Magnethauben (Alternative zu pumpe2, freigegeben 2026-12-29).

Ein rundum verrundeter Quader, vorn bündig:
  Haube         2 Stück (je 2 Pumpen), mit Magneten 8 x 3 gehalten. Runde Sichtfenster
                auf die Pumpenrotoren, Lichtstreifen je Kanal hinter 0,4-mm-Haut, unten
                Ausschnitte für die Schläuche. Druck: Front aufs Bett.
  Bedienleiste  dunkel, bündig mit den Hauben: OLED links, Not-Aus rechts (steht 12 mm vor).
                Heller OLED-Rahmen als eigenes Teil, bündig eingeklebt.
                Von innen verschraubt. Druck: Front aufs Bett.
  Frontplatte   dunkel, trägt Pumpen, Motoren, Kanal-LEDs. Druck: Front aufs Bett.
  Mittelteil    Ring, unten DC-Buchse und Sicherungshalter (Kappe nach unten). Druck: Vorderkante aufs Bett.
  Rückteil      Platine 150 x 100 (142 x 92), Uhrmodul, Antenne innen.
  Sockel        wie bisher: Wandhalter und Tischständer von cad/dosierpumpe_gehaeuse passen weiter.

Aufruf (aus dem Projektordner):
    python cad/pumpengehaeuse-neu/pumpengehaeuse_neu_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/pumpengehaeuse-neu/pumpengehaeuse_neu.json --save cad/pumpengehaeuse-neu/pumpengehaeuse_neu.sc

Koordinaten: x = Breite (0 = links), y = Tiefe (0 = Pumpenebene, -y nach vorn), z = Höhe.
"""

import json
import math
from pathlib import Path

HIER = Path(__file__).resolve().parent

# ------------------------------------------------------------- Pumpe C90A + NEMA 17 flach
KOPF, KOPF_T, ROTOR_D, VERRIEGELUNG = 57.0, 23.0, 44.0, 6.0
NEMA, MOTOR_T, LOCHBILD, BUND = 42.3, 23.0, 31.0, 23.0
DECKEL_AUF = 24.0                        # geöffneter Pumpendeckel über dem Kopf

# ------------------------------------------------------------- Außenform
TEILUNG, RAND = 85.0, 20.0               # 28 mm zwischen den Köpfen
B = 2 * RAND + KOPF + 3 * TEILUNG        # 352
S, H, T = B / 2, 158.0, 78.0
VORN = -32.0                             # Vorderfläche von Hauben und Bedienleiste
ECKE_R, KANTE_R, FUGE = 14.0, 4.0, 1.0
KOPF_UNTEN = 38.0
KOPF_OBEN, ACHSE_Z = KOPF_UNTEN + KOPF, KOPF_UNTEN + KOPF / 2
PUMPEN_X = [RAND + KOPF / 2 + i * TEILUNG for i in range(4)]
LEISTE_Z = 122.0                         # Oberkante Hauben/Frontplatte, darüber die Bedienleiste
PLATTE_Y = 15.0                          # Frontplatte y 0..15
TRENN_Y = T - 25.0                       # 53: Mittelteil/Rückteil

# ------------------------------------------------------------- Wände
FRONT, WAND, HAUBE_W, HAUBE_F, LEISTE_F, LEISTE_W = 6.5, 3.0, 2.4, 2.6, 4.0, 2.5

# ------------------------------------------------------------- Bedienung, Licht, Anschlüsse
BEDIEN_Z = (LEISTE_Z + FUGE + H) / 2     # 140,5
OLED_X, NOTAUS_X = PUMPEN_X[0], PUMPEN_X[3]
OLED_B, OLED_H, OLED_FENSTER, OLED_VERSATZ = 29.2, 28.5, (25.0, 14.0), 2.0
NOTAUS_LOCH = 16.3
RAHMEN_B, RAHMEN_H, RAHMEN_SPIEL = 31.0, 20.0, 0.15   # OLED-Rahmen, 2 mm dick, Modul liegt dahinter an
FENSTER_D = 50.0                         # Sichtfenster vor dem Rotor
LED_Z, LED_PLATINE, LED_FENSTER = KOPF_OBEN + 12.0, 10.6, 5.0
LICHT_B, LICHT_H, LICHT_HAUT = 36.0, 4.0, 0.4
DC_LOCH, DC_X, DC_Y = 12.0, 25.0, 42.0
SEITE_Y = T - 13.5
SICH_LOCH, SICH_KRAGEN, SICH_INNEN, SICH_MUTTER, SICH_X = 12.3, 15.4, 22.0, 17.0, 44.0   # neben der DC-Buchse
TROPF = (15.5, 53.5, 32.0, 52.0, 1.5)    # Tropfrille um beide Öffnungen: x0, x1, y0, y1, Breite (1 mm tief)
SMA_SCHLITZ, ANT_X, ANT_Z, ANT_OBEN, ANT_T, ANT_LANG, ANT_D = 6.5, 34.0, 13.5, 22.5, 3.5, 120.0, 13.0
MAGNET_D, MAGNET_T, MAGNET_POST = 8.2, 3.1, 12.0
MAGNET_POS = [(x, z) for x in (12.0, S - 12.0, S + 12.0, B - 12.0) for z in (12.0, 111.0)]

# ------------------------------------------------------------- Platine, Uhrmodul (wie bisher)
PL_B, PL_H, PL_D, PL_ABST, PL_Z0, PL_X0 = 150.0, 100.0, 1.6, 8.0, 25.5, 17.5
PL_LOECHER = [(PL_X0 + dx, PL_Z0 + dz) for dx in (4.0, PL_B - 4.0) for dz in (4.0, PL_H - 4.0)]
PL_Y = T - WAND - PL_ABST - PL_D
RTC_B, RTC_H, RTC_SPIEL, RTC_X, RTC_Z, RTC_ABST = 38.0, 22.0, 0.3, 138.0, 140.5, 10.0
RTC_POSTEN, RTC_WAND, RTC_RAND, RTC_OESE_B, RTC_OESE_D = 3.0, 1.6, 2.5, 10.0, 2.4

# ------------------------------------------------------------- Verschraubung
SAEULE_D, MUTTER_LOCH_D, MUTTER_LOCH_T, M3_DURCH, KOPF_D, SCHRAUBE_L = 9.0, 4.2, 5.5, 3.4, 6.2, 10.0
r = 5.8                                  # Säulenmitte ab Innenwand: taucht in die runde Ecke ein
SAEULEN = [(x, z) for x in (WAND + r, S - WAND - r, S + WAND + r, B - WAND - r) for z in (WAND + r, H - WAND - r)]
LASCHE_T, LASCHE_B = 6.0, 9.0
hb = LASCHE_B / 2
LASCHEN = ([(x, z) for x in (19.0, S - 19.0, S + 19.0, B - 19.0) for z in (WAND + hb, LEISTE_Z - WAND - hb)]          # Frontplatte
           + [(x, H - WAND - hb) for x in (24.0, S - 24.0, S + 24.0, B - 24.0)]                                      # Bedienleiste oben
           + [(x, 131.0) for x in (WAND + hb, S - WAND - hb, S + WAND + hb, B - WAND - hb)])                          # Bedienleiste seitlich
FLANSCH_LOECHER = [(-8.0, 140.0), (10.75, 40.0), (10.75, 100.0), (20.5, 40.0), (20.5, 100.0), (T - 6.5, 40.0), (T - 6.5, 110.0)]
DURCHGANG_Y0 = 26.0

# ------------------------------------------------------------- Schnellaufnahme (wie Display)
SOCKEL_B, SOCKEL_H, SOCKEL_T, NUT_B, NUT_T, NUT_OBEN = 60.0, 56.0, 6.0, 30.0, 5.0, 22.0
SCHWALBE = math.tan(math.radians(30))
RAST_X, RAST_Y, MULDE_D, MULDE_T = 24.0, -22.0, 3.6, 0.6
SOCKEL_X = [S / 2, S + S / 2]
SOCKEL_SCHRAUBEN = [(dx, dz) for dx in (-24.0, 24.0) for dz in (-8.0, 20.0)]
SOCKEL_ZM = H - 45.0
YS = T + SOCKEL_T

# ------------------------------------------------------------- Prüfungen
assert max(S, H, T - VORN) <= 256
assert LEISTE_Z >= KOPF_OBEN + DECKEL_AUF, "Pumpendeckel geht nicht auf"
assert -VORN - HAUBE_F >= KOPF_T + 3.0 + 2.0, "Haube stößt an den Pumpenkopf"
assert PL_Y - 30.0 >= FRONT + MOTOR_T + 5.0, "Bauteile stoßen an die Motoren"
assert SICH_X - DC_X >= (SICH_MUTTER + 15.0) / 2 + 2 and SICH_X + SICH_KRAGEN / 2 < SOCKEL_X[0] - 33.0, "Sicherungshalter: DC-Buchse oder Tischständer"
assert FRONT + MOTOR_T + 3 < DC_Y - SICH_MUTTER / 2 and DC_Y + SICH_MUTTER / 2 < TRENN_Y, "Sicherungshalter: Motor oder Trennung"
assert RTC_X + RTC_B / 2 + RTC_SPIEL + RTC_WAND < S - WAND - r - SAEULE_D / 2, "Uhrmodul an der Ecksäule"
assert ANT_X + ANT_T + ANT_LANG < S - WAND - r - SAEULE_D / 2 and ANT_OBEN < PL_Z0, "Antenne"
assert OLED_H / 2 < min(BEDIEN_Z - LEISTE_Z - FUGE - LEISTE_W, H - LEISTE_W - BEDIEN_Z), "OLED zu hoch"

cmds = []
n_sk = 0


def c(command, **params):
    cmds.append({"command": command, "params": params})


def skizze(plane, offset):
    global n_sk
    n_sk += 1
    c("sketch.create", name=f"s{n_sk}", plane=plane, offset=offset)
    return f"s{n_sk}"


def platte(y0, y1, x0, x1, z0, z1, rr, op, koerper):
    s = skizze("XZ", y0)
    c("sketch.rectangle.rounded", p0=[x0, -z1], p1=[x1, -z0], radius=rr)    # XZ: Skizzen-y = -Z
    c("sketch.finish")
    p = {"body_name": koerper} if op == "new" else {"targets": [koerper]}
    c("solid.extrude", sketch=s, distance=round(y1 - y0, 3), operation=op, **p)


def box(x0, x1, y0, y1, z0, z1, op, ziel=None, name=None):
    p = {"targets": [ziel]} if ziel else {"body_name": name}
    c("solid.box", length=round(x1 - x0, 3), width=round(y1 - y0, 3), height=round(z1 - z0, 3),
      corner=[round(x0, 3), round(y0, 3), round(z0, 3)], operation=op, **p)


def zyl(d, h, basis, achse, op, ziel=None, name=None):
    p = {"targets": [ziel]} if ziel else {"body_name": name}
    if achse != "Z":
        p["axis"] = achse
    c("solid.cylinder", diameter=d, height=round(h, 3), base=[round(v, 3) for v in basis], operation=op, **p)


def kegel(d, d_oben, h, basis, achse, op, ziel):
    c("solid.cone", diameter=d, top_diameter=d_oben, height=h, base=[round(v, 3) for v in basis], axis=achse,
      operation=op, targets=[ziel])


G = "Koerper"
HAELFTEN = ((0.0, S), (S, B))

# ================================================================ Körper, noch ganz
platte(VORN, T, 0, B, 0, H, ECKE_R, "new", G)
c("solid.fillet", body=G, edges=[[S, VORN, 0]], radius=KANTE_R)
c("solid.fillet", body=G, edges=[[S, T, 0]], radius=KANTE_R)

for x0, x1 in HAELFTEN:
    platte(VORN + HAUBE_F, 0, x0 + HAUBE_W, x1 - HAUBE_W, HAUBE_W, LEISTE_Z - HAUBE_W, 11.0, "cut", G)       # Haube
    platte(FRONT, PLATTE_Y, x0 + WAND, x1 - WAND, WAND, LEISTE_Z - WAND, 11.0, "cut", G)                     # Frontplatte
    platte(VORN + LEISTE_F, PLATTE_Y, x0 + LEISTE_W, x1 - LEISTE_W, LEISTE_Z + FUGE + LEISTE_W, H - LEISTE_W, 11.5, "cut", G)
    platte(PLATTE_Y, T - WAND, x0 + WAND, x1 - WAND, WAND, H - WAND, 11.0, "cut", G)                         # Mittel- und Rückteil
box(S - WAND - 1, S + WAND + 1, DURCHGANG_Y0, T - 10.0, 14.0, H - 15.0, "cut", G)                            # Kabeldurchgang
for fy, fz in FLANSCH_LOECHER:
    zyl(M3_DURCH, 2 * WAND + 2, [S - WAND - 1, fy, fz], "X", "cut", G)

for sx, sz in SAEULEN:
    y0 = FRONT - 0.5 if sz < H / 2 else PLATTE_Y
    zyl(SAEULE_D, T - WAND - y0 + 0.5, [sx, y0, sz], "Y", "join", G)
for lx, lz in LASCHEN:                                                      # über die Trennung y = 15, Schraube von hinten
    unten, oben, seite = lz < 20, lz > LEISTE_Z - 20 and lz != 131.0, lz == 131.0
    dx0 = 1.0 if seite and (lx < 20 or S < lx < S + 20) else 0
    dx1 = 1.0 if seite and not dx0 else 0
    y0 = FRONT - 0.5 if lz < LEISTE_Z else VORN + LEISTE_F - 0.5      # bis zur Front: keine Stützen
    box(lx - hb - dx0, lx + hb + dx1, y0, PLATTE_Y + LASCHE_T, lz - hb - (1.0 if unten else 0), lz + hb + (1.0 if oben else 0), "join", G)
    zyl(M3_DURCH, LASCHE_T + 1, [lx, PLATTE_Y - 0.01, lz], "Y", "cut", G)
    zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [lx, PLATTE_Y - MUTTER_LOCH_T, lz], "Y", "cut", G)

# Fugen: waagerecht unter der Bedienleiste, senkrecht in der Mitte, rundum am Rückteil
box(-1, B + 1, VORN - 1, PLATTE_Y - 3, LEISTE_Z, LEISTE_Z + FUGE, "cut", G)
for y0, y1, z0, z1 in ((VORN - 1, VORN + FUGE, -1, H + 1), (VORN - 1, T + 1, -1, FUGE), (VORN - 1, T + 1, H - FUGE, H + 1),
                       (T - FUGE, T + 1, -1, H + 1)):
    box(S - FUGE / 2, S + FUGE / 2, y0, y1, z0, z1, "cut", G)
s = skizze("XZ", TRENN_Y)
c("sketch.rectangle.rounded", p0=[-1, -H - 1], p1=[B + 1, 1], radius=ECKE_R + 1)
c("sketch.rectangle.rounded", p0=[FUGE, -H + FUGE], p1=[B - FUGE, -FUGE], radius=ECKE_R - FUGE)
c("sketch.finish")
c("solid.extrude", sketch=s, distance=FUGE, operation="cut", targets=[G])

# Je Pumpe: Bund, 4 x M3, LED-Tasche; in der Haube Sichtfenster, Lichtkanal, Schlauchausschnitt
for px in PUMPEN_X:
    zyl(BUND, FRONT + 1, [px, -0.5, ACHSE_Z], "Y", "cut", G)
    for dx in (-LOCHBILD / 2, LOCHBILD / 2):
        for dz in (-LOCHBILD / 2, LOCHBILD / 2):
            zyl(3.4, FRONT + 1, [px + dx, -0.5, ACHSE_Z + dz], "Y", "cut", G)
    zyl(LED_FENSTER, FRONT + 1, [px, -0.5, LED_Z], "Y", "cut", G)
    zyl(LED_PLATINE, 3.5, [px, FRONT - 3.5, LED_Z], "Y", "cut", G)
    zyl(FENSTER_D, HAUBE_F + 2, [px, VORN - 1, ACHSE_Z], "Y", "cut", G)
    kegel(FENSTER_D + 3.6, FENSTER_D, 1.8, [px, VORN - 0.01, ACHSE_Z], [0, 1, 0], "cut", G)
    lb, lh = LICHT_B / 2, LICHT_H / 2
    box(px - lb - 1.2, px + lb + 1.2, VORN + HAUBE_F - 0.5, -1.0, LED_Z - lh - 1.2, LED_Z + lh + 1.2, "join", G)
    box(px - lb, px + lb, VORN + LICHT_HAUT, -0.5, LED_Z - lh, LED_Z + lh, "cut", G)
    box(px - 21, px + 21, VORN + 12.0, 0, -1, HAUBE_W + 0.5, "cut", G)
for mx, mz in MAGNET_POS:
    zyl(MAGNET_POST, -VORN - HAUBE_F + 0.5, [mx, VORN + HAUBE_F - 0.5, mz], "Y", "join", G)

# Bedienleiste
yl = VORN + LEISTE_F
platte(VORN - 1, yl - 2.0, OLED_X - RAHMEN_B / 2, OLED_X + RAHMEN_B / 2, BEDIEN_Z + OLED_VERSATZ - RAHMEN_H / 2, BEDIEN_Z + OLED_VERSATZ + RAHMEN_H / 2, 2.0, "cut", G)
box(OLED_X - OLED_B / 2, OLED_X + OLED_B / 2, yl - 2.0, yl + 1, BEDIEN_Z - OLED_H / 2, BEDIEN_Z + OLED_H / 2, "cut", G)
fb, fh = OLED_FENSTER
fz = BEDIEN_Z + OLED_VERSATZ
zyl(NOTAUS_LOCH, LEISTE_F + 2, [NOTAUS_X, VORN - 1, BEDIEN_Z], "Y", "cut", G)

# Anschlüsse, Lüftung (unten und hinten oben, von vorn unsichtbar)
tx0, tx1, ty0, ty1, tb = TROPF
for a0, a1, b0, b1 in ((tx0, tx1, ty0, ty0 + tb), (tx0, tx1, ty1 - tb, ty1), (tx0, tx0 + tb, ty0, ty1), (tx1 - tb, tx1, ty0, ty1)):
    box(a0, a1, b0, b1, -1, 1.0, "cut", G)
zyl(DC_LOCH, WAND + 2, [DC_X, DC_Y, -1], "Z", "cut", G)
zyl(SICH_LOCH, WAND + 2, [SICH_X, DC_Y, -1], "Z", "cut", G)
for x in [57 + 9 * i for i in range(12)] + [S + 20 + 9 * i for i in range(15)]:
    box(x, x + 3, 24.0, 46.0, -1, WAND + 1, "cut", G)
for x in (24, 31, 38, 45, S + 17, S + 24, S + 31, S + 38, S + 45, B - 52, B - 45, B - 38, B - 31):
    box(x, x + 3, T - WAND - 1, T + 1, 128.0, 146.0, "cut", G)

# Rückteil: Antennengabel, Abstandshalter, Uhrmodul (wie dosierpumpe_gehaeuse_erzeugen.py)
box(ANT_X, ANT_X + ANT_T, SEITE_Y - 7.0, T - WAND + 0.5, WAND - 0.5, ANT_OBEN, "join", G)
box(ANT_X - 1, ANT_X + ANT_T + 1, SEITE_Y - 8.0, SEITE_Y, ANT_Z - SMA_SCHLITZ / 2, ANT_Z + SMA_SCHLITZ / 2, "cut", G)
zyl(SMA_SCHLITZ, ANT_T + 2, [ANT_X - 1, SEITE_Y, ANT_Z], "X", "cut", G)
for lx, lz in PL_LOECHER:
    zyl(7.0, PL_ABST + 0.5, [lx, T - WAND - PL_ABST, lz], "Y", "join", G)
    zyl(2.5, PL_ABST - 0.5, [lx, T - WAND - PL_ABST - 0.01, lz], "Y", "cut", G)
y_auf = T - WAND - RTC_ABST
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

# Sockel mit Schwalbenschwanz-Nut
nb, nt = NUT_B / 2, NUT_B / 2 + NUT_T * SCHWALBE
for xm in SOCKEL_X:
    platte(T - 0.5, YS, xm - SOCKEL_B / 2, xm + SOCKEL_B / 2, SOCKEL_ZM - SOCKEL_H / 2, SOCKEL_ZM + SOCKEL_H / 2, 3.0, "join", G)
    s = skizze("XY", SOCKEL_ZM - SOCKEL_H / 2 - 1)
    pts = [[xm - nb, YS + 0.1], [xm + nb, YS + 0.1], [round(xm + nt, 4), YS - NUT_T], [round(xm - nt, 4), YS - NUT_T]]
    c("sketch.line", points=pts + [pts[0]])
    c("sketch.finish")
    c("solid.extrude", sketch=s, distance=SOCKEL_H / 2 + NUT_OBEN + 1, operation="cut", targets=[G])
    for sx in (-1, 1):
        kegel(MULDE_D, MULDE_D / 2, MULDE_T, [xm + sx * RAST_X, YS, SOCKEL_ZM + RAST_Y], [0, -1, 0], "cut", G)
    for dx, dz in SOCKEL_SCHRAUBEN:
        zyl(M3_DURCH, WAND + 1.02, [xm + dx, T - WAND - 1, SOCKEL_ZM + dz], "Y", "cut", G)
        zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [xm + dx, T - 0.01, SOCKEL_ZM + dz], "Y", "cut", G)

# Schrauben von hinten
kopf_tief = T - (TRENN_Y + SCHRAUBE_L - (MUTTER_LOCH_T - 1.5))
for sx, sz in SAEULEN:
    zyl(KOPF_D, kopf_tief + 1, [sx, T - kopf_tief, sz], "Y", "cut", G)
    zyl(M3_DURCH, T - TRENN_Y + 1, [sx, TRENN_Y - 0.5, sz], "Y", "cut", G)
    zyl(MUTTER_LOCH_D, MUTTER_LOCH_T, [sx, TRENN_Y - MUTTER_LOCH_T, sz], "Y", "cut", G)


# ================================================================ Teilen
def teilen(koerper, ursprung, normale, plus, minus):
    """Schnitt: die Seite in Richtung der Normalen heißt danach plus, die andere minus."""
    c("solid.split_body", body=koerper, plane={"origin": ursprung, "normal": normale})
    c("body.rename", body=koerper, name=plus)
    c("body.rename", body=f"{koerper} (1)", name=minus)


teilen(G, [S, 0, 0], [1, 0, 0], "Rest rechts", "Rest links")
TEILE = []
for h in ("links", "rechts"):
    R = f"Rest {h}"
    teilen(R, [0, T, 0], [0, 1, 0], f"Neu Sockel {h}", f"{R} A")
    teilen(f"{R} A", [0, TRENN_Y, 0], [0, 1, 0], f"Neu Rueckteil {h}", f"{R} B")
    teilen(f"{R} B", [0, PLATTE_Y, 0], [0, 1, 0], f"Neu Mittelteil {h}", f"{R} C")
    teilen(f"{R} C", [0, 0, LEISTE_Z], [0, 0, 1], f"Neu Bedienleiste {h}", f"{R} D")
    teilen(f"{R} D", [0, 0, 0], [0, 1, 0], f"Neu Frontplatte {h}", f"Neu Haube {h}")
    TEILE += [f"Neu {k} {h}" for k in ("Haube", "Bedienleiste", "Frontplatte", "Mittelteil", "Rueckteil", "Sockel")]
# Magnete: Pfosten der Haube greift 0,8 mm in die Frontplatte und richtet sie aus
for mx, mz in MAGNET_POS:
    seite = "links" if mx < S else "rechts"
    zyl(MAGNET_POST + 0.6, 1.0, [mx, 0, mz], "Y", "cut", f"Neu Frontplatte {seite}")
    zyl(MAGNET_D, MAGNET_T, [mx, 0.99, mz], "Y", "cut", f"Neu Frontplatte {seite}")
    zyl(MAGNET_POST, 1.3, [mx, -0.5, mz], "Y", "join", f"Neu Haube {seite}")
    zyl(MAGNET_D, MAGNET_T, [mx, 0.8 - MAGNET_T, mz], "Y", "cut", f"Neu Haube {seite}")

# OLED-Rahmen: eigenes Teil in Hell, Front aufs Bett
RAHMEN = "Neu OLED-Rahmen"
rb, rh = RAHMEN_B / 2 - RAHMEN_SPIEL, RAHMEN_H / 2 - RAHMEN_SPIEL
platte(VORN, yl - 2.0, OLED_X - rb, OLED_X + rb, fz - rh, fz + rh, 2.0 - RAHMEN_SPIEL, "new", RAHMEN)
platte(VORN - 1, yl, OLED_X - fb / 2, OLED_X + fb / 2, fz - fh / 2, fz + fh / 2, 1.0, "cut", RAHMEN)
TEILE.append(RAHMEN)

# ================================================================ Referenzkörper (nur Anzeige und Kollision)
for i, px in enumerate(PUMPEN_X, 1):
    box(px - KOPF / 2, px + KOPF / 2, -KOPF_T, 0, KOPF_UNTEN, KOPF_OBEN, "new", name=f"Referenz Kopf {i}")
    zyl(ROTOR_D, 3.0, [px, -KOPF_T - 3.0, ACHSE_Z], "Y", "new", name=f"Referenz Rotor {i}")
    box(px + KOPF / 2, px + KOPF / 2 + VERRIEGELUNG, -19, -4, 54, 79, "new", name=f"Referenz Verriegelung {i}")
    for j, dx in enumerate((-14.0, 14.0)):
        zyl(6.0, KOPF_UNTEN + 70, [px + dx, -KOPF_T / 2, -70.0], "Z", "new", name=f"Referenz Schlauch {i}{'ab'[j]}")
    box(px - NEMA / 2, px + NEMA / 2, FRONT, FRONT + MOTOR_T, ACHSE_Z - NEMA / 2, ACHSE_Z + NEMA / 2, "new", name=f"Referenz Motor {i}")
    box(px - LICHT_B / 2, px + LICHT_B / 2, VORN - 0.05, VORN, LED_Z - LICHT_H / 2, LED_Z + LICHT_H / 2, "new", name=f"Referenz Licht {i}")
zyl(24.5, 12.0, [NOTAUS_X, VORN - 12.0, BEDIEN_Z], "Y", "new", name="Referenz Not-Aus Kopf")
zyl(15.5, 31.0, [NOTAUS_X, VORN + 0.5, BEDIEN_Z], "Y", "new", name="Referenz Not-Aus")
box(OLED_X - 14.35, OLED_X + 14.35, yl - 2, yl + 2.1, BEDIEN_Z - 13.9, BEDIEN_Z + 13.9, "new", name="Referenz OLED")
box(PL_X0, PL_X0 + PL_B, PL_Y, PL_Y + PL_D, PL_Z0, PL_Z0 + PL_H, "new", name="Referenz Platine")
box(PL_X0 + 4, PL_X0 + PL_B - 4, PL_Y - 30, PL_Y, PL_Z0 + 5, PL_Z0 + PL_H - 5, "new", name="Referenz Bauteile")
zyl(15.0, 15.0, [DC_X, DC_Y, WAND], "Z", "new", name="Referenz DC-Buchse")
zyl(SICH_MUTTER, 3.0, [SICH_X, DC_Y, WAND], "Z", "new", name="Referenz Sicherung Mutter")
zyl(12.0, SICH_INNEN - 3.0, [SICH_X, DC_Y, WAND + 3.0], "Z", "new", name="Referenz Sicherung")
zyl(SICH_KRAGEN, 11.0, [SICH_X, DC_Y, -11.0], "Z", "new", name="Referenz Sicherung Kappe")
box(RTC_X - RTC_B / 2, RTC_X + RTC_B / 2, y_auf - 1.6, y_auf, RTC_Z - RTC_H / 2, RTC_Z + RTC_H / 2, "new", name="Referenz Uhrmodul")
zyl(8.0, 12.0, [ANT_X - 12.0, SEITE_Y, ANT_Z], "X", "new", name="Referenz Antennenkabel")
zyl(ANT_D, ANT_LANG, [ANT_X + ANT_T, SEITE_Y, ANT_Z], "X", "new", name="Referenz Antenne")

# ================================================================ Farben, Export
DUNKEL, HELL = "#24292e", "#eceded"
FARBEN = {t: DUNKEL if ("Bedienleiste" in t or "Frontplatte" in t) else HELL for t in TEILE}
FARBEN |= {f"Referenz Licht {i}": f for i, f in enumerate(("#4fc3f7", "#a78bfa", "#2dd4bf", "#f472b6"), 1)}   # Kanalfarben wie am Display
FARBEN |= {f"Referenz {n} {i}": f for i in range(1, 5) for n, f in (("Kopf", "#3b4147"), ("Rotor", "#aeb4ba"), ("Verriegelung", "#3b4147"), ("Motor", "#6b7177"))}
FARBEN |= {f"Referenz Schlauch {i}{j}": "#dfe6ea" for i in range(1, 5) for j in "ab"}
FARBEN |= {"Referenz Not-Aus Kopf": "#d42a2f", "Referenz OLED": "#05080a", "Referenz Platine": "#1f7a4d", "Referenz Sicherung Kappe": "#24292e",
           "Referenz Uhrmodul": "#2563c9", "Referenz Antenne": "#333a40", "Referenz Antennenkabel": "#c9a227", "Referenz Sicherung": "#24292e"}
for f in sorted(set(FARBEN.values())):
    c("appearance.assign", bodies=[k for k, v in FARBEN.items() if v == f], color=f)
c("browser.visibility", visible=False, items=["Referenz Bauteile"])
for t in TEILE:
    c("file.export_stl", path=str(HIER / "stl" / (t.lower().replace("neu ", "pumpe-neu-", 1).replace(" ", "-") + ".stl")), bodies=[t], quality="fine")

(HIER / "pumpengehaeuse_neu.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle, {B:.0f} x {H:.0f} x {T - VORN:.0f} mm")
