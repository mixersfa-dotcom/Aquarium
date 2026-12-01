# Erzeugt doku/lochraster-dosierpumpe.svg (Lochraster-Layout der Dosierpumpe).
# Aufruf: python doku/lochraster_pumpe_erzeugen.py doku/lochraster-dosierpumpe.svg
#
# Platine: Europlatine 160 × 100 mm, Raster 2,54 mm = 63 × 39 Löcher.
# Koordinaten: Spalte 0..62 (links nach rechts), Reihe 0..38 (oben nach unten).
# Ansicht von OBEN (Bauteilseite).
#   - Dicke Linien: blanke Lötbrücken auf der Unterseite (12 V, GND, Motoren).
#   - Dünne Linien: isolierte Drähte (Signale, 3,3 V). Sie dürfen sich kreuzen.
# Pinbelegung laut CLAUDE.md und doku/verkabelung-dosierpumpe.md.
import sys

SP, RE = 63, 39
P = 15
OX, OY = 60, 150
W, H = OX * 2 + (SP - 1) * P + 300, OY + (RE - 1) * P + 470

ROT, BLAU, GRUEN, ORANGE, GRAU, DUNKEL = "#c62828", "#1565c0", "#2e7d32", "#ef6c00", "#888", "#333"
LILA, PINK, TUERKIS, BRAUN = "#7b1fa2", "#d81b60", "#00838f", "#6d4c41"
o = []
def a(s): o.append(s)
def X(c): return OX + c * P
def Y(r): return OY + r * P
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def text(x, y, t, size=12, anchor="start", c="#111", weight="normal"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}">{esc(t)}</text>')
def bruecke(pkte, c, w=5):
    """Blanke Brücke auf der Unterseite über Lochpunkte."""
    pts = " ".join(f"{X(cc)},{Y(rr)}" for cc, rr in pkte)
    a(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" '
      f'stroke-linejoin="round" opacity="0.85"/>')
def draht(p1, p2, c, knick=None, w=2):
    """Isolierter Draht von Loch p1 nach p2 (optional über Knickpunkte).
    w=2: dünner Draht (Signale), w=4: Litze 0,5 mm² (12 V, 5 V, GND)."""
    kn = knick if isinstance(knick, list) else ([knick] if knick else [])
    pk = [p1] + kn + [p2]
    pts = " ".join(f"{X(cc)},{Y(rr)}" for cc, rr in pk)
    dash = "6,3" if w <= 2 else "10,4"
    a(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" '
      f'stroke-linejoin="round" opacity="0.9"/>')
    loet(*p1, c); loet(*p2, c)
def loet(c, r, col="#111"):
    a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4" fill="{col}"/>')

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  f'font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
text(20, 32, "Dosierpumpe: Lochraster-Layout (Europlatine 160 × 100 mm, 63 × 39 Löcher)", 20, weight="bold")
text(20, 54, "Ansicht von OBEN (Bauteilseite). Dicke Linien = blanke Brücken unten (beim Löten von unten SPIEGELVERKEHRT), "
     "gestrichelt = isolierte Drähte.", 13, c=ROT)
text(20, 76, "ESP32-WROOM-32U DevKitC V4 und 4 × TMC2209 (BTT V1.3) gesteckt in Buchsenleisten. "
     "Pinbelegung der Treiber VOR dem Löten mit dem Aufdruck vergleichen.", 13)

# Platine und Lochraster
a(f'<rect x="{X(0)-P}" y="{Y(0)-P}" width="{(SP+1)*P}" height="{(RE+1)*P}" rx="6" fill="#f4ecd8" stroke="#b49a6a" stroke-width="2"/>')
for r in range(RE):
    for c in range(SP):
        a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="2.2" fill="#c9b48a"/>')
for c in range(0, SP, 5):
    text(X(c), Y(0) - P - 6, str(c), 10, "middle", GRAU)
for r in range(0, RE, 5):
    text(X(0) - P - 6, Y(r) + 4, str(r), 10, "end", GRAU)
for c, r in ((0, 38), (62, 38), (62, 18)):
    a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="7" fill="white" stroke="{GRAU}" stroke-width="1.5"/>')

