"""Zeichnet den Schaltplan der Dosierpumpe im klassischen CAD-Stil (wie in Eagle):
Rahmen mit Schriftfeld, Bauteilsymbole, Netze, Versorgungssymbole. Ergebnis ist ein echter
KiCad-Schaltplan (pcb/pumpe/pumpe.kicad_sch).

Die Netze werden direkt aus der gerouteten Platine gelesen. Schaltplan und Platine passen
deshalb immer zusammen.

    C:/Users/49172/AppData/Local/Programs/KiCad/10.0/bin/python.exe pcb/schaltplan_pumpe.py
"""
import os
import uuid

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HIER, "pumpe", "pumpe_geroutet.kicad_pcb")
ZIEL = os.path.join(HIER, "pumpe", "pumpe.kicad_sch")

brett = pcbnew.LoadBoard(PCB)
NETZ, WERT = {}, {}
for fp in brett.GetFootprints():
    ref = fp.GetReference()
    WERT[ref] = fp.GetValue()
    for pad in fp.Pads():
        if pad.GetNumber():
            NETZ[(ref, pad.GetNumber())] = pad.GetNetname()

VERSORGUNG = {"+12V", "+5V", "+3V3", "GND"}
WURZEL = str(uuid.uuid5(uuid.NAMESPACE_DNS, "aquarium-pumpe-sch"))
_zaehler = [0]


def uid():
    _zaehler[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "aq-%d" % _zaehler[0]))


def g(v):
    """auf das 1,27-mm-Raster legen"""
    return round(round(v / 1.27) * 1.27, 2)


# ------------------------------------------------------------------ Symbole
SYMBOLE = {}
FONT = "(effects (font (size 1.27 1.27)))"


def linie(*p, w=0.254):
    return "(polyline (pts %s) (stroke (width %s) (type default)) (fill (type none)))" % (
        " ".join("(xy %s %s)" % q for q in p), w)


def rechteck(x0, y0, x1, y1, fuell="none"):
    return "(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type %s)))" % (
        x0, y0, x1, y1, fuell)


def pin(nummer, x, y, winkel, laenge=2.54, name="~", art="passive"):
    return '(pin %s line (at %s %s %s) (length %s) (name "%s" %s) (number "%s" %s))' % (
        art, round(x, 2), round(y, 2), winkel, laenge, name, FONT, nummer, FONT)


def symbol(name, grafik, pins, nummern=False, namen=False, power=False):
    kopf = '(symbol "aq:%s"' % name
    if power:
        kopf += " (power)"
    if not nummern:
        kopf += " (pin_numbers (hide yes))"
    if not namen:
        kopf += " (pin_names (hide yes))"
    else:
        kopf += " (pin_names (offset 0.762))"
    kopf += ' (exclude_from_sim no) (in_bom %s) (on_board yes)' % ("no" if power else "yes")
    for p, v in (("Reference", "#PWR" if power else "X"), ("Value", name), ("Footprint", ""), ("Datasheet", "")):
        kopf += ' (property "%s" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (p, v)
    SYMBOLE[name] = kopf + ' (symbol "%s_0_1" %s) (symbol "%s_1_1" %s))' % (name, " ".join(grafik), name, " ".join(pins))


# Zweipole: horizontal (Pin-Enden bei -5,08 / +5,08) und vertikal (oben +5,08)
symbol("R_H", [rechteck(-2.54, 1.016, 2.54, -1.016)], [pin(1, -5.08, 0, 0), pin(2, 5.08, 0, 180)])
symbol("R_V", [rechteck(-1.016, 2.54, 1.016, -2.54)], [pin(1, 0, 5.08, 270), pin(2, 0, -5.08, 90)])
symbol("C_V", [linie((-2.032, 0.635), (2.032, 0.635), w=0.508), linie((-2.032, -0.635), (2.032, -0.635), w=0.508)],
       [pin(1, 0, 3.81, 270, 3.175), pin(2, 0, -3.81, 90, 3.175)])
symbol("CP_V", [rechteck(-2.032, 1.016, 2.032, 0.508), rechteck(-2.032, -0.508, 2.032, -1.016, "outline"),
                linie((-2.286, 2.286), (-1.27, 2.286)), linie((-1.778, 2.794), (-1.778, 1.778))],
       [pin(1, 0, 3.81, 270, 2.794), pin(2, 0, -3.81, 90, 2.794)])
