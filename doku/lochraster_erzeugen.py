# Erzeugt doku/lochraster-lichtsteuerung.svg (Lochraster-Layout der Lichtsteuerung).
# Aufruf: python doku/lochraster_erzeugen.py doku/lochraster-lichtsteuerung.svg
#
# Platine: Europlatine 160 × 100 mm, Raster 2,54 mm = 63 × 39 Löcher.
# Koordinaten: Spalte 0..62 (links nach rechts), Reihe 0..38 (oben nach unten).
# Ansicht von OBEN (Bauteilseite). Die Verbindungen auf der Unterseite
# (Lötbrücken, Drähte) sind durchscheinend eingezeichnet.
import sys

SP, RE = 63, 39            # Spalten, Reihen
P = 15                     # Pixel pro Raster
OX, OY = 60, 150           # linke obere Ecke des Lochs (0, 0)
W, H = OX * 2 + (SP - 1) * P + 300, OY + (RE - 1) * P + 330

ROT, BLAU, GRUEN, ORANGE, GRAU, DUNKEL = "#c62828", "#1565c0", "#2e7d32", "#ef6c00", "#888", "#333"
o = []
def a(s): o.append(s)
def X(c): return OX + c * P
def Y(r): return OY + r * P
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def text(x, y, t, size=12, anchor="start", c="#111", weight="normal"):
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}">{esc(t)}</text>')
def bruecke(pkte, c, w=4, dash=None):
    """Verbindung auf der Unterseite über Lochpunkte [(spalte, reihe), ...]."""
    d = f' stroke-dasharray="{dash}"' if dash else ''
    pts = " ".join(f"{X(cc)},{Y(rr)}" for cc, rr in pkte)
    a(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" '
      f'stroke-linejoin="round" opacity="0.85"{d}/>')
def loet(c, r, col="#111"):
    a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4.2" fill="{col}"/>')

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  f'font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
text(20, 32, "Lichtsteuerung: Lochraster-Layout (Europlatine 160 × 100 mm, 63 × 39 Löcher)", 20, weight="bold")
text(20, 54, "Ansicht von OBEN (Bauteilseite). Verbindungen auf der Unterseite sind durchscheinend gezeichnet: "
     "beim Löten von unten ist alles SPIEGELVERKEHRT.", 13, c=ROT)
text(20, 76, "11 Kanäle à 30 W (2,5 A), koppelbar. ESP32 und Step-down nicht auf der Platine, ESP32 über Stecker J1. "
     "Sicherungen F2–F13 im Kfz-Sicherungsverteiler, nicht auf der Platine.", 13)

# Platine und Lochraster
a(f'<rect x="{X(0)-P}" y="{Y(0)-P}" width="{(SP+1)*P}" height="{(RE+1)*P}" rx="6" fill="#f4ecd8" stroke="#b49a6a" stroke-width="2"/>')
for r in range(RE):
    for c in range(SP):
        a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="2.2" fill="#c9b48a"/>')
# Spalten- und Reihennummern
for c in range(0, SP, 5):
    text(X(c), Y(0) - P - 6, str(c), 10, "middle", GRAU)
for r in range(0, RE, 5):
    text(X(0) - P - 6, Y(r) + 4, str(r), 10, "end", GRAU)
# Befestigungslöcher M3
for c, r in ((0, 38), (62, 38), (62, 10)):
    a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="7" fill="white" stroke="{GRAU}" stroke-width="1.5"/>')

def klemme2(c, r, labels, farbe="#2a7de1"):
    """Schraubklemme 2-polig, Raster 5,08 mm (2 Löcher), Pins (c, r) und (c+2, r)."""
    a(f'<rect x="{X(c)-9}" y="{Y(r)-13}" width="{2*P+18}" height="20" rx="2" fill="{farbe}" opacity="0.85"/>')
    for i, l in enumerate(labels):
        a(f'<circle cx="{X(c+2*i)}" cy="{Y(r)-6}" r="4" fill="#ddd" stroke="#555"/>')
        loet(c + 2 * i, r)
        text(X(c + 2 * i), Y(r) - 18, l, 10, "middle", "#111")

def mosfet(c, r, name):
    """IRLB8721 stehend, Pins G (c), D (c+1), S (c+2) in Reihe r. Metallfahne nach oben (zu den Klemmen)."""
    a(f'<rect x="{X(c)-8}" y="{Y(r)-36}" width="{2*P+16}" height="10" fill="#aaa" stroke="#666"/>')   # Fahne
    a(f'<rect x="{X(c)-8}" y="{Y(r)-27}" width="{2*P+16}" height="20" fill="#222"/>')                 # Gehäuse
    text(X(c + 1), Y(r) - 13, name, 11, "middle", "white", "bold")
    for i, l in enumerate("GDS"):
        loet(c + i, r)
        text(X(c + i), Y(r) + 15, l, 9, "middle", GRAU)

