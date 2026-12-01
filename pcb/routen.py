"""Routet eine Platine mit Freerouting und füllt die Flächen (mit KiCad-Python starten).

    python.exe pcb/routen.py pcb/pumpe/pumpe.kicad_pcb [Durchläufe]

Schritte: DSN exportieren -> Freerouting -> SES importieren -> Flächen füllen -> speichern.
Freerouting liegt in C:/Users/49172/tools/freerouting/freerouting-2.6.0.jar, Java von Temurin 25.
"""
import os
import subprocess
import sys

import pcbnew

JAVA = r"C:\Program Files\Eclipse Adoptium\jre-25.0.5.10002-hotspot\bin\java.exe"
JAR = r"C:\Users\49172\tools\freerouting\freerouting-2.6.0.jar"

pcb = os.path.abspath(sys.argv[1])
passes = sys.argv[2] if len(sys.argv) > 2 else "40"
basis = os.path.splitext(pcb)[0]
dsn, ses = basis + ".dsn", basis + ".ses"

board = pcbnew.LoadBoard(pcb)
vorher = len(board.GetTracks())
print("Netze:", board.GetNetCount(), " Bahnen vorher:", vorher)
if not pcbnew.ExportSpecctraDSN(board, dsn):
    sys.exit("DSN-Export fehlgeschlagen")
print("DSN geschrieben")

if os.path.exists(ses):
    os.remove(ses)
cmd = [JAVA, "-jar", JAR, "-de", dsn, "-do", ses, "-mp", passes, "--gui.enabled=false"]
print(" ".join(cmd))
r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
print((r.stdout or "")[-1500:])
print((r.stderr or "")[-800:])
if not os.path.exists(ses):
    sys.exit("Freerouting hat keine SES-Datei erzeugt")

board = pcbnew.LoadBoard(pcb)
if not pcbnew.ImportSpecctraSES(board, ses):
    sys.exit("SES-Import fehlgeschlagen")
def verbindungsvias(board, netz="GND", raster=8.0, d=0.6, bohrung=0.3, abstand=0.6, rand=1.5, ymin=0.0):
    """Setzt GND-Vias im Raster auf freie Stellen (Unterseite und Oberseite verbinden)."""
    info = board.FindNet(netz)
    bb = board.GetBoardEdgesBoundingBox()
    x0, x1 = bb.GetLeft() / 1e6 + rand, bb.GetRight() / 1e6 - rand
    y0, y1 = max(bb.GetTop() / 1e6 + rand, ymin), bb.GetBottom() / 1e6 - rand
    radius = int((d / 2 + abstand) * 1e6)
    gesetzt, y = 0, y0
    while y <= y1:
        x = x0
        while x <= x1:
            pos = pcbnew.VECTOR2I(int(x * 1e6), int(y * 1e6))
            frei = True
            for fp in board.GetFootprints():
                for pad in fp.Pads():
                    if pad.HitTest(pos, radius + (int(pad.GetDrillSize().x / 2) if pad.GetDrillSize().x else 0)):
                        frei = False
                        break
                if not frei:
                    break
            if frei:
                for tr in board.GetTracks():
                    if tr.GetNetname() == netz and tr.GetClass() == "PCB_TRACK":
                        continue
                    if tr.HitTest(pos, radius):
                        frei = False
                        break
            if frei:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pos)
                v.SetViaType(pcbnew.VIATYPE_THROUGH)
                v.SetWidth(int(d * 1e6))
                v.SetDrill(int(bohrung * 1e6))
                v.SetNet(info)
                board.Add(v)
                gesetzt += 1
            x += raster
        y += raster
    return gesetzt


ymin = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
print("GND-Vias gesetzt:", verbindungsvias(board, ymin=ymin))
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
ziel = basis + "_geroutet.kicad_pcb"
import shutil
if os.path.exists(basis + ".kicad_pro"):
    shutil.copyfile(basis + ".kicad_pro", basis + "_geroutet.kicad_pro")
pcbnew.SaveBoard(ziel, board)
print("Bahnen nachher:", len(board.GetTracks()), "->", ziel)