# Diode: Anode (2) links, Kathode (1) rechts
symbol("D_H", [linie((-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)), linie((1.27, 1.27), (1.27, -1.27)),
               linie((-1.27, 0), (1.27, 0))], [pin(2, -3.81, 0, 0), pin(1, 3.81, 0, 180)])
symbol("TVS_V", [linie((-1.27, -1.27), (1.27, -1.27), (0, 1.27), (-1.27, -1.27)),
                 linie((-1.778, 0.762), (-1.27, 1.27), (1.27, 1.27), (1.778, 1.778))],
       [pin(1, 0, 3.81, 270), pin(2, 0, -3.81, 90)])
symbol("F_H", [rechteck(-2.54, 1.016, 2.54, -1.016), linie((-2.54, 0), (2.54, 0))],
       [pin(1, -5.08, 0, 0), pin(2, 5.08, 0, 180)])
symbol("JP_H", ["(circle (center -1.27 0) (radius 0.635) (stroke (width 0.254) (type default)) (fill (type none)))",
                "(circle (center 1.27 0) (radius 0.635) (stroke (width 0.254) (type default)) (fill (type none)))"],
       [pin(1, -5.08, 0, 0, 3.175), pin(2, 5.08, 0, 180, 3.175)])
# Versorgungssymbole
symbol("GND", [linie((-1.905, -2.54), (1.905, -2.54), w=0.508), linie((0, 0), (0, -2.54))],
       [pin(1, 0, 0, 270, 0, "GND", "power_in")], power=True)
for netz in ("+12V", "+5V", "+3V3"):
    symbol(netz, [linie((0, 0), (0, 1.905)), linie((-1.27, 1.905), (1.27, 1.905), (0, 3.81), (-1.27, 1.905))],
           [pin(1, 0, 0, 90, 0, netz, "power_in")], power=True)


def kasten(name, links, rechts, breite):
    """IC oder Stecker. links/rechts: Liste (pinnummer, name) oder None für eine Leerzeile.
    Gibt die Pinpositionen relativ zur linken oberen Ecke zurück (Schaltplan: y nach unten)."""
    n = max(len(links), len(rechts))
    hoehe = (n + 1) * 2.54
    halb = g(breite / 2)
    oben = g(hoehe / 2)
    pins, pos = [], {}
    for seite, liste in (("L", links), ("R", rechts)):
        for i, eintrag in enumerate(liste):
            if eintrag is None:
                continue
            num, text = eintrag
            y = oben - (i + 1) * 2.54
            x = -halb - 2.54 if seite == "L" else halb + 2.54
            pins.append(pin(num, x, y, 0 if seite == "L" else 180, 2.54, text))
            pos[str(num)] = (round(x, 2), round(-y, 2), seite)
    symbol(name, [rechteck(-halb, oben, halb, round(oben - hoehe, 2), "background")], pins, nummern=True, namen=True)
    return pos, halb, oben


ELEMENTE = []


def draht(*p):
    for a, b in zip(p, p[1:]):
        ELEMENTE.append("(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid \"%s\"))"
                        % (g(a[0]), g(a[1]), g(b[0]), g(b[1]), uid()))


def knoten(x, y):
    ELEMENTE.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (g(x), g(y), uid()))


def marke(netz, x, y, winkel=0):
    ausricht = "right bottom" if winkel == 180 else "left bottom"
    ELEMENTE.append('(label "%s" (at %s %s %s) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))'
                    % (netz.lstrip("/"), g(x), g(y), winkel, ausricht, uid()))


def text(t, x, y, groesse=2.0, fett=False):
    ELEMENTE.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left bottom)) (uuid "%s"))'
                    % (t, g(x), g(y), groesse, groesse, " (bold yes)" if fett else "", uid()))


def rahmen(x0, y0, x1, y1, titel):
    ELEMENTE.append('(rectangle (start %s %s) (end %s %s) (stroke (width 0.2) (type dash)) (fill (type none)) (uuid "%s"))'
                    % (x0, y0, x1, y1, uid()))
    text(titel, x0 + 2.54, y0 + 5.08, 2.2, True)


def nicht_belegt(x, y):
    ELEMENTE.append('(no_connect (at %s %s) (uuid "%s"))' % (g(x), g(y), uid()))


_pwr = [0]


