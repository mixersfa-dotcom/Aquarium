"""Hilfsfunktionen zum Aufbau einer Platine mit KiCad-Python (pcbnew).

Mit dem Python von KiCad starten:
    C:/Users/49172/AppData/Local/Programs/KiCad/10.0/bin/python.exe pcb/pumpe_pcb.py

Koordinaten in mm, Ursprung = linke obere Ecke der Platine, y nach unten.
KiCad-Konventionen: Diode Pad 1 = Kathode, Pad 2 = Anode; Elko Pad 1 = Plus.
"""
import json
import math
import os

import pcbnew
from pcbnew import FromMM as MM, VECTOR2I

FPLIB = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"


def P(x, y):
    return VECTOR2I(MM(x), MM(y))


def mm(v):
    return v / 1e6


class Platine:
    def __init__(self, name, breite, hoehe, ordner, lagen=2):
        self.name, self.b, self.h, self.ordner = name, breite, hoehe, ordner
        self.board = pcbnew.CreateEmptyBoard()
        self.board.SetCopperLayerCount(lagen)
        self.nets = {}
        self.teile = {}
        os.makedirs(ordner, exist_ok=True)
        self._umriss()

    # ------------------------------------------------------------ Grundlagen
    def _umriss(self):
        for (a, b) in (((0, 0), (self.b, 0)), ((self.b, 0), (self.b, self.h)),
                       ((self.b, self.h), (0, self.h)), ((0, self.h), (0, 0))):
            s = pcbnew.PCB_SHAPE(self.board)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(P(*a))
            s.SetEnd(P(*b))
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(MM(0.1))
            self.board.Add(s)

    def net(self, name):
        if name is None:
            return None
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(n)
            self.nets[name] = n
        return self.nets[name]

    # ------------------------------------------------------------ Footprints
    def lade(self, kennung):
        lib, name = kennung.split(":")
        f = pcbnew.FootprintLoad(os.path.join(FPLIB, lib + ".pretty"), name)
        if f is None:
            raise RuntimeError("Footprint fehlt: " + kennung)
        return f

    def eigenes_fp(self, name, pads, rechteck=None, text=None, bohrung=1.0, pad=1.7):
        """pads: [(nummer, x, y)] relativ zum Ursprung; rechteck: (x0,y0,x1,y1) Bestückungsdruck."""
        f = pcbnew.FOOTPRINT(self.board)
        f.SetFPID(pcbnew.LIB_ID("aquarium", name))
        for num, x, y in pads:
            p = pcbnew.PAD(f)
            p.SetNumber(str(num))
            p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
            p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
            p.SetSize(VECTOR2I(MM(pad), MM(pad)))
            p.SetDrillSize(VECTOR2I(MM(bohrung), MM(bohrung)))
            p.SetLayerSet(p.PTHMask())
            p.SetPosition(P(x, y))
            f.Add(p)
        if rechteck:
            s = pcbnew.PCB_SHAPE(f)
            s.SetShape(pcbnew.SHAPE_T_RECT)
            s.SetStart(P(rechteck[0], rechteck[1]))
            s.SetEnd(P(rechteck[2], rechteck[3]))
            s.SetLayer(pcbnew.F_SilkS)
            s.SetWidth(MM(0.15))
            f.Add(s)
        return f

    def teil(self, ref, fp, x, y, rot=0, wert="", netze=None, seite="F"):
        """fp: Kennung 'Lib:Name' oder fertiger Footprint. netze: {padnummer: netzname}."""
        f = self.lade(fp) if isinstance(fp, str) else fp
        f.SetReference(ref)
        f.SetValue(wert or ref)
        self.board.Add(f)
        f.SetPosition(P(x, y))
        if rot:
            f.SetOrientationDegrees(rot)
        if seite == "B":
            f.Flip(P(x, y), True)
        f.Reference().SetTextSize(VECTOR2I(MM(1.0), MM(1.0)))
        f.Reference().SetTextThickness(MM(0.15))
        f.Value().SetVisible(False)
        netze = {str(k): v for k, v in (netze or {}).items()}
        for pad in f.Pads():
            n = netze.get(pad.GetNumber())
            if n:
                pad.SetNet(self.net(n))
        self.teile[ref] = f
        return f

    def pad(self, ref, nummer):
        """Position eines Pads (x, y) in mm."""
        for p in self.teile[ref].Pads():
            if p.GetNumber() == str(nummer):
                pos = p.GetPosition()
                return (round(mm(pos.x), 3), round(mm(pos.y), 3))
        raise KeyError((ref, nummer))

    def pruefe_netze(self):
        """Meldet Pads ohne Netz, die laut Netzliste eines haben sollten (Tippfehler abfangen)."""
        offen = []
        for ref, f in self.teile.items():
            for p in f.Pads():
                if p.GetNumber() and p.GetNetname() == "" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH                         and f.GetFPID().GetLibNickname() == "aquarium":
                    offen.append((ref, p.GetNumber()))
        return offen

    def loch(self, ref, x, y, kennung="MountingHole:MountingHole_3.2mm_M3"):
        f = self.teil(ref, kennung, x, y)
        f.Reference().SetVisible(False)
        return f

    # ------------------------------------------------------------ Leiterbahnen
    def spur(self, netz, punkte, breite, lage=pcbnew.F_Cu):
        for a, b in zip(punkte, punkte[1:]):
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(P(*a))
            t.SetEnd(P(*b))
            t.SetWidth(MM(breite))
            t.SetLayer(lage)
            t.SetNet(self.net(netz))
            self.board.Add(t)

    def via(self, netz, x, y, d=0.8, bohrung=0.4):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(P(x, y))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(MM(d))
        v.SetDrill(MM(bohrung))
        v.SetNet(self.net(netz))
        self.board.Add(v)

    def flaeche(self, netz, lage, punkte, abstand=0.3, minbreite=0.25, thermal=True, name="", thermal_spalt=0.3, speiche=0.5):
        z = pcbnew.ZONE(self.board)
        z.SetLayer(lage)
        z.SetNet(self.net(netz))
        z.SetZoneName(name or netz)
        ol = z.Outline()
        ol.NewOutline()
        for (x, y) in punkte:
            ol.Append(MM(x), MM(y))
        z.SetLocalClearance(MM(abstand))
        z.SetMinThickness(MM(minbreite))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
        z.SetThermalReliefGap(MM(thermal_spalt))
        z.SetThermalReliefSpokeWidth(MM(speiche))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        self.board.Add(z)
        return z

    def rechteck(self, x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def text(self, x, y, t, groesse=1.2, lage=pcbnew.F_SilkS, rot=0):
        s = pcbnew.PCB_TEXT(self.board)
        s.SetText(t)
        s.SetPosition(P(x, y))
        s.SetLayer(lage)
        s.SetTextSize(VECTOR2I(MM(groesse), MM(groesse)))
        s.SetTextThickness(MM(groesse / 8))
        if rot:
            s.SetTextAngleDegrees(rot)
        self.board.Add(s)

    # ------------------------------------------------------------ Regeln und Speichern
    def projekt_schreiben(self, klassen, muster, regeln):
        """Schreibt <name>.kicad_pro mit Netzklassen und Entwurfsregeln."""
        k = []
        for name, d in klassen.items():
            k.append({"name": name, "clearance": d["abstand"], "track_width": d["breite"],
                      "via_diameter": d["via"], "via_drill": d["bohrung"],
                      "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
                      "microvia_diameter": 0.3, "microvia_drill": 0.1, "wire_width": 6,
                      "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                      "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647 if name == "Default" else 0})
        pro = {
            "meta": {"filename": self.name + ".kicad_pro", "version": 3},
            "board": {"design_settings": {"rules": regeln, "rule_severities": {"starved_thermal": "warning"}}},
            "net_settings": {"classes": k,
                             "netclass_patterns": [{"netclass": c, "pattern": p} for p, c in muster],
                             "meta": {"version": 4}},
        }
        pfad = os.path.join(self.ordner, self.name + ".kicad_pro")
        with open(pfad, "w", encoding="utf-8") as fh:
            json.dump(pro, fh, indent=2)

    def speichern(self, suffix=""):
        pfad = os.path.join(self.ordner, self.name + suffix + ".kicad_pcb")
        pcbnew.SaveBoard(pfad, self.board)
        return pfad


# ---------------------------------------------------------------- Bauteilfamilien THT <-> SMD
def familie(pl, tht):
    """Liefert bt(ref, art, x, y, rot, wert, netze): setzt THT-Teil bei (x,y) = Pad 1,
    SMD-Teil in die Mitte zwischen die beiden THT-Pads (gleiche Drehrichtung)."""
    tab = {
        "R": ("Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Resistor_SMD:R_0603_1608Metric", 10.16),
        "C100n": ("Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", "Capacitor_SMD:C_0603_1608Metric", 5.0),
        "C8": ("Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", "Capacitor_SMD:CP_Elec_8x10.5", 3.5),
        "C10": ("Capacitor_THT:CP_Radial_D10.0mm_P5.00mm", "Capacitor_SMD:CP_Elec_10x10.5", 5.0),
        "C63": ("Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", "Capacitor_SMD:CP_Elec_6.3x7.7", 2.5),
        "C5": ("Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", "Capacitor_SMD:C_1206_3216Metric", 2.0),
        "D5A": ("Diode_THT:D_DO-201AD_P15.24mm_Horizontal", "Diode_SMD:D_SMC", 15.24),
        "D3A": ("Diode_THT:D_DO-201AD_P15.24mm_Horizontal", "Diode_SMD:D_SMA", 15.24),
        "D1A": ("Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal", "Diode_SMD:D_SMA", 10.16),
        "DTVS": ("Diode_THT:D_DO-15_P12.70mm_Horizontal", "Diode_SMD:D_SMB", 12.7),
    }

    def bt(ref, art, x, y, rot=0, wert="", netze=None):
        k_tht, k_smd, l = tab[art]
        if tht:
            return pl.teil(ref, k_tht, x, y, rot, wert, netze)
        dx, dy = {0: (l / 2, 0), 90: (0, -l / 2), 180: (-l / 2, 0), 270: (0, l / 2)}[rot]
        return pl.teil(ref, k_smd, x + dx, y + dy, rot, wert, netze)
    return bt


def buck(pl, ox, oy, vin, gnd, aus, name_prefix="", rot=0):
    """Diskreter Step-down 12 V -> 5,3 V mit TPS54202 (SOT-23-6), SMD, ab (ox, oy).
    Pinbelegung SOT-23-6: 1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 BOOT.
    Vout = 0,596 V * (1 + 78,7k / 10k) = 5,29 V. Gibt die Pad-Koordinaten zurück."""
    pl.teil("U6", "Package_TO_SOT_SMD:SOT-23-6", ox + 8, oy, wert="TPS54202",
            netze={"1": gnd, "2": "SW5", "3": vin, "4": "FB5", "6": "BOOT5"})
    pl.teil("L1", "Inductor_SMD:L_Bourns-SRN6028", ox + 18, oy + 7, wert="10uH 2,5A", netze={"1": "SW5", "2": aus})
    pl.teil("C10", "Capacitor_SMD:C_1206_3216Metric", ox, oy - 5, rot=90, wert="10uF 50V", netze={"1": vin, "2": gnd})
    pl.teil("C11", "Capacitor_SMD:C_1206_3216Metric", ox + 4, oy - 5, rot=90, wert="10uF 50V", netze={"1": vin, "2": gnd})
    pl.teil("C12", "Capacitor_SMD:C_1206_3216Metric", ox + 26, oy + 7, rot=90, wert="22uF 16V", netze={"1": aus, "2": gnd})
    pl.teil("C13", "Capacitor_SMD:C_1206_3216Metric", ox + 30, oy + 7, rot=90, wert="22uF 16V", netze={"1": aus, "2": gnd})
    pl.teil("C14", "Capacitor_SMD:C_0603_1608Metric", ox + 8, oy + 4, rot=0, wert="100nF", netze={"1": "BOOT5", "2": "SW5"})
    pl.teil("R10", "Resistor_SMD:R_0603_1608Metric", ox - 4, oy - 5, rot=90, wert="78k7 1%", netze={"1": aus, "2": "FB5"})
    pl.teil("R11", "Resistor_SMD:R_0603_1608Metric", ox - 4, oy - 9, rot=90, wert="10k 1%", netze={"1": "FB5", "2": gnd})
