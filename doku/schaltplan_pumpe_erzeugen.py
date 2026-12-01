# Erzeugt doku/schaltplan-dosierpumpe.svg (Schaltplan der Dosierpumpe).
# Aufruf: python doku/schaltplan_pumpe_erzeugen.py doku/schaltplan-dosierpumpe.svg
# Pinbelegung laut CLAUDE.md und doku/verkabelung-dosierpumpe.md.
import sys

W, H = 1640, 1130
o = []
def a(s): o.append(s)
ROT, BLAU, GRAU, SCHWARZ = "#c62828", "#1565c0", "#666", "#111"
ORANGE, LILA, TUERKIS, GRUEN, PINK = "#ef6c00", "#7b1fa2", "#00838f", "#2e7d32", "#d81b60"
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def line(x1, y1, x2, y2, c=SCHWARZ, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>')
def pfad(pkte, c=SCHWARZ, w=2):
    a(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pkte)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
def text(x, y, t, size=13, anchor="start", c=SCHWARZ, weight="normal"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}">{esc(t)}</text>')
def rect(x, y, w, h, c=SCHWARZ, fill="none", dash=None, r=0):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{c}" stroke-width="2" fill="{fill}"{d}/>')
def dot(x, y, c=SCHWARZ): a(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>')
def netz(x, y, name, c, rechts=True):
    """Netzname (Fähnchen): gleiche Namen sind verbunden."""
    w = 8 * len(name) + 14
    if rechts:
        a(f'<polygon points="{x},{y} {x+8},{y-9} {x+w},{y-9} {x+w},{y+9} {x+8},{y+9}" fill="white" stroke="{c}" stroke-width="1.6"/>')
        text(x + 10, y + 4, name, 11, c=c, weight="bold")
    else:
        a(f'<polygon points="{x},{y} {x-8},{y-9} {x-w},{y-9} {x-w},{y+9} {x-8},{y+9}" fill="white" stroke="{c}" stroke-width="1.6"/>')
        text(x - 10, y + 4, name, 11, "end", c, "bold")
def r_h(x1, x2, y, wert, c=SCHWARZ):
    m = (x1 + x2) / 2
    line(x1, y, m - 16, y, c); rect(m - 16, y - 6, 32, 12); line(m + 16, y, x2, y, c); text(m, y - 10, wert, 11, "middle")
def r_v(x, y1, y2, wert, c=SCHWARZ):
    m = (y1 + y2) / 2
    line(x, y1, x, m - 16, c); rect(x - 6, m - 16, 12, 32); line(x, m + 16, x, y2, c); text(x + 10, m + 4, wert, 11)
def masse(x, y):
    line(x, y, x, y + 8, BLAU); line(x - 9, y + 8, x + 9, y + 8, BLAU, 2.5); line(x - 5, y + 12, x + 5, y + 12, BLAU, 2); line(x - 2, y + 16, x + 2, y + 16, BLAU, 2)
def elko(x, y1, y2):
    m = (y1 + y2) / 2
    line(x, y1, x, m - 4, ROT); line(x - 10, m - 4, x + 10, m - 4, SCHWARZ, 2.5)
    a(f'<path d="M {x-10} {m+6} Q {x} {m+1} {x+10} {m+6}" fill="none" stroke="{SCHWARZ}" stroke-width="2.5"/>')
    line(x, m + 4, x, y2, BLAU); text(x - 14, m - 6, "+", 11, "middle")

def diode(x1, x2, y, name, c=ROT, unten=False):
    """Diode waagerecht, Anode links (x1), Kathode rechts (x2)."""
    m = (x1 + x2) / 2
    line(x1, y, m - 8, y, c); line(m + 8, y, x2, y, c)
    a(f'<path d="M {m-8} {y-8} L {m-8} {y+8} L {m+6} {y} Z" fill="{SCHWARZ}"/>')
    line(m + 7, y - 8, m + 7, y + 8, SCHWARZ, 2.5)
    text(m, y + 22 if unten else y - 12, name, 10, "middle", c)

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
text(20, 32, "Dosierpumpe: Schaltplan (4 × Schlauchpumpe, TMC2209 per UART, ESP32 DevKitC V4)", 20, weight="bold")
text(20, 54, "Stand 2026-12-01 · Pinbelegung bestätigt am 2026-11-29 · Gleiche Netznamen (Fähnchen) sind miteinander verbunden. "
     "Lochraster-Layout: lochraster-dosierpumpe.svg", 13, c=GRAU)

# ------------------------------------------------------------ Versorgung
rect(20, 80, 180, 96, fill="#fafafa"); text(110, 104, "Netzteil 12 V", 14, "middle", weight="bold")
text(110, 122, "mind. 2 A (3 A Reserve)", 11, "middle", GRAU); text(110, 138, "nur ein Motor läuft", 11, "middle", GRAU)
line(200, 110, 230, 110, ROT, 3); rect(230, 103, 40, 14, ROT); line(230, 110, 270, 110, ROT, 1.5)
text(250, 96, "F1 3 A träge", 11, "middle", ROT)
diode(270, 330, 110, "D1 SB560", unten=True)
line(330, 110, 400, 110, ROT, 3); netz(400, 110, "+12V", ROT)
line(200, 160, 400, 160, BLAU, 3); netz(400, 160, "GND", BLAU)
dot(350, 110, ROT); dot(350, 160, BLAU); elko(350, 110, 160); text(306, 140, "C5 470 µF", 9, "end")
dot(380, 110, ROT); dot(380, 160, BLAU)
line(380, 110, 380, 126, ROT); line(380, 144, 380, 160, BLAU)
a(f'<path d="M 372 144 L 388 144 L 380 130 Z" fill="{SCHWARZ}"/>'); line(372, 128, 388, 128, SCHWARZ, 2.5)
text(392, 140, "TVS", 9)
text(30, 196, "X1: Schraubklemme auf der Platine. F1 und D1 in der Zuleitung, C5 25 V und TVS P6KE15A an X1.", 11, c=GRAU)

rect(100, 230, 180, 80, fill="#fafafa"); text(190, 256, "Step-down", 14, "middle", weight="bold")
text(190, 274, "12 V → 5 V, mind. 1 A", 11, "middle", GRAU); text(190, 290, "auf 5,3 V stellen, Poti lackieren", 11, "middle", GRAU)
netz(100, 250, "+12V", ROT, rechts=False); netz(100, 290, "GND", BLAU, rechts=False)
diode(280, 340, 260, "D2 1N5822"); netz(340, 260, "+5V", ROT)
text(190, 326, "D2 verhindert Rückspeisung, wenn USB steckt.", 10, "middle", GRAU)

# ------------------------------------------------------------ ESP32
EX, EY, EB, EH = 430, 300, 230, 470
rect(EX, EY, EB, EH, fill="#f3f7fb"); text(EX + EB / 2, EY + 26, "ESP32", 16, "middle", weight="bold")
text(EX + EB / 2, EY + 44, "WROOM-32U DevKitC V4", 11, "middle", GRAU)
text(EX + EB / 2, EY + 60, "externe Antenne (U.FL) anstecken!", 11, "middle", ROT)
links = [("5V", "+5V", ROT), ("3V3", "+3V3", ORANGE), ("GND", "GND", BLAU)]
for i, (pin, n, c) in enumerate(links):
    y = EY + 100 + i * 40
    text(EX + 8, y + 4, pin, 12); line(EX - 40, y, EX, y, c); netz(EX - 40, y, n, c, rechts=False)
rechts = [("GPIO 25", "STEP1"), ("GPIO 26", "DIR1"), ("GPIO 27", "STEP2"), ("GPIO 33", "DIR2"),
          ("GPIO 32", "STEP3"), ("GPIO 4", "DIR3"), ("GPIO 18", "STEP4"), ("GPIO 19", "DIR4"),
          ("GPIO 13", "EN"), ("GPIO 17 TX", "TX"), ("GPIO 16 RX", "UART"), ("GPIO 21", "SDA"),
          ("GPIO 22", "SCL"), ("GPIO 23", "LED"), ("GPIO 34", "NOTAUS"), ("GPIO 14 / 35", "RS485")]
farben = {"EN": LILA, "TX": TUERKIS, "UART": TUERKIS, "SDA": GRUEN, "SCL": GRUEN, "LED": "#0097a7",
          "NOTAUS": PINK, "RS485": GRAU}
for i, (pin, n) in enumerate(rechts):
    y = EY + 92 + i * 23
    c = farben.get(n, "#e65100" if n.startswith("STEP") else ("#ad1457" if n.startswith("DIR") else SCHWARZ))
    text(EX + EB - 8, y + 4, pin, 12, "end"); line(EX + EB, y, EX + EB + 40, y, c)
    netz(EX + EB + 40, y, n if n != "RS485" else "RS485 (Reserve)", c)

# TX über 1 kΩ auf die UART-Leitung
TXY = 660
netz(430, TXY + 150, "TX", TUERKIS, rechts=False)
r_h(430, 520, TXY + 150, "R1 1 kΩ", TUERKIS)
line(520, TXY + 150, 560, TXY + 150, TUERKIS); netz(560, TXY + 150, "UART", TUERKIS)
text(300, TXY + 178, "TX über 1 kΩ, RX direkt: Eindraht-UART (PDN_UART) aller 4 Treiber", 11, c=GRAU)

# EN-Pull-up
netz(300, 880, "+3V3", ORANGE, rechts=False)
r_h(300, 400, 880, "R2 10 kΩ", LILA)
line(400, 880, 440, 880, LILA); netz(440, 880, "EN", LILA)
text(300, 906, "EN mit Pull-up: Beim Start, Reset oder Absturz sind alle Treiber AUS (EN high = aus).", 11, c=GRAU)

# ------------------------------------------------------------ TMC2209 × 4
TX0, TY0, TB, TH = 830, 90, 170, 250
ADR = [("GND", "GND"), ("+3V3", "GND"), ("GND", "+3V3"), ("+3V3", "+3V3")]
for i in range(4):
    x = TX0 + (i % 2) * 400
    y = TY0 + (i // 2) * 330
    rect(x, y, TB, TH, fill="#eef7ee")
    text(x + TB / 2, y + 22, f"TMC2209 · Kanal {i+1}", 13, "middle", "#1b5e20", "bold")
    text(x + TB / 2, y + 38, f"BTT V1.3 · UART-Adresse {i}", 10, "middle", "#1b5e20")
    lpins = [("EN", "EN", LILA), ("MS1", ADR[i][0], ORANGE if ADR[i][0] == "+3V3" else BLAU),
             ("MS2", ADR[i][1], ORANGE if ADR[i][1] == "+3V3" else BLAU), ("PDN_UART", "UART", TUERKIS),
             ("STEP", f"STEP{i+1}", "#e65100"), ("DIR", f"DIR{i+1}", "#ad1457"), ("VIO", "+3V3", ORANGE),
             ("GND", "GND", BLAU)]
    for k, (pin, n, c) in enumerate(lpins):
        yy = y + 60 + k * 23
        text(x + 6, yy + 4, pin, 11); line(x - 30, yy, x, yy, c); netz(x - 30, yy, n, c, rechts=False)
    # Leistung rechts: VM mit Elko, Motor
    vy = y + 60
    text(x + TB - 6, vy + 4, "VM", 11, "end"); line(x + TB, vy, x + TB + 70, vy, ROT); netz(x + TB + 70, vy, "+12V", ROT)
    dot(x + TB + 40, vy, ROT)
    elko(x + TB + 40, vy, vy + 56); text(x + TB + 54, vy + 32, "C 100 µF", 10); text(x + TB + 54, vy + 44, "35 V", 10)
    masse(x + TB + 40, vy + 56)
    text(x + TB - 6, vy + 27, "GND", 11, "end"); line(x + TB, vy + 23, x + TB + 14, vy + 23, BLAU); masse(x + TB + 14, vy + 23)
    # Motor
    mx, my = x + TB + 110, y + 190
    a(f'<circle cx="{mx}" cy="{my}" r="26" fill="white" stroke="{SCHWARZ}" stroke-width="2"/>')
    text(mx, my + 6, "M", 18, "middle", weight="bold")
    text(mx, my + 44, f"Motor {i+1}", 11, "middle"); text(mx, my + 58, "NEMA 17, 1 A", 10, "middle", GRAU)
    text(mx, my + 72, f"Stecker M{i+1} (JST-XH)", 10, "middle", GRAU)
    for k, pin in enumerate(["A1 / 1A", "A2 / 1B", "B1 / 2A", "B2 / 2B"]):
        yy = y + 145 + k * 22
        text(x + TB - 6, yy + 4, pin, 10, "end")
        pfad([(x + TB, yy), (x + TB + 50 + k * 4, yy), (x + TB + 50 + k * 4, my - 12 + k * 8), (mx - 26, my - 12 + k * 8)], "#333", 1.6)

# ------------------------------------------------------------ I2C: OLED und RTC
IX, IY = 830, 760
def modul(x, titel, z1, z2, z2farbe=GRAU):
    rect(x, IY, 170, 130, fill="#fafafa"); text(x + 85, IY + 20, titel, 13, "middle", weight="bold")
    text(x + 85, IY + 36, z1, 10, "middle", GRAU); text(x + 85, IY + 50, z2, 10, "middle", z2farbe)
    for k, (pin, n, c) in enumerate([("VCC", "+3V3", ORANGE), ("GND", "GND", BLAU), ("SCL", "SCL", GRUEN), ("SDA", "SDA", GRUEN)]):
        yy = IY + 64 + k * 20
        text(x + 6, yy + 4, pin, 10); line(x - 24, yy, x, yy, c); netz(x - 24, yy, n, c, rechts=False)
modul(IX, "OLED 0,96\"", "SSD1306 · 0x3C", "zweifarbig gelb/blau")
modul(IX + 260, "RTC DS3231", "0x68 · Knopfzelle CR2032", "Ladediode entfernen!", ROT)
text(IX - 90, IY + 152, "I2C: SDA = GPIO 21, SCL = GPIO 22, beide Module mit 3,3 V (Pull-ups sitzen auf den Modulen).", 11, c=GRAU)

# ------------------------------------------------------------ WS2812
LX, LY = 1300, 760
netz(LX, LY + 20, "LED", "#0097a7", rechts=False)
r_h(LX, LX + 60, LY + 20, "R3 330 Ω", "#0097a7")
for k in range(4):
    bx = LX + 70 + k * 64
    rect(bx, LY, 50, 40, fill="#fffde7"); text(bx + 25, LY + 18, "WS2812", 9, "middle"); text(bx + 25, LY + 32, f"K{k+1}", 10, "middle", weight="bold")
    line(bx - (10 if k == 0 else 14), LY + 20, bx, LY + 20, "#0097a7")
text(LX - 40, LY + 62, "DIN → DOUT → …, eine LED pro Kanal", 10, c=GRAU)
netz(LX + 70, LY + 86, "+5V", ROT); netz(LX + 170, LY + 86, "GND", BLAU)
elko(LX + 250, LY + 70, LY + 110); text(LX + 264, LY + 94, "C6 220 µF / 10 V an J4", 10)
netz(LX + 250, LY + 70, "+5V", ROT); masse(LX + 250, LY + 110)

# ------------------------------------------------------------ Not-Aus
NX, NY = 1380, 930
netz(NX - 60, NY - 30, "+3V3", ORANGE, rechts=False)
r_v(NX - 60, NY - 30, NY + 20, "R4 10 kΩ", PINK)
line(NX - 60, NY + 20, NX + 40, NY + 20, PINK); dot(NX - 60, NY + 20, PINK)
line(NX - 60, NY + 20, NX - 60, NY + 46, PINK)
r_h(NX - 160, NX - 60, NY + 46, "R5 1 kΩ", PINK); netz(NX - 160, NY + 46, "NOTAUS", PINK, rechts=False)
line(NX - 130, NY + 46, NX - 130, NY + 56, PINK); dot(NX - 130, NY + 46, PINK)
line(NX - 140, NY + 56, NX - 120, NY + 56, SCHWARZ, 2.5); line(NX - 140, NY + 62, NX - 120, NY + 62, SCHWARZ, 2.5)
masse(NX - 130, NY + 62); text(NX - 116, NY + 64, "100 nF", 9)
line(NX + 40, NY + 20, NX + 60, NY + 20, PINK)
a(f'<circle cx="{NX+62}" cy="{NY+20}" r="3" fill="white" stroke="{SCHWARZ}" stroke-width="2"/>')
a(f'<circle cx="{NX+112}" cy="{NY+20}" r="3" fill="white" stroke="{SCHWARZ}" stroke-width="2"/>')
line(NX + 64, NY + 24, NX + 110, NY + 24, SCHWARZ, 2.5)
line(NX + 87, NY + 4, NX + 87, NY + 22, SCHWARZ, 1.5, "3,2")
rect(NX + 77, NY - 12, 20, 16, SCHWARZ, "#e53935", r=8)
line(NX + 115, NY + 20, NX + 150, NY + 20, BLAU); masse(NX + 150, NY + 20)
text(NX + 87, NY + 56, "Not-Aus-Pilztaster, Öffner (NC)", 11, "middle")
text(NX - 130, NY + 76, "Normal geschlossen → GPIO 34 Low. Gedrückt/Kabelbruch → High = Not-Aus.", 10, c=GRAU)

# ------------------------------------------------------------ Hinweise
hy = 1040
text(20, hy, "Hinweise", 14, weight="bold")
for j, t in enumerate([
    "• Treiberstrom per UART (Start 0,6 A, nie über 1,0 A). Die UART-Einstellung wird vor jedem Lauf geschrieben und zurückgelesen; ohne Bestätigung wird nicht gepumpt.",
    "• MS1/MS2 legen nur die UART-Adresse fest (0–3). Pinbelegung, PDN_UART und einen möglichen Pull-down am EN der BTT TMC2209 V1.3 vor dem Löten prüfen.",
    "• GND von Netzteil, Step-down, ESP32, Treibern (beide GND), OLED, RTC und LEDs gemeinsam. Motoren nie unter Spannung an- oder abstecken.",
    "• RS485 (GPIO 14 TX / 35 RX) bleibt als Rückfallebene für den Funk reserviert und wird nur bei Bedarf bestückt.",
]):
    text(20, hy + 22 + j * 18, t, 12)
a('</svg>')
open(sys.argv[1], 'w').write("\n".join(o))
