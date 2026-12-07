"""Bemaßung der Übersichtszeichnung der Dosierpumpe (cad/dosierpumpe_ansicht.sc).
Ansichts-IDs aus dosierpumpe_zeichnung_ids.txt (von drawing.create).
Aufruf: python dosierpumpe_zeichnung_masse.py, dann im Ordner cad
  solidcraft-cli run dosierpumpe_zeichnung.json --in dosierpumpe_ansicht.sc --save dosierpumpe_ansicht.sc"""
import json
z=open("dosierpumpe_zeichnung_ids.txt").read().split()
D=z[0]; ids={z[i+1]:z[i] for i in range(1,len(z)-1,1) if z[i+1] in ("Front","Left")}
lab=open("dosierpumpe_zeichnung_ids.txt").read().splitlines()[1:]
V=[l.split()[0] for l in lab if l.split()[1]=="Front"][0]
S=[l.split()[0] for l in lab if l.startswith(tuple("0123456789abcdefghijklmnopqrstuvwxyz")) and "Left of Front" in l][0]
B,T,H=352.0,85.0,158.0; KU,K,KT=38.0,57.0,23.0; KO=KU+K; ST=122.0; EZ=15.0
PX=[48.5,133.5,218.5,303.5]; LED_Z=107.0; NOT_X,BED_Z=297.0,140.0
cmds=[{"command":"drawing.open","params":{"drawing":D}}]
def dim(view,kind,dec=0,**kw): cmds.append({"command":"drawing.dimension.add","params":dict(view=view,kind=kind,decimals=dec,**kw)})
def faces(view,a,b,lt): dim(view,{"faces":{"a":a,"b":b}},line_through_mm=lt)
dim(V,{"overall":{"body":"Gehaeuse","direction":"horizontal"}},line_through_mm=[306,192])
dim(V,{"overall":{"body":"Gehaeuse","direction":"vertical"}},line_through_mm=[214,230])
pts=[]
for p in PX: pts+=[[p-K/2,-KT,KO],[p+K/2,-KT,KO]]
dim(V,{"chain":{"points":pts,"direction":"horizontal"}},line_through_mm=[306,264])
dim(V,{"chain":{"points":[{"centre":[p+22,-KT-3,KU+K/2]} for p in PX],"direction":"horizontal"}},line_through_mm=[306,272])
boden=[100,50,0]
faces(V,boden,{"body":"Pumpenkopf 1","index":5},[242,215])
faces(V,{"body":"Pumpenkopf 1","index":5},{"body":"Pumpenkopf 1","index":0},[235,222])
faces(V,{"body":"Pumpenkopf 1","index":0},[B/2,7,ST],[235,240])
faces(V,boden,[B/2,7,ST],[221,225])
dim(V,{"radial":{"edge":[NOT_X+12.25,1,BED_Z]}},dec=1)
dim(V,{"radial":{"edge":[PX[3]+2.5,0,LED_Z]}})
dim(V,{"radial":{"edge":[PX[0]+22,-KT-3,KU+K/2]}})
# Seitenansicht
front=[100,0,60]
faces(S,front,[60,EZ,BED_Z],[140,262])
faces(S,front,[100,T,60],[140,196])
faces(S,front,{"body":"Pumpenkopf 1","index":3},[140,268])
U=[l.split()[0] for l in lab if l.endswith(" Unten")]
if U:
    dim(U[0],{"radial":{"edge":[25+7.5,45,-2]}})
def note(at,text,cap): cmds.append({"command":"drawing.note.add","params":{"anchor":{"sheet":"Sheet 1"},"at":at,"cap_mm":cap,"content":text}})
note([30,37],"Dosierpumpe, 4 Kanäle – Übersicht",5)
note([30,23],"Pumpenköpfe C90A 57 × 57 × 23, Verriegelung rechts, Deckel klappt nach oben (24 mm).\n"
  "Platz zwischen den Köpfen 28, Achsabstand 85. Bedienleiste 15 nach hinten eingerückt.\n"
  "OLED-Fenster 25 × 14 mit 45°-Fase, Not-Aus Ø 24,5 (Einbau 16), Kanal-LED Ø 5 bündig.\n"
  "DC-Buchse 5,5/2,1 (Einbau Ø 12) im Boden links, 25 von links, 45 von vorn, Stecker von unten.\n"
  "Zwei Hälften je 176 × 158 × 85 (Drucker 256³), Schattenfugen im Raster 85. Maße in mm.",2.6)
cmds.append({"command":"drawing.export","params":{"sheet":"Sheet 1","format":"png","path":"bilder/dosierpumpe-zeichnung.png","dpi":150}})
cmds.append({"command":"drawing.export","params":{"sheet":"Sheet 1","format":"pdf","path":"bilder/dosierpumpe-zeichnung.pdf","stamp":False}})
json.dump(cmds,open("dosierpumpe_zeichnung.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(D,V,S)
