"""Wandhalter und Tischständer zum Pumpengehäuse neu (Alternative zu pumpe2, freigegeben 2026-12-29).

Wie bei cad/dosierpumpe_gehaeuse_erzeugen.py, aber mit lockerer Schwalbenschwanz-Aufnahme
(Wunsch des Nutzers): 0,3 statt 0,1 mm Spiel je Flanke. Nur die Schienen sind schmaler,
die Nut im Sockel ist gleich. Passt deshalb auch ans freigegebene Gehäuse (pumpe2).

Aufruf (aus dem Projektordner):
    python cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter.json --save cad/pumpengehaeuse-neu/pumpengehaeuse_neu_halter.sc
"""

import json

import pumpengehaeuse_neu_erzeugen as gehaeuse      # Maße und Zeichenhilfen
from pumpengehaeuse_neu_erzeugen import *           # noqa: F403

cmds = gehaeuse.cmds
cmds.clear()
VORN_RICHTUNG, HINTEN_RICHTUNG = [0, -1, 0], [0, 1, 0]
SCHIENE_SPIEL, SCHIENE_T = 0.3, 4.5      # je Flanke, vorher 0,1: zu stramm (2 Schienen im Abstand 176)
RAST_D, RAST_H = 3.0, 0.5                # vorher 0,3: gleicht das größere Spiel nach vorn aus (Mulde 0,6)
_platte = platte


def platte(y, tiefe, x0, x1, z0, z1, rr, op, koerper):      # wie im alten Skript: Tiefe statt y1
    _platte(y, y + tiefe, x0, x1, z0, z1, rr, op, koerper)


PLATTE_UNTEN, PLATTE_OBEN, PLATTE_MIN = -35.0, 42.0, 6.0
HALTER_X0, HALTER_X1 = SOCKEL_X[0] - 33.0, SOCKEL_X[1] + 33.0
WANDSCHRAUBE_D, WANDSCHRAUBE_SENK = 4.5, 9.0
WANDSCHRAUBEN = [(x, SOCKEL_ZM + dz) for x in (S - 45.0, S + 45.0) for dz in (-20.0, 25.0)]
TISCH_Z = -45.0                          # Tischfläche unter dem Gehäuse
FUSS_T, FUSS_VORN, FUSS_HINTEN, FUSS_R = 5.0, YS - 81.0, YS + 60.0, 20.0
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


def schienen(koerper):
    """Zwei Schienen mit Rastbuckeln an der Vorderseite (y = YS) eines Halters."""
    k_nut = NUT_T * SCHWALBE / (NUT_T + 0.1)
    sb = NUT_B / 2 - 0.4 * k_nut - SCHIENE_SPIEL
    st = NUT_B / 2 + (0.1 + SCHIENE_T) * k_nut - SCHIENE_SPIEL
    unten = SOCKEL_ZM - SOCKEL_H / 2
    for xm in SOCKEL_X:
        s = skizze("XY", unten)
        pts = [[round(x, 4), y] for x, y in ((xm - sb, YS + 0.5), (xm + sb, YS + 0.5), (xm + st, YS - SCHIENE_T), (xm - st, YS - SCHIENE_T))]
        c("sketch.line", points=pts + [pts[0]])
        c("sketch.finish")
        c("solid.extrude", sketch=s, distance=round(SOCKEL_ZM + NUT_OBEN - SCHIENE_SPIEL - unten, 3), operation="join", targets=[koerper])
        for sx in (-1, 1):
            kegel(RAST_D, RAST_D / 2, RAST_H, [xm + sx * RAST_X, YS, SOCKEL_ZM + RAST_Y], VORN_RICHTUNG, "join", koerper)


# ---- Wandhalter
W = "Neu Wandhalter"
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
TS = "Neu Tischstaender Unterteil"
SCH = "Neu Tischstaender Schiebeteil"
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

HALTER = {W: "wandhalter", TS: "tischstaender-unterteil", SCH: "tischstaender-schiebeteil"}
c("appearance.assign", bodies=list(HALTER), color=HELL)
for k, n in HALTER.items():
    c("file.export_stl", path=str(HIER / "stl" / f"pumpe-neu-{n}.stl"), bodies=[k], quality="fine")
(HIER / "pumpengehaeuse_neu_halter.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(cmds)} Befehle Halter, Spiel {SCHIENE_SPIEL} mm je Flanke")
