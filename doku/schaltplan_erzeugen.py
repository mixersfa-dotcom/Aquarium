# Erzeugt doku/schaltplan-lichtsteuerung.svg. Aufruf: python doku/schaltplan_erzeugen.py doku/schaltplan-lichtsteuerung.svg
import sys
W, H = 1700, 920
o = []
def a(s): o.append(s)
ROT, BLAU, GRAU, SCHWARZ = "#c62828", "#1565c0", "#666", "#111"
def line(x1,y1,x2,y2,c=SCHWARZ,w=2,dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>')
def text(x,y,t,size=13,anchor="start",c=SCHWARZ,weight="normal"):
    t = t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}">{t}</text>')
def rect(x,y,w,h,c=SCHWARZ,fill="none",dash=None,r=0):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{c}" stroke-width="2" fill="{fill}"{d}/>')
def dot(x,y,c=SCHWARZ): a(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>')
def klemme(x,y): a(f'<circle cx="{x}" cy="{y}" r="5" fill="white" stroke="{SCHWARZ}" stroke-width="2"/>')
def r_v(x,y1,y2,label,c=SCHWARZ):  # Widerstand senkrecht
    m=(y1+y2)/2; line(x,y1,x,m-16,c); rect(x-6,m-16,12,32); line(x,m+16,x,y2,c); text(x+10,m+4,label,12)
def r_h(x1,x2,y,label):  # Widerstand waagerecht
    m=(x1+x2)/2; line(x1,y,m-16,y); rect(m-16,y-6,32,12); line(m+16,y,x2,y); text(m,y-10,label,12,"middle")
def sich_v(x,y1,y2,label,c=ROT):  # Sicherung senkrecht
    m=(y1+y2)/2; line(x,y1,x,m-14,c); rect(x-7,m-14,14,28,c); line(x,m-14,x,m+14,c,1.5); line(x,m+14,x,y2,c); text(x+11,m+4,label,12)
def mosfet(cx,cy,name):
    # N-Kanal-MOSFET, Drain oben (cy-40), Source unten (cy+40), Gate links (cx-30, cy)
    line(cx,cy-40,cx,cy-18); line(cx,cy+18,cx,cy+40)
    line(cx-12,cy-18,cx,cy-18); line(cx-12,cy+18,cx,cy+18); line(cx-12,cy,cx,cy)
    for yy in (cy-24,cy-4,cy+12): line(cx-12,yy,cx-12,yy+12,SCHWARZ,3)
    line(cx-20,cy-20,cx-20,cy+20,SCHWARZ,2)   # Gate-Platte
    line(cx-36,cy+14,cx-20,cy+14)              # Gate-Anschluss
    a(f'<polygon points="{cx-11},{cy} {cx-3},{cy-5} {cx-3},{cy+5}" fill="{SCHWARZ}"/>')
    line(cx,cy,cx,cy+18)
    text(cx+8,cy-26,"D",11,c=GRAU); text(cx+8,cy+36,"S",11,c=GRAU); text(cx-38,cy+30,"G",11,c=GRAU)
    text(cx+8,cy-62,name,13,weight="bold"); text(cx+8,cy-48,"IRLB8721",11,c=GRAU)

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
text(20,32,"Lichtsteuerung: 11 Kanäle für 12-V-LED-Streifen (MOSFET IRLB8721, selbst gelötet, koppelbar)",20,weight="bold")
text(20,54,"Stand 2026-12-01 · Board und GPIOs festgelegt · Leistung je Kanal gerechnet mit 30 W (2,5 A)",13,c=GRAU)

Y12, YGND = 130, 760
# Netzteil
rect(20,85,170,120,fill="#fafafa"); text(105,108,"Netzteil 12 V",14,"middle",weight="bold")
text(105,126,"z. B. Mean Well LRS-450-12",11,"middle",GRAU); text(105,141,"(mind. 400 W bei 11 × 30 W)",11,"middle",GRAU)
text(30,170,"230 V: L / N / PE",11,c=GRAU); text(30,186,"(Schutzleiter anschließen)",11,c=GRAU)
klemme(190,Y12); text(196,Y12-8,"+V",12,c=ROT)
klemme(190,185); text(196,180,"−V",12,c=BLAU)
# Hauptsicherung
line(195,Y12,225,Y12,ROT,3); rect(225,Y12-7,40,14,ROT); line(225,Y12,265,Y12,ROT,1.5); text(245,Y12+24,"F1  40 A träge",12,"middle",ROT)
line(265,Y12,1680,Y12,ROT,4); text(1680,Y12-8,"+12 V (Leitung 6 mm²) → Sicherungsverteiler, 12 Plätze",12,"end",ROT)
line(195,185,210,185,BLAU,3); line(210,185,210,YGND,BLAU,4)
line(210,YGND,1680,YGND,BLAU,4); text(1680,YGND+18,"GND: an beiden Enden der Platinen-Schiene je 2 × 2,5 mm² zum Netzteil (X2a, X2b)",12,"end",BLAU)

# Step-down
rect(40,250,150,70,fill="#fafafa"); text(115,275,"Step-down",14,"middle",weight="bold"); text(115,293,"12 V → 5 V, mind. 1 A",11,"middle",GRAU)
text(115,309,"z. B. MP1584 / LM2596",11,"middle",GRAU)
dot(280,Y12,ROT); sich_v(280,Y12,265,"F13 1 A"); line(280,265,252,265,ROT); line(228,265,190,265,ROT); text(196,260,"IN+",11,c=ROT)
# D3 1N5819 Verpolschutz: Anode rechts (F13), Kathode links (Step-down)
a(f'<path d="M 250 257 L 250 273 L 236 265 Z" fill="{SCHWARZ}"/>'); line(234,257,234,273,SCHWARZ,2.5); line(234,265,228,265,ROT)
text(242,250,"D3 1N5819",10,"middle",ROT)
line(190,305,210,305,BLAU); dot(210,305,BLAU); text(118,334,"IN−: nur an die Platinen-GND (SD−)",10,"middle",BLAU)
# ESP32
rect(40,380,170,330,fill="#f3f7fb"); text(125,404,"ESP32",15,"middle",weight="bold"); text(125,420,"ESP32-WROOM-32U",11,"middle",GRAU); text(125,434,"DevKitC V4 (Antenne!)",11,"middle",GRAU)
line(60,320,60,340,ROT); line(60,362,60,380,ROT)
# D4 1N5822 Rückspeiseschutz: Anode oben (Step-down OUT+), Kathode unten (ESP32 5V)
a(f'<path d="M 52 342 L 68 342 L 60 356 Z" fill="{SCHWARZ}"/>'); line(52,358,68,358,SCHWARZ,2.5); line(60,358,60,362,ROT)
text(72,348,"D4 1N5822",10,c=ROT); text(72,362,"OUT+ (5,3 V) → 5V",10,c=ROT)
line(125,710,125,YGND,BLAU); dot(125,YGND,BLAU); text(131,738,"GND",11,c=BLAU)
gpios = [16,17,18,19,21,22,23,25,26,27,32]
for i,g in enumerate(gpios):
    y = 455 + i*22
    line(210,y,232,y); text(204,y+4,f"GPIO{g}",12,"end")
    text(238,y+4,f"J1 → G{i+1}",12,c=GRAU)

# Kanäle
X0, DX = 380, 117
for i,g in enumerate(gpios):
    cx = X0 + i*DX
    dot(cx,Y12,ROT)
    sich_v(cx,Y12,215,f"F{i+2} 4 A",ROT)
    klemme(cx,228); text(cx+9,232,f"LED+ K{i+1}",11,c=ROT)
    line(cx,215,cx,223,ROT)
    rect(cx-40,250,80,80,GRAU,"#fffde7",dash="5,4"); text(cx,280,"LED-Streifen",11,"middle"); text(cx,296,f"Kanal {i+1}",12,"middle",weight="bold"); text(cx,312,"12 V, ≤ 30 W",11,"middle",GRAU)
    line(cx,233,cx,250,ROT,2,"4,3"); line(cx,330,cx,347,SCHWARZ,2,"4,3")
    klemme(cx,352); text(cx+9,356,f"LED− K{i+1}",11)
    line(cx,357,cx,440)
    mosfet(cx,480,f"Q{i+1}")
    line(cx,520,cx,YGND,BLAU,2.5); dot(cx,YGND,BLAU)
    # Gate-Netz
    gx = cx-36; gy = 494
    line(gx,gy,gx-8,gy); dot(gx-8,gy)
    r_h(gx-62,gx-8,gy,"100 Ω")
    text(gx-64,gy+18,f"GPIO{g}",11,"end",c=GRAU) if False else None
    line(gx-62,gy,gx-62,gy+40); text(gx-60,gy+56,f"G{i+1} ← GPIO{g}",11,"middle",GRAU)
    r_v(gx-8,gy,640,"10 kΩ")
    line(gx-8,640,gx-8,YGND,BLAU,1.5); dot(gx-8,YGND,BLAU)

# Platinenrahmen
rect(300,365,1360,365,GRAU,dash="8,6"); text(1655,382,"Lochrasterplatine (Layout: lochraster-lichtsteuerung.svg)",12,"end",GRAU)

# Hinweise
hy = 800
text(20,hy,"Hinweise",14,weight="bold")
notes = [
 "• Strom der Streifen nicht über die Lochraster-Leiterbahnen: +12 V geht von F2–F12 direkt zum Streifen, die GND-Rückleitung über eine Kupferdraht-Schiene (2,5 mm²) zur GND-Klemme. F2–F13 sitzen in einem Kfz-Sicherungsverteiler.",
 "• 10 kΩ Gate–GND hält jeden Kanal beim Einschalten, Flashen und Neustart sicher aus. 100 Ω begrenzt den Umladestrom des Gates.",
 "• GND von Netzteil, Step-down und ESP32 sind verbunden (gemeinsame Masse). Step-down (mit eigener Sicherung F13) sitzt neben der Platine und versorgt den ESP32. Der ESP32 hängt über Stecker J1 (GND, G1–G11) an der Platine.",
 "• IRLB8721 von vorn (Schrift lesbar, Beine unten): links G, Mitte D, rechts S. Die Metallfahne ist D (nicht mit GND verbinden).",
]
notes.append("• Koppeln: Ein Kanal kann in der Firmware einem anderen folgen. Für einen Streifen über 30 W beide LED−-Klemmen anschließen und koppeln (Sicherung und Leitung für den Gesamtstrom auslegen).")
for j,n in enumerate(notes): text(20,hy+22+j*18,n,12)
a('</svg>')
open(sys.argv[1],'w').write("\n".join(o))
