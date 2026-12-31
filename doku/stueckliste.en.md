[Deutsch](stueckliste.md) | **English**

# Bill of materials

Status: 2026-12-03 (content updated continuously, last 2026-12-25). Based on `doku/verkabelung-dosierpumpe.md` and the
decisions in CLAUDE.md. The German version is authoritative and is updated first.

Status: **available** = already there according to the user · **ordered** = on the way ·
**buy** = still missing · **check** = unclear whether already there ·
**open** = part not yet defined, ask the user.

Excel version per device: `doku/stueckliste-dosierpumpe.xlsx` and
`doku/stueckliste-lichtsteuerung.xlsx` (German), with columns for price and done.
They are generated from the German file: after every change there
run `python doku/stueckliste_excel_erzeugen.py`.

## Touch display

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☑ | 1 | **Touch display Waveshare ESP32-S3-Touch-LCD-4.3B** | 4.3", 800 × 480, capacitive (GT911), ESP32-S3 N16R8, isolated RS485 and CAN, supply via screw terminal (VIN, switching regulator, 12 V fits) | display and operation (replaces the E32R40T, decision 2026-12-01) | available (delivered, flashed 2026-12-09; ordered 2026-12-01, AliExpress, "type B", IPS) |
| ☐ | 1 | Touch display LCDWIKI 4.0" ESP32-32E | variant E32R40T (resistive touch) | previous display, is being replaced (reserve/test) | available |
| ☐ | 1 | Housing for the 4.3B | own design in SolidCraft, printed parts see below | protection; wall/cabinet (5°) or desk (65°), quick mount | draft (2026-12-06), not yet printed |
| ☐ | 1 | USB power supply | 5 V, min. 1 A, USB-C or USB-A | permanent supply of the display | available |
| ☐ | 1 | USB-C cable | length to suit the location | supply | available |

### Printed parts touch display 4.3B (`cad/stl/`, single-colour, draft)

| ✓ | Qty | Part | File | Note |
|---|---|---|---|---|
| ☐ | 1 | Frame | `display43b-rahmen.stl` | front down on the print bed |
| ☐ | 1 | Clamping frame (variant A) | `display43b-klemmrahmen.stl` | for the frame, sits behind the glass; flat on the print bed. Either A or B |
| ☐ | 1 | Cover (variant B) | `display43b-abdeckung.stl` | instead of the frame, front down on the print bed; the display is glued in from the front |
| ☐ | 1 | Adhesive tape | double-sided, VHB (e.g. 3M 4910 or similar), 0.5 mm thick, approx. 3 mm wide, approx. 40 cm | variant B only: glue the glass onto the support | buy (B only) |
| ☐ | 1 | Housing | `display43b-gehaeuse.stl` | base down on the print bed, without supports |
| ☐ | 1 | Wall bracket | `display43b-wandhalter.stl` | wall or cabinet, 5° tilt, quick mount |
| ☐ | 1 | Desk stand | `display43b-tischstaender.stl` | 65°, centre web and round foot plate, foot down on the print bed |
| ☐ | 1 | Frame holder | `display43b-rahmenhalter.stl` | instead of the desk stand: slips onto the rear aquarium frame (21 mm), print `display43b-rahmenprobe.stl` first |
| ☐ | 6 | Heat-set insert | M3x4x5 (M3, 4 mm long, Ø 5 mm) | 4 in the frame, 1 each in wall bracket and desk stand | buy |
| ☐ | 4 | Screw | M3 × 8, socket head ISO 4762 | housing to frame (from behind, front without screws) | buy |
| ☐ | 1 | Screw | M3 × 10, socket head ISO 4762 | securing the housing on the rail (optional) | buy |
| ☐ | 2 | Countersunk screw + wall plug | Ø 4 mm (wood screw for the cabinet) | wall bracket on wall or cabinet | buy |
| ☐ | 4 | Rubber foot | Ø 10 mm, recessed max. 1 mm, self-adhesive | desk stand | obtained (2026-12-06) |
| ☐ | 1 | Foam rubber strip | approx. 0.5 mm thick, 3 mm wide, self-adhesive | pressure on the glass | buy |
| ☐ | – | Filament | first PLA, later PETG or ASA | printing | available |