def widerstand(c1, r1, c2, r2, wert, farbe="#d9c08c"):
    loet(c1, r1); loet(c2, r2)
    a(f'<line x1="{X(c1)}" y1="{Y(r1)}" x2="{X(c2)}" y2="{Y(r2)}" stroke="#777" stroke-width="2"/>')
    mx, my = (X(c1) + X(c2)) / 2, (Y(r1) + Y(r2)) / 2
    senk = c1 == c2
    w, h = (10, 30) if senk else (30, 10)
    a(f'<rect x="{mx-w/2}" y="{my-h/2}" width="{w}" height="{h}" rx="3" fill="{farbe}" stroke="#7a6a45"/>')
    if senk:
        lx = mx - 9 if wert.startswith("10k") else mx + 15
        a(f'<text x="{lx}" y="{my}" font-size="9" text-anchor="middle" fill="#444" '
          f'transform="rotate(-90 {lx} {my})">{esc(wert)}</text>')
    else:
        text(mx, my - 8, wert, 9, "middle", "#444")

# ------------------------------------------------------------ Belegung
RAIL = 24            # GND-Schiene (Reihe)
MOS = 16             # Reihe der MOSFET-Beine
SIG0 = 26            # untere Enden der 100-Ω-Widerstände; Kanal k: Signal in Reihe 25 + k
J1 = 1               # Spalte des Steckers J1
KANAELE = 11
RASTER = 5           # Löcher pro Kanal

# GND-Schiene: Kupferdraht 2,5 mm² über die ganze Breite
bruecke([(J1, RAIL), (62, RAIL)], BLAU, 9)

def x2(c, r1, r2, seite):
    """GND-Einspeisung: 2-polige Klemme senkrecht, Pins (c, r1) und (c, r2)."""
    a(f'<rect x="{X(c)-13}" y="{Y(r1)-9}" width="22" height="{(r2-r1)*P+18}" rx="2" fill="#2a7de1" opacity="0.85"/>')
    for r in (r1, r2):
        a(f'<circle cx="{X(c)-4}" cy="{Y(r)}" r="4" fill="#ddd" stroke="#555"/>')
        loet(c, r)
    if seite == "rechts":
        text(X(c) + 16, Y(r1) + 4, "GND", 11, c=BLAU, weight="bold")
        text(X(c) + 16, Y(r2) + 4, "GND", 11, c=BLAU, weight="bold")

# GND-Einspeisung an beiden Enden der Schiene (je 2 × 2,5 mm² zum Netzteil −V)
x2(62, 24, 26, "rechts")              # Raster 5,08 mm = 2 Löcher; Pin 24 sitzt auf der Schiene
bruecke([(62, 24), (62, 26)], BLAU, 9)
text(X(62) + 16, Y(24) - 2, "X2b", 10, c=BLAU, weight="bold")
text(X(62) + 16, Y(24) + 10, "2 × 2,5 mm² → −V", 10, c=BLAU)
x2(J1, 18, 20, "links")
bruecke([(J1, 18), (J1, RAIL)], BLAU, 9)
text(X(J1) - 8, Y(16) + 4, "X2a GND", 10, "middle", BLAU, "bold")

# J1: Stiftleiste 1 × 12 zum ESP32 (GND, G1 … G11)
a(f'<rect x="{X(J1)-7}" y="{Y(25)-7}" width="14" height="{11*P+14}" fill="#222"/>')
j1 = ["GND"] + [f"G{k}" for k in range(1, KANAELE + 1)]
for i, l in enumerate(j1):
    a(f'<rect x="{X(J1)-3}" y="{Y(25+i)-3}" width="6" height="6" fill="#e0c050"/>')
    text(X(J1) - 12, Y(25 + i) + 4, l, 10, "end", "#111")
text(X(J1) + 12, Y(37) + 8, "J1 → ESP32 (Stiftleiste 1 × 12)", 11, weight="bold")
bruecke([(J1, RAIL), (J1, 25)], BLAU, 4)                        # J1-GND an die Schiene
# SD−: Anschluss für Step-down IN− (Litze 0,5 mm²), Sternpunkt neben J1-GND.
# Keine eigene GND-Leitung vom Step-down zum Netzteil (sonst Masseschleife).
bruecke([(2, 22), (2, RAIL)], BLAU, 4)
loet(2, 22, BLAU)
text(X(0) - P - 4, Y(22) + 4, "SD− →", 10, "end", BLAU, "bold")
a(f'<line x1="{X(0)-P}" y1="{Y(22)}" x2="{X(2)}" y2="{Y(22)}" stroke="{BLAU}" stroke-width="1" stroke-dasharray="3,2"/>')