def instanz(lib, ref, wert, x, y, ref_pos, wert_pos, pinnummern, versteckt=False):
    h = " (hide yes)" if versteckt else ""
    s = '(symbol (lib_id "aq:%s") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "%s")' % (
        lib, x, y, uid())
    s += ' (property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)%s))' % (
        ref, ref_pos[0], ref_pos[1], h)
    s += ' (property "Value" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left)))' % (wert, wert_pos[0], wert_pos[1])
    for p in pinnummern:
        s += ' (pin "%s" (uuid "%s"))' % (p, uid())
    s += ' (instances (project "pumpe" (path "/%s" (reference "%s") (unit 1)))))' % (WURZEL, ref)
    ELEMENTE.append(s)


def versorgung(netz, x, y):
    _pwr[0] += 1
    x, y = g(x), g(y)
    wy = y + 5.08 if netz == "GND" else y - 5.08
    instanz(netz, "#PWR%02d" % _pwr[0], netz, x, y, (x, y), (round(x - 2.54, 2), round(wy, 2)), ["1"], True)


def anschluss(netz, x, y, richtung):
    """Netz am Pinende (x, y) abschließen: Versorgungssymbol oder Netzname."""
    x, y = g(x), g(y)
    netz = netz.lstrip("/")
    if richtung in ("oben", "unten"):
        dy = -2.54 if richtung == "oben" else 2.54
        if netz == "GND":
            ey = y + 2.54 if richtung == "unten" else y - 2.54
            draht((x, y), (x, ey))
            versorgung(netz, x, ey)
        elif netz in VERSORGUNG:
            draht((x, y), (x, y + dy))
            versorgung(netz, x, y + dy)
        else:
            draht((x, y), (x, y + dy))
            marke(netz, x, y + dy, 0)
    else:
        dx = -5.08 if richtung == "links" else 5.08
        draht((x, y), (x + dx, y))
        marke(netz, x + dx, y, 180 if richtung == "links" else 0)


def zweipol(lib, ref, x, y, netze=("auto", "auto"), wert=None):
    """netze: je Pin 'auto' (Netz aus der Platine anschließen) oder None (wird von Hand verdrahtet)."""
    x, y = g(x), g(y)
    wert = wert or WERT[ref]
    if lib in ("R_H", "F_H", "D_H", "JP_H"):
        l = 3.81 if lib == "D_H" else 5.08
        enden = {"1": (x - l, y, "links"), "2": (x + l, y, "rechts")}
        if lib == "D_H":
            enden = {"2": (x - l, y, "links"), "1": (x + l, y, "rechts")}
        rp, wp = (x - 2.54, round(y - 3.81, 2)), (x - 2.54, round(y + 3.81, 2))
    else:
        l = 5.08 if lib == "R_V" else 3.81
        enden = {"1": (x, y - l, "oben"), "2": (x, y + l, "unten")}
        rp, wp = (round(x + 2.54, 2), round(y - 1.27, 2)), (round(x + 2.54, 2), round(y + 1.27, 2))
    instanz(lib, ref, wert, x, y, rp, wp, ["1", "2"])
    reihenfolge = list(enden)
    for p, art in zip(["1", "2"], netze):
        ex, ey, r = enden[p]
        if art == "auto":
            anschluss(NETZ[(ref, p)], ex, ey, r)
    return {p: (round(e[0], 2), round(e[1], 2)) for p, e in enden.items()}


def baustein(ref, x, y, links, rechts, breite, wert=None, hand=()):
    """IC/Stecker bei (x, y) = Mitte. hand: Pins, die von Hand verdrahtet werden."""
    x, y = g(x), g(y)
    pos, halb, oben = kasten(ref, links, rechts, breite)
    nummern = [str(e[0]) for e in links + rechts if e]
    instanz(ref, ref, wert or WERT[ref], x, y, (round(x - halb, 2), round(y - oben - 3.81, 2)),
            (round(x - halb, 2), round(y - oben - 1.27, 2)), nummern)
    enden = {}
    for p, (dx, dy, seite) in pos.items():
        ex, ey = round(x + dx, 2), round(y + dy, 2)
        enden[p] = (ex, ey)
        if p in hand:
            continue
        netz = NETZ.get((ref, p), "")
        if netz and not netz.startswith("unconnected"):
            anschluss(netz, ex, ey, "links" if seite == "L" else "rechts")
        else:
            nicht_belegt(ex, ey)
    return enden