### Printed parts touch display E32R40T (`cad/stl/`, single-colour, draft 2026-12-07)

New housing in the style of the 4.3B. The old parts `display-*.stl` remain as an alternative.

| ✓ | Qty | Part | File | Note |
|---|---|---|---|---|
| ☐ | 1 | Frame | `display-e32-rahmen.stl` | front down on the print bed |
| ☐ | 1 | Housing | `display-e32-gehaeuse.stl` | base down on the print bed, without supports; with stylus holder |
| ☐ | 1 | Wall bracket | `display-e32-wandhalter.stl` | wall or cabinet, 5° tilt, quick mount |
| ☐ | 1 | Desk stand | `display-e32-tischstaender.stl` | 65°, foot down on the print bed |
| ☐ | 4 | Screw | M3 × 12, pan head, for plastic (self-tapping) | housing, PCB and frame (from behind) | available |
| ☐ | 2 | Screw + wall plug | Ø 4 mm, for the wall | only for the wall bracket | available |
| ☐ | 4 | Rubber foot | Ø 10 mm, self-adhesive | desk stand | check (left over from the pack for the 4.3B?) |
| ☐ | 1 | Stylus | 80 mm, Ø 5 mm | sits in the holder of the housing (from the right) | available |
| ☐ | – | Filament | first PLA, later PETG or ASA | printing | available |

## Dosing pump: electronics

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32 board | ESP32-WROOM-32U DevKitC V4 (USB-C, antenna) from the 3-pack, see light controller. First one defective (2026-12-22, plugged in the wrong way round), reserve also defective (2026-12-25, 3.3 V collapses at start-up). New: ESP32 from AZ-Delivery, flashed on 2026-12-25, runs on USB; before plugging in compare the pin order and check the PCB for shorts. **USB towards the screw terminal, 3V3 next to the antenna** | control | available, check |
| ☐ | 4 | Stepper motor driver | BIGTREETECH TMC2209 V1.3 | motor control via UART | available |
| ☐ | 4 | Heatsink for TMC2209 | small, self-adhesive (often included) | heat | available (2026-12-05) |
| ☐ | 1 | RTC module | DS3231 (I2C), with holder for CR2032 | time without Wi-Fi | ordered (2026-11-30) |
| ☐ | 1 | Coin cell | CR2032 | RTC backup battery | ordered (2026-11-30) |
| ☐ | 1 | OLED display | **QIQIAZI 0.96"** (Amazon B0F13SD2ZF, 3-pack), SSD1306, 128×64, I2C, 3.3–5 V, **two-colour: top 16 rows yellow, rest blue**, module 28.7 × 27.8 × 4.1 mm, address 0x3C | status display | available (received 2026-12-02) |
| ☐ | 4 | RGB LEDs | **WS2812B on round single board Ø 10 mm** (GERUI, Amazon B0DRJMGT9C, 100 pieces), 5 V, solder pads 5V/GND/Din/Dout on the back | status per channel | ordered (2026-11-30) |
| ☐ | 1 | Emergency-stop button | **Gebildet 16 mm**, NC variant (Amazon B0FFMTCFLK, 2 pieces): NC, latching (turn to release), mushroom head Ø 24.5 mm, mounting hole 16 mm, panel thickness 1–5 mm, cable attached | emergency stop at the pump | ordered (2026-11-30) |

**Note DS3231:** many modules have a charging circuit for rechargeable cells. With a
CR2032 remove the charging diode or the resistor next to the battery holder.

