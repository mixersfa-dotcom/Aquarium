"""Schlauchführung der Dosierpumpe am Becken (gebaut mit SolidCraft). Seit 2026-12-31 für Schläuche
mit 4 mm Außendurchmesser und straffer; der Probedruck vom 2026-12-29 galt für 6 mm.

  Glashalter    klemmt vorn auf die Glasstrebe, führt 4 Schläuche (außen 4 mm) senkrecht
                nach unten. Die Enden 6 mm unten herausschauen lassen: 17 mm über dem Wasser
                (kein Zurücklaufen, Standschutz). Glasoberkante bis Wasser 25 mm (2026-12-28).
                Klemmung: gedruckte Schraube, Gewinde im Halter (kein Metall über dem Wasser). Druck: auf der Seitenfläche liegend, ohne Stützen.
  Klemmschraube Rändelschraube zum Drucken, Kopf unten, ohne Stützen. Gewinde 10 mm mit 3 mm Steigung
                und 90°-Flanken (45° Überhang, grob genug für den Drucker). Kein Normgewinde M10!
  Ringeinsatz   sitzt im freien weißen Ring der Rückwand und ordnet die 4 Schläuche.
                RING_D = 54,36 mm innen (nachgemessen), Glas 12 mm (laut Nutzer 2026-12-28).
                Die Wand ist in federnde Zungen geteilt, die leicht nach außen drücken.
  Rosette       loser Organizer: hält 4 Schläuche rundum auf Abstand, von außen einrasten.
                Punkte = Kanal 1 bis 4. Druck: flach, ohne Stützen, je nach Leitungslänge mehrere.

Aufruf (aus dem Projektordner):
    python cad/schlauchhalter_erzeugen.py [RING_D]
    "C:/Program Files/SolidCraft/solidcraft-cli.exe" run cad/schlauchhalter.json --save cad/schlauchhalter.sc

Koordinaten: x entlang der Glaskante, y nach vorn (Glaskante y = 0), z nach oben (Glasunterseite z = -MAUL).
"""
import json
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
SCHLAUCH_D, LOCH_D, SCHLITZ = 4.0, 4.0, 2.8     # Loch ohne Luft: klemmt; Schlitz enger als der Schlauch: rastet ein
TEILUNG = 14.0
BREITE = 4 * TEILUNG
X = [(1.5 - i) * TEILUNG for i in range(4)]     # Kanal 1 liegt von vorn gesehen links
MAUL = 14.0                       # Glas 6 bis 13 mm
OBEN_T, KLAUE_T = 9.0, 5.0
OBEN_L, KLAUE_L = 34.0, 25.0      # so weit greift der Halter über bzw. unter das Glas
STEG_T = 5.0
BLOCK_T, LOCH_Y = 20.0, 13.0      # Schläuche 5 mm vor dem Steg, damit kein Tropfen hinüberläuft
BLOCK_U = -4.0                    # Unterkante Führung: 23 mm über dem Wasser (Glasoberkante -2, Wasser 25 darunter)
SCHRAUBE_Y = -18.0
GEWINDE, KERN_D, GEWINDE_D = "Custom 10x3x90", 8.1, 10.0
GEWINDE_SPIEL = 0.15              # je Teil, radial
SCHRAUBE_L = 18.0                 # Glas 12 mm braucht 11 mm, der Kopf bleibt 7 mm über dem Halter
KOPF_D, KOPF_T, KERBEN = 22.0, 8.0, 8
RUND = 2.0
RING_D = float(sys.argv[1]) if len(sys.argv) > 1 else 54.36
FLANSCH, FLANSCH_T = 6.0, 4.0
RING_SPIEL, RING_UEBERMASS = 0.3, 0.8   # im Durchmesser: Luft am Flansch, Übermaß an den Zungen
RING_TIEFE, RING_WAND = 20.0, 2.0  # lange Zungen federn weicher, deshalb dickere Wand
RING_LOCH, RING_SCHLITZ = 3.7, 2.4 # enger als am Glas
RING_TEILUNG = 12.0               # enger als am Glas, damit außen Material bleibt
ROSETTE_D, ROSETTE_T, ROSETTE_R = 25.0, 8.0, 9.0   # außen, Dicke, Lochkreisradius

cmds = []


def c(command, **params):
    cmds.append({"command": command, "params": params})


def zyl(d, h, basis, op, ziel, achse="Z"):
    c("solid.cylinder", diameter=d, height=h, base=basis, axis=achse, operation=op,
      **({"body_name": ziel} if op == "new" else {"targets": [ziel]}))


def quader(l, b, h, ecke, ziel):
    c("solid.box", length=l, width=b, height=h, corner=ecke, operation="cut", targets=[ziel])