# ================================================================== 1 Versorgung
rahmen(15.24, 15.24, 195.58, 83.82, "1  Versorgung")
e = baustein("X1", 30.48, 45.72, [], [(1, "+12V"), None, None, (2, "GND")], 10.16, "12V IN", hand=("1", "2"))
y0 = e["1"][1]
f = zweipol("F_H", "F1", 53.34, y0, (None, None), "3A traege")
d = zweipol("D_H", "D1", 76.2, y0, (None, None))
draht(e["1"], f["1"])
draht(f["2"], d["2"])
marke("+12V_IN", e["1"][0] + 1.27, y0)
marke("+12V_F", f["2"][0] + 1.27, y0)
c5 = zweipol("CP_V", "C5", 91.44, y0 + 12.7, (None, "auto"))
d3 = zweipol("TVS_V", "D3", 106.68, y0 + 12.7, (None, "auto"))
draht(d["1"], (116.84, y0))
for c in (c5, d3):
    draht(c["1"], (c["1"][0], y0))
    knoten(c["1"][0], y0)
draht((116.84, y0), (116.84, y0 - 5.08))
versorgung("+12V", 116.84, y0 - 5.08)
draht(e["2"], (e["2"][0] + 5.08, e["2"][1]), (e["2"][0] + 5.08, e["2"][1] + 7.62))
versorgung("GND", e["2"][0] + 5.08, e["2"][1] + 7.62)
u6 = baustein("U6", 137.16, 45.72, [(1, "IN+"), None, None, (2, "IN-")], [(3, "OUT+"), None, None, (4, "OUT-")],
              20.32, "Step-down 5,3V", hand=("3",))
d2 = zweipol("D_H", "D2", 163.83, u6["3"][1], (None, None))
draht(u6["3"], d2["2"])
marke("+5V_SD", u6["3"][0] + 1.27, u6["3"][1])
draht(d2["1"], (175.26, d2["1"][1]), (175.26, d2["1"][1] - 5.08))
versorgung("+5V", 175.26, d2["1"][1] - 5.08)
zweipol("C_V", "C8", 165.1, 63.5)
zweipol("CP_V", "C9", 182.88, 63.5)
text("D1 Verpolschutz, D3 Ueberspannung, D2 kein Rueckspeisen bei USB", 20.32, 80.01, 1.5)

# ================================================================== 2 ESP32
rahmen(15.24, 86.36, 119.38, 175.26, "2  ESP32-DevKitC V4")
namen_l = ["3V3", "EN", "VP", "VN", "IO34", "IO35", "IO32", "IO33", "IO25", "IO26", "IO27", "IO14", "IO12", "GND",
           "IO13", "D2", "D3", "CMD", "5V"]
namen_r = ["GND", "IO23", "IO22", "TX", "RX", "IO21", "GND", "IO19", "IO18", "IO5", "IO17", "IO16", "IO4", "IO0",
           "IO2", "IO15", "D1", "D0", "CLK"]
baustein("U1", 66.04, 134.62, [(i + 1, n) for i, n in enumerate(namen_l)],
         [(i + 20, n) for i, n in enumerate(namen_r)], 22.86, "ESP32-WROOM-32U")

# ================================================================== 3 Treiber
rahmen(198.12, 15.24, 405.13, 154.94, "3  Schrittmotortreiber TMC2209 (UART-Adresse 0 bis 3)")
links = [(1, "EN"), (2, "MS1"), (3, "MS2"), (4, "PDN_UART"), (5, "P5"), (6, "P6"), (7, "STEP"), (8, "DIR")]
rechts = [(9, "VM"), (10, "GND"), (11, "2B"), (12, "2A"), (13, "1A"), (14, "1B"), (15, "VIO"), (16, "GND")]
for n, (x, y) in enumerate(((233.68, 60.96), (337.82, 60.96), (233.68, 124.46), (337.82, 124.46)), 1):
    ref, m = "U%d" % (n + 1), "M%d" % n
    u = baustein(ref, x, y, links, rechts, 22.86, "TMC2209 K%d" % n, hand=("11", "12", "13", "14"))
    ms = baustein(m, x + 35.56, (u["11"][1] + u["14"][1]) / 2, [(1, "1"), (2, "2"), (3, "3"), (4, "4")], [], 7.62,
                  "Motor %d" % n, hand=("1", "2", "3", "4"))
    for up, mp in (("11", "1"), ("12", "2"), ("13", "3"), ("14", "4")):
        draht(u[up], ms[mp])
        marke(NETZ[(ref, up)], u[up][0] + 3.81, u[up][1])
    zweipol("CP_V", "C%d" % n, x + 33.02, y - 24.13)

