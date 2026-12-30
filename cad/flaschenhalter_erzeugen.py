"""Flaschenhalter für 4 Düngerflaschen, passend zur Dosierpumpe (352 mm breit, Achsabstand 85).

  Halter links/rechts  je 2 Plätze Ø 90,5 (Masterline Ø 88), abwechselnd vorn und 44 mm weiter
                hinten, damit jede Flasche in der Flucht ihres Pumpenkopfs steht. Geschlossene
                Böden fangen Tropfen auf. S-förmige Naht, unten zwei Klammern. Druck: Boden aufs Bett.
  Einsatzring   macht einen Platz passend für Aqua Rebell (Ø 80). Druck: Kragen aufs Bett.
  Klammer       hält die Hälften zusammen, von unten eingedrückt.
  Farbstreifen  Kanalfarben, vorn eingeklebt.
  Probering     4 mm hoch, je einer für beide Flaschen: zuerst drucken.

Flaschenmaße laut Nutzer 2026-12-30: Masterline Ø ca. 88, 240 hoch; Aqua Rebell Ø ca. 80, 270 hoch.

Aufruf (aus dem Projektordner):
    python cad/flaschenhalter_erzeugen.py
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/flaschenhalter.json --save cad/flaschenhalter.sc

Koordinaten: x = Breite (0 = links), y = Tiefe (0 = vorn), z = Höhe (0 = Tisch).
"""
import json
import math
from pathlib import Path

HIER = Path(__file__).resolve().parent
ML_D, ML_H, AR_D, AR_H = 88.0, 240.0, 80.0, 270.0
SPIEL = 2.5                                     # im Durchmesser, Flaschenmaße sind ungefähr
B, TEILUNG, X0 = 352.0, 85.0, 48.5              # wie die Pumpe: Köpfe bei 48,5 + i * 85
PLATZ_D, VERSATZ = ML_D + SPIEL, 44.0
VORN_Y = X0                                     # Wand vorn wie an der Seite: 3,25 mm
T = 2 * VORN_Y + VERSATZ                        # 141
H, BODEN, ECKE_R, KANTE = 60.0, 4.0, 14.0, 1.2
PLAETZE = [(X0 + i * TEILUNG, VORN_Y + (i % 2) * VERSATZ) for i in range(4)]
NAHT = [(B / 2, 0.0), (B / 2, 14.0), (168.0, 55.0), (184.0, 86.0), (B / 2, 127.0), (B / 2, T)]
NAHT_SPIEL = 0.1                                # je Hälfte
KL_L, KL_AUSSEN, KL_MITTE, KL_H, KL_Y, KL_SPIEL = 10.0, 4.5, 2.5, 12.0, 8.5, 0.15
RING_A, RING_I, KRAGEN_D, KRAGEN_T = PLATZ_D - 0.6, AR_D + SPIEL, 93.0, 2.0
STREIFEN_B, STREIFEN_H, STREIFEN_T, STREIFEN_Z = 36.0, 4.0, 1.2, 40.0
FUSS_D, FUSS_T = 10.5, 1.0
FUESSE = [(14.0, 14.0), (14.0, T - 14.0), (150.0, 14.0), (150.0, T - 14.0)]
KANALFARBEN = ("#4fc3f7", "#a78bfa", "#2dd4bf", "#f472b6")
HELL, DUNKEL = "#eceded", "#24292e"
L, R = "Halter links", "Halter rechts"


def abstand(p, a, b):
    t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


WAND_NAHT = min(abstand(p, a, b) for p in PLAETZE for a, b in zip(NAHT, NAHT[1:])) - PLATZ_D / 2 - NAHT_SPIEL
assert WAND_NAHT >= 2.4, f"Wand an der Naht nur {WAND_NAHT:.2f}"
assert max(B - NAHT[2][0], T) <= 256, "passt nicht in den Drucker"
assert math.dist(PLAETZE[0], PLAETZE[1]) > KRAGEN_D + 0.5, "Kragen stoßen aneinander"
assert math.dist((B / 2 + KL_L, KL_Y + KL_AUSSEN), PLAETZE[2]) - PLATZ_D / 2 > 2, "Klammer zu nah am Platz"

cmds = []
n = 0


def c(command, **params):
    cmds.append({"command": command, "params": params})


def zyl(d, h, basis, op, ziel):
    c("solid.cylinder", diameter=d, height=h, base=basis, axis="Z", operation=op,
      **({"body_name": ziel} if op == "new" else {"targets": [ziel]}))


