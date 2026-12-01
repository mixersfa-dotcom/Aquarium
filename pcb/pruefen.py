"""DRC und Bahnbreiten einer gerouteten Platine prüfen.

    python pcb/pruefen.py pcb/pumpe/pumpe_geroutet.kicad_pcb

Gibt aus: DRC-Verstöße nach Art, nicht verbundene Elemente, kleinste Leiterbahnbreite je Netz.
"""
import collections
import json
import os
import subprocess
import sys

KICAD = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\bin"
pcb = os.path.abspath(sys.argv[1])
bericht = os.path.splitext(pcb)[0] + "_drc.json"
subprocess.run([os.path.join(KICAD, "kicad-cli.exe"), "pcb", "drc", "--format", "json", "--severity-all",
                "--all-track-errors", "--refill-zones", "-o", bericht, pcb], capture_output=True)
d = json.load(open(bericht, encoding="utf-8"))
HARMLOS = {"lib_footprint_issues", "lib_footprint_mismatch", "silk_overlap", "silk_over_copper",
           "silk_edge_clearance", "text_height", "text_thickness", "courtyards_overlap", "footprint_symbol_mismatch"}
v = d["violations"]
zaehler = collections.Counter(i["type"] for i in v)
print("DRC gesamt:", len(v), dict(zaehler))
echte = [i for i in v if i["type"] not in HARMLOS and i.get("severity") != "warning"]
warn = [i for i in v if i.get("severity") == "warning" and i["type"] not in HARMLOS]
print("Warnungen (Wärmefallen u. a.):", len(warn), dict(collections.Counter(i["type"] for i in warn)))
print("davon echte Verstöße:", len(echte))
for i in echte[:25]:
    print("  ", i["type"], "|", i["description"][:60], "|", [x.get("description", "")[:50] for x in i["items"]][:2])
print("Nicht verbunden:", len(d.get("unconnected_items", [])))
for i in d.get("unconnected_items", [])[:15]:
    print("  ", [x.get("description", "")[:60] for x in i["items"]][:2])

import pcbnew  # noqa: E402
b = pcbnew.LoadBoard(pcb)
breite = collections.defaultdict(lambda: [1e9, 0.0, 0])
for t in b.GetTracks():
    if t.GetClass() != "PCB_TRACK":
        continue
    n = t.GetNetname()
    w = t.GetWidth() / 1e6
    l = t.GetLength() / 1e6
    breite[n][0] = min(breite[n][0], w)
    breite[n][1] += l
    breite[n][2] += 1
print("\nNetz: kleinste Breite / Länge gesamt / Abschnitte")
for n in sorted(breite):
    if n.startswith("+") or n.startswith("M") or n.startswith("PGND") or "DRAIN" in n or n.startswith("LEDM"):
        print("  %-12s %.2f mm  %.0f mm  %d" % (n, breite[n][0], breite[n][1], breite[n][2]))
