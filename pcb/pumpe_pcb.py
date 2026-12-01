"""Dosierpumpe: Platine 150 x 100 mm, 2 Lagen, Variante A (THT, zum Selbstlöten).

Aufruf mit dem Python von KiCad (im Projektordner):
    C:/Users/49172/AppData/Local/Programs/KiCad/10.0/bin/python.exe pcb/pumpe_pcb.py

Erzeugt pcb/pumpe/pumpe.kicad_pcb (platziert, Leistungsbahnen von Hand, GND als Fläche).
Die Signale routet pcb/routen.py mit Freerouting.

Vorgaben: Electrical Engineer (Netzklassen, Breiten) und doku/verkabelung-dosierpumpe.md.
Abweichungen von der Vorgabe (mit Grund):
  - Motorstecker Pin 1..4 = OB2, OB1, OA1, OA2 (statt OA1, OA2, OB1, OB2): so kreuzen sich die
    Leitungen nicht. Spulenpaare bleiben 1-2 und 3-4, die Drehrichtung ist je Kanal einstellbar.
  - Keine Lötbrücken für Treiber-Pin 5, kein R12 (R2 zieht EN_BUS schon hoch).
  - JP10 ist als 0-Ohm-Widerstand R13 ausgeführt (zum Auftrennen für den Hardware-Not-Aus).
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import *  # noqa

V = os.environ.get("VARIANTE", "A").upper()      # A = THT (Selbstlöten), B = SMD (Hersteller bestückt)
THT = V == "A"
NAME = "pumpe" if THT else "pumpe_smd"
ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAME)
pl = Platine(NAME, 150, 100, ORDNER)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
bt = familie(pl, THT)

# ------------------------------------------------------------------ Footprints (THT)
R_THT = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
C_DISC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
D_5A = "Diode_THT:D_DO-201AD_P15.24mm_Horizontal"
D_TVS = "Diode_THT:D_DO-15_P12.70mm_Horizontal"
XH2 = "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"
XH3 = "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"
XH4 = "Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical"
HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
HDR3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"

# ------------------------------------------------------------------ Eigene Footprints
# DevKitC V4: 2 x 19 Buchsen, Reihenabstand 25,4 mm. Lage: USB links, Antenne rechts.
# Obere Reihe = J2 (Pad 1..19, Pad 1 rechts am Antennenende), untere Reihe = J3 (Pad 20..38).
esp_pads = [(i, (19 - i) * 2.54, 0) for i in range(1, 20)] + \
           [(i + 19, (19 - i) * 2.54, 25.4) for i in range(1, 20)]
ESP = pl.eigenes_fp("ESP32_DevKitC_V4", esp_pads, rechteck=(-4, -3.5, 50, 29))
# TMC2209-Modul (BTT V1.3): links Pad 1..8, rechts Pad 9..16, jeweils von oben nach unten.
tmc_pads = [(i + 1, 0, i * 2.54) for i in range(8)] + [(i + 9, 12.7, i * 2.54) for i in range(8)]
# Step-down-Modul: IN+, IN-, OUT+, OUT- (Modul daneben, Anschluss über Draht)
sd_pads = [(1, 0, 0), (2, 0, 5.08), (3, 25.4, 0), (4, 25.4, 5.08)]

# ------------------------------------------------------------------ Befestigung
for i, (x, y) in enumerate(((4, 4), (146, 4), (4, 96), (146, 96)), 1):
    pl.loch("H%d" % i, x, y)

# ------------------------------------------------------------------ ESP32 (U1)
UX, UY = 10, 66
esp_netze = {
    # J2 (obere Reihe)
    1: "+3V3", 5: "NOTAUS", 6: "RS485_RX", 7: "STEP3", 8: "DIR2", 9: "STEP1", 10: "DIR1",
    11: "STEP2", 12: "RS485_TX", 14: "GND", 15: "EN_DRV", 19: "+5V",
    # J3 (untere Reihe, Pad 19 + n)
    20: "GND", 21: "LED_GPIO", 22: "SCL", 25: "SDA", 26: "GND", 27: "DIR4", 28: "STEP4",
    30: "UART_TX", 31: "UART", 32: "DIR3",
}
pl.teil("U1", ESP, UX, UY, wert="ESP32-DevKitC V4", netze=esp_netze)

# ------------------------------------------------------------------ TMC2209 (U2..U5), Motoren (M1..M4)
Y0 = 14
XS = [44, 70, 96, 122]
ms = {1: ("GND", "GND"), 2: ("+3V3", "GND"), 3: ("GND", "+3V3"), 4: ("+3V3", "+3V3")}
for n, x0 in enumerate(XS, 1):
    net = {1: "EN_BUS", 2: ms[n][0], 3: ms[n][1], 4: "UART", 7: "STEP%d" % n, 8: "DIR%d" % n,
           9: "+12V", 10: "GND", 11: "M%d_OB2" % n, 12: "M%d_OB1" % n, 13: "M%d_OA1" % n,
           14: "M%d_OA2" % n, 15: "+3V3", 16: "GND"}
    fp = pl.eigenes_fp("TMC2209_BTT_V1.3", tmc_pads, rechteck=(-2, -2.5, 14.7, 20.3))
    pl.teil("U%d" % (n + 1), fp, x0, Y0, wert="TMC2209 Kanal %d" % n, netze=net)
    # Adresspins MS1/MS2 an GND: kurzer Abgang nach links mit Via in die GND-Flächen
    for pn, pnet in ((2, ms[n][0]), (3, ms[n][1])):
        if pnet == "GND":
            pa = pl.pad("U%d" % (n + 1), pn)
            pl.spur("GND", [pa, (pa[0] - 2.8, pa[1])], 0.4)
            pl.via("GND", pa[0] - 2.8, pa[1], 0.6, 0.3)
    # Motorstecker rechts neben dem Treiber, senkrecht (Pin 1 oben)
    mnet = {1: "M%d_OB2" % n, 2: "M%d_OB1" % n, 3: "M%d_OA1" % n, 4: "M%d_OA2" % n}
    pl.teil("M%d" % n, XH4, x0 + 19.4, Y0 + 5.08, rot=270, wert="Motor %d" % n, netze=mnet)
    # Motorleitungen 0,8 mm von Treiber-Pin (rechte Spalte, Reihe 2..5) zum Stecker
    for k, pn in enumerate((11, 12, 13, 14), 1):
        a = pl.pad("U%d" % (n + 1), pn)
        b = pl.pad("M%d" % n, k)
        pl.spur("M%d_%s" % (n, ("OB2", "OB1", "OA1", "OA2")[k - 1]), [a, (a[0] + 2.0, a[1]), (b[0] - 2.0, b[1]), b] if abs(a[1] - b[1]) > 0.05 else [a, b], 0.8)
    # Elko 100 uF an VM: oberhalb des Steckers
    if THT:
        bt("C%d" % n, "C8", x0 + 17.6, Y0 - 3, wert="100uF 35V", netze={"1": "+12V", "2": "GND"})
    else:   # SMD: 100 uF / 25 V, 6,3 x 7,7 mm, im Spalt zwischen den Treibern
        pl.teil("C%d" % n, "Capacitor_SMD:CP_Elec_6.3x7.7", x0 + 19.4, Y0 - 3, wert="100uF 25V",
                netze={"1": "+12V", "2": "GND"})
    # +12 V: Stichleitung 1,0 mm von VM-Pin senkrecht zur Schiene, Abzweig zum Elko
    vm = pl.pad("U%d" % (n + 1), 9)
    pl.spur("+12V", [vm, (vm[0], 7)], 1.0)
    pl.spur("+12V", [(vm[0], Y0 - 3), pl.pad("C%d" % n, 1)], 1.0)

# ------------------------------------------------------------------ Eingang und Leistungsteil
pl.teil("F1", "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open", 9, 34, rot=90,
        wert="3A traege", netze={"1": "+12V_IN", "2": "+12V_F"})
pl.teil("X1", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", 9, 40,
        rot=270, wert="12V", netze={"1": "+12V_IN", "2": "GND"})
bt("D1", "D5A", 34, 12, rot=180, wert="SB560" if THT else "SS54", netze={"1": "+12V", "2": "+12V_F"})
bt("C5", "C10", 34, 21, wert="470uF 35V", netze={"1": "+12V", "2": "GND"})
bt("D3", "DTVS", 26, 21, rot=270, wert="P6KE15A" if THT else "SMBJ15A", netze={"1": "+12V", "2": "GND"})
if THT:
    sd = pl.eigenes_fp("Stepdown_Modul", sd_pads, rechteck=(-3, -3, 28.4, 8))
    pl.teil("U6", sd, 20, 45, wert="Step-down 5,3V", netze={"1": "+12V", "2": "GND", "3": "+5V_SD", "4": "GND"})
    vin_pad = pl.pad("U6", 1)
else:
    buck(pl, 20, 50, "+12V", "GND", "+5V_SD")
    vin_pad = pl.pad("C11", 1)
D2X = 66 if THT else 78
bt("D2", "D3A", D2X, 45, rot=180, wert="1N5822" if THT else "SS34", netze={"1": "+5V", "2": "+5V_SD"})

# +12 V Eingang, Sicherung, Diode (Breite 1,5 mm), Schiene zu den Treibern
pl.spur("+12V_IN", [pl.pad("X1", 1), pl.pad("F1", 1)], 1.5)
pl.spur("+12V_F", [pl.pad("F1", 2), pl.pad("D1", 2)], 1.5)
k1 = pl.pad("D1", 1)
pl.spur("+12V", [k1, (k1[0], 7), (XS[3] + 12.7, 7)], 1.5)
pl.spur("+12V", [k1, pl.pad("C5", 1)], 1.5)
pl.spur("+12V", [pl.pad("C5", 1), pl.pad("D3", 1)], 1.5)
# 12 V zum Step-down (0,8 mm)
c5 = pl.pad("C5", 1)
pl.spur("+12V", [(c5[0], c5[1]), (c5[0], vin_pad[1]), vin_pad], 0.8)
if not THT:
    pl.spur("+12V", [vin_pad, pl.pad("C10", 1)], 0.8)
# 5 V: Step-down -> Diode -> Stamm zum ESP32 (0,8 mm)
if THT:
    pl.spur("+5V_SD", [pl.pad("U6", 3), pl.pad("D2", 2)], 0.8)
k2 = pl.pad("D2", 1)
e5 = pl.pad("U1", 19)
pl.spur("+5V", [k2, (k2[0], 61), (e5[0], 61), e5], 0.8)

# Entkopplung am 5-V-Pin des ESP32
bt("C8", "C100n", e5[0] + 6, 61, rot=90, wert="100nF", netze={"1": "+5V", "2": "GND"})
bt("C9", "C5", e5[0] + 12, 61, rot=90, wert="22uF 16V", netze={"1": "+5V", "2": "GND"})

# ------------------------------------------------------------------ Logik rechts
u7 = pl.eigenes_fp  # Platzhalter, DIP-14 kommt aus der Bibliothek
if THT:
    pl.teil("U7", "Package_DIP:DIP-14_W7.62mm", 96, 64, wert="74AHCT125",
            netze={"1": "GND", "2": "LED_GPIO", "3": "LED_BUF", "4": "GND", "5": "GND", "7": "GND",
                   "9": "GND", "10": "GND", "12": "GND", "13": "GND", "14": "+5V"})
    v7 = pl.pad("U7", 14)
else:
    # 74AHCT1G125: 1 OE#, 2 A, 3 GND, 4 Y, 5 VCC
    pl.teil("U7", "Package_TO_SOT_SMD:SOT-23-5", 100, 66, wert="74AHCT1G125",
            netze={"1": "GND", "2": "LED_GPIO", "3": "GND", "4": "LED_BUF", "5": "+5V"})
    v7 = pl.pad("U7", 5)
pl.spur("+5V", [(v7[0], 61), v7], 0.8)
bt("C15", "C100n", 110, 61, rot=90, wert="100nF", netze={"1": "+5V", "2": "GND"})
c15p = pl.pad("C15", 1)
pl.spur("+5V", [(k2[0], 61), (c15p[0], 61), c15p], 0.8)
# Pull-down am Pegelwandler-Eingang: WS2812 bleiben beim Reset ruhig
bt("R14", "R", 122, 70, wert="100k", netze={"1": "LED_GPIO", "2": "GND"})
pl.teil("JP1", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", 90, 72, rot=90, wert="JP1 ohne U7 bruecken",
        netze={"1": "LED_GPIO", "2": "LED_BUF"})

# Widerstände (Reihe y = 53)
bt("R2", "R", 70, 53, wert="10k", netze={"1": "+3V3", "2": "EN_BUS"})
bt("R13", "R", 86, 53, wert="0R (JP10)", netze={"1": "EN_DRV", "2": "EN_BUS"})
bt("R4", "R", 102, 53, wert="10k", netze={"1": "+3V3", "2": "NOTAUS_SW"})
bt("R5", "R", 118, 53, wert="1k", netze={"1": "NOTAUS_SW", "2": "NOTAUS"})
bt("R3", "R", 118, 47, wert="330", netze={"1": "LED_BUF", "2": "LED_DIN"})
bt("R1", "R", 22, 84, wert="1k", netze={"1": "UART_TX", "2": "UART"})
bt("C7", "C100n", 136, 53, rot=90, wert="100nF", netze={"1": "NOTAUS", "2": "GND"})

# Steckerleiste unten (y = 92)
pl.teil("J2", HDR4, 70, 92, rot=270, wert="OLED", netze={"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"})
pl.teil("J3", HDR4, 84, 92, rot=270, wert="RTC", netze={"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"})
pl.teil("J4", XH3, 98, 92, wert="LEDs", netze={"1": "+5V", "2": "LED_DIN", "3": "GND"})
bt("C6", "C63", 111, 85, rot=90, wert="220uF 10V", netze={"1": "+5V", "2": "GND"})
pl.teil("J5", XH2, 116, 92, wert="Not-Aus", netze={"1": "NOTAUS_SW", "2": "GND"})
pl.teil("J6", HDR3, 130, 92, rot=270, wert="RS485", netze={"1": "RS485_TX", "2": "RS485_RX", "3": "GND"})
pl.teil("J7", XH2, 137, 92, wert="Not-Aus 2 (Hardware)", netze={"1": "EN_DRV", "2": "EN_BUS"})

# ------------------------------------------------------------------ Beschriftung
pl.text(80, 87, "J3 RTC: GND VCC SCL SDA - ZS-042 hat umgekehrte Reihenfolge!", 1.0)
pl.text(75, 98, "Dosierpumpe  Rev A  (%s)" % ("THT" if THT else "SMD"), 1.5)
pl.text(9, 49.5, "12V IN", 1.2)
for n, x0 in enumerate(XS, 1):
    pl.text(x0 + 6, Y0 - 9, "K%d" % n, 1.5)

# ------------------------------------------------------------------ GND-Flächen
rand = pl.rechteck(0.5, 0.5, 149.5, 99.5)
pl.flaeche("GND", F, rand, abstand=0.3, name="GND_oben", thermal_spalt=0.2, speiche=0.35)
pl.flaeche("GND", B, rand, abstand=0.3, name="GND_unten", thermal_spalt=0.2, speiche=0.35)

# ------------------------------------------------------------------ Netzklassen und Regeln
klassen = {
    "Default": dict(breite=0.25, abstand=0.2, via=0.6, bohrung=0.3),
    # Hand verlegt wird 1,5 mm; was der Autorouter selbst dazulegt, ist in B (SMD-Pads) 0,5 mm schmal
    "PWR12": dict(breite=1.5 if THT else 0.5, abstand=0.5 if THT else 0.3, via=0.8, bohrung=0.4),
    "MOTOR": dict(breite=0.8, abstand=0.3, via=0.8, bohrung=0.4),
    "PWR5": dict(breite=0.8 if THT else 0.5, abstand=0.3, via=0.8, bohrung=0.4),
    "PWR3V3": dict(breite=0.4, abstand=0.2, via=0.6, bohrung=0.3),
}
muster = [("+12V*", "PWR12"), ("M?_O*", "MOTOR"), ("+5V*", "PWR5"), ("+3V3", "PWR3V3")]
regeln = {"min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
          "min_via_annular_width": 0.15, "min_copper_edge_clearance": 0.5, "min_hole_to_hole": 0.5}
pl.projekt_schreiben(klassen, muster, regeln)
print("gespeichert:", pl.speichern())
