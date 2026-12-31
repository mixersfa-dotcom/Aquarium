"""Erzeugt eine Host-Konfiguration (SDL), die die echte Oberfläche des
E32R40T-Displays (touch-display.yaml) ohne Funk und Hardware auf dem PC zeigt.

Aufruf: python erzeugen_e32.py <projektordner> <zielordner>
"""
import re
import shutil
import sys
from pathlib import Path

projekt = Path(sys.argv[1]).resolve()
ziel = Path(sys.argv[2]).resolve()
(ziel / "include").mkdir(parents=True, exist_ok=True)
shutil.copytree(projekt / "fonts", ziel / "fonts", dirs_exist_ok=True)
for h in ("licht.h", "aquarium_ui.h", "wasser.h", "datum.h", "farbtemperatur.h", "urlaub.h",
          "duenger.h", "ersteinrichtung.h", "wlan_wahl.h",
          "pruefsumme.h", "standschutz.h", "dosierzeiten.h", "einschleichen.h", "drehrichtung.h", "schlauchwechsel.h", "lichtgruppen.h"):
    shutil.copy(projekt / "include" / h, ziel / "include" / h)
shutil.copy(Path(__file__).parent / "funk_mock.h", ziel / "include" / "funk.h")

y = (projekt / "touch-display.yaml").read_text()


def block(name):
    """Anfang und Ende eines Blocks auf oberster Ebene."""
    m = re.search(rf"^{name}:", y, re.M)
    if not m:
        raise SystemExit(f"Block {name} fehlt")
    n = re.search(r"^[a-z_]+:", y[m.end():], re.M)
    return m.start(), (m.end() + n.start()) if n else len(y)


def ersetzen(name, neu):
    global y
    a, b = block(name)
    y = y[:a] + neu + y[b:]


ersetzen("esp32", "host:\n\n")
ersetzen("packages", """packages:
  tageslicht: !include packages/tageslicht.yaml
  wasser: !include packages/wasser.yaml
  licht_programme: !include packages/licht_programme.yaml
  anbruch: !include packages/anbruch.yaml
  urlaub: !include packages/urlaub.yaml
  lichtprofile: !include packages/lichtprofile.yaml
  lichtgruppen: !include packages/lichtgruppen.yaml
  pumpe_befehl: !include packages/pumpe_befehl.yaml
  dosierzeiten: !include packages/dosierzeiten.yaml
  verlauf24: !include packages/verlauf24.yaml
  ersteinrichtung: !include packages/ersteinrichtung.yaml

logger:
  level: INFO

time:
  - platform: host
    id: ntp_zeit
    timezone: Europe/Berlin

""")
ersetzen("espnow", "")
ersetzen("packet_transport", "")
ersetzen("http_request", "")
ersetzen("spi", "")
ersetzen("output", """output:
  - { platform: template, id: backlight_pwm, type: float, write_action: [] }
  - { platform: template, id: rgb_rot, type: float, write_action: [] }
  - { platform: template, id: rgb_gruen, type: float, write_action: [] }
  - { platform: template, id: rgb_blau, type: float, write_action: [] }

""")
y = y.replace("platform: packet_transport", "platform: template")
y = re.sub(r"\n\s+(provider|remote_id): [^\n]*", "", y)
y = re.sub(r"\n\s+type: status", "", y)
# WLAN-Signal (sonst aus basis.yaml)
y = y.replace("\nsensor:\n", "\nsensor:\n  - platform: template\n    id: wlan_signal\n    lambda: return -55.0f;\n", 1)

# Ortssuche ohne HTTP
a = y.index("                  - http_request.get:")
rest = y[a:]
n = re.search(r"\n {0,16}\S", rest[1:])  # nächste Zeile mit weniger Einrückung
ende = a + 1 + n.start() if n else len(y)
y = y[:a] + "                  - lambda: id(ort_status) = 2;" + y[ende:]

y = y.replace("wifi.connected:", "lambda: return true;")

# Display und Touch
a, b = block("display")
d = y[a:b]
for key in ("model", "cs_pin", "dc_pin", "rotation", "buffer_size", "data_rate", "invert_colors"):
    d = re.sub(rf"\n    {key}: [^\n]*", "", d)
d = d.replace("platform: mipi_spi", "platform: sdl\n    dimensions:\n      width: 480\n      height: 320", 1)
y = y[:a] + d + y[b:]
a, b = block("touchscreen")
t = y[a:b]
t = re.sub(r"\n    (cs_pin|interrupt_pin|threshold): [^\n]*", "", t)
t = re.sub(r"\n    transform:\n(      [^\n]*\n)+", "\n", t)
t = re.sub(r"\n    calibration:\n(      [^\n]*\n)+", "\n", t)
t = t.replace("platform: xpt2046", "platform: sdl", 1)
y = y[:a] + t + y[b:]

# Aufzeichnung des Lichtverlaufs (sonst aus packages/app_schnittstelle.yaml)
y = y.replace("\nglobals:\n", "\nglobals:\n  - id: app_verlauf\n    type: std::array<int8_t, 288>\n"
              "    restore_value: false\n", 1)

zusatz = (Path(__file__).parent / "vorschau_e32_zusatz.yaml").read_text()
y = y.replace("\nscript:\n", "\nscript:\n" + zusatz, 1)
y = y.replace("      - script.execute: helligkeit_setzen\n",
              "      - script.execute: helligkeit_setzen\n      - delay: 1s\n      - script.execute: beispielwerte\n"
              "      - delay: 1s\n      - script.execute: rundgang\n", 1)
(ziel / "vorschau.yaml").write_text(y)
(ziel / "packages").mkdir(parents=True, exist_ok=True)
shutil.copy(projekt / "packages" / "ersteinrichtung.yaml", ziel / "packages" / "ersteinrichtung.yaml")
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