## Dosing pump: power supply

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Power supply | 12 V, min. 2 A (3 A with reserve) | motors | available (2026-12-05) |
| ☐ | 1 | DC panel socket | to match the power supply plug (usually 5.5/2.1 mm), mounting Ø 12 | connection, in the floor on the left (25 from the left, 45 from the front), plug from below (draft 2026-12-07) | ordered (2026-12-05) |
| ☐ | 1 | Fuse | fine fuse 3 A slow-blow, 5×20 mm | protection of the 12 V line | ordered (2026-12-05) |
| ☑ | 1 | Panel fuse holder | thread Ø 12 mm, with wires, for 5×20 mm (check) | sits on the left in the rear part, fuse replaceable from outside; both wires soldered into the holes of F1 (no holder on the PCB) | available, installed (2026-12-22) |
| ☐ | 1 | Step-down converter | **THT PCB:** module 12 V → 5 V, min. 1 A (MP1584 or LM2596), set to 5.3 V, secure the trimmer with lacquer, connected via 4 wires (U6: IN+, IN−, OUT+, OUT−). **SMD PCB:** discrete with TPS54202 (no module needed) | supply of ESP32 and LEDs | ordered (2026-12-05) |
| ☐ | 1 | Schottky diode | SB560 (5 A, 60 V), SMD: SS54 | D1, reverse polarity protection in the 12 V feed | ordered (2026-12-05) |
| ☐ | 1 | Schottky diode | 1N5822 (3 A, 40 V), SMD: SS34 | D2, step-down → ESP32 5V (no back-feed while flashing) | ordered (2026-12-05) |
| ☐ | 1 | TVS diode | P6KE15A, SMD: SMBJ15A | D3, overvoltage protection at X1 | ordered (2026-12-05) |
| ☐ | 1 | Electrolytic | 470 µF, **35 V** (TVS clamps up to approx. 22–24 V) | bulk capacitor C5 at X1 | ordered (2026-12-05) |

## Dosing pump: small parts

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Electrolytic | 100 µF, min. 35 V | one each at VM/GND of every driver | ordered (2026-12-05) |
| ☐ | 2 | Resistor | 10 kΩ | R2 pull-up EN (GPIO 13), R4 pull-up emergency stop (GPIO 34) | ordered (2026-12-05) |
| ☐ | 1 | Resistor | 4.7 kΩ | replacement for R2 (EN pull-up) if EN is below 3.0 V | ordered (2026-12-05) |
| ☐ | 2 | Resistor | 1 kΩ | R1 UART TX to the drivers, R5 emergency-stop input | ordered (2026-12-05) |
| ☐ | 3 | Capacitor | 100 nF (ceramic) | C7 emergency-stop input, C8 at ESP32 5V, C15 at the level shifter | ordered (2026-12-05) |
| ☐ | 1 | Electrolytic | 22 µF, 16 V | C9 at the 5 V pin of the ESP32 | ordered (2026-12-05) |
| ☐ | 1 | Resistor | 100 kΩ | R14, pull-down at the level shifter input (WS2812 quiet during reset) | ordered (2026-12-05) |
| ☐ | 1 | Resistor | 0 Ω | R13 (JP10): GPIO 13 to the EN line. Remove for a hardware emergency stop | ordered (2026-12-05) |
| ☐ | 1 | Electrolytic | 220 µF, min. 10 V | at J4, supply of the WS2812 | ordered (2026-12-05) |
| ☐ | 1 | Level shifter | 74AHCT125 (DIP-14, THT) or 74AHCT1G125 (SOT-23-5, SMD) | WS2812 data to 5 V (U7). Without U7 close solder jumper JP1 | ordered (2026-12-05) |
| ☐ | 1 | Resistor | 330 Ω | R3, WS2812 data line | ordered (2026-12-05) |
| ☐ | 1 | **Dosing pump PCB** | routed, 150 × 100 mm, 2 layers, 1 oz: `pcb/pumpe/fertigung/pumpe_gerber.zip` (THT) or `pcb/pumpe_smd/fertigung/pumpe_smd_gerber.zip` (SMD, assembled). Replaces the perfboard layout. See `pcb/README.en.md` | construction | available, built (Rev A, THT) |
| ☐ | 4 × 2 | Socket strip | 1×8, pitch 2.54 mm (row spacing 12.7 mm) | slots for the TMC2209 | ordered (2026-12-05) |
| ☐ | 2 | Socket strip | 1×19, pitch 2.54 mm (DevKitC V4, spacing 25.4 mm) | ESP32 slot | ordered (2026-12-05) |
| ☐ | 1 | Screw terminal | 2-pin, pitch 5.08 mm | X1, 12 V input | ordered (2026-12-05) |
| ☐ | 1 | Pin headers and JST-XH | 2 × pin header 4-pin (J2 OLED, J3 RTC), 1 × pin header 3-pin (J6 RS485), 3 × JST-XH 2-pin (J5, J7), 1 × JST-XH 3-pin (J4 LEDs), plus cables. **J3: ZS-042 has reversed pin order (SCL, SDA, VCC, GND), check with a multimeter** | J2–J7 | ordered (2026-12-05) |
| ☐ | 4 | Connector 4-pin | JST-XH (board side vertical) with matching cables | motor connection M1–M4 | ordered (2026-12-05) |
| ☐ | 1 | Hook-up wire | 0.25 mm² (signals) and 0.5 mm² (12 V to the drivers, 5 V and GND of the ESP32) | wiring | available (2026-12-05) |
| ☐ | 1 | Housing | splash-proof (IP54), with cable glands | protection against moisture | ordered (2026-12-05) |


