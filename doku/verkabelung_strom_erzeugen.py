# Erzeugt doku/verkabelung-licht-strom.svg: Verkabelung Netzteil, Sicherungsverteiler,
# Strommess-Platine, LED-Streifen und Lichtplatine.
# Aufruf: python doku/verkabelung_strom_erzeugen.py doku/verkabelung-licht-strom.svg
import sys

W, H = 1540, 900
o = []
ROT, BLAU, GRUEN, GRAU, SCHWARZ, BRAUN = "#c62828", "#1565c0", "#2e7d32", "#666", "#111", "#6d4c41"


def a(s):
    o.append(s)


def line(x1, y1, x2, y2, c=SCHWARZ, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d} stroke-linecap="round"/>')


def poly(punkte, c=SCHWARZ, w=2):
    p = " ".join(f"{x},{y}" for x, y in punkte)
    a(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')


def text(x, y, t, size=13, anchor="start", c=SCHWARZ, weight="normal", drehen=0):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    rot = f' transform="rotate({drehen} {x} {y})"' if drehen else ''
    # weißer Rand, damit Beschriftungen über Leitungen lesbar bleiben
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}" '
      f'stroke="white" stroke-width="3" paint-order="stroke"{rot}>{t}</text>')


def rect(x, y, w, h, c=SCHWARZ, fill="none", dash=None, r=0, sw=2):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{c}" stroke-width="{sw}" fill="{fill}"{d}/>')


def klemme(x, y, c=SCHWARZ):
    a(f'<circle cx="{x}" cy="{y}" r="5" fill="white" stroke="{c}" stroke-width="2"/>')


def sicherung(x, y1, y2, c=ROT):
    m = (y1 + y2) / 2
    line(x, y1, x, m - 11, c)
    rect(x - 6, m - 11, 12, 22, c, "white")
    line(x, m - 11, x, m + 11, c, 1.2)
    line(x, m + 11, x, y2, c)


def shunt(x1, x2, y):
    m = (x1 + x2) / 2
    line(x1, y, m - 10, y, ROT)
    rect(m - 10, y - 5, 20, 10, SCHWARZ, "white")
    line(m + 10, y, x2, y, ROT)


K = 11
XK = [350 + 105 * i for i in range(K)]           # Mitte je Kanal
Y_VERT, Y_STROM, Y_STREIFEN, Y_LICHT = 92, 222, 392, 552

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  f'font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
text(20, 32, "Verkabelung Lichtsteuerung mit Strommess-Platine (11 × INA226)", 20, weight="bold")
text(20, 54, "Stand 2026-12-15 · Strommessung high-side zwischen Sicherung und Streifen · "
     "Schaltung der Streifen weiter in der Minus-Leitung (MOSFET auf der Lichtplatine)", 13, c=GRAU)

# ------------------------------------------------------------------ Netzteil
rect(20, 80, 140, 130, fill="#fafafa")
text(90, 104, "Netzteil 12 V", 14, "middle", weight="bold")
text(90, 122, "mind. 400 W", 11, "middle", GRAU)
text(90, 137, "z. B. LRS-450-12", 11, "middle", GRAU)
text(30, 196, "230 V: L / N / PE", 11, c=GRAU)
klemme(160, 110, ROT); text(150, 114, "+V", 12, "end", ROT)
klemme(160, 175, BLAU); text(150, 180, "−V", 12, "end", BLAU)
line(165, 110, 166, 110, ROT, 3)

# Hauptsicherung F1 und Zuleitung zum Verteiler
line(165, 110, 172, 110, ROT, 4)
rect(172, 103, 26, 14, ROT, "white"); line(172, 110, 198, 110, ROT, 1.2)
text(185, 98, "F1 40 A", 11, "middle", ROT)
line(198, 110, 212, 110, ROT, 4)
text(185, 128, "6 mm²", 11, "middle", ROT)

# ------------------------------------------------------------------ Sicherungsverteiler
rect(212, Y_VERT - 12, 1300, 104, GRAU, "#fff8f8", dash="6 4", r=6)
text(1500, Y_VERT + 4, "Kfz-Sicherungsverteiler (gemeinsames Plus, Summe mind. 40 A) · F2–F12 je 4 A", 12, "end", GRAU)
line(212, 110, XK[-1] - 20, 110, ROT, 5)
# F13 für den Step-down ganz links
sicherung(232, 110, 168)
text(244, 146, "F13 1 A", 11, c=ROT)
for k in range(K):
    xe = XK[k] - 18
    sicherung(xe, 110, 168)
    text(xe + 10, 146, "F%d" % (k + 2), 11, c=ROT)

