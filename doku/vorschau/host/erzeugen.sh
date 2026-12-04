#!/bin/bash
# Vorschaubilder beider Touch-Displays aus der echten Firmware erzeugen.
#
# Die Oberfläche wird mit ESPHome "host" und einem SDL-Fenster auf dem PC
# gebaut (ohne Funk, mit Beispielwerten) und unter Xvfb fotografiert.
# Die Bilder landen in doku/vorschau/.
#
# Braucht: ESPHome, SDL2 (libsdl2-dev), Xvfb und ImageMagick (import).
# Aufruf:  doku/vorschau/host/erzeugen.sh [esphome-befehl]
set -e
HIER=$(cd "$(dirname "$0")" && pwd)
PROJEKT=$(cd "$HIER/../../.." && pwd)
ESPHOME=${1:-esphome}
BAU=${TMPDIR:-/tmp}/aquarium-vorschau

python3 "$HIER/erzeugen_43b.py" "$PROJEKT" "$BAU/43b"
(cd "$BAU/43b" && $ESPHOME compile vorschau.yaml)
python3 "$HIER/fotos.py" "$BAU/43b/.esphome/build/vorschau-43b/.pioenvs/vorschau-43b/program" \
  "$HIER/.." 800x480 display43b_

python3 "$HIER/erzeugen_e32.py" "$PROJEKT" "$BAU/e32"
(cd "$BAU/e32" && $ESPHOME compile vorschau.yaml)
python3 "$HIER/fotos.py" "$BAU/e32/.esphome/build/aquarium-display/.pioenvs/aquarium-display/program" \
  "$HIER/.." 480x320 e32r40t_