def leiste(c, r, n, senk, labels, farbe="#222", seite="rechts"):
    """Buchsen- oder Stiftleiste, n Pins ab (c, r)."""
    if senk:
        a(f'<rect x="{X(c)-6}" y="{Y(r)-6}" width="12" height="{(n-1)*P+12}" fill="{farbe}" rx="2"/>')
    else:
        a(f'<rect x="{X(c)-6}" y="{Y(r)-6}" width="{(n-1)*P+12}" height="12" fill="{farbe}" rx="2"/>')
    for i in range(n):
        cc, rr = (c, r + i) if senk else (c + i, r)
        a(f'<rect x="{X(cc)-3}" y="{Y(rr)-3}" width="6" height="6" fill="#e0c050"/>')
        if labels and labels[i]:
            if senk:
                if seite == "rechts":
                    text(X(cc) + 10, Y(rr) + 4, labels[i], 9, "start", "#222")
                else:
                    text(X(cc) - 10, Y(rr) + 4, labels[i], 9, "end", "#222")
            else:
                text(X(cc), Y(rr) + 18, labels[i], 9, "middle", "#222")

def widerstand(c1, r, c2, wert):
    loet(c1, r); loet(c2, r)
    a(f'<line x1="{X(c1)}" y1="{Y(r)}" x2="{X(c2)}" y2="{Y(r)}" stroke="#777" stroke-width="2"/>')
    mx = (X(c1) + X(c2)) / 2
    a(f'<rect x="{mx-16}" y="{Y(r)-5}" width="32" height="10" rx="3" fill="#d9c08c" stroke="#7a6a45"/>')
    text(mx, Y(r) - 8, wert, 9, "middle", "#444")

# ------------------------------------------------------------ Versorgung
# X1: 12 V (über Feinsicherung 3 A in der Zuleitung), senkrecht am linken Rand
a(f'<rect x="{X(0)-13}" y="{Y(1)-9}" width="22" height="{2*P+18}" rx="2" fill="#2a7de1" opacity="0.85"/>')
loet(0, 1); loet(0, 3)
text(X(0) + 12, Y(1) + 4, "+12V", 10, c=ROT, weight="bold")
text(X(0) + 12, Y(3) + 4, "GND", 10, c=BLAU, weight="bold")
text(X(0) - 4, Y(0) - 28, "X1", 11, weight="bold")

# +12 V nur am Eingang blank (Spalte 0–4, weit weg von der Logik). Ab dort als
# isolierte Litze 0,5 mm² zu Step-down und VM der Treiber (keine blanke Schiene
# neben den Logik-Pins, Prüfbericht K2). GND-Schiene Reihe 11.
bruecke([(0, 1), (4, 1)], ROT, 6)
bruecke([(0, 3), (4, 3)], BLAU, 6)
bruecke([(0, 3), (0, 11), (60, 11)], BLAU, 7)
text(X(61), Y(11) + 4, "GND", 10, c=BLAU, weight="bold")
# Sammel-Elko 470 µF / 25 V (Plus 2/1, Minus 2/3) und Suppressordiode P6KE15A (Kathode 4/1)
a(f'<circle cx="{X(2)}" cy="{Y(2)}" r="12" fill="#263238" opacity="0.9"/>')
text(X(2), Y(2) + 3, "470µ", 7, "middle", "white", "bold")
loet(2, 1, ROT); loet(2, 3, BLAU)
a(f'<rect x="{X(4)-5}" y="{Y(1)+4}" width="10" height="{2*P-8}" rx="2" fill="#555"/>')
a(f'<rect x="{X(4)-5}" y="{Y(1)+4}" width="10" height="4" fill="#ddd"/>')
text(X(4) + 9, Y(2) + 3, "TVS", 8, "start", "#333", "bold")
loet(4, 1, ROT); loet(4, 3, BLAU)
# 12-V-Litze zu VM aller Treiber (oberer Rand, Reihe 0)
_vm = [3] + [c + 5 for c in (24, 34, 44, 54)]
for i in range(4):
    start = (3, 1) if i == 0 else (_vm[i], 2)
    draht(start, (_vm[i + 1], 2), ROT, knick=[(start[0], 0), (_vm[i + 1], 0)], w=4)
