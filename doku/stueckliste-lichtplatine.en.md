[Deutsch](stueckliste-lichtplatine.md) | **English**

# Bill of materials light PCB

Status: 2026-12-15. Only the parts **on and at the PCBs** of the light controller.
Power supply, fuse distributor, cables and strips are in `doku/stueckliste.md`
(section light controller, [English](stueckliste.en.md)). The lists are generated from the PCB scripts
(`pcb/licht_pcb.py`, `pcb/strom_pcb.py`); the CSV files for uploading are in
`pcb/<board>/fertigung/<board>_bom.csv`. If a script changes, update this list.

Wiring as an image: [`verkabelung-licht-strom.svg`](verkabelung-licht-strom.svg).

The LCSC numbers are empty: select parts in the manufacturer's catalogue and compare them
with this list (package, voltage, tolerance).

## 1. Light PCB (160 × 100 mm, 2 layers, 2 oz)

**Variant A (THT) is ordered, 2026-12-29.** Variant B is kept for information only.
**A = THT** for hand soldering (`pcb/licht/fertigung/licht_gerber.zip`),
**B = SMD** assembled by the manufacturer (`pcb/licht_smd/fertigung/licht_smd_gerber.zip`).

### Same in both variants

| ✓ | Ref. | Qty | Part | Value / type | Package | Note |
|---|---|---|---|---|---|---|
| ☐ | – | 1 | PCB | Light controller Rev A | 160 × 100 mm | **2 oz copper**, ordered (2026-12-29) |
| ☐ | U1 | 1 | ESP32 board | ESP32-WROOM-32U DevKitC V4 | plugged | available (3-pack), connect antenna |
| ☐ | – | 2 | Socket strip | 1 × 19, pitch 2.54 mm | THT | row spacing 25.4 mm, the ESP32 plugs onto it |
| ☐ | X1–X11 | 11 | Screw terminal | 2-pin, pitch 5.08 mm, min. 10 A | THT | LED minus per channel |
| ☐ | X14 | 1 | Screw terminal | 2-pin, pitch 5.08 mm | THT | 12 V for the step-down |
| ☐ | X12, X13 | 2 | Ring terminal + screw | M4, 6 mm², brass set | – | PGND feed (pads on the PCB) |
| ☐ | J5 | 1 | Pin header | 1 × 4, pitch 2.54 mm, straight | THT | I²C to the current-measurement PCB (GND, 3V3, SCL, SDA) |
| ☐ | NT1 | – | Net tie | copper only | – | no component |
| ☐ | H1–H4 | 4 | Standoffs + screws | M3 | – | mounting in the housing |

### Variant A (THT) – ordered, buy these parts

| ✓ | Ref. | Qty | Part | Value / type | Package |
|---|---|---|---|---|---|
| ☐ | Q1–Q11 | 11 | MOSFET N-channel, logic level | IRLB8721 (30 V), substitute at Reichelt: IRLB8743PBF | TO-220 |
| ☐ | R21–R31 | 11 | Resistor | 220 Ω (GPIO → gate) | axial 0207 |
| ☐ | R41–R51 | 11 | Resistor | 10 kΩ (gate → ground) | axial 0207 |
| ☐ | C8 | 1 | Ceramic capacitor | 100 nF | disc, pitch 5 |
| ☐ | C9 | 1 | Electrolytic | 22 µF / 16 V | radial D5, pitch 2 |
| ☐ | D3 | 1 | Schottky diode | 1N5819 | DO-41 |
| ☐ | D4 | 1 | Schottky diode | 1N5822 | DO-201AD |
| ☐ | U6 | 1 | Step-down module | MP1584 or LM2596, set to 5.3 V | module, 4 solder points |

### Variant B (SMD, assembled by the manufacturer) – not ordered

