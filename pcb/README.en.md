[Deutsch](README.md) | **English**

# PCBs (KiCad 10)

> **Frozen (2026-12-29):** pump Rev A is built, light controller Rev A and current measurement Rev A are ordered. No more changes to the PCBs, software only from now on.

Two routed PCBs, each in two variants, plus the current-measurement PCB of the light controller. The ESP32 (DevKitC V4) **plugs directly onto the PCB**.

| PCB | Size | Copper | A: THT (hand soldering) | B: SMD (assembled by the manufacturer) |
|---|---|---|---|---|
| Dosing pump | 150 × 100 mm | 1 oz | `pumpe/` | `pumpe_smd/` |
| Light controller | 160 × 100 mm | **2 oz** | `licht/` | `licht_smd/` |
| Light current measurement | 158 × 46 mm | 1 oz | – | `strom/` (SMD only) |

Review status (KiCad DRC): 0 real violations, 0 unconnected items, all five PCBs.
Only thermal-relief warnings (pump THT: 1) and label overlaps in the silkscreen.

## Files per PCB (`pcb/<name>/`)

| File | Content |
|---|---|
| `<name>_geroutet.kicad_pcb` | finished PCB, open in KiCad |
| `<name>.kicad_pcb` | placed, without signal tracks (starting point for routing) |
| `fertigung/<name>_gerber.zip` | Gerber and drill data for uploading to the manufacturer |
| `fertigung/<name>_bom.csv` | Bill of materials (LCSC column empty, to be confirmed yourself) |
| `fertigung/<name>_pos.csv` | Placement data (only needed for the SMD variants) |
| `fertigung/<name>_oben.svg`, `_unten.svg` | Copper images (top, bottom) |

Images to look at: `bilder/*_3d_oben.png`.

## Key decisions

**Dosing pump**
- Housing: PCB 150 × 100 mm, mounting holes 142 × 92 mm. Matches `cad/pumpengehaeuse_erzeugen.py`.
- The ESP32 antenna (U.FL) points to the right, USB to the left.
- Power tracks laid by hand: +12 V 1.5 mm (fuse 3 A), branches to the drivers 1.0 mm, motor tracks 0.8 mm.
- **Motor connectors M1–M4:** pin 1–2 = coil B (OB2, OB1), pin 3–4 = coil A (OA1, OA2). The coil pairs stay together. If a motor turns the wrong way, switch the channel's direction setting.
- Level shifter U7 (74AHCT125) is provided. Without U7 close solder jumper JP1.
- R13 (0 Ω) connects GPIO 13 with the EN line. For a hardware emergency stop remove R13 and connect a second NC contact to J7 (the firmware must then be adapted).
- Reverse polarity protection D1, back-feed protection D2 (USB while flashing), overvoltage protection D3, bulk capacitor C5, noise suppression at the emergency stop.
- Pin 5 of the drivers is not connected (pin 4 = PDN_UART). If the BTT module needs pin 5, add a wire.

**Light controller**
- 11 channels. Terminals for LED minus at the top edge, pitch 13.2 mm.
- Ground rail **PGND** (27.5 A) as a copper pour on both sides, bottom side without tracks. Feed at both ends with M4 ring terminals (X12, X13).
- Logic ground **GND** separate. Connected only via net tie NT1 at X12.
- Drain tracks 3 mm (top and bottom), 1.5 mm at the terminal. In the SMD variant additionally copper pours at the DPAK (approx. 1.6 cm² per side each) and 3 vias per channel into the ground rail.
- Terminals X1–X11 with the wire opening towards the top edge. Gate resistors 220 Ω.
- +12 V to the strips does **not** go over the PCB but via the automotive fuse distributor (total at least 40 A).
- Step-down and diodes are on the PCB. 12 V for the step-down comes in at X14 (from F13, 1 A).