text(X(61), Y(0) + 4, "+12 V (Litze)", 10, c=ROT, weight="bold")

# Step-down 12 V -> 5 V
a(f'<rect x="{X(2)-8}" y="{Y(5)-8}" width="{4*P+16}" height="{4*P+16}" rx="3" fill="#2e5d8a" opacity="0.35" stroke="#2e5d8a"/>')
text(X(4), Y(7) - 2, "Step-down", 9, "middle", "#123", "bold")
text(X(4), Y(7) + 10, "12→5 V", 9, "middle", "#123")
for (c, r, l) in ((2, 5, "IN+"), (2, 9, "IN−"), (6, 5, "OUT+"), (6, 9, "OUT−")):
    loet(c, r)
draht((1, 1), (2, 5), ROT, knick=[(1, 5)], w=4)  # +12 V -> IN+ (Litze)
bruecke([(2, 9), (2, 11)], BLAU, 4)             # IN- -> GND
bruecke([(6, 9), (6, 11)], BLAU, 4)             # OUT- -> GND
text(X(1) - 2, Y(5) - 7, "IN+", 8, "end", "#123")
text(X(7) + 2, Y(5) - 7, "OUT+", 8, "start", "#123")

# ------------------------------------------------------------ TMC2209
# Buchsenleisten 2 × 1×8, Abstand 5 Löcher (12,7 mm). Links Logik, rechts Leistung.
LINKS = ["EN", "MS1", "MS2", "UART", "", "", "STEP", "DIR"]
RECHTS = ["VM", "GND", "2B", "2A", "1A", "1B", "VIO", "GND"]
BASIS = [24, 34, 44, 54]
for i, c in enumerate(BASIS):
    a(f'<rect x="{X(c)-10}" y="{Y(2)-12}" width="{5*P+20}" height="{7*P+24}" fill="#1b5e20" opacity="0.18" stroke="#1b5e20" rx="4"/>')
    text(X(c) + 5 * P / 2, Y(2) + 3.5 * P + 4, f"TMC {i+1}", 12, "middle", "#1b5e20", "bold")
    text(X(c) + 5 * P / 2, Y(2) + 4.5 * P + 4, f"Adr. {i}", 10, "middle", "#1b5e20")
    leiste(c, 2, 8, True, LINKS, seite="links")
    leiste(c + 5, 2, 8, True, None)
    for k, l in enumerate(RECHTS):
        text(X(c + 5) - 9, Y(2 + k) + 4, l, 8, "end", "#1b5e20")
    # Leistung: VM an +12 V, Elko 100 µF, GND über Spalte c+4 zur Schiene
    bruecke([(c + 5, 2), (c + 6, 2)], ROT, 5)
    bruecke([(c + 6, 3), (c + 5, 3), (c + 4, 3), (c + 4, 11)], BLAU, 5)
    bruecke([(c + 5, 9), (c + 4, 9)], BLAU, 5)
    a(f'<circle cx="{X(c+6)+7}" cy="{(Y(2)+Y(3))/2}" r="11" fill="#263238" opacity="0.9"/>')
    text(X(c + 6) + 7, (Y(2) + Y(3)) / 2 + 3, "C", 9, "middle", "white", "bold")
    loet(c + 6, 2, ROT); loet(c + 6, 3, BLAU)
    # Motor: JST-XH 4-polig senkrecht in Spalte c+7, Reihen 4..7
    a(f'<rect x="{X(c+7)-7}" y="{Y(4)-8}" width="16" height="{3*P+16}" fill="#fafafa" stroke="#555" rx="2"/>')
    for k in range(4):
        bruecke([(c + 5, 4 + k), (c + 7, 4 + k)], DUNKEL, 4)
        loet(c + 7, 4 + k)
    text(X(c + 7) + 1, Y(4) - 12, f"M{i+1}", 10, "middle", "#111", "bold")

