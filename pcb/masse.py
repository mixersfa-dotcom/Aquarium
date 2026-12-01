"""Gibt Umriss und Pads der benötigten Footprints aus (mit KiCad-Python starten)."""
import os
import pcbnew

LIB = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
NAMEN = """
Package_TO_SOT_THT:TO-220-3_Vertical
Package_TO_SOT_SMD:TO-252-2
TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal
Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical
Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical
Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open
Diode_THT:D_DO-201AD_P15.24mm_Horizontal
Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal
Diode_THT:D_DO-15_P12.70mm_Horizontal
Diode_SMD:D_SMC
Capacitor_THT:CP_Radial_D8.0mm_P3.50mm
Capacitor_THT:CP_Radial_D10.0mm_P5.00mm
Capacitor_THT:CP_Radial_D6.3mm_P2.50mm
Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
Inductor_SMD:L_Bourns-SRN6028
MountingHole:MountingHole_4.3mm_M4_Pad_Via
""".split()
for n in NAMEN:
    lib, name = n.split(":")
    f = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    bb = f.GetBoundingBox(False)
    k = 1e6
    pads = [(p.GetNumber(), round(p.GetPosition().x / k, 2), round(p.GetPosition().y / k, 2)) for p in f.Pads()]
    print(name)
    print("   Umriss x %.1f..%.1f  y %.1f..%.1f" % (bb.GetLeft() / k, bb.GetRight() / k, bb.GetTop() / k, bb.GetBottom() / k))
    print("   Pads", pads[:6], "..." if len(pads) > 6 else "")