def vieleck(punkte, z, h, op, ziel):
    global n
    n += 1
    c("sketch.create", name=f"s{n}", plane="XY", offset=z)
    p = [list(q) for q in punkte]
    c("sketch.line", points=p + [p[0]])
    c("sketch.finish")
    c("solid.extrude", sketch=f"s{n}", distance=h, operation=op, **({"body_name": ziel} if op == "new" else {"targets": [ziel]}))


def klammer(x, y, s):                           # Schwalbenschwanz-Doppelkeil, s = Luft rundum
    a, m, l = KL_AUSSEN + s, KL_MITTE + s, KL_L + s
    return [(x - l, y - a), (x, y - m), (x + l, y - a), (x + l, y + a), (x, y + m), (x - l, y + a)]


if __name__ == "__main__":
    for K, seite, x_a in ((L, -1, 0.0), (R, 1, B)):
        naht = [(x + seite * NAHT_SPIEL, y) for x, y in NAHT]
        vieleck([(x_a, 0.0)] + naht + [(x_a, T)], 0, H, "new", K)
        c("solid.fillet", body=K, edges=[[x_a, 0, H / 2], [x_a, T, H / 2]], radius=ECKE_R)
        xm = B / 2 + seite * 80
        c("solid.fillet", body=K, edges=[[xm, 0, H], [x_a, T / 2, H], [xm, T, H]], radius=KANTE)
        for i, (x, y) in enumerate(PLAETZE):
            if (i < 2) == (K == L):
                zyl(PLATZ_D, H, [x, y, BODEN], "cut", K)
                c("solid.chamfer", body=K, edges=[[x, y + PLATZ_D / 2, H]], distance=0.8)
                c("solid.box", length=STREIFEN_B, width=STREIFEN_T + 1, height=STREIFEN_H,
                  corner=[x - STREIFEN_B / 2, -1, STREIFEN_Z], operation="cut", targets=[K])
        for y in (KL_Y, T - KL_Y):
            vieleck(klammer(B / 2, y, KL_SPIEL), -1, KL_H + 1.4, "cut", K)
        for x, y in FUESSE:
            zyl(FUSS_D, FUSS_T + 1, [x if K == L else B - x, y, -1], "cut", K)

    for i, (x, _) in enumerate(PLAETZE):
        c("solid.box", length=STREIFEN_B - 0.2, width=STREIFEN_T, height=STREIFEN_H - 0.2,
          corner=[x - STREIFEN_B / 2 + 0.1, 0, STREIFEN_Z + 0.1], operation="new", body_name=f"Farbstreifen {i + 1}")
    for i, y in enumerate((KL_Y, T - KL_Y)):
        vieleck(klammer(B / 2, y, 0), 0.4, KL_H, "new", f"Klammer {i + 1}")
    x, y = PLAETZE[3]                           # Einsatzring in Einbaulage im Platz 4
    zyl(RING_A, H - BODEN + 0.2, [x, y, BODEN], "new", "Einsatzring")
    zyl(KRAGEN_D, KRAGEN_T, [x, y, H + 0.2], "join", "Einsatzring")
    zyl(RING_I, H + 10, [x, y, 0], "cut", "Einsatzring")
    for name, d, px in (("Probering Masterline", PLATZ_D, 60.0), ("Probering Aqua Rebell", RING_I, 170.0)):
        zyl(d + 5, 4, [px, -150, 0], "new", name)
        zyl(d, 6, [px, -150, -1], "cut", name)

    teile = {L: "links", R: "rechts", "Einsatzring": "einsatzring", "Klammer 1": "klammer", "Farbstreifen 1": "farbstreifen",
             "Probering Masterline": "probering-masterline", "Probering Aqua Rebell": "probering-aquarebell"}
    for k, f in teile.items():
        c("file.export_stl", path=str(HIER / "stl" / f"flaschenhalter-{f}.stl"), bodies=[k], quality="standard")
    c("appearance.assign", bodies=[L, R, "Probering Masterline", "Probering Aqua Rebell"], color=HELL)
    c("appearance.assign", bodies=["Einsatzring", "Klammer 1", "Klammer 2"], color=DUNKEL)
    for i, f in enumerate(KANALFARBEN):
        c("appearance.assign", bodies=[f"Farbstreifen {i + 1}"], color=f)
    (HIER / "flaschenhalter.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(cmds), "Befehle,", B, "x", T, "x", H, "mm, Wand an der Naht", round(WAND_NAHT, 2))
