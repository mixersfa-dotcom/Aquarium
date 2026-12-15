"""Strommessung der Lichtsteuerung: 11 x INA226 auf einer Platine (SMD, Hersteller bestückt).

Aufruf mit dem Python von KiCad (im Projektordner):
    C:/Users/49172/AppData/Local/Programs/KiCad/10.0/bin/python.exe pcb/strom_pcb.py

Die Platine sitzt in den Plus-Leitungen zwischen Sicherungsverteiler und LED-Streifen
(high-side). Je Kanal eine 2-polige Klemme: links EIN (von der Sicherung), rechts AUS
(zum Streifen). Dazwischen ein Shunt 20 mOhm (2512), daneben der INA226 (MSOP/VSSOP-10).

Aufbau (y nach unten, mm), 158 x 46 mm, 2 Lagen, 1 oz:
    y  7      Klemmen X1..X11, Raster 13 mm, Drahtöffnung zum oberen Rand
    y 7-15    Leistungsbahnen 3 mm (oben), vorgegeben, nicht vom Router
    y 15      Shunt R1..R11, Messleitungen (Kelvin) von der Unterkante der Pads
    y 24      INA226 U1..U11, Adresse 0x40 + Kanal - 1 über A1/A0 fest verdrahtet
    y 28-40   I2C-Bus, 3,3 V, Masse; Stecker J1 unten links (1:1 zu J5 der Lichtplatine)
Die Masse (GND) kommt nur über J1 von der Lichtplatine, die Platine führt keinen Laststrom gegen Masse.

INA226 (DGS/MSOP-10): 1 A1, 2 A0, 3 SDA, 4 SCL, 5 ALERT, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+.
Adresse = 0x40 + 4*A1 + A0 mit GND=0, VS=1, SDA=2, SCL=3 (Datenblatt Tabelle 6-2).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import *  # noqa

NAME = "strom"
ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAME)
BREITE, HOEHE = 158, 46
pl = Platine(NAME, BREITE, HOEHE, ORDNER)
F, B = pcbnew.F_Cu, pcbnew.B_Cu

KLEMME = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
INA = "Package_SO:MSOP-10_3x3mm_P0.5mm"
SHUNT = "Resistor_SMD:R_2512_6332Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"

ADR_PIN = ["GND", "+3V3", "SDA", "SCL"]          # Kodierung 0..3 für A0/A1

# ------------------------------------------------------------------ Befestigung
for i, (x, y) in enumerate(((4, 4), (BREITE - 4, 4), (4, HOEHE - 4), (BREITE - 4, HOEHE - 4)), 1):
    pl.loch("H%d" % i, x, y)

# ------------------------------------------------------------------ Kanäle 1..11
for k in range(1, 12):
    x = 11 + 13 * (k - 1)
    ein, aus = "K%d_EIN" % k, "K%d_AUS" % k
    nr = k - 1
    a1, a0 = ADR_PIN[nr // 4], ADR_PIN[nr % 4]
    # rot 180: Pad 2 links bei x, Pad 1 rechts bei x + 5,08, Drahtöffnung nach oben
    pl.teil("X%d" % k, KLEMME, x + 5.08, 7, rot=180, wert="Kanal %d EIN/AUS" % k, netze={"2": ein, "1": aus})
    pl.teil("R%d" % k, SHUNT, x + 2.54, 15, wert="20mR 1% 2W", netze={"1": ein, "2": aus})
    pl.teil("U%d" % k, INA, x + 2.54, 24, rot=90, wert="INA226 0x%02X" % (0x40 + nr),
            netze={"1": a1, "2": a0, "3": "SDA", "4": "SCL", "6": "+3V3", "7": "GND",
                   "8": aus, "9": aus, "10": ein})
    pl.teil("C%d" % k, C0603, x + 6.8, 24.5, rot=90, wert="100nF", netze={"1": "+3V3", "2": "GND"})

    # Leistungsweg (oben, 3 mm): Klemme -> Shunt-Pad, von oben in das Pad
    k_ein, k_aus = pl.pad("X%d" % k, 2), pl.pad("X%d" % k, 1)
    s_ein, s_aus = pl.pad("R%d" % k, 1), pl.pad("R%d" % k, 2)
    pl.spur(ein, [k_ein, (k_ein[0], 11), (s_ein[0], 11), (s_ein[0], s_ein[1] - 0.8)], 3.0, F)
    pl.spur(aus, [k_aus, (k_aus[0], 11), (s_aus[0], 11), (s_aus[0], s_aus[1] - 0.8)], 3.0, F)
    # Auch unten 3 mm von der Klemme bis kurz vor den Shunt, dort 3 Vias nach oben
    for kp, sp, n in ((k_ein, s_ein, ein), (k_aus, s_aus, aus)):
        pl.spur(n, [kp, (kp[0], 11), (sp[0], 11)], 3.0, B)
        for dx in (-0.9, 0.9):
            pl.via(n, sp[0] + dx, 11, 0.8, 0.4)

    # Messleitungen (Kelvin): von der Unterkante der Shunt-Pads zu IN+ / IN- / VBUS
    p10, p9, p8 = pl.pad("U%d" % k, 10), pl.pad("U%d" % k, 9), pl.pad("U%d" % k, 8)
    ya, yb = 19.0, 19.8
    pl.spur(ein, [(s_ein[0], s_ein[1] + 1.2), (s_ein[0], ya), (p10[0], ya), p10], 0.2, F)
    pl.spur(aus, [(s_aus[0], s_aus[1] + 1.2), (s_aus[0], yb), (p9[0], yb), p9], 0.2, F)
    pl.spur(aus, [(p8[0], yb), p8], 0.2, F)

    # A0 an Masse (U1, U5, U9): eigene Via unter Pin 2, sonst bleibt der Pin eine Flächeninsel
    if a0 == "GND":
        p2 = pl.pad("U%d" % k, 2)
        pl.spur("GND", [p2, (p2[0], 28.2)], 0.2, F)
        pl.via("GND", p2[0], 28.5, 0.6, 0.3)

    pl.text(x + 2.54, 1.6, "K%d" % k, 1.0)
    pl.text(x - 0.2, 12.9, "EIN", 0.8)
    pl.text(x + 5.3, 12.9, "AUS", 0.8)

# ------------------------------------------------------------------ Stecker, Pull-ups, Puffer
# J1 1:1 zu J5 der Lichtplatine: 1 GND, 2 3V3, 3 SCL, 4 SDA
pl.teil("J1", HDR4, 22, 42, rot=270, wert="I2C zur Lichtplatine J5",
        netze={"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"})
pl.teil("R20", R0603, 33, 41, rot=90, wert="4k7", netze={"1": "+3V3", "2": "SDA"})
pl.teil("R21", R0603, 36, 41, rot=90, wert="4k7", netze={"1": "+3V3", "2": "SCL"})
pl.teil("C20", C1206, 40, 41, rot=90, wert="10uF 16V", netze={"1": "+3V3", "2": "GND"})

pl.text(22, 37.6, "J1: GND 3V3 SCL SDA", 0.9)
pl.text(92, 42.5, "Strommessung Licht  Rev A  (11 x INA226, Shunt 20 mOhm, 0x40-0x4A)", 1.2)

# ------------------------------------------------------------------ Flächen
# Masse oben unterhalb der Leistungsbahnen, unten fast überall (Leistung unten nur bis y 12,5)
# Abstand 0,15 mm und volle Anbindung, damit die Fläche die feinen INA226-Pins (GND, A0/A1) erreicht
pl.flaeche("GND", F, pl.rechteck(0.5, 18, BREITE - 0.5, HOEHE - 0.5), abstand=0.15, minbreite=0.2, thermal=False,
           name="GND_oben")
pl.flaeche("GND", B, pl.rechteck(0.5, 14, BREITE - 0.5, HOEHE - 0.5), abstand=0.2, minbreite=0.2, name="GND_unten")

# ------------------------------------------------------------------ Netzklassen und Regeln
klassen = {
    "Default": dict(breite=0.2, abstand=0.15, via=0.6, bohrung=0.3),
    "LEISTUNG": dict(breite=3.0, abstand=0.15, via=0.8, bohrung=0.4),
}
muster = [("K*_EIN", "LEISTUNG"), ("K*_AUS", "LEISTUNG")]
# MSOP-10 hat 0,15 mm zwischen den Pads: Hersteller-Minimum 0,1 mm, daher 0,15 mm
regeln = {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
          "min_via_annular_width": 0.15, "min_copper_edge_clearance": 0.5, "min_hole_to_hole": 0.5}
pl.projekt_schreiben(klassen, muster, regeln)
print("gespeichert:", pl.speichern())

# Selbstprüfung: Adressen eindeutig und wie in packages/licht_strom.yaml (0x40..0x4A)
adressen = [0x40 + 4 * ADR_PIN.index(ADR_PIN[n // 4]) + ADR_PIN.index(ADR_PIN[n % 4]) for n in range(11)]
assert adressen == list(range(0x40, 0x4B)), adressen