| ✓ | Ref. | Qty | Part | Value / type | Package |
|---|---|---|---|---|---|
| ☐ | Q1–Q11 | 11 | MOSFET N-channel, logic level | IRLR8721 (30 V) | DPAK (TO-252) |
| ☐ | R21–R31 | 11 | Resistor | 220 Ω | 0603 |
| ☐ | R41–R51 | 11 | Resistor | 10 kΩ | 0603 |
| ☐ | U6 | 1 | Step-down regulator | TPS54202 | SOT-23-6 |
| ☐ | L1 | 1 | Power inductor | 10 µH, 2.5 A | Bourns SRN6028 |
| ☐ | R10 | 1 | Resistor | 78.7 kΩ 1 % | 0603 |
| ☐ | R11 | 1 | Resistor | 10 kΩ 1 % | 0603 |
| ☐ | C10, C11 | 2 | Ceramic capacitor | 10 µF / 50 V | 1206 |
| ☐ | C9, C12, C13 | 3 | Ceramic capacitor | 22 µF / 16 V | 1206 |
| ☐ | C8, C14 | 2 | Ceramic capacitor | 100 nF | 0603 |
| ☐ | D3 | 1 | Schottky diode | SS14 | SMA |
| ☐ | D4 | 1 | Schottky diode | SS34 | SMA |

## 2. Current-measurement PCB (158 × 46 mm, 2 layers, 1 oz, SMD)

Sits in the plus lines between fuse distributor and strips. Gerber:
`pcb/strom/fertigung/strom_gerber.zip`, placement `strom_pos.csv`. **Ordered
unassembled** (per user, 2026-12-30): solder all parts yourself, see the [order list](bestellliste-reichelt-licht-strom.md) (German).

| ✓ | Ref. | Qty | Part | Value / type | Package | Note |
|---|---|---|---|---|---|---|
| ☐ | – | 1 | PCB | Light current measurement Rev A | 158 × 46 mm | 1 oz is enough (tracks 3 mm, top and bottom), ordered (2026-12-29) |
| ☐ | U1–U11 | 11 | Current/power monitor I²C | **INA226AIDGSR** | VSSOP/MSOP-10 | addresses 0x40–0x4A hard-wired (U1 = channel 1 = 0x40) |
| ☐ | R1–R11 | 11 | Shunt | **20 mΩ, 1 %, min. 2 W** | 2512 | 80 mV at 4 A (INA226 measuring range: 81.9 mV) |
| ☐ | C1–C11 | 11 | Ceramic capacitor | 100 nF | 0603 | one per INA226 at VS |
| ☐ | C20 | 1 | Ceramic capacitor | 10 µF / 16 V | 1206 | 3.3 V at the connector |
| ☐ | R20, R21 | 2 | Resistor | 4.7 kΩ | 0603 | I²C pull-ups (the only ones on the bus) |
| ☐ | X1–X11 | 11 | Screw terminal | 2-pin, pitch 5.08 mm, min. 10 A, up to 1.5 mm² | THT | left IN (from the fuse), right OUT (to the strip) |
| ☐ | J1 | 1 | Pin header | 1 × 4, pitch 2.54 mm, straight | THT | GND, 3V3, SCL, SDA like J5 |
| ☐ | H1–H4 | 4 | Standoffs + screws | M3 | – | mounting in the housing |

## 3. Connection of the two PCBs

| ✓ | Qty | Part | Note |
|---|---|---|---|
| ☐ | 1 | 4-wire cable with 2 × socket 1 × 4 (Dupont), max. approx. 30 cm | J5 (light PCB) ↔ J1 (current measurement), 1:1 |
| ☐ | 11 | Wire 1.5 mm², red | fuse distributor → terminal IN |
| ☐ | – | Wire to the strip | as before (1.5 mm²), now starts at terminal OUT |

## Ordering notes

- Order both PCBs from the same manufacturer, the light PCB with **2 oz**, the current-measurement PCB with **1 oz**.
- Current-measurement PCB: clearance between the INA226 pins 0.15 mm, minimum track 0.15 mm. The usual manufacturers can do this (minimum 0.1 mm).
- Check the orientation of the INA226 (pin 1) and the shunts in the manufacturer's preview.
- The firmware (`packages/licht_strom.yaml`) expects a 20 mΩ shunt and addresses 0x40–0x4A. A different shunt value must be entered there.