**Light current measurement** (`strom_pcb.py`, 2026-12-15)
- 11 × INA226 (MSOP/VSSOP-10) with 20 mΩ shunt (2512), high-side between fuse distributor and strips. Terminals X1–X11: left IN, right OUT.
- Power tracks 3 mm laid by hand (top and bottom, vias before the shunt). Sense lines from the lower edge of the shunt pads (Kelvin), laid by the script.
- Addresses 0x40–0x4A hard-wired, 4.7 kΩ pull-ups only here. J1 1:1 to J5 of the light PCB.
- Rules: 0.15 mm clearance and track width (pin pitch of the INA226). Ground pour on top fully connected, own vias under A0 at U1, U5, U9.

**SMD variants**
- Discrete step-down with TPS54202 (5.3 V, fixed voltage divider, no trimmer).
- Driver electrolytics: 100 µF / 25 V in 6.3 × 7.7 mm.
- The LCSC numbers in the BOMs are **empty**. Select the parts in the manufacturer's catalogue and compare them with the BOM. Check the pins of TPS54202 and DPAK against the datasheet before ordering.

## Known limitations (from the review by the electrical engineer)

- **Gate resistors 220 Ω** instead of 100 Ω and a 1000 µF buffer capacitor at the fuse distributor, because the 30 V MOSFETs can see voltage spikes with long strip cables. For very long cables additionally consider a snubber or a 40–60 V MOSFET.
- **TPS54202 (SMD):** the regulator is compact but not placed perfectly according to the datasheet (capacitors a bit far from the chip, FB feedback close to the switch node). Measure voltage (5.3 V) and ripple on the prototype. If you do not want that, use the THT variant with module.
- **PGND feed:** the M4 ring terminals hang mechanically on the PCB. Provide strain relief on the housing. The 10 kΩ resistors R41 and R51 are close to the screws; the ring terminal can touch them (same ground, just mechanically untidy).
- **Pump J3 (RTC):** the pin order GND, VCC, SCL, SDA matches the OLED; the DS3231 module ZS-042 has it reversed. Connect with Dupont cables or re-pin and check with a multimeter.
- **I²C pull-ups** are on the modules (pump: OLED, RTC), not on the PCB. If they are missing, add 4.7 kΩ to 3.3 V. On the light controller they are on the current-measurement PCB.
- **Pump fuse:** 3 A slow-blow is sufficient because the firmware doses only one channel at a time. If channels run simultaneously, use 4 A slow-blow and a 3 A power supply.
- **SMD BOMs** also contain the plugged parts (terminals, sockets, ESP32). The manufacturer only assembles the SMD lines. Check the rotation of SOT-23, DPAK and inductor in the manufacturer's preview.

## Check on the real part before ordering

- Pin count and row spacing (25.4 mm) of the delivered DevKitC (clones differ).
- BTT TMC2209 V1.3: pins 4/5/6 and whether EN has a pull-down on the module. Dimensions of the step-down module (THT only).
- Package of RTC module and OLED (pin order GND, VCC, SCL, SDA).
- Compare footprints of fuse holders, terminals and connectors with the purchased parts.
- A qualified electrician should check the lighting installation (400 W, 230 V side) before switching on.

## Regenerating

All PCBs are generated from scripts (KiCad Python, Freerouting, Java 25):

```powershell
$K = "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe"
$env:VARIANTE = "A"; & $K pcb/pumpe_pcb.py     # B for SMD
$env:VARIANTE = "A"; & $K pcb/licht_pcb.py
& $K pcb/routen.py pcb/pumpe/pumpe.kicad_pcb 40
& $K pcb/routen.py pcb/licht/licht.kicad_pcb 40 50
& $K pcb/strom_pcb.py
& $K pcb/routen.py pcb/strom/strom.kicad_pcb 40 20
& $K pcb/pruefen.py pcb/pumpe/pumpe_geroutet.kicad_pcb
& $K pcb/fertigung.py
```

Freerouting (`freerouting-2.6.0.jar`) is located under `C:\Users\49172\tools\freerouting\`.