# Signal-Sammelschienen (blank, Unterseite): EN Reihe 12, UART Reihe 13, 3,3 V Reihe 14
bruecke([(22, 12), (60, 12)], LILA, 4)
bruecke([(22, 13), (60, 13)], TUERKIS, 4)
bruecke([(22, 14), (60, 14)], ORANGE, 4)
text(X(61), Y(12) + 4, "EN", 9, c=LILA, weight="bold")
text(X(61), Y(13) + 4, "UART", 9, c=TUERKIS, weight="bold")
text(X(61), Y(14) + 4, "3,3 V", 9, c=ORANGE, weight="bold")

for i, c in enumerate(BASIS):
    draht((c, 2), (c + 1, 12), LILA, knick=(c + 1, 2))             # EN
    draht((c, 5), (c + 2, 13), TUERKIS, knick=(c + 2, 5))          # UART
    draht((c + 5, 8), (c + 3, 14), ORANGE, knick=(c + 3, 8))       # VIO
    ms1_hoch, ms2_hoch = i & 1, (i >> 1) & 1                         # Adresse 0..3
    draht((c, 3), (c - 1, 14 if ms1_hoch else 11), ORANGE if ms1_hoch else BLAU, knick=(c - 1, 3))
    draht((c, 4), (c - 2, 14 if ms2_hoch else 11), ORANGE if ms2_hoch else BLAU, knick=(c - 2, 4))
# EN-Pull-up 10 kΩ stehend zwischen EN- und 3,3-V-Schiene
loet(60, 12); loet(60, 14)
a(f'<rect x="{X(60)-5}" y="{Y(12)}" width="10" height="{2*P}" rx="3" fill="#d9c08c" stroke="#7a6a45"/>')
text(X(60) - 9, Y(13) + 3, "10k", 8, "end", "#444")

# ------------------------------------------------------------ ESP32 DevKitC V4 (liegend)
# USB nach links zum Rand (zum Flashen erreichbar), Antenne nach rechts.
# Obere Leiste Reihe 23, untere Reihe 33, Spalten 2..20 (Abstand 10 Löcher = 25,4 mm).
ET, EB, E0 = 23, 33, 2
OBEN = ["5V", "CMD", "SD3", "SD2", "13", "GND", "12", "14", "27", "26", "25", "33", "32", "35", "34", "39", "36", "EN", "3V3"]
UNTEN = ["CLK", "SD0", "SD1", "15", "2", "0", "4", "16", "17", "5", "18", "19", "GND", "21", "RX", "TX", "22", "23", "GND"]
a(f'<rect x="{X(E0)-26}" y="{Y(ET)-14}" width="{18*P+44}" height="{(EB-ET)*P+28}" fill="#37474f" opacity="0.16" stroke="#37474f" rx="4"/>')
a(f'<rect x="{X(0)-8}" y="{Y(26)}" width="{2*P}" height="{4*P}" fill="#90a4ae" stroke="#37474f" rx="2"/>')
text(X(0) + 7, Y(31) + 8, "USB", 9, "middle", "#37474f", "bold")
text(X(E0) + 9 * P, Y(28) + 4, "ESP32 DevKitC V4", 13, "middle", "#37474f", "bold")
text(X(E0) + 9 * P, Y(29) + 6, "(liegend, Bauteile oben)", 9, "middle", "#37474f")
text(X(21) + 6, Y(28) + 4, "Ant.", 9, "start", "#37474f")
def kopf(c, r, l, oben):
    a(f'<rect x="{X(c)-3}" y="{Y(r)-3}" width="6" height="6" fill="#e0c050"/>')
    yy = Y(r) - 9 if oben else Y(r) + 16
    a(f'<text x="{X(c)}" y="{yy}" font-size="8" text-anchor="middle" fill="#222" '
      f'transform="rotate(-60 {X(c)} {yy})">{esc(l)}</text>')
a(f'<rect x="{X(E0)-6}" y="{Y(ET)-6}" width="{18*P+12}" height="12" fill="#222" rx="2"/>')
a(f'<rect x="{X(E0)-6}" y="{Y(EB)-6}" width="{18*P+12}" height="12" fill="#222" rx="2"/>')
for i, l in enumerate(OBEN): kopf(E0 + i, ET, l, True)
for i, l in enumerate(UNTEN): kopf(E0 + i, EB, l, False)
def esp(name, leiste=None):
    if leiste != "unten" and name in OBEN: return (E0 + OBEN.index(name), ET)
    return (E0 + UNTEN.index(name), EB)