## Dosing pump: mechanics and dosing

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 4 | Stepper motor | NEMA 17 flat, 42 × 23 mm, 1.0 A | drive | available |
| ☐ | 4 | Peristaltic pump head | **C90A** (mini peristaltic head for NEMA 17, AliExpress 1005009088289897): 57 × 57 × 23 mm, mounting 4 × Ø 3 mm in a 31 mm hole pattern (motor), tube nipples protrude 10 mm at the bottom, lid with folding bracket, 0–160 ml/min | pumping | ordered (2026-11-29) |
| ☐ | – | ~~Spacer plate (printed part)~~ | not needed in the pump housing: the 6.5 mm thick front plate provides the distance. `cad/stl/pumpe-distanzplatte.stl` only for assembly without housing | – | optional |
| ☐ | 16 | Screw | M3, pump head through front plate (6.5 mm) into the motor; length depends on the head flange, measure on the part | pump head and motor on the front | available (2026-12-05) |
| ☐ | 1 | Pump tube | silicone or chemical-resistant (e.g. PharMed), matching the pump head | pumping tube | available (2026-12-05) |
| ☐ | 1 | Spare tube | as above | tube change (reminder after 90 days) | ordered (2026-12-05) |
| ☐ | 1 | Supply tube | 4 mm outer diameter (according to the user 2026-12-31, previously 4/6 mm), inner diameter still open, acid-resistant | reservoir → pump → aquarium | available (2026-12-05) |
| ☐ | 10 | Straight hose connector | black, both ends; **choose only once the inner diameter of the 4 mm tube is known**; sample measured: steps Ø 3.69 / 4.8 mm. According to the user the transparent connectors were the reason the pump did not prime (2026-12-31) | Pump hose ↔ supply hose, 2 per channel + spares | buy |
| ☐ | 4 | Reservoir | original fertiliser bottles; tube from above through the lid, small vent hole in the lid (decision 2026-12-03) | fertiliser solutions | available (fertiliser), drill the lids |
| ☐ | 4 | Tube weight | small, chemical-resistant (e.g. stainless steel or glass), ordered for the 6×4 mm tube, check on the 4 mm tube | keeps the tube end at the bottom of the bottle | ordered (2026-12-05) |
| ☐ | 1 | Air-in-tube sensor (test) | DFRobot SEN0370 (XKC-Y26A-V), capacitive clamp, tube 6–10 mm outer (does not fit the 4 mm tube), digital, 3.3 V | first test one piece, if successful 4 pieces (one per channel) | ordered (2026-12-05) |
| ☐ | 1 | Holder for the tube ends | 3D print: glass holder, clamping screw, ring insert (`cad/stl/schlauchhalter-*.stl`), replaces the bought holder; since 2026-12-31 for 4 mm outer diameter, the clamping screw stays | no back-flow | reprint glass holder and ring insert |
| ☐ | 5 | Tube rosette | 3D print, Ø 25 × 8 mm (`cad/stl/schlauch-rosette.stl`), quantity depends on the run length | keeps the 4 tubes together along the way | print |
| ☐ | 1 | Bottle holder | 3D print: 2 halves, 2 clips, 4 colour strips, 1 insert ring per Aqua Rebell bottle (`cad/stl/flaschenhalter-*.stl`) | 4 fertiliser bottles below the pump | print (test rings fit, 2026-12-30) |
| ☐ | 8 | Rubber foot | Ø 10 mm, self-adhesive | bottle holder | check (left over from the packs?) |
| ☐ | 1 | Measuring cylinder | 10 ml or 25 ml, with 0.1 ml graduation | calibration | ordered (2026-12-05) |