# ------------------------------------------------------------------ Strommess-Platine
rect(255, Y_STROM - 12, 1257, 128, SCHWARZ, "#f1f8e9", r=6)
text(1500, Y_STROM + 108, "Strommess-Platine pcb/strom/ (158 × 46 mm)", 13, "end", weight="bold")
for k in range(K):
    xe, xa = XK[k] - 18, XK[k] + 18
    poly([(xe, 168), (xe, Y_STROM)], ROT, 3)
    klemme(xe, Y_STROM, ROT); klemme(xa, Y_STROM, ROT)
    text(xe - 4, Y_STROM + 26, "EIN", 9, "end", GRAU)
    text(xa + 4, Y_STROM + 26, "AUS", 9, "start", GRAU)
    shunt(xe, xa, Y_STROM + 38)
    line(xe, Y_STROM + 5, xe, Y_STROM + 38, ROT, 1.5)
    line(xa, Y_STROM + 5, xa, Y_STROM + 38, ROT, 1.5)
    rect(XK[k] - 22, Y_STROM + 50, 44, 26, GRAU, "white", r=3, sw=1.2)
    text(XK[k], Y_STROM + 62, "INA226", 9, "middle")
    text(XK[k], Y_STROM + 73, "0x%02X" % (0x40 + k), 9, "middle", GRAU)
    text(XK[k], Y_STROM - 18, "X%d" % (k + 1), 11, "middle", weight="bold")
text(XK[0] - 18, 196, "1,5 mm²", 10, "end", ROT)
# I2C-Bus intern und J1
line(XK[0] - 22, Y_STROM + 92, XK[-1] + 22, Y_STROM + 92, GRUEN, 2, "5 3")
text(XK[5], Y_STROM + 106, "I²C-Bus, Pull-ups 4,7 kΩ", 10, "middle", GRUEN)
rect(262, Y_STROM + 82, 30, 22, GRUEN, "white", r=2)
text(277, Y_STROM + 97, "J1", 11, "middle", GRUEN, "bold")
line(292, Y_STROM + 92, XK[0] - 22, Y_STROM + 92, GRUEN, 2, "5 3")

# ------------------------------------------------------------------ LED-Streifen
for k in range(K):
    xa = XK[k] + 18
    poly([(xa, Y_STROM + 5), (xa, Y_STROM + 30)], ROT, 1.5)
    poly([(xa, Y_STROM + 116), (xa, Y_STREIFEN)], ROT, 3)
    rect(XK[k] - 38, Y_STREIFEN, 76, 56, "#f9a825", "#fffde7", r=4)
    text(XK[k], Y_STREIFEN + 22, "Streifen %d" % (k + 1), 11, "middle", weight="bold")
    text(XK[k] + 32, Y_STREIFEN + 14, "+", 12, "end", ROT)
    text(XK[k] - 32, Y_STREIFEN + 50, "−", 14, "start", BRAUN)
    text(XK[k], Y_STREIFEN + 40, "bis 30 W", 9, "middle", GRAU)
    poly([(XK[k] - 18, Y_STREIFEN + 56), (XK[k] - 18, Y_LICHT)], BRAUN, 3)
text(XK[-1] + 22, Y_STREIFEN - 12, "1,5 mm²", 10, "start", ROT)
text(XK[0] - 22, Y_STREIFEN + 80, "1,5 mm²", 10, "end", BRAUN)

# ------------------------------------------------------------------ Lichtplatine
rect(215, Y_LICHT - 12, 1297, 190, SCHWARZ, "#e3f2fd", r=6)
text(1500, Y_LICHT + 170, "Lichtplatine pcb/licht/ bzw. licht_smd/ (160 × 100 mm, 2 oz)", 13, "end", weight="bold")
for k in range(K):
    x = XK[k] - 18
    klemme(x, Y_LICHT, BRAUN)
    text(x + 18, Y_LICHT + 4, "X%d" % (k + 1), 11, "start", weight="bold")
    text(x + 18, Y_LICHT + 18, "LED−", 9, "start", GRAU)
    line(x, Y_LICHT + 5, x, Y_LICHT + 40, BRAUN, 2)
    rect(x - 12, Y_LICHT + 40, 24, 24, SCHWARZ, "white", r=2, sw=1.2)
    text(x, Y_LICHT + 56, "Q%d" % (k + 1), 9, "middle")
    line(x, Y_LICHT + 64, x, Y_LICHT + 92, BLAU, 2)