# Versorgung
# Schottky-Diode 1N5822 von Step-down OUT+ (Anode 6/5) nach 10/5 (Kathode):
# verhindert Rückspeisung, wenn beim Flashen USB steckt (Prüfbericht K3).
loet(6, 5); loet(10, 5)
a(f'<line x1="{X(6)}" y1="{Y(5)}" x2="{X(10)}" y2="{Y(5)}" stroke="#777" stroke-width="2"/>')
a(f'<rect x="{X(7)}" y="{Y(5)-6}" width="{2*P}" height="12" rx="2" fill="#222"/>')
a(f'<rect x="{X(9)-4}" y="{Y(5)-6}" width="4" height="12" fill="#ddd"/>')
text(X(8), Y(5) - 9, "1N5822", 8, "middle", "#333")
draht(esp("5V"), (10, 5), ROT, knick=[(2, 13), (10, 13)], w=4)         # 5 V hinter der Diode
draht(esp("3V3"), (23, 14), ORANGE, knick=[(23, 23)])                    # 3,3 V auf die Schiene
draht(esp("13"), (22, 12), LILA, knick=[(6, 12)])                        # EN aller Treiber
draht((20, EB), (28, 28), BLAU, knick=[(21, EB), (21, 28)], w=4)        # ESP-GND an die Stecker-GND
draht((28, 11), (28, 28), BLAU, w=4)                                     # Stecker-GND an die Haupt-GND

# STEP / DIR (obere Leiste: über Gassen Reihe 15..19 zu den Treibern)
oben_wege = [("26", 15, 20, 9, 24), ("25", 16, 21, 8, 24), ("33", 17, 30, 9, 34),
             ("27", 18, 31, 8, 34), ("32", 19, 41, 8, 44)]
for gpio, gasse, spalte, reihe, ziel in oben_wege:
    x, y = esp(gpio)
    draht((x, y), (ziel, reihe), "#e65100" if reihe == 8 else "#ad1457",
          knick=[(x, gasse), (spalte, gasse), (spalte, reihe)])
# untere Leiste: über Gassen Reihe 36..38
unten_wege = [("4", 36, 40, 9, 44), ("19", 37, 50, 9, 54), ("18", 38, 51, 8, 54)]
for gpio, gasse, spalte, reihe, ziel in unten_wege:
    x, y = esp(gpio, "unten")
    draht((x, y), (ziel, reihe), "#e65100" if reihe == 8 else "#ad1457",
          knick=[(x, gasse), (spalte, gasse), (spalte, reihe)])

# UART: TX über 1 kΩ, RX direkt, Knoten nach oben auf die UART-Schiene
widerstand(22, 35, 26, "1 kΩ")
x, y = esp("TX"); draht((x, y), (22, 35), TUERKIS, knick=[(x, 35)])
x, y = esp("RX"); draht((x, y), (26, 35), TUERKIS, knick=[(x, 34), (26, 34)])
draht((26, 35), (27, 13), TUERKIS, knick=[(27, 35)])

# Stecker OLED, RTC, LEDs (Reihe 27), GND-Schiene Reihe 28
leiste(30, 27, 4, False, None)
leiste(35, 27, 4, False, None)
leiste(41, 27, 3, False, None)
for c, l in list(zip(range(30, 34), ["GND", "VCC", "SCL", "SDA"])) + list(zip(range(35, 39), ["GND", "VCC", "SCL", "SDA"])) \
        + list(zip(range(41, 44), ["5V", "DIN", "GND"])):
    kopf(c, 27, l, True)
text(X(31) + 7, Y(29) + 12, "J2 OLED", 10, "middle", weight="bold")
text(X(36) + 7, Y(29) + 12, "J3 RTC", 10, "middle", weight="bold")
text(X(42), Y(29) + 12, "J4 LEDs", 10, "middle", weight="bold")
bruecke([(28, 28), (43, 28)], BLAU, 5)
for c in (30, 35, 43):
    bruecke([(c, 27), (c, 28)], BLAU, 4)