## Dosing pump: housing (printed parts and screws)

New design (2026-12-07, `cad/dosierpumpe_gehaeuse_erzeugen.py`), built like the
display holders: front part (pump heads, motors, OLED, emergency stop, DC socket in the floor) and
rear part (pump PCB 150 × 100, fuse holder, clock module, antenna inside), screwed together from behind; the split is the
shadow gap. At the rear two bases with dovetail groove for wall bracket or desk stand.
Outer dimensions 352 × 85 × 158 mm (W × D × H), 28 mm between the pump heads. Front and
rear part split in the middle (176 mm each, printer 256 × 256 × 256). Files in `cad/stl/`.
The old variant (`pumpe-*.stl`, 293 mm) is outdated. Images: `cad/bilder/pumpe2-innen.png`, `pumpe2-aussen.png`.

**Alternative (2026-12-29):** [new pump housing](../cad/pumpengehaeuse-neu/README.en.md) with magnetic covers, not printed yet.
Print only one of the two. It needs different quantities, above all 16 additional magnets Ø 8 × 3 mm and
32 instead of 24 M3 heat-set inserts. Its own screw list is there.

**Status 2026-12-22:** if you have already printed, you only need to reprint the **rear part left**. The other parts
still fit (new there are only the drip groove and shorter ventilation slots; tape over the old antenna hole in the
rear part right). `pumpe2-rueckteil-links.3mf` still contains the old part.

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Front plate left (printed part) | `pumpe2-frontplatte-links.stl`: channels 1 and 2, LEDs behind a 0.2 mm wall, 15 mm deep. Front on the bed, without supports | housing | print |
| ☐ | 1 | Front plate right (printed part) | `pumpe2-frontplatte-rechts.stl`: channels 3 and 4. Front on the bed, without supports | housing | print |
| ☐ | 1 | Middle part left (printed part) | `pumpe2-mittelteil-links.stl`: OLED window, DC socket in the floor. Front edge on the bed, without supports | housing | print |
| ☐ | 1 | Middle part right (printed part) | `pumpe2-mittelteil-rechts.stl`: emergency stop (16 mm, wall 4 mm). Print like the left one | housing | print |
| ☐ | 1 | Rear part left (printed part) | `pumpe2-rueckteil-links.stl`: PCB (hole pattern 142 × 92), fuse holder, clock module, open antenna holder. Rear wall on the bed | housing | print |
| ☐ | 1 | Rear part right (printed part) | `pumpe2-rueckteil-rechts.stl`: empty, without antenna hole. Rear wall on the bed | housing | print |
| ☐ | 2 | Base (printed part) | `pumpe2-sockel-links.stl`, `pumpe2-sockel-rechts.stl`: dovetail groove. Groove up, without supports | housing | print |
| ☐ | 1 | Wall bracket (printed part) | `pumpe2-wandhalter.stl`, 242 mm wide, two rails with detent bumps | wall mounting | print |
| ☐ | 1 | Desk stand lower part (printed part) | `pumpe2-tischstaender-unterteil.stl`: foot (edge R2), 2 curved webs as on the display, plate with side strips. Foot on the bed | standing | print |
| ☐ | 1 | Desk stand sliding part (printed part) | `pumpe2-tischstaender-schiebeteil.stl`: rails, 2 slots, height continuously 0 to +60 mm (pump 45 to 105 mm above the table). Rear side on the bed | standing | print |
| ☐ | 2 | Knurled screw | M4 × 16, DIN 464 | clamp the sliding part on the desk stand | buy |
| ☐ | 2 | Heat-set insert | M4 × 8 (hole Ø 5.6) | desk stand lower part, for the knurled screws | buy |
| ☐ | 24 | Heat-set insert | M3 × 4 × 5 (hole Ø 4.2) | 8 corner pillars, 8 front plate, 8 bases | buy |
| ☐ | 16 | Screw | M3 × 10, socket head ISO 4762 | 8 rear part from behind, 8 front plate from inside | buy |
| ☐ | 8 | Screw | M3 × 8, socket head ISO 4762 | bases from inside to the rear wall (before the PCB) | buy |
| ☐ | 6 | Screw + nut | M3 × 12 with nut | join the halves at the centre flange (2 each in front plate, middle part, rear part; insert the ones in the rear part before the PCB) | ordered (2026-12-05) |
| ☐ | 4 | Screw | M3 × 6, for plastic (self-tapping) | pump PCB 150 × 100 on the rear part (hole pattern 142 × 92) | ordered (2026-12-05) |
| ☐ | 4 | Screw + wall plug | Ø 4 mm, countersunk | wall bracket on the wall | buy |
| ☐ | 4 | Rubber feet | self-adhesive, Ø 10 mm | desk stand | ordered (2026-12-05) |
| ☐ | 1 | Connector set | JST-XH 2.54 mm (2-, 3-, 4-pin) with crimp contacts | cables front part ↔ PCB separable (motors, OLED, emergency stop, LEDs) | buy |
| ☐ | 1 | Antenna pigtail | U.FL (IPEX) to SMA socket, mounting Ø 6.5 mm | antenna inside below the PCB (max. 120 mm long, Ø 13), slide the socket into the open holder and tighten with the nut | available (2026-12-05) |
| ☐ | 1 | Cable ties | 2.5 mm wide | secure the clock module DS3231 (ZS-042, 38 × 22 mm) in the holder; screw on the base first, one screw is behind it | check |

