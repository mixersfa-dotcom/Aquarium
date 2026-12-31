"""Erzeugt eine Host-Konfiguration (SDL), die die echte LVGL-Oberfläche des
4.3B-Displays ohne Funk und ohne Hardware auf dem PC darstellt.

Aufruf: python erzeugen_43b.py <projektordner> <zielordner>
"""
import re
import shutil
import sys
from pathlib import Path

projekt = Path(sys.argv[1]).resolve()
ziel = Path(sys.argv[2]).resolve()
(ziel / "packages").mkdir(parents=True, exist_ok=True)
(ziel / "include").mkdir(exist_ok=True)

# Schriften und gemeinsame Header
shutil.copytree(projekt / "fonts", ziel / "fonts", dirs_exist_ok=True)
for h in ("licht.h", "bedienung.h", "wasser.h", "datum.h", "farbtemperatur.h", "urlaub.h",
          "duenger.h", "ersteinrichtung.h", "wlan_wahl.h",
          "pruefsumme.h", "standschutz.h", "dosierzeiten.h", "einschleichen.h", "drehrichtung.h", "schlauchwechsel.h", "lichtgruppen.h"):
    shutil.copy(projekt / "include" / h, ziel / "include" / h)
# funk.h braucht die ESP-NOW-Komponente, die es auf dem PC nicht gibt.
shutil.copy(Path(__file__).parent / "funk_mock.h", ziel / "include" / "funk.h")

# Ersteinrichtung unverändert (WLAN-Teil hat eigene Beispielnetze)
shutil.copy(projekt / "packages" / "ersteinrichtung.yaml", ziel / "packages" / "ersteinrichtung.yaml")

# Einstellungen und Oberfläche unverändert
for n in ("einstellungen.yaml", "oberflaeche.yaml"):
    shutil.copy(projekt / "packages" / "display43b" / n, ziel / "packages" / n)

# Funk: ESP-NOW, packet_transport und HTTP entfernen, Werte als Vorlagen
funk = (projekt / "packages" / "display43b" / "funk.yaml").read_text()
anfang = funk.index("\nespnow:")
ende = funk.index("\nsensor:")
funk = funk[:anfang] + funk[ende:]
funk = funk.replace("platform: packet_transport", "platform: template")
funk = re.sub(r"\n\s+(provider|remote_id|type): [^\n]*", "", funk)
# Ortssuche ohne HTTP
a = funk.index("  - id: ort_suchen")
b = funk.index("\ntext_sensor:")
funk = funk[:a] + "  - id: ort_suchen\n    then:\n      - lambda: id(ort_status) = 2;\n" + funk[b:]
# MAC-Anzeige ohne WLAN
a = funk.index("\ntext_sensor:")
funk = funk[:a] + "\ntext_sensor:\n  - platform: template\n    id: eigene_mac\n    lambda: return {\"24:6F:28:00:11:22\"};\n"
(ziel / "packages" / "funk.yaml").write_text(funk)

(ziel / "vorschau.yaml").write_text(
    (Path(__file__).parent / "vorschau_43b.yaml").read_text()
    .replace("@HILFE_URL@", "https://github.com/mixersfa-dotcom/Aquarium/blob/main/doku/anleitung.md")
)
# Tageslicht-Funk (packages/tageslicht_funk.yaml) ohne packet_transport
tl = (projekt / "packages" / "tageslicht_funk.yaml").read_text()
tl = tl.replace("platform: packet_transport", "platform: template")
tl = re.sub(r"\n\s+(provider|remote_id): [^\n]*", "", tl)
(ziel / "packages").mkdir(parents=True, exist_ok=True)
(ziel / "packages" / "tageslicht.yaml").write_text(tl)
# Wassermenge-Funk (packages/wasser_funk.yaml) ohne packet_transport
wf = (projekt / "packages" / "wasser_funk.yaml").read_text()
wf = wf.replace("platform: packet_transport", "platform: template")
wf = re.sub(r"\n\s+(provider|remote_id): [^\n]*", "", wf)
(ziel / "packages" / "wasser.yaml").write_text(wf)
# Gewitter/Eingewöhnung und Anbruchdatum ohne packet_transport
for quelle, name in (("licht_programme_funk.yaml", "licht_programme.yaml"), ("anbruch_funk.yaml", "anbruch.yaml")):
    t = (projekt / "packages" / quelle).read_text()
    t = t.replace("platform: packet_transport", "platform: template")
    t = re.sub(r",? (provider|remote_id): [^,}]+", "", t)
    (ziel / "packages" / name).write_text(t)
# Urlaub, Lichtprofile und 24-h-Verlauf ohne packet_transport
for quelle, name in (("urlaub_funk.yaml", "urlaub.yaml"), ("lichtprofile_funk.yaml", "lichtprofile.yaml"),
                     ("verlauf24.yaml", "verlauf24.yaml"), ("lichtgruppen.yaml", "lichtgruppen.yaml"),
                     ("pumpe_befehl.yaml", "pumpe_befehl.yaml"),
                     ("dosierzeiten_funk.yaml", "dosierzeiten.yaml")):
    t = (projekt / "packages" / quelle).read_text()
    t = t.replace("platform: packet_transport", "platform: template")
    t = re.sub(r",? (provider|remote_id): [^,}]+", "", t)
    (ziel / "packages" / name).write_text(t)
print("fertig:", ziel)
