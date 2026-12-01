"""Prüft, ob alle benötigten KiCad-Footprints existieren (mit KiCad-Python starten)."""
import os
import pcbnew

LIB = r"C:\Users\49172\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
NAMEN = """
Package_TO_SOT_THT:TO-220-3_Vertical
Package_TO_SOT_SMD:TO-252-2
Package_TO_SOT_SMD:SOT-23-6
Package_TO_SOT_SMD:SOT-23-5
Package_DIP:DIP-14_W7.62mm
TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal
Connector_PinSocket_2.54mm:PinSocket_1x19_P2.54mm_Vertical
Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical
Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical
Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical
Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical
Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical
Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical
Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical
Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open
Diode_THT:D_DO-201AD_P15.24mm_Horizontal
Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal
Diode_THT:D_DO-15_P12.70mm_Horizontal
Diode_SMD:D_SMC
Diode_SMD:D_SMB
Diode_SMD:D_SMA
Capacitor_THT:CP_Radial_D8.0mm_P3.50mm
Capacitor_THT:CP_Radial_D10.0mm_P5.00mm
Capacitor_THT:CP_Radial_D6.3mm_P2.50mm
Capacitor_THT:CP_Radial_D5.0mm_P2.00mm
Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm
Capacitor_SMD:CP_Elec_8x10.5
Capacitor_SMD:CP_Elec_10x10.5
Capacitor_SMD:CP_Elec_6.3x7.7
Capacitor_SMD:C_0603_1608Metric
Capacitor_SMD:C_1206_3216Metric
Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal
Resistor_SMD:R_0603_1608Metric
Inductor_SMD:L_Taiyo-Yuden_NR-5040
Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm
Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm
MountingHole:MountingHole_3.2mm_M3
MountingHole:MountingHole_4.3mm_M4_Pad_Via
TestPoint:TestPoint_Pad_D1.5mm
NetTie:NetTie-2_SMD_Pad2.0mm
""".split()

fehlt = []
for n in NAMEN:
    lib, name = n.split(":")
    pfad = os.path.join(LIB, lib + ".pretty")
    try:
        fp = pcbnew.FootprintLoad(pfad, name)
    except Exception as e:  # noqa
        fp = None
    if fp is None:
        fehlt.append(n)
        print("FEHLT ", n)
    else:
        print("ok    ", n, len(fp.Pads()), "Pads")
print("\nFehlend:", len(fehlt))
