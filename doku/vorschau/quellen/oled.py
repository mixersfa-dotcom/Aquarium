# Nachbildung der OLED-Anzeige der Dosierpumpe (128 x 64, 1 Bit), wie in dosierpumpe.yaml.
# Zweifarbiges Modul: Reihen 0..15 gelb, 16..63 blau.
# Aufruf aus dem Projektordner: python doku/vorschau/quellen/oled.py
from PIL import Image, ImageDraw, ImageFont

# Pfad zur Roboto-Schrift (nach dem Kompilieren unter .esphome/font/)
ROBOTO = ".esphome/font/Roboto@400@False@v1.ttf"
F = ImageFont.truetype(ROBOTO, 11)
ZIEL = "doku/vorschau/"


def bild(kanaele, zustand, uhr="21:47", laeuft=-1):
    im = Image.new("1", (128, 64), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 2), zustand, font=F, fill=1, anchor="la")
    d.text((128, 2), uhr, font=F, fill=1, anchor="ra")
    for k, (aktiv, heute, menge) in enumerate(kanaele):
        y = 16 + k * 12
        f = 1
        if k == laeuft:
            d.rectangle((0, y, 127, y + 11), fill=1)
            f = 0
        d.text((1, y), f"K{k+1}", font=F, fill=f, anchor="la")
        if not aktiv:
            d.text((22, y), "aus", font=F, fill=f, anchor="la")
            continue
        d.text((64, y), f"{heute:.2f}".replace(".", ","), font=F, fill=f, anchor="ra")
        d.text((70, y), "/", font=F, fill=f, anchor="la")
        d.text((110, y), f"{menge:.2f}".replace(".", ","), font=F, fill=f, anchor="ra")
        d.text((128, y), "ml", font=F, fill=f, anchor="ra")
    return im


def gross(im, titel, z=6):
    W, H = 128 * z, 64 * z
    rand = 30
    out = Image.new("RGB", (W + 2 * rand, H + 2 * rand + 40), (30, 30, 34))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((rand - 12, rand - 12, rand + W + 12, rand + H + 12), 10, fill=(10, 10, 12))
    px = im.load()
    for y in range(64):
        an = (255, 200, 40) if y < 16 else (70, 170, 255)   # gelb oben, blau unten
        for x in range(128):
            farbe = an if px[x, y] else (16, 16, 20)
            d.rectangle((rand + x * z, rand + y * z, rand + x * z + z - 2, rand + y * z + z - 2), fill=farbe)
    tf = ImageFont.truetype(ROBOTO, 22)
    d.text((rand, H + 2 * rand + 4), titel, font=tf, fill=(200, 200, 200))
    return out


faelle = [
    ("normal", "Normalbetrieb: bereit",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "Bereit", -1),
    ("dosiert", "Kanal 3 dosiert gerade (hell hinterlegt), Kanal 4 aus",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.65, 1.00), (False, 0, 0)], "Dosiert K3", 2),
    ("notaus", "Not-Aus aktiv",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "NOT-AUS", -1),
    ("keinezeit", "Ohne gültige Uhrzeit (keine Dosierung)",
     [(True, 0.00, 2.00), (True, 0.00, 3.00), (False, 0, 0), (False, 0, 0)], "Keine Uhrzeit", -1),
    ("schlauch", "Schlauchwechsel an Kanal 2 fällig",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "Schlauch K2!", -1),
    ("grosse_mengen", "Große Mengen (Grenzfall Breite)",
     [(True, 12.50, 25.00), (True, 100.00, 150.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "Bereit", -1),
]
bilder = []
for name, titel, k, st, lauf in faelle:
    uhr = "--:--" if name == "keinezeit" else "21:47"
    g = gross(bild(k, st, "" if name == "keinezeit" else uhr, lauf), titel)
    g.save(f"{ZIEL}oled_{name}.png")
    bilder.append(g)

w, h = bilder[0].size
ueb = Image.new("RGB", (w * 2 + 20, (h + 20) * 3), (30, 30, 34))
for i, b in enumerate(bilder):
    ueb.paste(b, ((i % 2) * (w + 20), (i // 2) * (h + 20)))
ueb.save(f"{ZIEL}oled_uebersicht.png")
