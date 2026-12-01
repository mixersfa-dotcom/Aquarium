# Nachbildung der OLED-Anzeige der Dosierpumpe (128 x 64, 1 Bit), wie in dosierpumpe.yaml.
import sys
from PIL import Image, ImageDraw, ImageFont
# Pfad zur Roboto-Schrift (nach dem Kompilieren unter .esphome/font/)
ROBOTO = ".esphome/font/Roboto@400@False@v1.ttf"
F = ImageFont.truetype(ROBOTO, 11)

def bild(kanaele, status):
    im = Image.new("1", (128, 64), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    breiten = []
    for k, (aktiv, heute, menge) in enumerate(kanaele):
        if not aktiv:
            t = f"K{k+1}  aus"
        else:
            t = f"K{k+1} {heute:6.2f} / {menge:6.2f} ml"
        d.text((0, k * 12), t, font=F, fill=1, anchor="la")
        breiten.append(d.textlength(t, font=F))
    d.line((0, 50, 127, 50), fill=1)
    d.text((0, 52), status, font=F, fill=1, anchor="la")
    breiten.append(d.textlength(status, font=F))
    return im, max(breiten)

def gross(im, titel, z=6):
    W, H = 128 * z, 64 * z
    rand = 30
    out = Image.new("RGB", (W + 2 * rand, H + 2 * rand + 40), (30, 30, 34))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((rand - 12, rand - 12, rand + W + 12, rand + H + 12), 10, fill=(10, 10, 12))
    px = im.load()
    for y in range(64):
        for x in range(128):
            if px[x, y]:
                d.rectangle((rand + x * z, rand + y * z, rand + x * z + z - 2, rand + y * z + z - 2), fill=(225, 238, 255))
            else:
                d.rectangle((rand + x * z, rand + y * z, rand + x * z + z - 2, rand + y * z + z - 2), fill=(18, 18, 22))
    tf = ImageFont.truetype(ROBOTO, 22)
    d.text((rand, H + 2 * rand + 4), titel, font=tf, fill=(200, 200, 200))
    return out

faelle = [
    ("normal", "Normalbetrieb: bereit",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "Bereit"),
    ("dosiert", "Kanal 3 dosiert gerade",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.65, 1.00), (False, 0, 0)], "Kanal 3 dosiert"),
    ("notaus", "Not-Aus aktiv",
     [(True, 1.20, 2.00), (True, 3.00, 3.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "NOT-AUS"),
    ("keinezeit", "Ohne gültige Uhrzeit (keine Dosierung)",
     [(True, 0.00, 2.00), (True, 0.00, 3.00), (False, 0, 0), (False, 0, 0)], "Keine gültige Uhrzeit"),
    ("grosse_mengen", "Große Mengen (Grenzfall Breite)",
     [(True, 12.50, 25.00), (True, 100.00, 150.00), (True, 0.40, 1.00), (True, 0.00, 1.50)], "Bereit"),
]
for name, titel, k, st in faelle:
    im, b = bild(k, st)
    print(f"{name}: breiteste Zeile {b:.0f} px von 128")
    gross(im, titel).save(f"oled_{name}.png")
