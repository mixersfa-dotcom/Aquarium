"""Baut Modell und Übersichtszeichnung der Dosierpumpe komplett neu.

Aufruf (aus dem Projektordner):  python cad/dosierpumpe_zeichnung_bauen.py
Ergebnis: cad/dosierpumpe_ansicht.sc, cad/bilder/dosierpumpe-zeichnung.png/.pdf
"""
import json
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
CLI = r"C:/Program Files/SolidCraft/solidcraft-cli.exe"
SC = "dosierpumpe_ansicht.sc"


def lauf(befehle, ergebnis=False, neu=False):
    skript = HIER / "_lauf.json"
    skript.write_text(json.dumps(befehle, ensure_ascii=False), encoding="utf-8")
    args = [CLI, "run", str(skript), "--save", SC, "--quiet"]
    if not neu:
        args[3:3] = ["--in", SC]
    if ergebnis:
        args += ["--results", "--json-out", "_lauf_ergebnis.json"]
    r = subprocess.run(args, cwd=HIER, capture_output=True, text=True)
    skript.unlink()
    if r.returncode:
        sys.exit(r.stderr[-800:])
    if ergebnis:
        f = HIER / "_lauf_ergebnis.json"
        daten = json.loads(f.read_text(encoding="utf-8"))
        f.unlink()
        return daten


# 1. Modell
subprocess.run([sys.executable, str(HIER / "dosierpumpe_ansicht_erzeugen.py")], check=True)
lauf(json.loads((HIER / "dosierpumpe_ansicht.json").read_text(encoding="utf-8")), neu=True)

# 2. Zeichnung mit Standardansichten
r = lauf([{"command": "drawing.create", "params": {"name": "Dosierpumpe Übersicht", "template": "iso-a3-part",
                                                   "standard_views": True, "projection": "first"}}], ergebnis=True)[0]
zeilen = [r["id"]] + [f'{v["id"]} {v["label"]}' for v in r["sheets"][0]["views"]]
front = next(v["id"] for v in r["sheets"][0]["views"] if v["label"] == "Front")

# 3. Ansicht von unten (Netzteil-Buchse), im Freiraum zwischen Vorder- und Draufsicht
r = lauf([{"command": "drawing.open", "params": {"drawing": zeilen[0]}},
          {"command": "drawing.view.projected", "params": {"parent": front, "side": "above",
                                                           "place": {"at": [306, 162]}}}], ergebnis=True)
zeilen.append(f'{r[1]["view"]} Unten')
(HIER / "dosierpumpe_zeichnung_ids.txt").write_text("\n".join(zeilen) + "\n")

# 4. Maße, Hinweise, Export
subprocess.run([sys.executable, "dosierpumpe_zeichnung_masse.py"], cwd=HIER, check=True)
lauf(json.loads((HIER / "dosierpumpe_zeichnung.json").read_text(encoding="utf-8")))
print("fertig")
