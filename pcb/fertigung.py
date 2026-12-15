"""Erzeugt Fertigungsdaten und Bilder für alle Platinen (mit KiCad-Python starten).

    python.exe pcb/fertigung.py

Je Platine in pcb/<name>/fertigung/:
    gerber/            Gerber + Bohrdaten (Excellon), dazu <name>_gerber.zip zum Hochladen
    <name>_bom.csv     Stückliste (gruppiert, LCSC-Spalte leer, vom Nutzer zu bestätigen)
    <name>_pos.csv     Bestückungsdaten (nur sinnvoll bei den SMD-Varianten)
    <name>_oben.svg / <name>_unten.svg   Kupferbilder
"""
import collections
import csv
import os
import shutil
import subprocess
import sys

import pcbnew

KICAD = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\bin\kicad-cli.exe"
HIER = os.path.dirname(os.path.abspath(__file__))
PLATINEN = [("pumpe", "Dosierpumpe THT"), ("pumpe_smd", "Dosierpumpe SMD"),
            ("licht", "Lichtsteuerung THT"), ("licht_smd", "Lichtsteuerung SMD"), ("strom", "Strommessung SMD")]
EBENEN = "F.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts"


def lauf(*args):
    r = subprocess.run([KICAD, *args], capture_output=True, text=True)
    if r.returncode != 0:
        print("FEHLER", args[:3], (r.stderr or r.stdout)[-300:])
    return r.returncode == 0


for name, titel in PLATINEN:
    pcb = os.path.join(HIER, name, name + "_geroutet.kicad_pcb")
    if not os.path.exists(pcb):
        print("fehlt:", pcb)
        continue
    aus = os.path.join(HIER, name, "fertigung")
    shutil.rmtree(aus, ignore_errors=True)
    os.makedirs(os.path.join(aus, "gerber"))
    g = os.path.join(aus, "gerber")
    lauf("pcb", "export", "gerbers", "--layers", EBENEN, "--no-protel-ext", "-o", g + os.sep, pcb)
    lauf("pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute", "--excellon-units", "mm",
         "-o", g + os.sep, pcb)
    shutil.make_archive(os.path.join(aus, name + "_gerber"), "zip", g)
    lauf("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "-o",
         os.path.join(aus, name + "_pos.csv"), pcb)
    lauf("pcb", "export", "svg", "--layers", "F.Cu,F.SilkS,Edge.Cuts", "--mode-single", "--page-size-mode", "2",
         "--exclude-drawing-sheet", "-o", os.path.join(aus, name + "_oben.svg"), pcb)
    lauf("pcb", "export", "svg", "--layers", "B.Cu,B.SilkS,Edge.Cuts", "--mode-single", "--page-size-mode", "2",
         "--exclude-drawing-sheet", "-o", os.path.join(aus, name + "_unten.svg"), pcb)

    # Stückliste gruppiert nach Wert und Footprint
    b = pcbnew.LoadBoard(pcb)
    gruppen = collections.defaultdict(list)
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith("H"):          # Befestigungslöcher
            continue
        gruppen[(fp.GetValue(), str(fp.GetFPID().GetUniStringLibId()))].append(ref)

    def sortschluessel(refs):
        return refs[0][0], int("".join(c for c in refs[0] if c.isdigit()) or 0)
    with open(os.path.join(aus, name + "_bom.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Referenzen", "Menge", "Wert", "Footprint", "LCSC-Nr. (vom Nutzer zu bestätigen)"])
        for (wert, fpid), refs in sorted(gruppen.items(), key=lambda kv: sortschluessel(kv[1])):
            w.writerow([",".join(sorted(refs, key=lambda r: int("".join(c for c in r if c.isdigit()) or 0))),
                        len(refs), wert, fpid, ""])
    print("%-10s %-22s Gerber-ZIP %s kB, %d Positionen" % (
        name, titel, os.path.getsize(os.path.join(aus, name + "_gerber.zip")) // 1024, len(gruppen)))
