"""Lichtsteuerung: Platine 160 x 100 mm, 2 Lagen, 2 oz Kupfer, Variante A (THT).

Aufruf mit dem Python von KiCad (im Projektordner):
    C:/Users/49172/AppData/Local/Programs/KiCad/10.0/bin/python.exe pcb/licht_pcb.py

Aufbau von oben nach unten (y nach unten, mm):
    y  7      Klemmen X1..X11 (LED-Minus), Raster 13,2 mm
    y 7-24    Drain-Bahnen 3 mm (oben und unten), am Pad 1,5 mm
    y 24      MOSFETs Q1..Q11 (TO-220), Source nach unten in die Masseschiene
    y 28-45   PGND-Schiene: Fläche oben und unten, auf der Unterseite ohne Leiterbahnen/Vias
    y 48-58   Gate-Widerstände (100 Ohm, 10 kOhm) je Kanal
    y 50-100  Logik: ESP32 (gesteckt), Step-down, Dioden, 12-V-Eingang für den Step-down
GND (Logik) und PGND (Leistung) sind getrennte Flächen, verbunden nur über NT1 an X12.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import *  # noqa

V = os.environ.get("VARIANTE", "A").upper()      # A = THT (Selbstlöten), B = SMD (Hersteller bestückt)
THT = V == "A"
NAME = "licht" if THT else "licht_smd"
ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAME)
pl = Platine(NAME, 160, 100, ORDNER)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
bt = familie(pl, THT)

R_THT = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
KLEMME = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
TO220 = "Package_TO_SOT_THT:TO-220-3_Vertical"
HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"

esp_pads = [(i, (19 - i) * 2.54, 0) for i in range(1, 20)] + \
           [(i + 19, (19 - i) * 2.54, 25.4) for i in range(1, 20)]
ESP = pl.eigenes_fp("ESP32_DevKitC_V4", esp_pads, rechteck=(-4, -3.5, 50, 29))
sd_pads = [(1, 0, 0), (2, 0, 5.08), (3, 25.4, 0), (4, 25.4, 5.08)]

# ------------------------------------------------------------------ Befestigung
for i, (x, y) in enumerate(((4, 52), (156, 52), (4, 96), (156, 96)), 1):
    pl.loch("H%d" % i, x, y)
# PGND-Einspeisung: Ringkabelschuh M4 an beiden Enden der Schiene
for ref, x in (("X12", 6), ("X13", 154)):
    f = pl.teil(ref, "MountingHole:MountingHole_4.3mm_M4_Pad_Via", x, 36, wert="PGND M4",
                netze={"1": "PGND"})
    f.Reference().SetVisible(False)

# ------------------------------------------------------------------ Kanäle 1..11
XK = [14 + 13.2 * i for i in range(11)]
GPIO = {1: 16, 2: 17, 3: 18, 4: 19, 5: 21, 6: 22, 7: 23, 8: 25, 9: 26, 10: 27, 11: 32}
for k in range(1, 12):
    x = XK[k - 1]
    d, g, gio = "LEDM_K%d" % k, "G%d" % k, "G%d_IO" % k
    # rot 180: Drahtöffnung zeigt zum oberen Plattenrand (Kabel kommen von außen)
    pl.teil("X%d" % k, KLEMME, x + 5.08, 7, rot=180, wert="LED- Kanal %d" % k, netze={"1": d, "2": d})
    if THT:
        pl.teil("Q%d" % k, TO220, x, 24, wert="IRLB8721", netze={"1": g, "2": d, "3": "PGND"})
        gx, gy, sx, sy = x, 24, x + 5.08, 24
        bt("R%d" % (20 + k), "R", x + 3, 58.16, rot=90, wert="220R", netze={"1": gio, "2": g})
        bt("R%d" % (40 + k), "R", x - 3, 48, rot=90, wert="10k", netze={"1": g, "2": "PGND"})
        for lage in (F, B):
            pl.spur(d, [(x, 7), (x + 5.08, 7)], 3.0, lage)
            pl.spur(d, [(x + 2.54, 7), (x + 2.54, 19)], 3.0, lage)
            pl.spur(d, [(x + 2.54, 19), (x + 2.54, 24)], 1.5, lage)
            pl.spur("PGND", [(sx, sy), (sx, 30)], 1.5, lage)
        pl.spur(g, [(gx, gy), (gx, 48), (x - 3, 48)], 0.3, F)
        pl.spur(g, [(gx, 48), (x + 3, 48)], 0.3, F)
    else:
        # IRLR8721 im DPAK, Drain-Fahne nach oben, Gate/Source nach unten. Drain-Kupfer als Fläche, oben und unten.
        pl.teil("Q%d" % k, "Package_TO_SOT_SMD:TO-252-2", x + 2.54, 19, rot=90, wert="IRLR8721",
                netze={"1": g, "2": d, "3": "PGND"})
        gx, gy = pl.pad("Q%d" % k, 1)
        sx, sy = pl.pad("Q%d" % k, 3)
        tab = pl.pad("Q%d" % k, 2)
        for lage in (F, B):
            pl.spur(d, [(x, 7), (x + 5.08, 7)], 3.0, lage)
            pl.spur(d, [(x + 2.54, 7), (x + 2.54, tab[1])], 3.0, lage)
            pl.flaeche(d, lage, pl.rechteck(x - 3.4, 8.2, x + 8.5, 21.8), abstand=0.5, minbreite=0.3,
                       thermal=False, name="Drain_K%d_%s" % (k, "o" if lage == F else "u"))
        for vx in (x + 1.0, x + 4.1, x + 7.2):
            pl.via(d, vx, 10.0, 0.8, 0.4)
        pl.spur("PGND", [(sx, sy), (sx, 30)], 1.5, F)
        pl.spur("PGND", [(sx - 2.4, 29.5), (sx + 2.4, 29.5)], 1.5, F)
        for dv in (-2.4, 0.0, 2.4):          # drei Vias je Kanal in die durchgehende Unterseite
            pl.via("PGND", sx + dv, 29.5, 0.8, 0.4)
        bt("R%d" % (20 + k), "R", x + 3, 58.16, rot=90, wert="220R", netze={"1": gio, "2": g})
        bt("R%d" % (40 + k), "R", x - 3, 48, rot=90, wert="10k", netze={"1": g, "2": "PGND"})
        # 10k-Widerstand: Pad 2 (PGND) in die Fläche führen
        r4 = pl.pad("R%d" % (40 + k), 2)
        pl.spur("PGND", [r4, (r4[0], 42)], 0.5, F)
        r41 = pl.pad("R%d" % (40 + k), 1)
        pl.spur(g, [(gx, gy), (gx, r41[1]), r41], 0.3, F)

# ------------------------------------------------------------------ ESP32, Step-down, Dioden
esp_netze = {
    # J2 (Pad 1..19): 1 = 3V3, 7 = IO32, 9 = IO25, 10 = IO26, 11 = IO27, 12 = IO14, 14 GND, 15 = IO13, 19 5V
    1: "+3V3", 7: "G11_IO", 9: "G8_IO", 10: "G9_IO", 11: "G10_IO", 12: "SCL", 14: "GND", 15: "SDA", 19: "+5V",
    # J3 (Pad 20..38): 1 GND, 2 IO23, 3 IO22, 6 IO21, 7 GND, 8 IO19, 9 IO18, 11 IO17, 12 IO16
    20: "GND", 21: "G7_IO", 22: "G6_IO", 25: "G5_IO", 26: "GND", 27: "G4_IO", 28: "G3_IO",
    30: "G2_IO", 31: "G1_IO",
}
pl.teil("U1", ESP, 56, 92, rot=180, wert="ESP32-DevKitC V4", netze=esp_netze)
if THT:
    sd = pl.eigenes_fp("Stepdown_Modul", sd_pads, rechteck=(-3, -8, 28.4, 3))
    pl.teil("U6", sd, 118, 82, rot=180, wert="Step-down 5,3V",
            netze={"1": "+12V_SD", "2": "GND", "3": "+5V_SD", "4": "GND"})
    bt("D3", "D1A", 122, 86, wert="1N5819", netze={"1": "+12V_SD", "2": "+12V_SD_IN"})
else:
    buck(pl, 92, 78, "+12V_SD", "GND", "+5V_SD")
    bt("D3", "D1A", 128, 84, wert="SS14", netze={"1": "+12V_SD", "2": "+12V_SD_IN"})
bt("D4", "D3A", 72, 82, wert="1N5822" if THT else "SS34", netze={"1": "+5V", "2": "+5V_SD"})
pl.teil("X14", KLEMME, 140, 92, wert="12V Step-down", netze={"1": "+12V_SD_IN"})
bt("C8", "C100n", 66, 90, rot=90, wert="100nF", netze={"1": "+5V", "2": "GND"})
# J5: I2C zu den 11 INA226-Modulen der Strommessung (2026-12-14). SDA = IO13, SCL = IO14.
# Pull-ups sitzen auf den Modulen (nur an einem Modul bestückt lassen).
pl.teil("J5", HDR4, 66, 66, wert="I2C Strom", netze={"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"})
bt("C9", "C5", 62, 90, rot=90, wert="22uF 16V", netze={"1": "+5V", "2": "GND"})
# Net-Tie: einziger Übergang von PGND (oben) nach GND (unten), direkt an X12
pl.teil("NT1", "NetTie:NetTie-2_SMD_Pad2.0mm", 5, 46.5, rot=270, wert="NT1", netze={"1": "PGND", "2": "GND"})

pl.text(70, 62.5, "J5 I2C: GND 3V3 SCL SDA", 0.9)
pl.text(80, 98, "Lichtsteuerung  Rev A  (%s, 2 oz)" % ("THT" if THT else "SMD"), 1.5)
pl.text(60, 3, "LED-Minus (K1..K11) - Plus ueber Sicherungsverteiler", 1.2)
pl.text(78, 33, "PGND (Leistungsmasse) - 27,5 A", 1.5)

# ------------------------------------------------------------------ Flächen
# PGND: oben und unten 28..45 mm. GND (Logik): 48..99,5 mm. 3 mm Spalt dazwischen.
pl.flaeche("PGND", F, pl.rechteck(0.5, 28, 159.5, 45), abstand=0.5, minbreite=0.3, name="PGND_oben",
           thermal_spalt=0.3, speiche=0.8)
pl.flaeche("PGND", B, pl.rechteck(0.5, 28, 159.5, 45), abstand=0.5, minbreite=0.3, name="PGND_unten",
           thermal_spalt=0.3, speiche=0.8)
pl.flaeche("GND", F, pl.rechteck(0.5, 48.3, 159.5, 99.5), abstand=0.5, minbreite=0.3, name="GND_oben",
           thermal_spalt=0.3, speiche=0.5)
pl.flaeche("GND", B, pl.rechteck(0.5, 48.3, 159.5, 99.5), abstand=0.5, minbreite=0.3, name="GND_unten",
           thermal_spalt=0.3, speiche=0.5)
# Sperrbereich Unterseite: keine Leiterbahnen und Vias in der Schiene (Fläche bleibt durchgehend)
sp = pcbnew.ZONE(pl.board)
sp.SetIsRuleArea(True)
sp.SetLayer(B)
sp.SetDoNotAllowTracks(True)
sp.SetDoNotAllowVias(True)
sp.SetDoNotAllowPads(False)
sp.SetDoNotAllowZoneFills(False)
sp.SetDoNotAllowFootprints(False)
ol = sp.Outline()
ol.NewOutline()
for (x, y) in pl.rechteck(0.5, 31.6, 159.5, 46):
    ol.Append(MM(x), MM(y))
sp.SetZoneName("keine_Leiterbahnen_unten")
pl.board.Add(sp)

# ------------------------------------------------------------------ Netzklassen (2 oz)
klassen = {
    "Default": dict(breite=0.3 if THT else 0.25, abstand=0.25 if THT else 0.2, via=0.6, bohrung=0.3),
    "DRAIN": dict(breite=1.5, abstand=0.5, via=0.8, bohrung=0.4),
    "PGND": dict(breite=1.5, abstand=0.5, via=0.8, bohrung=0.4),
    "PWR12_SD": dict(breite=0.8 if THT else 0.5, abstand=0.5 if THT else 0.3, via=0.8, bohrung=0.4),
    "PWR5": dict(breite=0.8 if THT else 0.5, abstand=0.3, via=0.8, bohrung=0.4),
}
muster = [("LEDM_K*", "DRAIN"), ("PGND", "PGND"), ("+12V_SD*", "PWR12_SD"), ("+5V*", "PWR5")]
regeln = {"min_clearance": 0.25 if THT else 0.2, "min_track_width": 0.25 if THT else 0.2, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
          "min_via_annular_width": 0.15, "min_copper_edge_clearance": 0.5, "min_hole_to_hole": 0.5}
pl.projekt_schreiben(klassen, muster, regeln)
print("gespeichert:", pl.speichern())
