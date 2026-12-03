"""Vergleicht die Netzliste des Schaltplans mit der Platine (mit KiCad-Python starten)."""
import collections
import os
import re
import subprocess
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
KICAD = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\bin\kicad-cli.exe"
name = sys.argv[1] if len(sys.argv) > 1 else "pumpe"
sch = os.path.join(HIER, name, name + ".kicad_sch")
net = os.path.join(HIER, name, name + "_netz.tmp")
r = subprocess.run([KICAD, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", net, sch],
                   capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stderr or r.stdout)
t = open(net, encoding="utf-8").read()
os.remove(net)

plan = {}
for block in re.split(r"\(net\s+\(code", t)[1:]:
    nm = re.search(r'\(name "([^"]*)"', block).group(1)
    knoten = frozenset(re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', block))
    if not nm.startswith("unconnected") and knoten:
        plan[nm.lstrip("/")] = knoten

platine = collections.defaultdict(set)
b = pcbnew.LoadBoard(os.path.join(HIER, name, name + "_geroutet.kicad_pcb"))
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetname().lstrip("/")
        if n and p.GetNumber() and not n.startswith("unconnected"):
            platine[n].add((fp.GetReference(), p.GetNumber()))

fehler = 0
for n in sorted(set(platine) | set(plan)):
    a, s = set(platine.get(n, ())), set(plan.get(n, ()))
    if a != s:
        fehler += 1
        print("ABWEICHUNG", n, "| nur Platine:", sorted(a - s), "| nur Schaltplan:", sorted(s - a))
print("Netze Platine: %d, Netze Schaltplan: %d, Abweichungen: %d" % (len(platine), len(plan), fehler))