# ================================================================== 4 Freigabe und UART
rahmen(122.0, 86.36, 195.58, 175.26, "4  Freigabe und UART")
zweipol("R_H", "R13", 157.48, 109.22, wert="0R (JP10)")
zweipol("R_V", "R2", 180.34, 101.6, wert="10k")
zweipol("R_H", "R1", 157.48, 132.08, wert="1k")
baustein("J7", 162.56, 157.48, [(1, "1"), (2, "2")], [], 10.16, "Not-Aus 2")
text("J7 Hardware-Not-Aus (Option), dann R13 entfernen", 124.46, 172.72, 1.27)

# ================================================================== 5 Not-Aus
rahmen(15.24, 177.8, 119.38, 241.3, "5  Not-Aus-Eingang (Oeffner gegen GND)")
baustein("J5", 33.02, 210.82, [], [(1, "SIG"), (2, "GND")], 10.16, "Not-Aus")
zweipol("R_V", "R4", 63.5, 200.66, wert="10k")
zweipol("R_H", "R5", 78.74, 218.44, wert="1k")
zweipol("C_V", "C7", 104.14, 217.17)

# ================================================================== 6 LEDs
rahmen(122.0, 177.8, 287.02, 241.3, "6  Status-LEDs (WS2812, 5 V)")
zweipol("R_V", "R14", 134.62, 215.9, wert="100k")
u7l = [(1, "1OE"), (2, "1A"), (3, "1Y"), (4, "2OE"), (5, "2A"), (6, "2Y"), (7, "GND")]
u7r = [(14, "VCC"), (13, "4OE"), (12, "4A"), (11, "4Y"), (10, "3OE"), (9, "3A"), (8, "3Y")]
baustein("U7", 172.72, 208.28, u7l, u7r, 15.24, "74AHCT125")
zweipol("C_V", "C15", 205.74, 205.74)
zweipol("JP_H", "JP1", 172.72, 233.68, wert="nur ohne U7")
zweipol("R_H", "R3", 228.6, 195.58, wert="330R")
baustein("J4", 264.16, 213.36, [(1, "5V"), (2, "DIN"), (3, "GND")], [], 10.16, "4x WS2812")
zweipol("CP_V", "C6", 228.6, 217.17)

# ================================================================== 7 Stecker
rahmen(289.56, 157.48, 405.13, 241.3, "7  OLED, RTC, RS485")
baustein("J2", 327.66, 177.8, [(1, "GND"), (2, "VCC"), (3, "SCL"), (4, "SDA")], [], 12.7, "OLED SSD1306")
baustein("J3", 327.66, 200.66, [(1, "GND"), (2, "VCC"), (3, "SCL"), (4, "SDA")], [], 12.7, "RTC DS3231")
baustein("J6", 327.66, 223.52, [(1, "TX"), (2, "RX"), (3, "GND")], [], 12.7, "RS485 Reserve")
text("ZS-042: Pinfolge umgekehrt, vor dem Stecken messen", 345.44, 200.66, 1.1)

# ------------------------------------------------------------------ Datei schreiben
with open(ZIEL, "w", encoding="utf-8") as fh:
    fh.write('(kicad_sch (version 20250114) (generator "aquarium") (generator_version "9.0")\n')
    fh.write(' (uuid "%s") (paper "A3")\n' % WURZEL)
    fh.write(' (title_block (title "Dosierpumpe - Schaltplan") (date "2026-12-03") (rev "A")\n'
             '  (company "Aquarium-Steuerung") (comment 1 "ESP32-DevKitC V4, 4 x TMC2209, Platine 150 x 100 mm (THT)"))\n')
    fh.write(" (lib_symbols\n  " + "\n  ".join(SYMBOLE.values()) + "\n )\n ")
    fh.write("\n ".join(ELEMENTE))
    fh.write('\n (sheet_instances (path "/" (page "1")))\n)\n')
print("gespeichert:", ZIEL, len(ELEMENTE), "Elemente")