# I2C: SDA 21, SCL 22, weiter zur RTC; VCC an 3,3 V
x, y = esp("21"); draht((x, y), (33, 27), GRUEN, knick=[(x, 30), (33, 30)])
x, y = esp("22"); draht((x, y), (32, 27), GRUEN, knick=[(x, 29), (32, 29)])
draht((32, 27), (37, 27), GRUEN, knick=[(32, 26), (37, 26)])
draht((33, 27), (38, 27), GRUEN, knick=[(33, 25), (38, 25)])
draht((31, 27), (29, 14), ORANGE, knick=[(31, 24), (29, 24)])
draht((36, 27), (34, 14), ORANGE, knick=[(36, 24), (34, 24)])
# WS2812: GPIO 23 über 330 Ω, 5 V vom ESP32-5V-Pin
widerstand(22, 31, 26, "330 Ω")
x, y = esp("23"); draht((x, y), (22, 31), "#0097a7", knick=[(x, 31)])
draht((26, 31), (42, 27), "#0097a7", knick=[(42, 31)])
draht(esp("5V"), (41, 27), ROT, knick=[(2, 32), (41, 32)], w=4)
# Elko 220 µF / 10 V direkt an J4 (Plus 41/26 an 5 V, Minus 43/26 an GND)
bruecke([(41, 26), (41, 27)], ROT, 4)
bruecke([(43, 26), (43, 27)], BLAU, 4)
a(f'<circle cx="{X(42)}" cy="{Y(26)-2}" r="10" fill="#263238" opacity="0.9"/>')
text(X(42), Y(26) + 1, "220µ", 7, "middle", "white", "bold")
loet(41, 26, ROT); loet(43, 26, BLAU)

# Not-Aus (J5) und RS485-Reserve (J6) am rechten Rand
leiste(62, 24, 2, True, None)
leiste(62, 27, 3, True, None)
for r, l in ((24, "SIG"), (25, "GND"), (27, "TX14"), (28, "RX35"), (29, "GND")):
    text(X(62) + 10, Y(r) + 4, l, 9, "start", "#222")
text(X(62) + 10, Y(23) - 2, "J5 Not-Aus", 10, "start", weight="bold")
text(X(62) + 10, Y(31) + 4, "J6 RS485 (Reserve)", 10, "start", weight="bold")
# Pull-up 10 kΩ für den Not-Aus: von der 3,3-V-Schiene (Spalte 60) nach SIG
bruecke([(60, 14), (60, 16)], ORANGE, 4)
loet(60, 16); loet(60, 20)
a(f'<rect x="{X(60)-5}" y="{Y(16)+8}" width="10" height="{4*P-16}" rx="3" fill="#d9c08c" stroke="#7a6a45"/>')
text(X(60) - 9, Y(18) + 3, "10k", 8, "end", "#444")
bruecke([(60, 20), (60, 24), (62, 24)], PINK, 4)
# Schutz des Eingangs: 1 kΩ in Reihe, 100 nF nach GND (Störungen, ESD)
x, y = esp("34"); draht((x, y), (55, 24), PINK, knick=[(x, 22), (55, 22)])
widerstand(55, 24, 59, "1 kΩ")
draht((59, 24), (60, 24), PINK)
loet(55, 26)
a(f'<rect x="{X(55)-6}" y="{Y(24)+5}" width="12" height="{2*P-10}" rx="2" fill="#e0a030" stroke="#7a5a10"/>')
text(X(55) - 9, Y(25) + 3, "100n", 8, "end", "#444")
draht((55, 26), (61, 25), BLAU, knick=[(61, 26)])
x, y = esp("14"); draht((x, y), (62, 27), GRAU, knick=[(x, 21), (58, 21), (58, 27)])
x, y = esp("35"); draht((x, y), (62, 28), GRAU, knick=[(x, 20), (59, 20), (59, 28)])
draht((62, 25), (61, 11), BLAU, knick=[(61, 25)])
draht((62, 29), (61, 25), BLAU, knick=[(61, 29)])
bruecke([(60, 11), (61, 11)], BLAU, 7)