line(XK[0] - 40, Y_LICHT + 92, XK[-1] + 10, Y_LICHT + 92, BLAU, 6)
text(XK[5], Y_LICHT + 110, "PGND-Schiene (bis 27,5 A)", 11, "middle", BLAU)
# ESP32 und J5, X14
rect(300, Y_LICHT + 120, 150, 46, SCHWARZ, "white", r=3)
text(375, Y_LICHT + 139, "ESP32 DevKitC", 11, "middle", weight="bold")
text(375, Y_LICHT + 156, "GPIO 13 SDA · 14 SCL", 9, "middle", GRAU)
rect(262, Y_LICHT + 6, 30, 22, GRUEN, "white", r=2)
text(277, Y_LICHT + 21, "J5", 11, "middle", GRUEN, "bold")
poly([(277, Y_LICHT + 28), (277, Y_LICHT + 143), (300, Y_LICHT + 143)], GRUEN, 1.5)
klemme(232, Y_LICHT + 60, ROT)
text(240, Y_LICHT + 64, "X14", 11, "start", weight="bold")
text(240, Y_LICHT + 78, "12 V", 9, "start", GRAU)
# PGND-Einspeisung X12/X13
for x, ref in ((XK[0] - 52, "X12"), (XK[-1] + 22, "X13")):
    a(f'<circle cx="{x}" cy="{Y_LICHT + 92}" r="8" fill="white" stroke="{BLAU}" stroke-width="3"/>')
    text(x, Y_LICHT + 80, ref, 11, "middle", BLAU, "bold")

# ------------------------------------------------------------------ Leitungen zwischen den Teilen
# F13 -> X14 (links außen)
poly([(232, 168), (232, Y_LICHT + 55)], ROT, 2)
text(226, 300, "0,75 mm² zum Step-down", 10, "middle", ROT, drehen=-90)
# I2C-Kabel J1 -> J5
poly([(277, Y_STROM + 104), (277, Y_LICHT + 6)], GRUEN, 4)
text(285, 352, "I²C-Kabel 4-adrig, 1:1", 11, "start", GRUEN, "bold")
text(285, 367, "GND · 3V3 · SCL · SDA", 10, "start", GRUEN)
text(285, 381, "höchstens ca. 30 cm", 10, "start", GRAU)
# PGND zum Netzteil: links und rechts je 2 × 2,5 mm²
x12, x13 = XK[0] - 52, XK[-1] + 22
poly([(165, 175), (190, 175), (190, Y_LICHT + 92), (x12 - 8, Y_LICHT + 92)], BLAU, 4)
poly([(x13, Y_LICHT + 100), (x13, 800), (190, 800), (190, Y_LICHT + 92)], BLAU, 4)
text(196, Y_LICHT + 108, "2 × 2,5 mm²", 10, "start", BLAU)
text(800, 794, "PGND rechts: 2 × 2,5 mm² zum Netzteil −V (Ringkabelschuh M4 an X13)", 11, "middle", BLAU)

# ------------------------------------------------------------------ Legende und Hinweise
y = 832
for i, (c, t) in enumerate(((ROT, "+12 V (nach der Sicherung)"), (BRAUN, "LED− (Rückleitung, geschaltet)"),
                            (BLAU, "Leistungsmasse PGND"), (GRUEN, "I²C (Strommessung)"))):
    line(20 + i * 300, y, 60 + i * 300, y, c, 4)
    text(68 + i * 300, y + 4, t, 12)
text(20, 862, "Je Kanal: Sicherung → Klemme EIN der Strommess-Platine → Shunt 20 mΩ → Klemme AUS → LED+ des Streifens; "
     "LED− → Klemme X der Lichtplatine → MOSFET → PGND.", 12, c=GRAU)
text(20, 880, "Die Strommess-Platine führt keinen Laststrom gegen Masse. Ihre Masse kommt nur über das I²C-Kabel "
     "(J1 ↔ J5). Kanal 1 = 0x40 … Kanal 11 = 0x4A.", 12, c=GRAU)

a("</svg>")
with open(sys.argv[1] if len(sys.argv) > 1 else "doku/verkabelung-licht-strom.svg", "w", encoding="utf-8") as fh:
    fh.write("\n".join(o))