## Light controller

All parts on and at the PCBs (light PCB A/B and current-measurement PCB) individually: `doku/stueckliste-lichtplatine.md` ([English](stueckliste-lichtplatine.en.md)).

Defined (2026-12-01): 11 channels (channels 8–11 reserve, can be coupled), 12 V LED strips, calculated with 30 W per channel.
Per channel a MOSFET IRLB8721, hand-soldered on a Euro board. Schematic,
perfboard layout and construction: `doku/verkabelung-lichtsteuerung.md` ([English](verkabelung-lichtsteuerung.en.md)). Board
(defined 2026-12-01): ESP32-WROOM-32U DevKitC V4, connects to the PCB via connector J1.

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 1 | ESP32 board | ESP32-WROOM-32U DevKitC V4, USB-C, with antenna kit (3-pack: 1 light, 1 pump, 1 reserve). **Pump ESP32 defective (2026-12-22, plugged in the wrong way round), reserve also, 2026-12-25; a new 3-pack is needed** | control | available, no reserve left |
| ☐ | 11 | MOSFET | IRLB8721 (TO-220), logic level, 30 V. Substitute: IRLB8743PBF, [Reichelt order list](bestellliste-reichelt-licht-strom.md) | switches one strip each | buy |
| ☐ | 11 | Resistor | **220 Ω** (instead of 100 Ω: slower switch-off, less voltage spike from the line inductance) | GPIO → gate | buy |
| ☐ | 11 | Resistor | 10 kΩ | gate → GND, light off at start-up | buy |
| ☐ | 1 | Fuse distributor | automotive fuse box, common plus, min. 12 slots, **total current min. 40 A, feed via M5/M6 threaded stud** | +12 V to the strips | buy |
| ☐ | 1 | Ring terminal | 6 mm², matching the stud of the distributor | distributor feed | buy |
| ☐ | 12 | Flat receptacle | 6.3 mm, for 0.5–1.5 mm² | outputs of the distributor | buy |
| ☐ | 11 | Blade fuse | 4 A, matching the distributor | per strip | buy |
| ☐ | 1 | Blade fuse | 1 A, matching the distributor | step-down (F13) | buy |
| ☐ | 1 | Fuse with holder | 40 A slow-blow (e.g. maxi blade fuse) | main fuse 12 V | buy |
| ☐ | 23 | Screw terminal | 2-pin, pitch 5.08 mm, min. 10 A (check the datasheet of the purchased terminal) | light PCB 12: X1–X11 (LED−), X14 (12 V for step-down); current-measurement PCB 11: X1–X11 | buy |
| ☐ | 2 | Socket strip | 1×19, pitch 2.54 mm (DevKitC V4, spacing 25.4 mm) | the ESP32 plugs onto the PCB | buy |
| ☐ | 2 | Ring terminal | M4, for 6 mm² (crimp 2 × 2.5 mm² from the power supply together per side) | PGND feed X12 and X13 | buy |
| ☐ | 1 | Screw set | 2 × M4 screw, nut, toothed washer and washers, brass | PGND feed | buy |
| ☐ | 1 | Electrolytic | 1000 µF, 25 V | at the fuse distributor, absorbs voltage spikes of the strip lines | buy |
| ☐ | 1 | **Light controller PCB** | routed, 160 × 100 mm, 2 layers, **2 oz copper**, THT for hand soldering: `pcb/licht/fertigung/licht_gerber.zip`. Replaces the perfboard layout. See `pcb/README.en.md` | construction | ordered (2026-12-29) |
| ☐ | 2 | Capacitor + electrolytic | 100 nF ceramic (C8), 22 µF / 16 V (C9) | at the ESP32 5V pin | buy |
| ☐ | – | Stranded wire | 6 mm² (feed), 2.5 mm² (GND feed, 4 lines), 0.75 mm² (strips; from 2 m length 1.5 mm²) | wiring | check |
| ☐ | – | LED strips | 12 V, up to 30 W per channel | light | available |
| ☐ | 1 | Power supply | 12 V, min. 400 W, enclosed (e.g. Mean Well LRS-450-12) | supply | buy |
| ☐ | 1 | Step-down converter | 12 V → 5 V, min. 1 A (MP1584 or LM2596), set to 5.3 V, secure the trimmer with lacquer | supply ESP32, next to the PCB | buy |
| ☐ | 1 | Schottky diode | 1N5819 | D3, reverse polarity protection before the step-down | buy |
| ☐ | 1 | Schottky diode | 1N5822 | D4, step-down → ESP32 5V (no back-feed while flashing) | buy |
| ☐ | 1 | Housing | with cable glands | protection against moisture | buy |
| ☐ | 1 | **Current-measurement PCB** | 158 × 46 mm, 11 × INA226 + 20 mΩ shunt, SMD, ordered unassembled (solder yourself): `pcb/strom/fertigung/strom_gerber.zip`, parts in `doku/stueckliste-lichtplatine.md` | LED failure and light power per channel | ordered (2026-12-29) |
| ☐ | 2 | Pin header | 1×4, pitch 2.54 mm | J5 (light PCB) and J1 (current measurement) | buy |
| ☐ | 1 | Cable | 4-wire with 2 × Dupont socket 1×4, up to 30 cm | J5 ↔ J1 (I²C) | buy |

## For both devices

| ✓ | Qty | Part | Specification | Purpose | Status |
|---|---|---|---|---|---|
| ☐ | 1 | Ferrule assortment | 0.5 / 0.75 / 1.5 / 2.5 / 6 mm², with crimping tool | stranded wires in screw terminals | check |
| ☐ | 1 | Thread-locking lacquer | or nail polish | fix the trimmers of the step-downs | check |

## Tools (if not available)

Soldering iron and solder, multimeter (find the motor coil pairs, check
voltages), wire stripper, crimping tool for the motor connectors.
