[Deutsch](README.md) | **English**

# Preview images

The images of the two touch displays come from the **real firmware**: the
interface is built with ESPHome `host` in an SDL window on the PC
(without radio, with sample values) and photographed. What you see here
is therefore also what the device shows, except for the time and the sample values.
Tools in `host/`, see "Regenerating".

Sample values: channel 1 iron 1.2 of 2.0 ml, channel 2 NPK reached, channel 3
manganese currently dosing, channel 4 potassium above the upper limit (on the 4.3B) or
switched off (on the E32R40T).

## Touch display Waveshare 4.3B (800 × 480)

| File | Page |
|---|---|
| `display43b_start.png` | Start page |
| `display43b_start_notaus.png` | Start page with active emergency stop, channel 4 switched off |
| `display43b_dosierung.png` | Dosing |
| `display43b_kanalmenue.png` | Channel menu |
| `display43b_einrichten.png` | Setup wizard, step 2 |
| `display43b_duenger.png` | Fertiliser from list |
| `display43b_rueckfrage.png` | Confirmation "Activate channel?" |
| `display43b_kalibrieren.png` | Speed and calibration |
| `display43b_flasche.png` | Change bottle, prime, empty the tube |
| `display43b_entleeren.png` | Question before emptying the tube |
| `display43b_einschleichen.png` | Ramp-in: state, restart, duration, threshold |
| `display43b_schlauch.png` | Tube change: state, changed, interval, advance notice |
| `display43b_schlauch_hinweis.png` | Tube change: reminder window on the start page |
| `display43b_licht.png` | Light |
| `display43b_lichtkanal.png` | Settings of a light channel |
| `display43b_mond.png` | Moonlight |
| `display43b_tageslicht.png` | Daylight |
| `display43b_wassermenge.png` | Net water volume with effect per channel (draft as HTML) |
| `display43b_optionen.png` | Options |
| `display43b_hilfe.png` | Help with QR code |
| `display43b_tastatur.png` | Keyboard (weather location) |
| `display43b_erst_*.png` (10 images) | Initial setup: welcome, Wi-Fi, password, weather location, aquarium, dosing channels, light channels, light-on, calibrate, done |
| `display43b_gewitter.png`, `display43b_eingewoehnung.png`, `display43b_profile.png`, `display43b_farbtemperatur.png`, `display43b_verlauf24.png`, `display43b_urlaub.png`, `display43b_kopieren.png`, `display43b_gruppen.png`, `display43b_standschutz.png` | further programmes (thunderstorm, acclimatisation, profiles, colour temperature, 24 h history, holiday, copy, groups, standstill protection) |

## Touch display E32R40T (480 × 320)

| File | Page |
|---|---|
| `e32r40t_start.png` | Start page with moon phase |
| `e32r40t_dosierung.png` | Dosing |
| `e32r40t_kanalmenue.png` | Channel menu |
| `e32r40t_rueckfrage.png` | Confirmation "Activate channel?" |
| `e32r40t_tageslicht.png` | Daylight |
| `e32r40t_wassermenge.png` | Options > Aquarium with water volume and confirmation (draft as HTML) |
| `e32r40t_kalibrieren.png` | Speed and calibration |
| `e32r40t_flasche.png` | Change bottle, prime, empty the tube |
| `e32r40t_entleeren.png` | Question before emptying the tube |
| `e32r40t_einschleichen.png` | Ramp-in: state, restart, duration, threshold |
| `e32r40t_schlauch.png` | Tube change: state, changed, interval, advance notice |
| `e32r40t_schlauch_hinweis.png` | Tube change: reminder window on the start page |
| `e32r40t_hilfe.png` | Help with QR code |
| `e32r40t_duenger.png` | Fertiliser from list |
| `e32r40t_erst_*.png` (10 images) | Initial setup: welcome, Wi-Fi, password, weather location, aquarium, dosing channels, light channels, light-on, calibrate, done |
| `e32r40t_gewitter.png`, `e32r40t_eingewoehnung.png`, `e32r40t_profile.png`, `e32r40t_farbtemperatur.png`, `e32r40t_verlauf24.png`, `e32r40t_urlaub.png`, `e32r40t_kopieren.png`, `e32r40t_gruppen.png`, `e32r40t_standschutz.png` | further programmes |
| `e32r40t_licht_mehr.png` | Light > More |

## OLED of the dosing pump (128 × 64, two-colour yellow/blue)

Drawn pixel-exact with the firmware font (Roboto 11 px), enlarged
6×. On the two-colour 0.96" module the top 16 rows are fixed
yellow (state, time), the bottom 48 blue (channels).

| File | State |
|---|---|
| `oled_uebersicht.png` | all states at a glance |
| `oled_normal.png` | ready |
| `oled_dosiert.png` | channel 3 dosing (highlighted), channel 4 off |
| `oled_notaus.png` | emergency stop |
| `oled_keinezeit.png` | no valid time |
| `oled_schlauch.png` | tube change due on channel 2 |
| `oled_grosse_mengen.png` | edge case large amounts (100.00 / 150.00 ml fits) |

## Regenerating

- Touch displays (Linux, needs ESPHome, `libsdl2-dev`, `xvfb`, `imagemagick`):
  `doku/vorschau/host/erzeugen.sh` from the project folder. Another
  ESPHome command can be passed as an argument. New pages or other
  sample values: `host/vorschau_43b.yaml` or `host/vorschau_e32_zusatz.yaml`
  (script `rundgang`, each page reports with "SEITE name" in the log).
- OLED: from the project folder `python doku/vorschau/quellen/oled.py`
  (needs the Roboto font, which is under `.esphome/font/` after compiling).

The images `*_kopieren`, `*_gruppen`, `*_standschutz` (2026-12-24), `*_flasche`, `*_entleeren` (2026-12-30) and `*_einschleichen`, `*_kalibrieren`, `*_schlauch*` (2026-12-31) were made on a PC without SDL:
E32 from the real drawing code, 4.3B reconstructed from the page description.
They will be replaced on the next run of `host/erzeugen.sh`.
