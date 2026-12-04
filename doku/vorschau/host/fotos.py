"""Startet eine Host-Vorschau unter Xvfb und speichert bei jeder Log-Zeile
"SEITE <name>" ein Bildschirmfoto als <ziel>/<vorsilbe><name>.png.

Aufruf: python fotos.py <programm> <ziel> <breite>x<hoehe> <vorsilbe>"""
import os
import re
import subprocess
import sys
import time

programm, ziel, groesse, vorsilbe = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(ziel, exist_ok=True)
xvfb = subprocess.Popen(["Xvfb", ":77", "-screen", "0", groesse + "x24", "-nolisten", "tcp"])
time.sleep(1.5)
env = dict(os.environ, DISPLAY=":77", SDL_VIDEO_WINDOW_POS="0,0")
p = subprocess.Popen([programm], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True,
                     cwd=os.path.dirname(programm))
ende = time.time() + 120
try:
    for zeile in p.stdout:
        m = re.search(r"SEITE (\w+)", zeile)
        if "error" in zeile.lower() or "warn" in zeile.lower():
            print(zeile.rstrip())
        if m:
            name = m.group(1)
            if name == "ende":
                break
            datei = os.path.join(ziel, f"{vorsilbe}{name}.png")
            subprocess.run(["import", "-display", ":77", "-window", "root", "-crop", groesse + "+0+0", datei], check=True)
            print("Foto:", datei)
        if time.time() > ende:
            print("Zeit abgelaufen")
            break
finally:
    p.kill()
    xvfb.kill()