# ------------------------------------------------------------ Kanäle
for k in range(KANAELE):
    x0 = 3 + RASTER * k
    g, d, s = x0 + 1, x0 + 2, x0 + 3
    sig = 26 + k
    # Klemme LED− (beide Pole verbunden)
    klemme2(d, 2, ["LED−", "LED−"])
    text(X(d + 1), Y(0) - 26, f"K{k+1}", 12, "middle", weight="bold")
    bruecke([(d, 2), (d + 2, 2)], DUNKEL, 6)
    # Drain-Leitung: Klemme → Drain (Draht 0,75 mm² oder dicker)
    bruecke([(d, 2), (d, MOS)], DUNKEL, 6)
    mosfet(g, MOS, f"Q{k+1}")
    # Source → GND-Schiene
    bruecke([(s, MOS), (s, RAIL)], BLAU, 6)
    loet(s, RAIL, BLAU)
    # Gate-Knoten: Gate → Reihe 19, 10 kΩ nach GND, 100 Ω zur Signalreihe
    bruecke([(g, MOS), (g, 19)], "#7b1fa2", 3)
    bruecke([(x0, 19), (g, 19)], "#7b1fa2", 3)
    widerstand(x0, 19, x0, RAIL, "10k")
    loet(x0, RAIL, BLAU)
    widerstand(g, 19, g, SIG0, "100Ω")
    # Signal: von J1 waagerecht zur eigenen Spalte
    bruecke([(J1, sig), (g, sig), (g, SIG0)], GRUEN, 3)

# ------------------------------------------------------------ Legende
ly = Y(RE - 1) + 40
text(20, ly, "Legende", 14, weight="bold")
leg = [
    (BLAU, 9, None, "GND (Schiene und Brücken an X2a/X2b Kupferdraht 2,5 mm², Source-Anschlüsse 1,5 mm²)"),
    (DUNKEL, 6, None, "Drain-Leitung LED− (Draht mind. 0,75 mm², 2,5 A)"),
    (GRUEN, 3, None, "Signal vom ESP32 (isolierter Draht, z. B. Wire-Wrap: die Reihen liegen dicht nebeneinander)"),
    ("#7b1fa2", 3, None, "Gate-Knoten (Gate, 10 kΩ, 100 Ω)"),
]
for i, (c, w, dash, t) in enumerate(leg):
    yy = ly + 22 + i * 20
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="20" y1="{yy-4}" x2="60" y2="{yy-4}" stroke="{c}" stroke-width="{w}"{d}/>')
    text(70, yy, t, 12)
hx = 640
text(hx, ly, "Hinweise", 14, weight="bold")
hinw = [
    "• Die 100-Ω-Widerstände liegen oben und überspannen die GND-Schiene (Reihe 24) ohne Kontakt.",
    "• MOSFET-Fahnen (= Drain) zeigen zu den Klemmen. Nur 2,5 mm Abstand: gerade einlöten, nie berühren lassen.",
    "• +12 V geht NICHT über die Platine: Netzteil → F1 40 A → Sicherungsverteiler (11 × 4 A) → LED+.",
    "• Vor dem ersten Einschalten: Durchgang GND ↔ jede Drain-Leitung prüfen (darf keiner sein).",
    "• J1 → ESP32: GND und G1–G11 an die GPIOs laut Tabelle. 5 V kommt direkt vom Step-down (neben der Platine).",
    "• Zwei Kanäle für einen Streifen über 30 W: beide LED−-Klemmen an den Streifen, in der Firmware koppeln.",
    "• GND an beiden Enden einspeisen (X2a und X2b, je 2 × 2,5 mm²). Drei Befestigungslöcher M3 am Rand.",
    "• Step-down IN− nur an SD− (Sternpunkt bei J1), keine eigene Leitung zum Netzteil. Litzen mit Aderendhülsen.",
    "• Erster Test: Kanal auf 100 % bei 2,5 A, Spannung Drain–Source messen: höchstens 0,10 V.",
]
for i, t in enumerate(hinw):
    text(hx, ly + 22 + i * 20, t, 12)
a('</svg>')
open(sys.argv[1], 'w').write("\n".join(o))