if __name__ == "__main__":
    G, R = "Glashalter", "Ringeinsatz"
    unten = -MAUL - KLAUE_T
    c("sketch.create", name="profil", plane="YZ", offset=-BREITE / 2)
    p = [[-OBEN_L, OBEN_T], [BLOCK_T, OBEN_T], [BLOCK_T, BLOCK_U], [STEG_T, BLOCK_U], [STEG_T, unten], [-KLAUE_L, unten],
         [-KLAUE_L, -MAUL], [0, -MAUL], [0, 0], [-OBEN_L, 0]]
    c("sketch.line", points=p + [p[0]])
    c("sketch.finish")
    c("solid.extrude", sketch="profil", distance=BREITE, operation="new", body_name=G)
    c("solid.fillet", body=G, edges=[[0, y, z] for y, z in (p[0], p[1], p[2], p[3], p[4], p[5])], radius=RUND)
    for i, x in enumerate(X):
        zyl(LOCH_D, 40, [x, LOCH_Y, -25], "cut", G)
        quader(SCHLITZ, 20, 40, [x - SCHLITZ / 2, LOCH_Y, -25], G)
        for k in range(i + 1):                                  # Kanal 1 bis 4 als Punkte
            zyl(1.6, 2, [x + (k - i / 2) * 2.6, 2.6, OBEN_T - 0.8], "cut", G)
    zyl(KERN_D, 20, [0, SCHRAUBE_Y, -1], "cut", G)
    c("solid.thread", faces=[{"body": G, "point": [KERN_D / 2, SCHRAUBE_Y, OBEN_T / 2]}], series="custom",
      designation=GEWINDE, modeled=True, clearance=GEWINDE_SPIEL)

    sx, K = 170.0, "Klemmschraube"                              # in Drucklage: Kopf unten
    zyl(KOPF_D, KOPF_T, [sx, 0, 0], "new", K)
    for i in range(KERBEN):
        w = 2 * math.pi * i / KERBEN
        zyl(5.0, KOPF_T + 2, [sx + 12.2 * math.cos(w), 12.2 * math.sin(w), -1], "cut", K)
    zyl(GEWINDE_D, SCHRAUBE_L, [sx, 0, KOPF_T], "join", K)
    c("solid.thread", faces=[{"body": K, "point": [sx + GEWINDE_D / 2, 0, KOPF_T + SCHRAUBE_L / 2]}], series="custom",
      designation=GEWINDE, modeled=True, clearance=GEWINDE_SPIEL, tip="start", **{"from": [sx + GEWINDE_D / 2, 0, KOPF_T + SCHRAUBE_L]})

    rx, aussen = 100.0, RING_D - RING_SPIEL                     # Ringeinsatz in Drucklage daneben
    zyl(RING_D + 2 * FLANSCH, FLANSCH_T, [rx, 0, 0], "new", R)
    ra, rb, z0, z1 = aussen / 2, (RING_D + RING_UEBERMASS) / 2, FLANSCH_T, FLANSCH_T + RING_TIEFE
    p = [[rx + ra - RING_WAND, z0 - 0.5], [rx + ra, z0 - 0.5], [rx + ra, z0], [rx + rb, z1 - 2.5], [rx + ra - 0.5, z1],
         [rx + rb - RING_WAND - 0.5, z1], [rx + rb - RING_WAND, z1 - 2.5], [rx + ra - RING_WAND, z0]]
    c("sketch.create", name="zungen", plane="XZ")
    c("sketch.line", points=[[x, -z] for x, z in p + [p[0]]])
    c("sketch.finish")
    c("solid.revolve", sketch="zungen", axis={"origin": [rx, 0, 0], "dir": [0, 0, 1]}, angle=360, operation="join", targets=[R])
    for w in range(-180, 1, 36):                                # vorn trennen schon die Schlauchschlitze
        a, b = math.cos(math.radians(w)), math.sin(math.radians(w))
        q = [[rx + r * a - t * b, r * b + t * a] for r, t in ((22, -1), (30, -1), (30, 1), (22, 1))]
        c("sketch.create", name=f"spalt{w + 180}", plane="XY", offset=FLANSCH_T)
        c("sketch.line", points=q + [q[0]])
        c("sketch.finish")
        c("solid.extrude", sketch=f"spalt{w + 180}", distance=RING_TIEFE + 1, operation="cut", targets=[R])
    for x in [(i - 1.5) * RING_TEILUNG for i in range(4)]:
        zyl(RING_LOCH, 40, [rx + x, 0, -5], "cut", R)
        quader(RING_SCHLITZ, RING_D, 40, [rx + x - RING_SCHLITZ / 2, 0, -5], R)

    ox, O = 230.0, "Rosette"
    zyl(ROSETTE_D, ROSETTE_T, [ox, 0, 0], "new", O)
    c("solid.fillet", body=O, edges=[[ox + ROSETTE_D / 2, 0, 0], [ox + ROSETTE_D / 2, 0, ROSETTE_T]], radius=1.0)
    s = SCHLITZ / 2
    for i, (dx, dy) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):   # Kanal 1 oben, dann im Uhrzeigersinn
        zyl(LOCH_D, ROSETTE_T + 2, [ox + dx * ROSETTE_R, dy * ROSETTE_R, -1], "cut", O)
        q = [[ox + dx * r - dy * w, dy * r + dx * w] for r, w in ((ROSETTE_R, -s), (20, -s), (20, s), (ROSETTE_R, s))]
        c("solid.box", length=max(a for a, _ in q) - min(a for a, _ in q), width=max(b for _, b in q) - min(b for _, b in q),
          height=ROSETTE_T + 2, corner=[min(a for a, _ in q), min(b for _, b in q), -1], operation="cut", targets=[O])
        for k in range(i + 1):
            w = (k - i / 2) * 1.9
            zyl(1.2, 2, [ox + dx * 5.0 - dy * w, dy * 5.0 + dx * w, ROSETTE_T - 0.8], "cut", O)

    c("appearance.assign", bodies=[G, R, K, O], color="#c9ced6")
    for k, n in ((G, "schlauchhalter-glas"), (K, "schlauchhalter-schraube"), (R, f"schlauchhalter-ring-{RING_D:.0f}mm"),
                 (O, "schlauch-rosette")):
        c("file.export_stl", path=str(HIER / "stl" / f"{n}.stl"), bodies=[k], quality="standard")
    (HIER / "schlauchhalter.json").write_text(json.dumps(cmds, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(cmds), "Befehle, Ring", RING_D)