# ------------------------------------------------------------ Legende
ly = Y(RE - 1) + 44
text(20, ly, "Legende", 14, weight="bold")
leg = [
    (ROT, 6, None, "+12 V blank nur am Eingang X1 (Spalte 0–4)"),
    (ROT, 4, "10,4", "Litze 0,5 mm² isoliert: +12 V zu VM und Step-down, 5 V, GND des ESP32"),
    (BLAU, 7, None, "GND (blank, Schiene Reihe 11 und 37)"),
    (DUNKEL, 4, None, "Motorspulen Treiber → Stecker M1–M4"),
    (LILA, 4, None, "EN-Sammelschiene Reihe 12 (alle Treiber, GPIO 13, 10 kΩ nach 3,3 V)"),
    (TUERKIS, 4, None, "UART-Sammelschiene Reihe 13 (TX 17 über 1 kΩ, RX 16 direkt)"),
    (ORANGE, 4, None, "3,3-V-Schiene Reihe 14 (VIO, MS-Brücken, Pull-ups, OLED, RTC)"),
    ("#e65100", 2, "6,3", "STEP (isolierter Draht)"),
    ("#ad1457", 2, "6,3", "DIR (isolierter Draht)"),
    (GRUEN, 2, "6,3", "I2C: SDA 21, SCL 22 (OLED 0x3C, RTC 0x68)"),
    (ROT, 4, "10,4", "5 V hinter der Diode 1N5822 (ESP32 und LEDs), Litze 0,5 mm²"),
    ("#0097a7", 2, "6,3", "WS2812-Daten (GPIO 23 über 330 Ω)"),
    (PINK, 2, "6,3", "Not-Aus (GPIO 34 über 1 kΩ, 100 nF nach GND, 10 kΩ nach 3,3 V)"),
    (GRAU, 2, "6,3", "RS485-Reserve (GPIO 14/35), nur bei Bedarf"),
]
for i, (c, w, dash, t) in enumerate(leg):
    yy = ly + 22 + i * 19
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="20" y1="{yy-4}" x2="60" y2="{yy-4}" stroke="{c}" stroke-width="{w}"{d}/>')
    text(70, yy, t, 12)
hx = 640
text(hx, ly, "Hinweise", 14, weight="bold")
hinw = [
    "• Treiber-Adressen über MS1/MS2: TMC1 0 (GND/GND), TMC2 1 (3,3V/GND), TMC3 2 (GND/3,3V), TMC4 3 (3,3V/3,3V).",
    "• Pinbelegung der BTT TMC2209 V1.3 vor dem Löten mit dem Aufdruck vergleichen (EN, MS1, MS2, UART).",
    "• Prüfen, ob PDN_UART am Stift anliegt oder per Lötbrücke auf dem Modul freigeschaltet werden muss.",
    "• Prüfen, ob das Treibermodul am EN einen eigenen Pull-down hat (sonst halbe Spannung am EN).",
    "• ESP32 liegt mit USB zum Rand (Flashen). Abstand der Leisten vor dem Löten nachmessen (10 Raster = 25,4 mm).",
    "• STEP/DIR laufen in eigenen Gassen (Reihe 15–19 und 36–38) – isolierte Drähte dürfen sich kreuzen.",
    "• Elko C (100 µF / 35 V): Plus an VM (rot), Minus an GND (blau). Polung beachten!",
    "• Zuleitung: Sicherung 3 A träge, dann Verpolschutz SB560 (Kathode Richtung X1), dann X1.",
    "• Step-down auf 5,3 V stellen (hinter der Diode ca. 4,9 V), Poti danach mit Lack sichern.",
    "• Step-down-Modul über Drahtbeine anschließen, Lage im Bild nur schematisch (Module sind größer).",
    "• Vor dem Stecken der Module: kein Durchgang zwischen +12 V, GND, EN, UART und 3,3 V (alle Paare messen).",
    "• USB zum Flashen nur stecken, wenn die Diode 1N5822 eingebaut ist (sonst vorher 12 V trennen).",
    "• Motoren nie unter Spannung an- oder abstecken. Das zerstört den TMC2209.",
    "• DS3231 mit CR2032: Ladediode/Widerstand am Modul entfernen (siehe Verkabelung).",
]
for i, t in enumerate(hinw):
    text(hx, ly + 22 + i * 19, t, 12)
a('</svg>')
open(sys.argv[1], 'w').write("\n".join(o))
